"""B0.10 single-seed all-degradation matrix conformance sentinel."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
import json
import math
from pathlib import Path
from typing import Any

from .baselines import (
    BASELINE_RELATIVE_PATH,
    BaselineStatus,
    load_development_baseline_contract,
)
from .bundle import (
    BUNDLE_RELATIVE_PATH,
    BundleMeasure,
    BundleMeasureDefinition,
    BundleStatus,
    load_development_measurement_bundle_contract,
    run_development_measurement_bundle_sentinel,
)
from .distinguishability import (
    COLLAPSE_RELATIVE_PATH,
    CollapseStatus,
    _compute_distinguishability_collapse_validated,
    load_distinguishability_collapse_contract,
)
from .harness import (
    HARNESS_RELATIVE_PATH,
    TRAIN_END,
    TRAIN_START,
    DecoderLossSentinel,
    _decoder_loss,
    _training_block_baselines,
    load_development_harness_contract,
)
from .metrics import (
    DiagnosticStatus,
    ProviderIdentity,
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .pilot import (
    PILOT_RELATIVE_PATH,
    load_development_pilot_preregistration,
)
from .protocols import (
    PROTOCOL_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    cached_contract_load,
    file_sha256,
    load_b0_records,
)
from .provider_bridge import (
    BRIDGE_RELATIVE_PATH,
    PinnedNeuralGeometryProvider,
    ProviderExecutionError,
    _adapt_formal_metric_output,
    _build_artifact_training_block_formal_request,
    load_development_provider_bridge_contract,
)
from .synthetic import (
    DevelopmentSurface,
    ObservationArtifact,
    validate_development_surface,
)


MATRIX_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-degradation-matrix-v0.1.schema.json"
)
MATRIX_RELATIVE_PATH = Path(
    "protocols/b0/development-degradation-matrix-v0.1.json"
)
EXPECTED_MATRIX_CANONICAL_SHA256 = (
    "c74d284afb20b1ef7244444976572c475eb1608a51edaf6a1bb0c1925508ded4"
)


class MatrixStatus(str, Enum):
    COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS = (
        "COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS"
    )
    COMPOSED_WITH_RECORD_ABSTENTIONS = "COMPOSED_WITH_RECORD_ABSTENTIONS"
    ABSTAIN_MATRIX_INVALID = "ABSTAIN_MATRIX_INVALID"


class MatrixAuthorizationError(ValueError):
    """Raised when a B0.10 request exceeds the one-seed authority."""


@dataclass(frozen=True, slots=True)
class DevelopmentDegradationMatrixContract:
    contract_id: str
    seed: int
    surface_steps: int
    artifact_manifest: tuple[tuple[str, tuple[float, ...]], ...]
    decoder_families: tuple[str, ...]
    expected_artifact_count: int
    expected_record_count: int
    expected_collapse_eligible: tuple[tuple[str, float], ...]
    expected_collapse_eligible_rows: int
    expected_collapse_abstained_rows: int
    expected_collapse_abstention_status: str
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class MatrixFeature:
    feature_id: str
    category: str
    source: str
    source_status: str
    value: float | None
    direction: str
    unit: str
    metric_eligible: bool
    exclusion_reason: str | None

    def as_mapping(self) -> dict[str, Any]:
        return {
            "feature_id": self.feature_id,
            "category": self.category,
            "source": self.source,
            "source_status": self.source_status,
            "value": self.value,
            "direction": self.direction,
            "unit": self.unit,
            "metric_eligible": self.metric_eligible,
            "exclusion_reason": self.exclusion_reason,
        }


@dataclass(frozen=True, slots=True)
class MatrixRecord:
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_payload_sha256: str
    degradation_kind: str
    degradation_level: float
    decoder_family: str
    features: tuple[MatrixFeature, ...]
    outcome: BundleMeasure
    target_shift_control: BundleMeasure
    randomized_observer_control: BundleMeasure

    @property
    def join_key(self) -> tuple[int, str, str, str]:
        return (
            self.source_seed,
            self.source_generation_payload_sha256,
            self.observer_artifact_id,
            self.decoder_family,
        )

    def as_mapping(self) -> dict[str, Any]:
        return {
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "observer_artifact_id": self.observer_artifact_id,
            "observer_artifact_sha256": self.observer_artifact_sha256,
            "training_block_payload_sha256": (
                self.training_block_payload_sha256
            ),
            "degradation_kind": self.degradation_kind,
            "degradation_level": self.degradation_level,
            "decoder_family": self.decoder_family,
            "features": [feature.as_mapping() for feature in self.features],
            "outcome": self.outcome.as_mapping(),
            "target_shift_control": self.target_shift_control.as_mapping(),
            "randomized_observer_control": (
                self.randomized_observer_control.as_mapping()
            ),
        }


@dataclass(frozen=True, slots=True)
class MatrixRecordAbstention:
    observer_artifact_id: str
    degradation_kind: str
    degradation_level: float
    decoder_family: str
    reasons: tuple[str, ...]

    def as_mapping(self) -> dict[str, Any]:
        return {
            "observer_artifact_id": self.observer_artifact_id,
            "degradation_kind": self.degradation_kind,
            "degradation_level": self.degradation_level,
            "decoder_family": self.decoder_family,
            "reasons": list(self.reasons),
        }


@dataclass(frozen=True, slots=True)
class MetricEligibilitySummary:
    feature_id: str
    eligible_row_count: int
    abstained_row_count: int
    source_status_counts: tuple[tuple[str, int], ...]

    def as_mapping(self) -> dict[str, Any]:
        return {
            "feature_id": self.feature_id,
            "eligible_row_count": self.eligible_row_count,
            "abstained_row_count": self.abstained_row_count,
            "source_status_counts": dict(self.source_status_counts),
        }


@dataclass(frozen=True, slots=True)
class ArtifactEvidenceBinding:
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_payload_sha256: str
    baseline_result_sha256: str
    collapse_result_sha256: str
    formal_report_sha256: str
    provider_validation_sha256: str
    adapter_result_sha256: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "observer_artifact_id": self.observer_artifact_id,
            "observer_artifact_sha256": self.observer_artifact_sha256,
            "training_block_payload_sha256": (
                self.training_block_payload_sha256
            ),
            "baseline_result_sha256": self.baseline_result_sha256,
            "collapse_result_sha256": self.collapse_result_sha256,
            "formal_report_sha256": self.formal_report_sha256,
            "provider_validation_sha256": self.provider_validation_sha256,
            "adapter_result_sha256": self.adapter_result_sha256,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentDegradationMatrixResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: MatrixStatus
    source_seed: int
    source_generation_payload_sha256: str
    provider_identity: ProviderIdentity
    provider_verified: bool
    artifact_bindings: tuple[ArtifactEvidenceBinding, ...]
    records: tuple[MatrixRecord, ...]
    record_abstentions: tuple[MatrixRecordAbstention, ...]
    eligibility_summaries: tuple[MetricEligibilitySummary, ...]
    b0_9_reference_sha256: str | None
    matrix_content_sha256: str
    issues: tuple[str, ...]
    raw_observations_embedded: bool
    latent_states_embedded: bool
    task_targets_embedded: bool
    predictions_embedded: bool
    model_parameters_embedded: bool
    formal_reports_embedded: bool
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
            "provider_identity": self.provider_identity.as_mapping(),
            "provider_verified": self.provider_verified,
            "artifact_count": len(self.artifact_bindings),
            "artifact_bindings": [
                binding.as_mapping() for binding in self.artifact_bindings
            ],
            "record_count": len(self.records),
            "records": [record.as_mapping() for record in self.records],
            "record_abstention_count": len(self.record_abstentions),
            "record_abstentions": [
                abstention.as_mapping() for abstention in self.record_abstentions
            ],
            "eligibility_summaries": [
                summary.as_mapping() for summary in self.eligibility_summaries
            ],
            "b0_9_reference_sha256": self.b0_9_reference_sha256,
            "matrix_content_sha256": self.matrix_content_sha256,
            "issues": list(self.issues),
            "raw_observations_embedded": self.raw_observations_embedded,
            "latent_states_embedded": self.latent_states_embedded,
            "task_targets_embedded": self.task_targets_embedded,
            "predictions_embedded": self.predictions_embedded,
            "model_parameters_embedded": self.model_parameters_embedded,
            "formal_reports_embedded": self.formal_reports_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


def validate_development_degradation_matrix_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="MATRIX_CONTRACT_TYPE",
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
                code="MATRIX_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_MATRIX_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="MATRIX_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.10 matrix contract; "
                    f"expected={EXPECTED_MATRIX_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            load_b0_records(root)
            load_distinguishability_collapse_contract(root)
            load_development_baseline_contract(root)
            load_development_pilot_preregistration(root)
            load_development_harness_contract(root)
            load_development_provider_bridge_contract(root)
            load_development_measurement_bundle_contract(root)
            bindings = value["bindings"]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="MATRIX_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "observer_surface_protocol": PROTOCOL_RELATIVE_PATH,
                "distinguishability_collapse_contract": COLLAPSE_RELATIVE_PATH,
                "measurement_baseline_contract": BASELINE_RELATIVE_PATH,
                "pilot_preregistration": PILOT_RELATIVE_PATH,
                "harness_conformance_contract": HARNESS_RELATIVE_PATH,
                "provider_bridge_contract": BRIDGE_RELATIVE_PATH,
                "measurement_bundle_contract": BUNDLE_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="MATRIX_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the seven frozen bindings",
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
                                code="MATRIX_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
            protocol, _ = load_b0_records(root)
            declared_manifest = tuple(
                (item["kind"], tuple(float(level) for level in item["levels"]))
                for item in value.get("artifact_manifest", [])
            )
            live_manifest = tuple(
                (item.kind, tuple(float(level) for level in item.levels))
                for item in protocol.degradations
            )
            if declared_manifest != live_manifest:
                issues.append(
                    ProtocolIssue(
                        code="MATRIX_MANIFEST_INVALID",
                        path="$.artifact_manifest",
                        message="must equal the exact live B0.1 degradation manifest",
                    )
                )
    return ProtocolValidationReport(tuple(issues))


def load_development_degradation_matrix_contract(
    repo_root: Path,
) -> DevelopmentDegradationMatrixContract:
    def _load(root: Path) -> DevelopmentDegradationMatrixContract:
        value = json.loads(
            (root / MATRIX_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        report = validate_development_degradation_matrix_contract(
            value, repo_root=root
        )
        if not report.valid:
            rendered = "; ".join(issue.render() for issue in report.issues)
            raise ValueError(
                f"invalid B0.10 degradation matrix contract: {rendered}"
            )
        scope = value["sentinel_scope"]
        manifest = tuple(
            (item["kind"], tuple(float(level) for level in item["levels"]))
            for item in value["artifact_manifest"]
        )
        collapse = value["expected_eligibility"][
            "distinguishability_collapse_rate"
        ]
        eligible = tuple(
            (item["kind"], float(level))
            for item in collapse["eligible_artifacts"]
            for level in item["levels"]
        )
        return DevelopmentDegradationMatrixContract(
            contract_id=value["contract_id"],
            seed=scope["seed"],
            surface_steps=scope["surface_steps"],
            artifact_manifest=manifest,
            decoder_families=tuple(scope["decoder_families"]),
            expected_artifact_count=scope["artifact_count"],
            expected_record_count=scope["expected_record_count"],
            expected_collapse_eligible=eligible,
            expected_collapse_eligible_rows=collapse["eligible_row_count"],
            expected_collapse_abstained_rows=collapse["abstained_row_count"],
            expected_collapse_abstention_status=collapse[
                "expected_abstention_status"
            ],
            execution_authority=value["authority"]["execution_authority"],
            evidence_class=value["evidence_policy"]["evidence_class"],
            scientific_claim_authority=value["evidence_policy"][
                "scientific_claim_authority"
            ],
        )

    return cached_contract_load("b0.10_matrix", repo_root, _load)


def _finite(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    numeric = float(value)
    return numeric if math.isfinite(numeric) else None


def _decoder_measure(
    definition: BundleMeasureDefinition,
    result: DecoderLossSentinel,
) -> BundleMeasure | None:
    value = _finite(result.normalized_squared_error_loss)
    if (
        result.status.value != definition.required_status
        or value is None
    ):
        return None
    return BundleMeasure(
        measure_id=definition.measure_id,
        source=definition.source,
        source_status=result.status.value,
        value=value,
        direction=definition.direction,
        unit=definition.unit,
    )


def _randomized_control(
    surface: DevelopmentSurface, artifact: ObservationArtifact
) -> ObservationArtifact:
    matches = tuple(
        item
        for item in surface.randomized_observer_controls
        if item.artifact_id == artifact.matched_randomized_control_id
    )
    if len(matches) != 1:
        raise MatrixAuthorizationError(
            "matrix artifact randomized-observer lineage is unresolved"
        )
    return matches[0]


def _eligibility_summaries(
    records: Sequence[MatrixRecord], feature_order: Sequence[str]
) -> tuple[MetricEligibilitySummary, ...]:
    summaries: list[MetricEligibilitySummary] = []
    for feature_id in feature_order:
        features = tuple(
            feature
            for record in records
            for feature in record.features
            if feature.feature_id == feature_id
        )
        counts = Counter(feature.source_status for feature in features)
        summaries.append(
            MetricEligibilitySummary(
                feature_id=feature_id,
                eligible_row_count=sum(
                    feature.metric_eligible for feature in features
                ),
                abstained_row_count=sum(
                    not feature.metric_eligible for feature in features
                ),
                source_status_counts=tuple(sorted(counts.items())),
            )
        )
    return tuple(summaries)


def _matrix_failure(
    contract: DevelopmentDegradationMatrixContract,
    *,
    repo_root: Path,
    surface: DevelopmentSurface,
    provider_identity: ProviderIdentity,
    issues: Sequence[str],
) -> DevelopmentDegradationMatrixResult:
    normalized = tuple(sorted(set(issues)))
    content = {
        "source_seed": surface.receipt.seed,
        "source_generation_payload_sha256": surface.receipt.payload_sha256,
        "records": [],
        "issues": normalized,
    }
    return DevelopmentDegradationMatrixResult(
        schema_version="b0.development_degradation_matrix_result.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(repo_root / MATRIX_RELATIVE_PATH),
        status=MatrixStatus.ABSTAIN_MATRIX_INVALID,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        provider_identity=provider_identity,
        provider_verified=False,
        artifact_bindings=(),
        records=(),
        record_abstentions=(),
        eligibility_summaries=(),
        b0_9_reference_sha256=None,
        matrix_content_sha256=canonical_json_sha256(content),
        issues=normalized,
        raw_observations_embedded=False,
        latent_states_embedded=False,
        task_targets_embedded=False,
        predictions_embedded=False,
        model_parameters_embedded=False,
        formal_reports_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )


def _comparable_matrix_record(record: MatrixRecord) -> dict[str, Any]:
    return {
        "source_seed": record.source_seed,
        "source_generation_payload_sha256": (
            record.source_generation_payload_sha256
        ),
        "observer_artifact_id": record.observer_artifact_id,
        "observer_artifact_sha256": record.observer_artifact_sha256,
        "training_block_payload_sha256": record.training_block_payload_sha256,
        "decoder_family": record.decoder_family,
        "features": [
            {
                "feature_id": feature.feature_id,
                "category": feature.category,
                "source": feature.source,
                "source_status": feature.source_status,
                "value": feature.value,
                "direction": feature.direction,
                "unit": feature.unit,
            }
            for feature in record.features
        ],
        "outcome": record.outcome.as_mapping(),
        "target_shift_control": record.target_shift_control.as_mapping(),
        "randomized_observer_control": (
            record.randomized_observer_control.as_mapping()
        ),
    }


def run_development_degradation_matrix_sentinel(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    provider_repository: Path,
) -> DevelopmentDegradationMatrixResult:
    """Run one exact 22-artifact, 44-row B0.10 matrix in memory."""

    root = repo_root.resolve()
    contract = load_development_degradation_matrix_contract(root)
    bundle_contract = load_development_measurement_bundle_contract(root)
    surface_report = validate_development_surface(surface, repo_root=root)
    if not surface_report.valid:
        rendered = "; ".join(issue.render() for issue in surface_report.issues)
        raise MatrixAuthorizationError(f"invalid B0.2 surface: {rendered}")
    if (
        surface.receipt.role != "development"
        or surface.receipt.seed != contract.seed
        or surface.receipt.steps != contract.surface_steps
    ):
        raise MatrixAuthorizationError(
            "B0.10 permits only development seed 1101 and the 96-step surface"
        )
    expected_manifest = tuple(
        (kind, level)
        for kind, levels in contract.artifact_manifest
        for level in levels
    )
    actual_manifest = tuple(
        (artifact.kind, float(artifact.level))
        for artifact in surface.degradations
    )
    provider_identity = load_metric_adapter_contract(root).provider
    if (
        actual_manifest != expected_manifest
        or len(surface.degradations) != contract.expected_artifact_count
        or len({artifact.artifact_id for artifact in surface.degradations})
        != len(surface.degradations)
    ):
        return _matrix_failure(
            contract,
            repo_root=root,
            surface=surface,
            provider_identity=provider_identity,
            issues=("ARTIFACT_MANIFEST_INVALID",),
        )
    provider = PinnedNeuralGeometryProvider(
        provider_repository, provider_identity
    )
    try:
        provider.verify()
    except ProviderExecutionError:
        return _matrix_failure(
            contract,
            repo_root=root,
            surface=surface,
            provider_identity=provider_identity,
            issues=("PROVIDER_IDENTITY_OR_REVISION_INVALID",),
        )
    targets = surface.oracle.task_target.values
    undegraded = surface.undegraded_control
    expected_collapse = set(contract.expected_collapse_eligible)
    collapse_contract = load_distinguishability_collapse_contract(root)
    collapse_contract_digest = file_sha256(root / COLLAPSE_RELATIVE_PATH)
    records: list[MatrixRecord] = []
    record_abstentions: list[MatrixRecordAbstention] = []
    bindings: list[ArtifactEvidenceBinding] = []
    systemic_issues: list[str] = []
    prepared: list[tuple[ObservationArtifact, ObservationArtifact, Any, Any, Any]] = []
    for artifact in surface.degradations:
        if artifact.matched_undegraded_control_id != undegraded.artifact_id:
            systemic_issues.append("ARTIFACT_UNDEGRADED_LINEAGE_INVALID")
            break
        randomized = _randomized_control(surface, artifact)
        baselines = _training_block_baselines(root, surface, artifact)
        collapse = _compute_distinguishability_collapse_validated(
            collapse_contract,
            collapse_contract_digest,
            surface=surface,
            artifact=artifact,
        )
        request = _build_artifact_training_block_formal_request(
            surface,
            artifact=artifact,
            train_start=TRAIN_START,
            train_end=TRAIN_END,
            namespace="b0.10",
        )
        if request.training_block_payload_sha256 != baselines.block_payload_sha256:
            systemic_issues.append("TRAINING_BLOCK_LINEAGE_INVALID")
            break
        prepared.append((artifact, randomized, baselines, collapse, request))
    batch_outputs: list[tuple[Mapping[str, Any], Mapping[str, Any]]] = []
    if not systemic_issues:
        try:
            batch_outputs = provider.build_and_validate_batch(
                [request.provider_arguments for _, _, _, _, request in prepared]
            )
        except (OSError, TypeError, ValueError, ProviderExecutionError):
            systemic_issues.append("PROVIDER_ARTIFACT_EXECUTION_INVALID")
    for (artifact, randomized, baselines, collapse, request), (
        raw_report,
        raw_validation,
    ) in zip(prepared, batch_outputs, strict=False):
        if systemic_issues:
            break
        artifact_key = (artifact.kind, float(artifact.level))
        try:
            report, validation, adapted = _adapt_formal_metric_output(
                root,
                surface=surface,
                request=request,
                provider=provider,
                formal_report=raw_report,
                validation=raw_validation,
            )
        except (OSError, TypeError, ValueError, ProviderExecutionError):
            systemic_issues.append("PROVIDER_ARTIFACT_EXECUTION_INVALID")
            break
        diagnostics = {item.bci_metric_id: item for item in adapted.diagnostics}
        if len(diagnostics) != len(adapted.diagnostics):
            systemic_issues.append("PROVIDER_DIAGNOSTIC_DUPLICATE")
            break
        provider_features: dict[str, MatrixFeature] = {}
        for definition in bundle_contract.feature_definitions:
            if definition.feature_id not in {
                "projection_shadow_fidelity",
                "local_geodesic_distortion",
            }:
                continue
            diagnostic = diagnostics.get(definition.feature_id)
            value = None if diagnostic is None else _finite(diagnostic.value)
            if (
                diagnostic is None
                or diagnostic.status
                is not DiagnosticStatus.ADAPTED_PROVIDER_METRIC
                or value is None
                or diagnostic.direction != definition.direction
                or diagnostic.unit != definition.unit
            ):
                systemic_issues.append("PROVIDER_FEATURE_INVALID")
                break
            provider_features[definition.feature_id] = MatrixFeature(
                feature_id=definition.feature_id,
                category=definition.category,
                source=definition.source,
                source_status=diagnostic.status.value,
                value=value,
                direction=definition.direction,
                unit=definition.unit,
                metric_eligible=True,
                exclusion_reason=None,
            )
        if systemic_issues:
            break
        collapse_definition = next(
            item
            for item in bundle_contract.feature_definitions
            if item.feature_id == "distinguishability_collapse_rate"
        )
        collapse_should_measure = artifact_key in expected_collapse
        if collapse_should_measure:
            collapse_value = _finite(collapse.value)
            if (
                collapse.status is not CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL
                or collapse_value is None
            ):
                systemic_issues.append("COLLAPSE_EXPECTED_MEASUREMENT_INVALID")
                break
            collapse_feature = MatrixFeature(
                feature_id=collapse_definition.feature_id,
                category=collapse_definition.category,
                source=collapse_definition.source,
                source_status=collapse.status.value,
                value=collapse_value,
                direction=collapse_definition.direction,
                unit=collapse_definition.unit,
                metric_eligible=True,
                exclusion_reason=None,
            )
        else:
            if (
                collapse.status.value
                != contract.expected_collapse_abstention_status
                or collapse.value is not None
            ):
                systemic_issues.append("COLLAPSE_EXPECTED_ABSTENTION_INVALID")
                break
            collapse_feature = MatrixFeature(
                feature_id=collapse_definition.feature_id,
                category=collapse_definition.category,
                source=collapse_definition.source,
                source_status=collapse.status.value,
                value=None,
                direction=collapse_definition.direction,
                unit=collapse_definition.unit,
                metric_eligible=False,
                exclusion_reason=(
                    ";".join(collapse.issues)
                    if collapse.issues
                    else collapse.status.value
                ),
            )
        baseline_measurements = {
            item.baseline_id: item for item in baselines.measurements
        }
        baseline_features: dict[str, MatrixFeature] = {}
        baseline_reasons: list[str] = []
        for definition in bundle_contract.feature_definitions:
            if definition.category != "baseline":
                continue
            measurement = baseline_measurements.get(definition.feature_id)
            value = None if measurement is None else _finite(measurement.value)
            if (
                measurement is None
                or measurement.status is not BaselineStatus.MEASURED
                or value is None
                or measurement.direction != definition.direction
                or measurement.unit != definition.unit
            ):
                baseline_reasons.append(
                    f"BASELINE_{definition.feature_id}_INVALID"
                )
                continue
            baseline_features[definition.feature_id] = MatrixFeature(
                feature_id=definition.feature_id,
                category=definition.category,
                source=definition.source,
                source_status=measurement.status.value,
                value=value,
                direction=definition.direction,
                unit=definition.unit,
                metric_eligible=True,
                exclusion_reason=None,
            )
        bindings.append(
            ArtifactEvidenceBinding(
                observer_artifact_id=artifact.artifact_id,
                observer_artifact_sha256=artifact.payload_sha256,
                training_block_payload_sha256=baselines.block_payload_sha256,
                baseline_result_sha256=canonical_json_sha256(
                    baselines.as_mapping()
                ),
                collapse_result_sha256=canonical_json_sha256(
                    collapse.as_mapping()
                ),
                formal_report_sha256=canonical_json_sha256(report),
                provider_validation_sha256=canonical_json_sha256(validation),
                adapter_result_sha256=canonical_json_sha256(
                    adapted.as_mapping()
                ),
            )
        )
        decoder_results = {
            family: _decoder_loss(
                family,
                artifact,
                undegraded,
                targets,
                shift_training_targets=False,
            )
            for family in contract.decoder_families
        }
        shift_results = {
            family: _decoder_loss(
                family,
                artifact,
                undegraded,
                targets,
                shift_training_targets=True,
            )
            for family in contract.decoder_families
        }
        randomized_results = {
            family: _decoder_loss(
                family,
                randomized,
                undegraded,
                targets,
                shift_training_targets=False,
            )
            for family in contract.decoder_families
        }
        features_by_id = {
            **baseline_features,
            **provider_features,
            collapse_feature.feature_id: collapse_feature,
        }
        ordered_features = tuple(
            features_by_id[item] for item in bundle_contract.feature_order
            if item in features_by_id
        )
        for family in contract.decoder_families:
            reasons = list(baseline_reasons)
            outcome = _decoder_measure(
                bundle_contract.outcome, decoder_results[family]
            )
            shift = _decoder_measure(
                bundle_contract.target_shift_control,
                shift_results[family],
            )
            randomized_measure = _decoder_measure(
                bundle_contract.randomized_observer_control,
                randomized_results[family],
            )
            if outcome is None:
                reasons.append("DECODER_OUTCOME_INVALID")
            if shift is None:
                reasons.append("TARGET_SHIFT_CONTROL_INVALID")
            if randomized_measure is None:
                reasons.append("RANDOMIZED_OBSERVER_CONTROL_INVALID")
            if len(ordered_features) != len(bundle_contract.feature_order):
                reasons.append("FEATURE_COVERAGE_INVALID")
            if reasons:
                record_abstentions.append(
                    MatrixRecordAbstention(
                        observer_artifact_id=artifact.artifact_id,
                        degradation_kind=artifact.kind,
                        degradation_level=float(artifact.level),
                        decoder_family=family,
                        reasons=tuple(sorted(set(reasons))),
                    )
                )
                continue
            assert outcome is not None
            assert shift is not None
            assert randomized_measure is not None
            records.append(
                MatrixRecord(
                    source_seed=surface.receipt.seed,
                    source_generation_payload_sha256=(
                        surface.receipt.payload_sha256
                    ),
                    observer_artifact_id=artifact.artifact_id,
                    observer_artifact_sha256=artifact.payload_sha256,
                    training_block_payload_sha256=(
                        baselines.block_payload_sha256
                    ),
                    degradation_kind=artifact.kind,
                    degradation_level=float(artifact.level),
                    decoder_family=family,
                    features=ordered_features,
                    outcome=outcome,
                    target_shift_control=shift,
                    randomized_observer_control=randomized_measure,
                )
            )
    if systemic_issues:
        return _matrix_failure(
            contract,
            repo_root=root,
            surface=surface,
            provider_identity=provider_identity,
            issues=systemic_issues,
        )
    join_keys = tuple(record.join_key for record in records)
    if len(join_keys) != len(set(join_keys)):
        return _matrix_failure(
            contract,
            repo_root=root,
            surface=surface,
            provider_identity=provider_identity,
            issues=("MATRIX_JOIN_KEY_DUPLICATE",),
        )
    summaries = _eligibility_summaries(
        records, bundle_contract.feature_order
    )
    if not record_abstentions:
        summary_by_id = {item.feature_id: item for item in summaries}
        collapse_summary = summary_by_id["distinguishability_collapse_rate"]
        if (
            len(records) != contract.expected_record_count
            or len(bindings) != contract.expected_artifact_count
            or collapse_summary.eligible_row_count
            != contract.expected_collapse_eligible_rows
            or collapse_summary.abstained_row_count
            != contract.expected_collapse_abstained_rows
        ):
            return _matrix_failure(
                contract,
                repo_root=root,
                surface=surface,
                provider_identity=provider_identity,
                issues=("EXPECTED_MATRIX_COUNTS_INVALID",),
            )
    b0_9 = run_development_measurement_bundle_sentinel(
        root,
        surface=surface,
        provider_repository=provider_repository,
    )
    if b0_9.status is not BundleStatus.COMPOSED_BUNDLE_CONFORMANCE_SENTINEL:
        return _matrix_failure(
            contract,
            repo_root=root,
            surface=surface,
            provider_identity=provider_identity,
            issues=("B0_9_REFERENCE_INVALID",),
        )
    subset = tuple(
        record
        for record in records
        if record.degradation_kind == "channel_loss"
        and record.degradation_level == 0.5
    )
    if tuple(_comparable_matrix_record(record) for record in subset) != tuple(
        record.as_mapping() for record in b0_9.records
    ):
        return _matrix_failure(
            contract,
            repo_root=root,
            surface=surface,
            provider_identity=provider_identity,
            issues=("B0_9_SUBSET_MISMATCH",),
        )
    b0_9_sha256 = canonical_json_sha256(b0_9.as_mapping())
    status = (
        MatrixStatus.COMPOSED_WITH_RECORD_ABSTENTIONS
        if record_abstentions
        else MatrixStatus.COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS
    )
    issues = (
        ("RECORD_ABSTENTIONS_PRESENT",) if record_abstentions else ()
    )
    content = {
        "source_seed": surface.receipt.seed,
        "source_generation_payload_sha256": surface.receipt.payload_sha256,
        "artifact_bindings": [item.as_mapping() for item in bindings],
        "records": [record.as_mapping() for record in records],
        "record_abstentions": [
            item.as_mapping() for item in record_abstentions
        ],
        "eligibility_summaries": [item.as_mapping() for item in summaries],
        "b0_9_reference_sha256": b0_9_sha256,
        "issues": issues,
    }
    return DevelopmentDegradationMatrixResult(
        schema_version="b0.development_degradation_matrix_result.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / MATRIX_RELATIVE_PATH),
        status=status,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        provider_identity=provider_identity,
        provider_verified=True,
        artifact_bindings=tuple(bindings),
        records=tuple(records),
        record_abstentions=tuple(record_abstentions),
        eligibility_summaries=summaries,
        b0_9_reference_sha256=b0_9_sha256,
        matrix_content_sha256=canonical_json_sha256(content),
        issues=issues,
        raw_observations_embedded=False,
        latent_states_embedded=False,
        task_targets_embedded=False,
        predictions_embedded=False,
        model_parameters_embedded=False,
        formal_reports_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
