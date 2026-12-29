"""Read-only MC_Maze_Small (DANDI:000140) readiness probe and NWB adapter scaffold.

Strict safety & governance invariants:
- NEVER mutates ``neural-observatory-data``.
- NEVER opens or inspects any ``reserved_test_no_analysis`` asset
  (specifically refuses ``sub-Jenkins_ses-small_desc-test_ecephys.nwb``).
- Inspects only committed metadata, DANDI JSON metadata, runtime HDF5/NWB
  library availability, and (when explicitly requested) the 16-byte HDF5
  superblock header of the ``development_calibration`` train NWB container.
- Grants ZERO empirical, clinical, or confirmatory claim authority.
"""

from __future__ import annotations

from dataclasses import dataclass
import importlib.util
import json
from pathlib import Path
from typing import Any, Mapping

from .datasets import (
    DatasetAsset,
    load_bci_dataset_manifest,
)
from .metrics import canonical_json_sha256


MC_MAZE_SMALL_DATASET_ID = "nlb-mc-maze-small"
ALLOWED_DEVELOPMENT_SPLIT_ROLE = "development_calibration"
HDF5_MAGIC = b"\x89HDF\r\n\x1a\n"
B0_22_SIGN_OFF_CHECKLIST_RELATIVE_PATH = Path(
    "protocols/b0/b0-22-mc-maze-small-ten-decision-sign-off-checklist-v0.1.json"
)
B0_22_SIGN_OFF_DECISION_COUNT = 10
B0_22_SIGN_OFF_RECEIPT_FIELDS = (
    "receiptId",
    "recordType",
    "sourceRepository",
    "sourceRevision",
    "receiptSha256",
    "evidenceStage",
    "evidenceStageCeiling",
    "gateVerdict",
    "summary",
)


def validate_b0_22_sign_off_checklist(value: Any) -> list[str]:
    """Validate the owner-facing B0.22 / MC_Maze_Small ten-decision checklist.

    Read-only structural validation: computes the content digest, enforces
    the blocked E0/decision-required posture, exact ten-decision roster, and
    the future OFS/InvariantComputer flow contract. Grants no authority.
    """
    errors: list[str] = []
    if not isinstance(value, Mapping):
        return ["B0_22_CHECKLIST_TYPE: checklist must be an object"]
    recorded = value.get("content_sha256")
    body = {key: item for key, item in value.items() if key != "content_sha256"}
    try:
        computed = canonical_json_sha256(body)
    except (TypeError, ValueError) as exc:
        computed = ""
        errors.append(f"B0_22_CHECKLIST_ENCODING: {exc}")
    if not isinstance(recorded, str) or recorded != computed:
        errors.append(
            f"B0_22_CHECKLIST_DIGEST: expected={recorded} actual={computed}"
        )
    if value.get("status") != "DECISION_REQUIRED":
        errors.append("B0_22_CHECKLIST_STATUS: must be DECISION_REQUIRED")
    if value.get("evidence_stage") != "E0":
        errors.append("B0_22_CHECKLIST_EVIDENCE: must be E0 only")
    if value.get("all_authorization_flags_false") is not True:
        errors.append("B0_22_CHECKLIST_AUTH: all_authorization_flags_false must be true")
    if value.get("dataset_split_consumed") is not False:
        errors.append("B0_22_CHECKLIST_SPLIT: dataset_split_consumed must be false")
    gate = value.get("current_gate")
    if not isinstance(gate, Mapping):
        errors.append("B0_22_CHECKLIST_GATE: current_gate is required")
    else:
        flags = gate.get("authorization_flags")
        if not isinstance(flags, Mapping) or not flags or any(
            flag is not False for flag in flags.values()
        ):
            errors.append("B0_22_CHECKLIST_AUTH: every authorization flag must be false")
        if gate.get("readiness_status") != "DECISION_REQUIRED":
            errors.append("B0_22_CHECKLIST_GATE: readiness_status drifted")
        if gate.get("development_split_consumed") is not False:
            errors.append("B0_22_CHECKLIST_SPLIT: development split consumed flag drifted")
        if gate.get("reserved_splits_consumed") is not False:
            errors.append("B0_22_CHECKLIST_SPLIT: reserved split consumed flag drifted")

    decisions = value.get("decisions")
    if not isinstance(decisions, list) or len(decisions) != B0_22_SIGN_OFF_DECISION_COUNT:
        errors.append(
            "B0_22_CHECKLIST_DECISIONS: exactly ten decisions are required"
        )
    else:
        expected_ids = [f"D{index}" for index in range(1, 11)]
        observed_ids = [
            item.get("decision_id") if isinstance(item, Mapping) else None
            for item in decisions
        ]
        if observed_ids != expected_ids:
            errors.append("B0_22_CHECKLIST_DECISIONS: decision IDs must be D1..D10")
        required_keys = (
            "decision_id",
            "decision_key",
            "unresolved_decision_id",
            "question",
            "options_fields",
            "recommended_default",
            "blocking_consequence",
            "recorded_in",
        )
        for item in decisions:
            if not isinstance(item, Mapping):
                errors.append("B0_22_CHECKLIST_DECISIONS: decision must be an object")
                continue
            for key in required_keys:
                if not item.get(key):
                    errors.append(
                        f"B0_22_CHECKLIST_DECISIONS: {item.get('decision_id')} missing {key}"
                    )
            options = item.get("options_fields")
            if not isinstance(options, list) or not all(
                isinstance(option, str) and option for option in options
            ):
                errors.append(
                    f"B0_22_CHECKLIST_DECISIONS: {item.get('decision_id')} options_fields invalid"
                )
            recorded_in = item.get("recorded_in")
            if not isinstance(recorded_in, Mapping) or not {
                "b0_22_contract_path",
                "b0_22_contract_fields",
                "b0_22_design_schema_path",
                "prospective_decision_schema_path",
            }.issubset(recorded_in):
                errors.append(
                    f"B0_22_CHECKLIST_DECISIONS: {item.get('decision_id')} recorded_in incomplete"
                )

    dataset = value.get("mc_maze_small")
    if not isinstance(dataset, Mapping):
        errors.append("B0_22_CHECKLIST_DATASET: mc_maze_small is required")
    else:
        if dataset.get("dataset_id") != MC_MAZE_SMALL_DATASET_ID:
            errors.append("B0_22_CHECKLIST_DATASET: dataset_id drifted")
        if dataset.get("development_split_consumed") is not False:
            errors.append("B0_22_CHECKLIST_SPLIT: development split consumed flag drifted")
        if dataset.get("reserved_splits_consumed") is not False:
            errors.append("B0_22_CHECKLIST_SPLIT: reserved split consumed flag drifted")
        for asset_key in (
            "development_calibration_asset",
            "reserved_test_asset",
        ):
            asset = dataset.get(asset_key)
            if not isinstance(asset, Mapping) or (
                asset.get("payload_opened") is not False
                or asset.get("analysis_authorized") is not False
            ):
                errors.append(
                    f"B0_22_CHECKLIST_DATASET: {asset_key} must remain unopened and unauthorized"
                )

    flow = value.get("flow_contract")
    if not isinstance(flow, Mapping):
        errors.append("B0_22_CHECKLIST_FLOW: flow_contract is required")
    else:
        if flow.get("ofs_record_type") != "OSTERTomographyReceipt":
            errors.append("B0_22_CHECKLIST_FLOW: OFS record type must be OSTERTomographyReceipt")
        if flow.get("ofs_claim_rung_ceiling") != "E1" or flow.get("ceiling") != "E1":
            errors.append("B0_22_CHECKLIST_FLOW: ceiling must be E1")
        if flow.get("authority_state") != "NO_AUTHORITY":
            errors.append("B0_22_CHECKLIST_FLOW: authority_state must be NO_AUTHORITY")
        if flow.get("schema_changes_required") is not False:
            errors.append("B0_22_CHECKLIST_FLOW: schema_changes_required must be false")
        if flow.get("scientific_claim_ready") is not False:
            errors.append("B0_22_CHECKLIST_FLOW: scientific_claim_ready must be false")
        bundle = flow.get("invariantcomputer_bundle")
        if not isinstance(bundle, Mapping):
            errors.append("B0_22_CHECKLIST_FLOW: invariantcomputer_bundle is required")
        else:
            if bundle.get("schema_version") != "neural-atlas-bundle.v1":
                errors.append("B0_22_CHECKLIST_FLOW: bundle schema drifted")
            if bundle.get("authority_state") != "NO_AUTHORITY":
                errors.append("B0_22_CHECKLIST_FLOW: bundle authority must be NO_AUTHORITY")
            if (
                bundle.get("execution_authorized") is not False
                or bundle.get("raw_payloads_included") is not False
            ):
                errors.append("B0_22_CHECKLIST_FLOW: bundle must not authorize or embed raw payloads")
            if bundle.get("record_type_ceiling") != "E1":
                errors.append("B0_22_CHECKLIST_FLOW: bundle record ceiling must be E1")
            fields = bundle.get("receipt_fields")
            observed_names = (
                tuple(field.get("name") for field in fields if isinstance(field, Mapping))
                if isinstance(fields, list)
                else ()
            )
            if observed_names != B0_22_SIGN_OFF_RECEIPT_FIELDS:
                errors.append(
                    "B0_22_CHECKLIST_FLOW: receipt field roster must match neural-atlas-bundle.v1"
                )
    return errors


class McMazeSmallFirewallError(ValueError):
    """Raised when an operation attempts to access a reserved or non-development asset."""


class MissingNwbDependencyError(RuntimeError):
    """Raised when NWB/HDF5 parsing is requested without h5py or pynwb installed."""


@dataclass(frozen=True, slots=True)
class McMazeSmallReadinessReport:
    dataset_id: str
    source_identifier: str
    version: str
    boundary: str
    scientific_claim_authority: str
    data_root_present: bool
    development_asset_path: str
    development_asset_present: bool
    development_asset_size_bytes: int | None
    reserved_test_asset_blocked: bool
    hdf5_magic_verified: bool
    hdf5_superblock_version: int | None
    dandi_metadata_present: bool
    dandi_variables_measured: tuple[str, ...]
    runtime_dependencies: dict[str, bool]
    adapter_ready_to_parse_nwb: bool
    recommended_next_step: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "source_identifier": self.source_identifier,
            "version": self.version,
            "boundary": self.boundary,
            "scientific_claim_authority": self.scientific_claim_authority,
            "data_root_present": self.data_root_present,
            "development_asset_path": self.development_asset_path,
            "development_asset_present": self.development_asset_present,
            "development_asset_size_bytes": self.development_asset_size_bytes,
            "reserved_test_asset_blocked": self.reserved_test_asset_blocked,
            "hdf5_magic_verified": self.hdf5_magic_verified,
            "hdf5_superblock_version": self.hdf5_superblock_version,
            "dandi_metadata_present": self.dandi_metadata_present,
            "dandi_variables_measured": list(self.dandi_variables_measured),
            "runtime_dependencies": dict(self.runtime_dependencies),
            "adapter_ready_to_parse_nwb": self.adapter_ready_to_parse_nwb,
            "recommended_next_step": self.recommended_next_step,
        }


def assert_allowed_mc_maze_small_asset(asset: DatasetAsset) -> None:
    """Fail closed if an asset is not the MC_Maze_Small development_calibration file."""

    if asset.dataset_id != MC_MAZE_SMALL_DATASET_ID:
        raise McMazeSmallFirewallError(
            f"expected dataset_id={MC_MAZE_SMALL_DATASET_ID!r}, got {asset.dataset_id!r}"
        )
    if asset.split_role != ALLOWED_DEVELOPMENT_SPLIT_ROLE:
        raise McMazeSmallFirewallError(
            f"split firewall blocked asset {asset.source_path!r} with role={asset.split_role!r}"
        )
    if "desc-test" in asset.source_path or "desc-test" in asset.acquisition_path:
        raise McMazeSmallFirewallError(
            f"split firewall blocked test-labeled asset {asset.source_path!r}"
        )


def _runtime_nwb_dependencies() -> dict[str, bool]:
    return {
        name: importlib.util.find_spec(name) is not None
        for name in ("h5py", "pynwb", "numpy")
    }


def probe_mc_maze_small_readiness(
    repo_root: Path,
    *,
    data_root: Path | None = None,
    verify_hdf5_header: bool = True,
) -> McMazeSmallReadinessReport:
    """Perform a strictly read-only readiness probe for MC_Maze_Small development data."""

    root = repo_root.resolve()
    manifest = load_bci_dataset_manifest(root)
    candidate = next(
        item
        for item in manifest.datasets
        if item.dataset_id == MC_MAZE_SMALL_DATASET_ID
    )
    mc_assets = [
        asset
        for asset in manifest.assets
        if asset.dataset_id == MC_MAZE_SMALL_DATASET_ID
    ]
    dev_assets = [
        asset
        for asset in mc_assets
        if asset.split_role == ALLOWED_DEVELOPMENT_SPLIT_ROLE
    ]
    reserved_assets = [
        asset
        for asset in mc_assets
        if asset.split_role != ALLOWED_DEVELOPMENT_SPLIT_ROLE
    ]
    if len(dev_assets) != 1 or not reserved_assets:
        raise McMazeSmallFirewallError(
            "unexpected MC_Maze_Small asset split layout in committed manifest"
        )
    dev_asset = dev_assets[0]
    assert_allowed_mc_maze_small_asset(dev_asset)

    resolved_data_root = (
        (root.parent / "neural-observatory-data" / "public-candidates").resolve()
        if data_root is None
        else data_root.expanduser().resolve()
    )
    data_root_present = resolved_data_root.is_dir()
    dev_file = resolved_data_root / dev_asset.acquisition_path
    dev_present = dev_file.is_file()
    dev_size = dev_file.stat().st_size if dev_present else None

    hdf5_magic_verified = False
    hdf5_superblock_version: int | None = None
    if verify_hdf5_header and dev_present:
        with dev_file.open("rb") as handle:
            header = handle.read(16)
        if len(header) >= 9 and header[:8] == HDF5_MAGIC:
            hdf5_magic_verified = True
            hdf5_superblock_version = int(header[8])

    dandi_meta_path = (
        resolved_data_root
        / "metadata"
        / "dandi"
        / "000140"
        / candidate.version
        / "metadata.json"
    )
    dandi_meta_present = dandi_meta_path.is_file()
    variables_measured: tuple[str, ...] = ()
    if dandi_meta_present:
        meta = json.loads(dandi_meta_path.read_text(encoding="utf-8"))
        raw_vars = meta.get("assetsSummary", {}).get("variableMeasured", [])
        if isinstance(raw_vars, list):
            variables_measured = tuple(str(v) for v in raw_vars)

    deps = _runtime_nwb_dependencies()
    can_parse = bool(dev_present and (deps["h5py"] or deps["pynwb"]))
    if not dev_present:
        next_step = (
            "Locate outside-Git neural-observatory-data/public-candidates root "
            "containing the development_calibration MC_Maze_Small NWB file."
        )
    elif not can_parse:
        next_step = (
            "Install h5py (and optionally pynwb) into an isolated analysis venv "
            "to parse binned unit spike trains and hand velocity kinematics from "
            "sub-Jenkins_ses-small_desc-train_behavior+ecephys.nwb (28 MB, HDF5 verified)."
        )
    else:
        next_step = (
            "Ready to extract development_calibration spike/kinematic arrays via "
            "load_mc_maze_small_development_session() under a dedicated B2 adapter."
        )

    return McMazeSmallReadinessReport(
        dataset_id=candidate.dataset_id,
        source_identifier=candidate.source_identifier,
        version=candidate.version,
        boundary="READ_ONLY_METADATA_AND_HEADER_PROBE_ONLY",
        scientific_claim_authority="NONE",
        data_root_present=data_root_present,
        development_asset_path=dev_asset.acquisition_path,
        development_asset_present=dev_present,
        development_asset_size_bytes=dev_size,
        reserved_test_asset_blocked=True,
        hdf5_magic_verified=hdf5_magic_verified,
        hdf5_superblock_version=hdf5_superblock_version,
        dandi_metadata_present=dandi_meta_present,
        dandi_variables_measured=variables_measured,
        runtime_dependencies=deps,
        adapter_ready_to_parse_nwb=can_parse,
        recommended_next_step=next_step,
    )


def inspect_mc_maze_small_nwb_schema(
    repo_root: Path,
    *,
    data_root: Path | None = None,
) -> dict[str, Any]:
    """Inspect top-level HDF5 groups of the MC_Maze_Small development file when h5py is available.

    Refuses any reserved test file fail-closed and raises
    ``MissingNwbDependencyError`` cleanly when ``h5py`` is not installed.
    """

    report = probe_mc_maze_small_readiness(
        repo_root, data_root=data_root, verify_hdf5_header=True
    )
    if not report.development_asset_present:
        raise FileNotFoundError(
            f"MC_Maze_Small development file not found: {report.development_asset_path}"
        )
    if not report.runtime_dependencies.get("h5py", False):
        raise MissingNwbDependencyError(
            "h5py is not installed in the active Python environment; install "
            "h5py (or pynwb) in an isolated venv to inspect NWB HDF5 datasets."
        )
    import h5py  # type: ignore[import-not-found]

    resolved_data_root = (
        (repo_root.resolve().parent / "neural-observatory-data" / "public-candidates").resolve()
        if data_root is None
        else data_root.expanduser().resolve()
    )
    dev_file = resolved_data_root / report.development_asset_path
    groups: dict[str, list[str]] = {}
    with h5py.File(dev_file, "r") as handle:
        for top_key in sorted(handle.keys()):
            obj = handle[top_key]
            if hasattr(obj, "keys"):
                groups[top_key] = sorted(str(k) for k in obj.keys())
            else:
                groups[top_key] = [f"dataset:{getattr(obj, 'shape', None)}"]
    return {
        "dataset_id": MC_MAZE_SMALL_DATASET_ID,
        "asset_path": report.development_asset_path,
        "split_role": ALLOWED_DEVELOPMENT_SPLIT_ROLE,
        "top_level_groups": groups,
    }
