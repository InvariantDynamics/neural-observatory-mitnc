"""B0.21 invented activation-transaction failure-path conformance.

The coordinator persists only deterministic invented records.  Its atomic start
record binds two *conformance* token-consumption records to an execution-start
record while explicitly stating that no actual receipt, authorization token,
execution, result, dataset split, or retention authority exists.  The only
allowed path records an authority-blocked failure and a no-result disposition.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
import json
import os
from pathlib import Path
import stat
import tempfile
from typing import Any

from .authenticated_activation import (
    build_invented_authenticated_activation_decision_envelope,
)
from .metrics import canonical_json_sha256
from .protocols import ProtocolIssue, ProtocolValidationReport, file_sha256
from .run_bound_preflight import (
    build_invented_development_run_bound_preflight_receipt,
)


ACTIVATION_TRANSACTION_CONFORMANCE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-activation-transaction-coordinator-conformance-v0.1.schema.json"
)
ACTIVATION_TRANSACTION_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-activation-transaction-v0.1.schema.json"
)
ACTIVATION_TRANSACTION_EVENT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-activation-transaction-event-v0.1.schema.json"
)
ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH = Path(
    "protocols/b0/"
    "development-activation-transaction-coordinator-conformance-v0.1.json"
)
ACTIVATION_TRANSACTION_CONFORMANCE_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-activation-transaction-coordinator-conformance-v0.1.schema.json"
)
ACTIVATION_TRANSACTION_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/development-activation-transaction-v0.1.schema.json"
)
ACTIVATION_TRANSACTION_EVENT_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/development-activation-transaction-event-v0.1.schema.json"
)
EXPECTED_ACTIVATION_TRANSACTION_CONFORMANCE_CANONICAL_SHA256 = (
    "4cc7d35a44ca001407446adca6e60048033a87e413a6a8876e8cd90711e212ea"
)

_BLOCKERS = (
    "run_bound_preflight_receipt_not_issued",
    "execution_authorization_not_granted",
    "result_retention_not_authorized",
)
_AUTHORITY = {
    "actual_receipt_issued": False,
    "actual_identity_verified": False,
    "actual_decision_effective": False,
    "execution_authorized": False,
    "retention_authorized": False,
    "development_split_consumed": False,
    "reserved_splits_consumed": False,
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


class ActivationTransactionAuthorizationError(ValueError):
    """Raised when the B0.21 invented-only transaction boundary is exceeded."""


class ActivationTransactionEventType(str, Enum):
    START_RECORDED = "START_RECORDED"
    FAILURE_RECORDED = "FAILURE_RECORDED"
    RETENTION_DISPOSITION_RECORDED = "RETENTION_DISPOSITION_RECORDED"


class ActivationTransactionConformanceStatus(str, Enum):
    INVENTED_FAILURE_PATH_CONFORMANT_NO_EXECUTION = (
        "INVENTED_FAILURE_PATH_CONFORMANT_NO_EXECUTION"
    )


@dataclass(frozen=True, slots=True)
class DevelopmentActivationTransactionContract:
    contract_id: str
    fixture_id: str
    transaction_id: str
    run_id: str
    receipt_id: str
    receipt_sha256: str
    envelope_id: str
    envelope_sha256: str
    token_id: str
    actor_id: str
    start_event_id: str
    failure_event_id: str
    disposition_event_id: str
    start_at_utc: str
    failure_at_utc: str
    disposition_at_utc: str
    transaction_filename: str
    start_event_filename: str
    failure_event_filename: str
    disposition_event_filename: str
    failure_code: str
    retention_disposition: str
    remaining_blockers: tuple[str, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class ActivationTransactionWriteReceipt:
    record_type: str
    destination: str
    content_sha256: str
    byte_count: int
    mode_octal: str
    atomic_no_clobber_publish: bool
    post_publish_verified: bool
    actual_execution_started: bool
    actual_result_persisted: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "record_type": self.record_type,
            "destination": self.destination,
            "content_sha256": self.content_sha256,
            "byte_count": self.byte_count,
            "mode_octal": self.mode_octal,
            "atomic_no_clobber_publish": self.atomic_no_clobber_publish,
            "post_publish_verified": self.post_publish_verified,
            "actual_execution_started": self.actual_execution_started,
            "actual_result_persisted": self.actual_result_persisted,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentActivationTransactionConformanceResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: ActivationTransactionConformanceStatus
    fixture_id: str
    transaction_sha256: str
    start_event_sha256: str
    failure_event_sha256: str
    disposition_event_sha256: str
    receipt_conformance_consumption_recorded: bool
    decision_token_conformance_consumption_recorded: bool
    execution_start_recorded: bool
    actual_execution_started: bool
    failure_recorded: bool
    retention_disposition: str
    actual_result_present: bool
    result_retained: bool
    execution_authorized: bool
    retention_authorized: bool
    remaining_blockers: tuple[str, ...]
    development_split_consumed: bool
    reserved_splits_consumed: bool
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
            "transaction_sha256": self.transaction_sha256,
            "start_event_sha256": self.start_event_sha256,
            "failure_event_sha256": self.failure_event_sha256,
            "disposition_event_sha256": self.disposition_event_sha256,
            "receipt_conformance_consumption_recorded": (
                self.receipt_conformance_consumption_recorded
            ),
            "decision_token_conformance_consumption_recorded": (
                self.decision_token_conformance_consumption_recorded
            ),
            "execution_start_recorded": self.execution_start_recorded,
            "actual_execution_started": self.actual_execution_started,
            "failure_recorded": self.failure_recorded,
            "retention_disposition": self.retention_disposition,
            "actual_result_present": self.actual_result_present,
            "result_retained": self.result_retained,
            "execution_authorized": self.execution_authorized,
            "retention_authorized": self.retention_authorized,
            "remaining_blockers": list(self.remaining_blockers),
            "development_split_consumed": self.development_split_consumed,
            "reserved_splits_consumed": self.reserved_splits_consumed,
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


def _content_sha256(value: Mapping[str, Any]) -> str:
    return canonical_json_sha256(
        {key: item for key, item in value.items() if key != "content_sha256"}
    )


def _canonical_json_bytes(value: Mapping[str, Any]) -> bytes:
    return (
        json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def validate_development_activation_transaction_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    """Validate the exact B0.21 contract and every bound file digest."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_TRANSACTION_CONTRACT_TYPE",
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
            code="ACTIVATION_TRANSACTION_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual != EXPECTED_ACTIVATION_TRANSACTION_CONFORMANCE_CANONICAL_SHA256:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.21 contract; "
                f"expected={EXPECTED_ACTIVATION_TRANSACTION_CONFORMANCE_CANONICAL_SHA256} "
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
                    code="ACTIVATION_TRANSACTION_BINDING_INVALID",
                    path=path,
                    message="must contain exactly path and sha256",
                )
                continue
            relative = binding.get("path")
            expected = binding.get("sha256")
            if not isinstance(relative, str) or not isinstance(expected, str):
                _issue(
                    issues,
                    code="ACTIVATION_TRANSACTION_BINDING_INVALID",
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
                    code="ACTIVATION_TRANSACTION_BINDING_OUTSIDE_REPOSITORY",
                    path=path,
                    message="bound path must remain inside repository",
                )
                continue
            try:
                observed = file_sha256(candidate)
            except OSError as exc:
                _issue(
                    issues,
                    code="ACTIVATION_TRANSACTION_BINDING_UNREADABLE",
                    path=path,
                    message=str(exc),
                )
                continue
            if observed != expected:
                _issue(
                    issues,
                    code="ACTIVATION_TRANSACTION_BINDING_DIGEST_MISMATCH",
                    path=path,
                    message=f"expected={expected} actual={observed}",
                )
    elif repo_root is not None:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_BINDINGS_INVALID",
            path="$.bindings",
            message="must be an object",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_activation_transaction_contract(
    repo_root: Path,
) -> DevelopmentActivationTransactionContract:
    root = repo_root.resolve()
    try:
        value = json.loads(
            (root / ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("cannot read B0.21 activation-transaction contract") from exc
    report = validate_development_activation_transaction_contract(
        value, repo_root=root
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.21 activation-transaction contract: {rendered}")
    fixture = value["invented_fixture"]
    effect = value["activation_effect"]
    return DevelopmentActivationTransactionContract(
        contract_id=value["contract_id"],
        fixture_id=fixture["fixture_id"],
        transaction_id=fixture["transaction_id"],
        run_id=fixture["run_id"],
        receipt_id=fixture["receipt_id"],
        receipt_sha256=fixture["receipt_sha256"],
        envelope_id=fixture["envelope_id"],
        envelope_sha256=fixture["envelope_sha256"],
        token_id=fixture["token_id"],
        actor_id=fixture["actor_id"],
        start_event_id=fixture["start_event_id"],
        failure_event_id=fixture["failure_event_id"],
        disposition_event_id=fixture["disposition_event_id"],
        start_at_utc=fixture["start_at_utc"],
        failure_at_utc=fixture["failure_at_utc"],
        disposition_at_utc=fixture["disposition_at_utc"],
        transaction_filename=fixture["transaction_filename"],
        start_event_filename=fixture["start_event_filename"],
        failure_event_filename=fixture["failure_event_filename"],
        disposition_event_filename=fixture["disposition_event_filename"],
        failure_code=fixture["failure_code"],
        retention_disposition=fixture["retention_disposition"],
        remaining_blockers=tuple(effect["remaining_B0_13_blockers_after_B0_21"]),
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _invented_transaction(
    contract: DevelopmentActivationTransactionContract,
) -> dict[str, Any]:
    value: dict[str, Any] = {
        "schema_uri": ACTIVATION_TRANSACTION_SCHEMA_URI,
        "schema_version": "0.1",
        "transaction_id": contract.transaction_id,
        "transaction_class": "INVENTED_ACTIVATION_TRANSACTION_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "run_id": contract.run_id,
        "receipt_binding": {
            "receipt_id": contract.receipt_id,
            "receipt_sha256": contract.receipt_sha256,
            "receipt_class": "INVENTED_CONFORMANCE_FIXTURE",
            "actual_receipt_issued": False,
        },
        "authenticated_decision_binding": {
            "envelope_id": contract.envelope_id,
            "envelope_sha256": contract.envelope_sha256,
            "token_id": contract.token_id,
            "envelope_class": (
                "INVENTED_AUTHENTICATED_DECISION_CONFORMANCE_FIXTURE"
            ),
            "actual_identity_verified": False,
            "actual_decision_effective": False,
        },
        "transaction_policy": {
            "initial_state": "PREPARED",
            "allowed_path": [
                "PREPARED",
                "START_RECORDED",
                "FAILURE_RECORDED",
                "RETENTION_DISPOSITION_RECORDED",
            ],
            "single_start_claim": True,
            "automatic_retry": False,
            "failure_path_only": True,
        },
        "authority": dict(_AUTHORITY),
        "claim_ceiling": dict(_CLAIM_CEILING),
    }
    value["content_sha256"] = _content_sha256(value)
    return value


def build_invented_activation_transaction(repo_root: Path) -> dict[str, Any]:
    """Build the exact invented B0.21 transaction after upstream binding checks."""

    root = repo_root.resolve()
    contract = load_development_activation_transaction_contract(root)
    receipt = build_invented_development_run_bound_preflight_receipt(root)
    envelope = build_invented_authenticated_activation_decision_envelope(root)
    if (
        receipt["receipt_id"] != contract.receipt_id
        or canonical_json_sha256(receipt) != contract.receipt_sha256
        or receipt["run_binding"]["run_id"] != contract.run_id
        or envelope["envelope_id"] != contract.envelope_id
        or canonical_json_sha256(envelope) != contract.envelope_sha256
        or envelope["authorization_token"]["token_id"] != contract.token_id
        or envelope["authorization_token"]["run_id"] != contract.run_id
    ):
        raise ActivationTransactionAuthorizationError(
            "B0.21 upstream invented receipt or decision envelope drifted"
        )
    value = _invented_transaction(contract)
    report = validate_invented_activation_transaction(value, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise AssertionError(f"invented B0.21 transaction is invalid: {rendered}")
    return value


def validate_invented_activation_transaction(
    value: Any, *, repo_root: Path
) -> ProtocolValidationReport:
    """Validate the exact transaction shape, lineage, and no-authority ceiling."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_TRANSACTION_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    try:
        contract = load_development_activation_transaction_contract(repo_root)
    except ValueError as exc:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_TRANSACTION_CONTRACT_INVALID",
                    path="$",
                    message=str(exc),
                ),
            )
        )
    expected = _invented_transaction(contract)
    try:
        actual_digest = _content_sha256(value)
    except (TypeError, ValueError) as exc:
        actual_digest = ""
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if value.get("content_sha256") != actual_digest:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_CONTENT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must match the canonical transaction content",
        )
    if dict(value) != expected:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_FIXTURE_MISMATCH",
            path="$",
            message="must equal the exact invented B0.21 transaction fixture",
        )
    return ProtocolValidationReport(tuple(issues))


def _resolve_external_store(store_root: Path, repo_root: Path) -> Path:
    if store_root.is_symlink():
        raise ActivationTransactionAuthorizationError(
            "B0.21 external store must not be a symbolic link"
        )
    root = store_root.resolve()
    repository = repo_root.resolve()
    if not root.exists() or not root.is_dir():
        raise ActivationTransactionAuthorizationError(
            "B0.21 external store must be an existing directory"
        )
    try:
        root.relative_to(repository)
    except ValueError:
        pass
    else:
        raise ActivationTransactionAuthorizationError(
            "B0.21 persistent records must remain outside the repository"
        )
    return root


def _atomic_publish_no_clobber(
    value: Mapping[str, Any], destination: Path
) -> ActivationTransactionWriteReceipt:
    payload = _canonical_json_bytes(value)
    temporary: Path | None = None
    published = False
    try:
        fd, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
        )
        temporary = Path(temporary_name)
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        os.link(temporary, destination)
        published = True
        directory_fd = os.open(destination.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        if destination.is_symlink() or not destination.is_file():
            raise OSError("published record is not a regular file")
        mode = stat.S_IMODE(destination.stat().st_mode)
        observed = destination.read_bytes()
        if mode != 0o600 or observed != payload:
            raise OSError("published record failed mode or byte verification")
        loaded = json.loads(observed.decode("utf-8"))
        if canonical_json_sha256(loaded) != canonical_json_sha256(value):
            raise OSError("published record failed digest verification")
    except FileExistsError as exc:
        raise ActivationTransactionAuthorizationError(
            f"B0.21 refuses to overwrite {destination.name}"
        ) from exc
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        if published:
            try:
                destination.unlink()
            except OSError:
                pass
        raise ActivationTransactionAuthorizationError(
            f"B0.21 atomic publication failed for {destination.name}: {exc}"
        ) from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass
            except OSError:
                pass
    return ActivationTransactionWriteReceipt(
        record_type=str(value.get("event_type", "TRANSACTION")),
        destination=str(destination),
        content_sha256=str(value["content_sha256"]),
        byte_count=len(payload),
        mode_octal="0600",
        atomic_no_clobber_publish=True,
        post_publish_verified=True,
        actual_execution_started=False,
        actual_result_persisted=False,
    )


def persist_invented_activation_transaction(
    value: Mapping[str, Any], store_root: Path, *, repo_root: Path
) -> ActivationTransactionWriteReceipt:
    """Persist the exact invented transaction outside Git without overwrite."""

    report = validate_invented_activation_transaction(value, repo_root=repo_root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ActivationTransactionAuthorizationError(
            f"B0.21 rejects invalid transaction: {rendered}"
        )
    contract = load_development_activation_transaction_contract(repo_root)
    root = _resolve_external_store(store_root, repo_root)
    return _atomic_publish_no_clobber(
        value, root / contract.transaction_filename
    )


def _load_record(path: Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise ActivationTransactionAuthorizationError(
            f"B0.21 expected a regular persisted record at {path.name}"
        )
    if stat.S_IMODE(path.stat().st_mode) != 0o600:
        raise ActivationTransactionAuthorizationError(
            f"B0.21 persisted record {path.name} must have mode 0600"
        )
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ActivationTransactionAuthorizationError(
            f"B0.21 cannot read persisted record {path.name}"
        ) from exc
    if not isinstance(value, dict):
        raise ActivationTransactionAuthorizationError(
            f"B0.21 persisted record {path.name} must be an object"
        )
    return value


def _expected_predecessor(
    event_type: ActivationTransactionEventType,
    contract: DevelopmentActivationTransactionContract,
    transaction: Mapping[str, Any],
) -> tuple[str, str, str]:
    if event_type is ActivationTransactionEventType.START_RECORDED:
        return (
            "TRANSACTION",
            contract.transaction_id,
            str(transaction["content_sha256"]),
        )
    start = _invented_transaction_event(
        ActivationTransactionEventType.START_RECORDED,
        contract,
        transaction,
    )
    if event_type is ActivationTransactionEventType.FAILURE_RECORDED:
        return (
            "START_EVENT",
            contract.start_event_id,
            str(start["content_sha256"]),
        )
    failure = _invented_transaction_event(
        ActivationTransactionEventType.FAILURE_RECORDED,
        contract,
        transaction,
    )
    return (
        "FAILURE_EVENT",
        contract.failure_event_id,
        str(failure["content_sha256"]),
    )


def _invented_transaction_event(
    event_type: ActivationTransactionEventType,
    contract: DevelopmentActivationTransactionContract,
    transaction: Mapping[str, Any],
) -> dict[str, Any]:
    states = {
        ActivationTransactionEventType.START_RECORDED: (
            contract.start_event_id,
            contract.start_at_utc,
            "PREPARED",
            "START_RECORDED",
        ),
        ActivationTransactionEventType.FAILURE_RECORDED: (
            contract.failure_event_id,
            contract.failure_at_utc,
            "START_RECORDED",
            "FAILURE_RECORDED",
        ),
        ActivationTransactionEventType.RETENTION_DISPOSITION_RECORDED: (
            contract.disposition_event_id,
            contract.disposition_at_utc,
            "FAILURE_RECORDED",
            "RETENTION_DISPOSITION_RECORDED",
        ),
    }
    event_id, observed_at, prior_state, resulting_state = states[event_type]
    predecessor_type, predecessor_id, predecessor_sha256 = _expected_predecessor(
        event_type,
        contract,
        transaction,
    )
    is_start = event_type is ActivationTransactionEventType.START_RECORDED
    is_failure_or_later = event_type is not ActivationTransactionEventType.START_RECORDED
    is_disposition = (
        event_type is ActivationTransactionEventType.RETENTION_DISPOSITION_RECORDED
    )
    value: dict[str, Any] = {
        "schema_uri": ACTIVATION_TRANSACTION_EVENT_SCHEMA_URI,
        "schema_version": "0.1",
        "event_id": event_id,
        "event_class": "INVENTED_ACTIVATION_TRANSACTION_EVENT_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "transaction_binding": {
            "transaction_id": contract.transaction_id,
            "transaction_sha256": transaction["content_sha256"],
            "run_id": contract.run_id,
        },
        "predecessor_binding": {
            "record_type": predecessor_type,
            "record_id": predecessor_id,
            "content_sha256": predecessor_sha256,
        },
        "event_type": event_type.value,
        "actor_id": contract.actor_id,
        "observed_at_utc": observed_at,
        "prior_state": prior_state,
        "resulting_state": resulting_state,
        "effect": {
            "receipt_conformance_consumption_recorded": is_start,
            "decision_token_conformance_consumption_recorded": is_start,
            "execution_start_recorded": is_start,
            "actual_execution_started": False,
            "failure_recorded": is_failure_or_later,
            "failure_code": contract.failure_code if is_failure_or_later else "NONE",
            "result_present": False,
            "retention_disposition": (
                contract.retention_disposition if is_disposition else "NOT_EVALUATED"
            ),
            "result_retained": False,
            "event_persisted": True,
            "execution_authorized": False,
            "retention_authorized": False,
            "dataset_split_consumed": False,
        },
    }
    value["content_sha256"] = _content_sha256(value)
    return value


def validate_invented_activation_transaction_event(
    value: Any,
    *,
    transaction: Mapping[str, Any],
    repo_root: Path,
) -> ProtocolValidationReport:
    """Validate an exact event and its deterministic predecessor binding."""

    issues: list[ProtocolIssue] = []
    transaction_report = validate_invented_activation_transaction(
        transaction, repo_root=repo_root
    )
    if not transaction_report.valid:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_EVENT_TRANSACTION_INVALID",
            path="$.transaction_binding",
            message="bound transaction must be the exact B0.21 fixture",
        )
        return ProtocolValidationReport(tuple(issues))
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_TRANSACTION_EVENT_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    try:
        event_type = ActivationTransactionEventType(value.get("event_type"))
    except (TypeError, ValueError):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="ACTIVATION_TRANSACTION_EVENT_CLASS_INVALID",
                    path="$.event_type",
                    message="must be one of the three frozen B0.21 events",
                ),
            )
        )
    contract = load_development_activation_transaction_contract(repo_root)
    expected = _invented_transaction_event(event_type, contract, transaction)
    try:
        actual_digest = _content_sha256(value)
    except (TypeError, ValueError) as exc:
        actual_digest = ""
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_EVENT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if value.get("content_sha256") != actual_digest:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_EVENT_CONTENT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must match the canonical event content",
        )
    if dict(value) != expected:
        _issue(
            issues,
            code="ACTIVATION_TRANSACTION_EVENT_FIXTURE_MISMATCH",
            path="$",
            message="must equal the exact ordered invented B0.21 event",
        )
    return ProtocolValidationReport(tuple(issues))


def record_invented_activation_transaction_event(
    store_root: Path,
    *,
    repo_root: Path,
    event_type: ActivationTransactionEventType,
    actor_id: str,
    observed_at_utc: str,
) -> ActivationTransactionWriteReceipt:
    """Atomically record one exact next event in the invented failure path."""

    if not isinstance(event_type, ActivationTransactionEventType):
        raise ActivationTransactionAuthorizationError(
            "B0.21 rejects an unknown transaction event type"
        )
    contract = load_development_activation_transaction_contract(repo_root)
    root = _resolve_external_store(store_root, repo_root)
    transaction = _load_record(root / contract.transaction_filename)
    report = validate_invented_activation_transaction(
        transaction, repo_root=repo_root
    )
    if not report.valid:
        raise ActivationTransactionAuthorizationError(
            "B0.21 persisted transaction failed exact validation"
        )
    expected_actor_time = {
        ActivationTransactionEventType.START_RECORDED: contract.start_at_utc,
        ActivationTransactionEventType.FAILURE_RECORDED: contract.failure_at_utc,
        ActivationTransactionEventType.RETENTION_DISPOSITION_RECORDED: (
            contract.disposition_at_utc
        ),
    }
    if actor_id != contract.actor_id or observed_at_utc != expected_actor_time[event_type]:
        raise ActivationTransactionAuthorizationError(
            "B0.21 rejects actor substitution or timestamp drift"
        )

    start_path = root / contract.start_event_filename
    failure_path = root / contract.failure_event_filename
    disposition_path = root / contract.disposition_event_filename
    if event_type is ActivationTransactionEventType.START_RECORDED:
        if failure_path.exists() or disposition_path.exists():
            raise ActivationTransactionAuthorizationError(
                "B0.21 rejects start after a later event"
            )
        destination = start_path
    elif event_type is ActivationTransactionEventType.FAILURE_RECORDED:
        start = _load_record(start_path)
        start_report = validate_invented_activation_transaction_event(
            start, transaction=transaction, repo_root=repo_root
        )
        if not start_report.valid or start["event_type"] != "START_RECORDED":
            raise ActivationTransactionAuthorizationError(
                "B0.21 failure requires the exact start predecessor"
            )
        if disposition_path.exists():
            raise ActivationTransactionAuthorizationError(
                "B0.21 rejects failure after disposition"
            )
        destination = failure_path
    else:
        start = _load_record(start_path)
        failure = _load_record(failure_path)
        start_report = validate_invented_activation_transaction_event(
            start, transaction=transaction, repo_root=repo_root
        )
        failure_report = validate_invented_activation_transaction_event(
            failure, transaction=transaction, repo_root=repo_root
        )
        if (
            not start_report.valid
            or not failure_report.valid
            or start["event_type"] != "START_RECORDED"
            or failure["event_type"] != "FAILURE_RECORDED"
        ):
            raise ActivationTransactionAuthorizationError(
                "B0.21 disposition requires exact start and failure predecessors"
            )
        destination = disposition_path

    event = _invented_transaction_event(event_type, contract, transaction)
    event_report = validate_invented_activation_transaction_event(
        event, transaction=transaction, repo_root=repo_root
    )
    if not event_report.valid:
        rendered = "; ".join(issue.render() for issue in event_report.issues)
        raise AssertionError(f"invented B0.21 event is invalid: {rendered}")
    return _atomic_publish_no_clobber(event, destination)


def run_development_activation_transaction_conformance(
    repo_root: Path, store_root: Path
) -> DevelopmentActivationTransactionConformanceResult:
    """Persist and validate the exact invented B0.21 failure-path sequence."""

    root = repo_root.resolve()
    contract = load_development_activation_transaction_contract(root)
    transaction = build_invented_activation_transaction(root)
    persist_invented_activation_transaction(transaction, store_root, repo_root=root)
    start_receipt = record_invented_activation_transaction_event(
        store_root,
        repo_root=root,
        event_type=ActivationTransactionEventType.START_RECORDED,
        actor_id=contract.actor_id,
        observed_at_utc=contract.start_at_utc,
    )
    failure_receipt = record_invented_activation_transaction_event(
        store_root,
        repo_root=root,
        event_type=ActivationTransactionEventType.FAILURE_RECORDED,
        actor_id=contract.actor_id,
        observed_at_utc=contract.failure_at_utc,
    )
    disposition_receipt = record_invented_activation_transaction_event(
        store_root,
        repo_root=root,
        event_type=ActivationTransactionEventType.RETENTION_DISPOSITION_RECORDED,
        actor_id=contract.actor_id,
        observed_at_utc=contract.disposition_at_utc,
    )
    fields: dict[str, Any] = {
        "schema_version": "0.1",
        "contract_id": contract.contract_id,
        "contract_sha256": file_sha256(
            root / ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH
        ),
        "status": ActivationTransactionConformanceStatus.INVENTED_FAILURE_PATH_CONFORMANT_NO_EXECUTION,
        "fixture_id": contract.fixture_id,
        "transaction_sha256": transaction["content_sha256"],
        "start_event_sha256": start_receipt.content_sha256,
        "failure_event_sha256": failure_receipt.content_sha256,
        "disposition_event_sha256": disposition_receipt.content_sha256,
        "receipt_conformance_consumption_recorded": True,
        "decision_token_conformance_consumption_recorded": True,
        "execution_start_recorded": True,
        "actual_execution_started": False,
        "failure_recorded": True,
        "retention_disposition": contract.retention_disposition,
        "actual_result_present": False,
        "result_retained": False,
        "execution_authorized": False,
        "retention_authorized": False,
        "remaining_blockers": contract.remaining_blockers,
        "development_split_consumed": False,
        "reserved_splits_consumed": False,
        "evidence_class": contract.evidence_class,
        "scientific_claim_authority": contract.scientific_claim_authority,
    }
    digest_fields = dict(fields)
    digest_fields["status"] = fields["status"].value
    digest_fields["remaining_blockers"] = list(contract.remaining_blockers)
    return DevelopmentActivationTransactionConformanceResult(
        **fields,
        content_sha256=canonical_json_sha256(digest_fields),
    )
