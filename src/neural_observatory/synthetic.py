"""Deterministic B0.2 synthetic oracle generation under development authority."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import math
from pathlib import Path
from typing import Any

from .execution import (
    EXECUTION_RELATIVE_PATH,
    RECEIPT_SCHEMA_URI,
    DevelopmentExecutionContract,
    ExecutionAuthorizationError,
    load_development_execution_contract,
)
from .protocols import (
    PROTOCOL_RELATIVE_PATH,
    SPLIT_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    SplitRole,
    file_sha256,
    load_b0_records,
)


Vector = tuple[float, ...]
Matrix = tuple[Vector, ...]


class DegradationKind(str, Enum):
    CHANNEL_LOSS = "channel_loss"
    ADDITIVE_NOISE = "additive_noise"
    CORRELATED_NOISE = "correlated_noise"
    TEMPORAL_AGGREGATION = "temporal_aggregation"
    DRIFT = "drift"


@dataclass(frozen=True, slots=True)
class ArtifactDigests:
    protocol_sha256: str
    split_manifest_sha256: str
    execution_contract_sha256: str


@dataclass(frozen=True, slots=True)
class LatentSystemRecord:
    bindings: ArtifactDigests
    family_id: str
    seed: int
    state_dimension: int
    transition_matrices: tuple[Matrix, Matrix]
    input_matrix: Matrix
    process_noise_standard_deviation: float
    regime_period: int
    states: tuple[Vector, ...]
    controls: tuple[Vector, ...]
    regime_trace: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class TaskTargetRecord:
    bindings: ArtifactDigests
    task_dimension: int
    projection: Matrix
    values: tuple[Vector, ...]


@dataclass(frozen=True, slots=True)
class ObserverOperatorRecord:
    bindings: ArtifactDigests
    operator_id: str
    lineage_operator_id: str | None
    channel_ids: tuple[str, ...]
    matrix: Matrix
    final_matrix: Matrix
    spatial_rank: int
    blind_set_basis: Matrix
    temporal_window: int
    noise_model: str
    noise_standard_deviation: float
    pairwise_noise_correlation: float
    time_varying: bool


@dataclass(frozen=True, slots=True)
class SyntheticOracle:
    bindings: ArtifactDigests
    latent_system: LatentSystemRecord
    task_target: TaskTargetRecord
    reference_operator: ObserverOperatorRecord
    reference_observations: tuple[Vector, ...]
    degradation_levels: tuple[tuple[DegradationKind, tuple[float, ...]], ...]
    correlated_noise_standard_deviation: float


@dataclass(frozen=True, slots=True)
class ObservationArtifact:
    artifact_id: str
    bindings: ArtifactDigests
    kind: str
    level: float
    observations: tuple[Vector, ...]
    operator: ObserverOperatorRecord
    matched_undegraded_control_id: str
    matched_randomized_control_id: str

    @property
    def payload_sha256(self) -> str:
        return _digest(_observation_payload(self))


@dataclass(frozen=True, slots=True)
class GenerationReceipt:
    schema_uri: str
    schema_version: str
    contract_id: str
    role: str
    seed: int
    system_family_id: str
    steps: int
    state_dimension: int
    task_dimension: int
    observation_channels: int
    degradation_artifact_count: int
    control_artifact_count: int
    protocol_sha256: str
    split_manifest_sha256: str
    execution_contract_sha256: str
    payload_sha256: str
    contains_raw_coordinates: bool
    scientific_claim_authority: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_uri": self.schema_uri,
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "role": self.role,
            "seed": self.seed,
            "system_family_id": self.system_family_id,
            "steps": self.steps,
            "state_dimension": self.state_dimension,
            "task_dimension": self.task_dimension,
            "observation_channels": self.observation_channels,
            "degradation_artifact_count": self.degradation_artifact_count,
            "control_artifact_count": self.control_artifact_count,
            "protocol_sha256": self.protocol_sha256,
            "split_manifest_sha256": self.split_manifest_sha256,
            "execution_contract_sha256": self.execution_contract_sha256,
            "payload_sha256": self.payload_sha256,
            "contains_raw_coordinates": self.contains_raw_coordinates,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentSurface:
    oracle: SyntheticOracle
    undegraded_control: ObservationArtifact
    randomized_observer_controls: tuple[ObservationArtifact, ...]
    degradations: tuple[ObservationArtifact, ...]
    receipt: GenerationReceipt


def _canonical_json(value: Any) -> bytes:
    return json.dumps(
        value,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _digest(value: Any) -> str:
    return sha256(_canonical_json(value)).hexdigest()


def _normal(seed: int, namespace: str, *indices: int) -> float:
    """Return a counter-based standard normal independent of call order."""

    counter = ":".join(str(index) for index in indices)
    material = f"neural-observatory-v0.1:{seed}:{namespace}:{counter}".encode()
    raw = sha256(material).digest()
    denominator = float(1 << 64)
    uniform_one = (int.from_bytes(raw[:8], "big") + 0.5) / denominator
    uniform_two = (int.from_bytes(raw[8:16], "big") + 0.5) / denominator
    return math.sqrt(-2.0 * math.log(uniform_one)) * math.cos(
        2.0 * math.pi * uniform_two
    )


def _dot(left: Vector, right: Vector) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _matvec(matrix: Matrix, vector: Vector) -> Vector:
    return tuple(_dot(row, vector) for row in matrix)


def _matrix_multiply(left: Matrix, right: Matrix) -> Matrix:
    columns = tuple(zip(*right, strict=True))
    return tuple(
        tuple(_dot(row, tuple(column)) for column in columns) for row in left
    )


def _orthonormal_matrix(seed: int, namespace: str, dimension: int) -> Matrix:
    rows: list[Vector] = []
    for row_index in range(dimension):
        candidate = tuple(
            _normal(seed, namespace, row_index, column_index)
            for column_index in range(dimension)
        )
        residual = list(candidate)
        for previous in rows:
            projection = _dot(tuple(residual), previous)
            residual = [
                value - projection * basis
                for value, basis in zip(residual, previous, strict=True)
            ]
        norm = math.sqrt(sum(value * value for value in residual))
        if norm <= 1e-12:
            raise RuntimeError("deterministic orthogonal-basis construction failed")
        rows.append(tuple(value / norm for value in residual))
    return tuple(rows)


def _transition_matrix(seed: int, regime: int, dimension: int) -> Matrix:
    if dimension % 2:
        raise ValueError("controlled switching system requires an even state dimension")
    matrix = [[0.0 for _ in range(dimension)] for _ in range(dimension)]
    base_angles = (0.11, -0.075, 0.045)
    radii = (0.97, 0.94, 0.91)
    for block_index, coordinate in enumerate(range(0, dimension, 2)):
        jitter = max(-2.0, min(2.0, _normal(seed, "transition", regime, block_index)))
        direction = 1.0 if regime == 0 else -1.0
        angle = direction * base_angles[block_index] + 0.006 * jitter
        radius = radii[block_index] - 0.01 * regime
        cosine = radius * math.cos(angle)
        sine = radius * math.sin(angle)
        matrix[coordinate][coordinate] = cosine
        matrix[coordinate][coordinate + 1] = -sine
        matrix[coordinate + 1][coordinate] = sine
        matrix[coordinate + 1][coordinate + 1] = cosine
    return tuple(tuple(row) for row in matrix)


def _right_plane_rotation(matrix: Matrix, angle: float) -> Matrix:
    dimension = len(matrix[0])
    rotation = [[0.0 for _ in range(dimension)] for _ in range(dimension)]
    for index in range(dimension):
        rotation[index][index] = 1.0
    cosine = math.cos(angle)
    sine = math.sin(angle)
    rotation[0][0] = cosine
    rotation[0][1] = -sine
    rotation[1][0] = sine
    rotation[1][1] = cosine
    return _matrix_multiply(matrix, tuple(tuple(row) for row in rotation))


def _operator_payload(operator: ObserverOperatorRecord) -> dict[str, Any]:
    return {
        "bindings": {
            "protocol_sha256": operator.bindings.protocol_sha256,
            "split_manifest_sha256": operator.bindings.split_manifest_sha256,
            "execution_contract_sha256": (
                operator.bindings.execution_contract_sha256
            ),
        },
        "operator_id": operator.operator_id,
        "lineage_operator_id": operator.lineage_operator_id,
        "channel_ids": operator.channel_ids,
        "matrix": operator.matrix,
        "final_matrix": operator.final_matrix,
        "spatial_rank": operator.spatial_rank,
        "blind_set_basis": operator.blind_set_basis,
        "temporal_window": operator.temporal_window,
        "noise_model": operator.noise_model,
        "noise_standard_deviation": operator.noise_standard_deviation,
        "pairwise_noise_correlation": operator.pairwise_noise_correlation,
        "time_varying": operator.time_varying,
    }


def _observation_payload(artifact: ObservationArtifact) -> dict[str, Any]:
    return {
        "artifact_id": artifact.artifact_id,
        "bindings": {
            "protocol_sha256": artifact.bindings.protocol_sha256,
            "split_manifest_sha256": artifact.bindings.split_manifest_sha256,
            "execution_contract_sha256": artifact.bindings.execution_contract_sha256,
        },
        "kind": artifact.kind,
        "level": artifact.level,
        "observations": artifact.observations,
        "operator": _operator_payload(artifact.operator),
        "matched_undegraded_control_id": artifact.matched_undegraded_control_id,
        "matched_randomized_control_id": artifact.matched_randomized_control_id,
    }


def _oracle_payload(oracle: SyntheticOracle) -> dict[str, Any]:
    system = oracle.latent_system
    target = oracle.task_target
    return {
        "bindings": {
            "protocol_sha256": oracle.bindings.protocol_sha256,
            "split_manifest_sha256": oracle.bindings.split_manifest_sha256,
            "execution_contract_sha256": oracle.bindings.execution_contract_sha256,
        },
        "latent_system": {
            "bindings": {
                "protocol_sha256": system.bindings.protocol_sha256,
                "split_manifest_sha256": system.bindings.split_manifest_sha256,
                "execution_contract_sha256": (
                    system.bindings.execution_contract_sha256
                ),
            },
            "family_id": system.family_id,
            "seed": system.seed,
            "state_dimension": system.state_dimension,
            "transition_matrices": system.transition_matrices,
            "input_matrix": system.input_matrix,
            "process_noise_standard_deviation": (
                system.process_noise_standard_deviation
            ),
            "regime_period": system.regime_period,
            "states": system.states,
            "controls": system.controls,
            "regime_trace": system.regime_trace,
        },
        "task_target": {
            "bindings": {
                "protocol_sha256": target.bindings.protocol_sha256,
                "split_manifest_sha256": target.bindings.split_manifest_sha256,
                "execution_contract_sha256": (
                    target.bindings.execution_contract_sha256
                ),
            },
            "task_dimension": target.task_dimension,
            "projection": target.projection,
            "values": target.values,
        },
        "reference_operator": _operator_payload(oracle.reference_operator),
        "reference_observations": oracle.reference_observations,
        "degradation_levels": tuple(
            (kind.value, levels) for kind, levels in oracle.degradation_levels
        ),
        "correlated_noise_standard_deviation": (
            oracle.correlated_noise_standard_deviation
        ),
    }


def _authorize_request(
    role: SplitRole | str,
    seed: int,
    steps: int | None,
    contract: DevelopmentExecutionContract,
    partitions: dict[SplitRole, Any],
) -> tuple[SplitRole, int]:
    try:
        requested_role = role if isinstance(role, SplitRole) else SplitRole(role)
    except (TypeError, ValueError) as exc:
        raise ExecutionAuthorizationError(f"unknown split role: {role!r}") from exc
    if requested_role is not contract.allowed_role:
        raise ExecutionAuthorizationError(
            "B0.2 permits development-role generation only; "
            f"requested {requested_role.value}"
        )
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ExecutionAuthorizationError("seed must be an integer")
    if seed not in partitions[SplitRole.DEVELOPMENT].seeds:
        owners = [
            candidate.value
            for candidate, partition in partitions.items()
            if seed in partition.seeds
        ]
        owner_text = owners[0] if owners else "no frozen split"
        raise ExecutionAuthorizationError(
            f"seed {seed} belongs to {owner_text}, not development"
        )
    requested_steps = contract.generator.default_steps if steps is None else steps
    if not isinstance(requested_steps, int) or isinstance(requested_steps, bool):
        raise ExecutionAuthorizationError("steps must be an integer")
    if not (
        contract.generator.minimum_steps
        <= requested_steps
        <= contract.generator.maximum_steps
    ):
        raise ExecutionAuthorizationError(
            "steps fall outside the frozen development range "
            f"[{contract.generator.minimum_steps}, {contract.generator.maximum_steps}]"
        )
    return requested_role, requested_steps


def _generate_oracle(
    seed: int,
    steps: int,
    contract: DevelopmentExecutionContract,
    bindings: ArtifactDigests,
    degradation_levels: tuple[tuple[DegradationKind, tuple[float, ...]], ...],
) -> SyntheticOracle:
    config = contract.generator
    state_dimension = config.state_dimension
    task_dimension = config.task_dimension
    transition_matrices = (
        _transition_matrix(seed, 0, state_dimension),
        _transition_matrix(seed, 1, state_dimension),
    )
    task_basis = _orthonormal_matrix(seed, "task-projection", state_dimension)
    task_projection = tuple(task_basis[:task_dimension])
    input_matrix = tuple(
        tuple(0.08 * task_projection[column][row] for column in range(task_dimension))
        for row in range(state_dimension)
    )
    state = tuple(
        0.25 * _normal(seed, "initial-state", coordinate)
        for coordinate in range(state_dimension)
    )
    states: list[Vector] = []
    controls: list[Vector] = []
    regimes: list[int] = []
    for time_index in range(steps):
        phase = 2.0 * math.pi * time_index / max(steps - 1, 1)
        control = (math.sin(phase), math.cos(0.7 * phase))
        regime = (time_index // config.regime_period) % 2
        states.append(state)
        controls.append(control)
        regimes.append(regime)
        transition = _matvec(transition_matrices[regime], state)
        forcing = _matvec(input_matrix, control)
        state = tuple(
            transition[coordinate]
            + forcing[coordinate]
            + config.process_noise_standard_deviation
            * _normal(seed, "process-noise", time_index, coordinate)
            for coordinate in range(state_dimension)
        )

    state_values = tuple(states)
    target_values = tuple(_matvec(task_projection, state) for state in state_values)
    reference_matrix = _orthonormal_matrix(
        seed, "reference-observer", config.observation_channels
    )
    if config.observation_channels != state_dimension:
        raise RuntimeError("v0 generator requires a square reference observer")
    channel_ids = tuple(
        f"synthetic-channel-{index:02d}"
        for index in range(config.observation_channels)
    )
    reference_operator = ObserverOperatorRecord(
        bindings=bindings,
        operator_id=f"reference-observer-seed-{seed}",
        lineage_operator_id=None,
        channel_ids=channel_ids,
        matrix=reference_matrix,
        final_matrix=reference_matrix,
        spatial_rank=state_dimension,
        blind_set_basis=(),
        temporal_window=1,
        noise_model="none",
        noise_standard_deviation=0.0,
        pairwise_noise_correlation=0.0,
        time_varying=False,
    )
    reference_observations = tuple(
        _matvec(reference_matrix, state) for state in state_values
    )
    return SyntheticOracle(
        bindings=bindings,
        latent_system=LatentSystemRecord(
            bindings=bindings,
            family_id=config.family_id,
            seed=seed,
            state_dimension=state_dimension,
            transition_matrices=transition_matrices,
            input_matrix=input_matrix,
            process_noise_standard_deviation=(
                config.process_noise_standard_deviation
            ),
            regime_period=config.regime_period,
            states=state_values,
            controls=tuple(controls),
            regime_trace=tuple(regimes),
        ),
        task_target=TaskTargetRecord(
            bindings=bindings,
            task_dimension=task_dimension,
            projection=task_projection,
            values=target_values,
        ),
        reference_operator=reference_operator,
        reference_observations=reference_observations,
        degradation_levels=degradation_levels,
        correlated_noise_standard_deviation=(
            config.correlated_noise_standard_deviation
        ),
    )


def _permitted_level(
    oracle: SyntheticOracle, kind: DegradationKind, level: float
) -> float:
    available = dict(oracle.degradation_levels)
    if kind not in available:
        raise ValueError(f"unsupported degradation: {kind.value}")
    if (
        not isinstance(level, (int, float))
        or isinstance(level, bool)
        or not math.isfinite(level)
    ):
        raise ValueError("degradation level must be a finite number")
    numeric_level = float(level)
    if numeric_level not in available[kind]:
        raise ValueError(
            f"level {numeric_level} is not frozen for {kind.value}: "
            f"{list(available[kind])}"
        )
    return numeric_level


def apply_degradation(
    oracle: SyntheticOracle,
    kind: DegradationKind | str,
    level: float,
) -> ObservationArtifact:
    """Apply one frozen degradation without fitting or threshold selection."""

    degradation = (
        kind if isinstance(kind, DegradationKind) else DegradationKind(kind)
    )
    numeric_level = _permitted_level(oracle, degradation, level)
    reference = oracle.reference_operator
    seed = oracle.latent_system.seed
    states = oracle.latent_system.states
    matrix = reference.matrix
    final_matrix = matrix
    channel_ids = reference.channel_ids
    blind_basis: Matrix = ()
    spatial_rank = reference.spatial_rank
    temporal_window = 1
    noise_model = "none"
    noise_standard_deviation = 0.0
    pairwise_correlation = 0.0
    time_varying = False

    if degradation is DegradationKind.CHANNEL_LOSS:
        removed_count = math.ceil(numeric_level * len(channel_ids) - 1e-12)
        removal_order = tuple(
            sorted(
                range(len(channel_ids)),
                key=lambda index: _normal(seed, "channel-removal-order", index),
            )
        )
        removed = set(removal_order[:removed_count])
        kept = tuple(index for index in range(len(channel_ids)) if index not in removed)
        matrix = tuple(reference.matrix[index] for index in kept)
        final_matrix = matrix
        channel_ids = tuple(reference.channel_ids[index] for index in kept)
        blind_basis = tuple(
            reference.matrix[index] for index in removal_order[:removed_count]
        )
        spatial_rank = len(kept)
        observations = tuple(_matvec(matrix, state) for state in states)
    elif degradation is DegradationKind.ADDITIVE_NOISE:
        noise_model = "independent_gaussian"
        noise_standard_deviation = numeric_level
        observations = tuple(
            tuple(
                value
                + numeric_level
                * _normal(seed, "additive-noise", time_index, channel_index)
                for channel_index, value in enumerate(reference_value)
            )
            for time_index, reference_value in enumerate(
                oracle.reference_observations
            )
        )
    elif degradation is DegradationKind.CORRELATED_NOISE:
        noise_model = "equicorrelated_gaussian"
        noise_standard_deviation = oracle.correlated_noise_standard_deviation
        pairwise_correlation = numeric_level
        common_scale = math.sqrt(numeric_level)
        independent_scale = math.sqrt(1.0 - numeric_level)
        observations = tuple(
            tuple(
                value
                + noise_standard_deviation
                * (
                    common_scale * _normal(seed, "correlated-common", time_index)
                    + independent_scale
                    * _normal(
                        seed, "correlated-independent", time_index, channel_index
                    )
                )
                for channel_index, value in enumerate(reference_value)
            )
            for time_index, reference_value in enumerate(
                oracle.reference_observations
            )
        )
    elif degradation is DegradationKind.TEMPORAL_AGGREGATION:
        temporal_window = int(numeric_level)
        observations_list: list[Vector] = []
        for time_index in range(len(oracle.reference_observations)):
            start = max(0, time_index - temporal_window + 1)
            window = oracle.reference_observations[start : time_index + 1]
            observations_list.append(
                tuple(
                    sum(row[channel_index] for row in window) / len(window)
                    for channel_index in range(len(channel_ids))
                )
            )
        observations = tuple(observations_list)
    else:
        time_varying = numeric_level != 0.0
        final_matrix = _right_plane_rotation(matrix, numeric_level)
        observations = tuple(
            _matvec(
                _right_plane_rotation(
                    matrix, numeric_level * time_index / max(len(states) - 1, 1)
                ),
                state,
            )
            for time_index, state in enumerate(states)
        )

    level_id = numeric_level.hex()
    operator = ObserverOperatorRecord(
        bindings=oracle.bindings,
        operator_id=f"{degradation.value}-{level_id}-seed-{seed}",
        lineage_operator_id=reference.operator_id,
        channel_ids=channel_ids,
        matrix=matrix,
        final_matrix=final_matrix,
        spatial_rank=spatial_rank,
        blind_set_basis=blind_basis,
        temporal_window=temporal_window,
        noise_model=noise_model,
        noise_standard_deviation=noise_standard_deviation,
        pairwise_noise_correlation=pairwise_correlation,
        time_varying=time_varying,
    )
    randomized_id = f"randomized-observer-{len(channel_ids)}ch-seed-{seed}"
    return ObservationArtifact(
        artifact_id=f"degradation-{degradation.value}-{level_id}-seed-{seed}",
        bindings=oracle.bindings,
        kind=degradation.value,
        level=numeric_level,
        observations=observations,
        operator=operator,
        matched_undegraded_control_id=f"undegraded-control-seed-{seed}",
        matched_randomized_control_id=randomized_id,
    )


def _undegraded_control(oracle: SyntheticOracle) -> ObservationArtifact:
    seed = oracle.latent_system.seed
    return ObservationArtifact(
        artifact_id=f"undegraded-control-seed-{seed}",
        bindings=oracle.bindings,
        kind="matched_undegraded",
        level=0.0,
        observations=oracle.reference_observations,
        operator=oracle.reference_operator,
        matched_undegraded_control_id=f"undegraded-control-seed-{seed}",
        matched_randomized_control_id=f"randomized-observer-6ch-seed-{seed}",
    )


def _randomized_observer_control(
    oracle: SyntheticOracle, observed_channels: int
) -> ObservationArtifact:
    seed = oracle.latent_system.seed
    dimension = oracle.latent_system.state_dimension
    if not 1 <= observed_channels <= dimension:
        raise ValueError("randomized observer channel count is outside state dimension")
    basis = _orthonormal_matrix(seed, "randomized-observer", dimension)
    matrix = tuple(basis[:observed_channels])
    blind_basis = tuple(basis[observed_channels:])
    channel_ids = tuple(
        f"randomized-channel-{index:02d}" for index in range(observed_channels)
    )
    operator_id = f"randomized-observer-{observed_channels}ch-seed-{seed}"
    operator = ObserverOperatorRecord(
        bindings=oracle.bindings,
        operator_id=operator_id,
        lineage_operator_id=oracle.reference_operator.operator_id,
        channel_ids=channel_ids,
        matrix=matrix,
        final_matrix=matrix,
        spatial_rank=observed_channels,
        blind_set_basis=blind_basis,
        temporal_window=1,
        noise_model="none",
        noise_standard_deviation=0.0,
        pairwise_noise_correlation=0.0,
        time_varying=False,
    )
    observations = tuple(
        _matvec(matrix, state) for state in oracle.latent_system.states
    )
    return ObservationArtifact(
        artifact_id=operator_id,
        bindings=oracle.bindings,
        kind="matched_randomized_observer",
        level=float(observed_channels),
        observations=observations,
        operator=operator,
        matched_undegraded_control_id=f"undegraded-control-seed-{seed}",
        matched_randomized_control_id=operator_id,
    )


def _surface_payload(
    oracle: SyntheticOracle,
    undegraded: ObservationArtifact,
    randomized: tuple[ObservationArtifact, ...],
    degradations: tuple[ObservationArtifact, ...],
) -> dict[str, Any]:
    return {
        "oracle": _oracle_payload(oracle),
        "undegraded_control": _observation_payload(undegraded),
        "randomized_observer_controls": tuple(
            _observation_payload(control) for control in randomized
        ),
        "degradations": tuple(
            _observation_payload(degradation) for degradation in degradations
        ),
    }


_CANONICAL_SURFACE_CACHE: dict[
    tuple[Path, SplitRole, int, int, ArtifactDigests], DevelopmentSurface
] = {}
_CANONICAL_SURFACE_CACHE_MAX = 64


def generate_development_surface(
    repo_root: Path,
    *,
    seed: int,
    role: SplitRole | str = SplitRole.DEVELOPMENT,
    steps: int | None = None,
) -> DevelopmentSurface:
    """Generate the complete frozen B0.2 surface in memory.

    Calibration, primary, replication, unknown, and cross-role seeds fail closed.
    The returned receipt contains metadata and digests only.
    """

    root = repo_root.resolve()
    contract = load_development_execution_contract(root)
    protocol, split_manifest = load_b0_records(root)
    partitions = dict(split_manifest.partitions)
    requested_role, requested_steps = _authorize_request(
        role, seed, steps, contract, partitions
    )
    levels = tuple(
        (
            DegradationKind(specification.kind),
            tuple(specification.levels),
        )
        for specification in protocol.degradations
    )
    if tuple(kind.value for kind, _ in levels) != contract.supported_degradations:
        raise ValueError("execution contract and B0.1 degradation families diverged")
    bindings = ArtifactDigests(
        protocol_sha256=file_sha256(root / PROTOCOL_RELATIVE_PATH),
        split_manifest_sha256=file_sha256(root / SPLIT_RELATIVE_PATH),
        execution_contract_sha256=file_sha256(root / EXECUTION_RELATIVE_PATH),
    )
    cache_key = (root, requested_role, seed, requested_steps, bindings)
    cached = _CANONICAL_SURFACE_CACHE.get(cache_key)
    if cached is not None:
        return cached
    oracle = _generate_oracle(
        seed, requested_steps, contract, bindings, levels
    )
    undegraded = _undegraded_control(oracle)
    degradations = tuple(
        apply_degradation(oracle, kind, level)
        for kind, kind_levels in levels
        for level in kind_levels
    )
    channel_counts = sorted(
        {len(artifact.operator.channel_ids) for artifact in degradations}
    )
    randomized = tuple(
        _randomized_observer_control(oracle, channel_count)
        for channel_count in channel_counts
    )
    payload_sha256 = _digest(
        _surface_payload(oracle, undegraded, randomized, degradations)
    )
    receipt = GenerationReceipt(
        schema_uri=RECEIPT_SCHEMA_URI,
        schema_version="0.1",
        contract_id=contract.contract_id,
        role=requested_role.value,
        seed=seed,
        system_family_id=contract.generator.family_id,
        steps=requested_steps,
        state_dimension=contract.generator.state_dimension,
        task_dimension=contract.generator.task_dimension,
        observation_channels=contract.generator.observation_channels,
        degradation_artifact_count=len(degradations),
        control_artifact_count=1 + len(randomized),
        protocol_sha256=bindings.protocol_sha256,
        split_manifest_sha256=bindings.split_manifest_sha256,
        execution_contract_sha256=bindings.execution_contract_sha256,
        payload_sha256=payload_sha256,
        contains_raw_coordinates=False,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
    surface = DevelopmentSurface(
        oracle=oracle,
        undegraded_control=undegraded,
        randomized_observer_controls=randomized,
        degradations=degradations,
        receipt=receipt,
    )
    if len(_CANONICAL_SURFACE_CACHE) >= _CANONICAL_SURFACE_CACHE_MAX:
        _CANONICAL_SURFACE_CACHE.clear()
    _CANONICAL_SURFACE_CACHE[cache_key] = surface
    return surface


def validate_generation_receipt(
    receipt: Any, *, repo_root: Path
) -> ProtocolValidationReport:
    """Validate a digest-only receipt against the live frozen B0.2 boundary."""

    issues: list[ProtocolIssue] = []

    def add(code: str, path: str, message: str) -> None:
        issues.append(ProtocolIssue(code=code, path=path, message=message))

    if not isinstance(receipt, GenerationReceipt):
        add("RECEIPT_TYPE", "$", "must be a GenerationReceipt")
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    try:
        contract = load_development_execution_contract(root)
        protocol, split_manifest = load_b0_records(root)
    except (OSError, ValueError) as exc:
        add(
            "RECEIPT_CONTRACT_INVALID",
            "$",
            f"cannot validate against the frozen B0.2 boundary: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    exact_fields: dict[str, object] = {
        "schema_uri": RECEIPT_SCHEMA_URI,
        "schema_version": "0.1",
        "contract_id": contract.contract_id,
        "role": contract.allowed_role.value,
        "system_family_id": contract.generator.family_id,
        "state_dimension": contract.generator.state_dimension,
        "task_dimension": contract.generator.task_dimension,
        "observation_channels": contract.generator.observation_channels,
        "contains_raw_coordinates": False,
        "scientific_claim_authority": contract.scientific_claim_authority,
    }
    for field, expected in exact_fields.items():
        actual = getattr(receipt, field)
        if type(actual) is not type(expected) or actual != expected:
            add(
                "RECEIPT_POLICY_INVALID",
                f"$.{field}",
                f"must be {expected!r}",
            )

    development_seeds = dict(split_manifest.partitions)[SplitRole.DEVELOPMENT].seeds
    if (
        not isinstance(receipt.seed, int)
        or isinstance(receipt.seed, bool)
        or receipt.seed not in development_seeds
    ):
        add(
            "RECEIPT_SEED_INVALID",
            "$.seed",
            "must be a seed in the frozen development partition",
        )

    if (
        not isinstance(receipt.steps, int)
        or isinstance(receipt.steps, bool)
        or not (
            contract.generator.minimum_steps
            <= receipt.steps
            <= contract.generator.maximum_steps
        )
    ):
        add(
            "RECEIPT_STEPS_INVALID",
            "$.steps",
            "must fall within the frozen development step bounds",
        )

    expected_degradation_count = sum(
        len(specification.levels) for specification in protocol.degradations
    )
    channel_counts = {contract.generator.observation_channels}
    for specification in protocol.degradations:
        if specification.kind != DegradationKind.CHANNEL_LOSS.value:
            continue
        channel_counts.update(
            contract.generator.observation_channels
            - math.ceil(
                float(level) * contract.generator.observation_channels - 1e-12
            )
            for level in specification.levels
        )
    expected_control_count = 1 + len(channel_counts)
    for field, expected in (
        ("degradation_artifact_count", expected_degradation_count),
        ("control_artifact_count", expected_control_count),
    ):
        actual = getattr(receipt, field)
        if type(actual) is not int or actual != expected:
            add(
                "RECEIPT_COUNT_INVALID",
                f"$.{field}",
                f"must be {expected}",
            )

    expected_bindings = {
        "protocol_sha256": file_sha256(root / PROTOCOL_RELATIVE_PATH),
        "split_manifest_sha256": file_sha256(root / SPLIT_RELATIVE_PATH),
        "execution_contract_sha256": file_sha256(root / EXECUTION_RELATIVE_PATH),
    }
    for field, expected in expected_bindings.items():
        if getattr(receipt, field) != expected:
            add(
                "RECEIPT_BINDING_INVALID",
                f"$.{field}",
                "must match the bound artifact bytes",
            )

    if (
        not isinstance(receipt.payload_sha256, str)
        or len(receipt.payload_sha256) != 64
        or any(
            character not in "0123456789abcdef"
            for character in receipt.payload_sha256
        )
    ):
        add(
            "RECEIPT_PAYLOAD_DIGEST_INVALID",
            "$.payload_sha256",
            "must be a lowercase SHA-256 digest",
        )

    return ProtocolValidationReport(tuple(issues))


def development_surface_payload_sha256(surface: DevelopmentSurface) -> str:
    """Recompute the canonical surface digest without persisting raw support."""

    return _digest(
        _surface_payload(
            surface.oracle,
            surface.undegraded_control,
            surface.randomized_observer_controls,
            surface.degradations,
        )
    )


def validate_development_surface(
    surface: Any, *, repo_root: Path
) -> ProtocolValidationReport:
    """Validate a complete in-memory B0.2 surface against its digest receipt."""

    issues: list[ProtocolIssue] = []

    def add(code: str, path: str, message: str) -> None:
        issues.append(ProtocolIssue(code=code, path=path, message=message))

    if not isinstance(surface, DevelopmentSurface):
        add("SURFACE_TYPE", "$", "must be a DevelopmentSurface")
        return ProtocolValidationReport(tuple(issues))

    if not isinstance(surface.receipt, GenerationReceipt):
        add("SURFACE_RECORD_TYPE", "$.receipt", "must be a GenerationReceipt")
        return ProtocolValidationReport(tuple(issues))
    if (
        not isinstance(surface.oracle, SyntheticOracle)
        or not isinstance(surface.oracle.latent_system, LatentSystemRecord)
        or not isinstance(surface.oracle.task_target, TaskTargetRecord)
        or not isinstance(
            surface.oracle.reference_operator, ObserverOperatorRecord
        )
        or not isinstance(surface.undegraded_control, ObservationArtifact)
        or not isinstance(surface.randomized_observer_controls, tuple)
        or not isinstance(surface.degradations, tuple)
    ):
        add(
            "SURFACE_RECORD_TYPE",
            "$",
            "must contain the typed B0.2 oracle, receipt, and artifact records",
        )
        return ProtocolValidationReport(tuple(issues))
    artifacts = (
        surface.undegraded_control,
        *surface.randomized_observer_controls,
        *surface.degradations,
    )
    if any(
        not isinstance(artifact, ObservationArtifact)
        or not isinstance(artifact.operator, ObserverOperatorRecord)
        for artifact in artifacts
    ):
        add(
            "SURFACE_RECORD_TYPE",
            "$",
            "all surface artifacts and operators must be typed B0.2 records",
        )
        return ProtocolValidationReport(tuple(issues))

    receipt_report = validate_generation_receipt(
        surface.receipt, repo_root=repo_root
    )
    issues.extend(
        ProtocolIssue(
            code=f"SURFACE_{issue.code}",
            path=f"$.receipt{issue.path[1:]}",
            message=issue.message,
        )
        for issue in receipt_report.issues
    )
    if receipt_report.valid:
        try:
            canonical_surface = generate_development_surface(
                repo_root.resolve(),
                seed=surface.receipt.seed,
                steps=surface.receipt.steps,
            )
        except (OSError, TypeError, ValueError) as exc:
            add(
                "SURFACE_CANONICAL_REGENERATION_INVALID",
                "$",
                f"cannot regenerate the frozen B0.2 surface: {exc}",
            )
        else:
            if canonical_surface == surface:
                return ProtocolValidationReport(())
            add(
                "SURFACE_CANONICAL_OUTPUT_INVALID",
                "$",
                "must equal the frozen B0.2 generator output",
            )
    expected_bindings = ArtifactDigests(
        protocol_sha256=surface.receipt.protocol_sha256,
        split_manifest_sha256=surface.receipt.split_manifest_sha256,
        execution_contract_sha256=surface.receipt.execution_contract_sha256,
    )
    bound_records = (
        ("$.oracle", surface.oracle.bindings),
        ("$.oracle.latent_system", surface.oracle.latent_system.bindings),
        ("$.oracle.task_target", surface.oracle.task_target.bindings),
        ("$.oracle.reference_operator", surface.oracle.reference_operator.bindings),
        ("$.undegraded_control", surface.undegraded_control.bindings),
        ("$.undegraded_control.operator", surface.undegraded_control.operator.bindings),
        *(
            (f"$.randomized_observer_controls[{index}]", artifact.bindings)
            for index, artifact in enumerate(surface.randomized_observer_controls)
        ),
        *(
            (
                f"$.randomized_observer_controls[{index}].operator",
                artifact.operator.bindings,
            )
            for index, artifact in enumerate(surface.randomized_observer_controls)
        ),
        *(
            (f"$.degradations[{index}]", artifact.bindings)
            for index, artifact in enumerate(surface.degradations)
        ),
        *(
            (f"$.degradations[{index}].operator", artifact.operator.bindings)
            for index, artifact in enumerate(surface.degradations)
        ),
    )
    for path, bindings in bound_records:
        if bindings != expected_bindings:
            add(
                "SURFACE_BINDING_INVALID",
                f"{path}.bindings",
                "must match the digest receipt bindings",
            )

    if surface.oracle.latent_system.seed != surface.receipt.seed:
        add(
            "SURFACE_SEED_INVALID",
            "$.oracle.latent_system.seed",
            "must match the digest receipt seed",
        )
    if len(surface.degradations) != surface.receipt.degradation_artifact_count:
        add(
            "SURFACE_COUNT_INVALID",
            "$.degradations",
            "must match the digest receipt degradation count",
        )
    if (
        1 + len(surface.randomized_observer_controls)
        != surface.receipt.control_artifact_count
    ):
        add(
            "SURFACE_COUNT_INVALID",
            "$.randomized_observer_controls",
            "must match the digest receipt control count",
        )

    artifact_ids = tuple(artifact.artifact_id for artifact in artifacts)
    if len(artifact_ids) != len(set(artifact_ids)):
        add("SURFACE_ARTIFACT_ID_INVALID", "$", "artifact IDs must be unique")
    randomized_ids = {
        artifact.artifact_id for artifact in surface.randomized_observer_controls
    }
    for index, artifact in enumerate(surface.degradations):
        if (
            artifact.matched_undegraded_control_id
            != surface.undegraded_control.artifact_id
            or artifact.matched_randomized_control_id not in randomized_ids
        ):
            add(
                "SURFACE_CONTROL_LINEAGE_INVALID",
                f"$.degradations[{index}]",
                "must resolve both matched control IDs",
            )

    try:
        actual_payload_sha256 = development_surface_payload_sha256(surface)
    except (AttributeError, OverflowError, TypeError, ValueError) as exc:
        add(
            "SURFACE_PAYLOAD_INVALID",
            "$",
            f"cannot encode complete surface payload: {exc}",
        )
    else:
        if actual_payload_sha256 != surface.receipt.payload_sha256:
            add(
                "SURFACE_PAYLOAD_DIGEST_INVALID",
                "$.receipt.payload_sha256",
                "must match the complete in-memory surface payload",
            )

    return ProtocolValidationReport(tuple(issues))


def write_generation_receipt(
    receipt: GenerationReceipt, target: Path, *, repo_root: Path
) -> Path:
    """Write only digest metadata, and only outside the repository boundary."""

    root = repo_root.resolve()
    report = validate_generation_receipt(receipt, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ExecutionAuthorizationError(
            f"invalid B0.2 generation receipt: {rendered}"
        )
    destination = target.resolve()
    try:
        destination.relative_to(root)
    except ValueError:
        pass
    else:
        raise ExecutionAuthorizationError(
            "B0.2 receipts may be written only outside the repository"
        )
    if destination.suffix != ".json":
        raise ValueError("generation receipt path must end in .json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as handle:
        json.dump(receipt.as_mapping(), handle, indent=2, sort_keys=True)
        handle.write("\n")
    return destination
