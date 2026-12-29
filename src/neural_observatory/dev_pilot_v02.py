"""Repaired v0.2 development synthetic oracle, baselines, harness, and 12-seed pilot.

This module preserves the frozen v0.1 B0.1-B0.22 conformance contracts untouched
while implementing the Workstream E v0.2 mathematical and experimental-design
repairs for unprivileged development-split diagnostics:

1. Deduplicated zero-degradation clones: 1 single ``undegraded_reference`` row
   plus 18 non-zero degradations (19 unique artifacts/seed, 0 byte clones),
   with exact integer channel drops ``(1/6, 2/6, 3/6, 4/6)`` -> 5, 4, 3, 2
   retained channels.
2. Balanced multi-cycle forcing across train/val/test (default ``steps=384``)
   eliminating the v0.1 train/test ``sin(phase)`` sign flip.
3. Observation-only v0.2 baselines:
   - ``signal_to_noise_ratio`` estimated purely from lag-1 difference innovation
     variance vs total variance (never reading oracle noise metadata).
   - ``random_projection_reconstruction_error`` measured in ambient reference
     dimension ``D`` (zero-filling missing channels) with fixed subspace
     dimension ``k=2`` (abstaining when ``channel_count < 2``), strictly
     increasing under channel loss instead of collapsing to ``0.0``.
4. Repaired destructive ``target_shift_control``: shifts training targets ONLY
   on the tested artifact while keeping the matched undegraded control
   unshifted, producing a large positive loss (> 0.5).
5. Unprivileged 12-seed development pilot runner honoring
   ``split-manifest-v0.1.json`` (``development.requires_explicit_authorization: false``),
   refusing reserved splits and inside-Git outputs fail-closed, and stamping
   ``DEVELOPMENT_ONLY_NOT_CONFIRMATORY`` on every readout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from hashlib import sha256
import json
import math
from pathlib import Path
import time
from typing import Any

from .baselines import (
    BaselineMeasurement,
    BaselineStatus,
    _center_observations,
    _finite_fsum,
    _symmetric_eigenvalues,
)
from .distinguishability import task_blind_subspace_energy_ratio
from .execution import (
    EXECUTION_RELATIVE_PATH,
    ExecutionAuthorizationError,
    load_development_execution_contract,
)
from .harness import (
    KALMAN_FLOOR_GRID,
    PIVOT_TOLERANCE,
    RIDGE_GRID,
    DecoderLossSentinel,
    DecoderScore,
    HarnessStatus,
    _filter_kalman,
    _fit_kalman,
    _fit_ridge,
    _normalized_squared_error,
    _predict_ridge,
    _standardization,
)
from .metrics import (
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .operators import (
    _apply_standardization as _meta_apply_standardization,
    _solve_linear_system as _meta_solve_linear_system,
    _training_standardization as _meta_training_standardization,
)
from .protocols import (
    PROTOCOL_RELATIVE_PATH,
    SPLIT_RELATIVE_PATH,
    SplitRole,
    file_sha256,
    load_b0_records,
)
from .provider_bridge import (
    PinnedNeuralGeometryProvider,
    _euclidean,
    _median,
)
from .synthetic import (
    ArtifactDigests,
    DegradationKind,
    DevelopmentSurface,
    GenerationReceipt,
    LatentSystemRecord,
    Matrix,
    ObservationArtifact,
    ObserverOperatorRecord,
    SyntheticOracle,
    TaskTargetRecord,
    Vector,
    _matvec,
    _normal,
    _orthonormal_matrix,
    _randomized_observer_control,
    _right_plane_rotation,
    _surface_payload,
    _transition_matrix,
    _undegraded_control,
)


DEV_PILOT_V02_SCHEMA_VERSION = "b0.development_pilot_v02_readout.v0.2"
DEV_PILOT_V02_CONTRACT_ID = "b0-development-pilot-v0.2-repaired-diagnostic"
DEV_PILOT_V02_BOUNDARY = "DEVELOPMENT_ONLY_NOT_CONFIRMATORY"
DEV_PILOT_V02_EVIDENCE_CLASS = "E1_DEVELOPMENT_DIAGNOSTIC_ONLY"
DEV_PILOT_V02_CLAIM_AUTHORITY = "NONE"
DEV_PILOT_V02_CLAIM_CEILING = "SYNTHETIC_ORACLE_DEVELOPMENT_DIAGNOSTIC_ONLY"

V02_DEFAULT_STEPS = 384
V02_PROJECTION_SUBSPACE_DIM = 2
V02_PROJECTION_ENSEMBLE_COUNT = 16
V02_FORMAL_SAMPLE_POINTS = 48
V02_META_RIDGE_ALPHA = 1e-6

V02_CHANNEL_LOSS_LEVELS: tuple[float, ...] = (
    1.0 / 6.0,
    2.0 / 6.0,
    3.0 / 6.0,
    4.0 / 6.0,
)
V02_DEGRADATION_LEVELS: tuple[tuple[DegradationKind, tuple[float, ...]], ...] = (
    (DegradationKind.CHANNEL_LOSS, V02_CHANNEL_LOSS_LEVELS),
    (DegradationKind.ADDITIVE_NOISE, (0.05, 0.1, 0.2, 0.4)),
    (DegradationKind.CORRELATED_NOISE, (0.0, 0.25, 0.5, 0.75)),
    (DegradationKind.TEMPORAL_AGGREGATION, (2.0, 4.0, 8.0)),
    (DegradationKind.DRIFT, (0.1, 0.25, 0.5)),
)
V02_BASELINE_IDS: tuple[str, ...] = (
    "signal_to_noise_ratio",
    "effective_rank",
    "random_projection_reconstruction_error",
)
V02_STRUCTURAL_METRIC_IDS: tuple[str, ...] = (
    "projection_shadow_fidelity",
    "local_geodesic_distortion",
    "distinguishability_collapse_rate",
)
V02_DECODER_FAMILIES: tuple[str, ...] = ("ridge_linear", "kalman_filter")


class DevelopmentPilotV02Error(ValueError):
    """Raised when a v0.2 development pilot request violates split or path bounds."""


@dataclass(frozen=True, slots=True)
class TemporalPartitionV02:
    steps: int
    train_start: int
    train_end: int
    val_start: int
    val_end: int
    test_start: int
    test_end: int
    purge_width: int

    def as_mapping(self) -> dict[str, int]:
        return {
            "steps": self.steps,
            "train_start": self.train_start,
            "train_end": self.train_end,
            "val_start": self.val_start,
            "val_end": self.val_end,
            "test_start": self.test_start,
            "test_end": self.test_end,
            "purge_width": self.purge_width,
        }


@dataclass(frozen=True, slots=True)
class BaselineMeasurementV02:
    baseline_id: str
    status: str
    value: float | None
    direction: str
    unit: str
    reason: str | None

    def as_mapping(self) -> dict[str, Any]:
        return {
            "baseline_id": self.baseline_id,
            "status": self.status,
            "value": self.value,
            "direction": self.direction,
            "unit": self.unit,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class ArtifactBaselineRecordV02:
    artifact_id: str
    kind: str
    level: float
    sample_count: int
    channel_count: int
    ambient_channel_count: int
    centered_observation_power: float
    estimated_innovation_noise_variance: float
    random_projection_dimension: int
    measurements: tuple[BaselineMeasurementV02, ...]

    def by_id(self) -> dict[str, BaselineMeasurementV02]:
        return {item.baseline_id: item for item in self.measurements}

    def as_mapping(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "kind": self.kind,
            "level": self.level,
            "sample_count": self.sample_count,
            "channel_count": self.channel_count,
            "ambient_channel_count": self.ambient_channel_count,
            "centered_observation_power": self.centered_observation_power,
            "estimated_innovation_noise_variance": (
                self.estimated_innovation_noise_variance
            ),
            "random_projection_dimension": self.random_projection_dimension,
            "measurements": [item.as_mapping() for item in self.measurements],
        }


def temporal_partition_v02(steps: int) -> TemporalPartitionV02:
    """Return a strictly causal train/purge/val/purge/test partition with purge >= 8."""

    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 96:
        raise DevelopmentPilotV02Error("v0.2 temporal partition requires steps >= 96")
    train_end = steps // 2
    purge_width = max(8, steps // 12)
    remaining = steps - train_end - 2 * purge_width
    val_len = remaining // 2
    test_len = remaining - val_len
    if val_len < 16 or test_len < 16:
        raise DevelopmentPilotV02Error("steps too small for non-degenerate val/test blocks")
    val_start = train_end + purge_width
    val_end = val_start + val_len
    test_start = val_end + purge_width
    test_end = steps
    return TemporalPartitionV02(
        steps=steps,
        train_start=0,
        train_end=train_end,
        val_start=val_start,
        val_end=val_end,
        test_start=test_start,
        test_end=test_end,
        purge_width=purge_width,
    )


def _apply_v02_degradation(
    oracle: SyntheticOracle,
    kind: DegradationKind,
    level: float,
) -> ObservationArtifact:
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
    numeric_level = float(level)

    if kind is DegradationKind.CHANNEL_LOSS:
        removed_count = round(numeric_level * len(channel_ids))
        if not (1 <= removed_count <= len(channel_ids) - 2):
            raise DevelopmentPilotV02Error(
                f"v0.2 channel_loss must retain between 2 and {len(channel_ids) - 1} channels"
            )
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
    elif kind is DegradationKind.ADDITIVE_NOISE:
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
    elif kind is DegradationKind.CORRELATED_NOISE:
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
                        seed,
                        "correlated-independent",
                        time_index,
                        channel_index,
                    )
                )
                for channel_index, value in enumerate(reference_value)
            )
            for time_index, reference_value in enumerate(
                oracle.reference_observations
            )
        )
    elif kind is DegradationKind.TEMPORAL_AGGREGATION:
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
    elif kind is DegradationKind.DRIFT:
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
    else:
        raise DevelopmentPilotV02Error(f"unsupported degradation kind: {kind}")

    level_id = numeric_level.hex()
    operator = ObserverOperatorRecord(
        bindings=oracle.bindings,
        operator_id=f"v02-{kind.value}-{level_id}-seed-{seed}",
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
        artifact_id=f"v02-degradation-{kind.value}-{level_id}-seed-{seed}",
        bindings=oracle.bindings,
        kind=kind.value,
        level=numeric_level,
        observations=observations,
        operator=operator,
        matched_undegraded_control_id=f"undegraded-control-seed-{seed}",
        matched_randomized_control_id=randomized_id,
    )


def generate_development_surface_v02(
    repo_root: Path,
    *,
    seed: int,
    role: SplitRole | str = SplitRole.DEVELOPMENT,
    steps: int = V02_DEFAULT_STEPS,
) -> DevelopmentSurface:
    """Generate the repaired v0.2 development surface (19 unique artifacts, multi-cycle forcing)."""

    root = repo_root.resolve()
    contract = load_development_execution_contract(root)
    _, split_manifest = load_b0_records(root)
    partitions = dict(split_manifest.partitions)
    try:
        requested_role = role if isinstance(role, SplitRole) else SplitRole(role)
    except (TypeError, ValueError) as exc:
        raise ExecutionAuthorizationError(f"unknown split role: {role!r}") from exc
    if requested_role is not SplitRole.DEVELOPMENT:
        raise ExecutionAuthorizationError(
            f"v0.2 development pilot permits development role only; requested {requested_role.value}"
        )
    dev_partition = partitions[SplitRole.DEVELOPMENT]
    if dev_partition.requires_explicit_authorization:
        raise ExecutionAuthorizationError(
            "split manifest unexpectedly requires explicit authorization for development"
        )
    if not isinstance(seed, int) or isinstance(seed, bool) or seed not in dev_partition.seeds:
        raise ExecutionAuthorizationError(
            f"seed {seed!r} is not in the development split {list(dev_partition.seeds)}"
        )
    if not isinstance(steps, int) or isinstance(steps, bool) or not (
        96 <= steps <= contract.generator.maximum_steps
    ):
        raise ExecutionAuthorizationError(
            f"v0.2 steps must be in [96, {contract.generator.maximum_steps}]"
        )

    bindings = ArtifactDigests(
        protocol_sha256=file_sha256(root / PROTOCOL_RELATIVE_PATH),
        split_manifest_sha256=file_sha256(root / SPLIT_RELATIVE_PATH),
        execution_contract_sha256=file_sha256(root / EXECUTION_RELATIVE_PATH),
    )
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
    # Multi-cycle forcing so train, val, and test all span > 1 full cycle with balanced sign/variance.
    cycles = max(4.0, float(steps) / 48.0)
    states: list[Vector] = []
    controls: list[Vector] = []
    regimes: list[int] = []
    for time_index in range(steps):
        phase = 2.0 * math.pi * cycles * time_index / max(steps - 1, 1)
        control = (math.sin(phase), math.cos(2.7 * phase))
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
    target_values = tuple(_matvec(task_projection, item) for item in state_values)
    reference_matrix = _orthonormal_matrix(
        seed, "reference-observer", config.observation_channels
    )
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
        _matvec(reference_matrix, item) for item in state_values
    )
    oracle = SyntheticOracle(
        bindings=bindings,
        latent_system=LatentSystemRecord(
            bindings=bindings,
            family_id="controlled_switching_linear_dynamical_system_v0_2",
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
        degradation_levels=V02_DEGRADATION_LEVELS,
        correlated_noise_standard_deviation=(
            config.correlated_noise_standard_deviation
        ),
    )
    undegraded = _undegraded_control(oracle)
    undegraded_reference_row = ObservationArtifact(
        artifact_id=f"v02-undegraded-reference-seed-{seed}",
        bindings=bindings,
        kind="undegraded_reference",
        level=0.0,
        observations=reference_observations,
        operator=reference_operator,
        matched_undegraded_control_id=undegraded.artifact_id,
        matched_randomized_control_id=f"randomized-observer-{len(channel_ids)}ch-seed-{seed}",
    )
    degradations = (
        undegraded_reference_row,
        *(
            _apply_v02_degradation(oracle, kind, level)
            for kind, kind_levels in V02_DEGRADATION_LEVELS
            for level in kind_levels
        ),
    )
    channel_counts = sorted(
        {len(artifact.operator.channel_ids) for artifact in degradations}
    )
    randomized = tuple(
        _randomized_observer_control(oracle, channel_count)
        for channel_count in channel_counts
    )
    payload_sha256 = canonical_json_sha256(
        _surface_payload(oracle, undegraded, randomized, degradations)
    )
    receipt = GenerationReceipt(
        schema_uri=(
            "https://schemas.invariantdynamics.io/neural-observatory/v0.2/"
            "generation-receipt-v0.2.schema.json"
        ),
        schema_version="0.2",
        contract_id=DEV_PILOT_V02_CONTRACT_ID,
        role=requested_role.value,
        seed=seed,
        system_family_id=oracle.latent_system.family_id,
        steps=steps,
        state_dimension=state_dimension,
        task_dimension=task_dimension,
        observation_channels=config.observation_channels,
        degradation_artifact_count=len(degradations),
        control_artifact_count=1 + len(randomized),
        protocol_sha256=bindings.protocol_sha256,
        split_manifest_sha256=bindings.split_manifest_sha256,
        execution_contract_sha256=bindings.execution_contract_sha256,
        payload_sha256=payload_sha256,
        contains_raw_coordinates=False,
        scientific_claim_authority=DEV_PILOT_V02_CLAIM_AUTHORITY,
    )
    return DevelopmentSurface(
        oracle=oracle,
        undegraded_control=undegraded,
        randomized_observer_controls=randomized,
        degradations=degradations,
        receipt=receipt,
    )


def _v02_standard_normal(
    seed: int, ambient_dim: int, ensemble_index: int, *indices: int
) -> float:
    counter = ":".join(str(index) for index in indices)
    material = (
        f"neural-observatory-v0.2-rp:{seed}:{ambient_dim}:{ensemble_index}:{counter}"
    ).encode("utf-8")
    raw = sha256(material).digest()
    denominator = float(1 << 64)
    u1 = (int.from_bytes(raw[:8], "big") + 0.5) / denominator
    u2 = (int.from_bytes(raw[8:16], "big") + 0.5) / denominator
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


def _v02_random_orthonormal_basis(
    seed: int, ambient_dim: int, projection_dim: int, ensemble_index: int
) -> tuple[tuple[float, ...], ...]:
    basis: list[tuple[float, ...]] = []
    for basis_index in range(projection_dim):
        residual = [
            _v02_standard_normal(
                seed, ambient_dim, ensemble_index, basis_index, coord_index
            )
            for coord_index in range(ambient_dim)
        ]
        for previous in basis:
            proj = math.fsum(
                a * b for a, b in zip(residual, previous, strict=True)
            )
            residual = [
                a - proj * b for a, b in zip(residual, previous, strict=True)
            ]
        norm = math.sqrt(math.fsum(v * v for v in residual))
        if not math.isfinite(norm) or norm <= 1e-12:
            raise RuntimeError("v0.2 random projection basis construction failed")
        basis.append(tuple(v / norm for v in residual))
    return tuple(basis)


def measure_artifact_baselines_v02(
    *,
    source_seed: int,
    artifact: ObservationArtifact,
    reference_channel_ids: Sequence[str] | None = None,
) -> ArtifactBaselineRecordV02:
    """Measure repaired observation-only v0.2 baselines on one observation artifact.

    Fixes B0.5 defects:
    - ``signal_to_noise_ratio`` is estimated strictly from observations via
      lag-1 difference innovation variance ``0.5 * var(x_t - x_{t-1})`` vs
      total variance (never reading oracle ``noise_standard_deviation``).
    - ``random_projection_reconstruction_error`` embeds centered observations
      into the ambient reference channel space (zero-filling missing channels)
      with fixed subspace dimension ``k=2`` (abstaining when ``channel_count < 2``)
      and normalizes against estimated full-array ambient energy ``(D/c) * E_obs``
      averaged over a fixed deterministic ensemble of 16 orthonormal 2D bases.
    """

    centered, sample_count, channel_count = _center_observations(artifact)
    centered_energy = _finite_fsum(
        (value * value for row in centered for value in row),
        field="centered observation energy",
    )
    centered_power = centered_energy / (sample_count * channel_count)

    # 1) Observation-only lag-1 difference SNR estimator (zero oracle access).
    if sample_count < 2 or centered_power <= 0.0:
        innovation_noise_var = 0.0
        snr_value: float | None = None
    else:
        diffs = tuple(
            tuple(
                centered[t][c] - centered[t - 1][c]
                for c in range(channel_count)
            )
            for t in range(1, sample_count)
        )
        diff_count = len(diffs)
        diff_means = tuple(
            _finite_fsum((row[c] for row in diffs), field="diff mean") / diff_count
            for c in range(channel_count)
        )
        diff_energy = _finite_fsum(
            (
                (row[c] - diff_means[c]) ** 2
                for row in diffs
                for c in range(channel_count)
            ),
            field="diff variance",
        )
        innovation_noise_var = 0.5 * diff_energy / (diff_count * channel_count)
        signal_power = max(centered_power - innovation_noise_var, 0.0)
        snr_value = min(1.0, max(0.0, signal_power / centered_power))

    # 2) Spectral entropy effective rank.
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
        effective_rank: float | None = None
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

    # 3) Ambient-dimension zero-filled random projection reconstruction error (fixed k=2).
    canonical_present_ids = tuple(sorted(artifact.operator.channel_ids))
    if reference_channel_ids is not None:
        canonical_ref_ids = tuple(sorted(set(reference_channel_ids)))
        ambient_dim = max(len(canonical_ref_ids), channel_count)
    else:
        canonical_ref_ids = canonical_present_ids
        ambient_dim = channel_count

    projection_dim = V02_PROJECTION_SUBSPACE_DIM
    rp_status = BaselineStatus.MEASURED.value
    rp_reason: str | None = None
    reconstruction_error: float | None
    if centered_energy <= 0.0:
        rp_status = BaselineStatus.ABSTAIN_ZERO_ENERGY.value
        rp_reason = "ZERO_CENTERED_OBSERVATION_ENERGY"
        reconstruction_error = None
    elif channel_count < projection_dim or ambient_dim < projection_dim:
        rp_status = "ABSTAIN_INSUFFICIENT_CHANNELS"
        rp_reason = f"CHANNEL_COUNT_BELOW_FIXED_SUBSPACE_DIM_{projection_dim}"
        reconstruction_error = None
    else:
        ref_index = {cid: idx for idx, cid in enumerate(canonical_ref_ids)}
        if all(cid in ref_index for cid in canonical_present_ids):
            slot_indices = tuple(ref_index[cid] for cid in canonical_present_ids)
        else:
            slot_indices = tuple(range(channel_count))
        ambient_rows: list[tuple[float, ...]] = []
        for row in centered:
            embedded = [0.0] * ambient_dim
            for local_idx, value in enumerate(row):
                embedded[slot_indices[local_idx]] = value
            ambient_rows.append(tuple(embedded))
        ambient_energy = centered_energy * (float(ambient_dim) / float(channel_count))
        errors: list[float] = []
        for ensemble_index in range(V02_PROJECTION_ENSEMBLE_COUNT):
            basis = _v02_random_orthonormal_basis(
                source_seed, ambient_dim, projection_dim, ensemble_index
            )
            captured_energy = math.fsum(
                math.fsum(
                    value * basis_value
                    for value, basis_value in zip(row, basis_vector, strict=True)
                )
                ** 2
                for row in ambient_rows
                for basis_vector in basis
            )
            err = min(1.0, max(0.0, 1.0 - captured_energy / ambient_energy))
            errors.append(err)
        reconstruction_error = math.fsum(errors) / len(errors)

    def _build(
        baseline_id: str,
        value: float | None,
        direction: str,
        unit: str,
        *,
        status_override: str | None = None,
        reason_override: str | None = None,
    ) -> BaselineMeasurementV02:
        if value is None:
            return BaselineMeasurementV02(
                baseline_id=baseline_id,
                status=status_override or BaselineStatus.ABSTAIN_ZERO_ENERGY.value,
                value=None,
                direction=direction,
                unit=unit,
                reason=reason_override or "ZERO_CENTERED_OBSERVATION_ENERGY",
            )
        return BaselineMeasurementV02(
            baseline_id=baseline_id,
            status=BaselineStatus.MEASURED.value,
            value=value,
            direction=direction,
            unit=unit,
            reason=None,
        )

    measurements = (
        _build(
            "signal_to_noise_ratio",
            snr_value,
            "higher_is_better",
            "dimensionless_observation_lag1_signal_fraction",
        ),
        _build(
            "effective_rank",
            effective_rank,
            "higher_is_better",
            "dimensionless_effective_channels",
        ),
        _build(
            "random_projection_reconstruction_error",
            reconstruction_error,
            "lower_is_better",
            "dimensionless_ambient_residual_energy_fraction",
            status_override=rp_status,
            reason_override=rp_reason,
        ),
    )
    return ArtifactBaselineRecordV02(
        artifact_id=artifact.artifact_id,
        kind=artifact.kind,
        level=artifact.level,
        sample_count=sample_count,
        channel_count=channel_count,
        ambient_channel_count=ambient_dim,
        centered_observation_power=centered_power,
        estimated_innovation_noise_variance=innovation_noise_var,
        random_projection_dimension=projection_dim,
        measurements=measurements,
    )


def _shift_training_targets_v02(targets: Matrix) -> Matrix:
    shift = max(17, len(targets) // 3)
    offset = shift % len(targets)
    return targets[-offset:] + targets[:-offset]


def _decoder_score_v02(
    family: str,
    observations: Matrix,
    targets: Matrix,
    partition: TemporalPartitionV02,
    *,
    shift_training_targets: bool,
) -> DecoderScore:
    train_x = observations[partition.train_start : partition.train_end]
    train_y = targets[partition.train_start : partition.train_end]
    if shift_training_targets:
        train_y = _shift_training_targets_v02(train_y)
    val_x = observations[partition.val_start : partition.val_end]
    val_y = targets[partition.val_start : partition.val_end]
    test_x = observations[partition.test_start : partition.test_end]
    test_y = targets[partition.test_start : partition.test_end]
    training_mean = _standardization(
        targets[partition.train_start : partition.train_end]
    ).means

    if family == "ridge_linear":
        try:
            candidates: list[tuple[float, float, Any]] = []
            for alpha in RIDGE_GRID:
                model = _fit_ridge(train_x, train_y, alpha)
                val_err = _normalized_squared_error(
                    _predict_ridge(model, val_x), val_y, training_mean
                )
                candidates.append((val_err, alpha, model))
            val_err, alpha, selected = min(
                candidates, key=lambda item: (item[0], item[1])
            )
            test_err = _normalized_squared_error(
                _predict_ridge(selected, test_x), test_y, training_mean
            )
        except (ArithmeticError, OverflowError, ValueError) as exc:
            return DecoderScore(
                decoder_family=family,
                status=HarnessStatus.ABSTAIN_NUMERICAL_FAILURE,
                selected_parameter=None,
                validation_normalized_squared_error=None,
                test_normalized_squared_error=None,
                reason=str(exc),
            )
        return DecoderScore(
            decoder_family=family,
            status=HarnessStatus.MEASURED_CONFORMANCE_SENTINEL,
            selected_parameter=alpha,
            validation_normalized_squared_error=val_err,
            test_normalized_squared_error=test_err,
            reason=None,
        )

    if family == "kalman_filter":
        try:
            candidates_kf: list[tuple[float, float, Any]] = []
            for cov_floor in KALMAN_FLOOR_GRID:
                model = _fit_kalman(train_x, train_y, cov_floor)
                val_err = _normalized_squared_error(
                    _filter_kalman(model, val_x), val_y, training_mean
                )
                candidates_kf.append((val_err, cov_floor, model))
            val_err, cov_floor, selected = min(
                candidates_kf, key=lambda item: (item[0], -item[1])
            )
            test_err = _normalized_squared_error(
                _filter_kalman(selected, test_x), test_y, training_mean
            )
        except (ArithmeticError, OverflowError, ValueError) as exc:
            return DecoderScore(
                decoder_family=family,
                status=HarnessStatus.ABSTAIN_NUMERICAL_FAILURE,
                selected_parameter=None,
                validation_normalized_squared_error=None,
                test_normalized_squared_error=None,
                reason=str(exc),
            )
        return DecoderScore(
            decoder_family=family,
            status=HarnessStatus.MEASURED_CONFORMANCE_SENTINEL,
            selected_parameter=cov_floor,
            validation_normalized_squared_error=val_err,
            test_normalized_squared_error=test_err,
            reason=None,
        )

    raise DevelopmentPilotV02Error(f"unknown decoder family: {family}")


def evaluate_decoder_loss_v02(
    family: str,
    artifact: ObservationArtifact,
    undegraded_control: ObservationArtifact,
    targets: Matrix,
    partition: TemporalPartitionV02,
    *,
    shift_artifact_targets: bool = False,
    control_score_override: DecoderScore | None = None,
) -> DecoderLossSentinel:
    """Compute decoder loss with repaired B0.7 target-shift control.

    When ``shift_artifact_targets=True``, ONLY the artifact training targets
    are circularly shifted while the matched undegraded reference decoder
    remains unshifted, so destroying target alignment produces a strongly
    positive loss (> 0.5) instead of cancelling out to ~0.0.
    """

    artifact_score = _decoder_score_v02(
        family,
        artifact.observations,
        targets,
        partition,
        shift_training_targets=shift_artifact_targets,
    )
    control_score = (
        control_score_override
        if control_score_override is not None
        else _decoder_score_v02(
            family,
            undegraded_control.observations,
            targets,
            partition,
            shift_training_targets=False,
        )
    )
    if (
        artifact_score.status is not HarnessStatus.MEASURED_CONFORMANCE_SENTINEL
        or control_score.status is not HarnessStatus.MEASURED_CONFORMANCE_SENTINEL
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


def _v02_formal_provider_arguments(
    surface: DevelopmentSurface,
    *,
    artifact: ObservationArtifact,
    partition: TemporalPartitionV02,
) -> dict[str, Any]:
    """Build training-block formal-metric arguments on an evenly-spaced 48-point grid."""

    train_len = partition.train_end - partition.train_start
    stride = max(1, train_len // V02_FORMAL_SAMPLE_POINTS)
    sample_indices = tuple(
        range(partition.train_start, partition.train_end, stride)
    )[:V02_FORMAL_SAMPLE_POINTS]
    states = tuple(surface.oracle.latent_system.states[idx] for idx in sample_indices)
    observations = tuple(artifact.observations[idx] for idx in sample_indices)
    block_sha256 = canonical_json_sha256(
        {
            "artifact_id": artifact.artifact_id,
            "sample_indices": list(sample_indices),
            "observations": observations,
        }
    )
    pair_ids: list[str] = []
    expected_distances: list[float] = []
    observed_distances: list[float] = []
    sign_flipped_distances: list[float] = []
    sign_flipped = tuple(
        tuple(-value if idx == 0 else value for idx, value in enumerate(row))
        for row in observations
    )
    for left in range(len(states)):
        for right in range(left + 1, len(states)):
            pair_ids.append(f"train_pair_{left:03d}_{right:03d}")
            expected_distances.append(_euclidean(states[left], states[right]))
            observed_distances.append(
                _euclidean(observations[left], observations[right])
            )
            sign_flipped_distances.append(
                _euclidean(sign_flipped[left], sign_flipped[right])
            )
    positive = tuple(v for v in expected_distances if v > 0.0)
    local_radius = _median(positive)
    topology_result = {
        "adapter_id": "dev-v02-explicit-no-topology-claim-control",
        "preserved": False,
        "result_id": f"dev-v02-no-topology-claim-{block_sha256}",
        "meaning": "development_diagnostic_placeholder_not_topology_evidence",
    }
    return {
        "expected_distances": expected_distances,
        "observed_distances": observed_distances,
        "evaluation_pair_ids": pair_ids,
        "evaluation_support_id": f"dev-v02-train-{block_sha256}",
        "observer_frame": {
            "system": "b0_controlled_switching_linear_dynamical_system_v0_2",
            "state": "six_dimensional_synthetic_oracle_state",
            "projection": (
                f"{artifact.artifact_id}_train_grid_[{partition.train_start},{partition.train_end})"
            ),
            "intrinsic_distance_metric": "euclidean",
            "intrinsic_distance_unit": "synthetic_state_unit",
            "frame_distance_metric": "euclidean",
            "frame_distance_unit": "synthetic_state_unit",
            "guidance_coordinate_frame": "dev_v02_declared_control_2d",
        },
        "scale_policy": "commensurate_units",
        "scale_calibration_id": "commensurate_units_no_calibration",
        "calibration_pair_ids": [],
        "calibration_expected_distances": [],
        "calibration_observed_distances": [],
        "coverage_observed_support": float(artifact.operator.spatial_rank),
        "coverage_declared_support": float(surface.receipt.state_dimension),
        "coverage_method": "observer_rank_over_declared_state_dimension",
        "coverage_support_id": f"dev-v02-coverage-{block_sha256}",
        "stability_observed_distance_sets": [
            observed_distances,
            sign_flipped_distances,
        ],
        "stability_frame_ids": ["base", "first_coordinate_sign_flip"],
        "stability_manifest_id": f"dev-v02-stability-{block_sha256}",
        "topology_preserved": False,
        "topology_adapter_id": topology_result["adapter_id"],
        "topology_result_id": topology_result["result_id"],
        "topology_result_sha256": canonical_json_sha256(topology_result),
        "local_radius": local_radius,
        "guidance_vectors": [[1.0, 0.0], [1.0, 0.0]],
        "guidance_source_ids": [
            "declared_reference_direction",
            "identity_control_direction",
        ],
        "guidance_manifest_id": f"dev-v02-guidance-{block_sha256}",
        "guidance_orientation_rule": (
            "fixed_identical_unit_vectors_for_development_diagnostic_only"
        ),
    }


def _compute_v02_collapse(
    surface: DevelopmentSurface, artifact: ObservationArtifact
) -> tuple[str, float | None]:
    operator = artifact.operator
    if (
        operator.noise_standard_deviation != 0.0
        or operator.pairwise_noise_correlation != 0.0
        or operator.temporal_window != 1
        or operator.time_varying
        or operator.matrix != operator.final_matrix
    ):
        return "ABSTAIN_UNSUPPORTED_OBSERVER", None
    value = task_blind_subspace_energy_ratio(
        surface.oracle.task_target.projection,
        operator.blind_set_basis,
    )
    return "MEASURED_DEVELOPMENT_SENTINEL", value


def _fit_and_predict_meta_ridge(
    train_x: Matrix,
    train_y: Vector,
    holdout_x: Matrix,
    *,
    alpha: float = V02_META_RIDGE_ALPHA,
) -> Vector:
    combined = train_x + holdout_x
    stats = _meta_training_standardization(combined, training_count=len(train_x))
    std_combined = _meta_apply_standardization(combined, stats)
    std_train = std_combined[: len(train_x)]
    std_holdout = std_combined[len(train_x) :]

    # Design matrix with unpenalized intercept in column 0.
    width = len(std_train[0]) + 1
    design = tuple((1.0, *row) for row in std_train)
    gram = [
        [
            math.fsum(row[left] * row[right] for row in design)
            for right in range(width)
        ]
        for left in range(width)
    ]
    for index in range(1, width):
        gram[index][index] += alpha
    rhs = tuple(
        math.fsum(row[column] * target for row, target in zip(design, train_y, strict=True))
        for column in range(width)
    )
    params = _meta_solve_linear_system(tuple(tuple(r) for r in gram), rhs)
    intercept = params[0]
    coeffs = params[1:]
    return tuple(
        intercept + math.fsum(c * x for c, x in zip(coeffs, row, strict=True))
        for row in std_holdout
    )


def _mean_squared_error(preds: Sequence[float], actuals: Sequence[float]) -> float:
    return math.fsum(
        (p - y) ** 2 for p, y in zip(preds, actuals, strict=True)
    ) / len(actuals)


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    if len(xs) < 2:
        return None
    mx = math.fsum(xs) / len(xs)
    my = math.fsum(ys) / len(ys)
    vx = math.fsum((x - mx) ** 2 for x in xs)
    vy = math.fsum((y - my) ** 2 for y in ys)
    if vx <= PIVOT_TOLERANCE or vy <= PIVOT_TOLERANCE:
        return None
    cov = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    return cov / math.sqrt(vx * vy)


def _ranks(values: Sequence[float]) -> list[float]:
    indexed = sorted(enumerate(values), key=lambda pair: pair[1])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(indexed):
        end = start
        while end + 1 < len(indexed) and indexed[end + 1][1] == indexed[start][1]:
            end += 1
        avg_rank = 0.5 * (start + end) + 1.0
        for pos in range(start, end + 1):
            ranks[indexed[pos][0]] = avg_rank
        start = end + 1
    return ranks


def _spearman(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    if len(xs) < 2:
        return None
    return _pearson(_ranks(xs), _ranks(ys))


def _cyclic_seed_permutation_offset(
    metric_id: str, decoder_family: str, seed_count: int
) -> int:
    material = f"{DEV_PILOT_V02_CONTRACT_ID}:{metric_id}:{decoder_family}".encode(
        "utf-8"
    )
    digest = sha256(material).digest()
    return 1 + (int.from_bytes(digest[:8], "big") % max(1, seed_count - 1))


def _evaluate_loso_meta_model(
    rows: Sequence[Mapping[str, Any]],
    *,
    seeds: Sequence[int],
    metric_id: str,
    decoder_family: str,
) -> dict[str, Any]:
    eligible = [
        row
        for row in rows
        if row["decoder_family"] == decoder_family
        and row["features"][metric_id]["eligible"]
        and all(row["features"][b]["eligible"] for b in V02_BASELINE_IDS)
    ]
    by_seed: dict[int, list[Mapping[str, Any]]] = {seed: [] for seed in seeds}
    for row in eligible:
        by_seed[row["seed"]].append(row)

    if any(not by_seed[seed] for seed in seeds):
        return {
            "metric_id": metric_id,
            "decoder_family": decoder_family,
            "status": "ABSTAIN_INCOMPLETE_SEED_COVERAGE",
            "eligible_row_count": len(eligible),
        }

    ordered_seeds = tuple(sorted(seeds))
    fold_results: list[dict[str, Any]] = []
    for held_out_seed in ordered_seeds:
        train_seeds = tuple(s for s in ordered_seeds if s != held_out_seed)
        train_rows = [row for s in train_seeds for row in by_seed[s]]
        holdout_rows = by_seed[held_out_seed]

        m0_train_x = tuple(
            tuple(float(row["features"][b]["value"]) for b in V02_BASELINE_IDS)
            for row in train_rows
        )
        m0_holdout_x = tuple(
            tuple(float(row["features"][b]["value"]) for b in V02_BASELINE_IDS)
            for row in holdout_rows
        )
        m1_train_x = tuple(
            (*x, float(row["features"][metric_id]["value"]))
            for x, row in zip(m0_train_x, train_rows, strict=True)
        )
        m1_holdout_x = tuple(
            (*x, float(row["features"][metric_id]["value"]))
            for x, row in zip(m0_holdout_x, holdout_rows, strict=True)
        )
        train_y = tuple(float(row["decoder_loss"]) for row in train_rows)
        holdout_y = tuple(float(row["decoder_loss"]) for row in holdout_rows)

        # Fold-local seed permutation control (B0.14): rotate structural feature
        # across training seeds within matching (kind, level) condition.
        offset = _cyclic_seed_permutation_offset(
            metric_id, decoder_family, len(train_seeds)
        )
        donor_by_train_seed = {
            train_seeds[idx]: train_seeds[(idx + offset) % len(train_seeds)]
            for idx in range(len(train_seeds))
        }
        struct_lookup = {
            (row["seed"], row["kind"], row["level"]): float(
                row["features"][metric_id]["value"]
            )
            for row in train_rows
        }
        m1_perm_train_x = tuple(
            (
                *x,
                struct_lookup[
                    (donor_by_train_seed[row["seed"]], row["kind"], row["level"])
                ],
            )
            for x, row in zip(m0_train_x, train_rows, strict=True)
        )

        m0_preds = _fit_and_predict_meta_ridge(m0_train_x, train_y, m0_holdout_x)
        m1_preds = _fit_and_predict_meta_ridge(m1_train_x, train_y, m1_holdout_x)
        m1_perm_preds = _fit_and_predict_meta_ridge(
            m1_perm_train_x, train_y, m1_holdout_x
        )

        m0_mse = _mean_squared_error(m0_preds, holdout_y)
        m1_mse = _mean_squared_error(m1_preds, holdout_y)
        m1_perm_mse = _mean_squared_error(m1_perm_preds, holdout_y)
        fold_results.append(
            {
                "held_out_seed": held_out_seed,
                "holdout_row_count": len(holdout_rows),
                "m0_mse": m0_mse,
                "m1_mse": m1_mse,
                "m1_permuted_mse": m1_perm_mse,
                "delta_mse_m0_minus_m1": m0_mse - m1_mse,
                "delta_mse_m0_minus_m1_permuted": m0_mse - m1_perm_mse,
            }
        )

    deltas = [f["delta_mse_m0_minus_m1"] for f in fold_results]
    perm_deltas = [f["delta_mse_m0_minus_m1_permuted"] for f in fold_results]
    m0_mses = [f["m0_mse"] for f in fold_results]
    m1_mses = [f["m1_mse"] for f in fold_results]
    mean_m0 = math.fsum(m0_mses) / len(m0_mses)
    mean_m1 = math.fsum(m1_mses) / len(m1_mses)
    mean_delta = math.fsum(deltas) / len(deltas)
    mean_perm_delta = math.fsum(perm_deltas) / len(perm_deltas)
    mean_y_var = (
        math.fsum(
            (row["decoder_loss"] - (math.fsum(r["decoder_loss"] for r in eligible) / len(eligible))) ** 2
            for row in eligible
        )
        / len(eligible)
    )
    return {
        "metric_id": metric_id,
        "decoder_family": decoder_family,
        "status": "MEASURED_DEVELOPMENT_DIAGNOSTIC",
        "eligible_row_count": len(eligible),
        "eligible_rows_per_seed": len(by_seed[ordered_seeds[0]]),
        "fold_count": len(fold_results),
        "macro_mean_m0_mse": mean_m0,
        "macro_mean_m1_mse": mean_m1,
        "macro_mean_delta_mse": mean_delta,
        "relative_mse_reduction_pct": (
            100.0 * mean_delta / mean_m0 if mean_m0 > PIVOT_TOLERANCE else None
        ),
        "m0_r2_proxy": (
            1.0 - mean_m0 / mean_y_var if mean_y_var > PIVOT_TOLERANCE else None
        ),
        "m1_r2_proxy": (
            1.0 - mean_m1 / mean_y_var if mean_y_var > PIVOT_TOLERANCE else None
        ),
        "positive_delta_seed_count": sum(1 for d in deltas if d > 0.0),
        "macro_mean_permuted_delta_mse": mean_perm_delta,
        "seed_folds": fold_results,
    }


def _ensure_outside_repo(repo_root: Path, target: Path) -> Path:
    root = repo_root.resolve()
    resolved = target.resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        return resolved
    raise DevelopmentPilotV02Error(
        "v0.2 development pilot outputs must be written strictly outside the Git repository"
    )


def run_development_pilot_v02(
    repo_root: Path,
    *,
    output_dir: Path,
    provider_repository: Path | None = None,
    seeds: Sequence[int] | None = None,
    steps: int = V02_DEFAULT_STEPS,
) -> dict[str, Any]:
    """Run the repaired unprivileged 12-seed v0.2 development pilot and write JSON outside Git."""

    started = time.perf_counter()
    root = repo_root.resolve()
    out_root = _ensure_outside_repo(root, output_dir)
    _, split_manifest = load_b0_records(root)
    dev_partition = dict(split_manifest.partitions)[SplitRole.DEVELOPMENT]
    if dev_partition.requires_explicit_authorization:
        raise DevelopmentPilotV02Error(
            "split manifest does not permit unprivileged development execution"
        )
    requested_seeds = (
        tuple(dev_partition.seeds) if seeds is None else tuple(seeds)
    )
    if not requested_seeds or len(requested_seeds) != len(set(requested_seeds)):
        raise DevelopmentPilotV02Error("seeds must be nonempty and unique")
    for seed in requested_seeds:
        if seed not in dev_partition.seeds:
            raise ExecutionAuthorizationError(
                f"seed {seed} is not in the frozen development split {list(dev_partition.seeds)}"
            )

    partition = temporal_partition_v02(steps)
    provider_repo = (
        (root.parent / "neural-geometry").resolve()
        if provider_repository is None
        else provider_repository.expanduser().resolve()
    )
    provider_identity = load_metric_adapter_contract(root).provider
    provider = PinnedNeuralGeometryProvider(provider_repo, provider_identity)
    provider.verify()

    records: list[dict[str, Any]] = []
    seed_summaries: list[dict[str, Any]] = []

    for seed in requested_seeds:
        surface = generate_development_surface_v02(root, seed=seed, steps=steps)
        targets = surface.oracle.task_target.values
        undegraded = surface.undegraded_control
        ref_channel_ids = surface.oracle.reference_operator.channel_ids
        randomized_by_id = {
            item.artifact_id: item
            for item in surface.randomized_observer_controls
        }

        # Precompute unshifted matched undegraded control scores once per seed & family.
        undegraded_scores = {
            family: _decoder_score_v02(
                family,
                undegraded.observations,
                targets,
                partition,
                shift_training_targets=False,
            )
            for family in V02_DECODER_FAMILIES
        }

        # Batch all 19 formal metric provider calls for this seed into ONE python -I subprocess.
        provider_args = [
            _v02_formal_provider_arguments(
                surface, artifact=artifact, partition=partition
            )
            for artifact in surface.degradations
        ]
        provider_results = provider.build_and_validate_batch(provider_args)

        # Verify zero duplicate observation payloads per seed.
        obs_hashes = {
            canonical_json_sha256(artifact.observations)
            for artifact in surface.degradations
        }
        if len(obs_hashes) != len(surface.degradations):
            raise RuntimeError(
                f"v0.2 surface seed {seed} unexpectedly produced duplicate observation payloads"
            )

        for artifact, (formal_report, formal_validation) in zip(
            surface.degradations, provider_results, strict=True
        ):
            if formal_validation.get("valid") is not True or formal_validation.get("errors") != []:
                raise RuntimeError(
                    f"provider rejected formal report for seed={seed} artifact={artifact.artifact_id}"
                )
            train_slice_artifact = replace(
                artifact,
                observations=artifact.observations[
                    partition.train_start : partition.train_end
                ],
            )
            baselines = measure_artifact_baselines_v02(
                source_seed=seed,
                artifact=train_slice_artifact,
                reference_channel_ids=ref_channel_ids,
            )
            baseline_map = baselines.by_id()
            collapse_status, collapse_value = _compute_v02_collapse(surface, artifact)
            metrics_map = formal_report["metrics"]
            ps_val = float(metrics_map["PS_v1"]["value"])
            lgd_val = float(metrics_map["LGD_v1"]["value"])
            randomized_artifact = randomized_by_id[
                artifact.matched_randomized_control_id
            ]

            features_payload: dict[str, dict[str, Any]] = {
                baseline_id: {
                    "eligible": baseline_map[baseline_id].status == BaselineStatus.MEASURED.value,
                    "status": baseline_map[baseline_id].status,
                    "value": baseline_map[baseline_id].value,
                }
                for baseline_id in V02_BASELINE_IDS
            }
            features_payload["projection_shadow_fidelity"] = {
                "eligible": True,
                "status": "ADAPTED_PROVIDER_METRIC",
                "value": ps_val,
            }
            features_payload["local_geodesic_distortion"] = {
                "eligible": True,
                "status": "ADAPTED_PROVIDER_METRIC",
                "value": lgd_val,
            }
            features_payload["distinguishability_collapse_rate"] = {
                "eligible": collapse_value is not None,
                "status": collapse_status,
                "value": collapse_value,
            }

            for family in V02_DECODER_FAMILIES:
                outcome = evaluate_decoder_loss_v02(
                    family,
                    artifact,
                    undegraded,
                    targets,
                    partition,
                    shift_artifact_targets=False,
                    control_score_override=undegraded_scores[family],
                )
                shift_ctrl = evaluate_decoder_loss_v02(
                    family,
                    artifact,
                    undegraded,
                    targets,
                    partition,
                    shift_artifact_targets=True,
                    control_score_override=undegraded_scores[family],
                )
                rand_ctrl = evaluate_decoder_loss_v02(
                    family,
                    randomized_artifact,
                    undegraded,
                    targets,
                    partition,
                    shift_artifact_targets=False,
                    control_score_override=undegraded_scores[family],
                )
                records.append(
                    {
                        "seed": seed,
                        "artifact_id": artifact.artifact_id,
                        "kind": artifact.kind,
                        "level": float(artifact.level),
                        "channel_count": len(artifact.operator.channel_ids),
                        "decoder_family": family,
                        "features": features_payload,
                        "decoder_loss": outcome.normalized_squared_error_loss,
                        "artifact_test_nse": outcome.artifact.test_normalized_squared_error,
                        "undegraded_test_nse": outcome.matched_undegraded.test_normalized_squared_error,
                        "target_shift_control_loss": shift_ctrl.normalized_squared_error_loss,
                        "randomized_observer_control_loss": rand_ctrl.normalized_squared_error_loss,
                    }
                )

        seed_summaries.append(
            {
                "seed": seed,
                "artifact_count": len(surface.degradations),
                "unique_observation_payloads": len(obs_hashes),
                "undegraded_ridge_test_nse": undegraded_scores["ridge_linear"].test_normalized_squared_error,
                "undegraded_kalman_test_nse": undegraded_scores["kalman_filter"].test_normalized_squared_error,
            }
        )

    # Evaluate LOSO meta-model across all 6 (structural_metric x decoder_family) pairs.
    loso_results = [
        _evaluate_loso_meta_model(
            records,
            seeds=requested_seeds,
            metric_id=metric_id,
            decoder_family=decoder_family,
        )
        for metric_id in V02_STRUCTURAL_METRIC_IDS
        for decoder_family in V02_DECODER_FAMILIES
    ]

    # Univariate Spearman & Pearson correlations with decoder_loss by decoder family.
    all_feature_ids = (*V02_BASELINE_IDS, *V02_STRUCTURAL_METRIC_IDS)
    univariate_correlations: dict[str, dict[str, Any]] = {}
    for family in V02_DECODER_FAMILIES:
        fam_rows = [r for r in records if r["decoder_family"] == family]
        univariate_correlations[family] = {}
        for fid in all_feature_ids:
            xs = [
                float(r["features"][fid]["value"])
                for r in fam_rows
                if r["features"][fid]["eligible"] and r["decoder_loss"] is not None
            ]
            ys = [
                float(r["decoder_loss"])
                for r in fam_rows
                if r["features"][fid]["eligible"] and r["decoder_loss"] is not None
            ]
            univariate_correlations[family][fid] = {
                "n": len(xs),
                "spearman_with_decoder_loss": _spearman(xs, ys),
                "pearson_with_decoder_loss": _pearson(xs, ys),
            }

    # Per-degradation-kind summary of decoder loss, controls, and key features.
    by_kind: dict[str, dict[str, Any]] = {}
    kinds_order = (
        "undegraded_reference",
        "channel_loss",
        "additive_noise",
        "correlated_noise",
        "temporal_aggregation",
        "drift",
    )
    for kind in kinds_order:
        by_kind[kind] = {}
        for family in V02_DECODER_FAMILIES:
            subset = [
                r
                for r in records
                if r["kind"] == kind and r["decoder_family"] == family
            ]
            if not subset:
                continue
            losses = [float(r["decoder_loss"]) for r in subset]
            shifts = [float(r["target_shift_control_loss"]) for r in subset]
            by_kind[kind][family] = {
                "n": len(subset),
                "mean_decoder_loss": math.fsum(losses) / len(losses),
                "min_decoder_loss": min(losses),
                "max_decoder_loss": max(losses),
                "mean_target_shift_control_loss": math.fsum(shifts) / len(shifts),
                "min_target_shift_control_loss": min(shifts),
                "mean_snr": math.fsum(
                    float(r["features"]["signal_to_noise_ratio"]["value"])
                    for r in subset
                )
                / len(subset),
                "mean_rp_error": math.fsum(
                    float(
                        r["features"]["random_projection_reconstruction_error"][
                            "value"
                        ]
                    )
                    for r in subset
                )
                / len(subset),
                "mean_ps_fidelity": math.fsum(
                    float(r["features"]["projection_shadow_fidelity"]["value"])
                    for r in subset
                )
                / len(subset),
                "mean_lgd": math.fsum(
                    float(r["features"]["local_geodesic_distortion"]["value"])
                    for r in subset
                )
                / len(subset),
            }

    all_shift_losses = [float(r["target_shift_control_loss"]) for r in records]
    elapsed_seconds = time.perf_counter() - started

    readout: dict[str, Any] = {
        "schema_version": DEV_PILOT_V02_SCHEMA_VERSION,
        "contract_id": DEV_PILOT_V02_CONTRACT_ID,
        "boundary": DEV_PILOT_V02_BOUNDARY,
        "evidence_class": DEV_PILOT_V02_EVIDENCE_CLASS,
        "scientific_claim_authority": DEV_PILOT_V02_CLAIM_AUTHORITY,
        "claim_ceiling": DEV_PILOT_V02_CLAIM_CEILING,
        "development_only": True,
        "confirmatory_valid": False,
        "reserved_splits_consumed": False,
        "split_role": SplitRole.DEVELOPMENT.value,
        "seeds": list(requested_seeds),
        "seed_count": len(requested_seeds),
        "artifacts_per_seed": 19,
        "total_records": len(records),
        "temporal_partition": partition.as_mapping(),
        "provider_revision": provider_identity.reference_revision,
        "elapsed_seconds": round(elapsed_seconds, 3),
        "control_diagnostics": {
            "all_target_shift_losses_min": min(all_shift_losses),
            "all_target_shift_losses_mean": (
                math.fsum(all_shift_losses) / len(all_shift_losses)
            ),
            "all_target_shift_losses_max": max(all_shift_losses),
            "target_shift_destructive_check_passed": (
                min(all_shift_losses) > 0.5
            ),
            "zero_duplicate_artifacts_verified": all(
                s["artifact_count"] == s["unique_observation_payloads"] == 19
                for s in seed_summaries
            ),
        },
        "loso_meta_model_results": loso_results,
        "univariate_correlations": univariate_correlations,
        "summary_by_degradation_kind": by_kind,
        "seed_summaries": seed_summaries,
    }
    readout["content_sha256"] = canonical_json_sha256(readout)

    out_root.mkdir(parents=True, exist_ok=True)
    out_file = out_root / "dev-pilot-v02-readout.json"
    out_file.write_text(
        json.dumps(readout, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return readout
