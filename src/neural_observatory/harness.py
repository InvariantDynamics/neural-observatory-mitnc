"""B0.7 single-artifact development harness conformance sentinel."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from enum import Enum
import json
import math
from pathlib import Path
from typing import Any

from .baselines import (
    BASELINE_RELATIVE_PATH,
    BaselineMeasurement,
    BaselineStatus,
    _measure_artifact,
    load_development_baseline_contract,
)
from .distinguishability import (
    COLLAPSE_RELATIVE_PATH,
    CollapseStatus,
    DistinguishabilityCollapseResult,
    compute_distinguishability_collapse,
    load_distinguishability_collapse_contract,
)
from .execution import (
    EXECUTION_RELATIVE_PATH,
    load_development_execution_contract,
)
from .metrics import canonical_json_sha256
from .pilot import (
    PILOT_RELATIVE_PATH,
    load_development_pilot_preregistration,
)
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
)
from .synthetic import (
    DevelopmentSurface,
    ObservationArtifact,
    validate_development_surface,
)


Vector = tuple[float, ...]
Matrix = tuple[Vector, ...]

HARNESS_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-harness-conformance-v0.1.schema.json"
)
HARNESS_RELATIVE_PATH = Path(
    "protocols/b0/development-harness-conformance-v0.1.json"
)
EXPECTED_HARNESS_CANONICAL_SHA256 = (
    "02c8bc3c8c8fdd1a58b1c2dda9b69f7d80d9464a76c49187d37a9eef001fc1c2"
)
TRAIN_START = 0
TRAIN_END = 48
VALIDATION_START = 56
VALIDATION_END = 72
TEST_START = 80
TEST_END = 96
PIVOT_TOLERANCE = 1e-12
RIDGE_GRID = (1e-6, 1e-4, 1e-2, 1.0, 100.0)
KALMAN_FLOOR_GRID = (1e-6, 1e-4, 1e-2)
TARGET_SHIFT = 17


class HarnessStatus(str, Enum):
    MEASURED_CONFORMANCE_SENTINEL = "MEASURED_CONFORMANCE_SENTINEL"
    ABSTAIN_INVALID_INPUT = "ABSTAIN_INVALID_INPUT"
    ABSTAIN_NUMERICAL_FAILURE = "ABSTAIN_NUMERICAL_FAILURE"


@dataclass(frozen=True, slots=True)
class DevelopmentHarnessContract:
    contract_id: str
    seed: int
    surface_steps: int
    artifact_kind: str
    artifact_level: float
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class BlockBaselineResult:
    source_artifact_id: str
    source_artifact_sha256: str
    block_start: int
    block_end: int
    block_payload_sha256: str
    sample_count: int
    channel_count: int
    measurements: tuple[BaselineMeasurement, ...]

    def as_mapping(self) -> dict[str, Any]:
        return {
            "source_artifact_id": self.source_artifact_id,
            "source_artifact_sha256": self.source_artifact_sha256,
            "block_start": self.block_start,
            "block_end": self.block_end,
            "block_payload_sha256": self.block_payload_sha256,
            "sample_count": self.sample_count,
            "channel_count": self.channel_count,
            "measurements": [item.as_mapping() for item in self.measurements],
        }


@dataclass(frozen=True, slots=True)
class DecoderScore:
    decoder_family: str
    status: HarnessStatus
    selected_parameter: float | None
    validation_normalized_squared_error: float | None
    test_normalized_squared_error: float | None
    reason: str | None

    def as_mapping(self) -> dict[str, Any]:
        return {
            "decoder_family": self.decoder_family,
            "status": self.status.value,
            "selected_parameter": self.selected_parameter,
            "validation_normalized_squared_error": (
                self.validation_normalized_squared_error
            ),
            "test_normalized_squared_error": self.test_normalized_squared_error,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class DecoderLossSentinel:
    decoder_family: str
    status: HarnessStatus
    artifact: DecoderScore
    matched_undegraded: DecoderScore
    normalized_squared_error_loss: float | None
    reason: str | None

    def as_mapping(self) -> dict[str, Any]:
        return {
            "decoder_family": self.decoder_family,
            "status": self.status.value,
            "artifact": self.artifact.as_mapping(),
            "matched_undegraded": self.matched_undegraded.as_mapping(),
            "normalized_squared_error_loss": self.normalized_squared_error_loss,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentHarnessSentinel:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: HarnessStatus
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_baselines: BlockBaselineResult
    distinguishability: DistinguishabilityCollapseResult
    decoder_losses: tuple[DecoderLossSentinel, ...]
    target_shift_controls: tuple[DecoderLossSentinel, ...]
    randomized_observer_controls: tuple[DecoderLossSentinel, ...]
    provider_metric_statuses: tuple[tuple[str, str], ...]
    raw_observations_embedded: bool
    task_targets_embedded: bool
    predictions_embedded: bool
    model_parameters_embedded: bool
    evidence_class: str
    scientific_claim_authority: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "observer_artifact_id": self.observer_artifact_id,
            "observer_artifact_sha256": self.observer_artifact_sha256,
            "training_block_baselines": self.training_block_baselines.as_mapping(),
            "distinguishability": self.distinguishability.as_mapping(),
            "decoder_losses": [item.as_mapping() for item in self.decoder_losses],
            "target_shift_controls": [
                item.as_mapping() for item in self.target_shift_controls
            ],
            "randomized_observer_controls": [
                item.as_mapping() for item in self.randomized_observer_controls
            ],
            "provider_metric_statuses": dict(self.provider_metric_statuses),
            "raw_observations_embedded": self.raw_observations_embedded,
            "task_targets_embedded": self.task_targets_embedded,
            "predictions_embedded": self.predictions_embedded,
            "model_parameters_embedded": self.model_parameters_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


@dataclass(frozen=True, slots=True)
class _Standardization:
    means: Vector
    scales: Vector


@dataclass(frozen=True, slots=True)
class _RidgeModel:
    feature_standardization: _Standardization
    target_standardization: _Standardization
    weights: Matrix
    alpha: float


@dataclass(frozen=True, slots=True)
class _KalmanModel:
    observation_standardization: _Standardization
    target_standardization: _Standardization
    dynamics: Matrix
    measurement: Matrix
    process_covariance: Matrix
    measurement_covariance: Matrix
    covariance_floor: float


class HarnessAuthorizationError(ValueError):
    """Raised when a B0.7 request exceeds the single sentinel authority."""


def validate_development_harness_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="HARNESS_CONTRACT_TYPE",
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
                code="HARNESS_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_HARNESS_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="HARNESS_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.7 harness contract; "
                    f"expected={EXPECTED_HARNESS_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            load_development_pilot_preregistration(root)
            execution_contract = load_development_execution_contract(root)
            load_distinguishability_collapse_contract(root)
            load_development_baseline_contract(root)
            bindings = value["bindings"]
            scope = value["sentinel_scope"]
            partition = value["temporal_partition"]
            implementation = value["implementation"]
            pilot_value = json.loads(
                (root / PILOT_RELATIVE_PATH).read_text(encoding="utf-8")
            )
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="HARNESS_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "pilot_preregistration": PILOT_RELATIVE_PATH,
                "development_execution_contract": EXECUTION_RELATIVE_PATH,
                "distinguishability_collapse_contract": COLLAPSE_RELATIVE_PATH,
                "measurement_baseline_contract": BASELINE_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="HARNESS_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the four frozen bindings",
                    )
                )
            else:
                for name, relative_path in expected_bindings.items():
                    binding = bindings[name]
                    actual_digest = file_sha256(root / relative_path)
                    if not isinstance(binding, Mapping) or binding != {
                        "path": relative_path.as_posix(),
                        "sha256": actual_digest,
                    }:
                        issues.append(
                            ProtocolIssue(
                                code="HARNESS_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
            pilot_partition = pilot_value["decoder_pilot"]["temporal_partition"]
            expected_partition = {
                "feature_indices": pilot_value["measurement_bundle"][
                    "feature_estimation_indices"
                ],
                "decoder_train_indices": pilot_partition["train_indices"],
                "train_validation_purge_indices": pilot_partition[
                    "train_validation_purge_indices"
                ],
                "decoder_validation_indices": pilot_partition[
                    "validation_indices"
                ],
                "validation_test_purge_indices": pilot_partition[
                    "validation_test_purge_indices"
                ],
                "decoder_test_indices": pilot_partition["test_indices"],
                "purged_samples_used": pilot_partition["purged_samples_used"],
                "maximum_observation_window_steps": pilot_partition[
                    "maximum_observation_window_steps"
                ],
                "purge_width_steps": pilot_partition["purge_width_steps"],
                "purge_rule": pilot_partition["purge_rule"],
            }
            if not isinstance(partition, Mapping) or partition != expected_partition:
                issues.append(
                    ProtocolIssue(
                        code="HARNESS_PARTITION_INVALID",
                        path="$.temporal_partition",
                        message="must exactly preserve the frozen B0.6 partition",
                    )
                )

            pilot_split = pilot_value["split_policy"]
            if (
                not isinstance(scope, Mapping)
                or scope.get("role") != pilot_split["future_pilot_role"]
                or scope.get("seed") not in pilot_split["development_seeds"]
                or scope.get("surface_steps")
                != execution_contract.generator.default_steps
            ):
                issues.append(
                    ProtocolIssue(
                        code="HARNESS_SCOPE_INVALID",
                        path="$.sentinel_scope",
                        message=(
                            "must remain inside the B0.6 development role and "
                            "the frozen B0.2 default surface"
                        ),
                    )
                )

            pilot_controls = pilot_value["controls"]
            if (
                not isinstance(implementation, Mapping)
                or implementation.get("target_shift_control")
                != pilot_controls["training_target_shift"]
                or implementation.get("target_shift_evaluation")
                != pilot_controls["shifted_target_evaluation"]
            ):
                issues.append(
                    ProtocolIssue(
                        code="HARNESS_IMPLEMENTATION_INVALID",
                        path="$.implementation",
                        message="must preserve the frozen B0.6 control semantics",
                    )
                )
    return ProtocolValidationReport(tuple(issues))


def load_development_harness_contract(repo_root: Path) -> DevelopmentHarnessContract:
    root = repo_root.resolve()
    value = json.loads((root / HARNESS_RELATIVE_PATH).read_text(encoding="utf-8"))
    report = validate_development_harness_contract(value, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.7 harness contract: {rendered}")
    scope = value["sentinel_scope"]
    return DevelopmentHarnessContract(
        contract_id=value["contract_id"],
        seed=scope["seed"],
        surface_steps=scope["surface_steps"],
        artifact_kind=scope["artifact_kind"],
        artifact_level=scope["artifact_level"],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _transpose(matrix: Matrix) -> Matrix:
    if not matrix:
        raise ValueError("matrix must not be empty")
    return tuple(tuple(column) for column in zip(*matrix, strict=True))


def _matmul(left: Matrix, right: Matrix) -> Matrix:
    columns = _transpose(right)
    if not left or len(left[0]) != len(right):
        raise ValueError("matrix dimensions do not align")
    return tuple(
        tuple(math.fsum(a * b for a, b in zip(row, column, strict=True)) for column in columns)
        for row in left
    )


def _matvec(matrix: Matrix, vector: Vector) -> Vector:
    return tuple(
        math.fsum(a * b for a, b in zip(row, vector, strict=True))
        for row in matrix
    )


def _identity(dimension: int) -> Matrix:
    return tuple(
        tuple(1.0 if row == column else 0.0 for column in range(dimension))
        for row in range(dimension)
    )


def _matrix_add(left: Matrix, right: Matrix) -> Matrix:
    return tuple(
        tuple(a + b for a, b in zip(left_row, right_row, strict=True))
        for left_row, right_row in zip(left, right, strict=True)
    )


def _matrix_subtract(left: Matrix, right: Matrix) -> Matrix:
    return tuple(
        tuple(a - b for a, b in zip(left_row, right_row, strict=True))
        for left_row, right_row in zip(left, right, strict=True)
    )


def _solve(left: Matrix, right: Matrix) -> Matrix:
    dimension = len(left)
    if (
        dimension == 0
        or any(len(row) != dimension for row in left)
        or len(right) != dimension
        or not right
    ):
        raise ValueError("linear system dimensions are invalid")
    output_columns = len(right[0])
    if output_columns == 0 or any(len(row) != output_columns for row in right):
        raise ValueError("linear system right side is invalid")
    augmented = [list(left_row) + list(right_row) for left_row, right_row in zip(left, right, strict=True)]
    for column in range(dimension):
        pivot_row = max(
            range(column, dimension),
            key=lambda row: abs(augmented[row][column]),
        )
        pivot = augmented[pivot_row][column]
        if not math.isfinite(pivot) or abs(pivot) <= PIVOT_TOLERANCE:
            raise ArithmeticError("linear system is singular")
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
            if factor == 0.0:
                continue
            augmented[row] = [
                value - factor * pivot_value
                for value, pivot_value in zip(
                    augmented[row], augmented[column], strict=True
                )
            ]
    result = tuple(
        tuple(row[dimension : dimension + output_columns]) for row in augmented
    )
    if any(not math.isfinite(value) for row in result for value in row):
        raise ArithmeticError("linear solve produced a nonfinite value")
    return result


def _inverse(matrix: Matrix) -> Matrix:
    return _solve(matrix, _identity(len(matrix)))


def _standardization(rows: Matrix) -> _Standardization:
    if not rows or not rows[0]:
        raise ValueError("data matrix must not be empty")
    width = len(rows[0])
    if any(
        len(row) != width
        or any(not math.isfinite(float(value)) for value in row)
        for row in rows
    ):
        raise ValueError("data matrix must be rectangular and finite")
    count = len(rows)
    means = tuple(
        math.fsum(row[column] for row in rows) / count for column in range(width)
    )
    scales = tuple(
        math.sqrt(
            math.fsum((row[column] - means[column]) ** 2 for row in rows) / count
        )
        for column in range(width)
    )
    return _Standardization(
        means=means,
        scales=tuple(scale if scale > PIVOT_TOLERANCE else 1.0 for scale in scales),
    )


def _apply_standardization(rows: Matrix, statistics: _Standardization) -> Matrix:
    return tuple(
        tuple(
            (value - mean) / scale
            for value, mean, scale in zip(
                row, statistics.means, statistics.scales, strict=True
            )
        )
        for row in rows
    )


def _inverse_target_standardization(
    rows: Matrix, statistics: _Standardization
) -> Matrix:
    return tuple(
        tuple(
            value * scale + mean
            for value, mean, scale in zip(
                row, statistics.means, statistics.scales, strict=True
            )
        )
        for row in rows
    )


def _ridge_weights(features: Matrix, targets: Matrix, alpha: float) -> Matrix:
    transpose = _transpose(features)
    gram = [list(row) for row in _matmul(transpose, features)]
    for index in range(len(gram)):
        gram[index][index] += alpha
    return _solve(tuple(tuple(row) for row in gram), _matmul(transpose, targets))


def _predict_linear(features: Matrix, weights: Matrix) -> Matrix:
    return _matmul(features, weights)


def _fit_ridge(features: Matrix, targets: Matrix, alpha: float) -> _RidgeModel:
    feature_statistics = _standardization(features)
    target_statistics = _standardization(targets)
    standardized_features = _apply_standardization(features, feature_statistics)
    standardized_targets = _apply_standardization(targets, target_statistics)
    weights = _ridge_weights(standardized_features, standardized_targets, alpha)
    return _RidgeModel(
        feature_standardization=feature_statistics,
        target_standardization=target_statistics,
        weights=weights,
        alpha=alpha,
    )


def _predict_ridge(model: _RidgeModel, features: Matrix) -> Matrix:
    standardized = _apply_standardization(
        features, model.feature_standardization
    )
    predictions = _predict_linear(standardized, model.weights)
    return _inverse_target_standardization(
        predictions, model.target_standardization
    )


def _normalized_squared_error(
    predictions: Matrix,
    targets: Matrix,
    training_target_mean: Vector,
) -> float:
    numerator = math.fsum(
        (prediction - target) ** 2
        for prediction_row, target_row in zip(predictions, targets, strict=True)
        for prediction, target in zip(prediction_row, target_row, strict=True)
    )
    denominator = math.fsum(
        (target - mean) ** 2
        for target_row in targets
        for target, mean in zip(target_row, training_target_mean, strict=True)
    )
    if denominator <= PIVOT_TOLERANCE:
        raise ArithmeticError("target evaluation energy is zero")
    value = numerator / denominator
    if not math.isfinite(value):
        raise ArithmeticError("normalized squared error is nonfinite")
    return value


def _shift_targets(targets: Matrix) -> Matrix:
    offset = TARGET_SHIFT % len(targets)
    return targets[-offset:] + targets[:-offset]


def _select_ridge(
    observations: Matrix,
    targets: Matrix,
    *,
    shift_training_targets: bool,
) -> DecoderScore:
    train_x = observations[TRAIN_START:TRAIN_END]
    train_y = targets[TRAIN_START:TRAIN_END]
    if shift_training_targets:
        train_y = _shift_targets(train_y)
    validation_x = observations[VALIDATION_START:VALIDATION_END]
    validation_y = targets[VALIDATION_START:VALIDATION_END]
    test_x = observations[TEST_START:TEST_END]
    test_y = targets[TEST_START:TEST_END]
    training_mean = _standardization(targets[TRAIN_START:TRAIN_END]).means
    candidates: list[tuple[float, float, _RidgeModel]] = []
    try:
        for alpha in RIDGE_GRID:
            model = _fit_ridge(train_x, train_y, alpha)
            validation_error = _normalized_squared_error(
                _predict_ridge(model, validation_x), validation_y, training_mean
            )
            candidates.append((validation_error, alpha, model))
        validation_error, alpha, selected = min(
            candidates, key=lambda item: (item[0], item[1])
        )
        test_error = _normalized_squared_error(
            _predict_ridge(selected, test_x), test_y, training_mean
        )
    except (ArithmeticError, OverflowError, ValueError) as exc:
        return DecoderScore(
            decoder_family="ridge_linear",
            status=HarnessStatus.ABSTAIN_NUMERICAL_FAILURE,
            selected_parameter=None,
            validation_normalized_squared_error=None,
            test_normalized_squared_error=None,
            reason=str(exc),
        )
    return DecoderScore(
        decoder_family="ridge_linear",
        status=HarnessStatus.MEASURED_CONFORMANCE_SENTINEL,
        selected_parameter=alpha,
        validation_normalized_squared_error=validation_error,
        test_normalized_squared_error=test_error,
        reason=None,
    )


def _covariance(rows: Matrix) -> Matrix:
    if not rows:
        raise ValueError("covariance requires at least one row")
    width = len(rows[0])
    return tuple(
        tuple(
            math.fsum(row[left] * row[right] for row in rows) / len(rows)
            for right in range(width)
        )
        for left in range(width)
    )


def _add_diagonal(matrix: Matrix, value: float) -> Matrix:
    return tuple(
        tuple(
            item + value if row == column else item
            for column, item in enumerate(matrix_row)
        )
        for row, matrix_row in enumerate(matrix)
    )


def _residuals(actual: Matrix, predicted: Matrix) -> Matrix:
    return tuple(
        tuple(a - p for a, p in zip(actual_row, predicted_row, strict=True))
        for actual_row, predicted_row in zip(actual, predicted, strict=True)
    )


def _fit_kalman(
    observations: Matrix,
    targets: Matrix,
    covariance_floor: float,
) -> _KalmanModel:
    observation_statistics = _standardization(observations)
    target_statistics = _standardization(targets)
    standardized_observations = _apply_standardization(
        observations, observation_statistics
    )
    standardized_targets = _apply_standardization(targets, target_statistics)

    dynamics_weights = _ridge_weights(
        standardized_targets[:-1], standardized_targets[1:], 1e-6
    )
    dynamics = _transpose(dynamics_weights)
    predicted_targets = tuple(
        _matvec(dynamics, state) for state in standardized_targets[:-1]
    )
    process_covariance = _add_diagonal(
        _covariance(_residuals(standardized_targets[1:], predicted_targets)),
        covariance_floor,
    )

    measurement_weights = _ridge_weights(
        standardized_targets, standardized_observations, 1e-6
    )
    measurement = _transpose(measurement_weights)
    predicted_observations = tuple(
        _matvec(measurement, state) for state in standardized_targets
    )
    measurement_covariance = _add_diagonal(
        _covariance(
            _residuals(standardized_observations, predicted_observations)
        ),
        covariance_floor,
    )
    return _KalmanModel(
        observation_standardization=observation_statistics,
        target_standardization=target_statistics,
        dynamics=dynamics,
        measurement=measurement,
        process_covariance=process_covariance,
        measurement_covariance=measurement_covariance,
        covariance_floor=covariance_floor,
    )


def _filter_kalman(model: _KalmanModel, observations: Matrix) -> Matrix:
    standardized_observations = _apply_standardization(
        observations, model.observation_standardization
    )
    state_dimension = len(model.dynamics)
    state = tuple(0.0 for _ in range(state_dimension))
    covariance = _identity(state_dimension)
    identity = _identity(state_dimension)
    dynamics_transpose = _transpose(model.dynamics)
    measurement_transpose = _transpose(model.measurement)
    standardized_predictions: list[Vector] = []
    for observation in standardized_observations:
        predicted_state = _matvec(model.dynamics, state)
        predicted_covariance = _matrix_add(
            _matmul(
                _matmul(model.dynamics, covariance), dynamics_transpose
            ),
            model.process_covariance,
        )
        innovation = tuple(
            observed - predicted
            for observed, predicted in zip(
                observation,
                _matvec(model.measurement, predicted_state),
                strict=True,
            )
        )
        innovation_covariance = _matrix_add(
            _matmul(
                _matmul(model.measurement, predicted_covariance),
                measurement_transpose,
            ),
            model.measurement_covariance,
        )
        kalman_gain = _matmul(
            _matmul(predicted_covariance, measurement_transpose),
            _inverse(innovation_covariance),
        )
        correction = _matvec(kalman_gain, innovation)
        state = tuple(
            predicted + delta
            for predicted, delta in zip(predicted_state, correction, strict=True)
        )
        identity_minus_gain = _matrix_subtract(
            identity, _matmul(kalman_gain, model.measurement)
        )
        covariance = _matrix_add(
            _matmul(
                _matmul(identity_minus_gain, predicted_covariance),
                _transpose(identity_minus_gain),
            ),
            _matmul(
                _matmul(kalman_gain, model.measurement_covariance),
                _transpose(kalman_gain),
            ),
        )
        standardized_predictions.append(state)
    return _inverse_target_standardization(
        tuple(standardized_predictions), model.target_standardization
    )


def _select_kalman(
    observations: Matrix,
    targets: Matrix,
    *,
    shift_training_targets: bool,
) -> DecoderScore:
    train_x = observations[TRAIN_START:TRAIN_END]
    train_y = targets[TRAIN_START:TRAIN_END]
    if shift_training_targets:
        train_y = _shift_targets(train_y)
    validation_x = observations[VALIDATION_START:VALIDATION_END]
    validation_y = targets[VALIDATION_START:VALIDATION_END]
    test_x = observations[TEST_START:TEST_END]
    test_y = targets[TEST_START:TEST_END]
    training_mean = _standardization(targets[TRAIN_START:TRAIN_END]).means
    candidates: list[tuple[float, float, _KalmanModel]] = []
    try:
        for covariance_floor in KALMAN_FLOOR_GRID:
            model = _fit_kalman(train_x, train_y, covariance_floor)
            validation_error = _normalized_squared_error(
                _filter_kalman(model, validation_x), validation_y, training_mean
            )
            candidates.append((validation_error, covariance_floor, model))
        validation_error, covariance_floor, selected = min(
            candidates, key=lambda item: (item[0], -item[1])
        )
        test_error = _normalized_squared_error(
            _filter_kalman(selected, test_x), test_y, training_mean
        )
    except (ArithmeticError, OverflowError, ValueError) as exc:
        return DecoderScore(
            decoder_family="kalman_filter",
            status=HarnessStatus.ABSTAIN_NUMERICAL_FAILURE,
            selected_parameter=None,
            validation_normalized_squared_error=None,
            test_normalized_squared_error=None,
            reason=str(exc),
        )
    return DecoderScore(
        decoder_family="kalman_filter",
        status=HarnessStatus.MEASURED_CONFORMANCE_SENTINEL,
        selected_parameter=covariance_floor,
        validation_normalized_squared_error=validation_error,
        test_normalized_squared_error=test_error,
        reason=None,
    )


def _decoder_score(
    family: str,
    observations: Matrix,
    targets: Matrix,
    *,
    shift_training_targets: bool,
) -> DecoderScore:
    if family == "ridge_linear":
        return _select_ridge(
            observations,
            targets,
            shift_training_targets=shift_training_targets,
        )
    if family == "kalman_filter":
        return _select_kalman(
            observations,
            targets,
            shift_training_targets=shift_training_targets,
        )
    raise ValueError(f"unknown decoder family: {family}")


def _decoder_loss(
    family: str,
    artifact: ObservationArtifact,
    control: ObservationArtifact,
    targets: Matrix,
    *,
    shift_training_targets: bool,
) -> DecoderLossSentinel:
    artifact_score = _decoder_score(
        family,
        artifact.observations,
        targets,
        shift_training_targets=shift_training_targets,
    )
    control_score = _decoder_score(
        family,
        control.observations,
        targets,
        shift_training_targets=shift_training_targets,
    )
    if (
        artifact_score.status is not HarnessStatus.MEASURED_CONFORMANCE_SENTINEL
        or control_score.status
        is not HarnessStatus.MEASURED_CONFORMANCE_SENTINEL
        or artifact_score.test_normalized_squared_error is None
        or control_score.test_normalized_squared_error is None
    ):
        return DecoderLossSentinel(
            decoder_family=family,
            status=HarnessStatus.ABSTAIN_NUMERICAL_FAILURE,
            artifact=artifact_score,
            matched_undegraded=control_score,
            normalized_squared_error_loss=None,
            reason="artifact or matched control decoder abstained",
        )
    loss = (
        artifact_score.test_normalized_squared_error
        - control_score.test_normalized_squared_error
    )
    if not math.isfinite(loss):
        return DecoderLossSentinel(
            decoder_family=family,
            status=HarnessStatus.ABSTAIN_NUMERICAL_FAILURE,
            artifact=artifact_score,
            matched_undegraded=control_score,
            normalized_squared_error_loss=None,
            reason="decoder loss is nonfinite",
        )
    return DecoderLossSentinel(
        decoder_family=family,
        status=HarnessStatus.MEASURED_CONFORMANCE_SENTINEL,
        artifact=artifact_score,
        matched_undegraded=control_score,
        normalized_squared_error_loss=loss,
        reason=None,
    )


def _training_block_baselines(
    repo_root: Path,
    surface: DevelopmentSurface,
    artifact: ObservationArtifact,
) -> BlockBaselineResult:
    contract = load_development_baseline_contract(repo_root)
    observations = artifact.observations[TRAIN_START:TRAIN_END]
    block_payload_sha256 = canonical_json_sha256(
        {
            "source_artifact_sha256": artifact.payload_sha256,
            "block_start": TRAIN_START,
            "block_end": TRAIN_END,
            "observations": observations,
        }
    )
    sliced = replace(artifact, observations=observations)
    measured = _measure_artifact(
        contract,
        source_seed=surface.receipt.seed,
        artifact=sliced,
    )
    return BlockBaselineResult(
        source_artifact_id=artifact.artifact_id,
        source_artifact_sha256=artifact.payload_sha256,
        block_start=TRAIN_START,
        block_end=TRAIN_END,
        block_payload_sha256=block_payload_sha256,
        sample_count=measured.sample_count,
        channel_count=measured.channel_count,
        measurements=measured.measurements,
    )


def _resolve_sentinel_artifacts(
    surface: DevelopmentSurface,
    contract: DevelopmentHarnessContract,
) -> tuple[ObservationArtifact, ObservationArtifact, ObservationArtifact]:
    if (
        surface.receipt.role != "development"
        or surface.receipt.seed != contract.seed
        or surface.receipt.steps != contract.surface_steps
    ):
        raise HarnessAuthorizationError(
            "B0.7 permits only the exact development seed and 96-step surface"
        )
    matches = tuple(
        artifact
        for artifact in surface.degradations
        if artifact.kind == contract.artifact_kind
        and artifact.level == contract.artifact_level
    )
    if len(matches) != 1:
        raise HarnessAuthorizationError(
            "exactly one frozen sentinel degradation must be present"
        )
    artifact = matches[0]
    if artifact.matched_undegraded_control_id != surface.undegraded_control.artifact_id:
        raise HarnessAuthorizationError("matched undegraded control lineage is invalid")
    randomized_matches = tuple(
        control
        for control in surface.randomized_observer_controls
        if control.artifact_id == artifact.matched_randomized_control_id
    )
    if len(randomized_matches) != 1:
        raise HarnessAuthorizationError("matched randomized control is unresolved")
    return artifact, surface.undegraded_control, randomized_matches[0]


def run_development_harness_sentinel(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
) -> DevelopmentHarnessSentinel:
    """Run the one authorized ephemeral B0.7 conformance sentinel in memory."""

    root = repo_root.resolve()
    contract = load_development_harness_contract(root)
    surface_report = validate_development_surface(surface, repo_root=root)
    if not surface_report.valid:
        rendered = "; ".join(issue.render() for issue in surface_report.issues)
        raise HarnessAuthorizationError(f"invalid B0.2 surface: {rendered}")
    artifact, undegraded, randomized = _resolve_sentinel_artifacts(
        surface, contract
    )
    targets = surface.oracle.task_target.values
    baselines = _training_block_baselines(root, surface, artifact)
    distinguishability = compute_distinguishability_collapse(
        root, surface=surface, artifact=artifact
    )
    families = ("ridge_linear", "kalman_filter")
    decoder_losses = tuple(
        _decoder_loss(
            family,
            artifact,
            undegraded,
            targets,
            shift_training_targets=False,
        )
        for family in families
    )
    target_shift_controls = tuple(
        _decoder_loss(
            family,
            artifact,
            undegraded,
            targets,
            shift_training_targets=True,
        )
        for family in families
    )
    randomized_controls = tuple(
        _decoder_loss(
            family,
            randomized,
            undegraded,
            targets,
            shift_training_targets=False,
        )
        for family in families
    )
    all_losses = (*decoder_losses, *target_shift_controls, *randomized_controls)
    baselines_measured = all(
        measurement.status is BaselineStatus.MEASURED
        and measurement.value is not None
        and math.isfinite(measurement.value)
        for measurement in baselines.measurements
    )
    distinguishability_measured = (
        distinguishability.status
        is CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL
        and distinguishability.value is not None
        and math.isfinite(distinguishability.value)
    )
    status = (
        HarnessStatus.MEASURED_CONFORMANCE_SENTINEL
        if baselines_measured
        and distinguishability_measured
        and all(
            item.status is HarnessStatus.MEASURED_CONFORMANCE_SENTINEL
            for item in all_losses
        )
        else HarnessStatus.ABSTAIN_NUMERICAL_FAILURE
    )
    return DevelopmentHarnessSentinel(
        schema_version="b0.development_harness_sentinel.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / HARNESS_RELATIVE_PATH),
        status=status,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        observer_artifact_id=artifact.artifact_id,
        observer_artifact_sha256=artifact.payload_sha256,
        training_block_baselines=baselines,
        distinguishability=distinguishability,
        decoder_losses=decoder_losses,
        target_shift_controls=target_shift_controls,
        randomized_observer_controls=randomized_controls,
        provider_metric_statuses=(
            (
                "projection_shadow_fidelity",
                "ABSTAIN_PROVIDER_EXECUTION_NOT_AUTHORIZED",
            ),
            (
                "local_geodesic_distortion",
                "ABSTAIN_PROVIDER_EXECUTION_NOT_AUTHORIZED",
            ),
        ),
        raw_observations_embedded=False,
        task_targets_embedded=False,
        predictions_embedded=False,
        model_parameters_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
