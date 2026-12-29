"""B0.12 invented-fixture numeric-operator conformance sentinel."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from enum import Enum
import json
import math
from pathlib import Path
from typing import Any

from .folds import FOLD_RELATIVE_PATH, load_development_seed_fold_contract
from .metrics import canonical_json_sha256
from .pilot import PILOT_RELATIVE_PATH, load_development_pilot_preregistration
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
)


NUMERIC_OPERATOR_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-numeric-operator-conformance-v0.1.schema.json"
)
NUMERIC_OPERATOR_RELATIVE_PATH = Path(
    "protocols/b0/development-numeric-operator-conformance-v0.1.json"
)
EXPECTED_NUMERIC_OPERATOR_CANONICAL_SHA256 = (
    "f7ab41872aab401147b714633e47db1a8a2be615a341e09af954ccb41add3cac"
)
PIVOT_TOLERANCE = 1e-12

Vector = tuple[float, ...]
Matrix = tuple[Vector, ...]


class NumericOperatorStatus(str, Enum):
    PASSED_FIXTURE_NUMERIC_OPERATOR_CONFORMANCE_NO_PILOT = (
        "PASSED_FIXTURE_NUMERIC_OPERATOR_CONFORMANCE_NO_PILOT"
    )


class NumericOperatorAuthorizationError(ValueError):
    """Raised when a B0.12 request exceeds invented-fixture authority."""


@dataclass(frozen=True, slots=True)
class StandardizationStatistics:
    means: Vector
    scales: Vector
    constant_columns: tuple[int, ...]

    def digest_mapping(self) -> dict[str, Any]:
        return {
            "means": list(self.means),
            "scales": list(self.scales),
            "constant_columns": list(self.constant_columns),
        }


@dataclass(frozen=True, slots=True)
class _RidgeFixtureFit:
    statistics: StandardizationStatistics
    intercept: float
    coefficients: Vector

    def parameter_mapping(self) -> dict[str, Any]:
        return {
            "intercept": self.intercept,
            "coefficients": list(self.coefficients),
        }


@dataclass(frozen=True, slots=True)
class NumericOperatorFixtureCase:
    metric_id: str
    decoder_family: str
    row_ids: tuple[str, ...]
    baseline_rows: Matrix
    structural_values: Vector
    response: Vector

    @property
    def case_id(self) -> str:
        return f"{self.metric_id}_x_{self.decoder_family}"


@dataclass(frozen=True, slots=True)
class NumericOperatorReferenceCase:
    case_id: str
    m0_parameters: Vector
    m0_probe_predictions: Vector
    m1_parameters: Vector
    m1_probe_predictions: Vector


@dataclass(frozen=True, slots=True)
class DevelopmentNumericOperatorContract:
    contract_id: str
    training_row_ids: tuple[str, ...]
    probe_row_ids: tuple[str, ...]
    baseline_feature_ids: tuple[str, ...]
    structural_metrics: tuple[str, ...]
    decoder_families: tuple[str, ...]
    cases: tuple[NumericOperatorFixtureCase, ...]
    reference_cases: tuple[NumericOperatorReferenceCase, ...]
    reference_absolute_tolerance: float
    ridge_alpha: float
    probe_mutation_value: float
    expected_case_count: int
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class NumericOperatorCaseSummary:
    case_id: str
    metric_id: str
    decoder_family: str
    row_identity_verified: bool
    training_only_standardization_verified: bool
    constant_feature_retained_with_scale_one: bool
    independent_reference_verified: bool
    m0_design_sha256: str
    m1_design_sha256: str
    training_statistics_sha256: str
    model_parameters_sha256: str
    probe_predictions_sha256: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "metric_id": self.metric_id,
            "decoder_family": self.decoder_family,
            "row_identity_verified": self.row_identity_verified,
            "training_only_standardization_verified": (
                self.training_only_standardization_verified
            ),
            "constant_feature_retained_with_scale_one": (
                self.constant_feature_retained_with_scale_one
            ),
            "independent_reference_verified": (
                self.independent_reference_verified
            ),
            "m0_design_sha256": self.m0_design_sha256,
            "m1_design_sha256": self.m1_design_sha256,
            "training_statistics_sha256": self.training_statistics_sha256,
            "model_parameters_sha256": self.model_parameters_sha256,
            "probe_predictions_sha256": self.probe_predictions_sha256,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentNumericOperatorResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: NumericOperatorStatus
    training_row_count: int
    probe_row_count: int
    case_summaries: tuple[NumericOperatorCaseSummary, ...]
    ridge_alpha_fixed: bool
    probe_loss_computed: bool
    fold_loss_computed: bool
    estimand_computed: bool
    development_seed_ids_used: bool
    synthetic_surfaces_generated: bool
    fixture_rows_embedded: bool
    fixture_values_embedded: bool
    responses_embedded: bool
    predictions_embedded: bool
    standardization_values_embedded: bool
    model_parameters_embedded: bool
    probe_losses_embedded: bool
    fold_losses_embedded: bool
    estimands_embedded: bool
    formal_reports_embedded: bool
    scientific_claim_ready: bool
    evidence_class: str
    scientific_claim_authority: str
    content_sha256: str

    def _mapping(self, *, include_content_sha256: bool) -> dict[str, Any]:
        value: dict[str, Any] = {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "training_row_count": self.training_row_count,
            "probe_row_count": self.probe_row_count,
            "case_count": len(self.case_summaries),
            "case_summaries": [
                item.as_mapping() for item in self.case_summaries
            ],
            "ridge_alpha_fixed": self.ridge_alpha_fixed,
            "probe_loss_computed": self.probe_loss_computed,
            "fold_loss_computed": self.fold_loss_computed,
            "estimand_computed": self.estimand_computed,
            "development_seed_ids_used": self.development_seed_ids_used,
            "synthetic_surfaces_generated": self.synthetic_surfaces_generated,
            "fixture_rows_embedded": self.fixture_rows_embedded,
            "fixture_values_embedded": self.fixture_values_embedded,
            "responses_embedded": self.responses_embedded,
            "predictions_embedded": self.predictions_embedded,
            "standardization_values_embedded": (
                self.standardization_values_embedded
            ),
            "model_parameters_embedded": self.model_parameters_embedded,
            "probe_losses_embedded": self.probe_losses_embedded,
            "fold_losses_embedded": self.fold_losses_embedded,
            "estimands_embedded": self.estimands_embedded,
            "formal_reports_embedded": self.formal_reports_embedded,
            "scientific_claim_ready": self.scientific_claim_ready,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }
        if include_content_sha256:
            value["content_sha256"] = self.content_sha256
        return value

    def as_mapping(self) -> dict[str, Any]:
        return self._mapping(include_content_sha256=True)


def validate_development_numeric_operator_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate the frozen B0.12 contract and its exact live bindings."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="NUMERIC_OPERATOR_CONTRACT_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    try:
        actual_sha256 = canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        actual_sha256 = ""
        issues.append(
            ProtocolIssue(
                code="NUMERIC_OPERATOR_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_NUMERIC_OPERATOR_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="NUMERIC_OPERATOR_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.12 numeric-operator contract; "
                    f"expected={EXPECTED_NUMERIC_OPERATOR_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            pilot = load_development_pilot_preregistration(root)
            load_development_seed_fold_contract(root)
            bindings = value["bindings"]
            scope = value["fixture_scope"]
            policy = value["numeric_policy"]
            fixtures = value["fixtures"]
            reference = value["reference_oracle"]
            pilot_value = json.loads(
                (root / PILOT_RELATIVE_PATH).read_text(encoding="utf-8")
            )
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="NUMERIC_OPERATOR_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            scope_mapping = scope if isinstance(scope, Mapping) else {}
            policy_mapping = policy if isinstance(policy, Mapping) else {}
            fixtures_mapping = fixtures if isinstance(fixtures, Mapping) else {}
            expected_bindings = {
                "pilot_preregistration": PILOT_RELATIVE_PATH,
                "seed_fold_contract": FOLD_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="NUMERIC_OPERATOR_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the two frozen bindings",
                    )
                )
            else:
                for name, relative_path in expected_bindings.items():
                    expected = {
                        "path": relative_path.as_posix(),
                        "sha256": file_sha256(root / relative_path),
                    }
                    if not isinstance(bindings[name], Mapping) or (
                        bindings[name] != expected
                    ):
                        issues.append(
                            ProtocolIssue(
                                code="NUMERIC_OPERATOR_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
            pilot_meta = pilot_value.get("meta_model", {})
            if (
                tuple(scope_mapping.get("structural_metrics", ()))
                != pilot.structural_metrics
                or policy_mapping.get("ridge_alpha") != 0.000001
                or pilot_meta.get("estimator")
                != "ridge_regression_with_intercept_and_fixed_alpha_0.000001"
                or policy_mapping.get("feature_scaling")
                != "training_rows_only_applied_forward_to_probe_rows"
                or pilot_meta.get("feature_scaling")
                != "training_seeds_only_within_each_fold"
                or policy_mapping.get("zero_feature_scale")
                != pilot_meta.get("zero_feature_scale")
                or policy_mapping.get("comparison_rows")
                != "M0_and_M1_use_identical_fixture_rows"
            ):
                issues.append(
                    ProtocolIssue(
                        code="NUMERIC_OPERATOR_POLICY_INVALID",
                        path="$.numeric_policy",
                        message="must preserve the frozen B0.6 numeric policy",
                    )
                )
            fixture_valid = bool(scope_mapping) and bool(fixtures_mapping)
            expected_case_ids: set[str] = set()
            try:
                training_row_ids = tuple(
                    scope_mapping.get("training_row_ids", ())
                )
                probe_row_ids = tuple(scope_mapping.get("probe_row_ids", ()))
                row_count = len(training_row_ids) + len(probe_row_ids)
                baseline_columns = fixtures_mapping.get("baseline_columns", {})
                structural_columns = fixtures_mapping.get(
                    "structural_columns", {}
                )
                fixture_response = tuple(
                    fixtures_mapping.get("fixture_response", ())
                )
                expected_case_ids = {
                    f"{metric_id}_x_{decoder_family}"
                    for metric_id in scope_mapping.get(
                        "structural_metrics", ()
                    )
                    for decoder_family in scope_mapping.get(
                        "decoder_families", ()
                    )
                }
                fixture_valid = fixture_valid and (
                    isinstance(baseline_columns, Mapping)
                    and isinstance(structural_columns, Mapping)
                    and row_count == 8
                    and len(set(training_row_ids)) == 6
                    and len(set(probe_row_ids)) == 2
                    and set(baseline_columns)
                    == set(scope_mapping.get("baseline_feature_ids", ()))
                    and set(structural_columns) == expected_case_ids
                    and len(fixture_response) == row_count
                    and all(
                        len(column) == row_count
                        for column in (
                            *baseline_columns.values(),
                            *structural_columns.values(),
                        )
                    )
                    and scope_mapping.get("expected_case_count")
                    == len(expected_case_ids)
                )
            except (AttributeError, TypeError):
                fixture_valid = False
            if not fixture_valid:
                issues.append(
                    ProtocolIssue(
                        code="NUMERIC_OPERATOR_FIXTURE_INVALID",
                        path="$.fixtures",
                        message="must contain the exact complete eight-row fixture",
                    )
                )
            reference_mapping = (
                reference if isinstance(reference, Mapping) else {}
            )
            reference_cases = reference_mapping.get("cases", {})
            reference_tolerance = reference_mapping.get("absolute_tolerance")
            reference_delta = reference_mapping.get(
                "maximum_observed_parameter_or_prediction_delta"
            )
            reference_valid = (
                isinstance(reference_cases, Mapping)
                and reference_mapping.get("source")
                == "numpy.linalg.solve_v2.3.5_contract_freeze_cross_check_only"
                and set(reference_cases) == expected_case_ids
                and isinstance(reference_tolerance, (int, float))
                and not isinstance(reference_tolerance, bool)
                and 0.0 < float(reference_tolerance) <= 1e-8
                and isinstance(reference_delta, (int, float))
                and not isinstance(reference_delta, bool)
                and 0.0 <= float(reference_delta) <= float(reference_tolerance)
            )
            if reference_valid:
                for reference_case in reference_cases.values():
                    if not isinstance(reference_case, Mapping):
                        reference_valid = False
                        break
                    expected_lengths = {
                        "M0_parameters": 4,
                        "M0_probe_predictions": 2,
                        "M1_parameters": 5,
                        "M1_probe_predictions": 2,
                    }
                    if set(reference_case) != set(expected_lengths):
                        reference_valid = False
                        break
                    for name, expected_length in expected_lengths.items():
                        vector = reference_case[name]
                        if (
                            not isinstance(vector, Sequence)
                            or isinstance(vector, (str, bytes))
                            or len(vector) != expected_length
                            or any(
                                isinstance(item, bool)
                                or not isinstance(item, (int, float))
                                or not math.isfinite(float(item))
                                for item in vector
                            )
                        ):
                            reference_valid = False
                            break
                    if not reference_valid:
                        break
            if not reference_valid:
                issues.append(
                    ProtocolIssue(
                        code="NUMERIC_OPERATOR_REFERENCE_INVALID",
                        path="$.reference_oracle",
                        message=(
                            "must contain complete finite independent reference "
                            "parameters and predictions for all six cases"
                        ),
                    )
                )
    return ProtocolValidationReport(tuple(issues))


def _finite_vector(values: Sequence[Any], *, label: str) -> Vector:
    if not values:
        raise NumericOperatorAuthorizationError(f"{label} must not be empty")
    result: list[float] = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise NumericOperatorAuthorizationError(f"{label} must be numeric")
        number = float(value)
        if not math.isfinite(number):
            raise NumericOperatorAuthorizationError(f"{label} must be finite")
        result.append(number)
    return tuple(result)


def _rows_from_columns(columns: Sequence[Vector]) -> Matrix:
    if not columns or len({len(column) for column in columns}) != 1:
        raise NumericOperatorAuthorizationError(
            "fixture columns must be nonempty and equal length"
        )
    return tuple(
        tuple(column[index] for column in columns)
        for index in range(len(columns[0]))
    )


def _training_standardization(
    rows: Matrix,
    *,
    training_count: int,
) -> StandardizationStatistics:
    if training_count < 2 or training_count >= len(rows):
        raise NumericOperatorAuthorizationError(
            "fixture must have at least two training rows and one probe row"
        )
    width = len(rows[0])
    if width == 0 or any(
        len(row) != width or any(not math.isfinite(value) for value in row)
        for row in rows
    ):
        raise NumericOperatorAuthorizationError(
            "fixture design must be rectangular and finite"
        )
    training = rows[:training_count]
    means = tuple(
        math.fsum(row[column] for row in training) / training_count
        for column in range(width)
    )
    raw_scales = tuple(
        math.sqrt(
            math.fsum(
                (row[column] - means[column]) ** 2 for row in training
            )
            / training_count
        )
        for column in range(width)
    )
    constant_columns = tuple(
        index
        for index, scale in enumerate(raw_scales)
        if scale <= PIVOT_TOLERANCE
    )
    scales = tuple(
        1.0 if index in constant_columns else scale
        for index, scale in enumerate(raw_scales)
    )
    return StandardizationStatistics(means, scales, constant_columns)


def _apply_standardization(
    rows: Matrix,
    statistics: StandardizationStatistics,
) -> Matrix:
    if any(len(row) != len(statistics.means) for row in rows):
        raise NumericOperatorAuthorizationError(
            "fixture row width does not match training statistics"
        )
    return tuple(
        tuple(
            (value - mean) / scale
            for value, mean, scale in zip(
                row, statistics.means, statistics.scales, strict=True
            )
        )
        for row in rows
    )


def _solve_linear_system(matrix: Matrix, vector: Vector) -> Vector:
    dimension = len(matrix)
    if dimension == 0 or len(vector) != dimension or any(
        len(row) != dimension for row in matrix
    ):
        raise NumericOperatorAuthorizationError(
            "ridge normal equation must be square"
        )
    augmented = [list(row) + [vector[index]] for index, row in enumerate(matrix)]
    for column in range(dimension):
        pivot_row = max(
            range(column, dimension),
            key=lambda index: abs(augmented[index][column]),
        )
        if abs(augmented[pivot_row][column]) <= PIVOT_TOLERANCE:
            raise ArithmeticError("ridge normal equation is singular")
        augmented[column], augmented[pivot_row] = (
            augmented[pivot_row],
            augmented[column],
        )
        pivot = augmented[column][column]
        augmented[column] = [value / pivot for value in augmented[column]]
        for row in range(dimension):
            if row == column:
                continue
            factor = augmented[row][column]
            augmented[row] = [
                value - factor * pivot_value
                for value, pivot_value in zip(
                    augmented[row], augmented[column], strict=True
                )
            ]
    result = tuple(augmented[index][-1] for index in range(dimension))
    if any(not math.isfinite(value) for value in result):
        raise ArithmeticError("ridge solve produced a nonfinite value")
    return result


def _fit_fixture_ridge(
    rows: Matrix,
    response: Vector,
    *,
    training_count: int,
    alpha: float,
) -> _RidgeFixtureFit:
    if len(rows) != len(response) or alpha != 0.000001:
        raise NumericOperatorAuthorizationError(
            "B0.12 permits only the frozen fixture and fixed ridge alpha"
        )
    statistics = _training_standardization(rows, training_count=training_count)
    standardized = _apply_standardization(rows, statistics)[:training_count]
    training_response = response[:training_count]
    design = tuple((1.0,) + row for row in standardized)
    dimension = len(design[0])
    gram = tuple(
        tuple(
            math.fsum(row[left] * row[right] for row in design)
            + (alpha if left == right and left > 0 else 0.0)
            for right in range(dimension)
        )
        for left in range(dimension)
    )
    rhs = tuple(
        math.fsum(
            row[column] * target
            for row, target in zip(design, training_response, strict=True)
        )
        for column in range(dimension)
    )
    parameters = _solve_linear_system(gram, rhs)
    return _RidgeFixtureFit(
        statistics=statistics,
        intercept=parameters[0],
        coefficients=parameters[1:],
    )


def _predict_fixture_ridge(fit: _RidgeFixtureFit, rows: Matrix) -> Vector:
    standardized = _apply_standardization(rows, fit.statistics)
    return tuple(
        fit.intercept
        + math.fsum(
            value * coefficient
            for value, coefficient in zip(
                row, fit.coefficients, strict=True
            )
        )
        for row in standardized
    )


def load_development_numeric_operator_contract(
    repo_root: Path,
) -> DevelopmentNumericOperatorContract:
    root = repo_root.resolve()
    value = json.loads(
        (root / NUMERIC_OPERATOR_RELATIVE_PATH).read_text(encoding="utf-8")
    )
    report = validate_development_numeric_operator_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.12 numeric-operator contract: {rendered}")
    scope = value["fixture_scope"]
    fixtures = value["fixtures"]
    reference = value["reference_oracle"]
    row_ids = tuple(scope["training_row_ids"] + scope["probe_row_ids"])
    baseline_columns = tuple(
        _finite_vector(
            fixtures["baseline_columns"][feature_id],
            label=feature_id,
        )
        for feature_id in scope["baseline_feature_ids"]
    )
    baseline_rows = _rows_from_columns(baseline_columns)
    response = _finite_vector(
        fixtures["fixture_response"],
        label="fixture_response",
    )
    cases = tuple(
        NumericOperatorFixtureCase(
            metric_id=metric_id,
            decoder_family=decoder_family,
            row_ids=row_ids,
            baseline_rows=baseline_rows,
            structural_values=_finite_vector(
                fixtures["structural_columns"][
                    f"{metric_id}_x_{decoder_family}"
                ],
                label=f"{metric_id}_x_{decoder_family}",
            ),
            response=response,
        )
        for metric_id in scope["structural_metrics"]
        for decoder_family in scope["decoder_families"]
    )
    reference_cases = tuple(
        NumericOperatorReferenceCase(
            case_id=case_id,
            m0_parameters=_finite_vector(
                reference_case["M0_parameters"],
                label=f"{case_id}.M0_parameters",
            ),
            m0_probe_predictions=_finite_vector(
                reference_case["M0_probe_predictions"],
                label=f"{case_id}.M0_probe_predictions",
            ),
            m1_parameters=_finite_vector(
                reference_case["M1_parameters"],
                label=f"{case_id}.M1_parameters",
            ),
            m1_probe_predictions=_finite_vector(
                reference_case["M1_probe_predictions"],
                label=f"{case_id}.M1_probe_predictions",
            ),
        )
        for case_id, reference_case in reference["cases"].items()
    )
    return DevelopmentNumericOperatorContract(
        contract_id=value["contract_id"],
        training_row_ids=tuple(scope["training_row_ids"]),
        probe_row_ids=tuple(scope["probe_row_ids"]),
        baseline_feature_ids=tuple(scope["baseline_feature_ids"]),
        structural_metrics=tuple(scope["structural_metrics"]),
        decoder_families=tuple(scope["decoder_families"]),
        cases=cases,
        reference_cases=reference_cases,
        reference_absolute_tolerance=float(reference["absolute_tolerance"]),
        ridge_alpha=float(value["numeric_policy"]["ridge_alpha"]),
        probe_mutation_value=float(value["validation"]["probe_mutation_value"]),
        expected_case_count=scope["expected_case_count"],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _case_summary(
    contract: DevelopmentNumericOperatorContract,
    case: NumericOperatorFixtureCase,
) -> NumericOperatorCaseSummary:
    training_count = len(contract.training_row_ids)
    expected_row_ids = contract.training_row_ids + contract.probe_row_ids
    if case.row_ids != expected_row_ids:
        raise NumericOperatorAuthorizationError(
            "M0 and M1 must use exact ordered fixture row identity"
        )
    m0_rows = case.baseline_rows
    m1_rows = tuple(
        row + (case.structural_values[index],)
        for index, row in enumerate(m0_rows)
    )
    m0_fit = _fit_fixture_ridge(
        m0_rows,
        case.response,
        training_count=training_count,
        alpha=contract.ridge_alpha,
    )
    m1_fit = _fit_fixture_ridge(
        m1_rows,
        case.response,
        training_count=training_count,
        alpha=contract.ridge_alpha,
    )
    mutation = contract.probe_mutation_value
    mutated_m0_rows = m0_rows[:training_count] + tuple(
        tuple(mutation for _ in row) for row in m0_rows[training_count:]
    )
    mutated_m1_rows = m1_rows[:training_count] + tuple(
        tuple(mutation for _ in row) for row in m1_rows[training_count:]
    )
    mutated_response = case.response[:training_count] + tuple(
        mutation for _ in case.response[training_count:]
    )
    mutated_m0_fit = _fit_fixture_ridge(
        mutated_m0_rows,
        mutated_response,
        training_count=training_count,
        alpha=contract.ridge_alpha,
    )
    mutated_m1_fit = _fit_fixture_ridge(
        mutated_m1_rows,
        mutated_response,
        training_count=training_count,
        alpha=contract.ridge_alpha,
    )
    training_only = (
        m0_fit == mutated_m0_fit and m1_fit == mutated_m1_fit
    )
    if not training_only:
        raise AssertionError("probe rows changed training-only fit state")
    constant_retained = (
        m0_fit.statistics.constant_columns == (2,)
        and m0_fit.statistics.scales[2] == 1.0
        and m1_fit.statistics.constant_columns == (2,)
        and m1_fit.statistics.scales[2] == 1.0
        and len(m0_fit.coefficients) == 3
        and len(m1_fit.coefficients) == 4
    )
    if not constant_retained:
        raise AssertionError("constant fixture feature was not retained at scale one")
    probe_slice = slice(training_count, None)
    m0_probe_predictions = _predict_fixture_ridge(
        m0_fit, m0_rows
    )[probe_slice]
    m1_probe_predictions = _predict_fixture_ridge(
        m1_fit, m1_rows
    )[probe_slice]
    probe_predictions = {
        "M0": list(m0_probe_predictions),
        "M1": list(m1_probe_predictions),
    }
    reference_matches = tuple(
        item for item in contract.reference_cases if item.case_id == case.case_id
    )
    if len(reference_matches) != 1:
        raise AssertionError("independent numeric reference case is unresolved")
    reference = reference_matches[0]
    tolerance = contract.reference_absolute_tolerance

    def within_reference(actual: Vector, expected: Vector) -> bool:
        return len(actual) == len(expected) and all(
            abs(left - right) <= tolerance
            for left, right in zip(actual, expected, strict=True)
        )

    reference_verified = all(
        (
            within_reference(
                (m0_fit.intercept, *m0_fit.coefficients),
                reference.m0_parameters,
            ),
            within_reference(
                m0_probe_predictions,
                reference.m0_probe_predictions,
            ),
            within_reference(
                (m1_fit.intercept, *m1_fit.coefficients),
                reference.m1_parameters,
            ),
            within_reference(
                m1_probe_predictions,
                reference.m1_probe_predictions,
            ),
        )
    )
    if not reference_verified:
        raise AssertionError("numeric operators diverged from independent reference")
    return NumericOperatorCaseSummary(
        case_id=case.case_id,
        metric_id=case.metric_id,
        decoder_family=case.decoder_family,
        row_identity_verified=True,
        training_only_standardization_verified=True,
        constant_feature_retained_with_scale_one=True,
        independent_reference_verified=True,
        m0_design_sha256=canonical_json_sha256(
            {"row_ids": list(case.row_ids), "rows": m0_rows}
        ),
        m1_design_sha256=canonical_json_sha256(
            {"row_ids": list(case.row_ids), "rows": m1_rows}
        ),
        training_statistics_sha256=canonical_json_sha256(
            {
                "M0": m0_fit.statistics.digest_mapping(),
                "M1": m1_fit.statistics.digest_mapping(),
            }
        ),
        model_parameters_sha256=canonical_json_sha256(
            {
                "M0": m0_fit.parameter_mapping(),
                "M1": m1_fit.parameter_mapping(),
                "alpha": contract.ridge_alpha,
            }
        ),
        probe_predictions_sha256=canonical_json_sha256(probe_predictions),
    )


def run_development_numeric_operator_conformance(
    repo_root: Path,
) -> DevelopmentNumericOperatorResult:
    """Run B0.12 on the exact invented fixtures; no pilot data is accepted."""

    root = repo_root.resolve()
    contract = load_development_numeric_operator_contract(root)
    if contract.execution_authority != (
        "INVENTED_FIXTURE_NUMERIC_OPERATOR_CONFORMANCE_ONLY"
    ):
        raise NumericOperatorAuthorizationError(
            "B0.12 has no development-pilot execution authority"
        )
    summaries = tuple(_case_summary(contract, case) for case in contract.cases)
    if len(summaries) != contract.expected_case_count:
        raise AssertionError("numeric fixture case count mismatch")
    partial = DevelopmentNumericOperatorResult(
        schema_version="0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / NUMERIC_OPERATOR_RELATIVE_PATH),
        status=(
            NumericOperatorStatus.PASSED_FIXTURE_NUMERIC_OPERATOR_CONFORMANCE_NO_PILOT
        ),
        training_row_count=len(contract.training_row_ids),
        probe_row_count=len(contract.probe_row_ids),
        case_summaries=summaries,
        ridge_alpha_fixed=True,
        probe_loss_computed=False,
        fold_loss_computed=False,
        estimand_computed=False,
        development_seed_ids_used=False,
        synthetic_surfaces_generated=False,
        fixture_rows_embedded=False,
        fixture_values_embedded=False,
        responses_embedded=False,
        predictions_embedded=False,
        standardization_values_embedded=False,
        model_parameters_embedded=False,
        probe_losses_embedded=False,
        fold_losses_embedded=False,
        estimands_embedded=False,
        formal_reports_embedded=False,
        scientific_claim_ready=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
        content_sha256="",
    )
    content_sha256 = canonical_json_sha256(
        partial._mapping(include_content_sha256=False)
    )
    return replace(partial, content_sha256=content_sha256)
