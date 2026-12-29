"""B0.15 aggregate-result schema and external atomic-writer conformance."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Any

from .execution_plan import (
    PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    DevelopmentPilotExecutionPlan,
    load_development_pilot_execution_plan,
)
from .metrics import canonical_json_sha256
from .permutation_control import (
    PERMUTATION_AMENDMENT_RELATIVE_PATH,
    load_development_permutation_amendment_contract,
    run_fold_local_permutation_mapping_conformance,
)
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    cached_contract_load,
    file_sha256,
    load_b0_records,
)


RESULT_PACKAGE_CONFORMANCE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-result-package-conformance-v0.1.schema.json"
)
RESULT_PACKAGE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-result-package-v0.1.schema.json"
)
RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH = Path(
    "protocols/b0/development-result-package-conformance-v0.1.json"
)
RESULT_PACKAGE_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/development-pilot-result-package-v0.1.schema.json"
)
EXPECTED_RESULT_PACKAGE_CONFORMANCE_CANONICAL_SHA256 = (
    "36f53774cbfb0013e41747301fb95c3c3ea44141019c8e5a7a037679e9d7401d"
)

_TOP_LEVEL_KEYS = {
    "schema_uri",
    "schema_version",
    "package_id",
    "run_class",
    "fixture_id",
    "run_identity",
    "receipts",
    "seed_results",
    "aggregate_rows",
    "fold_manifests",
    "association_break_manifests",
    "fold_results",
    "estimands",
    "failures",
    "counterevidence",
    "payload_policy",
    "claim_ceiling",
}
_STATUS_VALUES = {"COMPLETE", "ABSTAINED", "FAILED"}
_RECEIPT_STATUS_VALUES = {
    "NOT_APPLICABLE_FIXTURE",
    "VALIDATED",
    "FAILED",
}
_PAYLOAD_POLICY = {
    "raw_observations_embedded": False,
    "latent_states_embedded": False,
    "task_target_samples_embedded": False,
    "predictions_embedded": False,
    "model_parameters_embedded": False,
    "formal_metric_reports_embedded": False,
}
_CLAIM_CEILING = {
    "development_significance_claim": False,
    "threshold_selected": False,
    "scientific_claim_ready": False,
    "scientific_claim_authority": "NONE",
    "BCI_support": "NOT_AUTHORIZED",
    "clinical_support": "NOT_AUTHORIZED",
    "OFS_general_support": "NOT_AUTHORIZED",
    "cross_domain_support": "NOT_AUTHORIZED",
}


class ResultPackageAuthorizationError(ValueError):
    """Raised when B0.15 validation or write authority is exceeded."""


@dataclass(frozen=True, slots=True)
class DevelopmentResultPackageContract:
    contract_id: str
    fixture_id: str
    fixture_run_id: str
    fixture_created_at_utc: str
    output_filename: str
    development_seeds: tuple[int, ...]
    structural_metrics: tuple[str, ...]
    decoder_families: tuple[str, ...]
    aggregate_row_nominal_count: int
    fold_manifest_count: int
    association_break_manifest_count: int
    fold_result_count: int
    estimand_count: int
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class ResultPackageWriteReceipt:
    fixture_id: str
    destination: str
    content_sha256: str
    byte_count: int
    atomic_no_clobber_publish: bool
    post_publish_verified: bool
    evidence_class: str
    scientific_claim_ready: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "fixture_id": self.fixture_id,
            "destination": self.destination,
            "content_sha256": self.content_sha256,
            "byte_count": self.byte_count,
            "atomic_no_clobber_publish": self.atomic_no_clobber_publish,
            "post_publish_verified": self.post_publish_verified,
            "evidence_class": self.evidence_class,
            "scientific_claim_ready": self.scientific_claim_ready,
        }


def _issue(
    issues: list[ProtocolIssue],
    *,
    code: str,
    path: str,
    message: str,
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def _closed_mapping(
    value: Any,
    keys: set[str],
    *,
    path: str,
    code: str,
    issues: list[ProtocolIssue],
) -> Mapping[str, Any] | None:
    if not isinstance(value, Mapping) or set(value) != keys:
        _issue(
            issues,
            code=code,
            path=path,
            message=f"must be an object with exactly {sorted(keys)!r}",
        )
        return None
    return value


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _is_finite_number(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def _is_reason_code_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and all(isinstance(item, str) and item for item in value)
        and len(value) == len(set(value))
    )


def _fixture_digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def _comparison_keys(
    plan: DevelopmentPilotExecutionPlan,
) -> tuple[tuple[str, str, int], ...]:
    return tuple(
        (metric_id, decoder_family, heldout_seed)
        for metric_id in plan.structural_metrics
        for decoder_family in plan.decoder_families
        for heldout_seed in plan.development_seeds
    )


def _estimand_keys(
    plan: DevelopmentPilotExecutionPlan,
) -> tuple[tuple[str, str], ...]:
    return tuple(
        (metric_id, decoder_family)
        for metric_id in plan.structural_metrics
        for decoder_family in plan.decoder_families
    )


def validate_development_result_package_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate B0.15 without opening pilot or real-result authority."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="RESULT_PACKAGE_CONTRACT_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    try:
        actual_sha256 = canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        actual_sha256 = ""
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_RESULT_PACKAGE_CONFORMANCE_CANONICAL_SHA256:
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.15 contract; "
                f"expected={EXPECTED_RESULT_PACKAGE_CONFORMANCE_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )
    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    try:
        plan = load_development_pilot_execution_plan(root)
        amendment = load_development_permutation_amendment_contract(root)
        _, split = load_b0_records(root)
        bindings = value["bindings"]
        schema_policy = value["package_schema_policy"]
        fixture = value["invented_fixture"]
        writer = value["atomic_writer_policy"]
        activation = value["activation_effect"]
        authority = value["authority"]
        schema_document = json.loads(
            (root / RESULT_PACKAGE_SCHEMA_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate upstream contracts: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    expected_bindings = {
        "execution_plan_contract": PILOT_EXECUTION_PLAN_RELATIVE_PATH,
        "permutation_amendment_contract": PERMUTATION_AMENDMENT_RELATIVE_PATH,
        "result_package_schema": RESULT_PACKAGE_SCHEMA_RELATIVE_PATH,
    }
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the three frozen bindings",
        )
    else:
        for name, relative_path in expected_bindings.items():
            expected = {
                "path": relative_path.as_posix(),
                "sha256": file_sha256(root / relative_path),
            }
            if (
                not isinstance(bindings[name], Mapping)
                or bindings[name] != expected
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_CONTRACT_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    if (
        not isinstance(schema_document, Mapping)
        or schema_document.get("$id") != RESULT_PACKAGE_SCHEMA_URI
        or schema_document.get("type") != "object"
        or schema_document.get("additionalProperties") is not False
        or set(schema_document.get("required", ())) != _TOP_LEVEL_KEYS
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_SCHEMA_INVALID",
            path="$.bindings.result_package_schema",
            message="must bind the closed B0.15 aggregate package schema",
        )

    schema_map = schema_policy if isinstance(schema_policy, Mapping) else {}
    fixture_map = fixture if isinstance(fixture, Mapping) else {}
    writer_map = writer if isinstance(writer, Mapping) else {}
    if (
        schema_map.get("development_seed_count")
        != len(plan.development_seeds)
        or schema_map.get("aggregate_row_nominal_count")
        != plan.nominal_total_record_count
        or schema_map.get("fold_manifest_count")
        != plan.nominal_total_fold_count
        or schema_map.get("association_break_manifest_count")
        != amendment.expected_manifest_count
        or schema_map.get("fold_result_count")
        != plan.nominal_total_fold_count
        or schema_map.get("estimand_count")
        != plan.metric_decoder_comparison_count
        or schema_map.get("current_writable_run_class")
        != "INVENTED_CONFORMANCE_FIXTURE"
        or fixture_map.get("development_surfaces_generated") is not False
        or fixture_map.get("development_values_read") is not False
        or fixture_map.get("provider_or_decoder_executed") is not False
        or writer_map.get("repository_local_output") != "FORBIDDEN"
        or writer_map.get("destination_overwrite") != "FORBIDDEN"
        or writer_map.get("publish_operation")
        != "ATOMIC_HARD_LINK_NO_CLOBBER"
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_SCOPE_INVALID",
            path="$.package_schema_policy",
            message="must preserve full-cardinality invented-only conformance",
        )

    activation_map = activation if isinstance(activation, Mapping) else {}
    authority_map = authority if isinstance(authority, Mapping) else {}
    split_consumed = any(
        partition.consumed for _, partition in split.partitions
    )
    if amendment.expected_manifest_count != plan.nominal_total_fold_count:
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_SCOPE_INVALID",
            path="$.bindings.permutation_amendment_contract",
            message="B0.14 and B0.13 must retain the same 72-fold scope",
        )
    try:
        amendment_value = json.loads(
            (root / PERMUTATION_AMENDMENT_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        previous_blockers = amendment_value["activation_effect"][
            "remaining_B0.13_blockers"
        ]
    except (KeyError, OSError, TypeError, ValueError) as exc:
        previous_blockers = ()
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_UPSTREAM_INVALID",
            path="$.bindings.permutation_amendment_contract",
            message=f"cannot inspect B0.14 activation effect: {exc}",
        )
    if (
        "result_package_schema_and_writer_not_implemented"
        not in previous_blockers
        or activation_map.get("resolved_B0.13_blocker")
        != "result_package_schema_and_writer_not_implemented"
        or activation_map.get("development_pilot_result_retention_authorized")
        is not False
        or activation_map.get("invented_fixture_external_retention_authorized")
        is not True
        or activation_map.get("execution_ready") is not False
        or activation_map.get("execution_command_available") is not False
        or activation_map.get("development_split_consumed") is not False
        or activation_map.get("reserved_splits_consumed") is not False
        or split_consumed
        or authority_map.get("execution_authority")
        != (
            "INVENTED_RESULT_PACKAGE_SCHEMA_AND_EXTERNAL_WRITER_"
            "CONFORMANCE_ONLY"
        )
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_CONTRACT_AUTHORITY_INVALID",
            path="$.activation_effect",
            message="must resolve one implementation blocker without execution",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_result_package_contract(
    repo_root: Path,
) -> DevelopmentResultPackageContract:
    def _load(root: Path) -> DevelopmentResultPackageContract:
        value = json.loads(
            (root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        report = validate_development_result_package_contract(
            value, repo_root=root
        )
        if not report.valid:
            rendered = "; ".join(issue.render() for issue in report.issues)
            raise ValueError(
                f"invalid B0.15 result-package contract: {rendered}"
            )
        plan = load_development_pilot_execution_plan(root)
        schema_policy = value["package_schema_policy"]
        fixture = value["invented_fixture"]
        return DevelopmentResultPackageContract(
            contract_id=value["contract_id"],
            fixture_id=fixture["fixture_id"],
            fixture_run_id=fixture["run_id"],
            fixture_created_at_utc=fixture["created_at_utc"],
            output_filename=fixture["output_filename"],
            development_seeds=plan.development_seeds,
            structural_metrics=plan.structural_metrics,
            decoder_families=plan.decoder_families,
            aggregate_row_nominal_count=schema_policy[
                "aggregate_row_nominal_count"
            ],
            fold_manifest_count=schema_policy["fold_manifest_count"],
            association_break_manifest_count=schema_policy[
                "association_break_manifest_count"
            ],
            fold_result_count=schema_policy["fold_result_count"],
            estimand_count=schema_policy["estimand_count"],
            execution_authority=value["authority"]["execution_authority"],
            evidence_class=value["evidence_policy"]["evidence_class"],
            scientific_claim_authority=value["evidence_policy"][
                "scientific_claim_authority"
            ],
        )

    return cached_contract_load("b0.15_result_package", repo_root, _load)


def _validate_digest_or_none(
    value: Any,
    *,
    path: str,
    code: str,
    issues: list[ProtocolIssue],
) -> None:
    if value is not None and not _is_sha256(value):
        _issue(
            issues,
            code=code,
            path=path,
            message="must be null or a lowercase SHA-256 digest",
        )


def _validate_model_loss(
    value: Any,
    *,
    path: str,
    issues: list[ProtocolIssue],
) -> tuple[str | None, float | int | None]:
    mapping = _closed_mapping(
        value,
        {"status", "loss"},
        path=path,
        code="RESULT_PACKAGE_MODEL_LOSS_INVALID",
        issues=issues,
    )
    if mapping is None:
        return None, None
    status = mapping["status"]
    loss = mapping["loss"]
    if status not in _STATUS_VALUES:
        _issue(
            issues,
            code="RESULT_PACKAGE_MODEL_LOSS_INVALID",
            path=f"{path}.status",
            message="must be COMPLETE, ABSTAINED, or FAILED",
        )
    if (status == "COMPLETE" and not _is_finite_number(loss)) or (
        status != "COMPLETE" and loss is not None
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_MODEL_LOSS_INVALID",
            path=f"{path}.loss",
            message="must be finite exactly when status is COMPLETE",
        )
    return status if isinstance(status, str) else None, loss


def _validate_development_result_package(
    value: Any,
    *,
    repo_root: Path,
) -> ProtocolValidationReport:
    """Validate the closed aggregate package and its internal evidence links."""

    issues: list[ProtocolIssue] = []
    root = repo_root.resolve()
    try:
        canonical_json_sha256(value)
        contract = load_development_result_package_contract(root)
        plan = load_development_pilot_execution_plan(root)
        permutation = run_fold_local_permutation_mapping_conformance(root)
    except (OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="RESULT_PACKAGE_UPSTREAM_OR_ENCODING_INVALID",
            path="$",
            message=f"cannot validate result package: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    package = _closed_mapping(
        value,
        _TOP_LEVEL_KEYS,
        path="$",
        code="RESULT_PACKAGE_KEYS_INVALID",
        issues=issues,
    )
    if package is None:
        return ProtocolValidationReport(tuple(issues))
    if (
        package["schema_uri"] != RESULT_PACKAGE_SCHEMA_URI
        or package["schema_version"] != "0.1"
        or not isinstance(package["package_id"], str)
        or not package["package_id"]
        or package["run_class"]
        not in {"INVENTED_CONFORMANCE_FIXTURE", "DEVELOPMENT_PILOT_RUN"}
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_IDENTITY_INVALID",
            path="$",
            message="must use the frozen schema identity and run class",
        )
    if package["run_class"] == "INVENTED_CONFORMANCE_FIXTURE":
        if package["fixture_id"] != contract.fixture_id:
            _issue(
                issues,
                code="RESULT_PACKAGE_FIXTURE_ID_INVALID",
                path="$.fixture_id",
                message="must identify the one frozen B0.15 fixture",
            )
    elif package["fixture_id"] is not None:
        _issue(
            issues,
            code="RESULT_PACKAGE_FIXTURE_ID_INVALID",
            path="$.fixture_id",
            message="must be null for a development pilot run",
        )

    run_identity = _closed_mapping(
        package["run_identity"],
        {
            "run_id",
            "created_at_utc",
            "repository_commit",
            "source_tree_clean",
            "contract_digests",
            "development_split_consumed",
            "reserved_splits_consumed",
        },
        path="$.run_identity",
        code="RESULT_PACKAGE_RUN_IDENTITY_INVALID",
        issues=issues,
    )
    if run_identity is not None:
        if (
            not isinstance(run_identity["run_id"], str)
            or not isinstance(run_identity["created_at_utc"], str)
            or not isinstance(run_identity["repository_commit"], str)
            or len(run_identity["repository_commit"]) != 40
            or not _is_sha256(run_identity["repository_commit"] + "0" * 24)
            or type(run_identity["source_tree_clean"]) is not bool
            or type(run_identity["development_split_consumed"]) is not bool
            or run_identity["reserved_splits_consumed"] is not False
        ):
            _issue(
                issues,
                code="RESULT_PACKAGE_RUN_IDENTITY_INVALID",
                path="$.run_identity",
                message="must contain typed run identity and unconsumed reserved splits",
            )
        digests = _closed_mapping(
            run_identity["contract_digests"],
            {
                "execution_plan_contract",
                "permutation_amendment_contract",
                "result_package_contract",
                "result_package_schema",
            },
            path="$.run_identity.contract_digests",
            code="RESULT_PACKAGE_CONTRACT_DIGESTS_INVALID",
            issues=issues,
        )
        if digests is not None:
            expected_digests = {
                "execution_plan_contract": file_sha256(
                    root / PILOT_EXECUTION_PLAN_RELATIVE_PATH
                ),
                "permutation_amendment_contract": file_sha256(
                    root / PERMUTATION_AMENDMENT_RELATIVE_PATH
                ),
                "result_package_contract": file_sha256(
                    root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH
                ),
                "result_package_schema": file_sha256(
                    root / RESULT_PACKAGE_SCHEMA_RELATIVE_PATH
                ),
            }
            if dict(digests) != expected_digests:
                _issue(
                    issues,
                    code="RESULT_PACKAGE_CONTRACT_DIGESTS_INVALID",
                    path="$.run_identity.contract_digests",
                    message="must bind the exact live B0.13 through B0.15 bytes",
                )
        if package["run_class"] == "INVENTED_CONFORMANCE_FIXTURE" and (
            run_identity["run_id"] != contract.fixture_run_id
            or run_identity["created_at_utc"]
            != contract.fixture_created_at_utc
            or run_identity["development_split_consumed"] is not False
        ):
            _issue(
                issues,
                code="RESULT_PACKAGE_FIXTURE_IDENTITY_INVALID",
                path="$.run_identity",
                message="must preserve the frozen invented fixture identity",
            )

    receipts = _closed_mapping(
        package["receipts"],
        {"environment", "provider", "authorization"},
        path="$.receipts",
        code="RESULT_PACKAGE_RECEIPTS_INVALID",
        issues=issues,
    )
    if receipts is not None:
        for name in ("environment", "provider", "authorization"):
            receipt = _closed_mapping(
                receipts[name],
                {"status", "receipt_sha256", "details_sha256"},
                path=f"$.receipts.{name}",
                code="RESULT_PACKAGE_RECEIPTS_INVALID",
                issues=issues,
            )
            if receipt is None:
                continue
            if receipt["status"] not in _RECEIPT_STATUS_VALUES:
                _issue(
                    issues,
                    code="RESULT_PACKAGE_RECEIPTS_INVALID",
                    path=f"$.receipts.{name}.status",
                    message="contains an unsupported receipt status",
                )
            _validate_digest_or_none(
                receipt["receipt_sha256"],
                path=f"$.receipts.{name}.receipt_sha256",
                code="RESULT_PACKAGE_RECEIPTS_INVALID",
                issues=issues,
            )
            _validate_digest_or_none(
                receipt["details_sha256"],
                path=f"$.receipts.{name}.details_sha256",
                code="RESULT_PACKAGE_RECEIPTS_INVALID",
                issues=issues,
            )
            if package["run_class"] == "INVENTED_CONFORMANCE_FIXTURE" and (
                receipt["status"] != "NOT_APPLICABLE_FIXTURE"
                or receipt["receipt_sha256"] is not None
                or receipt["details_sha256"] is not None
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_FIXTURE_RECEIPT_INVALID",
                    path=f"$.receipts.{name}",
                    message="fixture receipts must be explicitly not applicable",
                )
            elif (
                package["run_class"] == "DEVELOPMENT_PILOT_RUN"
                and receipt["status"] == "NOT_APPLICABLE_FIXTURE"
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_RECEIPTS_INVALID",
                    path=f"$.receipts.{name}.status",
                    message="development-run receipts cannot use fixture status",
                )

    seed_results = package["seed_results"]
    if not isinstance(seed_results, list) or len(seed_results) != 12:
        _issue(
            issues,
            code="RESULT_PACKAGE_SEED_RESULTS_INVALID",
            path="$.seed_results",
            message="must contain exactly twelve ordered seed results",
        )
    else:
        observed_seeds: list[Any] = []
        for index, item in enumerate(seed_results):
            seed_result = _closed_mapping(
                item,
                {
                    "seed",
                    "generation_receipt_sha256",
                    "matrix_status",
                    "matrix_content_sha256",
                    "reason_codes",
                },
                path=f"$.seed_results[{index}]",
                code="RESULT_PACKAGE_SEED_RESULTS_INVALID",
                issues=issues,
            )
            if seed_result is None:
                continue
            observed_seeds.append(seed_result["seed"])
            status = seed_result["matrix_status"]
            _validate_digest_or_none(
                seed_result["generation_receipt_sha256"],
                path=f"$.seed_results[{index}].generation_receipt_sha256",
                code="RESULT_PACKAGE_SEED_RESULTS_INVALID",
                issues=issues,
            )
            _validate_digest_or_none(
                seed_result["matrix_content_sha256"],
                path=f"$.seed_results[{index}].matrix_content_sha256",
                code="RESULT_PACKAGE_SEED_RESULTS_INVALID",
                issues=issues,
            )
            if (
                status not in _STATUS_VALUES
                or not _is_reason_code_list(seed_result["reason_codes"])
                or (
                    status == "COMPLETE"
                    and (
                        not _is_sha256(
                            seed_result["generation_receipt_sha256"]
                        )
                        or not _is_sha256(
                            seed_result["matrix_content_sha256"]
                        )
                        or seed_result["reason_codes"]
                    )
                )
                or (
                    status in {"ABSTAINED", "FAILED"}
                    and not seed_result["reason_codes"]
                )
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_SEED_RESULTS_INVALID",
                    path=f"$.seed_results[{index}]",
                    message="contains inconsistent status, digests, or reasons",
                )
        if tuple(observed_seeds) != plan.development_seeds:
            _issue(
                issues,
                code="RESULT_PACKAGE_SEED_RESULTS_INVALID",
                path="$.seed_results",
                message="must use the exact ordered development seed roster",
            )

    aggregate = _closed_mapping(
        package["aggregate_rows"],
        {
            "nominal_count",
            "observed_count",
            "status_counts",
            "structural_missingness_counts",
            "lineage_manifest_sha256",
            "content_sha256",
        },
        path="$.aggregate_rows",
        code="RESULT_PACKAGE_AGGREGATE_INVALID",
        issues=issues,
    )
    if aggregate is not None:
        counts = _closed_mapping(
            aggregate["status_counts"],
            {"complete", "abstained", "failed"},
            path="$.aggregate_rows.status_counts",
            code="RESULT_PACKAGE_AGGREGATE_INVALID",
            issues=issues,
        )
        missingness = _closed_mapping(
            aggregate["structural_missingness_counts"],
            set(plan.structural_metrics),
            path="$.aggregate_rows.structural_missingness_counts",
            code="RESULT_PACKAGE_AGGREGATE_INVALID",
            issues=issues,
        )
        observed_count = aggregate["observed_count"]
        if (
            aggregate["nominal_count"] != plan.nominal_total_record_count
            or type(observed_count) is not int
            or not 0 <= observed_count <= plan.nominal_total_record_count
            or not _is_sha256(aggregate["lineage_manifest_sha256"])
            or not _is_sha256(aggregate["content_sha256"])
            or counts is None
            or any(type(count) is not int or count < 0 for count in (counts or {}).values())
            or (counts is not None and sum(counts.values()) != observed_count)
            or missingness is None
            or any(
                type(count) is not int or not 0 <= count <= observed_count
                for count in (missingness or {}).values()
            )
        ):
            _issue(
                issues,
                code="RESULT_PACKAGE_AGGREGATE_INVALID",
                path="$.aggregate_rows",
                message="must preserve bounded row status and missingness counts",
            )

    expected_comparison_keys = _comparison_keys(plan)
    fold_by_key: dict[tuple[str, str, int], Mapping[str, Any]] = {}
    fold_keys: list[tuple[Any, Any, Any]] = []
    fold_manifests = package["fold_manifests"]
    expected_rows = {
        "projection_shadow_fidelity": (242, 22),
        "local_geodesic_distortion": (242, 22),
        "distinguishability_collapse_rate": (88, 8),
    }
    if not isinstance(fold_manifests, list) or len(fold_manifests) != 72:
        _issue(
            issues,
            code="RESULT_PACKAGE_FOLD_MANIFESTS_INVALID",
            path="$.fold_manifests",
            message="must contain exactly 72 ordered fold manifests",
        )
    else:
        for index, item in enumerate(fold_manifests):
            fold = _closed_mapping(
                item,
                {
                    "metric_id",
                    "decoder_family",
                    "heldout_seed",
                    "training_row_count",
                    "holdout_row_count",
                    "training_rows_sha256",
                    "holdout_rows_sha256",
                    "status",
                },
                path=f"$.fold_manifests[{index}]",
                code="RESULT_PACKAGE_FOLD_MANIFESTS_INVALID",
                issues=issues,
            )
            if fold is None:
                continue
            key = (
                fold["metric_id"],
                fold["decoder_family"],
                fold["heldout_seed"],
            )
            fold_keys.append(key)
            if key in expected_comparison_keys:
                expected_training, expected_holdout = expected_rows[key[0]]
            else:
                expected_training, expected_holdout = (-1, -1)
            if (
                fold["training_row_count"] != expected_training
                or fold["holdout_row_count"] != expected_holdout
                or not _is_sha256(fold["training_rows_sha256"])
                or not _is_sha256(fold["holdout_rows_sha256"])
                or fold["status"] not in _STATUS_VALUES
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_FOLD_MANIFESTS_INVALID",
                    path=f"$.fold_manifests[{index}]",
                    message="contains an invalid fold scope, digest, or status",
                )
            fold_by_key[key] = fold
        if tuple(fold_keys) != expected_comparison_keys:
            _issue(
                issues,
                code="RESULT_PACKAGE_FOLD_MANIFESTS_INVALID",
                path="$.fold_manifests",
                message="must follow the exact metric, decoder, seed order",
            )

    association_by_key: dict[tuple[str, str, int], Mapping[str, Any]] = {}
    association_keys: list[tuple[Any, Any, Any]] = []
    expected_association_digests = {
        (manifest.metric_id, manifest.decoder_family, manifest.heldout_seed): (
            canonical_json_sha256(manifest.as_mapping())
        )
        for manifest in permutation.manifests
    }
    associations = package["association_break_manifests"]
    if not isinstance(associations, list) or len(associations) != 72:
        _issue(
            issues,
            code="RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
            path="$.association_break_manifests",
            message="must contain exactly 72 ordered association-break manifests",
        )
    else:
        for index, item in enumerate(associations):
            association = _closed_mapping(
                item,
                {
                    "metric_id",
                    "decoder_family",
                    "heldout_seed",
                    "mapping_sha256",
                    "value_lineage_sha256",
                    "heldout_seed_used_as_source",
                    "status",
                },
                path=f"$.association_break_manifests[{index}]",
                code="RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
                issues=issues,
            )
            if association is None:
                continue
            key = (
                association["metric_id"],
                association["decoder_family"],
                association["heldout_seed"],
            )
            association_keys.append(key)
            _validate_digest_or_none(
                association["value_lineage_sha256"],
                path=(
                    f"$.association_break_manifests[{index}]."
                    "value_lineage_sha256"
                ),
                code="RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
                issues=issues,
            )
            if (
                association["mapping_sha256"]
                != expected_association_digests.get(key)
                or association["heldout_seed_used_as_source"] is not False
                or association["status"] not in _STATUS_VALUES
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
                    path=f"$.association_break_manifests[{index}]",
                    message="violates mapping lineage or held-out isolation",
                )
            association_by_key[key] = association
        if tuple(association_keys) != expected_comparison_keys:
            _issue(
                issues,
                code="RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
                path="$.association_break_manifests",
                message="must follow the exact metric, decoder, seed order",
            )

    fold_result_by_key: dict[tuple[str, str, int], Mapping[str, Any]] = {}
    fold_result_keys: list[tuple[Any, Any, Any]] = []
    incomplete_fold_subjects: set[str] = set()
    fold_results = package["fold_results"]
    if not isinstance(fold_results, list) or len(fold_results) != 72:
        _issue(
            issues,
            code="RESULT_PACKAGE_FOLD_RESULTS_INVALID",
            path="$.fold_results",
            message="must contain exactly 72 ordered fold results",
        )
    else:
        for index, item in enumerate(fold_results):
            result = _closed_mapping(
                item,
                {
                    "metric_id",
                    "decoder_family",
                    "heldout_seed",
                    "fold_manifest_sha256",
                    "association_break_manifest_sha256",
                    "M0",
                    "M1",
                    "association_break_M1",
                    "primary_difference",
                    "control_difference",
                    "comparison_status",
                    "reason_codes",
                },
                path=f"$.fold_results[{index}]",
                code="RESULT_PACKAGE_FOLD_RESULTS_INVALID",
                issues=issues,
            )
            if result is None:
                continue
            key = (
                result["metric_id"],
                result["decoder_family"],
                result["heldout_seed"],
            )
            fold_result_keys.append(key)
            m0_status, m0_loss = _validate_model_loss(
                result["M0"],
                path=f"$.fold_results[{index}].M0",
                issues=issues,
            )
            m1_status, m1_loss = _validate_model_loss(
                result["M1"],
                path=f"$.fold_results[{index}].M1",
                issues=issues,
            )
            control_status, control_loss = _validate_model_loss(
                result["association_break_M1"],
                path=f"$.fold_results[{index}].association_break_M1",
                issues=issues,
            )
            primary = result["primary_difference"]
            control = result["control_difference"]
            expected_primary = (
                float(m0_loss) - float(m1_loss)
                if m0_status == m1_status == "COMPLETE"
                else None
            )
            expected_control = (
                float(m0_loss) - float(control_loss)
                if m0_status == control_status == "COMPLETE"
                else None
            )
            difference_invalid = (
                (expected_primary is None and primary is not None)
                or (
                    expected_primary is not None
                    and (
                        not _is_finite_number(primary)
                        or not math.isclose(
                            float(primary),
                            expected_primary,
                            rel_tol=0.0,
                            abs_tol=1e-12,
                        )
                    )
                )
                or (expected_control is None and control is not None)
                or (
                    expected_control is not None
                    and (
                        not _is_finite_number(control)
                        or not math.isclose(
                            float(control),
                            expected_control,
                            rel_tol=0.0,
                            abs_tol=1e-12,
                        )
                    )
                )
            )
            linked_fold = fold_by_key.get(key)
            linked_association = association_by_key.get(key)
            statuses = {
                m0_status,
                m1_status,
                control_status,
                linked_fold.get("status") if linked_fold is not None else None,
                (
                    linked_association.get("status")
                    if linked_association is not None
                    else None
                ),
            }
            expected_status = (
                "FAILED"
                if "FAILED" in statuses
                else "ABSTAINED"
                if "ABSTAINED" in statuses
                else "COMPLETE"
            )
            reasons = result["reason_codes"]
            if (
                not _is_sha256(result["fold_manifest_sha256"])
                or not _is_sha256(
                    result["association_break_manifest_sha256"]
                )
                or linked_fold is None
                or result["fold_manifest_sha256"]
                != canonical_json_sha256(linked_fold)
                or linked_association is None
                or result["association_break_manifest_sha256"]
                != canonical_json_sha256(linked_association)
                or difference_invalid
                or result["comparison_status"] != expected_status
                or not _is_reason_code_list(reasons)
                or (expected_status == "COMPLETE" and reasons)
                or (expected_status != "COMPLETE" and not reasons)
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_FOLD_RESULTS_INVALID",
                    path=f"$.fold_results[{index}]",
                    message="contains inconsistent lineage, loss, status, or reasons",
                )
            if expected_status != "COMPLETE":
                incomplete_fold_subjects.add(
                    f"{key[0]}/{key[1]}/{key[2]}"
                )
            fold_result_by_key[key] = result
        if tuple(fold_result_keys) != expected_comparison_keys:
            _issue(
                issues,
                code="RESULT_PACKAGE_FOLD_RESULTS_INVALID",
                path="$.fold_results",
                message="must follow the exact metric, decoder, seed order",
            )

    expected_estimand_keys = _estimand_keys(plan)
    estimand_keys: list[tuple[Any, Any]] = []
    estimands = package["estimands"]
    if not isinstance(estimands, list) or len(estimands) != 6:
        _issue(
            issues,
            code="RESULT_PACKAGE_ESTIMANDS_INVALID",
            path="$.estimands",
            message="must contain exactly six ordered estimands",
        )
    else:
        for index, item in enumerate(estimands):
            estimand = _closed_mapping(
                item,
                {
                    "metric_id",
                    "decoder_family",
                    "primary_status",
                    "primary_complete_seed_count",
                    "primary_macro_mean",
                    "control_status",
                    "control_complete_seed_count",
                    "control_macro_mean",
                    "interpretation_status",
                },
                path=f"$.estimands[{index}]",
                code="RESULT_PACKAGE_ESTIMANDS_INVALID",
                issues=issues,
            )
            if estimand is None:
                continue
            key = (estimand["metric_id"], estimand["decoder_family"])
            estimand_keys.append(key)
            relevant = [
                fold_result_by_key[(key[0], key[1], seed)]
                for seed in plan.development_seeds
                if (key[0], key[1], seed) in fold_result_by_key
            ]
            primary_values = [
                result["primary_difference"]
                for result in relevant
                if _is_finite_number(result["primary_difference"])
            ]
            control_values = [
                result["control_difference"]
                for result in relevant
                if _is_finite_number(result["control_difference"])
            ]
            primary_failed = any(
                result["M0"]["status"] == "FAILED"
                or result["M1"]["status"] == "FAILED"
                for result in relevant
            )
            control_failed = any(
                result["M0"]["status"] == "FAILED"
                or result["association_break_M1"]["status"] == "FAILED"
                for result in relevant
            )
            expected_primary_status = (
                "FAILED"
                if primary_failed
                else "COMPLETE"
                if len(primary_values) == 12
                else "ABSTAINED"
            )
            expected_control_status = (
                "FAILED"
                if control_failed
                else "COMPLETE"
                if len(control_values) == 12
                else "ABSTAINED"
            )
            expected_primary_mean = (
                sum(float(value) for value in primary_values) / 12
                if expected_primary_status == "COMPLETE"
                else None
            )
            expected_control_mean = (
                sum(float(value) for value in control_values) / 12
                if expected_control_status == "COMPLETE"
                else None
            )
            primary_mean = estimand["primary_macro_mean"]
            control_mean = estimand["control_macro_mean"]
            means_invalid = (
                (expected_primary_mean is None and primary_mean is not None)
                or (
                    expected_primary_mean is not None
                    and (
                        not _is_finite_number(primary_mean)
                        or not math.isclose(
                            float(primary_mean),
                            expected_primary_mean,
                            rel_tol=0.0,
                            abs_tol=1e-12,
                        )
                    )
                )
                or (expected_control_mean is None and control_mean is not None)
                or (
                    expected_control_mean is not None
                    and (
                        not _is_finite_number(control_mean)
                        or not math.isclose(
                            float(control_mean),
                            expected_control_mean,
                            rel_tol=0.0,
                            abs_tol=1e-12,
                        )
                    )
                )
            )
            if (
                estimand["primary_status"] != expected_primary_status
                or estimand["primary_complete_seed_count"]
                != len(primary_values)
                or estimand["control_status"] != expected_control_status
                or estimand["control_complete_seed_count"]
                != len(control_values)
                or estimand["interpretation_status"]
                != "NOT_ADJUDICATED_DEVELOPMENT_ONLY"
                or means_invalid
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_ESTIMANDS_INVALID",
                    path=f"$.estimands[{index}]",
                    message="must derive exactly from all available fold differences",
                )
        if tuple(estimand_keys) != expected_estimand_keys:
            _issue(
                issues,
                code="RESULT_PACKAGE_ESTIMANDS_INVALID",
                path="$.estimands",
                message="must follow the exact metric and decoder order",
            )

    failures = package["failures"]
    failure_subjects: set[str] = set()
    if not isinstance(failures, list):
        _issue(
            issues,
            code="RESULT_PACKAGE_FAILURES_INVALID",
            path="$.failures",
            message="must be an array",
        )
    else:
        for index, item in enumerate(failures):
            failure = _closed_mapping(
                item,
                {"scope", "subject_id", "code", "disposition"},
                path=f"$.failures[{index}]",
                code="RESULT_PACKAGE_FAILURES_INVALID",
                issues=issues,
            )
            if failure is None:
                continue
            if (
                failure["scope"] not in {"run", "seed", "fold", "estimand"}
                or not isinstance(failure["subject_id"], str)
                or not failure["subject_id"]
                or not isinstance(failure["code"], str)
                or not failure["code"]
                or failure["disposition"]
                not in {
                    "PRESERVED_NO_IMPUTATION",
                    "ABORTED",
                    "EXCLUDED_BY_PREREGISTRATION",
                }
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_FAILURES_INVALID",
                    path=f"$.failures[{index}]",
                    message="contains an invalid failure record",
                )
            if failure["scope"] == "fold":
                failure_subjects.add(failure["subject_id"])
        if not incomplete_fold_subjects <= failure_subjects:
            _issue(
                issues,
                code="RESULT_PACKAGE_FAILURES_INCOMPLETE",
                path="$.failures",
                message="must preserve every incomplete fold",
            )

    counterevidence = package["counterevidence"]
    nonpositive_keys: set[tuple[str, str, int]] = set()
    control_matched_keys: set[tuple[str, str, int]] = set()
    if not isinstance(counterevidence, list):
        _issue(
            issues,
            code="RESULT_PACKAGE_COUNTEREVIDENCE_INVALID",
            path="$.counterevidence",
            message="must be an array",
        )
    else:
        for index, item in enumerate(counterevidence):
            counter = _closed_mapping(
                item,
                {
                    "metric_id",
                    "decoder_family",
                    "heldout_seed",
                    "kind",
                    "value",
                    "interpretation",
                },
                path=f"$.counterevidence[{index}]",
                code="RESULT_PACKAGE_COUNTEREVIDENCE_INVALID",
                issues=issues,
            )
            if counter is None:
                continue
            key = (
                counter["metric_id"],
                counter["decoder_family"],
                counter["heldout_seed"],
            )
            linked = fold_result_by_key.get(key)
            kind = counter["kind"]
            value_field = (
                "primary_difference"
                if kind == "NONPOSITIVE_PRIMARY_DIFFERENCE"
                else "control_difference"
            )
            if (
                kind
                not in {
                    "NONPOSITIVE_PRIMARY_DIFFERENCE",
                    "CONTROL_MATCHED_OR_EXCEEDED_PRIMARY",
                }
                or linked is None
                or not _is_finite_number(counter["value"])
                or not _is_finite_number(linked.get(value_field))
                or not math.isclose(
                    float(counter["value"]),
                    float(linked[value_field]),
                    rel_tol=0.0,
                    abs_tol=1e-12,
                )
                or counter["interpretation"] != "PRESERVED_NOT_OVERRIDDEN"
            ):
                _issue(
                    issues,
                    code="RESULT_PACKAGE_COUNTEREVIDENCE_INVALID",
                    path=f"$.counterevidence[{index}]",
                    message="must link exactly to a preserved fold difference",
                )
            if kind == "NONPOSITIVE_PRIMARY_DIFFERENCE":
                nonpositive_keys.add(key)
                if _is_finite_number(counter["value"]) and counter["value"] > 0:
                    _issue(
                        issues,
                        code="RESULT_PACKAGE_COUNTEREVIDENCE_INVALID",
                        path=f"$.counterevidence[{index}].value",
                        message="must be nonpositive",
                    )
            elif kind == "CONTROL_MATCHED_OR_EXCEEDED_PRIMARY":
                control_matched_keys.add(key)
                if linked is not None and (
                    not _is_finite_number(linked["primary_difference"])
                    or float(linked["control_difference"])
                    < float(linked["primary_difference"])
                ):
                    _issue(
                        issues,
                        code="RESULT_PACKAGE_COUNTEREVIDENCE_INVALID",
                        path=f"$.counterevidence[{index}]",
                        message="control did not match or exceed primary",
                    )
    expected_nonpositive = {
        key
        for key, result in fold_result_by_key.items()
        if _is_finite_number(result["primary_difference"])
        and result["primary_difference"] <= 0
    }
    expected_control_matched = {
        key
        for key, result in fold_result_by_key.items()
        if _is_finite_number(result["primary_difference"])
        and _is_finite_number(result["control_difference"])
        and result["control_difference"] >= result["primary_difference"]
    }
    if (
        nonpositive_keys != expected_nonpositive
        or control_matched_keys != expected_control_matched
    ):
        _issue(
            issues,
            code="RESULT_PACKAGE_COUNTEREVIDENCE_INCOMPLETE",
            path="$.counterevidence",
            message="must preserve every nonpositive or control-matched fold",
        )

    if package["payload_policy"] != _PAYLOAD_POLICY:
        _issue(
            issues,
            code="RESULT_PACKAGE_PAYLOAD_POLICY_INVALID",
            path="$.payload_policy",
            message="must exclude raw and model payloads",
        )
    if package["claim_ceiling"] != _CLAIM_CEILING:
        _issue(
            issues,
            code="RESULT_PACKAGE_CLAIM_CEILING_INVALID",
            path="$.claim_ceiling",
            message="must retain the no-scientific-claim ceiling",
        )

    return ProtocolValidationReport(tuple(issues))


def validate_development_result_package(
    value: Any,
    *,
    repo_root: Path,
) -> ProtocolValidationReport:
    """Validate nested package data and fail closed on malformed shapes."""

    try:
        return _validate_development_result_package(value, repo_root=repo_root)
    except (IndexError, KeyError, OverflowError, TypeError, ValueError) as exc:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="RESULT_PACKAGE_SHAPE_INVALID",
                    path="$",
                    message=f"malformed nested package structure: {exc}",
                ),
            )
        )


def _git_state(repo_root: Path) -> tuple[str, bool]:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return head, not bool(status.strip())


def build_invented_development_result_fixture(
    repo_root: Path,
) -> dict[str, Any]:
    """Build the one full-cardinality B0.15 fixture from invented values only."""

    root = repo_root.resolve()
    contract = load_development_result_package_contract(root)
    plan = load_development_pilot_execution_plan(root)
    permutation = run_fold_local_permutation_mapping_conformance(root)
    head, source_tree_clean = _git_state(root)

    fold_row_counts = {
        "projection_shadow_fidelity": (242, 22),
        "local_geodesic_distortion": (242, 22),
        "distinguishability_collapse_rate": (88, 8),
    }
    seed_results = [
        {
            "seed": seed,
            "generation_receipt_sha256": _fixture_digest(
                f"invented-generation-receipt/{seed}"
            ),
            "matrix_status": "COMPLETE",
            "matrix_content_sha256": _fixture_digest(
                f"invented-matrix-content/{seed}"
            ),
            "reason_codes": [],
        }
        for seed in plan.development_seeds
    ]
    fold_manifests: list[dict[str, Any]] = []
    association_manifests: list[dict[str, Any]] = []
    for manifest in permutation.manifests:
        key = (
            f"{manifest.metric_id}/{manifest.decoder_family}/"
            f"{manifest.heldout_seed}"
        )
        training_count, holdout_count = fold_row_counts[manifest.metric_id]
        fold_manifests.append(
            {
                "metric_id": manifest.metric_id,
                "decoder_family": manifest.decoder_family,
                "heldout_seed": manifest.heldout_seed,
                "training_row_count": training_count,
                "holdout_row_count": holdout_count,
                "training_rows_sha256": _fixture_digest(
                    f"invented-training-rows/{key}"
                ),
                "holdout_rows_sha256": _fixture_digest(
                    f"invented-holdout-rows/{key}"
                ),
                "status": "COMPLETE",
            }
        )
        association_manifests.append(
            {
                "metric_id": manifest.metric_id,
                "decoder_family": manifest.decoder_family,
                "heldout_seed": manifest.heldout_seed,
                "mapping_sha256": canonical_json_sha256(
                    manifest.as_mapping()
                ),
                "value_lineage_sha256": _fixture_digest(
                    f"invented-association-value-lineage/{key}"
                ),
                "heldout_seed_used_as_source": False,
                "status": "COMPLETE",
            }
        )

    fold_results: list[dict[str, Any]] = []
    for index, key in enumerate(_comparison_keys(plan)):
        metric_id, decoder_family, heldout_seed = key
        metric_index = plan.structural_metrics.index(metric_id)
        decoder_index = plan.decoder_families.index(decoder_family)
        seed_index = plan.development_seeds.index(heldout_seed)
        m0_loss = round(
            1.0 + 0.2 * metric_index + 0.1 * decoder_index + 0.01 * seed_index,
            6,
        )
        injected_abstention = index == 0
        primary_difference = -0.01 if index == 1 else 0.03
        m1_loss = round(m0_loss - primary_difference, 6)
        control_difference = -0.02
        control_loss = round(m0_loss - control_difference, 6)
        fold_manifest = fold_manifests[index]
        association_manifest = association_manifests[index]
        fold_results.append(
            {
                "metric_id": metric_id,
                "decoder_family": decoder_family,
                "heldout_seed": heldout_seed,
                "fold_manifest_sha256": canonical_json_sha256(fold_manifest),
                "association_break_manifest_sha256": canonical_json_sha256(
                    association_manifest
                ),
                "M0": {"status": "COMPLETE", "loss": m0_loss},
                "M1": {
                    "status": "ABSTAINED" if injected_abstention else "COMPLETE",
                    "loss": None if injected_abstention else m1_loss,
                },
                "association_break_M1": {
                    "status": "COMPLETE",
                    "loss": control_loss,
                },
                "primary_difference": (
                    None if injected_abstention else primary_difference
                ),
                "control_difference": control_difference,
                "comparison_status": (
                    "ABSTAINED" if injected_abstention else "COMPLETE"
                ),
                "reason_codes": (
                    ["INVENTED_PRIMARY_M1_ABSTENTION_CONTROL"]
                    if injected_abstention
                    else []
                ),
            }
        )

    estimands: list[dict[str, Any]] = []
    for metric_id, decoder_family in _estimand_keys(plan):
        relevant = [
            result
            for result in fold_results
            if result["metric_id"] == metric_id
            and result["decoder_family"] == decoder_family
        ]
        primary_values = [
            result["primary_difference"]
            for result in relevant
            if result["primary_difference"] is not None
        ]
        control_values = [result["control_difference"] for result in relevant]
        estimands.append(
            {
                "metric_id": metric_id,
                "decoder_family": decoder_family,
                "primary_status": (
                    "COMPLETE" if len(primary_values) == 12 else "ABSTAINED"
                ),
                "primary_complete_seed_count": len(primary_values),
                "primary_macro_mean": (
                    round(sum(primary_values) / 12, 12)
                    if len(primary_values) == 12
                    else None
                ),
                "control_status": "COMPLETE",
                "control_complete_seed_count": 12,
                "control_macro_mean": round(sum(control_values) / 12, 12),
                "interpretation_status": "NOT_ADJUDICATED_DEVELOPMENT_ONLY",
            }
        )

    package: dict[str, Any] = {
        "schema_uri": RESULT_PACKAGE_SCHEMA_URI,
        "schema_version": "0.1",
        "package_id": "b0-15-invented-development-result-v0.1",
        "run_class": "INVENTED_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "run_identity": {
            "run_id": contract.fixture_run_id,
            "created_at_utc": contract.fixture_created_at_utc,
            "repository_commit": head,
            "source_tree_clean": source_tree_clean,
            "contract_digests": {
                "execution_plan_contract": file_sha256(
                    root / PILOT_EXECUTION_PLAN_RELATIVE_PATH
                ),
                "permutation_amendment_contract": file_sha256(
                    root / PERMUTATION_AMENDMENT_RELATIVE_PATH
                ),
                "result_package_contract": file_sha256(
                    root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH
                ),
                "result_package_schema": file_sha256(
                    root / RESULT_PACKAGE_SCHEMA_RELATIVE_PATH
                ),
            },
            "development_split_consumed": False,
            "reserved_splits_consumed": False,
        },
        "receipts": {
            name: {
                "status": "NOT_APPLICABLE_FIXTURE",
                "receipt_sha256": None,
                "details_sha256": None,
            }
            for name in ("environment", "provider", "authorization")
        },
        "seed_results": seed_results,
        "aggregate_rows": {
            "nominal_count": contract.aggregate_row_nominal_count,
            "observed_count": contract.aggregate_row_nominal_count,
            "status_counts": {
                "complete": contract.aggregate_row_nominal_count,
                "abstained": 0,
                "failed": 0,
            },
            "structural_missingness_counts": {
                "projection_shadow_fidelity": 0,
                "local_geodesic_distortion": 0,
                "distinguishability_collapse_rate": 336,
            },
            "lineage_manifest_sha256": _fixture_digest(
                "invented-aggregate-row-lineage"
            ),
            "content_sha256": _fixture_digest(
                "invented-aggregate-row-content"
            ),
        },
        "fold_manifests": fold_manifests,
        "association_break_manifests": association_manifests,
        "fold_results": fold_results,
        "estimands": estimands,
        "failures": [
            {
                "scope": "fold",
                "subject_id": (
                    "projection_shadow_fidelity/ridge_linear/1101"
                ),
                "code": "INVENTED_PRIMARY_M1_ABSTENTION_CONTROL",
                "disposition": "PRESERVED_NO_IMPUTATION",
            }
        ],
        "counterevidence": [
            {
                "metric_id": "projection_shadow_fidelity",
                "decoder_family": "ridge_linear",
                "heldout_seed": 1102,
                "kind": "NONPOSITIVE_PRIMARY_DIFFERENCE",
                "value": -0.01,
                "interpretation": "PRESERVED_NOT_OVERRIDDEN",
            }
        ],
        "payload_policy": dict(_PAYLOAD_POLICY),
        "claim_ceiling": dict(_CLAIM_CEILING),
    }
    report = validate_development_result_package(package, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise AssertionError(f"invented B0.15 fixture is invalid: {rendered}")
    return package


def _canonical_result_bytes(package: Mapping[str, Any]) -> bytes:
    return (
        json.dumps(
            package,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def write_invented_development_result_fixture(
    package: Mapping[str, Any],
    output_root: Path,
    *,
    repo_root: Path,
) -> ResultPackageWriteReceipt:
    """Atomically publish only the exact invented fixture outside the repo."""

    root = repo_root.resolve()
    contract = load_development_result_package_contract(root)
    if contract.execution_authority != (
        "INVENTED_RESULT_PACKAGE_SCHEMA_AND_EXTERNAL_WRITER_CONFORMANCE_ONLY"
    ):
        raise ResultPackageAuthorizationError(
            "B0.15 does not authorize result-package writing"
        )
    report = validate_development_result_package(package, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ResultPackageAuthorizationError(
            f"invalid B0.15 result package: {rendered}"
        )
    if (
        package.get("run_class") != "INVENTED_CONFORMANCE_FIXTURE"
        or package.get("fixture_id") != contract.fixture_id
    ):
        raise ResultPackageAuthorizationError(
            "B0.15 cannot write a development-pilot result"
        )
    supplied_root = Path(output_root)
    if supplied_root.is_symlink():
        raise ResultPackageAuthorizationError(
            "B0.15 output root must not be a symbolic link"
        )
    try:
        external_root = supplied_root.resolve(strict=True)
    except OSError as exc:
        raise ResultPackageAuthorizationError(
            "B0.15 output root must already exist"
        ) from exc
    if not external_root.is_dir():
        raise ResultPackageAuthorizationError(
            "B0.15 output root must be an existing directory"
        )
    try:
        external_root.relative_to(root)
    except ValueError:
        pass
    else:
        raise ResultPackageAuthorizationError(
            "B0.15 writes are allowed only outside the repository"
        )

    destination = external_root / contract.output_filename
    if destination.exists() or destination.is_symlink():
        raise ResultPackageAuthorizationError(
            "B0.15 refuses to overwrite an existing destination"
        )
    expected_fixture = build_invented_development_result_fixture(root)
    if canonical_json_sha256(package) != canonical_json_sha256(expected_fixture):
        raise ResultPackageAuthorizationError(
            "B0.15 may write only the exact deterministic invented fixture"
        )
    payload = _canonical_result_bytes(package)
    expected_sha256 = hashlib.sha256(payload).hexdigest()
    descriptor = -1
    temporary_path: Path | None = None
    published = False
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{contract.output_filename}.",
            suffix=".tmp",
            dir=external_root,
        )
        temporary_path = Path(temporary_name)
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = -1
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary_path, destination)
        published = True
        temporary_path.unlink()
        temporary_path = None
        directory_descriptor = os.open(external_root, os.O_RDONLY)
        try:
            os.fsync(directory_descriptor)
        finally:
            os.close(directory_descriptor)
        actual_payload = destination.read_bytes()
        actual_sha256 = hashlib.sha256(actual_payload).hexdigest()
        if actual_payload != payload or actual_sha256 != expected_sha256:
            destination.unlink(missing_ok=True)
            published = False
            raise ResultPackageAuthorizationError(
                "B0.15 post-publish verification failed"
            )
    except FileExistsError as exc:
        raise ResultPackageAuthorizationError(
            "B0.15 refuses to overwrite an existing destination"
        ) from exc
    except OSError as exc:
        if published:
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass
            published = False
        raise ResultPackageAuthorizationError(
            "B0.15 atomic publication failed before verified completion"
        ) from exc
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    return ResultPackageWriteReceipt(
        fixture_id=contract.fixture_id,
        destination=str(destination),
        content_sha256=expected_sha256,
        byte_count=len(payload),
        atomic_no_clobber_publish=published,
        post_publish_verified=True,
        evidence_class=contract.evidence_class,
        scientific_claim_ready=False,
    )
