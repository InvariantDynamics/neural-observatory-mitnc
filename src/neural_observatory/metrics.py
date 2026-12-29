"""B0.3 adapter for externally validated formal metric reports."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import math
from pathlib import Path
from typing import Any, Protocol

from .execution import EXECUTION_RELATIVE_PATH, load_development_execution_contract
from .protocols import ProtocolIssue, ProtocolValidationReport, file_sha256
from .synthetic import GenerationReceipt, validate_generation_receipt


ADAPTER_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "metric-provider-adapter-v0.1.schema.json"
)
ADAPTER_RELATIVE_PATH = Path("protocols/b0/metric-provider-adapter-v0.1.json")
EXPECTED_ADAPTER_CANONICAL_SHA256 = (
    "02e3c564c2ddcc652f6e5c3e135f41780b91c610e12ed4bef00cb4e526e2cd0c"
)
FORMAL_METRIC_IDS = ("PSE_v1", "PS_v1", "SO_v1", "LGD_v1", "LGDisc_v1")
SORTED_FORMAL_METRIC_IDS = tuple(sorted(FORMAL_METRIC_IDS))
BCI_METRIC_IDS = (
    "projection_shadow_fidelity",
    "local_geodesic_distortion",
    "distinguishability_collapse_rate",
)


class AdapterStatus(str, Enum):
    PARTIAL_WITH_REQUIRED_ABSTENTION = "PARTIAL_WITH_REQUIRED_ABSTENTION"
    ABSTAIN_PROVIDER_INVALID = "ABSTAIN_PROVIDER_INVALID"


class DiagnosticStatus(str, Enum):
    ADAPTED_PROVIDER_METRIC = "ADAPTED_PROVIDER_METRIC"
    ABSTAIN_NO_CANONICAL_PROVIDER_MAPPING = (
        "ABSTAIN_NO_CANONICAL_PROVIDER_MAPPING"
    )
    ABSTAIN_PROVIDER_INVALID = "ABSTAIN_PROVIDER_INVALID"


@dataclass(frozen=True, slots=True)
class ProviderIdentity:
    owner_repository: str
    reference_revision: str
    implementation_path: str
    implementation_sha256: str
    protocol_path: str
    protocol_file_sha256: str
    protocol_canonical_sha256: str
    protocol_id: str
    metric_schema_version: str
    metric_ids: tuple[str, ...]

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "ProviderIdentity":
        return cls(
            owner_repository=str(value["owner_repository"]),
            reference_revision=str(value["reference_revision"]),
            implementation_path=str(value["implementation_path"]),
            implementation_sha256=str(value["implementation_sha256"]),
            protocol_path=str(value["protocol_path"]),
            protocol_file_sha256=str(value["protocol_file_sha256"]),
            protocol_canonical_sha256=str(value["protocol_canonical_sha256"]),
            protocol_id=str(value["protocol_id"]),
            metric_schema_version=str(value["metric_schema_version"]),
            metric_ids=tuple(value["metric_ids"]),
        )

    def as_mapping(self) -> dict[str, Any]:
        return {
            "owner_repository": self.owner_repository,
            "reference_revision": self.reference_revision,
            "implementation_path": self.implementation_path,
            "implementation_sha256": self.implementation_sha256,
            "protocol_path": self.protocol_path,
            "protocol_file_sha256": self.protocol_file_sha256,
            "protocol_canonical_sha256": self.protocol_canonical_sha256,
            "protocol_id": self.protocol_id,
            "metric_schema_version": self.metric_schema_version,
            "metric_ids": list(self.metric_ids),
        }


@dataclass(frozen=True, slots=True)
class MetricMapping:
    bci_metric_id: str
    status: DiagnosticStatus
    provider_metric_id: str | None
    direction: str
    unit: str


@dataclass(frozen=True, slots=True)
class MetricAdapterContract:
    adapter_id: str
    provider: ProviderIdentity
    mappings: tuple[MetricMapping, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class MetricReportBinding:
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    formal_report_sha256: str


@dataclass(frozen=True, slots=True)
class AdaptedDiagnostic:
    bci_metric_id: str
    status: DiagnosticStatus
    provider_metric_id: str | None
    value: float | None
    direction: str
    unit: str
    reason: str | None

    def as_mapping(self) -> dict[str, Any]:
        return {
            "bci_metric_id": self.bci_metric_id,
            "status": self.status.value,
            "provider_metric_id": self.provider_metric_id,
            "value": self.value,
            "direction": self.direction,
            "unit": self.unit,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class MetricAdapterResult:
    schema_version: str
    adapter_id: str
    adapter_contract_sha256: str
    status: AdapterStatus
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    formal_report_sha256: str
    expected_provider: ProviderIdentity
    observed_provider: ProviderIdentity | None
    provider_conformant: bool
    diagnostics: tuple[AdaptedDiagnostic, ...]
    issues: tuple[str, ...]
    raw_payloads_embedded: bool
    evidence_class: str
    scientific_claim_authority: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "adapter_id": self.adapter_id,
            "adapter_contract_sha256": self.adapter_contract_sha256,
            "status": self.status.value,
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "observer_artifact_id": self.observer_artifact_id,
            "formal_report_sha256": self.formal_report_sha256,
            "expected_provider": self.expected_provider.as_mapping(),
            "observed_provider": (
                None
                if self.observed_provider is None
                else self.observed_provider.as_mapping()
            ),
            "provider_conformant": self.provider_conformant,
            "diagnostics": [item.as_mapping() for item in self.diagnostics],
            "issues": list(self.issues),
            "raw_payloads_embedded": self.raw_payloads_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


class FormalMetricProvider(Protocol):
    @property
    def identity(self) -> ProviderIdentity: ...

    def validate_formal_report(
        self, report: Mapping[str, Any]
    ) -> Mapping[str, Any]: ...


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(
        value,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def validate_metric_adapter_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="METRIC_ADAPTER_CONTRACT_TYPE",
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
                code="METRIC_ADAPTER_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_ADAPTER_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="METRIC_ADAPTER_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.3 provider adapter contract; "
                    f"expected={EXPECTED_ADAPTER_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            load_development_execution_contract(root)
            expected_binding = value["bindings"][
                "development_execution_contract"
            ]
            actual_binding = file_sha256(root / EXECUTION_RELATIVE_PATH)
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="METRIC_ADAPTER_EXECUTION_BINDING",
                    path="$.bindings.development_execution_contract",
                    message=f"cannot validate B0.2 binding: {exc}",
                )
            )
        else:
            if not isinstance(expected_binding, Mapping):
                issues.append(
                    ProtocolIssue(
                        code="METRIC_ADAPTER_EXECUTION_BINDING",
                        path="$.bindings.development_execution_contract",
                        message="must be an artifact binding object",
                    )
                )
            elif (
                expected_binding.get("path")
                != EXECUTION_RELATIVE_PATH.as_posix()
                or expected_binding.get("sha256") != actual_binding
            ):
                issues.append(
                    ProtocolIssue(
                        code="METRIC_ADAPTER_EXECUTION_BINDING",
                        path="$.bindings.development_execution_contract",
                        message="must bind the exact live B0.2 execution contract",
                    )
                )
    return ProtocolValidationReport(tuple(issues))


def load_metric_adapter_contract(repo_root: Path) -> MetricAdapterContract:
    path = repo_root.resolve() / ADAPTER_RELATIVE_PATH
    value = json.loads(path.read_text(encoding="utf-8"))
    report = validate_metric_adapter_contract(value, repo_root=repo_root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.3 metric adapter contract: {rendered}")
    mappings = tuple(
        MetricMapping(
            bci_metric_id=metric_id,
            status=DiagnosticStatus(mapping["status"]),
            provider_metric_id=mapping["provider_metric_id"],
            direction=mapping["direction"],
            unit=mapping["unit"],
        )
        for metric_id, mapping in value["bci_metric_mappings"].items()
    )
    return MetricAdapterContract(
        adapter_id=value["adapter_id"],
        provider=ProviderIdentity.from_mapping(value["provider"]),
        mappings=mappings,
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _valid_sha256(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _provider_validation_issues(value: Any) -> tuple[str, ...]:
    expected = {
        "schema_version": "sno.formal_metrics_validation.v1",
        "evidence_class": "FORMAL_METRIC_IMPLEMENTATION_VALIDATION",
        "claim_classification": "formal_metric_validation_not_sno_validity",
        "valid": True,
        "errors": [],
        "metric_ids": list(SORTED_FORMAL_METRIC_IDS),
        "protocol_valid": True,
        "scientific_claim_ready": False,
    }
    if not isinstance(value, Mapping):
        return ("PROVIDER_VALIDATION_NOT_OBJECT",)
    issues: list[str] = []
    if set(value) != set(expected):
        issues.append("PROVIDER_VALIDATION_FIELDS_MISMATCH")
    for field, expected_value in expected.items():
        if value.get(field) != expected_value:
            issues.append(f"PROVIDER_VALIDATION_{field.upper()}_INVALID")
    return tuple(sorted(set(issues)))


def _formal_report_issues(
    report: Any, contract: MetricAdapterContract
) -> tuple[str, ...]:
    if not isinstance(report, Mapping):
        return ("FORMAL_REPORT_NOT_OBJECT",)
    expected_fields = {
        "schema_version",
        "metric_namespace",
        "protocol_id",
        "protocol_sha256",
        "evidence_class",
        "claim_classification",
        "scientific_claim_ready",
        "raw_payloads_embedded",
        "calculation_inputs_embedded",
        "calculation_input_sha256",
        "observer_frame",
        "calculation_inputs",
        "measurement_contract",
        "metrics",
        "limitations",
    }
    expected_headers = {
        "schema_version": contract.provider.metric_schema_version,
        "metric_namespace": "formal_sno_metrics_v1",
        "protocol_id": contract.provider.protocol_id,
        "protocol_sha256": contract.provider.protocol_canonical_sha256,
        "evidence_class": "FORMAL_METRIC_IMPLEMENTATION_CONTRACT",
        "claim_classification": "formal_metric_implementation_not_sno_validity",
        "scientific_claim_ready": False,
        "raw_payloads_embedded": False,
        "calculation_inputs_embedded": True,
    }
    issues: list[str] = []
    if set(report) != expected_fields:
        issues.append("FORMAL_REPORT_FIELDS_MISMATCH")
    for field, expected in expected_headers.items():
        if report.get(field) != expected:
            issues.append(f"FORMAL_REPORT_{field.upper()}_INVALID")
    observer_frame = report.get("observer_frame")
    calculation_inputs = report.get("calculation_inputs")
    calculation_input_sha256 = report.get("calculation_input_sha256")
    if not isinstance(observer_frame, Mapping):
        issues.append("FORMAL_REPORT_OBSERVER_FRAME_INVALID")
    if not isinstance(calculation_inputs, Mapping):
        issues.append("FORMAL_REPORT_CALCULATION_INPUTS_INVALID")
    if not _valid_sha256(calculation_input_sha256):
        issues.append("FORMAL_REPORT_CALCULATION_INPUT_SHA256_INVALID")
    if isinstance(observer_frame, Mapping) and isinstance(
        calculation_inputs, Mapping
    ):
        try:
            expected_input_sha256 = canonical_json_sha256(
                {
                    "observer_frame": observer_frame,
                    "calculation_inputs": calculation_inputs,
                }
            )
        except (TypeError, ValueError):
            issues.append("FORMAL_REPORT_CALCULATION_INPUT_ENCODING_INVALID")
        else:
            if calculation_input_sha256 != expected_input_sha256:
                issues.append("FORMAL_REPORT_CALCULATION_INPUT_BINDING_INVALID")
    if not isinstance(report.get("measurement_contract"), Mapping):
        issues.append("FORMAL_REPORT_MEASUREMENT_CONTRACT_INVALID")
    limitations = report.get("limitations")
    if not isinstance(limitations, list) or not all(
        isinstance(item, str) and item for item in limitations
    ):
        issues.append("FORMAL_REPORT_LIMITATIONS_INVALID")
    metrics = report.get("metrics")
    if not isinstance(metrics, Mapping) or set(metrics) != set(FORMAL_METRIC_IDS):
        return tuple(sorted({*issues, "FORMAL_REPORT_METRIC_COVERAGE_INVALID"}))
    metadata = {
        "PSE_v1": (
            "lower_is_better",
            "dimensionless_mean_relative_distance_error",
            False,
        ),
        "PS_v1": (
            "higher_is_better",
            "dimensionless_bounded_preservation_score",
            True,
        ),
        "SO_v1": (
            "higher_is_better",
            "dimensionless_multiplicative_observability_score",
            True,
        ),
        "LGD_v1": (
            "lower_is_better",
            "dimensionless_mean_relative_local_geodesic_error",
            False,
        ),
        "LGDisc_v1": (
            "lower_is_better",
            "dimensionless_directional_variance",
            True,
        ),
    }
    values: dict[str, float] = {}
    for metric_id, (direction, unit, bounded) in metadata.items():
        metric = metrics[metric_id]
        if not isinstance(metric, Mapping):
            issues.append(f"FORMAL_REPORT_{metric_id}_INVALID")
            continue
        value = metric.get("value")
        try:
            numeric_value = float(value)
        except (OverflowError, TypeError, ValueError):
            numeric_value = math.nan
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(numeric_value)
            or numeric_value < 0.0
            or (bounded and numeric_value > 1.0)
        ):
            issues.append(f"FORMAL_REPORT_{metric_id}_VALUE_INVALID")
            continue
        values[metric_id] = numeric_value
        if metric.get("direction") != direction:
            issues.append(f"FORMAL_REPORT_{metric_id}_DIRECTION_INVALID")
        if metric.get("unit") != unit:
            issues.append(f"FORMAL_REPORT_{metric_id}_UNIT_INVALID")
    if {"PSE_v1", "PS_v1"} <= set(values):
        expected_ps = 1.0 - min(1.0, max(0.0, values["PSE_v1"]))
        if abs(values["PS_v1"] - expected_ps) > 1e-9:
            issues.append("FORMAL_REPORT_PS_V1_TRANSFORM_INVALID")
    return tuple(sorted(set(issues)))


def _abstained_diagnostics(
    contract: MetricAdapterContract, *, reason: str
) -> tuple[AdaptedDiagnostic, ...]:
    return tuple(
        AdaptedDiagnostic(
            bci_metric_id=mapping.bci_metric_id,
            status=DiagnosticStatus.ABSTAIN_PROVIDER_INVALID,
            provider_metric_id=mapping.provider_metric_id,
            value=None,
            direction=mapping.direction,
            unit=mapping.unit,
            reason=reason,
        )
        for mapping in contract.mappings
    )


def adapt_validated_formal_metrics(
    repo_root: Path,
    *,
    source_receipt: GenerationReceipt,
    report_binding: MetricReportBinding,
    provider: FormalMetricProvider,
    formal_report: Mapping[str, Any],
) -> MetricAdapterResult:
    """Adapt aggregate provider values or abstain without executing the provider."""

    root = repo_root.resolve()
    contract = load_metric_adapter_contract(root)
    issues: list[str] = []
    receipt_report = validate_generation_receipt(source_receipt, repo_root=root)
    issues.extend(f"SOURCE_RECEIPT_{issue.code}" for issue in receipt_report.issues)
    try:
        report_sha256 = canonical_json_sha256(formal_report)
    except (TypeError, ValueError):
        report_sha256 = ""
        issues.append("FORMAL_REPORT_CANONICAL_ENCODING_INVALID")
    provider_identity: ProviderIdentity | None = None
    try:
        observed_identity = provider.identity
    except Exception as exc:  # provider boundary must fail closed
        issues.append(f"PROVIDER_IDENTITY_EXCEPTION_{type(exc).__name__}")
    else:
        if not isinstance(observed_identity, ProviderIdentity):
            issues.append("PROVIDER_IDENTITY_TYPE_INVALID")
        else:
            provider_identity = observed_identity
            if observed_identity != contract.provider:
                issues.append("PROVIDER_IDENTITY_MISMATCH")
    if (
        report_binding.source_seed != source_receipt.seed
        or report_binding.source_generation_payload_sha256
        != source_receipt.payload_sha256
        or not report_binding.observer_artifact_id
        or report_binding.formal_report_sha256 != report_sha256
        or not _valid_sha256(report_binding.formal_report_sha256)
    ):
        issues.append("FORMAL_REPORT_BINDING_INVALID")
    issues.extend(_formal_report_issues(formal_report, contract))
    if not issues:
        try:
            validation = provider.validate_formal_report(formal_report)
        except Exception as exc:  # provider boundary must fail closed
            issues.append(f"PROVIDER_VALIDATION_EXCEPTION_{type(exc).__name__}")
        else:
            issues.extend(_provider_validation_issues(validation))

    adapter_digest = file_sha256(root / ADAPTER_RELATIVE_PATH)
    if issues:
        reason = ";".join(sorted(set(issues)))
        return MetricAdapterResult(
            schema_version="b0.metric_adapter_result.v0.1",
            adapter_id=contract.adapter_id,
            adapter_contract_sha256=adapter_digest,
            status=AdapterStatus.ABSTAIN_PROVIDER_INVALID,
            source_seed=source_receipt.seed,
            source_generation_payload_sha256=source_receipt.payload_sha256,
            observer_artifact_id=report_binding.observer_artifact_id,
            formal_report_sha256=report_sha256,
            expected_provider=contract.provider,
            observed_provider=provider_identity,
            provider_conformant=False,
            diagnostics=_abstained_diagnostics(contract, reason=reason),
            issues=tuple(sorted(set(issues))),
            raw_payloads_embedded=False,
            evidence_class=contract.evidence_class,
            scientific_claim_authority=contract.scientific_claim_authority,
        )

    metrics = formal_report["metrics"]
    diagnostics: list[AdaptedDiagnostic] = []
    for mapping in contract.mappings:
        if mapping.provider_metric_id is None:
            diagnostics.append(
                AdaptedDiagnostic(
                    bci_metric_id=mapping.bci_metric_id,
                    status=mapping.status,
                    provider_metric_id=None,
                    value=None,
                    direction=mapping.direction,
                    unit=mapping.unit,
                    reason="NO_CANONICAL_PROVIDER_MAPPING",
                )
            )
            continue
        diagnostics.append(
            AdaptedDiagnostic(
                bci_metric_id=mapping.bci_metric_id,
                status=mapping.status,
                provider_metric_id=mapping.provider_metric_id,
                value=float(metrics[mapping.provider_metric_id]["value"]),
                direction=mapping.direction,
                unit=mapping.unit,
                reason=None,
            )
        )
    return MetricAdapterResult(
        schema_version="b0.metric_adapter_result.v0.1",
        adapter_id=contract.adapter_id,
        adapter_contract_sha256=adapter_digest,
        status=AdapterStatus.PARTIAL_WITH_REQUIRED_ABSTENTION,
        source_seed=source_receipt.seed,
        source_generation_payload_sha256=source_receipt.payload_sha256,
        observer_artifact_id=report_binding.observer_artifact_id,
        formal_report_sha256=report_sha256,
        expected_provider=contract.provider,
        observed_provider=provider_identity,
        provider_conformant=True,
        diagnostics=tuple(diagnostics),
        issues=("DISTINGUISHABILITY_COLLAPSE_RATE_UNMAPPED",),
        raw_payloads_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
