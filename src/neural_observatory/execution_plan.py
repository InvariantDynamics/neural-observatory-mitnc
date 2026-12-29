"""B0.13 complete-development execution-plan contract validation."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .folds import FOLD_RELATIVE_PATH, load_development_seed_fold_contract
from .matrix import (
    MATRIX_RELATIVE_PATH,
    load_development_degradation_matrix_contract,
)
from .metrics import canonical_json_sha256
from .operators import (
    NUMERIC_OPERATOR_RELATIVE_PATH,
    load_development_numeric_operator_contract,
)
from .pilot import PILOT_RELATIVE_PATH, load_development_pilot_preregistration
from .protocols import (
    SPLIT_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    SplitRole,
    cached_contract_load,
    file_sha256,
    load_b0_records,
)


PILOT_EXECUTION_PLAN_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-execution-plan-v0.1.schema.json"
)
PILOT_EXECUTION_PLAN_RELATIVE_PATH = Path(
    "protocols/b0/development-pilot-execution-plan-v0.1.json"
)
EXPECTED_PILOT_EXECUTION_PLAN_CANONICAL_SHA256 = (
    "1038587737cc899a5c81cf8ab50651a0dfd8a431c71f284279dd574339fd106a"
)


@dataclass(frozen=True, slots=True)
class DevelopmentPilotExecutionPlan:
    contract_id: str
    development_seeds: tuple[int, ...]
    surface_steps: int
    artifact_count_per_seed: int
    decoder_families: tuple[str, ...]
    structural_metrics: tuple[str, ...]
    measurement_baselines: tuple[str, ...]
    nominal_record_count_per_seed: int
    nominal_total_record_count: int
    metric_decoder_comparison_count: int
    fold_count_per_comparison: int
    nominal_total_fold_count: int
    ordered_stages: tuple[str, ...]
    activation_status: str
    current_blockers: tuple[str, ...]
    execution_ready: bool
    execution_command_available: bool
    result_schema_status: str
    result_written: bool
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


def _issue(
    issues: list[ProtocolIssue],
    *,
    code: str,
    path: str,
    message: str,
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def validate_development_pilot_execution_plan(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate B0.13 without creating a pilot execution path."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="PILOT_EXECUTION_PLAN_TYPE",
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
            code="PILOT_EXECUTION_PLAN_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_PILOT_EXECUTION_PLAN_CANONICAL_SHA256:
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.13 execution plan; "
                f"expected={EXPECTED_PILOT_EXECUTION_PLAN_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )

    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    try:
        _, split = load_b0_records(root)
        pilot = load_development_pilot_preregistration(root)
        matrix = load_development_degradation_matrix_contract(root)
        fold = load_development_seed_fold_contract(root)
        numeric = load_development_numeric_operator_contract(root)
        bindings = value["bindings"]
        scope = value["plan_scope"]
        row_plan = value["row_and_eligibility_plan"]
        meta_plan = value["meta_model_plan"]
        control_plan = value["control_plan"]
        result_plan = value["future_result_package"]
        activation = value["activation_gate"]
        authority = value["authority"]
        pilot_value = json.loads(
            (root / PILOT_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        matrix_value = json.loads(
            (root / MATRIX_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate upstream contracts: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    expected_bindings = {
        "split_manifest": SPLIT_RELATIVE_PATH,
        "pilot_preregistration": PILOT_RELATIVE_PATH,
        "degradation_matrix_contract": MATRIX_RELATIVE_PATH,
        "seed_fold_contract": FOLD_RELATIVE_PATH,
        "numeric_operator_contract": NUMERIC_OPERATOR_RELATIVE_PATH,
    }
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the five frozen bindings",
        )
    else:
        for name, relative_path in expected_bindings.items():
            expected = {
                "path": relative_path.as_posix(),
                "sha256": file_sha256(root / relative_path),
            }
            if not isinstance(bindings[name], Mapping) or bindings[name] != expected:
                _issue(
                    issues,
                    code="PILOT_EXECUTION_PLAN_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    development_seeds = dict(split.partitions)[SplitRole.DEVELOPMENT].seeds
    split_consumed = any(partition.consumed for _, partition in split.partitions)
    scope_map = scope if isinstance(scope, Mapping) else {}
    expected_record_count_per_seed = (
        matrix.expected_artifact_count * len(matrix.decoder_families)
    )
    expected_comparison_count = len(pilot.structural_metrics) * len(
        pilot.decoder_families
    )
    expected_total_fold_count = expected_comparison_count * len(
        development_seeds
    )
    if (
        tuple(scope_map.get("development_seeds", ())) != development_seeds
        or scope_map.get("surface_steps") != matrix.surface_steps
        or scope_map.get("artifact_count_per_seed")
        != matrix.expected_artifact_count
        or tuple(scope_map.get("decoder_families", ()))
        != pilot.decoder_families
        or tuple(scope_map.get("structural_metrics", ()))
        != pilot.structural_metrics
        or tuple(scope_map.get("measurement_baselines", ()))
        != pilot.measurement_baselines
        or scope_map.get("nominal_record_count_per_seed")
        != expected_record_count_per_seed
        or scope_map.get("nominal_total_record_count")
        != expected_record_count_per_seed * len(development_seeds)
        or scope_map.get("metric_decoder_comparison_count")
        != expected_comparison_count
        or scope_map.get("fold_count_per_comparison")
        != len(development_seeds)
        or scope_map.get("nominal_total_fold_count")
        != expected_total_fold_count
        or scope_map.get("execution_started") is not False
        or scope_map.get("development_split_consumed") is not False
        or scope_map.get("reserved_splits_consumed") is not False
        or split_consumed
    ):
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_SCOPE_INVALID",
            path="$.plan_scope",
            message="must preserve the exact unconsumed 12-seed B0 topology",
        )

    eligibility = matrix_value["expected_eligibility"]
    expected_all_decoder_rows = {
        metric_id: eligibility[metric_id]["eligible_row_count"]
        * len(development_seeds)
        for metric_id in pilot.structural_metrics
    }
    expected_per_comparison_rows = {
        metric_id: eligibility[metric_id]["eligible_artifact_count"]
        * len(development_seeds)
        for metric_id in pilot.structural_metrics
    }
    expected_fold_rows = {
        metric_id: {
            "training": eligibility[metric_id]["eligible_artifact_count"]
            * (len(development_seeds) - 1),
            "holdout": eligibility[metric_id]["eligible_artifact_count"],
        }
        for metric_id in pilot.structural_metrics
    }
    row_map = row_plan if isinstance(row_plan, Mapping) else {}
    if (
        row_map.get("nominal_metric_rows_all_decoders")
        != expected_all_decoder_rows
        or row_map.get("nominal_rows_per_metric_decoder_comparison")
        != expected_per_comparison_rows
        or row_map.get("nominal_fold_rows_per_metric_decoder")
        != expected_fold_rows
        or row_map.get("M0_M1_row_identity")
        != "exact_metric_decoder_complete_case_join_keys"
        or row_map.get("structural_abstention")
        != "exclude_only_that_metric_analysis_without_imputation"
    ):
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_ELIGIBILITY_INVALID",
            path="$.row_and_eligibility_plan",
            message="must derive exact B0.10 eligibility and fold row counts",
        )

    pilot_meta = pilot_value["meta_model"]
    meta_map = meta_plan if isinstance(meta_plan, Mapping) else {}
    if (
        meta_map.get("comparison_unit") != pilot_meta["comparison_unit"]
        or meta_map.get("cross_validation") != pilot_meta["cross_validation"]
        or meta_map.get("fold_loss") != pilot_meta["fold_loss"]
        or meta_map.get("direction") != pilot_meta["direction"]
        or meta_map.get("zero_feature_scale")
        != pilot_meta["zero_feature_scale"]
        or numeric.ridge_alpha != 0.000001
        or numeric.structural_metrics != pilot.structural_metrics
        or numeric.decoder_families != pilot.decoder_families
        or fold.development_seed_roster != development_seeds
        or fold.preregistered_training_seed_requirement
        != len(development_seeds) - 1
    ):
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_META_MODEL_INVALID",
            path="$.meta_model_plan",
            message="must preserve the B0.6, B0.11, and B0.12 meta-model policy",
        )

    control_map = control_plan if isinstance(control_plan, Mapping) else {}
    if (
        control_map.get("seed_permutation_case_count")
        != expected_comparison_count
        or control_map.get("seed_permuted_values_materialized") is not False
        or control_map.get("cross_fold_leakage_status")
        != (
            "UNRESOLVED_FULL_ROSTER_BIJECTION_CAN_SOURCE_HELDOUT_FEATURE_"
            "IN_TRAINING_ROWS"
        )
    ):
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_CONTROL_INVALID",
            path="$.control_plan",
            message=(
                "must freeze six unmaterialized controls and preserve the "
                "unresolved fold-leakage conflict"
            ),
        )

    result_map = result_plan if isinstance(result_plan, Mapping) else {}
    activation_map = activation if isinstance(activation, Mapping) else {}
    authority_map = authority if isinstance(authority, Mapping) else {}
    if (
        result_map.get("current_retention_authority") != "NONE"
        or result_map.get("result_schema_status") != "NOT_YET_FROZEN"
        or result_map.get("result_written") is not False
        or activation_map.get("status") != "CLOSED_NO_EXECUTION_AUTHORITY"
        or activation_map.get("authorization_receipt_present") is not False
        or activation_map.get("execution_ready") is not False
        or activation_map.get("execution_command_available") is not False
        or authority_map.get("execution_authority")
        != "COMPLETE_DEVELOPMENT_EXECUTION_PLAN_VALIDATION_ONLY"
    ):
        _issue(
            issues,
            code="PILOT_EXECUTION_PLAN_AUTHORITY_INVALID",
            path="$.activation_gate",
            message="must remain closed without execution or retention authority",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_pilot_execution_plan(
    repo_root: Path,
) -> DevelopmentPilotExecutionPlan:
    def _load(root: Path) -> DevelopmentPilotExecutionPlan:
        value = json.loads(
            (root / PILOT_EXECUTION_PLAN_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        report = validate_development_pilot_execution_plan(
            value, repo_root=root
        )
        if not report.valid:
            rendered = "; ".join(issue.render() for issue in report.issues)
            raise ValueError(
                f"invalid B0.13 development execution plan: {rendered}"
            )
        scope = value["plan_scope"]
        graph = value["execution_graph"]
        activation = value["activation_gate"]
        result = value["future_result_package"]
        return DevelopmentPilotExecutionPlan(
            contract_id=value["contract_id"],
            development_seeds=tuple(scope["development_seeds"]),
            surface_steps=scope["surface_steps"],
            artifact_count_per_seed=scope["artifact_count_per_seed"],
            decoder_families=tuple(scope["decoder_families"]),
            structural_metrics=tuple(scope["structural_metrics"]),
            measurement_baselines=tuple(scope["measurement_baselines"]),
            nominal_record_count_per_seed=scope[
                "nominal_record_count_per_seed"
            ],
            nominal_total_record_count=scope["nominal_total_record_count"],
            metric_decoder_comparison_count=scope[
                "metric_decoder_comparison_count"
            ],
            fold_count_per_comparison=scope["fold_count_per_comparison"],
            nominal_total_fold_count=scope["nominal_total_fold_count"],
            ordered_stages=tuple(graph["ordered_stages"]),
            activation_status=activation["status"],
            current_blockers=tuple(activation["current_blockers"]),
            execution_ready=activation["execution_ready"],
            execution_command_available=activation[
                "execution_command_available"
            ],
            result_schema_status=result["result_schema_status"],
            result_written=result["result_written"],
            execution_authority=value["authority"]["execution_authority"],
            evidence_class=value["evidence_policy"]["evidence_class"],
            scientific_claim_authority=value["evidence_policy"][
                "scientific_claim_authority"
            ],
        )

    return cached_contract_load("b0.13_execution_plan", repo_root, _load)
