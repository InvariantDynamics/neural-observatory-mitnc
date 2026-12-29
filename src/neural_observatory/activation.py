"""B0.18 prospective activation request and decision conformance.

Only deterministic invented fixtures are constructible. This module cannot
submit a real request, issue a decision, grant retention, or execute a pilot.
"""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path
from typing import Any

from .execution_plan import (
    PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    load_development_pilot_execution_plan,
)
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .multi_seed_runner import (
    MULTI_SEED_RUNNER_RELATIVE_PATH,
    load_development_multi_seed_runner_contract,
)
from .preflight import (
    PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH,
    PREFLIGHT_RELATIVE_PATH,
    load_development_runtime_preflight_contract,
)
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
    load_b0_records,
)
from .result_package import (
    RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
    RESULT_PACKAGE_SCHEMA_RELATIVE_PATH,
    load_development_result_package_contract,
)


ACTIVATION_CONFORMANCE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-activation-receipt-conformance-v0.1.schema.json"
)
ACTIVATION_REQUEST_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-activation-request-v0.1.schema.json"
)
ACTIVATION_DECISION_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-activation-decision-v0.1.schema.json"
)
ACTIVATION_CONFORMANCE_RELATIVE_PATH = Path(
    "protocols/b0/"
    "development-pilot-activation-receipt-conformance-v0.1.json"
)
ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/development-pilot-activation-request-v0.1.schema.json"
)
ACTIVATION_DECISION_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/development-pilot-activation-decision-v0.1.schema.json"
)
EXPECTED_ACTIVATION_CONFORMANCE_CANONICAL_SHA256 = (
    "326bf049156fa25dd18cbc1b1b6b94063ab5dbbce076191446df69a7ae7f1c28"
)

_BASE_BLOCKERS = (
    "run_bound_preflight_receipt_not_issued",
    "execution_authorization_not_granted",
    "result_retention_not_authorized",
)
_REQUEST_KEYS = {
    "schema_uri",
    "schema_version",
    "request_id",
    "request_class",
    "fixture_id",
    "request_status",
    "run_identity",
    "contract_digests",
    "provider_binding",
    "run_bound_preflight_binding",
    "execution_scope",
    "retention_request",
    "payload_policy",
    "claim_ceiling",
    "request_submittable",
    "execution_authority_requested",
    "content_sha256",
}
_DECISION_KEYS = {
    "schema_uri",
    "schema_version",
    "decision_id",
    "decision_class",
    "fixture_id",
    "decision_status",
    "request_binding",
    "run_id",
    "deciding_operator_id",
    "decided_at_utc",
    "authentication",
    "execution_grant",
    "retention_grant",
    "blocker_disposition",
    "claim_ceiling",
    "decision_persisted",
    "decision_effective",
    "content_sha256",
}
_PAYLOAD_POLICY = {
    "raw_observations_embedded": False,
    "latent_states_embedded": False,
    "task_target_samples_embedded": False,
    "predictions_embedded": False,
    "model_parameters_embedded": False,
    "formal_metric_reports_embedded": False,
}
_REQUEST_CLAIM_CEILING = {
    "scientific_claim_ready": False,
    "scientific_claim_authority": "NONE",
    "B1_support": "NOT_AUTHORIZED",
    "neuroscience_support": "NOT_AUTHORIZED",
    "BCI_support": "NOT_AUTHORIZED",
    "clinical_support": "NOT_AUTHORIZED",
    "OFS_general_support": "NOT_AUTHORIZED",
    "cross_domain_support": "NOT_AUTHORIZED",
}
_DECISION_CLAIM_CEILING = {
    "scientific_claim_ready": False,
    "scientific_claim_authority": "NONE",
    "authorization_is_scientific_evidence": False,
    "B1_support": "NOT_AUTHORIZED",
    "neuroscience_support": "NOT_AUTHORIZED",
    "BCI_support": "NOT_AUTHORIZED",
    "clinical_support": "NOT_AUTHORIZED",
    "OFS_general_support": "NOT_AUTHORIZED",
    "cross_domain_support": "NOT_AUTHORIZED",
}


class ActivationConformanceStatus(str, Enum):
    INVENTED_REQUEST_AND_DECISION_CONFORMANT_NO_AUTHORITY = (
        "INVENTED_REQUEST_AND_DECISION_CONFORMANT_NO_AUTHORITY"
    )


class ActivationAuthorizationError(ValueError):
    """Raised when B0.18 scope or fixture integrity is exceeded."""


@dataclass(frozen=True, slots=True)
class DevelopmentActivationConformanceContract:
    contract_id: str
    fixture_id: str
    request_id: str
    decision_id: str
    run_id: str
    requesting_operator_id: str
    deciding_operator_id: str
    requested_at_utc: str
    decided_at_utc: str
    valid_from_utc: str
    valid_until_utc: str
    source_revision: str
    output_root: str
    output_root_device: int
    preflight_receipt_id: str
    preflight_receipt_sha256: str
    development_seeds: tuple[int, ...]
    surface_steps: int
    nominal_record_count: int
    nominal_fold_count: int
    remaining_blockers: tuple[str, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class DevelopmentActivationConformanceResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: ActivationConformanceStatus
    fixture_id: str
    request_id: str
    request_sha256: str
    decision_id: str
    decision_sha256: str
    run_id: str
    request_class: str
    decision_class: str
    request_submittable: bool
    decision_issued: bool
    execution_authorized: bool
    retention_authorized: bool
    request_or_decision_persisted: bool
    invented_request_embedded: bool
    invented_decision_embedded: bool
    remaining_blockers: tuple[str, ...]
    development_split_consumed: bool
    reserved_splits_consumed: bool
    execution_ready: bool
    execution_command_available: bool
    evidence_class: str
    scientific_claim_authority: str
    content_sha256: str

    def _mapping(self, *, include_content_sha256: bool) -> dict[str, Any]:
        value: dict[str, Any] = {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "fixture_id": self.fixture_id,
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            "decision_id": self.decision_id,
            "decision_sha256": self.decision_sha256,
            "run_id": self.run_id,
            "request_class": self.request_class,
            "decision_class": self.decision_class,
            "request_submittable": self.request_submittable,
            "decision_issued": self.decision_issued,
            "execution_authorized": self.execution_authorized,
            "retention_authorized": self.retention_authorized,
            "request_or_decision_persisted": (
                self.request_or_decision_persisted
            ),
            "invented_request_embedded": self.invented_request_embedded,
            "invented_decision_embedded": self.invented_decision_embedded,
            "remaining_blockers": list(self.remaining_blockers),
            "development_split_consumed": self.development_split_consumed,
            "reserved_splits_consumed": self.reserved_splits_consumed,
            "execution_ready": self.execution_ready,
            "execution_command_available": self.execution_command_available,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }
        if include_content_sha256:
            value["content_sha256"] = self.content_sha256
        return value

    def as_mapping(self) -> dict[str, Any]:
        return self._mapping(include_content_sha256=True)


def _issue(
    issues: list[ProtocolIssue],
    *,
    code: str,
    path: str,
    message: str,
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _content_sha256(value: Mapping[str, Any]) -> str:
    content = dict(value)
    content.pop("content_sha256", None)
    return canonical_json_sha256(content)


def validate_development_activation_conformance_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate B0.18 without creating an activation request or decision."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_CONTRACT_TYPE",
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
            code="ACTIVATION_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_ACTIVATION_CONFORMANCE_CANONICAL_SHA256:
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.18 contract; "
                f"expected={EXPECTED_ACTIVATION_CONFORMANCE_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )
    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    expected_bindings = {
        "execution_plan_contract": PILOT_EXECUTION_PLAN_RELATIVE_PATH,
        "result_package_contract": RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
        "result_package_schema": RESULT_PACKAGE_SCHEMA_RELATIVE_PATH,
        "multi_seed_runner_contract": MULTI_SEED_RUNNER_RELATIVE_PATH,
        "runtime_preflight_contract": PREFLIGHT_RELATIVE_PATH,
        "runtime_preflight_receipt_schema": (
            PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH
        ),
        "metric_provider_adapter_contract": ADAPTER_RELATIVE_PATH,
        "activation_request_schema": ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH,
        "activation_decision_schema": ACTIVATION_DECISION_SCHEMA_RELATIVE_PATH,
    }
    bindings = value.get("bindings")
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the nine frozen bindings",
        )
    else:
        for name, relative_path in expected_bindings.items():
            expected = {
                "path": relative_path.as_posix(),
                "sha256": file_sha256(root / relative_path),
            }
            if bindings.get(name) != expected:
                _issue(
                    issues,
                    code="ACTIVATION_CONTRACT_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    try:
        plan = load_development_pilot_execution_plan(root)
        result_contract = load_development_result_package_contract(root)
        multi_seed = load_development_multi_seed_runner_contract(root)
        preflight = load_development_runtime_preflight_contract(root)
        adapter = load_metric_adapter_contract(root)
        _, split = load_b0_records(root)
        request_schema = _read_json(root / ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH)
        decision_schema = _read_json(
            root / ACTIVATION_DECISION_SCHEMA_RELATIVE_PATH
        )
        fixture = value["invented_fixture"]
        request_policy = value["request_policy"]
        decision_policy = value["decision_policy"]
        execution_scope = value["execution_scope_policy"]
        retention = value["retention_policy"]
        activation = value["activation_effect"]
        authority = value["authority"]
        output = value["output_policy"]
        evidence = value["evidence_policy"]
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate upstream contracts: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    if (
        request_schema.get("$id") != ACTIVATION_REQUEST_SCHEMA_URI
        or request_schema.get("additionalProperties") is not False
        or decision_schema.get("$id") != ACTIVATION_DECISION_SCHEMA_URI
        or decision_schema.get("additionalProperties") is not False
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_SCHEMA_INVALID",
            path="$.bindings",
            message="request and decision schemas must remain closed and exact",
        )

    if (
        tuple(execution_scope.get("development_seeds", ()))
        != plan.development_seeds
        or execution_scope.get("surface_steps") != plan.surface_steps
        or execution_scope.get("nominal_record_count")
        != plan.nominal_total_record_count
        or execution_scope.get("nominal_fold_count")
        != plan.nominal_total_fold_count
        or execution_scope.get("automatic_retry") is not False
        or execution_scope.get("reserved_split_access") is not False
        or execution_scope.get("single_use") is not True
        or execution_scope.get("execution_command_available") is not False
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_EXECUTION_SCOPE_INVALID",
            path="$.execution_scope_policy",
            message="must preserve the exact closed B0.13 topology",
        )

    if (
        fixture.get("request_class") != "INVENTED_CONFORMANCE_FIXTURE"
        or fixture.get("decision_class") != "INVENTED_CONFORMANCE_FIXTURE"
        or fixture.get("actual_request_or_decision_issued") is not False
        or fixture.get("execution_or_retention_authority_effective") is not False
        or fixture.get("fixture_persisted") is not False
        or fixture.get("source_tree_clean") is not False
        or fixture.get("source_revision") != "0" * 40
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_FIXTURE_INVALID",
            path="$.invented_fixture",
            message="fixture must be unmistakably invented and non-effective",
        )

    if (
        request_policy.get("actual_request_construction_authorized") is not False
        or request_policy.get("actual_request_validation_is_not_authorization")
        is not True
        or decision_policy.get("actual_decision_issuance_authorized") is not False
        or decision_policy.get("actual_decision_writer_status")
        != "NOT_IMPLEMENTED"
        or decision_policy.get("cryptographic_identity_assurance")
        != "NOT_PROVIDED_BY_THIS_LOCAL_RESEARCH_CONTRACT"
        or retention.get("current_actual_result_retention_authority") != "NONE"
        or retention.get("B0.15_actual_development_result_writer_authority")
        != "NONE"
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_POLICY_INVALID",
            path="$",
            message="must not construct, issue, authenticate, or retain actual authority",
        )

    if (
        tuple(activation.get("remaining_B0.13_blockers_after_B0.18", ()))
        != _BASE_BLOCKERS
        or activation.get("authorization_receipt_present") is not False
        or activation.get("actual_request_present") is not False
        or activation.get("actual_decision_present") is not False
        or activation.get("actual_retention_grant_present") is not False
        or activation.get("execution_ready") is not False
        or activation.get("execution_command_available") is not False
        or activation.get("development_split_consumed") is not False
        or activation.get("reserved_splits_consumed") is not False
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_ACTIVATION_INVALID",
            path="$.activation_effect",
            message="must leave all three active blockers unresolved",
        )

    denied = set(authority.get("denied_operations", ()))
    if (
        authority.get("execution_authority")
        != "INVENTED_ACTIVATION_REQUEST_AND_DECISION_RECEIPT_CONFORMANCE_ONLY"
        or not {
            "construct_or_submit_actual_development_pilot_activation_request",
            "issue_approve_deny_or_persist_actual_activation_decision",
            "grant_execution_or_result_retention_authority",
            "run_complete_12_seed_development_pilot",
            "consume_any_split",
        }.issubset(denied)
        or output.get("location") != "IN_MEMORY_ONLY"
        or output.get("scientific_claim_ready") is not False
        or evidence.get("evidence_class")
        != "E1_PROSPECTIVE_ACTIVATION_RECEIPT_SCHEMA_AND_INVENTED_"
        "FIXTURE_CONFORMANCE_ONLY"
        or evidence.get("scientific_claim_authority") != "NONE"
        or evidence.get("authorization_is_scientific_evidence") is not False
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_AUTHORITY_INVALID",
            path="$.authority",
            message="must preserve invented-only conformance and no claim authority",
        )

    split_consumed = any(partition.consumed for _, partition in split.partitions)
    if (
        split_consumed
        or result_contract.scientific_claim_authority != "NONE"
        or multi_seed.scientific_claim_authority != "NONE"
        or preflight.scientific_claim_authority != "NONE"
        or not adapter.provider.reference_revision
    ):
        _issue(
            issues,
            code="ACTIVATION_CONTRACT_UPSTREAM_POLICY_INVALID",
            path="$.bindings",
            message="upstream authority or split state changed",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_activation_conformance_contract(
    repo_root: Path,
) -> DevelopmentActivationConformanceContract:
    root = repo_root.resolve()
    value = _read_json(root / ACTIVATION_CONFORMANCE_RELATIVE_PATH)
    report = validate_development_activation_conformance_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.18 activation contract: {rendered}")
    fixture = value["invented_fixture"]
    scope = value["execution_scope_policy"]
    activation = value["activation_effect"]
    return DevelopmentActivationConformanceContract(
        contract_id=str(value["contract_id"]),
        fixture_id=str(fixture["fixture_id"]),
        request_id=str(fixture["request_id"]),
        decision_id=str(fixture["decision_id"]),
        run_id=str(fixture["run_id"]),
        requesting_operator_id=str(fixture["requesting_operator_id"]),
        deciding_operator_id=str(fixture["deciding_operator_id"]),
        requested_at_utc=str(fixture["requested_at_utc"]),
        decided_at_utc=str(fixture["decided_at_utc"]),
        valid_from_utc=str(fixture["valid_from_utc"]),
        valid_until_utc=str(fixture["valid_until_utc"]),
        source_revision=str(fixture["source_revision"]),
        output_root=str(fixture["output_root"]),
        output_root_device=int(fixture["output_root_device"]),
        preflight_receipt_id=str(fixture["run_bound_preflight_receipt_id"]),
        preflight_receipt_sha256=str(
            fixture["run_bound_preflight_receipt_sha256"]
        ),
        development_seeds=tuple(int(seed) for seed in scope["development_seeds"]),
        surface_steps=int(scope["surface_steps"]),
        nominal_record_count=int(scope["nominal_record_count"]),
        nominal_fold_count=int(scope["nominal_fold_count"]),
        remaining_blockers=tuple(
            activation["remaining_B0.13_blockers_after_B0.18"]
        ),
        execution_authority=str(value["authority"]["execution_authority"]),
        evidence_class=str(value["evidence_policy"]["evidence_class"]),
        scientific_claim_authority=str(
            value["evidence_policy"]["scientific_claim_authority"]
        ),
    )


def _invented_activation_request(
    root: Path,
    contract: DevelopmentActivationConformanceContract,
) -> dict[str, Any]:
    provider = load_metric_adapter_contract(root).provider
    value: dict[str, Any] = {
        "schema_uri": ACTIVATION_REQUEST_SCHEMA_URI,
        "schema_version": "0.1",
        "request_id": contract.request_id,
        "request_class": "INVENTED_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "request_status": "CONFORMANCE_ONLY_NOT_SUBMITTABLE",
        "run_identity": {
            "run_id": contract.run_id,
            "operator_id": contract.requesting_operator_id,
            "requested_at_utc": contract.requested_at_utc,
            "repository_origin": (
                "git@github.com:InvariantDynamics/neural-observatory-mitnc.git"
            ),
            "repository_branch": "main",
            "repository_commit": contract.source_revision,
            "source_tree_clean": False,
            "output_root": contract.output_root,
            "output_root_device": contract.output_root_device,
        },
        "contract_digests": {
            "execution_plan_contract": file_sha256(
                root / PILOT_EXECUTION_PLAN_RELATIVE_PATH
            ),
            "result_package_contract": file_sha256(
                root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH
            ),
            "result_package_schema": file_sha256(
                root / RESULT_PACKAGE_SCHEMA_RELATIVE_PATH
            ),
            "multi_seed_runner_contract": file_sha256(
                root / MULTI_SEED_RUNNER_RELATIVE_PATH
            ),
            "preflight_contract": file_sha256(root / PREFLIGHT_RELATIVE_PATH),
            "activation_request_schema": file_sha256(
                root / ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH
            ),
        },
        "provider_binding": {
            "owner_repository": provider.owner_repository,
            "reference_revision": provider.reference_revision,
            "implementation_sha256": provider.implementation_sha256,
            "protocol_file_sha256": provider.protocol_file_sha256,
            "protocol_canonical_sha256": provider.protocol_canonical_sha256,
            "exact_revision_verified": False,
        },
        "run_bound_preflight_binding": {
            "receipt_schema_uri": (
                "future-run-bound-preflight-receipt-v0.1-not-implemented"
            ),
            "receipt_id": contract.preflight_receipt_id,
            "receipt_sha256": contract.preflight_receipt_sha256,
            "receipt_status": "NOT_ISSUED_CONFORMANCE_ONLY",
            "receipt_validated": False,
            "run_id_matches": False,
            "source_revision_matches": False,
            "output_root_matches": False,
            "observed_at_utc": contract.requested_at_utc,
            "expires_at_utc": contract.valid_until_utc,
        },
        "execution_scope": {
            "execution_command_id": "future-complete-development-pilot-v0.1",
            "development_seeds": list(contract.development_seeds),
            "surface_steps": contract.surface_steps,
            "nominal_record_count": contract.nominal_record_count,
            "nominal_fold_count": contract.nominal_fold_count,
            "automatic_retry": False,
            "partial_result_use": "FORBIDDEN",
            "reserved_split_access": False,
            "single_use": True,
        },
        "retention_request": {
            "retention_requested": False,
            "output_root": contract.output_root,
            "output_root_matches_run_identity": True,
            "result_run_class": "DEVELOPMENT_PILOT_RUN",
            "atomic_no_clobber_required": True,
            "aggregate_only_required": True,
            "failures_and_counterevidence_required": True,
            "retention_disposition": (
                "HOLD_FOR_ADJUDICATION_NO_AUTOMATIC_DELETION"
            ),
            "automatic_deletion": False,
        },
        "payload_policy": dict(_PAYLOAD_POLICY),
        "claim_ceiling": dict(_REQUEST_CLAIM_CEILING),
        "request_submittable": False,
        "execution_authority_requested": False,
    }
    value["content_sha256"] = canonical_json_sha256(value)
    return value


def build_invented_development_activation_request(
    repo_root: Path,
) -> dict[str, Any]:
    root = repo_root.resolve()
    contract = load_development_activation_conformance_contract(root)
    value = _invented_activation_request(root, contract)
    report = validate_development_activation_request(value)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ActivationAuthorizationError(
            f"invented activation request failed validation: {rendered}"
        )
    return deepcopy(value)


def validate_development_activation_request(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate only B0.18's exact invented non-submittable request."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping) or set(value) != _REQUEST_KEYS:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_REQUEST_SHAPE_INVALID",
                    path="$",
                    message="must contain exactly the closed request fields",
                ),
            )
        )
    try:
        canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        _issue(
            issues,
            code="ACTIVATION_REQUEST_ENCODING_INVALID",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if not _is_sha256(value.get("content_sha256")) or value.get(
        "content_sha256"
    ) != _content_sha256(value):
        _issue(
            issues,
            code="ACTIVATION_REQUEST_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact request excluding content_sha256",
        )

    if value.get("request_class") != "INVENTED_CONFORMANCE_FIXTURE":
        _issue(
            issues,
            code="ACTIVATION_REQUEST_ACTUAL_CLASS_NOT_AUTHORIZED",
            path="$.request_class",
            message="B0.18 cannot construct or accept an actual activation request",
        )

    try:
        run = value["run_identity"]
        preflight = value["run_bound_preflight_binding"]
        retention = value["retention_request"]
        provider = value["provider_binding"]
    except KeyError as exc:
        _issue(
            issues,
            code="ACTIVATION_REQUEST_SHAPE_INVALID",
            path="$",
            message=f"missing field: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    if (
        value.get("schema_uri") != ACTIVATION_REQUEST_SCHEMA_URI
        or value.get("schema_version") != "0.1"
        or value.get("request_status") != "CONFORMANCE_ONLY_NOT_SUBMITTABLE"
        or value.get("request_submittable") is not False
        or value.get("execution_authority_requested") is not False
        or run.get("source_tree_clean") is not False
        or run.get("repository_commit") != "0" * 40
        or preflight.get("receipt_status")
        != "NOT_ISSUED_CONFORMANCE_ONLY"
        or preflight.get("receipt_validated") is not False
        or preflight.get("run_id_matches") is not False
        or preflight.get("source_revision_matches") is not False
        or preflight.get("output_root_matches") is not False
        or retention.get("retention_requested") is not False
        or provider.get("exact_revision_verified") is not False
        or value.get("payload_policy") != _PAYLOAD_POLICY
        or value.get("claim_ceiling") != _REQUEST_CLAIM_CEILING
    ):
        _issue(
            issues,
            code="ACTIVATION_REQUEST_AUTHORITY_INVALID",
            path="$",
            message="request must remain invented, unverified, and non-submittable",
        )

    if run.get("output_root") != retention.get("output_root"):
        _issue(
            issues,
            code="ACTIVATION_REQUEST_OUTPUT_BINDING_INVALID",
            path="$.retention_request.output_root",
            message="retention root must equal the run identity root",
        )

    if repo_root is not None:
        root = repo_root.resolve()
        try:
            contract = load_development_activation_conformance_contract(root)
            expected = _invented_activation_request(root, contract)
        except (OSError, ValueError) as exc:
            _issue(
                issues,
                code="ACTIVATION_REQUEST_CONTRACT_INVALID",
                path="$",
                message=f"cannot validate live B0.18 contract: {exc}",
            )
        else:
            if value != expected:
                _issue(
                    issues,
                    code="ACTIVATION_REQUEST_FIXTURE_MISMATCH",
                    path="$",
                    message="must equal the exact deterministic invented request",
                )
    return ProtocolValidationReport(tuple(issues))


def _invented_activation_decision(
    contract: DevelopmentActivationConformanceContract,
    request: Mapping[str, Any],
) -> dict[str, Any]:
    request_sha256 = canonical_json_sha256(request)
    value: dict[str, Any] = {
        "schema_uri": ACTIVATION_DECISION_SCHEMA_URI,
        "schema_version": "0.1",
        "decision_id": contract.decision_id,
        "decision_class": "INVENTED_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "decision_status": "CONFORMANCE_ONLY_NOT_ISSUED",
        "request_binding": {
            "request_schema_uri": ACTIVATION_REQUEST_SCHEMA_URI,
            "request_id": contract.request_id,
            "request_sha256": request_sha256,
            "request_class": "INVENTED_CONFORMANCE_FIXTURE",
            "request_status": "CONFORMANCE_ONLY_NOT_SUBMITTABLE",
            "request_conformance_validated": True,
            "request_effective_for_authorization": False,
        },
        "run_id": contract.run_id,
        "deciding_operator_id": contract.deciding_operator_id,
        "decided_at_utc": contract.decided_at_utc,
        "authentication": {
            "mechanism": "NOT_ISSUED_CONFORMANCE_ONLY",
            "status": "NOT_ISSUED",
            "exact_request_digest_acknowledged": False,
            "approval_token_sha256": None,
            "cryptographic_identity_assurance": (
                "NOT_PROVIDED_BY_THIS_LOCAL_RESEARCH_CONTRACT"
            ),
        },
        "execution_grant": {
            "authorized": False,
            "run_id": contract.run_id,
            "request_sha256": request_sha256,
            "execution_command_id": "future-complete-development-pilot-v0.1",
            "valid_from_utc": contract.valid_from_utc,
            "valid_until_utc": contract.valid_until_utc,
            "single_use": True,
            "automatic_retry": False,
            "reserved_split_access": False,
        },
        "retention_grant": {
            "authorized": False,
            "run_id": contract.run_id,
            "request_sha256": request_sha256,
            "output_root": contract.output_root,
            "result_run_class": "DEVELOPMENT_PILOT_RUN",
            "atomic_no_clobber_required": True,
            "aggregate_only_required": True,
            "failures_and_counterevidence_required": True,
            "retention_disposition": (
                "HOLD_FOR_ADJUDICATION_NO_AUTOMATIC_DELETION"
            ),
            "automatic_deletion": False,
        },
        "blocker_disposition": {
            "run_bound_preflight_receipt": "UNRESOLVED",
            "execution_authorization": "UNRESOLVED",
            "result_retention_authority": "UNRESOLVED",
        },
        "claim_ceiling": dict(_DECISION_CLAIM_CEILING),
        "decision_persisted": False,
        "decision_effective": False,
    }
    value["content_sha256"] = canonical_json_sha256(value)
    return value


def build_invented_development_activation_decision(
    repo_root: Path,
    request: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    root = repo_root.resolve()
    contract = load_development_activation_conformance_contract(root)
    request_value = (
        _invented_activation_request(root, contract)
        if request is None
        else deepcopy(dict(request))
    )
    request_report = validate_development_activation_request(
        request_value,
    )
    if not request_report.valid:
        rendered = "; ".join(issue.render() for issue in request_report.issues)
        raise ActivationAuthorizationError(
            f"activation decision request is invalid: {rendered}"
        )
    value = _invented_activation_decision(contract, request_value)
    report = validate_development_activation_decision(
        value,
        request=request_value,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ActivationAuthorizationError(
            f"invented activation decision failed validation: {rendered}"
        )
    return deepcopy(value)


def validate_development_activation_decision(
    value: Any,
    *,
    request: Mapping[str, Any],
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate only B0.18's exact invented non-issued decision."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping) or set(value) != _DECISION_KEYS:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_DECISION_SHAPE_INVALID",
                    path="$",
                    message="must contain exactly the closed decision fields",
                ),
            )
        )
    try:
        canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        _issue(
            issues,
            code="ACTIVATION_DECISION_ENCODING_INVALID",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if not _is_sha256(value.get("content_sha256")) or value.get(
        "content_sha256"
    ) != _content_sha256(value):
        _issue(
            issues,
            code="ACTIVATION_DECISION_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact decision excluding content_sha256",
        )

    request_report = validate_development_activation_request(
        request,
        repo_root=repo_root,
    )
    if not request_report.valid:
        _issue(
            issues,
            code="ACTIVATION_DECISION_REQUEST_INVALID",
            path="$.request_binding",
            message="bound request is not the exact B0.18 invented fixture",
        )

    if value.get("decision_class") != "INVENTED_CONFORMANCE_FIXTURE":
        _issue(
            issues,
            code="ACTIVATION_DECISION_ACTUAL_CLASS_NOT_AUTHORIZED",
            path="$.decision_class",
            message="B0.18 cannot issue or accept an actual activation decision",
        )

    try:
        binding = value["request_binding"]
        authentication = value["authentication"]
        execution = value["execution_grant"]
        retention = value["retention_grant"]
        blockers = value["blocker_disposition"]
    except KeyError as exc:
        _issue(
            issues,
            code="ACTIVATION_DECISION_SHAPE_INVALID",
            path="$",
            message=f"missing field: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    request_sha256 = canonical_json_sha256(request)
    if (
        binding.get("request_sha256") != request_sha256
        or execution.get("request_sha256") != request_sha256
        or retention.get("request_sha256") != request_sha256
        or value.get("run_id") != request.get("run_identity", {}).get("run_id")
        or execution.get("run_id") != value.get("run_id")
        or retention.get("run_id") != value.get("run_id")
        or retention.get("output_root")
        != request.get("run_identity", {}).get("output_root")
    ):
        _issue(
            issues,
            code="ACTIVATION_DECISION_CROSS_BINDING_INVALID",
            path="$.request_binding",
            message="decision must bind the exact request, run, and output root",
        )

    if (
        value.get("schema_uri") != ACTIVATION_DECISION_SCHEMA_URI
        or value.get("schema_version") != "0.1"
        or value.get("decision_status") != "CONFORMANCE_ONLY_NOT_ISSUED"
        or authentication.get("mechanism") != "NOT_ISSUED_CONFORMANCE_ONLY"
        or authentication.get("status") != "NOT_ISSUED"
        or authentication.get("exact_request_digest_acknowledged") is not False
        or authentication.get("approval_token_sha256") is not None
        or execution.get("authorized") is not False
        or retention.get("authorized") is not False
        or blockers
        != {
            "run_bound_preflight_receipt": "UNRESOLVED",
            "execution_authorization": "UNRESOLVED",
            "result_retention_authority": "UNRESOLVED",
        }
        or value.get("claim_ceiling") != _DECISION_CLAIM_CEILING
        or value.get("decision_persisted") is not False
        or value.get("decision_effective") is not False
    ):
        _issue(
            issues,
            code="ACTIVATION_DECISION_AUTHORITY_INVALID",
            path="$",
            message="decision must remain invented, non-issued, and non-effective",
        )

    if repo_root is not None:
        root = repo_root.resolve()
        try:
            contract = load_development_activation_conformance_contract(root)
            expected_request = _invented_activation_request(root, contract)
            expected = _invented_activation_decision(contract, expected_request)
        except (OSError, ValueError) as exc:
            _issue(
                issues,
                code="ACTIVATION_DECISION_CONTRACT_INVALID",
                path="$",
                message=f"cannot validate live B0.18 contract: {exc}",
            )
        else:
            if request != expected_request or value != expected:
                _issue(
                    issues,
                    code="ACTIVATION_DECISION_FIXTURE_MISMATCH",
                    path="$",
                    message="must equal the exact deterministic invented pair",
                )
    return ProtocolValidationReport(tuple(issues))


def run_development_activation_receipt_conformance(
    repo_root: Path,
) -> DevelopmentActivationConformanceResult:
    """Build and cross-check invented fixtures, returning digests only."""

    root = repo_root.resolve()
    contract = load_development_activation_conformance_contract(root)
    request = _invented_activation_request(root, contract)
    request_report = validate_development_activation_request(request)
    if not request_report.valid:
        rendered = "; ".join(issue.render() for issue in request_report.issues)
        raise ActivationAuthorizationError(
            f"invented activation request failed validation: {rendered}"
        )
    decision = _invented_activation_decision(contract, request)
    decision_report = validate_development_activation_decision(
        decision,
        request=request,
    )
    if not decision_report.valid:
        rendered = "; ".join(issue.render() for issue in decision_report.issues)
        raise ActivationAuthorizationError(
            f"invented activation decision failed validation: {rendered}"
        )
    request_sha256 = canonical_json_sha256(request)
    decision_sha256 = canonical_json_sha256(decision)

    preliminary = DevelopmentActivationConformanceResult(
        schema_version="0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / ACTIVATION_CONFORMANCE_RELATIVE_PATH),
        status=(
            ActivationConformanceStatus
            .INVENTED_REQUEST_AND_DECISION_CONFORMANT_NO_AUTHORITY
        ),
        fixture_id=contract.fixture_id,
        request_id=contract.request_id,
        request_sha256=request_sha256,
        decision_id=contract.decision_id,
        decision_sha256=decision_sha256,
        run_id=contract.run_id,
        request_class="INVENTED_CONFORMANCE_FIXTURE",
        decision_class="INVENTED_CONFORMANCE_FIXTURE",
        request_submittable=False,
        decision_issued=False,
        execution_authorized=False,
        retention_authorized=False,
        request_or_decision_persisted=False,
        invented_request_embedded=False,
        invented_decision_embedded=False,
        remaining_blockers=contract.remaining_blockers,
        development_split_consumed=False,
        reserved_splits_consumed=False,
        execution_ready=False,
        execution_command_available=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
        content_sha256="",
    )
    content_sha256 = canonical_json_sha256(
        preliminary._mapping(include_content_sha256=False)
    )
    return DevelopmentActivationConformanceResult(
        schema_version=preliminary.schema_version,
        contract_id=preliminary.contract_id,
        contract_sha256=preliminary.contract_sha256,
        status=preliminary.status,
        fixture_id=preliminary.fixture_id,
        request_id=preliminary.request_id,
        request_sha256=preliminary.request_sha256,
        decision_id=preliminary.decision_id,
        decision_sha256=preliminary.decision_sha256,
        run_id=preliminary.run_id,
        request_class=preliminary.request_class,
        decision_class=preliminary.decision_class,
        request_submittable=preliminary.request_submittable,
        decision_issued=preliminary.decision_issued,
        execution_authorized=preliminary.execution_authorized,
        retention_authorized=preliminary.retention_authorized,
        request_or_decision_persisted=(
            preliminary.request_or_decision_persisted
        ),
        invented_request_embedded=preliminary.invented_request_embedded,
        invented_decision_embedded=preliminary.invented_decision_embedded,
        remaining_blockers=preliminary.remaining_blockers,
        development_split_consumed=preliminary.development_split_consumed,
        reserved_splits_consumed=preliminary.reserved_splits_consumed,
        execution_ready=preliminary.execution_ready,
        execution_command_available=preliminary.execution_command_available,
        evidence_class=preliminary.evidence_class,
        scientific_claim_authority=preliminary.scientific_claim_authority,
        content_sha256=content_sha256,
    )
