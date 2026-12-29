"""B0.19 invented run-bound preflight receipt lifecycle conformance.

The only constructible receipt and lifecycle events are deterministic invented
fixtures. The in-memory lifecycle ledger exercises freshness, revocation, and
single-use receipt-token consumption without issuing authority, persisting an
artifact, consuming a dataset split, or executing the development pilot.
"""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import json
from pathlib import Path
import threading
from typing import Any

from .activation import (
    ACTIVATION_CONFORMANCE_RELATIVE_PATH,
    ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH,
    load_development_activation_conformance_contract,
)
from .execution_plan import (
    PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    load_development_pilot_execution_plan,
)
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .preflight import (
    PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH,
    PREFLIGHT_RECEIPT_SCHEMA_URI,
    PREFLIGHT_RELATIVE_PATH,
    load_development_runtime_preflight_contract,
)
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
    load_b0_records,
)


RUN_BOUND_PREFLIGHT_CONFORMANCE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-run-bound-preflight-lifecycle-conformance-v0.1.schema.json"
)
RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-run-bound-preflight-receipt-v0.1.schema.json"
)
RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-run-bound-preflight-lifecycle-event-v0.1.schema.json"
)
RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH = Path(
    "protocols/b0/"
    "development-run-bound-preflight-lifecycle-conformance-v0.1.json"
)
RUN_BOUND_PREFLIGHT_CONFORMANCE_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-run-bound-preflight-lifecycle-conformance-v0.1.schema.json"
)
RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-run-bound-preflight-receipt-v0.1.schema.json"
)
RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-run-bound-preflight-lifecycle-event-v0.1.schema.json"
)
EXPECTED_RUN_BOUND_PREFLIGHT_CONFORMANCE_CANONICAL_SHA256 = (
    "6f142bd2f2281c7d1eadde91d5f39c49c3306847b02bdcdae7ae67ff5c843fab"
)

_BASE_BLOCKERS = (
    "run_bound_preflight_receipt_not_issued",
    "execution_authorization_not_granted",
    "result_retention_not_authorized",
)
_RECEIPT_KEYS = {
    "schema_uri",
    "schema_version",
    "receipt_id",
    "receipt_class",
    "fixture_id",
    "run_binding",
    "source_binding",
    "provider_binding",
    "contract_digests",
    "base_preflight_binding",
    "issuance",
    "usage",
    "authority",
    "claim_ceiling",
    "content_sha256",
}
_RECEIPT_NESTED_KEYS = {
    "run_binding": {
        "run_id",
        "operator_id",
        "output_root",
        "output_root_device",
        "output_root_inode",
        "execution_command_id",
        "single_use",
        "reserved_split_access",
    },
    "source_binding": {
        "repository_origin",
        "repository_branch",
        "repository_commit",
        "source_tree_clean",
    },
    "provider_binding": {
        "owner_repository",
        "reference_revision",
        "implementation_sha256",
        "protocol_file_sha256",
        "protocol_canonical_sha256",
        "exact_revision_verified",
    },
    "contract_digests": {
        "execution_plan_contract",
        "runtime_preflight_contract",
        "runtime_preflight_receipt_schema",
        "activation_conformance_contract",
        "activation_request_schema",
        "run_bound_receipt_schema",
    },
    "base_preflight_binding": {
        "receipt_schema_uri",
        "receipt_id",
        "receipt_sha256",
        "receipt_status",
        "receipt_validated",
        "all_checks_passed",
        "run_binding_matches",
        "source_binding_matches",
        "provider_binding_matches",
        "output_root_matches",
    },
    "issuance": {
        "issuer_operator_id",
        "issued_at_utc",
        "valid_from_utc",
        "valid_until_utc",
        "maximum_validity_seconds",
        "clock_basis",
        "receipt_persisted",
    },
    "usage": {
        "lifecycle_state",
        "single_use",
        "consumption_event_id",
        "consumed_at_utc",
        "revocation_event_id",
        "revoked_at_utc",
    },
    "authority": {
        "actual_receipt_issued",
        "actual_receipt_effective",
        "activation_request_authorized",
        "execution_authorized",
        "retention_authorized",
        "development_split_consumed",
        "reserved_splits_consumed",
    },
    "claim_ceiling": {
        "scientific_claim_ready",
        "scientific_claim_authority",
        "authorization_is_scientific_evidence",
        "B1_support",
        "neuroscience_support",
        "BCI_support",
        "clinical_support",
        "OFS_general_support",
        "cross_domain_support",
    },
}
_EVENT_KEYS = {
    "schema_uri",
    "schema_version",
    "event_id",
    "event_class",
    "fixture_id",
    "receipt_binding",
    "event_type",
    "actor_id",
    "observed_at_utc",
    "prior_state",
    "resulting_state",
    "atomic_claim_acquired",
    "duplicate_transition",
    "effect",
    "content_sha256",
}
_EVENT_BINDING_KEYS = {"receipt_id", "receipt_sha256", "run_id"}
_EVENT_EFFECT_KEYS = {
    "receipt_token_consumed",
    "dataset_split_consumed",
    "activation_request_authorized",
    "execution_authorized",
    "retention_authorized",
    "event_persisted",
}
_CLAIM_CEILING = {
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


class ReceiptEvaluationStatus(str, Enum):
    NOT_YET_VALID = "NOT_YET_VALID"
    ISSUED = "ISSUED"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"
    CONSUMED = "CONSUMED"


class RunBoundPreflightConformanceStatus(str, Enum):
    INVENTED_LIFECYCLE_CONFORMANT_NO_ACTUAL_ISSUANCE = (
        "INVENTED_LIFECYCLE_CONFORMANT_NO_ACTUAL_ISSUANCE"
    )


class RunBoundPreflightAuthorizationError(ValueError):
    """Raised when B0.19 invented-only lifecycle scope is exceeded."""


@dataclass(frozen=True, slots=True)
class DevelopmentRunBoundPreflightConformanceContract:
    contract_id: str
    fixture_id: str
    receipt_id: str
    run_id: str
    operator_id: str
    issuer_operator_id: str
    lifecycle_actor_id: str
    base_preflight_receipt_id: str
    base_preflight_receipt_sha256: str
    issued_at_utc: str
    valid_from_utc: str
    valid_until_utc: str
    before_validity_utc: str
    fresh_evaluation_utc: str
    expired_evaluation_utc: str
    source_revision: str
    output_root: str
    output_root_device: int
    output_root_inode: int
    maximum_validity_seconds: int
    remaining_blockers: tuple[str, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class DevelopmentRunBoundPreflightConformanceResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: RunBoundPreflightConformanceStatus
    fixture_id: str
    receipt_id: str
    receipt_sha256: str
    before_validity_state: ReceiptEvaluationStatus
    fresh_state: ReceiptEvaluationStatus
    expired_state: ReceiptEvaluationStatus
    consumed_state: ReceiptEvaluationStatus
    consumption_event_sha256: str
    revoked_state: ReceiptEvaluationStatus
    revocation_event_sha256: str
    recorded_expiration_state: ReceiptEvaluationStatus
    expiration_event_sha256: str
    duplicate_consumption_rejected: bool
    atomic_single_use_conformant: bool
    actual_receipt_issued: bool
    receipt_or_event_persisted: bool
    activation_request_authorized: bool
    execution_authorized: bool
    retention_authorized: bool
    receipt_or_events_embedded: bool
    remaining_blockers: tuple[str, ...]
    development_split_consumed: bool
    reserved_splits_consumed: bool
    execution_ready: bool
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
            "receipt_id": self.receipt_id,
            "receipt_sha256": self.receipt_sha256,
            "before_validity_state": self.before_validity_state.value,
            "fresh_state": self.fresh_state.value,
            "expired_state": self.expired_state.value,
            "consumed_state": self.consumed_state.value,
            "consumption_event_sha256": self.consumption_event_sha256,
            "revoked_state": self.revoked_state.value,
            "revocation_event_sha256": self.revocation_event_sha256,
            "recorded_expiration_state": self.recorded_expiration_state.value,
            "expiration_event_sha256": self.expiration_event_sha256,
            "duplicate_consumption_rejected": (
                self.duplicate_consumption_rejected
            ),
            "atomic_single_use_conformant": self.atomic_single_use_conformant,
            "actual_receipt_issued": self.actual_receipt_issued,
            "receipt_or_event_persisted": self.receipt_or_event_persisted,
            "activation_request_authorized": (
                self.activation_request_authorized
            ),
            "execution_authorized": self.execution_authorized,
            "retention_authorized": self.retention_authorized,
            "receipt_or_events_embedded": self.receipt_or_events_embedded,
            "remaining_blockers": list(self.remaining_blockers),
            "development_split_consumed": self.development_split_consumed,
            "reserved_splits_consumed": self.reserved_splits_consumed,
            "execution_ready": self.execution_ready,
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


def _parse_utc(value: Any) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("timestamp must be an RFC 3339 UTC string ending in Z")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise ValueError("timestamp must resolve to UTC")
    return parsed


def _closed_nested_shape(
    value: Mapping[str, Any],
    expected: Mapping[str, set[str]],
) -> bool:
    return all(
        isinstance(value.get(name), Mapping)
        and set(value[name]) == keys
        for name, keys in expected.items()
    )


def validate_development_run_bound_preflight_conformance_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate the frozen B0.19 invented-only lifecycle contract."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="RUN_BOUND_CONTRACT_TYPE",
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
            code="RUN_BOUND_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_RUN_BOUND_PREFLIGHT_CONFORMANCE_CANONICAL_SHA256:
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.19 contract; "
                f"expected={EXPECTED_RUN_BOUND_PREFLIGHT_CONFORMANCE_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )
    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    expected_bindings = {
        "execution_plan_contract": PILOT_EXECUTION_PLAN_RELATIVE_PATH,
        "runtime_preflight_contract": PREFLIGHT_RELATIVE_PATH,
        "runtime_preflight_receipt_schema": (
            PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH
        ),
        "activation_conformance_contract": ACTIVATION_CONFORMANCE_RELATIVE_PATH,
        "activation_request_schema": ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH,
        "metric_provider_adapter_contract": ADAPTER_RELATIVE_PATH,
        "run_bound_receipt_schema": (
            RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH
        ),
        "lifecycle_event_schema": RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_RELATIVE_PATH,
    }
    bindings = value.get("bindings")
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the eight frozen bindings",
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
                    code="RUN_BOUND_CONTRACT_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    try:
        plan = load_development_pilot_execution_plan(root)
        preflight = load_development_runtime_preflight_contract(root)
        activation = load_development_activation_conformance_contract(root)
        adapter = load_metric_adapter_contract(root)
        _, split = load_b0_records(root)
        receipt_schema = _read_json(
            root / RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH
        )
        event_schema = _read_json(
            root / RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_RELATIVE_PATH
        )
        fixture = value["invented_fixture"]
        issuance = value["issuance_policy"]
        freshness = value["freshness_policy"]
        lifecycle = value["lifecycle_policy"]
        binding_policy = value["binding_policy"]
        effect = value["activation_effect"]
        authority = value["authority"]
        output = value["output_policy"]
        evidence = value["evidence_policy"]
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate B0.19 dependencies: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    if (
        receipt_schema.get("$id") != RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI
        or receipt_schema.get("additionalProperties") is not False
        or event_schema.get("$id") != RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_URI
        or event_schema.get("additionalProperties") is not False
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_SCHEMA_INVALID",
            path="$.bindings",
            message="receipt and lifecycle event schemas must remain closed",
        )

    if (
        fixture.get("receipt_class") != "INVENTED_CONFORMANCE_FIXTURE"
        or fixture.get("source_revision") != "0" * 40
        or fixture.get("source_tree_clean") is not False
        or fixture.get("actual_receipt_issued") is not False
        or fixture.get("actual_receipt_persisted") is not False
        or fixture.get("actual_authority_effective") is not False
        or fixture.get("initial_lifecycle_state") != "ISSUED"
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_FIXTURE_INVALID",
            path="$.invented_fixture",
            message="fixture must remain unmistakably invented and ineffective",
        )

    if (
        issuance.get("actual_receipt_construction_authorized") is not False
        or issuance.get("actual_receipt_issuance_authorized") is not False
        or issuance.get("actual_receipt_writer_status") != "NOT_IMPLEMENTED"
        or issuance.get("receipt_validation_is_not_authorization") is not True
        or issuance.get("cryptographic_identity_assurance")
        != "NOT_PROVIDED_BY_THIS_LOCAL_RESEARCH_CONTRACT"
        or freshness.get("maximum_validity_seconds") != 300
        or freshness.get("valid_interval")
        != "VALID_FROM_INCLUSIVE_VALID_UNTIL_EXCLUSIVE"
        or lifecycle.get("atomic_single_use_required") is not True
        or lifecycle.get("actual_persistent_atomicity_mechanism")
        != "NOT_IMPLEMENTED"
        or lifecycle.get("consumption_does_not_mean_dataset_split_consumption")
        is not True
        or lifecycle.get("lifecycle_events_persisted") is not False
        or binding_policy.get("mutable_aliases_authorized") is not False
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_POLICY_INVALID",
            path="$",
            message="must preserve invented-only freshness and lifecycle policy",
        )

    if (
        tuple(effect.get("remaining_B0.13_blockers_after_B0.19", ()))
        != _BASE_BLOCKERS
        or effect.get("actual_run_bound_receipt_present") is not False
        or effect.get("actual_activation_request_present") is not False
        or effect.get("actual_activation_decision_present") is not False
        or effect.get("actual_retention_grant_present") is not False
        or effect.get("execution_ready") is not False
        or effect.get("execution_command_available") is not False
        or effect.get("development_split_consumed") is not False
        or effect.get("reserved_splits_consumed") is not False
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_ACTIVATION_INVALID",
            path="$.activation_effect",
            message="must leave all actual receipt and authority blockers open",
        )

    denied = set(authority.get("denied_operations", ()))
    if (
        authority.get("execution_authority")
        != "INVENTED_RUN_BOUND_PREFLIGHT_RECEIPT_LIFECYCLE_CONFORMANCE_ONLY"
        or not {
            "construct_issue_or_persist_actual_run_bound_preflight_receipt",
            "grant_execution_or_result_retention_authority",
            "run_complete_12_seed_development_pilot",
            "consume_any_dataset_split",
        }.issubset(denied)
        or output.get("location") != "IN_MEMORY_ONLY"
        or output.get("scientific_claim_ready") is not False
        or evidence.get("evidence_class")
        != "E1_INVENTED_RUN_BOUND_PREFLIGHT_RECEIPT_LIFECYCLE_CONFORMANCE_ONLY"
        or evidence.get("scientific_claim_authority") != "NONE"
        or evidence.get("authorization_is_scientific_evidence") is not False
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_AUTHORITY_INVALID",
            path="$.authority",
            message="must preserve invented-only conformance and no authority",
        )

    split_consumed = any(partition.consumed for _, partition in split.partitions)
    if (
        split_consumed
        or plan.scientific_claim_authority != "NONE"
        or preflight.scientific_claim_authority != "NONE"
        or activation.scientific_claim_authority != "NONE"
        or not adapter.provider.reference_revision
    ):
        _issue(
            issues,
            code="RUN_BOUND_CONTRACT_UPSTREAM_POLICY_INVALID",
            path="$.bindings",
            message="upstream authority or split state changed",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_run_bound_preflight_conformance_contract(
    repo_root: Path,
) -> DevelopmentRunBoundPreflightConformanceContract:
    root = repo_root.resolve()
    value = _read_json(root / RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH)
    report = validate_development_run_bound_preflight_conformance_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.19 run-bound contract: {rendered}")
    fixture = value["invented_fixture"]
    return DevelopmentRunBoundPreflightConformanceContract(
        contract_id=str(value["contract_id"]),
        fixture_id=str(fixture["fixture_id"]),
        receipt_id=str(fixture["receipt_id"]),
        run_id=str(fixture["run_id"]),
        operator_id=str(fixture["operator_id"]),
        issuer_operator_id=str(fixture["issuer_operator_id"]),
        lifecycle_actor_id=str(fixture["lifecycle_actor_id"]),
        base_preflight_receipt_id=str(fixture["base_preflight_receipt_id"]),
        base_preflight_receipt_sha256=str(
            fixture["base_preflight_receipt_sha256"]
        ),
        issued_at_utc=str(fixture["issued_at_utc"]),
        valid_from_utc=str(fixture["valid_from_utc"]),
        valid_until_utc=str(fixture["valid_until_utc"]),
        before_validity_utc=str(fixture["before_validity_utc"]),
        fresh_evaluation_utc=str(fixture["fresh_evaluation_utc"]),
        expired_evaluation_utc=str(fixture["expired_evaluation_utc"]),
        source_revision=str(fixture["source_revision"]),
        output_root=str(fixture["output_root"]),
        output_root_device=int(fixture["output_root_device"]),
        output_root_inode=int(fixture["output_root_inode"]),
        maximum_validity_seconds=int(
            value["freshness_policy"]["maximum_validity_seconds"]
        ),
        remaining_blockers=tuple(
            value["activation_effect"][
                "remaining_B0.13_blockers_after_B0.19"
            ]
        ),
        execution_authority=str(value["authority"]["execution_authority"]),
        evidence_class=str(value["evidence_policy"]["evidence_class"]),
        scientific_claim_authority=str(
            value["evidence_policy"]["scientific_claim_authority"]
        ),
    )


def _invented_run_bound_receipt(
    root: Path,
    contract: DevelopmentRunBoundPreflightConformanceContract,
) -> dict[str, Any]:
    provider = load_metric_adapter_contract(root).provider
    value: dict[str, Any] = {
        "schema_uri": RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI,
        "schema_version": "0.1",
        "receipt_id": contract.receipt_id,
        "receipt_class": "INVENTED_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "run_binding": {
            "run_id": contract.run_id,
            "operator_id": contract.operator_id,
            "output_root": contract.output_root,
            "output_root_device": contract.output_root_device,
            "output_root_inode": contract.output_root_inode,
            "execution_command_id": "future-complete-development-pilot-v0.1",
            "single_use": True,
            "reserved_split_access": False,
        },
        "source_binding": {
            "repository_origin": (
                "git@github.com:InvariantDynamics/neural-observatory-mitnc.git"
            ),
            "repository_branch": "main",
            "repository_commit": contract.source_revision,
            "source_tree_clean": False,
        },
        "provider_binding": {
            "owner_repository": provider.owner_repository,
            "reference_revision": provider.reference_revision,
            "implementation_sha256": provider.implementation_sha256,
            "protocol_file_sha256": provider.protocol_file_sha256,
            "protocol_canonical_sha256": provider.protocol_canonical_sha256,
            "exact_revision_verified": True,
        },
        "contract_digests": {
            "execution_plan_contract": file_sha256(
                root / PILOT_EXECUTION_PLAN_RELATIVE_PATH
            ),
            "runtime_preflight_contract": file_sha256(
                root / PREFLIGHT_RELATIVE_PATH
            ),
            "runtime_preflight_receipt_schema": file_sha256(
                root / PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH
            ),
            "activation_conformance_contract": file_sha256(
                root / ACTIVATION_CONFORMANCE_RELATIVE_PATH
            ),
            "activation_request_schema": file_sha256(
                root / ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH
            ),
            "run_bound_receipt_schema": file_sha256(
                root / RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH
            ),
        },
        "base_preflight_binding": {
            "receipt_schema_uri": PREFLIGHT_RECEIPT_SCHEMA_URI,
            "receipt_id": contract.base_preflight_receipt_id,
            "receipt_sha256": contract.base_preflight_receipt_sha256,
            "receipt_status": "INVENTED_PREFLIGHT_PASS_CONFORMANCE_ONLY",
            "receipt_validated": True,
            "all_checks_passed": True,
            "run_binding_matches": True,
            "source_binding_matches": True,
            "provider_binding_matches": True,
            "output_root_matches": True,
        },
        "issuance": {
            "issuer_operator_id": contract.issuer_operator_id,
            "issued_at_utc": contract.issued_at_utc,
            "valid_from_utc": contract.valid_from_utc,
            "valid_until_utc": contract.valid_until_utc,
            "maximum_validity_seconds": contract.maximum_validity_seconds,
            "clock_basis": "INVENTED_FIXED_UTC_CONFORMANCE_ONLY",
            "receipt_persisted": False,
        },
        "usage": {
            "lifecycle_state": "ISSUED",
            "single_use": True,
            "consumption_event_id": None,
            "consumed_at_utc": None,
            "revocation_event_id": None,
            "revoked_at_utc": None,
        },
        "authority": {
            "actual_receipt_issued": False,
            "actual_receipt_effective": False,
            "activation_request_authorized": False,
            "execution_authorized": False,
            "retention_authorized": False,
            "development_split_consumed": False,
            "reserved_splits_consumed": False,
        },
        "claim_ceiling": dict(_CLAIM_CEILING),
    }
    value["content_sha256"] = canonical_json_sha256(value)
    return value


def build_invented_development_run_bound_preflight_receipt(
    repo_root: Path,
) -> dict[str, Any]:
    root = repo_root.resolve()
    contract = load_development_run_bound_preflight_conformance_contract(root)
    value = _invented_run_bound_receipt(root, contract)
    report = validate_development_run_bound_preflight_receipt(
        value,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise RunBoundPreflightAuthorizationError(
            f"invented run-bound receipt failed validation: {rendered}"
        )
    return deepcopy(value)


def validate_development_run_bound_preflight_receipt(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate only B0.19's exact invented, non-effective receipt."""

    issues: list[ProtocolIssue] = []
    if (
        not isinstance(value, Mapping)
        or set(value) != _RECEIPT_KEYS
        or not _closed_nested_shape(value, _RECEIPT_NESTED_KEYS)
    ):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="RUN_BOUND_RECEIPT_SHAPE_INVALID",
                    path="$",
                    message="must contain exactly the closed receipt fields",
                ),
            )
        )
    try:
        canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        _issue(
            issues,
            code="RUN_BOUND_RECEIPT_ENCODING_INVALID",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    try:
        expected_content_sha256 = _content_sha256(value)
    except (TypeError, ValueError):
        expected_content_sha256 = ""
    if (
        not _is_sha256(value.get("content_sha256"))
        or value.get("content_sha256") != expected_content_sha256
    ):
        _issue(
            issues,
            code="RUN_BOUND_RECEIPT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact receipt excluding content_sha256",
        )

    if value.get("receipt_class") != "INVENTED_CONFORMANCE_FIXTURE":
        _issue(
            issues,
            code="RUN_BOUND_RECEIPT_ACTUAL_CLASS_NOT_AUTHORIZED",
            path="$.receipt_class",
            message="B0.19 cannot construct or accept an actual receipt",
        )

    run = value["run_binding"]
    source = value["source_binding"]
    provider = value["provider_binding"]
    base = value["base_preflight_binding"]
    issuance = value["issuance"]
    usage = value["usage"]
    authority = value["authority"]
    try:
        issued_at = _parse_utc(issuance["issued_at_utc"])
        valid_from = _parse_utc(issuance["valid_from_utc"])
        valid_until = _parse_utc(issuance["valid_until_utc"])
    except (KeyError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="RUN_BOUND_RECEIPT_TIME_INVALID",
            path="$.issuance",
            message=str(exc),
        )
    else:
        if (
            issued_at > valid_from
            or valid_from >= valid_until
            or int((valid_until - valid_from).total_seconds()) != 300
            or issuance.get("maximum_validity_seconds") != 300
        ):
            _issue(
                issues,
                code="RUN_BOUND_RECEIPT_TIME_INVALID",
                path="$.issuance",
                message="must use the exact ordered five-minute validity window",
            )

    digest_values = tuple(value["contract_digests"].values())
    provider_digests = (
        provider.get("implementation_sha256"),
        provider.get("protocol_file_sha256"),
        provider.get("protocol_canonical_sha256"),
    )
    if (
        value.get("schema_uri") != RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI
        or value.get("schema_version") != "0.1"
        or not value.get("fixture_id")
        or run.get("execution_command_id")
        != "future-complete-development-pilot-v0.1"
        or run.get("single_use") is not True
        or run.get("reserved_split_access") is not False
        or source.get("repository_origin")
        != "git@github.com:InvariantDynamics/neural-observatory-mitnc.git"
        or source.get("repository_branch") != "main"
        or source.get("repository_commit") != "0" * 40
        or source.get("source_tree_clean") is not False
        or not all(_is_sha256(item) for item in digest_values)
        or not all(_is_sha256(item) for item in provider_digests)
        or provider.get("exact_revision_verified") is not True
        or base.get("receipt_schema_uri") != PREFLIGHT_RECEIPT_SCHEMA_URI
        or base.get("receipt_status")
        != "INVENTED_PREFLIGHT_PASS_CONFORMANCE_ONLY"
        or not all(
            base.get(name) is True
            for name in (
                "receipt_validated",
                "all_checks_passed",
                "run_binding_matches",
                "source_binding_matches",
                "provider_binding_matches",
                "output_root_matches",
            )
        )
        or issuance.get("clock_basis")
        != "INVENTED_FIXED_UTC_CONFORMANCE_ONLY"
        or issuance.get("receipt_persisted") is not False
        or usage
        != {
            "lifecycle_state": "ISSUED",
            "single_use": True,
            "consumption_event_id": None,
            "consumed_at_utc": None,
            "revocation_event_id": None,
            "revoked_at_utc": None,
        }
        or any(authority.values())
        or value.get("claim_ceiling") != _CLAIM_CEILING
    ):
        _issue(
            issues,
            code="RUN_BOUND_RECEIPT_AUTHORITY_INVALID",
            path="$",
            message="must remain the exact invented, non-effective receipt",
        )

    if repo_root is not None:
        root = repo_root.resolve()
        try:
            contract = load_development_run_bound_preflight_conformance_contract(
                root
            )
            expected = _invented_run_bound_receipt(root, contract)
        except (OSError, ValueError) as exc:
            _issue(
                issues,
                code="RUN_BOUND_RECEIPT_CONTRACT_INVALID",
                path="$",
                message=f"cannot validate live B0.19 contract: {exc}",
            )
        else:
            if value != expected:
                _issue(
                    issues,
                    code="RUN_BOUND_RECEIPT_BINDING_INVALID",
                    path="$",
                    message="must equal the exact frozen B0.19 invented receipt",
                )

    return ProtocolValidationReport(tuple(issues))


def evaluate_development_run_bound_preflight_receipt(
    receipt: Mapping[str, Any],
    *,
    evaluated_at_utc: str,
    repo_root: Path | None = None,
) -> ReceiptEvaluationStatus:
    report = validate_development_run_bound_preflight_receipt(
        receipt,
        repo_root=repo_root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise RunBoundPreflightAuthorizationError(
            f"receipt cannot be evaluated: {rendered}"
        )
    evaluated_at = _parse_utc(evaluated_at_utc)
    valid_from = _parse_utc(receipt["issuance"]["valid_from_utc"])
    valid_until = _parse_utc(receipt["issuance"]["valid_until_utc"])
    if evaluated_at < valid_from:
        return ReceiptEvaluationStatus.NOT_YET_VALID
    if evaluated_at >= valid_until:
        return ReceiptEvaluationStatus.EXPIRED
    return ReceiptEvaluationStatus.ISSUED


def _invented_lifecycle_event(
    receipt: Mapping[str, Any],
    *,
    fixture_id: str,
    event_id: str,
    event_type: ReceiptEvaluationStatus,
    actor_id: str,
    observed_at_utc: str,
) -> dict[str, Any]:
    token_consumed = event_type is ReceiptEvaluationStatus.CONSUMED
    value: dict[str, Any] = {
        "schema_uri": RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_URI,
        "schema_version": "0.1",
        "event_id": event_id,
        "event_class": "INVENTED_CONFORMANCE_FIXTURE",
        "fixture_id": fixture_id,
        "receipt_binding": {
            "receipt_id": receipt["receipt_id"],
            "receipt_sha256": canonical_json_sha256(receipt),
            "run_id": receipt["run_binding"]["run_id"],
        },
        "event_type": event_type.value,
        "actor_id": actor_id,
        "observed_at_utc": observed_at_utc,
        "prior_state": "ISSUED",
        "resulting_state": event_type.value,
        "atomic_claim_acquired": event_type is not ReceiptEvaluationStatus.EXPIRED,
        "duplicate_transition": False,
        "effect": {
            "receipt_token_consumed": token_consumed,
            "dataset_split_consumed": False,
            "activation_request_authorized": False,
            "execution_authorized": False,
            "retention_authorized": False,
            "event_persisted": False,
        },
    }
    value["content_sha256"] = canonical_json_sha256(value)
    return value


def validate_development_run_bound_preflight_lifecycle_event(
    value: Any,
    *,
    receipt: Mapping[str, Any],
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if (
        not isinstance(value, Mapping)
        or set(value) != _EVENT_KEYS
        or not isinstance(value.get("receipt_binding"), Mapping)
        or set(value["receipt_binding"]) != _EVENT_BINDING_KEYS
        or not isinstance(value.get("effect"), Mapping)
        or set(value["effect"]) != _EVENT_EFFECT_KEYS
    ):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="RUN_BOUND_EVENT_SHAPE_INVALID",
                    path="$",
                    message="must contain exactly the closed lifecycle fields",
                ),
            )
        )
    receipt_report = validate_development_run_bound_preflight_receipt(
        receipt,
        repo_root=repo_root,
    )
    if not receipt_report.valid:
        _issue(
            issues,
            code="RUN_BOUND_EVENT_RECEIPT_INVALID",
            path="$.receipt_binding",
            message="bound receipt must be the exact B0.19 invented fixture",
        )
    try:
        expected_content_sha256 = _content_sha256(value)
    except (TypeError, ValueError):
        expected_content_sha256 = ""
    if (
        not _is_sha256(value.get("content_sha256"))
        or value.get("content_sha256") != expected_content_sha256
    ):
        _issue(
            issues,
            code="RUN_BOUND_EVENT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact event excluding content_sha256",
        )
    if (
        value.get("schema_uri") != RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_URI
        or value.get("schema_version") != "0.1"
        or value.get("event_class") != "INVENTED_CONFORMANCE_FIXTURE"
        or value.get("fixture_id") != receipt.get("fixture_id")
        or value.get("prior_state") != "ISSUED"
        or value.get("event_type")
        not in {"CONSUMED", "REVOKED", "EXPIRED"}
        or not isinstance(value.get("event_id"), str)
        or not value.get("event_id")
        or not isinstance(value.get("actor_id"), str)
        or not value.get("actor_id")
        or value.get("resulting_state") != value.get("event_type")
        or value.get("duplicate_transition") is not False
    ):
        _issue(
            issues,
            code="RUN_BOUND_EVENT_STATE_INVALID",
            path="$",
            message="must be an invented one-way transition from ISSUED",
        )

    binding = value["receipt_binding"]
    effect = value["effect"]
    if (
        binding.get("receipt_id") != receipt.get("receipt_id")
        or binding.get("receipt_sha256") != canonical_json_sha256(receipt)
        or binding.get("run_id") != receipt.get("run_binding", {}).get("run_id")
    ):
        _issue(
            issues,
            code="RUN_BOUND_EVENT_BINDING_INVALID",
            path="$.receipt_binding",
            message="must bind the exact receipt and run",
        )
    try:
        observed_at = _parse_utc(value.get("observed_at_utc"))
        valid_from = _parse_utc(receipt["issuance"]["valid_from_utc"])
        valid_until = _parse_utc(receipt["issuance"]["valid_until_utc"])
    except (KeyError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="RUN_BOUND_EVENT_TIME_INVALID",
            path="$.observed_at_utc",
            message=str(exc),
        )
    else:
        event_type = value.get("event_type")
        fresh_transition = event_type in {"CONSUMED", "REVOKED"}
        if (fresh_transition and not (valid_from <= observed_at < valid_until)) or (
            event_type == "EXPIRED" and observed_at < valid_until
        ):
            _issue(
                issues,
                code="RUN_BOUND_EVENT_TIME_INVALID",
                path="$.observed_at_utc",
                message="transition time must match its freshness state",
            )

    expected_consumed = value.get("event_type") == "CONSUMED"
    expected_atomic = value.get("event_type") != "EXPIRED"
    if (
        value.get("atomic_claim_acquired") is not expected_atomic
        or effect.get("receipt_token_consumed") is not expected_consumed
        or any(
            effect.get(name) is not False
            for name in (
                "dataset_split_consumed",
                "activation_request_authorized",
                "execution_authorized",
                "retention_authorized",
                "event_persisted",
            )
        )
    ):
        _issue(
            issues,
            code="RUN_BOUND_EVENT_AUTHORITY_INVALID",
            path="$.effect",
            message="event may affect only the invented receipt token",
        )
    return ProtocolValidationReport(tuple(issues))


class InventedRunBoundPreflightLifecycle:
    """Thread-safe, in-memory lifecycle for one exact invented receipt."""

    def __init__(
        self,
        repo_root: Path,
        receipt: Mapping[str, Any],
        *,
        _validated_contract: (
            DevelopmentRunBoundPreflightConformanceContract | None
        ) = None,
    ) -> None:
        self._root = repo_root.resolve()
        report = validate_development_run_bound_preflight_receipt(
            receipt,
        )
        if not report.valid:
            rendered = "; ".join(issue.render() for issue in report.issues)
            raise RunBoundPreflightAuthorizationError(
                f"lifecycle receipt is invalid: {rendered}"
            )
        self._receipt = deepcopy(dict(receipt))
        self._contract = _validated_contract or (
            load_development_run_bound_preflight_conformance_contract(self._root)
        )
        expected = _invented_run_bound_receipt(self._root, self._contract)
        if receipt != expected:
            raise RunBoundPreflightAuthorizationError(
                "lifecycle receipt does not match the live frozen B0.19 fixture"
            )
        self._lock = threading.Lock()
        self._terminal_state: ReceiptEvaluationStatus | None = None
        self._event: dict[str, Any] | None = None

    @property
    def terminal_state(self) -> ReceiptEvaluationStatus | None:
        with self._lock:
            return self._terminal_state

    @property
    def event(self) -> dict[str, Any] | None:
        with self._lock:
            return deepcopy(self._event)

    def state_at(self, evaluated_at_utc: str) -> ReceiptEvaluationStatus:
        with self._lock:
            if self._terminal_state is not None:
                return self._terminal_state
        return evaluate_development_run_bound_preflight_receipt(
            self._receipt,
            evaluated_at_utc=evaluated_at_utc,
        )

    def _transition(
        self,
        *,
        event_id: str,
        actor_id: str,
        observed_at_utc: str,
        target: ReceiptEvaluationStatus,
    ) -> dict[str, Any]:
        if target not in {
            ReceiptEvaluationStatus.CONSUMED,
            ReceiptEvaluationStatus.REVOKED,
            ReceiptEvaluationStatus.EXPIRED,
        }:
            raise RunBoundPreflightAuthorizationError(
                "only terminal invented lifecycle transitions are allowed"
            )
        with self._lock:
            if self._terminal_state is not None:
                raise RunBoundPreflightAuthorizationError(
                    "invented receipt is already terminal; duplicate transition rejected"
                )
            freshness = evaluate_development_run_bound_preflight_receipt(
                self._receipt,
                evaluated_at_utc=observed_at_utc,
            )
            if target is ReceiptEvaluationStatus.EXPIRED:
                if freshness is not ReceiptEvaluationStatus.EXPIRED:
                    raise RunBoundPreflightAuthorizationError(
                        "expiration cannot be recorded before valid_until"
                    )
            elif freshness is not ReceiptEvaluationStatus.ISSUED:
                raise RunBoundPreflightAuthorizationError(
                    "receipt must be fresh and ISSUED for this transition"
                )
            if actor_id != self._contract.lifecycle_actor_id:
                raise RunBoundPreflightAuthorizationError(
                    "invented lifecycle actor does not match the frozen fixture"
                )
            event = _invented_lifecycle_event(
                self._receipt,
                fixture_id=self._contract.fixture_id,
                event_id=event_id,
                event_type=target,
                actor_id=actor_id,
                observed_at_utc=observed_at_utc,
            )
            report = validate_development_run_bound_preflight_lifecycle_event(
                event,
                receipt=self._receipt,
            )
            if not report.valid:
                rendered = "; ".join(issue.render() for issue in report.issues)
                raise RunBoundPreflightAuthorizationError(
                    f"invented lifecycle event failed validation: {rendered}"
                )
            self._terminal_state = target
            self._event = event
            return deepcopy(event)

    def consume_for_conformance(
        self,
        *,
        event_id: str,
        actor_id: str,
        observed_at_utc: str,
    ) -> dict[str, Any]:
        return self._transition(
            event_id=event_id,
            actor_id=actor_id,
            observed_at_utc=observed_at_utc,
            target=ReceiptEvaluationStatus.CONSUMED,
        )

    def revoke_for_conformance(
        self,
        *,
        event_id: str,
        actor_id: str,
        observed_at_utc: str,
    ) -> dict[str, Any]:
        return self._transition(
            event_id=event_id,
            actor_id=actor_id,
            observed_at_utc=observed_at_utc,
            target=ReceiptEvaluationStatus.REVOKED,
        )

    def record_expiration_for_conformance(
        self,
        *,
        event_id: str,
        actor_id: str,
        observed_at_utc: str,
    ) -> dict[str, Any]:
        return self._transition(
            event_id=event_id,
            actor_id=actor_id,
            observed_at_utc=observed_at_utc,
            target=ReceiptEvaluationStatus.EXPIRED,
        )


def run_development_run_bound_preflight_lifecycle_conformance(
    repo_root: Path,
) -> DevelopmentRunBoundPreflightConformanceResult:
    root = repo_root.resolve()
    contract = load_development_run_bound_preflight_conformance_contract(root)
    receipt = _invented_run_bound_receipt(root, contract)
    receipt_report = validate_development_run_bound_preflight_receipt(receipt)
    if not receipt_report.valid:
        rendered = "; ".join(
            issue.render() for issue in receipt_report.issues
        )
        raise RunBoundPreflightAuthorizationError(
            f"invented run-bound receipt failed validation: {rendered}"
        )
    before = evaluate_development_run_bound_preflight_receipt(
        receipt,
        evaluated_at_utc=contract.before_validity_utc,
    )
    fresh = evaluate_development_run_bound_preflight_receipt(
        receipt,
        evaluated_at_utc=contract.fresh_evaluation_utc,
    )
    expired = evaluate_development_run_bound_preflight_receipt(
        receipt,
        evaluated_at_utc=contract.expired_evaluation_utc,
    )

    consumed_lifecycle = InventedRunBoundPreflightLifecycle(
        root,
        receipt,
        _validated_contract=contract,
    )
    consumption_event = consumed_lifecycle.consume_for_conformance(
        event_id="b0-19-invented-consumption-event",
        actor_id=contract.lifecycle_actor_id,
        observed_at_utc=contract.fresh_evaluation_utc,
    )
    duplicate_rejected = False
    try:
        consumed_lifecycle.consume_for_conformance(
            event_id="b0-19-invented-duplicate-consumption-event",
            actor_id=contract.lifecycle_actor_id,
            observed_at_utc=contract.fresh_evaluation_utc,
        )
    except RunBoundPreflightAuthorizationError:
        duplicate_rejected = True

    revoked_lifecycle = InventedRunBoundPreflightLifecycle(
        root,
        receipt,
        _validated_contract=contract,
    )
    revocation_event = revoked_lifecycle.revoke_for_conformance(
        event_id="b0-19-invented-revocation-event",
        actor_id=contract.lifecycle_actor_id,
        observed_at_utc=contract.fresh_evaluation_utc,
    )
    expired_lifecycle = InventedRunBoundPreflightLifecycle(
        root,
        receipt,
        _validated_contract=contract,
    )
    expiration_event = expired_lifecycle.record_expiration_for_conformance(
        event_id="b0-19-invented-expiration-event",
        actor_id=contract.lifecycle_actor_id,
        observed_at_utc=contract.expired_evaluation_utc,
    )

    common: dict[str, Any] = {
        "schema_version": "0.1",
        "contract_id": contract.contract_id,
        "contract_sha256": file_sha256(
            root / RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH
        ),
        "status": (
            RunBoundPreflightConformanceStatus
            .INVENTED_LIFECYCLE_CONFORMANT_NO_ACTUAL_ISSUANCE
        ),
        "fixture_id": contract.fixture_id,
        "receipt_id": contract.receipt_id,
        "receipt_sha256": canonical_json_sha256(receipt),
        "before_validity_state": before,
        "fresh_state": fresh,
        "expired_state": expired,
        "consumed_state": ReceiptEvaluationStatus.CONSUMED,
        "consumption_event_sha256": canonical_json_sha256(consumption_event),
        "revoked_state": ReceiptEvaluationStatus.REVOKED,
        "revocation_event_sha256": canonical_json_sha256(revocation_event),
        "recorded_expiration_state": ReceiptEvaluationStatus.EXPIRED,
        "expiration_event_sha256": canonical_json_sha256(expiration_event),
        "duplicate_consumption_rejected": duplicate_rejected,
        "atomic_single_use_conformant": duplicate_rejected,
        "actual_receipt_issued": False,
        "receipt_or_event_persisted": False,
        "activation_request_authorized": False,
        "execution_authorized": False,
        "retention_authorized": False,
        "receipt_or_events_embedded": False,
        "remaining_blockers": contract.remaining_blockers,
        "development_split_consumed": False,
        "reserved_splits_consumed": False,
        "execution_ready": False,
        "evidence_class": contract.evidence_class,
        "scientific_claim_authority": contract.scientific_claim_authority,
    }
    provisional = DevelopmentRunBoundPreflightConformanceResult(
        **common,
        content_sha256="",
    )
    return DevelopmentRunBoundPreflightConformanceResult(
        **common,
        content_sha256=canonical_json_sha256(
            provisional._mapping(include_content_sha256=False)
        ),
    )
