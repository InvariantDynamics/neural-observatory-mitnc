"""Metadata-only BCI public-dataset intake contract and storage binding."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from typing import Any

from .protocols import ProtocolIssue, ProtocolValidationReport, file_sha256


DATASET_MANIFEST_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "bci-dataset-manifest-v0.1.schema.json"
)
DATASET_MANIFEST_RELATIVE_PATH = Path(
    "protocols/b0/bci-dataset-manifest-v0.1.json"
)
DATASET_MANIFEST_ID = "bci-public-candidate-manifest-v0.1"
EXPECTED_DATASET_MANIFEST_CANONICAL_SHA256 = (
    "13676c62a3059e69cd4c2ddee06bedc7e1c6646d840264df1f07e89123332337"
)
EXPECTED_DATASET_IDS = (
    "falcon-m1",
    "moabb-kumar2024",
    "nlb-area2-bump",
    "nlb-dmfc-rsg",
    "nlb-mc-maze",
    "nlb-mc-maze-large",
    "nlb-mc-maze-medium",
    "nlb-mc-maze-small",
    "nlb-mc-rtt",
)
EXPECTED_DEFERRED_IDS = ("falcon-m2", "falcon-h1")
FALCON_M1_SUBJECT_COUNT_RECONCILIATION: dict[str, Any] = {
    "dataset_id": "falcon-m1",
    "source_identifier": "DANDI:000941",
    "version": "0.241029.1405",
    "biological_subject_count": 1,
    "biological_subject_identifiers": ("MonkeyL",),
    "dandi_declared_subject_count": 3,
    "dandi_subject_split_namespaces": (
        "sub-MonkeyL-held-in-calib",
        "sub-MonkeyL-held-in-minival",
        "sub-MonkeyL-held-out-calib",
    ),
    "reconciliation_note": (
        "DANDI 000941 (and acquisition-manifest-v0.1.json) reports "
        "subject_count=3 because each FALCON split (held-in-calib, "
        "held-in-minival, held-out-calib) is encoded as a separate DANDI "
        "subject directory; per DANDI 000941 metadata.json, all three "
        "splits come from one macaque (MonkeyL), so "
        "bci-dataset-manifest-v0.1.json records biological subject_structure.count=1."
    ),
}
EXPECTED_SPLIT_ROLES = (
    "development_calibration",
    "non_primary_minival",
    "reserved_held_out_calibration_no_analysis",
    "reserved_test_no_analysis",
    "unopened_transfer_candidate",
)

_ROOT_KEYS = {
    "schema_uri",
    "schema_version",
    "manifest_id",
    "status",
    "phase",
    "acquired_at",
    "storage_binding",
    "datasets",
    "assets",
    "deferred_datasets",
    "split_policy",
    "authority",
    "evidence_policy",
}
_DATASET_KEYS = {
    "dataset_id",
    "source_platform",
    "source_identifier",
    "version",
    "doi",
    "title",
    "source_url",
    "license",
    "access",
    "species",
    "human_subject_data",
    "subject_structure",
    "session_structure",
    "modality",
    "task",
    "preprocessing",
    "channel_roster",
    "intended_stage",
    "intended_use",
    "consent_and_use",
    "leakage_risks",
    "analysis_state",
}
_ASSET_KEYS = {
    "dataset_id",
    "source_path",
    "source_url",
    "size_bytes",
    "digest_algorithm",
    "digest",
    "acquisition_path",
    "split_role",
    "analysis_authorized",
    "payload_opened",
}
_DEFERRED_KEYS = {
    "dataset_id",
    "source_identifier",
    "status",
    "reason",
    "payload_downloaded",
    "analysis_authorized",
}
_EXPECTED_AUTHORITY = {
    "allowed_operations": [
        "validate_committed_metadata",
        "verify_external_acquisition_manifest_digest",
        "compare_declared_asset_metadata_without_opening_payloads",
    ],
    "denied_operations": [
        "open_or_parse_neural_payload",
        "derive_channel_roster_from_payload",
        "preprocess",
        "fit_metric",
        "fit_decoder",
        "select_threshold",
        "score_any_split",
        "submit_held_out_evaluation",
        "persist_result",
    ],
    "payload_access_authority": "NONE",
    "analysis_authority": "NONE",
}
_EXPECTED_EVIDENCE_POLICY = {
    "evidence_class": "SOURCE_SNAPSHOT_METADATA_ONLY",
    "scientific_claim_authority": "NONE",
    "claim_ceiling": "NO_EMPIRICAL_BCI_CLAIM",
    "payload_embedded": False,
    "clinical_closed_loop_or_safety_claims": "PROHIBITED",
}


@dataclass(frozen=True, slots=True)
class DatasetAsset:
    dataset_id: str
    source_path: str
    acquisition_path: str
    size_bytes: int
    digest_algorithm: str
    digest: str
    split_role: str
    analysis_authorized: bool
    payload_opened: bool


@dataclass(frozen=True, slots=True)
class DatasetCandidate:
    dataset_id: str
    source_identifier: str
    version: str
    human_subject_data: bool
    intended_stage: str
    analysis_state: str


@dataclass(frozen=True, slots=True)
class BciDatasetManifest:
    manifest_id: str
    status: str
    phase: str
    acquired_at: str
    datasets: tuple[DatasetCandidate, ...]
    assets: tuple[DatasetAsset, ...]
    deferred_dataset_ids: tuple[str, ...]
    acquisition_manifest_sha256: str
    evidence_class: str
    analysis_authority: str


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(
        value,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def _issue(
    issues: list[ProtocolIssue], code: str, path: str, message: str
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def _exact_keys(
    value: Any,
    expected: set[str],
    path: str,
    code: str,
    issues: list[ProtocolIssue],
) -> bool:
    if not isinstance(value, Mapping):
        _issue(issues, code, path, "must be an object")
        return False
    actual = set(value)
    if actual != expected:
        _issue(
            issues,
            code,
            path,
            (
                "closed keys required; "
                f"missing={sorted(expected - actual)} "
                f"extra={sorted(actual - expected)}"
            ),
        )
        return False
    return True


def _is_safe_relative_path(value: Any, *, required_root: str | None = None) -> bool:
    if not isinstance(value, str) or not value:
        return False
    candidate = PurePosixPath(value)
    if candidate.is_absolute() or ".." in candidate.parts:
        return False
    if required_root is not None and (
        not candidate.parts or candidate.parts[0] != required_root
    ):
        return False
    return True


def _is_lower_hex(value: Any, length: int) -> bool:
    return (
        isinstance(value, str)
        and len(value) == length
        and all(character in "0123456789abcdef" for character in value)
    )


def validate_bci_dataset_manifest(value: Any) -> ProtocolValidationReport:
    """Validate the exact source-intake contract without reading any payload."""

    issues: list[ProtocolIssue] = []
    if not _exact_keys(value, _ROOT_KEYS, "$", "DATASET_ROOT_KEYS", issues):
        return ProtocolValidationReport(tuple(issues))

    try:
        actual_sha256 = canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        actual_sha256 = ""
        _issue(
            issues,
            "DATASET_MANIFEST_ENCODING",
            "$",
            f"must be finite canonical JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_DATASET_MANIFEST_CANONICAL_SHA256:
        _issue(
            issues,
            "DATASET_MANIFEST_MISMATCH",
            "$",
            (
                "must match the frozen source-intake contract; "
                f"expected={EXPECTED_DATASET_MANIFEST_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )

    expected_identity = {
        "schema_uri": DATASET_MANIFEST_SCHEMA_URI,
        "schema_version": "0.1",
        "manifest_id": DATASET_MANIFEST_ID,
        "status": "FROZEN_SOURCE_INTAKE_CONTRACT",
        "phase": "B0_DATASET_INTAKE_METADATA_ONLY",
    }
    for field, expected in expected_identity.items():
        if value[field] != expected:
            _issue(
                issues,
                "DATASET_IDENTITY",
                f"$.{field}",
                f"must equal {expected!r}",
            )

    storage = value["storage_binding"]
    storage_keys = {
        "root_environment_variable",
        "required_root_basename",
        "payload_relative_root",
        "outside_git_required",
        "acquisition_manifest_relative_path",
        "acquisition_manifest_sha256",
        "expected_dataset_count",
        "expected_asset_count",
        "expected_total_bytes",
    }
    if _exact_keys(
        storage, storage_keys, "$.storage_binding", "DATASET_STORAGE_KEYS", issues
    ):
        expected_storage = {
            "root_environment_variable": "NEURAL_OBSERVATORY_DATA_ROOT",
            "required_root_basename": "public-candidates",
            "payload_relative_root": "payloads",
            "outside_git_required": True,
            "acquisition_manifest_relative_path": "acquisition-manifest-v0.1.json",
            "acquisition_manifest_sha256": (
                "c897999bfe32a169453926bf816fc13eabb9fc837229534aac2611e732447a41"
            ),
            "expected_dataset_count": 9,
            "expected_asset_count": 26,
            "expected_total_bytes": 7_623_049_681,
        }
        if storage != expected_storage:
            _issue(
                issues,
                "DATASET_STORAGE_BINDING",
                "$.storage_binding",
                "must bind the sealed outside-Git acquisition receipt exactly",
            )

    datasets = value["datasets"]
    dataset_ids: list[str] = []
    if not isinstance(datasets, list):
        _issue(issues, "DATASET_LIST", "$.datasets", "must be an array")
        datasets = []
    for index, dataset in enumerate(datasets):
        path = f"$.datasets[{index}]"
        if not _exact_keys(dataset, _DATASET_KEYS, path, "DATASET_KEYS", issues):
            continue
        dataset_id = dataset["dataset_id"]
        if not isinstance(dataset_id, str) or not dataset_id:
            _issue(issues, "DATASET_ID", f"{path}.dataset_id", "must be non-empty")
            continue
        dataset_ids.append(dataset_id)
        if dataset["license"] != "CC-BY-4.0" or dataset["access"] != "OPEN":
            _issue(
                issues,
                "DATASET_ACCESS",
                path,
                "candidate datasets must remain open CC-BY-4.0 snapshots",
            )
        if dataset["analysis_state"] != (
            "BLOCKED_PENDING_SEPARATE_PREREGISTRATION_AND_AUTHORIZATION"
        ):
            _issue(
                issues,
                "DATASET_ANALYSIS_STATE",
                f"{path}.analysis_state",
                "analysis must remain blocked",
            )
        subject = dataset["subject_structure"]
        if not _exact_keys(
            subject,
            {"count", "identifier_policy", "identifiers"},
            f"{path}.subject_structure",
            "DATASET_SUBJECT_KEYS",
            issues,
        ):
            continue
        if dataset["human_subject_data"] is True and subject["identifiers"]:
            _issue(
                issues,
                "DATASET_HUMAN_IDENTIFIER",
                f"{path}.subject_structure.identifiers",
                "human participant identifiers are prohibited in Git",
            )
        preprocessing = dataset["preprocessing"]
        if preprocessing != {
            "status": "SOURCE_PROVIDED_UNINSPECTED",
            "description": (
                "Source-distributed representation; no payload was parsed during intake."
            ),
            "payload_parsed": False,
        }:
            _issue(
                issues,
                "DATASET_PREPROCESSING_STATE",
                f"{path}.preprocessing",
                "source preprocessing must remain explicitly uninspected",
            )
        channel_roster = dataset["channel_roster"]
        if channel_roster != {
            "status": "UNINSPECTED_REQUIRED_BEFORE_ANALYSIS",
            "channel_ids": [],
            "unit": "neural_units_or_electrodes_as_source_declares",
        }:
            _issue(
                issues,
                "DATASET_CHANNEL_ROSTER",
                f"{path}.channel_roster",
                "channel roster must remain unresolved until separately authorized",
            )

    if tuple(sorted(dataset_ids)) != EXPECTED_DATASET_IDS:
        _issue(
            issues,
            "DATASET_SET",
            "$.datasets",
            f"must contain exactly {list(EXPECTED_DATASET_IDS)}",
        )
    if len(dataset_ids) != len(set(dataset_ids)):
        _issue(issues, "DATASET_DUPLICATE", "$.datasets", "dataset IDs must be unique")

    assets = value["assets"]
    asset_keys: list[tuple[str, str]] = []
    total_bytes = 0
    observed_roles: set[str] = set()
    if not isinstance(assets, list):
        _issue(issues, "DATASET_ASSET_LIST", "$.assets", "must be an array")
        assets = []
    for index, asset in enumerate(assets):
        path = f"$.assets[{index}]"
        if not _exact_keys(asset, _ASSET_KEYS, path, "DATASET_ASSET_KEYS", issues):
            continue
        dataset_id = asset["dataset_id"]
        source_path = asset["source_path"]
        if dataset_id not in set(dataset_ids):
            _issue(
                issues,
                "DATASET_ASSET_REFERENCE",
                f"{path}.dataset_id",
                "must reference a declared dataset",
            )
        if not _is_safe_relative_path(source_path):
            _issue(
                issues,
                "DATASET_ASSET_PATH",
                f"{path}.source_path",
                "must be a safe relative source path",
            )
        if not _is_safe_relative_path(
            asset["acquisition_path"], required_root="payloads"
        ):
            _issue(
                issues,
                "DATASET_ASSET_PATH",
                f"{path}.acquisition_path",
                "must be a safe path under payloads/",
            )
        asset_keys.append((str(dataset_id), str(source_path)))
        size = asset["size_bytes"]
        if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
            _issue(
                issues,
                "DATASET_ASSET_SIZE",
                f"{path}.size_bytes",
                "must be a positive integer",
            )
        else:
            total_bytes += size
        algorithm = asset["digest_algorithm"]
        digest_length = {"sha256": 64, "md5": 32}.get(algorithm)
        if digest_length is None or not _is_lower_hex(asset["digest"], digest_length):
            _issue(
                issues,
                "DATASET_ASSET_DIGEST",
                f"{path}.digest",
                "digest must match the declared algorithm",
            )
        role = asset["split_role"]
        if role not in EXPECTED_SPLIT_ROLES:
            _issue(
                issues,
                "DATASET_ASSET_ROLE",
                f"{path}.split_role",
                "unexpected split role",
            )
        else:
            observed_roles.add(role)
        if asset["analysis_authorized"] is not False or asset["payload_opened"] is not False:
            _issue(
                issues,
                "DATASET_ASSET_AUTHORITY",
                path,
                "every asset must remain unopened and unauthorized for analysis",
            )

    if len(asset_keys) != len(set(asset_keys)):
        _issue(
            issues,
            "DATASET_ASSET_DUPLICATE",
            "$.assets",
            "dataset/source-path pairs must be unique",
        )
    if len(assets) != 26 or total_bytes != 7_623_049_681:
        _issue(
            issues,
            "DATASET_ASSET_TOTAL",
            "$.assets",
            "must bind exactly 26 assets totaling 7623049681 bytes",
        )
    if observed_roles != set(EXPECTED_SPLIT_ROLES):
        _issue(
            issues,
            "DATASET_ASSET_ROLE_SET",
            "$.assets",
            "all declared split roles must be represented",
        )

    deferred = value["deferred_datasets"]
    deferred_ids: list[str] = []
    if not isinstance(deferred, list):
        _issue(
            issues, "DATASET_DEFERRED_LIST", "$.deferred_datasets", "must be an array"
        )
        deferred = []
    for index, item in enumerate(deferred):
        path = f"$.deferred_datasets[{index}]"
        if not _exact_keys(item, _DEFERRED_KEYS, path, "DATASET_DEFERRED_KEYS", issues):
            continue
        deferred_ids.append(item["dataset_id"])
        if item["payload_downloaded"] is not False or item["analysis_authorized"] is not False:
            _issue(
                issues,
                "DATASET_DEFERRED_AUTHORITY",
                path,
                "deferred payload and analysis authority must remain false",
            )
    if tuple(deferred_ids) != EXPECTED_DEFERRED_IDS:
        _issue(
            issues,
            "DATASET_DEFERRED_SET",
            "$.deferred_datasets",
            f"must contain exactly {list(EXPECTED_DEFERRED_IDS)}",
        )

    split_policy = value["split_policy"]
    expected_split_policy = {
        "roles": list(EXPECTED_SPLIT_ROLES),
        "all_roles_unconsumed": True,
        "all_analysis_requires_separate_authorization": True,
        "subject_session_separation_required": True,
        "reserved_role_access": "DENIED",
    }
    if split_policy != expected_split_policy:
        _issue(
            issues,
            "DATASET_SPLIT_POLICY",
            "$.split_policy",
            "split firewall must remain closed and unconsumed",
        )
    if value["authority"] != _EXPECTED_AUTHORITY:
        _issue(
            issues,
            "DATASET_AUTHORITY",
            "$.authority",
            "payload access and analysis authority must remain NONE",
        )
    if value["evidence_policy"] != _EXPECTED_EVIDENCE_POLICY:
        _issue(
            issues,
            "DATASET_EVIDENCE_POLICY",
            "$.evidence_policy",
            "source metadata must grant no empirical claim authority",
        )
    return ProtocolValidationReport(tuple(issues))


def validate_bci_dataset_storage_binding(
    value: Any, *, repo_root: Path, data_root: Path
) -> ProtocolValidationReport:
    """Validate sealed external metadata only; never open or hash neural payloads."""

    issues = list(validate_bci_dataset_manifest(value).issues)
    if issues:
        return ProtocolValidationReport(tuple(issues))

    repository = repo_root.resolve()
    root = data_root.resolve()
    try:
        root.relative_to(repository)
    except ValueError:
        pass
    else:
        _issue(
            issues,
            "DATASET_STORAGE_INSIDE_REPO",
            "$.storage_binding",
            "neural payload root must be outside Git",
        )
        return ProtocolValidationReport(tuple(issues))

    storage = value["storage_binding"]
    if root.name != storage["required_root_basename"]:
        _issue(
            issues,
            "DATASET_STORAGE_ROOT",
            "$.storage_binding.required_root_basename",
            f"data root must end in {storage['required_root_basename']!r}",
        )

    acquisition_path = root / storage["acquisition_manifest_relative_path"]
    try:
        actual_digest = file_sha256(acquisition_path)
        acquisition = json.loads(acquisition_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        _issue(
            issues,
            "DATASET_ACQUISITION_MISSING",
            "$.storage_binding.acquisition_manifest_relative_path",
            f"cannot read sealed acquisition metadata: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))
    if actual_digest != storage["acquisition_manifest_sha256"]:
        _issue(
            issues,
            "DATASET_ACQUISITION_DIGEST",
            "$.storage_binding.acquisition_manifest_sha256",
            "external acquisition manifest digest does not match",
        )
        return ProtocolValidationReport(tuple(issues))

    if Path(acquisition.get("data_root", "")).resolve() != root:
        _issue(
            issues,
            "DATASET_ACQUISITION_ROOT",
            "$.storage_binding",
            "external acquisition receipt names a different data root",
        )
    expected_summary = (
        storage["expected_dataset_count"],
        storage["expected_asset_count"],
        storage["expected_total_bytes"],
    )
    actual_summary = (
        acquisition.get("dataset_count"),
        acquisition.get("file_count"),
        acquisition.get("number_of_bytes"),
    )
    if actual_summary != expected_summary:
        _issue(
            issues,
            "DATASET_ACQUISITION_SUMMARY",
            "$.storage_binding",
            f"expected summary {expected_summary}, found {actual_summary}",
        )

    policy = acquisition.get("payload_policy")
    if policy != {
        "stored_outside_git": True,
        "contents_opened_or_parsed": False,
        "analysis_authorized": False,
        "held_out_evaluation_authorized": False,
        "clinical_or_closed_loop_claims_authorized": False,
    }:
        _issue(
            issues,
            "DATASET_ACQUISITION_POLICY",
            "$.storage_binding",
            "external receipt must retain the no-analysis payload policy",
        )

    expected_assets = {
        (
            item["acquisition_path"],
            item["size_bytes"],
            item["digest_algorithm"],
            item["digest"],
            item["split_role"],
        )
        for item in value["assets"]
    }
    external_files = acquisition.get("files")
    if not isinstance(external_files, list):
        _issue(
            issues,
            "DATASET_ACQUISITION_FILES",
            "$.storage_binding",
            "external receipt must contain a file inventory",
        )
    else:
        actual_assets = {
            (
                item.get("local_path"),
                item.get("size"),
                item.get("digest_algorithm"),
                item.get("digest"),
                item.get("split_role"),
            )
            for item in external_files
            if isinstance(item, Mapping)
            and item.get("state") == "verified"
            and item.get("verified_digest") == item.get("digest")
        }
        if actual_assets != expected_assets:
            _issue(
                issues,
                "DATASET_ACQUISITION_FILES",
                "$.storage_binding",
                "committed asset metadata must equal the verified external inventory",
            )
    return ProtocolValidationReport(tuple(issues))


def load_bci_dataset_manifest(repo_root: Path) -> BciDatasetManifest:
    root = repo_root.resolve()
    value = json.loads(
        (root / DATASET_MANIFEST_RELATIVE_PATH).read_text(encoding="utf-8")
    )
    report = validate_bci_dataset_manifest(value)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid BCI dataset manifest: {rendered}")
    return BciDatasetManifest(
        manifest_id=value["manifest_id"],
        status=value["status"],
        phase=value["phase"],
        acquired_at=value["acquired_at"],
        datasets=tuple(
            DatasetCandidate(
                dataset_id=item["dataset_id"],
                source_identifier=item["source_identifier"],
                version=item["version"],
                human_subject_data=item["human_subject_data"],
                intended_stage=item["intended_stage"],
                analysis_state=item["analysis_state"],
            )
            for item in value["datasets"]
        ),
        assets=tuple(
            DatasetAsset(
                dataset_id=item["dataset_id"],
                source_path=item["source_path"],
                acquisition_path=item["acquisition_path"],
                size_bytes=item["size_bytes"],
                digest_algorithm=item["digest_algorithm"],
                digest=item["digest"],
                split_role=item["split_role"],
                analysis_authorized=item["analysis_authorized"],
                payload_opened=item["payload_opened"],
            )
            for item in value["assets"]
        ),
        deferred_dataset_ids=tuple(
            item["dataset_id"] for item in value["deferred_datasets"]
        ),
        acquisition_manifest_sha256=value["storage_binding"][
            "acquisition_manifest_sha256"
        ],
        evidence_class=value["evidence_policy"]["evidence_class"],
        analysis_authority=value["authority"]["analysis_authority"],
    )
