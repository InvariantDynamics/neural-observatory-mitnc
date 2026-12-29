"""B0.5 development-only simple measurement baselines."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import math
from pathlib import Path
from typing import Any

from .execution import (
    EXECUTION_RELATIVE_PATH,
    load_development_execution_contract,
)
from .protocols import (
    PROTOCOL_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
    validate_b0_contract,
)
from .synthetic import (
    DevelopmentSurface,
    ObservationArtifact,
    validate_development_surface,
)


BASELINE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-measurement-baselines-v0.1.schema.json"
)
BASELINE_RELATIVE_PATH = Path(
    "protocols/b0/development-measurement-baselines-v0.1.json"
)
BASELINE_CONTRACT_ID = "b0-development-measurement-baselines-v0.1"
EXPECTED_BASELINE_CANONICAL_SHA256 = (
    "a325e856e85f4e578798eeccc65987a00aaa4733b4881cdaad897f100270016f"
)
BASELINE_IDS = (
    "signal_to_noise_ratio",
    "effective_rank",
    "random_projection_reconstruction_error",
)


class BaselineStatus(str, Enum):
    MEASURED = "MEASURED"
    ABSTAIN_ZERO_ENERGY = "ABSTAIN_ZERO_ENERGY"


class BaselineAuthorizationError(ValueError):
    """Raised when a request exceeds the frozen B0.5 authority."""


@dataclass(frozen=True, slots=True)
class BaselineDefinition:
    baseline_id: str
    direction: str
    unit: str


@dataclass(frozen=True, slots=True)
class DevelopmentBaselineContract:
    contract_id: str
    definitions: tuple[BaselineDefinition, ...]
    execution_authority: str
    allowed_role: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class BaselineMeasurement:
    baseline_id: str
    status: BaselineStatus
    value: float | None
    direction: str
    unit: str
    reason: str | None

    def as_mapping(self) -> dict[str, Any]:
        return {
            "baseline_id": self.baseline_id,
            "status": self.status.value,
            "value": self.value,
            "direction": self.direction,
            "unit": self.unit,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class ArtifactBaselineRecord:
    artifact_id: str
    artifact_payload_sha256: str
    kind: str
    level: float
    sample_count: int
    channel_count: int
    centered_observation_power: float
    declared_noise_variance: float
    random_projection_dimension: int
    measurements: tuple[BaselineMeasurement, ...]

    def as_mapping(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "artifact_payload_sha256": self.artifact_payload_sha256,
            "kind": self.kind,
            "level": self.level,
            "sample_count": self.sample_count,
            "channel_count": self.channel_count,
            "centered_observation_power": self.centered_observation_power,
            "declared_noise_variance": self.declared_noise_variance,
            "random_projection_dimension": self.random_projection_dimension,
            "measurements": [
                measurement.as_mapping() for measurement in self.measurements
            ],
        }


@dataclass(frozen=True, slots=True)
class DevelopmentBaselinePackage:
    schema_version: str
    contract_id: str
    contract_sha256: str
    role: str
    source_seed: int
    source_generation_payload_sha256: str
    records: tuple[ArtifactBaselineRecord, ...]
    raw_observations_embedded: bool
    latent_states_embedded: bool
    task_targets_embedded: bool
    decoder_outcomes_embedded: bool
    structural_metrics_embedded: bool
    evidence_class: str
    scientific_claim_authority: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "role": self.role,
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "record_count": len(self.records),
            "records": [record.as_mapping() for record in self.records],
            "raw_observations_embedded": self.raw_observations_embedded,
            "latent_states_embedded": self.latent_states_embedded,
            "task_targets_embedded": self.task_targets_embedded,
            "decoder_outcomes_embedded": self.decoder_outcomes_embedded,
            "structural_metrics_embedded": self.structural_metrics_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(
        value,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def validate_development_baseline_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="BASELINE_CONTRACT_TYPE",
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
                code="BASELINE_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_BASELINE_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="BASELINE_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.5 baseline contract; "
                    f"expected={EXPECTED_BASELINE_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )

    if repo_root is not None:
        root = repo_root.resolve()
        try:
            b0_report = validate_b0_contract(root)
            issues.extend(b0_report.issues)
            load_development_execution_contract(root)
            bindings = value["bindings"]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="BASELINE_CONTRACT_BINDING_INVALID",
                    path="$.bindings",
                    message=f"cannot validate bound contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "observer_surface_protocol": PROTOCOL_RELATIVE_PATH,
                "development_execution_contract": EXECUTION_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping):
                issues.append(
                    ProtocolIssue(
                        code="BASELINE_CONTRACT_BINDING_INVALID",
                        path="$.bindings",
                        message="must be an object",
                    )
                )
            else:
                for name, relative_path in expected_bindings.items():
                    binding = bindings.get(name)
                    try:
                        actual_digest = file_sha256(root / relative_path)
                    except OSError as exc:
                        issues.append(
                            ProtocolIssue(
                                code="BASELINE_CONTRACT_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message=f"cannot read bound artifact: {exc}",
                            )
                        )
                        continue
                    if not isinstance(binding, Mapping) or binding != {
                        "path": relative_path.as_posix(),
                        "sha256": actual_digest,
                    }:
                        issues.append(
                            ProtocolIssue(
                                code="BASELINE_CONTRACT_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
    return ProtocolValidationReport(tuple(issues))


def load_development_baseline_contract(
    repo_root: Path,
) -> DevelopmentBaselineContract:
    root = repo_root.resolve()
    value = json.loads(
        (root / BASELINE_RELATIVE_PATH).read_text(encoding="utf-8")
    )
    report = validate_development_baseline_contract(value, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.5 baseline contract: {rendered}")
    definitions = tuple(
        BaselineDefinition(
            baseline_id=baseline_id,
            direction=definition["direction"],
            unit=definition["unit"],
        )
        for baseline_id, definition in value["baseline_definitions"].items()
    )
    return DevelopmentBaselineContract(
        contract_id=value["contract_id"],
        definitions=definitions,
        execution_authority=value["authority"]["execution_authority"],
        allowed_role=value["authority"]["allowed_role"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _standard_normal(seed: int, channel_count: int, *indices: int) -> float:
    counter = ":".join(str(index) for index in indices)
    material = (
        f"{BASELINE_CONTRACT_ID}:{seed}:{channel_count}:{counter}"
    ).encode("utf-8")
    raw = sha256(material).digest()
    denominator = float(1 << 64)
    uniform_one = (int.from_bytes(raw[:8], "big") + 0.5) / denominator
    uniform_two = (int.from_bytes(raw[8:16], "big") + 0.5) / denominator
    return math.sqrt(-2.0 * math.log(uniform_one)) * math.cos(
        2.0 * math.pi * uniform_two
    )


def _random_orthonormal_basis(
    seed: int, channel_count: int, projection_dimension: int
) -> tuple[tuple[float, ...], ...]:
    basis: list[tuple[float, ...]] = []
    for basis_index in range(projection_dimension):
        residual = [
            _standard_normal(seed, channel_count, basis_index, channel_index)
            for channel_index in range(channel_count)
        ]
        for previous in basis:
            projection = sum(
                value * basis_value
                for value, basis_value in zip(residual, previous, strict=True)
            )
            residual = [
                value - projection * basis_value
                for value, basis_value in zip(residual, previous, strict=True)
            ]
        norm = math.sqrt(sum(value * value for value in residual))
        if not math.isfinite(norm) or norm <= 1e-12:
            raise RuntimeError("deterministic random projection basis failed")
        basis.append(tuple(value / norm for value in residual))
    return tuple(basis)


def _symmetric_eigenvalues(matrix: tuple[tuple[float, ...], ...]) -> tuple[float, ...]:
    dimension = len(matrix)
    if dimension == 1:
        return (matrix[0][0],)
    values = [list(row) for row in matrix]
    max_iterations = 64 * dimension * dimension
    for _ in range(max_iterations):
        off_diagonal, row_index, column_index = max(
            (
                (abs(values[row][column]), row, column)
                for row in range(dimension)
                for column in range(row + 1, dimension)
            ),
            key=lambda item: item[0],
        )
        diagonal_scale = max(
            off_diagonal,
            *(abs(values[index][index]) for index in range(dimension)),
        )
        if diagonal_scale == 0.0:
            break
        if off_diagonal <= 1e-14 * diagonal_scale:
            break
        p = row_index
        q = column_index
        app = values[p][p]
        aqq = values[q][q]
        apq = values[p][q]
        angle = 0.5 * math.atan2(2.0 * apq, aqq - app)
        cosine = math.cos(angle)
        sine = math.sin(angle)
        for index in range(dimension):
            if index in (p, q):
                continue
            aip = values[index][p]
            aiq = values[index][q]
            rotated_p = cosine * aip - sine * aiq
            rotated_q = sine * aip + cosine * aiq
            values[index][p] = rotated_p
            values[p][index] = rotated_p
            values[index][q] = rotated_q
            values[q][index] = rotated_q
        values[p][p] = (
            cosine * cosine * app
            - 2.0 * sine * cosine * apq
            + sine * sine * aqq
        )
        values[q][q] = (
            sine * sine * app
            + 2.0 * sine * cosine * apq
            + cosine * cosine * aqq
        )
        values[p][q] = 0.0
        values[q][p] = 0.0
    else:
        raise RuntimeError("symmetric Jacobi eigensolver did not converge")
    return tuple(values[index][index] for index in range(dimension))


def _finite_fsum(values: Any, *, field: str) -> float:
    try:
        total = math.fsum(values)
    except (OverflowError, ValueError) as exc:
        raise BaselineAuthorizationError(f"{field} must remain finite") from exc
    if not math.isfinite(total):
        raise BaselineAuthorizationError(f"{field} must remain finite")
    return total


def _center_observations(
    artifact: ObservationArtifact,
) -> tuple[tuple[tuple[float, ...], ...], int, int]:
    channel_ids = artifact.operator.channel_ids
    if not channel_ids or len(channel_ids) != len(set(channel_ids)):
        raise BaselineAuthorizationError("channel IDs must be nonempty and unique")
    if any(
        not isinstance(channel_id, str)
        or not channel_id.strip()
        or channel_id != channel_id.strip()
        for channel_id in channel_ids
    ):
        raise BaselineAuthorizationError("channel IDs must be trimmed strings")
    observations = artifact.observations
    if not isinstance(observations, tuple) or not observations:
        raise BaselineAuthorizationError("observations must not be empty")
    channel_count = len(channel_ids)
    canonical_indices = tuple(
        sorted(range(channel_count), key=lambda index: channel_ids[index])
    )
    numeric_rows: list[tuple[float, ...]] = []
    for row in observations:
        if not isinstance(row, tuple) or len(row) != channel_count:
            raise BaselineAuthorizationError(
                "every observation row must match the channel roster"
            )
        numeric_row: list[float] = []
        for index in canonical_indices:
            value = row[index]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise BaselineAuthorizationError(
                    "observations must contain only finite numbers"
                )
            try:
                numeric_value = float(value)
            except OverflowError as exc:
                raise BaselineAuthorizationError(
                    "observations must contain only finite numbers"
                ) from exc
            if not math.isfinite(numeric_value):
                raise BaselineAuthorizationError(
                    "observations must contain only finite numbers"
                )
            numeric_row.append(numeric_value)
        numeric_rows.append(tuple(numeric_row))
    sample_count = len(numeric_rows)
    means = tuple(
        _finite_fsum(
            (row[index] for row in numeric_rows),
            field="observation channel sum",
        )
        / sample_count
        for index in range(channel_count)
    )
    centered = tuple(
        tuple(
            value - means[index] for index, value in enumerate(row)
        )
        for row in numeric_rows
    )
    if any(not math.isfinite(value) for row in centered for value in row):
        raise BaselineAuthorizationError(
            "channel-centered observations must remain finite"
        )
    return centered, sample_count, channel_count


def _measurement(
    definition: BaselineDefinition,
    value: float | None,
) -> BaselineMeasurement:
    if value is None:
        return BaselineMeasurement(
            baseline_id=definition.baseline_id,
            status=BaselineStatus.ABSTAIN_ZERO_ENERGY,
            value=None,
            direction=definition.direction,
            unit=definition.unit,
            reason="ZERO_CENTERED_OBSERVATION_ENERGY",
        )
    if not math.isfinite(value):
        raise RuntimeError(f"{definition.baseline_id} produced a nonfinite value")
    return BaselineMeasurement(
        baseline_id=definition.baseline_id,
        status=BaselineStatus.MEASURED,
        value=value,
        direction=definition.direction,
        unit=definition.unit,
        reason=None,
    )


def _measure_artifact(
    contract: DevelopmentBaselineContract,
    *,
    source_seed: int,
    artifact: ObservationArtifact,
) -> ArtifactBaselineRecord:
    centered, sample_count, channel_count = _center_observations(artifact)
    centered_energy = _finite_fsum(
        (value * value for row in centered for value in row),
        field="centered observation energy",
    )
    centered_power = centered_energy / (sample_count * channel_count)
    raw_noise_standard_deviation = artifact.operator.noise_standard_deviation
    try:
        noise_standard_deviation = float(raw_noise_standard_deviation)
    except (OverflowError, TypeError, ValueError) as exc:
        raise BaselineAuthorizationError(
            "declared noise standard deviation must be finite and nonnegative"
        ) from exc
    if (
        isinstance(raw_noise_standard_deviation, bool)
        or not isinstance(raw_noise_standard_deviation, (int, float))
        or not math.isfinite(noise_standard_deviation)
        or noise_standard_deviation < 0.0
    ):
        raise BaselineAuthorizationError(
            "declared noise standard deviation must be finite and nonnegative"
        )
    noise_variance = noise_standard_deviation * noise_standard_deviation
    if not math.isfinite(noise_variance):
        raise BaselineAuthorizationError(
            "declared noise variance must remain finite"
        )
    signal_power = max(centered_power - noise_variance, 0.0)
    signal_denominator = signal_power + noise_variance
    signal_fraction = (
        None if signal_denominator <= 0.0 else signal_power / signal_denominator
    )

    covariance = tuple(
        tuple(
            _finite_fsum(
                (row[left] * row[right] for row in centered),
                field="observation covariance",
            )
            / sample_count
            for right in range(channel_count)
        )
        for left in range(channel_count)
    )
    eigenvalues = tuple(
        max(0.0, value) for value in _symmetric_eigenvalues(covariance)
    )
    maximum_eigenvalue = max(eigenvalues, default=0.0)
    eigenvalue_tolerance = maximum_eigenvalue * 1e-12
    positive_eigenvalues = tuple(
        value for value in eigenvalues if value > eigenvalue_tolerance
    )
    eigenvalue_sum = math.fsum(positive_eigenvalues)
    if eigenvalue_sum <= 0.0:
        effective_rank = None
    else:
        probabilities = tuple(
            value / eigenvalue_sum for value in positive_eigenvalues
        )
        effective_rank = min(
            float(channel_count),
            max(
                1.0,
                math.exp(
                    -math.fsum(
                        probability * math.log(probability)
                        for probability in probabilities
                    )
                ),
            ),
        )

    projection_dimension = max(1, channel_count // 2)
    if centered_energy <= 0.0:
        reconstruction_error = None
    else:
        basis = _random_orthonormal_basis(
            source_seed, channel_count, projection_dimension
        )
        captured_energy = math.fsum(
            math.fsum(
                value * basis_value
                for value, basis_value in zip(row, basis_vector, strict=True)
            )
            ** 2
            for row in centered
            for basis_vector in basis
        )
        residual_energy = max(0.0, centered_energy - captured_energy)
        reconstruction_error = min(1.0, residual_energy / centered_energy)

    values = {
        "signal_to_noise_ratio": signal_fraction,
        "effective_rank": effective_rank,
        "random_projection_reconstruction_error": reconstruction_error,
    }
    measurements = tuple(
        _measurement(definition, values[definition.baseline_id])
        for definition in contract.definitions
    )
    return ArtifactBaselineRecord(
        artifact_id=artifact.artifact_id,
        artifact_payload_sha256=artifact.payload_sha256,
        kind=artifact.kind,
        level=artifact.level,
        sample_count=sample_count,
        channel_count=channel_count,
        centered_observation_power=centered_power,
        declared_noise_variance=noise_variance,
        random_projection_dimension=projection_dimension,
        measurements=measurements,
    )


def measure_development_baselines(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
) -> DevelopmentBaselinePackage:
    """Measure all frozen simple baselines without fitting or target access."""

    root = repo_root.resolve()
    contract = load_development_baseline_contract(root)
    surface_report = validate_development_surface(surface, repo_root=root)
    if not surface_report.valid:
        rendered = "; ".join(issue.render() for issue in surface_report.issues)
        raise BaselineAuthorizationError(
            f"invalid B0.2 development surface: {rendered}"
        )
    if surface.receipt.role != contract.allowed_role:
        raise BaselineAuthorizationError(
            "B0.5 measurement is authorized for development role only"
        )
    artifacts = (
        surface.undegraded_control,
        *surface.randomized_observer_controls,
        *surface.degradations,
    )
    records = tuple(
        _measure_artifact(
            contract,
            source_seed=surface.receipt.seed,
            artifact=artifact,
        )
        for artifact in artifacts
    )
    return DevelopmentBaselinePackage(
        schema_version="b0.development_measurement_baselines.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / BASELINE_RELATIVE_PATH),
        role=surface.receipt.role,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        records=records,
        raw_observations_embedded=False,
        latent_states_embedded=False,
        task_targets_embedded=False,
        decoder_outcomes_embedded=False,
        structural_metrics_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
