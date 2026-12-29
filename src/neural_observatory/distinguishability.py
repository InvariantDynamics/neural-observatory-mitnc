"""B0.4 BCI-owned distinguishability-collapse metric conformance."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
import json
import math
from pathlib import Path
from typing import Any

from .execution import EXECUTION_RELATIVE_PATH, load_development_execution_contract
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    canonical_json_sha256,
    load_metric_adapter_contract,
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


COLLAPSE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "distinguishability-collapse-v0.1.schema.json"
)
COLLAPSE_RELATIVE_PATH = Path(
    "protocols/b0/distinguishability-collapse-v0.1.json"
)
EXPECTED_COLLAPSE_CANONICAL_SHA256 = (
    "7dbc7484f6983cc7c1fb637118f2b9ab2c75cbe86a0367b6acf3341f0b63c1c4"
)
ORTHONORMAL_TOLERANCE = 1e-9


class CollapseStatus(str, Enum):
    MEASURED_DEVELOPMENT_SENTINEL = "MEASURED_DEVELOPMENT_SENTINEL"
    ABSTAIN_INVALID_SURFACE = "ABSTAIN_INVALID_SURFACE"
    ABSTAIN_ARTIFACT_NOT_IN_SURFACE = "ABSTAIN_ARTIFACT_NOT_IN_SURFACE"
    ABSTAIN_UNSUPPORTED_OBSERVER = "ABSTAIN_UNSUPPORTED_OBSERVER"
    ABSTAIN_INVALID_OPERATOR = "ABSTAIN_INVALID_OPERATOR"
    ABSTAIN_ZERO_TASK_ENERGY = "ABSTAIN_ZERO_TASK_ENERGY"


@dataclass(frozen=True, slots=True)
class DistinguishabilityCollapseContract:
    contract_id: str
    metric_id: str
    estimator_id: str
    direction: str
    unit: str
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class DistinguishabilityCollapseResult:
    schema_version: str
    metric_id: str
    estimator_id: str
    status: CollapseStatus
    value: float | None
    lost_task_sensitivity_energy: float | None
    total_task_sensitivity_energy: float | None
    observer_rank: int | None
    blind_subspace_dimension: int | None
    source_seed: int | None
    source_generation_payload_sha256: str | None
    observer_artifact_id: str | None
    observer_artifact_sha256: str | None
    metric_contract_sha256: str
    issues: tuple[str, ...]
    raw_payloads_embedded: bool
    evidence_class: str
    scientific_claim_authority: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "metric_id": self.metric_id,
            "estimator_id": self.estimator_id,
            "status": self.status.value,
            "value": self.value,
            "lost_task_sensitivity_energy": self.lost_task_sensitivity_energy,
            "total_task_sensitivity_energy": self.total_task_sensitivity_energy,
            "observer_rank": self.observer_rank,
            "blind_subspace_dimension": self.blind_subspace_dimension,
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "observer_artifact_id": self.observer_artifact_id,
            "observer_artifact_sha256": self.observer_artifact_sha256,
            "metric_contract_sha256": self.metric_contract_sha256,
            "issues": list(self.issues),
            "raw_payloads_embedded": self.raw_payloads_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


def validate_distinguishability_collapse_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    """Validate the exact B0.4 contract and its live upstream bindings."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="COLLAPSE_CONTRACT_TYPE",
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
                code="COLLAPSE_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_COLLAPSE_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="COLLAPSE_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.4 metric contract; "
                    f"expected={EXPECTED_COLLAPSE_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        b0_report = validate_b0_contract(root)
        issues.extend(b0_report.issues)
        try:
            load_development_execution_contract(root)
            load_metric_adapter_contract(root)
            bindings = value["bindings"]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="COLLAPSE_BINDING_INVALID",
                    path="$.bindings",
                    message=f"cannot validate upstream bindings: {exc}",
                )
            )
        else:
            expected = {
                "observer_surface_protocol": PROTOCOL_RELATIVE_PATH,
                "development_execution_contract": EXECUTION_RELATIVE_PATH,
                "metric_provider_adapter_contract": ADAPTER_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(expected):
                issues.append(
                    ProtocolIssue(
                        code="COLLAPSE_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the three frozen bindings",
                    )
                )
            else:
                for name, relative_path in expected.items():
                    binding = bindings[name]
                    actual_digest = file_sha256(root / relative_path)
                    if (
                        not isinstance(binding, Mapping)
                        or set(binding) != {"path", "sha256"}
                        or binding.get("path") != relative_path.as_posix()
                        or binding.get("sha256") != actual_digest
                    ):
                        issues.append(
                            ProtocolIssue(
                                code="COLLAPSE_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
    return ProtocolValidationReport(tuple(issues))


def load_distinguishability_collapse_contract(
    repo_root: Path,
) -> DistinguishabilityCollapseContract:
    root = repo_root.resolve()
    value = json.loads(
        (root / COLLAPSE_RELATIVE_PATH).read_text(encoding="utf-8")
    )
    report = validate_distinguishability_collapse_contract(value, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(
            f"invalid B0.4 distinguishability-collapse contract: {rendered}"
        )
    metric = value["metric"]
    return DistinguishabilityCollapseContract(
        contract_id=value["contract_id"],
        metric_id=metric["metric_id"],
        estimator_id=metric["estimator_id"],
        direction=metric["direction"],
        unit=metric["unit"],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _dot(left: tuple[float, ...], right: tuple[float, ...]) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _finite_matrix(value: Any, dimension: int) -> bool:
    return isinstance(value, tuple) and all(
        isinstance(row, tuple)
        and len(row) == dimension
        and all(
            isinstance(item, (int, float))
            and not isinstance(item, bool)
            and math.isfinite(float(item))
            for item in row
        )
        for row in value
    )


def _orthonormal(rows: tuple[tuple[float, ...], ...]) -> bool:
    for left_index, left in enumerate(rows):
        for right_index, right in enumerate(rows):
            expected = 1.0 if left_index == right_index else 0.0
            if abs(_dot(left, right) - expected) > ORTHONORMAL_TOLERANCE:
                return False
    return True


def task_blind_subspace_energy_ratio(
    task_projection: tuple[tuple[float, ...], ...],
    blind_basis: tuple[tuple[float, ...], ...],
) -> float:
    """Evaluate the frozen formula without assigning B0 execution authority."""

    if not isinstance(task_projection, tuple) or not task_projection:
        raise ValueError("task projection must contain at least one row")
    first_row = task_projection[0]
    if not isinstance(first_row, tuple) or not first_row:
        raise ValueError("task projection rows must be nonempty tuples")
    dimension = len(first_row)
    if not _finite_matrix(task_projection, dimension):
        raise ValueError("task projection must be a finite rectangular matrix")
    if not _finite_matrix(blind_basis, dimension):
        raise ValueError("blind basis must be a finite rectangular matrix")
    if not _orthonormal(blind_basis):
        raise ValueError("blind basis must be orthonormal")
    denominator = sum(
        value * value for row in task_projection for value in row
    )
    if denominator <= ORTHONORMAL_TOLERANCE:
        raise ZeroDivisionError("task projection energy is zero")
    numerator = sum(
        _dot(task_row, blind_row) ** 2
        for task_row in task_projection
        for blind_row in blind_basis
    )
    return min(1.0, max(0.0, numerator / denominator))


def _surface_artifacts(surface: DevelopmentSurface) -> tuple[ObservationArtifact, ...]:
    return (
        surface.undegraded_control,
        *surface.randomized_observer_controls,
        *surface.degradations,
    )


def _compute_distinguishability_collapse_validated(
    contract: DistinguishabilityCollapseContract,
    contract_digest: str,
    *,
    surface: DevelopmentSurface,
    artifact: ObservationArtifact,
) -> DistinguishabilityCollapseResult:
    """Compute B0.4 collapse when the caller has already validated the surface."""

    if not isinstance(artifact, ObservationArtifact) or artifact not in _surface_artifacts(
        surface
    ):
        return _result(
            contract,
            contract_digest,
            CollapseStatus.ABSTAIN_ARTIFACT_NOT_IN_SURFACE,
            ["ARTIFACT_NOT_IN_SURFACE"],
            surface=surface,
            artifact=artifact if isinstance(artifact, ObservationArtifact) else None,
        )

    operator = artifact.operator
    task_projection = surface.oracle.task_target.projection
    dimension = surface.oracle.latent_system.state_dimension
    receipt_bindings = (
        surface.receipt.protocol_sha256,
        surface.receipt.split_manifest_sha256,
        surface.receipt.execution_contract_sha256,
    )
    artifact_bindings = (
        artifact.bindings.protocol_sha256,
        artifact.bindings.split_manifest_sha256,
        artifact.bindings.execution_contract_sha256,
    )
    oracle_bindings = (
        surface.oracle.bindings.protocol_sha256,
        surface.oracle.bindings.split_manifest_sha256,
        surface.oracle.bindings.execution_contract_sha256,
    )
    issues: list[str] = []
    if artifact_bindings != receipt_bindings or oracle_bindings != receipt_bindings:
        issues.append("SURFACE_BINDING_MISMATCH")
    if (
        operator.noise_standard_deviation != 0.0
        or operator.pairwise_noise_correlation != 0.0
        or operator.temporal_window != 1
        or operator.time_varying
        or operator.matrix != operator.final_matrix
    ):
        return _result(
            contract,
            contract_digest,
            CollapseStatus.ABSTAIN_UNSUPPORTED_OBSERVER,
            [*issues, "UNSUPPORTED_OBSERVER_MODEL"],
            surface=surface,
            artifact=artifact,
        )

    observed_rows = operator.matrix
    blind_rows = operator.blind_set_basis
    if not _finite_matrix(task_projection, dimension):
        issues.append("INVALID_TASK_PROJECTION")
    if not _finite_matrix(observed_rows, dimension):
        issues.append("INVALID_OBSERVER_MATRIX")
    if not _finite_matrix(blind_rows, dimension):
        issues.append("INVALID_BLIND_BASIS")
    if (
        operator.spatial_rank != len(observed_rows)
        or len(operator.channel_ids) != len(observed_rows)
        or len(observed_rows) + len(blind_rows) != dimension
    ):
        issues.append("INCOMPLETE_OBSERVER_DECOMPOSITION")
    if _finite_matrix(observed_rows, dimension) and not _orthonormal(observed_rows):
        issues.append("NONORTHONORMAL_OBSERVER_ROWS")
    if _finite_matrix(blind_rows, dimension) and not _orthonormal(blind_rows):
        issues.append("NONORTHONORMAL_BLIND_BASIS")
    if _finite_matrix(observed_rows, dimension) and _finite_matrix(
        blind_rows, dimension
    ) and any(
        abs(_dot(observed, blind)) > ORTHONORMAL_TOLERANCE
        for observed in observed_rows
        for blind in blind_rows
    ):
        issues.append("BLIND_BASIS_NOT_IN_OBSERVER_KERNEL")
    if issues:
        return _result(
            contract,
            contract_digest,
            CollapseStatus.ABSTAIN_INVALID_OPERATOR,
            issues,
            surface=surface,
            artifact=artifact,
        )

    denominator = sum(
        value * value for row in task_projection for value in row
    )
    if denominator <= ORTHONORMAL_TOLERANCE:
        return _result(
            contract,
            contract_digest,
            CollapseStatus.ABSTAIN_ZERO_TASK_ENERGY,
            ["ZERO_TASK_PROJECTION_ENERGY"],
            surface=surface,
            artifact=artifact,
        )
    numerator = sum(
        _dot(task_row, blind_row) ** 2
        for task_row in task_projection
        for blind_row in blind_rows
    )
    value = task_blind_subspace_energy_ratio(task_projection, blind_rows)
    return _result(
        contract,
        contract_digest,
        CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL,
        [],
        surface=surface,
        artifact=artifact,
        value=value,
        numerator=numerator,
        denominator=denominator,
    )


def compute_distinguishability_collapse(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    artifact: ObservationArtifact,
) -> DistinguishabilityCollapseResult:
    """Compute the B0.4 development sentinel or abstain without a value."""

    root = repo_root.resolve()
    contract = load_distinguishability_collapse_contract(root)
    contract_digest = file_sha256(root / COLLAPSE_RELATIVE_PATH)
    surface_report = validate_development_surface(surface, repo_root=root)
    if not surface_report.valid:
        return _result(
            contract,
            contract_digest,
            CollapseStatus.ABSTAIN_INVALID_SURFACE,
            [f"SURFACE_{issue.code}" for issue in surface_report.issues],
            surface=surface if isinstance(surface, DevelopmentSurface) else None,
            artifact=artifact if isinstance(artifact, ObservationArtifact) else None,
        )
    return _compute_distinguishability_collapse_validated(
        contract,
        contract_digest,
        surface=surface,
        artifact=artifact,
    )


def _result(
    contract: DistinguishabilityCollapseContract,
    contract_digest: str,
    status: CollapseStatus,
    issues: list[str],
    *,
    surface: DevelopmentSurface | None,
    artifact: ObservationArtifact | None,
    value: float | None = None,
    numerator: float | None = None,
    denominator: float | None = None,
) -> DistinguishabilityCollapseResult:
    return DistinguishabilityCollapseResult(
        schema_version="b0.distinguishability_collapse_result.v0.1",
        metric_id=contract.metric_id,
        estimator_id=contract.estimator_id,
        status=status,
        value=value,
        lost_task_sensitivity_energy=numerator,
        total_task_sensitivity_energy=denominator,
        observer_rank=None if artifact is None else artifact.operator.spatial_rank,
        blind_subspace_dimension=(
            None if artifact is None else len(artifact.operator.blind_set_basis)
        ),
        source_seed=None if surface is None else surface.receipt.seed,
        source_generation_payload_sha256=(
            None if surface is None else surface.receipt.payload_sha256
        ),
        observer_artifact_id=None if artifact is None else artifact.artifact_id,
        observer_artifact_sha256=(
            None if artifact is None else artifact.payload_sha256
        ),
        metric_contract_sha256=contract_digest,
        issues=tuple(sorted(set(issues))),
        raw_payloads_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
