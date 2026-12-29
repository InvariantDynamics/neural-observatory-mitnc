"""B0.1 observer-surface protocol records and fail-closed validation."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import os
from pathlib import Path
from typing import Any, TypeVar


PROTOCOL_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "observer-surface-protocol-v0.1.schema.json"
)
SPLIT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "split-manifest-v0.1.schema.json"
)
PROTOCOL_RELATIVE_PATH = Path("protocols/b0/observer-surface-protocol-v0.1.json")
SPLIT_RELATIVE_PATH = Path("protocols/b0/split-manifest-v0.1.json")


class SplitRole(str, Enum):
    DEVELOPMENT = "development"
    CALIBRATION = "calibration"
    PRIMARY = "primary"
    REPLICATION = "replication"


class ClaimCeiling(str, Enum):
    SYNTHETIC_ORACLE_FAMILY_ONLY = "SYNTHETIC_ORACLE_FAMILY_ONLY"


class ExecutionAuthority(str, Enum):
    CONTRACT_ONLY_NO_DATA_GENERATION = "CONTRACT_ONLY_NO_DATA_GENERATION"


@dataclass(frozen=True, slots=True)
class ProtocolIssue:
    code: str
    path: str
    message: str

    def render(self) -> str:
        return f"{self.code} {self.path}: {self.message}"


@dataclass(frozen=True, slots=True)
class ProtocolValidationReport:
    issues: tuple[ProtocolIssue, ...] = ()

    @property
    def valid(self) -> bool:
        return not self.issues

    @property
    def codes(self) -> tuple[str, ...]:
        return tuple(issue.code for issue in self.issues)


@dataclass(frozen=True, slots=True)
class SplitPartition:
    seeds: tuple[int, ...]
    allowed_operations: tuple[str, ...]
    requires_explicit_authorization: bool
    consumed: bool


@dataclass(frozen=True, slots=True)
class SplitManifest:
    schema_uri: str
    schema_version: str
    manifest_id: str
    status: str
    unit: str
    partitions: tuple[tuple[SplitRole, SplitPartition], ...]
    execution_state: str

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "SplitManifest":
        splits = value["splits"]
        partitions = tuple(
            (
                role,
                SplitPartition(
                    seeds=tuple(splits[role.value]["seeds"]),
                    allowed_operations=tuple(
                        splits[role.value]["allowed_operations"]
                    ),
                    requires_explicit_authorization=splits[role.value][
                        "requires_explicit_authorization"
                    ],
                    consumed=splits[role.value]["consumed"],
                ),
            )
            for role in SplitRole
        )
        return cls(
            schema_uri=value["schema_uri"],
            schema_version=value["schema_version"],
            manifest_id=value["manifest_id"],
            status=value["status"],
            unit=value["unit"],
            partitions=partitions,
            execution_state=value["execution_state"],
        )


@dataclass(frozen=True, slots=True)
class DegradationSpec:
    kind: str
    parameter: str
    levels: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class HypothesisSpec:
    primary_question: str
    target_outcome: str
    direction: str


@dataclass(frozen=True, slots=True)
class SyntheticSystemSpec:
    family_id: str
    state_dimension: int
    task_dimension: int
    ground_truth_available: bool
    observation_operators_known: bool
    blind_sets_known: bool


@dataclass(frozen=True, slots=True)
class MeasurementSpec:
    structural_metrics: tuple[str, ...]
    measurement_baselines: tuple[str, ...]
    decoder_outcome: str


@dataclass(frozen=True, slots=True)
class DecoderPolicy:
    baselines: tuple[str, ...]
    hyperparameter_selection_split: str
    threshold_selection_split: str
    primary_refit: bool


@dataclass(frozen=True, slots=True)
class DecisionRule:
    test: str
    cluster_unit: str
    multiplicity_control: str
    familywise_alpha: float
    success_criterion: str
    failure_criterion: str
    abstain_on: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SplitManifestRef:
    path: str
    sha256: str


@dataclass(frozen=True, slots=True)
class ObserverSurfaceProtocol:
    schema_uri: str
    schema_version: str
    protocol_id: str
    status: str
    phase: str
    hypothesis: HypothesisSpec
    synthetic_system: SyntheticSystemSpec
    frame_unit: str
    degradations: tuple[DegradationSpec, ...]
    measurements: MeasurementSpec
    decoder_policy: DecoderPolicy
    decision_rule: DecisionRule
    split_manifest: SplitManifestRef
    claim_ceiling: ClaimCeiling
    execution_authority: ExecutionAuthority

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "ObserverSurfaceProtocol":
        hypothesis = value["hypothesis"]
        system = value["synthetic_system"]
        observer = value["observer_family"]
        measurements = value["measurements"]
        decoder = value["decoder_policy"]
        decision = value["decision_rule"]
        split_ref = value["split_manifest"]
        return cls(
            schema_uri=value["schema_uri"],
            schema_version=value["schema_version"],
            protocol_id=value["protocol_id"],
            status=value["status"],
            phase=value["phase"],
            hypothesis=HypothesisSpec(**hypothesis),
            synthetic_system=SyntheticSystemSpec(**system),
            frame_unit=observer["frame_unit"],
            degradations=tuple(
                DegradationSpec(
                    kind=item["kind"],
                    parameter=item["parameter"],
                    levels=tuple(float(level) for level in item["levels"]),
                )
                for item in observer["degradations"]
            ),
            measurements=MeasurementSpec(
                structural_metrics=tuple(measurements["structural_metrics"]),
                measurement_baselines=tuple(
                    measurements["measurement_baselines"]
                ),
                decoder_outcome=measurements["decoder_outcome"],
            ),
            decoder_policy=DecoderPolicy(
                baselines=tuple(decoder["baselines"]),
                hyperparameter_selection_split=decoder[
                    "hyperparameter_selection_split"
                ],
                threshold_selection_split=decoder["threshold_selection_split"],
                primary_refit=decoder["primary_refit"],
            ),
            decision_rule=DecisionRule(
                test=decision["test"],
                cluster_unit=decision["cluster_unit"],
                multiplicity_control=decision["multiplicity_control"],
                familywise_alpha=float(decision["familywise_alpha"]),
                success_criterion=decision["success_criterion"],
                failure_criterion=decision["failure_criterion"],
                abstain_on=tuple(decision["abstain_on"]),
            ),
            split_manifest=SplitManifestRef(**split_ref),
            claim_ceiling=ClaimCeiling(value["claim_ceiling"]),
            execution_authority=ExecutionAuthority(value["execution_authority"]),
        )


def _issue(issues: list[ProtocolIssue], code: str, path: str, message: str) -> None:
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
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        _issue(
            issues,
            code,
            path,
            f"closed keys required; missing={missing} extra={extra}",
        )
        return False
    return True


def _string_list(value: Any) -> tuple[str, ...] | None:
    if not isinstance(value, list) or not value:
        return None
    if not all(isinstance(item, str) and item for item in value):
        return None
    if len(value) != len(set(value)):
        return None
    return tuple(value)


def _load_json_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def file_sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def validate_split_manifest(value: Any) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    root_keys = {
        "schema_uri",
        "schema_version",
        "manifest_id",
        "status",
        "unit",
        "splits",
        "execution_state",
    }
    if not _exact_keys(value, root_keys, "$", "SPLIT_KEYS", issues):
        return ProtocolValidationReport(tuple(issues))

    if value["schema_uri"] != SPLIT_SCHEMA_URI:
        _issue(issues, "SPLIT_SCHEMA_URI", "$.schema_uri", "unexpected schema URI")
    if value["schema_version"] != "0.1":
        _issue(issues, "SPLIT_SCHEMA_VERSION", "$.schema_version", "must be 0.1")
    if not isinstance(value["manifest_id"], str) or not value["manifest_id"]:
        _issue(issues, "SPLIT_ID", "$.manifest_id", "must be a non-empty string")
    if value["status"] != "FROZEN_CONTRACT":
        _issue(issues, "SPLIT_STATUS", "$.status", "must be FROZEN_CONTRACT")
    if value["unit"] != "synthetic_system_seed":
        _issue(issues, "SPLIT_UNIT", "$.unit", "must be synthetic_system_seed")
    if value["execution_state"] != "UNCONSUMED_CONTRACT_ONLY":
        _issue(
            issues,
            "SPLIT_EXECUTION_STATE",
            "$.execution_state",
            "reserved support must remain unconsumed and contract-only",
        )

    split_value = value["splits"]
    split_names = {role.value for role in SplitRole}
    if not _exact_keys(
        split_value, split_names, "$.splits", "SPLIT_ROLE_COVERAGE", issues
    ):
        return ProtocolValidationReport(tuple(issues))

    expected_operations = {
        SplitRole.DEVELOPMENT: ("fit", "debug", "select_model_family"),
        SplitRole.CALIBRATION: ("select_threshold", "freeze_decision_rule"),
        SplitRole.PRIMARY: ("score_once",),
        SplitRole.REPLICATION: ("score_once_after_primary",),
    }
    expected_authorization = {
        SplitRole.DEVELOPMENT: False,
        SplitRole.CALIBRATION: False,
        SplitRole.PRIMARY: True,
        SplitRole.REPLICATION: True,
    }
    partition_keys = {
        "seeds",
        "allowed_operations",
        "requires_explicit_authorization",
        "consumed",
    }
    seed_owner: dict[int, SplitRole] = {}
    for role in SplitRole:
        path = f"$.splits.{role.value}"
        partition = split_value[role.value]
        if not _exact_keys(
            partition, partition_keys, path, "SPLIT_PARTITION_KEYS", issues
        ):
            continue
        seeds = partition["seeds"]
        if (
            not isinstance(seeds, list)
            or not seeds
            or not all(
                isinstance(seed, int) and not isinstance(seed, bool) and seed >= 0
                for seed in seeds
            )
            or len(seeds) != len(set(seeds))
        ):
            _issue(
                issues,
                "SPLIT_SEEDS_INVALID",
                f"{path}.seeds",
                "must be a non-empty unique list of nonnegative integers",
            )
        else:
            for seed in seeds:
                if seed in seed_owner:
                    _issue(
                        issues,
                        "SPLIT_SEED_OVERLAP",
                        f"{path}.seeds",
                        f"seed {seed} is already reserved by {seed_owner[seed].value}",
                    )
                else:
                    seed_owner[seed] = role

        operations = _string_list(partition["allowed_operations"])
        if operations != expected_operations[role]:
            _issue(
                issues,
                "SPLIT_OPERATION_INVALID",
                f"{path}.allowed_operations",
                f"must equal {list(expected_operations[role])}",
            )
        if (
            not isinstance(partition["requires_explicit_authorization"], bool)
            or partition["requires_explicit_authorization"]
            is not expected_authorization[role]
        ):
            _issue(
                issues,
                "SPLIT_AUTHORIZATION_INVALID",
                f"{path}.requires_explicit_authorization",
                f"must be {expected_authorization[role]}",
            )
        if partition["consumed"] is not False:
            _issue(
                issues,
                "SPLIT_CONSUMED",
                f"{path}.consumed",
                "B0.1 must not consume any split",
            )
    return ProtocolValidationReport(tuple(issues))


def validate_observer_surface_protocol(
    value: Any,
    *,
    repo_root: Path | None = None,
    split_manifest: Mapping[str, Any] | None = None,
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    root_keys = {
        "schema_uri",
        "schema_version",
        "protocol_id",
        "status",
        "phase",
        "hypothesis",
        "synthetic_system",
        "observer_family",
        "measurements",
        "decoder_policy",
        "decision_rule",
        "split_manifest",
        "claim_ceiling",
        "execution_authority",
    }
    if not _exact_keys(value, root_keys, "$", "PROTOCOL_KEYS", issues):
        return ProtocolValidationReport(tuple(issues))

    exact_scalars = (
        ("schema_uri", PROTOCOL_SCHEMA_URI, "PROTOCOL_SCHEMA_URI"),
        ("schema_version", "0.1", "PROTOCOL_SCHEMA_VERSION"),
        ("status", "FROZEN_CONTRACT", "PROTOCOL_STATUS"),
        ("phase", "B0.1_CONTRACT_ONLY", "PROTOCOL_PHASE"),
        (
            "claim_ceiling",
            ClaimCeiling.SYNTHETIC_ORACLE_FAMILY_ONLY.value,
            "CLAIM_CEILING_INVALID",
        ),
        (
            "execution_authority",
            ExecutionAuthority.CONTRACT_ONLY_NO_DATA_GENERATION.value,
            "EXECUTION_AUTHORITY_INVALID",
        ),
    )
    for field, expected, code in exact_scalars:
        if value[field] != expected:
            _issue(issues, code, f"$.{field}", f"must be {expected}")
    if not isinstance(value["protocol_id"], str) or not value["protocol_id"]:
        _issue(
            issues, "PROTOCOL_ID", "$.protocol_id", "must be a non-empty string"
        )

    hypothesis = value["hypothesis"]
    if _exact_keys(
        hypothesis,
        {"primary_question", "target_outcome", "direction"},
        "$.hypothesis",
        "HYPOTHESIS_KEYS",
        issues,
    ):
        if not isinstance(hypothesis["primary_question"], str) or not hypothesis[
            "primary_question"
        ]:
            _issue(
                issues,
                "HYPOTHESIS_INVALID",
                "$.hypothesis.primary_question",
                "must be a non-empty falsifiable question",
            )
        if hypothesis["target_outcome"] != "held_out_decoder_score_loss":
            _issue(
                issues,
                "HYPOTHESIS_INVALID",
                "$.hypothesis.target_outcome",
                "must be held_out_decoder_score_loss",
            )
        if (
            hypothesis["direction"]
            != "higher_structural_fidelity_predicts_lower_decoder_loss"
        ):
            _issue(
                issues,
                "HYPOTHESIS_INVALID",
                "$.hypothesis.direction",
                "unexpected directional hypothesis",
            )

    system = value["synthetic_system"]
    system_keys = {
        "family_id",
        "state_dimension",
        "task_dimension",
        "ground_truth_available",
        "observation_operators_known",
        "blind_sets_known",
    }
    if _exact_keys(
        system,
        system_keys,
        "$.synthetic_system",
        "SYNTHETIC_SYSTEM_KEYS",
        issues,
    ):
        if system["family_id"] != "controlled_switching_linear_dynamical_system_v0":
            _issue(
                issues,
                "SYNTHETIC_ORACLE_BOUNDARY",
                "$.synthetic_system.family_id",
                "unexpected synthetic system family",
            )
        dimensions_valid = all(
            isinstance(system[field], int)
            and not isinstance(system[field], bool)
            and system[field] >= minimum
            for field, minimum in (("state_dimension", 2), ("task_dimension", 1))
        )
        if not dimensions_valid or (
            isinstance(system["state_dimension"], int)
            and isinstance(system["task_dimension"], int)
            and system["task_dimension"] > system["state_dimension"]
        ):
            _issue(
                issues,
                "SYNTHETIC_ORACLE_BOUNDARY",
                "$.synthetic_system",
                "dimensions must be valid and task_dimension cannot exceed state_dimension",
            )
        for field in (
            "ground_truth_available",
            "observation_operators_known",
            "blind_sets_known",
        ):
            if system[field] is not True:
                _issue(
                    issues,
                    "SYNTHETIC_ORACLE_BOUNDARY",
                    f"$.synthetic_system.{field}",
                    "B0 requires known synthetic truth, operators, and blind sets",
                )

    observer = value["observer_family"]
    if _exact_keys(
        observer,
        {"frame_unit", "degradations"},
        "$.observer_family",
        "OBSERVER_KEYS",
        issues,
    ):
        if observer["frame_unit"] != "synthetic_system_seed_x_observer_configuration":
            _issue(
                issues,
                "OBSERVER_FRAME_UNIT",
                "$.observer_family.frame_unit",
                "unexpected observer-frame unit",
            )
        degradation_value = observer["degradations"]
        expected_parameters = {
            "channel_loss": "fraction_removed",
            "additive_noise": "noise_standard_deviation",
            "correlated_noise": "pairwise_correlation",
            "temporal_aggregation": "window_width",
            "drift": "rotation_radians",
        }
        observed_kinds: list[str] = []
        if not isinstance(degradation_value, list):
            _issue(
                issues,
                "DEGRADATION_COVERAGE",
                "$.observer_family.degradations",
                "must be an array",
            )
        else:
            for index, item in enumerate(degradation_value):
                path = f"$.observer_family.degradations[{index}]"
                if not _exact_keys(
                    item,
                    {"kind", "parameter", "levels"},
                    path,
                    "DEGRADATION_KEYS",
                    issues,
                ):
                    continue
                kind = item["kind"]
                if kind not in expected_parameters:
                    _issue(issues, "DEGRADATION_COVERAGE", f"{path}.kind", "unknown kind")
                else:
                    observed_kinds.append(kind)
                    if item["parameter"] != expected_parameters[kind]:
                        _issue(
                            issues,
                            "DEGRADATION_PARAMETER",
                            f"{path}.parameter",
                            f"must be {expected_parameters[kind]}",
                        )
                levels = item["levels"]
                numeric_levels = (
                    isinstance(levels, list)
                    and len(levels) >= 2
                    and all(
                        isinstance(level, (int, float))
                        and not isinstance(level, bool)
                        for level in levels
                    )
                )
                if not numeric_levels or len(levels) != len(set(levels)) or any(
                    right <= left for left, right in zip(levels, levels[1:])
                ):
                    _issue(
                        issues,
                        "DEGRADATION_LEVELS",
                        f"{path}.levels",
                        "must be unique, numeric, and strictly increasing",
                    )
            if set(observed_kinds) != set(expected_parameters) or len(
                observed_kinds
            ) != len(expected_parameters):
                _issue(
                    issues,
                    "DEGRADATION_COVERAGE",
                    "$.observer_family.degradations",
                    "must contain each prespecified degradation exactly once",
                )

    measurements = value["measurements"]
    if _exact_keys(
        measurements,
        {"structural_metrics", "measurement_baselines", "decoder_outcome"},
        "$.measurements",
        "MEASUREMENT_KEYS",
        issues,
    ):
        required_metrics = (
            "projection_shadow_fidelity",
            "local_geodesic_distortion",
            "distinguishability_collapse_rate",
        )
        required_baselines = (
            "signal_to_noise_ratio",
            "effective_rank",
            "random_projection_reconstruction_error",
        )
        if _string_list(measurements["structural_metrics"]) != required_metrics:
            _issue(
                issues,
                "STRUCTURAL_METRICS_REQUIRED",
                "$.measurements.structural_metrics",
                f"must equal {list(required_metrics)}",
            )
        if _string_list(measurements["measurement_baselines"]) != required_baselines:
            _issue(
                issues,
                "MEASUREMENT_BASELINE_COVERAGE",
                "$.measurements.measurement_baselines",
                f"must equal {list(required_baselines)}",
            )
        if measurements["decoder_outcome"] != "held_out_decoder_score_loss":
            _issue(
                issues,
                "DECODER_OUTCOME",
                "$.measurements.decoder_outcome",
                "must match the hypothesis target",
            )

    decoder = value["decoder_policy"]
    decoder_keys = {
        "baselines",
        "hyperparameter_selection_split",
        "threshold_selection_split",
        "primary_refit",
    }
    if _exact_keys(
        decoder,
        decoder_keys,
        "$.decoder_policy",
        "DECODER_POLICY_KEYS",
        issues,
    ):
        if _string_list(decoder["baselines"]) != ("ridge_linear", "kalman_filter"):
            _issue(
                issues,
                "DECODER_BASELINES",
                "$.decoder_policy.baselines",
                "must retain both simple decoder baselines",
            )
        if (
            decoder["hyperparameter_selection_split"] != "development"
            or decoder["threshold_selection_split"] != "calibration"
            or decoder["primary_refit"] is not False
        ):
            _issue(
                issues,
                "DECODER_SPLIT_POLICY",
                "$.decoder_policy",
                "selection must stay in development/calibration with no primary refit",
            )

    decision = value["decision_rule"]
    decision_keys = {
        "test",
        "cluster_unit",
        "multiplicity_control",
        "familywise_alpha",
        "success_criterion",
        "failure_criterion",
        "abstain_on",
    }
    if _exact_keys(
        decision,
        decision_keys,
        "$.decision_rule",
        "DECISION_RULE_KEYS",
        issues,
    ):
        expected_decision = {
            "test": "clustered_out_of_sample_incremental_prediction",
            "cluster_unit": "synthetic_system_seed",
            "multiplicity_control": "holm_familywise",
            "familywise_alpha": 0.05,
            "success_criterion": "adjusted_p_below_alpha_and_cluster_interval_above_zero",
            "failure_criterion": "no_prespecified_structural_metric_adds_predictive_value",
        }
        for field, expected in expected_decision.items():
            if decision[field] != expected:
                _issue(
                    issues,
                    "DECISION_RULE_INVALID",
                    f"$.decision_rule.{field}",
                    f"must be {expected}",
                )
        required_abstentions = (
            "invalid_observer_frame",
            "missing_required_baseline",
            "split_integrity_failure",
            "nonfinite_measurement",
        )
        if _string_list(decision["abstain_on"]) != required_abstentions:
            _issue(
                issues,
                "ABSTENTION_COVERAGE",
                "$.decision_rule.abstain_on",
                f"must equal {list(required_abstentions)}",
            )

    split_ref = value["split_manifest"]
    if _exact_keys(
        split_ref,
        {"path", "sha256"},
        "$.split_manifest",
        "SPLIT_REF_KEYS",
        issues,
    ):
        if split_ref["path"] != SPLIT_RELATIVE_PATH.as_posix():
            _issue(
                issues,
                "SPLIT_MANIFEST_PATH",
                "$.split_manifest.path",
                f"must be {SPLIT_RELATIVE_PATH.as_posix()}",
            )
        digest = split_ref["sha256"]
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(char not in "0123456789abcdef" for char in digest)
        ):
            _issue(
                issues,
                "SPLIT_MANIFEST_DIGEST",
                "$.split_manifest.sha256",
                "must be a lowercase SHA-256 digest",
            )
        if repo_root is not None:
            root = repo_root.resolve()
            candidate = (root / split_ref["path"]).resolve()
            try:
                candidate.relative_to(root)
            except ValueError:
                _issue(
                    issues,
                    "SPLIT_MANIFEST_PATH",
                    "$.split_manifest.path",
                    "path escapes repository",
                )
            else:
                if not candidate.is_file():
                    _issue(
                        issues,
                        "SPLIT_MANIFEST_PATH",
                        "$.split_manifest.path",
                        "referenced manifest is missing",
                    )
                elif isinstance(digest, str) and file_sha256(candidate) != digest:
                    _issue(
                        issues,
                        "SPLIT_MANIFEST_DIGEST",
                        "$.split_manifest.sha256",
                        "digest does not match the referenced manifest bytes",
                    )

    if split_manifest is not None:
        split_report = validate_split_manifest(split_manifest)
        issues.extend(split_report.issues)
    return ProtocolValidationReport(tuple(issues))


def validate_b0_contract(repo_root: Path) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    try:
        split_value = _load_json_object(repo_root / SPLIT_RELATIVE_PATH)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        _issue(issues, "SPLIT_LOAD_FAILED", "$", str(exc))
        split_value = None
    if split_value is not None:
        issues.extend(validate_split_manifest(split_value).issues)

    try:
        protocol_value = _load_json_object(repo_root / PROTOCOL_RELATIVE_PATH)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        _issue(issues, "PROTOCOL_LOAD_FAILED", "$", str(exc))
        protocol_value = None
    if protocol_value is not None:
        issues.extend(
            validate_observer_surface_protocol(
                protocol_value,
                repo_root=repo_root,
                split_manifest=None,
            ).issues
        )
    return ProtocolValidationReport(tuple(issues))


_T = TypeVar("_T")
_CONTRACT_LOAD_CACHE: dict[
    tuple[str, Path, tuple[tuple[str, int, int, int], ...]], Any
] = {}
_CONTRACT_LOAD_CACHE_MAX = 256


def _b0_protocol_dir_signature(
    repo_root: Path,
) -> tuple[tuple[str, int, int, int], ...] | None:
    protocol_dir = repo_root / "protocols" / "b0"
    try:
        entries = []
        with os.scandir(protocol_dir) as iterator:
            for entry in iterator:
                if entry.name.endswith(".json"):
                    stat_result = entry.stat()
                    entries.append(
                        (
                            entry.name,
                            stat_result.st_ino,
                            stat_result.st_size,
                            stat_result.st_mtime_ns,
                        )
                    )
        entries.sort()
        return tuple(entries)
    except OSError:
        return None


def cached_contract_load(
    cache_name: str,
    repo_root: Path,
    loader: Callable[[Path], _T],
) -> _T:
    """Memoize immutable frozen-contract loads keyed by live protocols/b0 stat."""

    root = repo_root.resolve()
    signature = _b0_protocol_dir_signature(root)
    if signature is None:
        return loader(root)
    key = (cache_name, root, signature)
    if key in _CONTRACT_LOAD_CACHE:
        return _CONTRACT_LOAD_CACHE[key]
    loaded = loader(root)
    if len(_CONTRACT_LOAD_CACHE) >= _CONTRACT_LOAD_CACHE_MAX:
        _CONTRACT_LOAD_CACHE.clear()
    _CONTRACT_LOAD_CACHE[key] = loaded
    return loaded


def load_b0_records(repo_root: Path) -> tuple[ObserverSurfaceProtocol, SplitManifest]:
    def _load(root: Path) -> tuple[ObserverSurfaceProtocol, SplitManifest]:
        report = validate_b0_contract(root)
        if not report.valid:
            rendered = "; ".join(issue.render() for issue in report.issues)
            raise ValueError(f"invalid B0.1 contract: {rendered}")
        protocol = ObserverSurfaceProtocol.from_mapping(
            _load_json_object(root / PROTOCOL_RELATIVE_PATH)
        )
        split = SplitManifest.from_mapping(
            _load_json_object(root / SPLIT_RELATIVE_PATH)
        )
        return protocol, split

    return cached_contract_load("b0_records", repo_root, _load)
