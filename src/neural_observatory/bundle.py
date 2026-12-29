"""B0.9 single-artifact measurement-bundle composition sentinel."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
import json
import math
from pathlib import Path
from typing import Any, TypeVar

from .baselines import (
    BASELINE_RELATIVE_PATH,
    BaselineMeasurement,
    BaselineStatus,
    load_development_baseline_contract,
)
from .distinguishability import (
    COLLAPSE_RELATIVE_PATH,
    CollapseStatus,
    load_distinguishability_collapse_contract,
)
from .harness import (
    HARNESS_RELATIVE_PATH,
    DecoderLossSentinel,
    DevelopmentHarnessSentinel,
    HarnessStatus,
    load_development_harness_contract,
    run_development_harness_sentinel,
)
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    AdapterStatus,
    DiagnosticStatus,
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .pilot import (
    PILOT_RELATIVE_PATH,
    load_development_pilot_preregistration,
)
from .protocols import ProtocolIssue, ProtocolValidationReport, file_sha256
from .provider_bridge import (
    BRIDGE_RELATIVE_PATH,
    ProviderBridgeResult,
    ProviderBridgeStatus,
    load_development_provider_bridge_contract,
    run_development_provider_bridge_sentinel,
)
from .synthetic import DevelopmentSurface, validate_development_surface


BUNDLE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-measurement-bundle-v0.1.schema.json"
)
BUNDLE_RELATIVE_PATH = Path(
    "protocols/b0/development-measurement-bundle-v0.1.json"
)
EXPECTED_BUNDLE_CANONICAL_SHA256 = (
    "a0910582ff3490d18344d6ec2095a886bd097ea4dbdbc430167f71a1466ea824"
)


class BundleStatus(str, Enum):
    COMPOSED_BUNDLE_CONFORMANCE_SENTINEL = (
        "COMPOSED_BUNDLE_CONFORMANCE_SENTINEL"
    )
    ABSTAIN_COMPONENT_INVALID = "ABSTAIN_COMPONENT_INVALID"


class BundleAuthorizationError(ValueError):
    """Raised when a B0.9 request exceeds the single-artifact authority."""


@dataclass(frozen=True, slots=True)
class BundleFeatureDefinition:
    feature_id: str
    category: str
    source: str
    required_status: str
    direction: str
    unit: str


@dataclass(frozen=True, slots=True)
class BundleMeasureDefinition:
    measure_id: str
    source: str
    required_status: str
    direction: str
    unit: str


@dataclass(frozen=True, slots=True)
class DevelopmentMeasurementBundleContract:
    contract_id: str
    seed: int
    surface_steps: int
    artifact_kind: str
    artifact_level: float
    decoder_families: tuple[str, ...]
    record_count: int
    feature_order: tuple[str, ...]
    feature_definitions: tuple[BundleFeatureDefinition, ...]
    outcome: BundleMeasureDefinition
    target_shift_control: BundleMeasureDefinition
    randomized_observer_control: BundleMeasureDefinition
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class BundleFeature:
    feature_id: str
    category: str
    source: str
    source_status: str
    value: float
    direction: str
    unit: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "feature_id": self.feature_id,
            "category": self.category,
            "source": self.source,
            "source_status": self.source_status,
            "value": self.value,
            "direction": self.direction,
            "unit": self.unit,
        }


@dataclass(frozen=True, slots=True)
class BundleMeasure:
    measure_id: str
    source: str
    source_status: str
    value: float
    direction: str
    unit: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "measure_id": self.measure_id,
            "source": self.source,
            "source_status": self.source_status,
            "value": self.value,
            "direction": self.direction,
            "unit": self.unit,
        }


@dataclass(frozen=True, slots=True)
class MeasurementBundleRecord:
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_payload_sha256: str
    decoder_family: str
    features: tuple[BundleFeature, ...]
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
            "decoder_family": self.decoder_family,
            "features": [feature.as_mapping() for feature in self.features],
            "outcome": self.outcome.as_mapping(),
            "target_shift_control": self.target_shift_control.as_mapping(),
            "randomized_observer_control": (
                self.randomized_observer_control.as_mapping()
            ),
        }


@dataclass(frozen=True, slots=True)
class DevelopmentMeasurementBundleResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: BundleStatus
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_payload_sha256: str | None
    harness_result_sha256: str
    provider_bridge_result_sha256: str
    bundle_content_sha256: str
    records: tuple[MeasurementBundleRecord, ...]
    issues: tuple[str, ...]
    raw_observations_embedded: bool
    latent_states_embedded: bool
    task_targets_embedded: bool
    predictions_embedded: bool
    model_parameters_embedded: bool
    formal_report_embedded: bool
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
            "training_block_payload_sha256": (
                self.training_block_payload_sha256
            ),
            "harness_result_sha256": self.harness_result_sha256,
            "provider_bridge_result_sha256": (
                self.provider_bridge_result_sha256
            ),
            "bundle_content_sha256": self.bundle_content_sha256,
            "record_count": len(self.records),
            "records": [record.as_mapping() for record in self.records],
            "issues": list(self.issues),
            "raw_observations_embedded": self.raw_observations_embedded,
            "latent_states_embedded": self.latent_states_embedded,
            "task_targets_embedded": self.task_targets_embedded,
            "predictions_embedded": self.predictions_embedded,
            "model_parameters_embedded": self.model_parameters_embedded,
            "formal_report_embedded": self.formal_report_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


def validate_development_measurement_bundle_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="BUNDLE_CONTRACT_TYPE",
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
                code="BUNDLE_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_BUNDLE_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="BUNDLE_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.9 bundle contract; "
                    f"expected={EXPECTED_BUNDLE_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            load_distinguishability_collapse_contract(root)
            load_development_baseline_contract(root)
            load_development_pilot_preregistration(root)
            load_development_harness_contract(root)
            load_development_provider_bridge_contract(root)
            bindings = value["bindings"]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="BUNDLE_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "distinguishability_collapse_contract": COLLAPSE_RELATIVE_PATH,
                "measurement_baseline_contract": BASELINE_RELATIVE_PATH,
                "pilot_preregistration": PILOT_RELATIVE_PATH,
                "harness_conformance_contract": HARNESS_RELATIVE_PATH,
                "provider_bridge_contract": BRIDGE_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="BUNDLE_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the five frozen bindings",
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
                                code="BUNDLE_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
    return ProtocolValidationReport(tuple(issues))


def _measure_definition(value: Mapping[str, Any]) -> BundleMeasureDefinition:
    return BundleMeasureDefinition(
        measure_id=str(value["id"]),
        source=str(value["source"]),
        required_status=str(value["required_status"]),
        direction=str(value["direction"]),
        unit=str(value["unit"]),
    )


def load_development_measurement_bundle_contract(
    repo_root: Path,
) -> DevelopmentMeasurementBundleContract:
    root = repo_root.resolve()
    value = json.loads((root / BUNDLE_RELATIVE_PATH).read_text(encoding="utf-8"))
    report = validate_development_measurement_bundle_contract(
        value, repo_root=root
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.9 measurement bundle contract: {rendered}")
    scope = value["sentinel_scope"]
    feature_contract = value["feature_contract"]
    definitions: list[BundleFeatureDefinition] = []
    for category, section in (
        ("baseline", feature_contract["baseline_features"]),
        ("structural", feature_contract["structural_features"]),
    ):
        for feature_id, definition in section.items():
            definitions.append(
                BundleFeatureDefinition(
                    feature_id=feature_id,
                    category=category,
                    source=definition["source"],
                    required_status=definition["required_status"],
                    direction=definition["direction"],
                    unit=definition["unit"],
                )
            )
    by_id = {definition.feature_id: definition for definition in definitions}
    ordered = tuple(by_id[item] for item in feature_contract["feature_order"])
    measures = value["outcome_and_controls"]
    return DevelopmentMeasurementBundleContract(
        contract_id=value["contract_id"],
        seed=scope["seed"],
        surface_steps=scope["surface_steps"],
        artifact_kind=scope["artifact_kind"],
        artifact_level=scope["artifact_level"],
        decoder_families=tuple(scope["decoder_families"]),
        record_count=scope["record_count"],
        feature_order=tuple(feature_contract["feature_order"]),
        feature_definitions=ordered,
        outcome=_measure_definition(measures["outcome"]),
        target_shift_control=_measure_definition(
            measures["target_shift_control"]
        ),
        randomized_observer_control=_measure_definition(
            measures["randomized_observer_control"]
        ),
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


T = TypeVar("T")


def _unique_by(
    values: Sequence[T],
    key_name: str,
    key: Any,
    issues: list[str],
) -> dict[str, T]:
    indexed: dict[str, T] = {}
    for value in values:
        identifier = key(value)
        if not isinstance(identifier, str) or not identifier:
            issues.append(f"{key_name}_IDENTIFIER_INVALID")
            continue
        if identifier in indexed:
            issues.append(f"{key_name}_DUPLICATE")
            continue
        indexed[identifier] = value
    return indexed


def _finite_value(value: Any, issue: str, issues: list[str]) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        issues.append(issue)
        return None
    numeric = float(value)
    if not math.isfinite(numeric):
        issues.append(issue)
        return None
    return numeric


def _valid_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _bundle_measure(
    definition: BundleMeasureDefinition,
    source: DecoderLossSentinel | None,
    *,
    issue_prefix: str,
    issues: list[str],
) -> BundleMeasure | None:
    if source is None:
        issues.append(f"{issue_prefix}_MISSING")
        return None
    if source.status.value != definition.required_status:
        issues.append(f"{issue_prefix}_STATUS_INVALID")
    value = _finite_value(
        source.normalized_squared_error_loss,
        f"{issue_prefix}_VALUE_INVALID",
        issues,
    )
    if value is None or source.status.value != definition.required_status:
        return None
    return BundleMeasure(
        measure_id=definition.measure_id,
        source=definition.source,
        source_status=source.status.value,
        value=value,
        direction=definition.direction,
        unit=definition.unit,
    )


def _failure_result(
    contract: DevelopmentMeasurementBundleContract,
    *,
    repo_root: Path,
    surface: DevelopmentSurface,
    observer_artifact_id: str,
    observer_artifact_sha256: str,
    training_block_payload_sha256: str | None,
    harness_sha256: str,
    provider_sha256: str,
    issues: Sequence[str],
) -> DevelopmentMeasurementBundleResult:
    normalized_issues = tuple(sorted(set(issues)))
    content = {
        "source_seed": surface.receipt.seed,
        "source_generation_payload_sha256": surface.receipt.payload_sha256,
        "observer_artifact_id": observer_artifact_id,
        "observer_artifact_sha256": observer_artifact_sha256,
        "training_block_payload_sha256": training_block_payload_sha256,
        "harness_result_sha256": harness_sha256,
        "provider_bridge_result_sha256": provider_sha256,
        "records": [],
        "issues": normalized_issues,
    }
    return DevelopmentMeasurementBundleResult(
        schema_version="b0.development_measurement_bundle_result.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(repo_root / BUNDLE_RELATIVE_PATH),
        status=BundleStatus.ABSTAIN_COMPONENT_INVALID,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        observer_artifact_id=observer_artifact_id,
        observer_artifact_sha256=observer_artifact_sha256,
        training_block_payload_sha256=training_block_payload_sha256,
        harness_result_sha256=harness_sha256,
        provider_bridge_result_sha256=provider_sha256,
        bundle_content_sha256=canonical_json_sha256(content),
        records=(),
        issues=normalized_issues,
        raw_observations_embedded=False,
        latent_states_embedded=False,
        task_targets_embedded=False,
        predictions_embedded=False,
        model_parameters_embedded=False,
        formal_report_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )


def compose_development_measurement_bundle(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    harness_result: DevelopmentHarnessSentinel,
    provider_bridge_result: ProviderBridgeResult,
) -> DevelopmentMeasurementBundleResult:
    """Join exact B0.7 and B0.8 aggregate outputs or abstain atomically."""

    root = repo_root.resolve()
    contract = load_development_measurement_bundle_contract(root)
    harness_contract = load_development_harness_contract(root)
    bridge_contract = load_development_provider_bridge_contract(root)
    collapse_contract = load_distinguishability_collapse_contract(root)
    adapter_contract = load_metric_adapter_contract(root)
    surface_report = validate_development_surface(surface, repo_root=root)
    if not surface_report.valid:
        rendered = "; ".join(issue.render() for issue in surface_report.issues)
        raise BundleAuthorizationError(f"invalid B0.2 surface: {rendered}")
    if (
        surface.receipt.role != "development"
        or surface.receipt.seed != contract.seed
        or surface.receipt.steps != contract.surface_steps
    ):
        raise BundleAuthorizationError(
            "B0.9 permits only the exact development seed and 96-step surface"
        )
    artifacts = tuple(
        artifact
        for artifact in surface.degradations
        if artifact.kind == contract.artifact_kind
        and artifact.level == contract.artifact_level
    )
    if len(artifacts) != 1:
        raise BundleAuthorizationError(
            "exactly one frozen measurement-bundle artifact must be present"
        )
    artifact = artifacts[0]
    issues: list[str] = []
    try:
        harness_sha256 = canonical_json_sha256(harness_result.as_mapping())
    except (AttributeError, TypeError, ValueError):
        harness_sha256 = canonical_json_sha256(
            {"component": "B0.7", "canonical_encoding_valid": False}
        )
        issues.append("HARNESS_CANONICAL_ENCODING_INVALID")
    try:
        provider_sha256 = canonical_json_sha256(
            provider_bridge_result.as_mapping()
        )
    except (AttributeError, TypeError, ValueError):
        provider_sha256 = canonical_json_sha256(
            {"component": "B0.8", "canonical_encoding_valid": False}
        )
        issues.append("PROVIDER_CANONICAL_ENCODING_INVALID")
    expected_lineage = (
        surface.receipt.seed,
        surface.receipt.payload_sha256,
        artifact.artifact_id,
        artifact.payload_sha256,
    )
    harness_lineage = (
        harness_result.source_seed,
        harness_result.source_generation_payload_sha256,
        harness_result.observer_artifact_id,
        harness_result.observer_artifact_sha256,
    )
    provider_lineage = (
        provider_bridge_result.source_seed,
        provider_bridge_result.source_generation_payload_sha256,
        provider_bridge_result.observer_artifact_id,
        provider_bridge_result.observer_artifact_sha256,
    )
    if harness_lineage != expected_lineage:
        issues.append("HARNESS_LINEAGE_MISMATCH")
    if provider_lineage != expected_lineage:
        issues.append("PROVIDER_LINEAGE_MISMATCH")
    if (
        harness_result.contract_id != harness_contract.contract_id
        or harness_result.contract_sha256
        != file_sha256(root / HARNESS_RELATIVE_PATH)
    ):
        issues.append("HARNESS_CONTRACT_BINDING_MISMATCH")
    if (
        provider_bridge_result.contract_id != bridge_contract.contract_id
        or provider_bridge_result.contract_sha256
        != file_sha256(root / BRIDGE_RELATIVE_PATH)
    ):
        issues.append("PROVIDER_CONTRACT_BINDING_MISMATCH")
    if harness_result.status is not HarnessStatus.MEASURED_CONFORMANCE_SENTINEL:
        issues.append("HARNESS_STATUS_INVALID")
    if provider_bridge_result.status is not (
        ProviderBridgeStatus.MEASURED_PROVIDER_BRIDGE_CONFORMANCE
    ):
        issues.append("PROVIDER_STATUS_INVALID")
    if (
        not provider_bridge_result.provider_verified
        or not _valid_sha256(provider_bridge_result.formal_report_sha256)
        or not _valid_sha256(provider_bridge_result.provider_validation_sha256)
    ):
        issues.append("PROVIDER_VERIFICATION_INVALID")
    block = harness_result.training_block_baselines
    if (
        block.source_artifact_id != artifact.artifact_id
        or block.source_artifact_sha256 != artifact.payload_sha256
        or block.block_start != 0
        or block.block_end != 48
    ):
        issues.append("BASELINE_BLOCK_LINEAGE_MISMATCH")
    if (
        provider_bridge_result.training_block_payload_sha256
        != block.block_payload_sha256
    ):
        issues.append("TRAINING_BLOCK_BINDING_MISMATCH")
    collapse = harness_result.distinguishability
    if (
        collapse.source_seed != surface.receipt.seed
        or collapse.source_generation_payload_sha256
        != surface.receipt.payload_sha256
        or collapse.observer_artifact_id != artifact.artifact_id
        or collapse.observer_artifact_sha256 != artifact.payload_sha256
    ):
        issues.append("COLLAPSE_LINEAGE_MISMATCH")
    if collapse.status is not CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL:
        issues.append("COLLAPSE_STATUS_INVALID")
    if (
        collapse.metric_id != collapse_contract.metric_id
        or collapse.estimator_id != collapse_contract.estimator_id
        or collapse.metric_contract_sha256
        != file_sha256(root / COLLAPSE_RELATIVE_PATH)
    ):
        issues.append("COLLAPSE_CONTRACT_BINDING_MISMATCH")
    if (
        harness_result.raw_observations_embedded
        or harness_result.task_targets_embedded
        or harness_result.predictions_embedded
        or harness_result.model_parameters_embedded
    ):
        issues.append("HARNESS_PAYLOAD_POLICY_INVALID")
    if (
        provider_bridge_result.raw_observations_embedded
        or provider_bridge_result.latent_states_embedded
        or provider_bridge_result.calculation_inputs_embedded
        or provider_bridge_result.formal_report_embedded
    ):
        issues.append("PROVIDER_PAYLOAD_POLICY_INVALID")
    adapted = provider_bridge_result.adapted_result
    if adapted is None:
        issues.append("ADAPTED_RESULT_MISSING")
        diagnostics: dict[str, Any] = {}
    else:
        if (
            adapted.status is not AdapterStatus.PARTIAL_WITH_REQUIRED_ABSTENTION
            or not adapted.provider_conformant
            or adapted.adapter_id != adapter_contract.adapter_id
            or adapted.adapter_contract_sha256
            != file_sha256(root / ADAPTER_RELATIVE_PATH)
            or adapted.source_seed != surface.receipt.seed
            or adapted.source_generation_payload_sha256
            != surface.receipt.payload_sha256
            or adapted.observer_artifact_id != artifact.artifact_id
            or adapted.raw_payloads_embedded
        ):
            issues.append("ADAPTED_RESULT_INVALID")
        diagnostics = _unique_by(
            adapted.diagnostics,
            "ADAPTED_DIAGNOSTIC",
            lambda item: item.bci_metric_id,
            issues,
        )
        collapse_adapter = diagnostics.get("distinguishability_collapse_rate")
        if (
            collapse_adapter is None
            or collapse_adapter.status
            is not DiagnosticStatus.ABSTAIN_NO_CANONICAL_PROVIDER_MAPPING
            or collapse_adapter.value is not None
        ):
            issues.append("ADAPTER_COLLAPSE_ABSTENTION_INVALID")
    baseline_by_id = _unique_by(
        block.measurements,
        "BASELINE_FEATURE",
        lambda item: item.baseline_id,
        issues,
    )
    decoder_by_family = _unique_by(
        harness_result.decoder_losses,
        "DECODER_OUTCOME",
        lambda item: item.decoder_family,
        issues,
    )
    shift_by_family = _unique_by(
        harness_result.target_shift_controls,
        "TARGET_SHIFT_CONTROL",
        lambda item: item.decoder_family,
        issues,
    )
    randomized_by_family = _unique_by(
        harness_result.randomized_observer_controls,
        "RANDOMIZED_OBSERVER_CONTROL",
        lambda item: item.decoder_family,
        issues,
    )
    expected_families = set(contract.decoder_families)
    for label, values in (
        ("DECODER_OUTCOME", decoder_by_family),
        ("TARGET_SHIFT_CONTROL", shift_by_family),
        ("RANDOMIZED_OBSERVER_CONTROL", randomized_by_family),
    ):
        if set(values) != expected_families:
            issues.append(f"{label}_FAMILY_COVERAGE_INVALID")
    features: list[BundleFeature] = []
    for definition in contract.feature_definitions:
        source: BaselineMeasurement | Any | None
        if definition.category == "baseline":
            source = baseline_by_id.get(definition.feature_id)
        elif definition.feature_id == "distinguishability_collapse_rate":
            source = collapse
        else:
            source = diagnostics.get(definition.feature_id)
        if source is None:
            issues.append(f"FEATURE_{definition.feature_id}_MISSING")
            continue
        source_status = source.status.value
        if source_status != definition.required_status:
            issues.append(f"FEATURE_{definition.feature_id}_STATUS_INVALID")
        if definition.feature_id != "distinguishability_collapse_rate" and (
            source.direction != definition.direction or source.unit != definition.unit
        ):
            issues.append(f"FEATURE_{definition.feature_id}_METADATA_INVALID")
        value = _finite_value(
            source.value,
            f"FEATURE_{definition.feature_id}_VALUE_INVALID",
            issues,
        )
        if value is None or source_status != definition.required_status:
            continue
        features.append(
            BundleFeature(
                feature_id=definition.feature_id,
                category=definition.category,
                source=definition.source,
                source_status=source_status,
                value=value,
                direction=definition.direction,
                unit=definition.unit,
            )
        )
    if tuple(feature.feature_id for feature in features) != contract.feature_order:
        issues.append("FEATURE_ORDER_OR_COVERAGE_INVALID")
    records: list[MeasurementBundleRecord] = []
    if not issues:
        for family in contract.decoder_families:
            outcome = _bundle_measure(
                contract.outcome,
                decoder_by_family.get(family),
                issue_prefix=f"OUTCOME_{family}",
                issues=issues,
            )
            shift = _bundle_measure(
                contract.target_shift_control,
                shift_by_family.get(family),
                issue_prefix=f"TARGET_SHIFT_{family}",
                issues=issues,
            )
            randomized = _bundle_measure(
                contract.randomized_observer_control,
                randomized_by_family.get(family),
                issue_prefix=f"RANDOMIZED_OBSERVER_{family}",
                issues=issues,
            )
            if outcome is None or shift is None or randomized is None:
                continue
            records.append(
                MeasurementBundleRecord(
                    source_seed=surface.receipt.seed,
                    source_generation_payload_sha256=(
                        surface.receipt.payload_sha256
                    ),
                    observer_artifact_id=artifact.artifact_id,
                    observer_artifact_sha256=artifact.payload_sha256,
                    training_block_payload_sha256=block.block_payload_sha256,
                    decoder_family=family,
                    features=tuple(features),
                    outcome=outcome,
                    target_shift_control=shift,
                    randomized_observer_control=randomized,
                )
            )
    join_keys = tuple(record.join_key for record in records)
    if len(join_keys) != len(set(join_keys)):
        issues.append("BUNDLE_JOIN_KEY_DUPLICATE")
    if len(records) != contract.record_count:
        issues.append("BUNDLE_RECORD_COUNT_INVALID")
    if issues:
        return _failure_result(
            contract,
            repo_root=root,
            surface=surface,
            observer_artifact_id=artifact.artifact_id,
            observer_artifact_sha256=artifact.payload_sha256,
            training_block_payload_sha256=block.block_payload_sha256,
            harness_sha256=harness_sha256,
            provider_sha256=provider_sha256,
            issues=issues,
        )
    content = {
        "source_seed": surface.receipt.seed,
        "source_generation_payload_sha256": surface.receipt.payload_sha256,
        "observer_artifact_id": artifact.artifact_id,
        "observer_artifact_sha256": artifact.payload_sha256,
        "training_block_payload_sha256": block.block_payload_sha256,
        "harness_result_sha256": harness_sha256,
        "provider_bridge_result_sha256": provider_sha256,
        "records": [record.as_mapping() for record in records],
        "issues": [],
    }
    return DevelopmentMeasurementBundleResult(
        schema_version="b0.development_measurement_bundle_result.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / BUNDLE_RELATIVE_PATH),
        status=BundleStatus.COMPOSED_BUNDLE_CONFORMANCE_SENTINEL,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        observer_artifact_id=artifact.artifact_id,
        observer_artifact_sha256=artifact.payload_sha256,
        training_block_payload_sha256=block.block_payload_sha256,
        harness_result_sha256=harness_sha256,
        provider_bridge_result_sha256=provider_sha256,
        bundle_content_sha256=canonical_json_sha256(content),
        records=tuple(records),
        issues=(),
        raw_observations_embedded=False,
        latent_states_embedded=False,
        task_targets_embedded=False,
        predictions_embedded=False,
        model_parameters_embedded=False,
        formal_report_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )


def run_development_measurement_bundle_sentinel(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    provider_repository: Path,
) -> DevelopmentMeasurementBundleResult:
    """Execute B0.7 and B0.8 once, then compose one ephemeral B0.9 bundle."""

    root = repo_root.resolve()
    harness_result = run_development_harness_sentinel(root, surface=surface)
    provider_result = run_development_provider_bridge_sentinel(
        root,
        surface=surface,
        provider_repository=provider_repository,
    )
    return compose_development_measurement_bundle(
        root,
        surface=surface,
        harness_result=harness_result,
        provider_bridge_result=provider_result,
    )
