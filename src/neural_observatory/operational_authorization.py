"""B0.22 operational-authorization workflow design and readiness assessment.

This module validates a frozen design contract and reports its unresolved human
decisions.  It deliberately has no identity adapter, credential input,
decision signer, receipt issuer, persistence writer, pilot executor, result
retention operation, or dataset access path.  A schema-valid future decision is
not authority unless separately authenticated, signed, scoped, fresh, and
verified by implementation outside this design-only slice.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path
from typing import Any

from .metrics import canonical_json_sha256
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    SplitRole,
    file_sha256,
    load_b0_records,
)


OPERATIONAL_AUTHORIZATION_DESIGN_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-operational-authorization-workflow-design-v0.1.schema.json"
)
OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-operational-authorization-decision-v0.1.schema.json"
)
OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH = Path(
    "protocols/b0/"
    "development-operational-authorization-workflow-design-v0.1.json"
)
OPERATIONAL_AUTHORIZATION_DESIGN_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-operational-authorization-workflow-design-v0.1.schema.json"
)
OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-operational-authorization-decision-v0.1.schema.json"
)
EXPECTED_OPERATIONAL_AUTHORIZATION_DESIGN_CANONICAL_SHA256 = (
    "f70848b3b2f76900103f2b5367659023c604a8292dfab47af8f2756b4363505e"
)


class OperationalAuthorizationReadinessStatus(str, Enum):
    DECISION_REQUIRED = "DECISION_REQUIRED"


@dataclass(frozen=True, slots=True)
class DevelopmentOperationalAuthorizationDesign:
    contract_id: str
    decision_class: str
    decision_schema_uri: str
    decision_record_storage: str
    issuer_subject: str
    revoker_subject: str
    runner_subject: str
    issuer_and_revoker_must_be_distinct: bool
    identity_provider: str
    minimum_assurance: str
    maximum_authentication_age_seconds: int
    identity_adapter_implemented: bool
    candidate_split_role: str
    allowed_development_seed_ids: tuple[int, ...]
    approved_development_seed_ids: tuple[int, ...]
    output_root: str
    execution_authorized: bool
    retention_authorized: bool
    retention_policy: str
    automatic_retry_authorized: bool
    ambiguous_commit_action: str
    readiness_status: OperationalAuthorizationReadinessStatus
    unresolved_decisions: tuple[str, ...]
    operational_blockers: tuple[str, ...]
    task_level_authorization_recorded: bool
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class DevelopmentOperationalAuthorizationReadiness:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: OperationalAuthorizationReadinessStatus
    decision_schema_uri: str
    approved_decision_present: bool
    named_roles_designated: bool
    identity_provider_selected: bool
    identity_adapter_implemented: bool
    candidate_split_role: str
    approved_development_seed_ids: tuple[int, ...]
    output_root_designated: bool
    failure_policy_approved: bool
    evidence_package_policy_approved: bool
    task_level_authorization_recorded: bool
    actual_run_bound_receipt_issued: bool
    execution_authorized: bool
    retention_authorized: bool
    execution_ready: bool
    development_split_consumed: bool
    reserved_splits_consumed: bool
    unresolved_decisions: tuple[str, ...]
    operational_blockers: tuple[str, ...]
    evidence_class: str
    scientific_claim_authority: str
    content_sha256: str

    def _mapping(self, *, include_content_sha256: bool) -> dict[str, Any]:
        value: dict[str, Any] = {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "decision_schema_uri": self.decision_schema_uri,
            "approved_decision_present": self.approved_decision_present,
            "named_roles_designated": self.named_roles_designated,
            "identity_provider_selected": self.identity_provider_selected,
            "identity_adapter_implemented": self.identity_adapter_implemented,
            "candidate_split_role": self.candidate_split_role,
            "approved_development_seed_ids": list(
                self.approved_development_seed_ids
            ),
            "output_root_designated": self.output_root_designated,
            "failure_policy_approved": self.failure_policy_approved,
            "evidence_package_policy_approved": (
                self.evidence_package_policy_approved
            ),
            "task_level_authorization_recorded": (
                self.task_level_authorization_recorded
            ),
            "actual_run_bound_receipt_issued": (
                self.actual_run_bound_receipt_issued
            ),
            "execution_authorized": self.execution_authorized,
            "retention_authorized": self.retention_authorized,
            "execution_ready": self.execution_ready,
            "development_split_consumed": self.development_split_consumed,
            "reserved_splits_consumed": self.reserved_splits_consumed,
            "unresolved_decisions": list(self.unresolved_decisions),
            "operational_blockers": list(self.operational_blockers),
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }
        if include_content_sha256:
            value["content_sha256"] = self.content_sha256
        return value

    def as_mapping(self) -> dict[str, Any]:
        return self._mapping(include_content_sha256=True)


def _issue(
    issues: list[ProtocolIssue], *, code: str, path: str, message: str
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def validate_development_operational_authorization_design(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    """Validate the exact B0.22 workflow design and bound artifact bytes."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="OPERATIONAL_AUTHORIZATION_DESIGN_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    try:
        actual = canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        actual = ""
        _issue(
            issues,
            code="OPERATIONAL_AUTHORIZATION_DESIGN_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual != EXPECTED_OPERATIONAL_AUTHORIZATION_DESIGN_CANONICAL_SHA256:
        _issue(
            issues,
            code="OPERATIONAL_AUTHORIZATION_DESIGN_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.22 design; "
                f"expected={EXPECTED_OPERATIONAL_AUTHORIZATION_DESIGN_CANONICAL_SHA256} "
                f"actual={actual}"
            ),
        )

    bindings = value.get("bindings")
    if repo_root is not None and isinstance(bindings, Mapping):
        root = repo_root.resolve()
        for name, binding in bindings.items():
            path = f"$.bindings.{name}"
            if not isinstance(binding, Mapping) or set(binding) != {"path", "sha256"}:
                _issue(
                    issues,
                    code="OPERATIONAL_AUTHORIZATION_BINDING_INVALID",
                    path=path,
                    message="must contain exactly path and sha256",
                )
                continue
            relative = binding.get("path")
            expected = binding.get("sha256")
            if not isinstance(relative, str) or not isinstance(expected, str):
                _issue(
                    issues,
                    code="OPERATIONAL_AUTHORIZATION_BINDING_INVALID",
                    path=path,
                    message="path and sha256 must be strings",
                )
                continue
            candidate = (root / relative).resolve()
            try:
                candidate.relative_to(root)
            except ValueError:
                _issue(
                    issues,
                    code="OPERATIONAL_AUTHORIZATION_BINDING_OUTSIDE_REPOSITORY",
                    path=path,
                    message="bound path must remain inside repository",
                )
                continue
            try:
                observed = file_sha256(candidate)
            except OSError as exc:
                _issue(
                    issues,
                    code="OPERATIONAL_AUTHORIZATION_BINDING_UNREADABLE",
                    path=path,
                    message=str(exc),
                )
                continue
            if observed != expected:
                _issue(
                    issues,
                    code="OPERATIONAL_AUTHORIZATION_BINDING_DIGEST_MISMATCH",
                    path=path,
                    message=f"expected={expected} actual={observed}",
                )
    elif repo_root is not None:
        _issue(
            issues,
            code="OPERATIONAL_AUTHORIZATION_BINDINGS_INVALID",
            path="$.bindings",
            message="must be an object",
        )
    return ProtocolValidationReport(tuple(issues))


def load_development_operational_authorization_design(
    repo_root: Path,
) -> DevelopmentOperationalAuthorizationDesign:
    root = repo_root.resolve()
    try:
        value = json.loads(
            (root / OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("cannot read B0.22 operational-authorization design") from exc
    report = validate_development_operational_authorization_design(
        value, repo_root=root
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.22 operational-authorization design: {rendered}")
    surface = value["decision_surface"]
    roles = value["role_policy"]
    identity = value["identity_policy"]
    scope = value["scope_policy"]
    approval = value["approval_policy"]
    gate = value["current_gate"]
    return DevelopmentOperationalAuthorizationDesign(
        contract_id=value["contract_id"],
        decision_class=surface["decision_class"],
        decision_schema_uri=surface["decision_schema_uri"],
        decision_record_storage=surface["decision_record_storage"],
        issuer_subject=roles["issuer_subject"],
        revoker_subject=roles["revoker_subject"],
        runner_subject=roles["runner_subject"],
        issuer_and_revoker_must_be_distinct=roles[
            "issuer_and_revoker_must_be_distinct"
        ],
        identity_provider=identity["identity_provider"],
        minimum_assurance=identity["minimum_assurance"],
        maximum_authentication_age_seconds=identity[
            "maximum_authentication_age_seconds"
        ],
        identity_adapter_implemented=identity["identity_adapter_implemented"],
        candidate_split_role=scope["candidate_split_role"],
        allowed_development_seed_ids=tuple(scope["allowed_development_seed_ids"]),
        approved_development_seed_ids=tuple(
            scope["approved_development_seed_ids"]
        ),
        output_root=scope["output_root"],
        execution_authorized=approval["execution_authorized"],
        retention_authorized=approval["retention_authorized"],
        retention_policy=approval["retention_policy"],
        automatic_retry_authorized=approval["automatic_retry_authorized"],
        ambiguous_commit_action=value["failure_policy"][
            "ambiguous_commit_action"
        ],
        readiness_status=OperationalAuthorizationReadinessStatus(
            gate["readiness_status"]
        ),
        unresolved_decisions=tuple(gate["unresolved_decisions"]),
        operational_blockers=tuple(gate["operational_blockers"]),
        task_level_authorization_recorded=gate[
            "task_level_authorization_recorded"
        ],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def assess_development_operational_authorization_readiness(
    repo_root: Path,
) -> DevelopmentOperationalAuthorizationReadiness:
    """Return a deterministic negative readiness assessment without side effects."""

    root = repo_root.resolve()
    design = load_development_operational_authorization_design(root)
    _, split_manifest = load_b0_records(root)
    partitions = dict(split_manifest.partitions)
    development_consumed = partitions[SplitRole.DEVELOPMENT].consumed
    reserved_consumed = any(
        partition.consumed
        for role, partition in partitions.items()
        if role is not SplitRole.DEVELOPMENT
    )
    fields: dict[str, Any] = {
        "schema_version": "0.1",
        "contract_id": design.contract_id,
        "contract_sha256": EXPECTED_OPERATIONAL_AUTHORIZATION_DESIGN_CANONICAL_SHA256,
        "status": design.readiness_status,
        "decision_schema_uri": design.decision_schema_uri,
        "approved_decision_present": False,
        "named_roles_designated": False,
        "identity_provider_selected": False,
        "identity_adapter_implemented": design.identity_adapter_implemented,
        "candidate_split_role": design.candidate_split_role,
        "approved_development_seed_ids": design.approved_development_seed_ids,
        "output_root_designated": False,
        "failure_policy_approved": False,
        "evidence_package_policy_approved": False,
        "task_level_authorization_recorded": (
            design.task_level_authorization_recorded
        ),
        "actual_run_bound_receipt_issued": False,
        "execution_authorized": design.execution_authorized,
        "retention_authorized": design.retention_authorized,
        "execution_ready": False,
        "development_split_consumed": development_consumed,
        "reserved_splits_consumed": reserved_consumed,
        "unresolved_decisions": design.unresolved_decisions,
        "operational_blockers": design.operational_blockers,
        "evidence_class": design.evidence_class,
        "scientific_claim_authority": design.scientific_claim_authority,
    }
    digest_fields = dict(fields)
    digest_fields["status"] = design.readiness_status.value
    digest_fields["approved_development_seed_ids"] = list(
        design.approved_development_seed_ids
    )
    digest_fields["unresolved_decisions"] = list(design.unresolved_decisions)
    digest_fields["operational_blockers"] = list(design.operational_blockers)
    return DevelopmentOperationalAuthorizationReadiness(
        **fields,
        content_sha256=canonical_json_sha256(digest_fields),
    )
