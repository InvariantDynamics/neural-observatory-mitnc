"""B0.20 invented authenticated decision persistence conformance.

This module deliberately uses a public, invented HMAC key fixture. It proves
only deterministic integrity checking, external no-clobber persistence, and a
single-use persisted token lifecycle. It does not authenticate a person, issue
an actual activation decision, grant execution or retention authority, consume
a dataset split, or create scientific evidence.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import hmac
import json
import os
from pathlib import Path
import tempfile
from typing import Any

from .activation import (
    ACTIVATION_DECISION_SCHEMA_URI,
    build_invented_development_activation_decision,
    build_invented_development_activation_request,
)
from .metrics import canonical_json_sha256
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
)
from .run_bound_preflight import (
    RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI,
    build_invented_development_run_bound_preflight_receipt,
)


AUTHENTICATED_DECISION_CONFORMANCE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-authenticated-activation-decision-conformance-v0.1.schema.json"
)
AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-authenticated-activation-decision-envelope-v0.1.schema.json"
)
AUTHENTICATED_DECISION_EVENT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-authenticated-activation-decision-lifecycle-event-v0.1.schema.json"
)
AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH = Path(
    "protocols/b0/"
    "development-authenticated-activation-decision-conformance-v0.1.json"
)
AUTHENTICATED_DECISION_CONFORMANCE_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-authenticated-activation-decision-conformance-v0.1.schema.json"
)
AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-authenticated-activation-decision-envelope-v0.1.schema.json"
)
AUTHENTICATED_DECISION_EVENT_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/"
    "development-authenticated-activation-decision-lifecycle-event-v0.1.schema.json"
)
EXPECTED_AUTHENTICATED_DECISION_CONFORMANCE_CANONICAL_SHA256 = (
    "a5ef0e9f6a63e0ce34edc5bce047dd317c858725743d6fa0cef9e2d60b470c5f"
)

# Public test material by design: this is not a secret and must never be
# accepted as an actual credential.
PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET = (
    b"b0.20-public-invented-test-key-material-not-a-secret-v0.1"
)

_BLOCKERS = (
    "run_bound_preflight_receipt_not_issued",
    "execution_authorization_not_granted",
    "result_retention_not_authorized",
)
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
_AUTHORITY = {
    "actual_activation_decision_issued": False,
    "actual_activation_decision_effective": False,
    "actual_run_bound_receipt_issued": False,
    "execution_authorized": False,
    "retention_authorized": False,
    "development_split_consumed": False,
    "reserved_splits_consumed": False,
}


class AuthenticatedDecisionAuthorizationError(ValueError):
    """Raised when B0.20 invented-only authority is exceeded."""


class AuthenticatedDecisionLifecycleState(str, Enum):
    PERSISTED_UNUSED = "PERSISTED_UNUSED"
    CONSUMED = "CONSUMED"
    REVOKED = "REVOKED"
    EXPIRED = "EXPIRED"


class AuthenticatedDecisionConformanceStatus(str, Enum):
    INVENTED_AUTHENTICATED_PERSISTENCE_AND_SINGLE_USE_CONFORMANT = (
        "INVENTED_AUTHENTICATED_PERSISTENCE_AND_SINGLE_USE_CONFORMANT"
    )


@dataclass(frozen=True, slots=True)
class DevelopmentAuthenticatedDecisionConformanceContract:
    contract_id: str
    fixture_id: str
    envelope_id: str
    decision_id: str
    decision_sha256: str
    run_bound_receipt_id: str
    run_bound_receipt_sha256: str
    run_id: str
    claimed_operator_id: str
    lifecycle_actor_id: str
    credential_id: str
    key_id: str
    key_fingerprint_sha256: str
    token_id: str
    authenticated_at_utc: str
    valid_from_utc: str
    valid_until_utc: str
    consumed_at_utc: str
    revoked_at_utc: str
    envelope_filename: str
    terminal_event_filename: str
    remaining_blockers: tuple[str, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class AuthenticatedDecisionPersistenceReceipt:
    fixture_id: str
    destination: str
    envelope_sha256: str
    byte_count: int
    mode_octal: str
    atomic_no_clobber_publish: bool
    post_publish_verified: bool
    actual_decision_persisted: bool
    evidence_class: str
    scientific_claim_ready: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "fixture_id": self.fixture_id,
            "destination": self.destination,
            "envelope_sha256": self.envelope_sha256,
            "byte_count": self.byte_count,
            "mode_octal": self.mode_octal,
            "atomic_no_clobber_publish": self.atomic_no_clobber_publish,
            "post_publish_verified": self.post_publish_verified,
            "actual_decision_persisted": self.actual_decision_persisted,
            "evidence_class": self.evidence_class,
            "scientific_claim_ready": self.scientific_claim_ready,
        }


@dataclass(frozen=True, slots=True)
class AuthenticatedDecisionLifecycleReceipt:
    fixture_id: str
    terminal_event_destination: str
    event_type: AuthenticatedDecisionLifecycleState
    event_sha256: str
    atomic_claim_acquired: bool
    post_publish_verified: bool
    conformance_token_consumed: bool
    actual_execution_authorized: bool
    dataset_split_consumed: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "fixture_id": self.fixture_id,
            "terminal_event_destination": self.terminal_event_destination,
            "event_type": self.event_type.value,
            "event_sha256": self.event_sha256,
            "atomic_claim_acquired": self.atomic_claim_acquired,
            "post_publish_verified": self.post_publish_verified,
            "conformance_token_consumed": self.conformance_token_consumed,
            "actual_execution_authorized": self.actual_execution_authorized,
            "dataset_split_consumed": self.dataset_split_consumed,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentAuthenticatedDecisionConformanceResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: AuthenticatedDecisionConformanceStatus
    fixture_id: str
    envelope_sha256: str
    mac_verified: bool
    envelope_persisted: bool
    persistence_no_clobber_conformant: bool
    consumed_event_persisted: bool
    revoked_event_persisted: bool
    persistent_single_use_conformant: bool
    actual_identity_verified: bool
    actual_decision_issued: bool
    execution_authorized: bool
    retention_authorized: bool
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
            "envelope_sha256": self.envelope_sha256,
            "mac_verified": self.mac_verified,
            "envelope_persisted": self.envelope_persisted,
            "persistence_no_clobber_conformant": (
                self.persistence_no_clobber_conformant
            ),
            "consumed_event_persisted": self.consumed_event_persisted,
            "revoked_event_persisted": self.revoked_event_persisted,
            "persistent_single_use_conformant": (
                self.persistent_single_use_conformant
            ),
            "actual_identity_verified": self.actual_identity_verified,
            "actual_decision_issued": self.actual_decision_issued,
            "execution_authorized": self.execution_authorized,
            "retention_authorized": self.retention_authorized,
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


def _parse_utc(value: Any) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("must be a UTC timestamp ending in Z")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise ValueError("must be a UTC timestamp")
    return parsed


def _content_sha256(value: Mapping[str, Any]) -> str:
    return canonical_json_sha256(
        {key: item for key, item in value.items() if key != "content_sha256"}
    )


def _signed_payload_sha256(value: Mapping[str, Any]) -> str:
    return canonical_json_sha256(
        {
            key: item
            for key, item in value.items()
            if key not in {"signed_payload_sha256", "mac_sha256", "content_sha256"}
        }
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


def validate_development_authenticated_decision_conformance_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate the frozen B0.20 contract and its exact file bindings."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="AUTHENTICATED_DECISION_CONTRACT_TYPE",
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
            code="AUTHENTICATED_DECISION_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual != EXPECTED_AUTHENTICATED_DECISION_CONFORMANCE_CANONICAL_SHA256:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.20 contract; "
                f"expected={EXPECTED_AUTHENTICATED_DECISION_CONFORMANCE_CANONICAL_SHA256} "
                f"actual={actual}"
            ),
        )

    if repo_root is not None and isinstance(value.get("bindings"), Mapping):
        root = repo_root.resolve()
        for name, binding in value["bindings"].items():
            if not isinstance(binding, Mapping):
                _issue(
                    issues,
                    code="AUTHENTICATED_DECISION_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must be an artifact binding",
                )
                continue
            path = binding.get("path")
            expected_sha = binding.get("sha256")
            if not isinstance(path, str) or not isinstance(expected_sha, str):
                _issue(
                    issues,
                    code="AUTHENTICATED_DECISION_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must contain path and sha256 strings",
                )
                continue
            artifact = root / path
            try:
                artifact.relative_to(root)
                actual_sha = file_sha256(artifact)
            except (OSError, ValueError) as exc:
                _issue(
                    issues,
                    code="AUTHENTICATED_DECISION_BINDING_UNREADABLE",
                    path=f"$.bindings.{name}",
                    message=str(exc),
                )
            else:
                if actual_sha != expected_sha:
                    _issue(
                        issues,
                        code="AUTHENTICATED_DECISION_BINDING_DRIFT",
                        path=f"$.bindings.{name}.sha256",
                        message=f"expected={expected_sha} actual={actual_sha}",
                    )
    return ProtocolValidationReport(tuple(issues))


def load_development_authenticated_decision_conformance_contract(
    repo_root: Path,
) -> DevelopmentAuthenticatedDecisionConformanceContract:
    root = repo_root.resolve()
    try:
        value = json.loads(
            (root / AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("cannot read B0.20 authenticated-decision contract") from exc
    report = validate_development_authenticated_decision_conformance_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.20 authenticated-decision contract: {rendered}")
    fixture = value["invented_fixture"]
    effect = value["activation_effect"]
    return DevelopmentAuthenticatedDecisionConformanceContract(
        contract_id=value["contract_id"],
        fixture_id=fixture["fixture_id"],
        envelope_id=fixture["envelope_id"],
        decision_id=fixture["decision_id"],
        decision_sha256=fixture["decision_sha256"],
        run_bound_receipt_id=fixture["run_bound_receipt_id"],
        run_bound_receipt_sha256=fixture["run_bound_receipt_sha256"],
        run_id=fixture["run_id"],
        claimed_operator_id=fixture["claimed_operator_id"],
        lifecycle_actor_id=fixture["lifecycle_actor_id"],
        credential_id=fixture["credential_id"],
        key_id=fixture["key_id"],
        key_fingerprint_sha256=fixture["key_fingerprint_sha256"],
        token_id=fixture["token_id"],
        authenticated_at_utc=fixture["authenticated_at_utc"],
        valid_from_utc=fixture["valid_from_utc"],
        valid_until_utc=fixture["valid_until_utc"],
        consumed_at_utc=fixture["consumed_at_utc"],
        revoked_at_utc=fixture["revoked_at_utc"],
        envelope_filename=fixture["envelope_filename"],
        terminal_event_filename=fixture["terminal_event_filename"],
        remaining_blockers=tuple(effect["remaining_B0_13_blockers_after_B0_20"]),
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _assert_public_invented_key(
    key: bytes,
    contract: DevelopmentAuthenticatedDecisionConformanceContract,
) -> None:
    if not isinstance(key, bytes):
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 key fixture must be bytes"
        )
    fingerprint = hashlib.sha256(key).hexdigest()
    if not hmac.compare_digest(fingerprint, contract.key_fingerprint_sha256):
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 rejects an unbound or incorrect invented test key"
        )
    if not hmac.compare_digest(key, PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET):
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 accepts only the public invented non-secret key fixture"
        )


def _invented_authenticated_decision_envelope(
    repo_root: Path,
    contract: DevelopmentAuthenticatedDecisionConformanceContract,
    *,
    key: bytes,
    verify_upstream: bool,
) -> dict[str, Any]:
    _assert_public_invented_key(key, contract)
    if verify_upstream:
        request = build_invented_development_activation_request(repo_root)
        decision = build_invented_development_activation_decision(repo_root, request)
        receipt = build_invented_development_run_bound_preflight_receipt(repo_root)
        if (
            decision["decision_id"] != contract.decision_id
            or canonical_json_sha256(decision) != contract.decision_sha256
            or receipt["receipt_id"] != contract.run_bound_receipt_id
            or canonical_json_sha256(receipt) != contract.run_bound_receipt_sha256
            or receipt["run_binding"]["run_id"] != contract.run_id
        ):
            raise AuthenticatedDecisionAuthorizationError(
                "B0.20 upstream invented activation or receipt fixture drifted"
            )

    value: dict[str, Any] = {
        "schema_uri": AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_URI,
        "schema_version": "0.1",
        "envelope_id": contract.envelope_id,
        "envelope_class": "INVENTED_AUTHENTICATED_DECISION_CONFORMANCE_FIXTURE",
        "fixture_id": contract.fixture_id,
        "decision_binding": {
            "schema_uri": ACTIVATION_DECISION_SCHEMA_URI,
            "decision_id": contract.decision_id,
            "decision_sha256": contract.decision_sha256,
            "decision_class": "INVENTED_CONFORMANCE_FIXTURE",
            "decision_status": "CONFORMANCE_ONLY_NOT_ISSUED",
            "decision_effective": False,
        },
        "run_bound_preflight_binding": {
            "schema_uri": RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI,
            "receipt_id": contract.run_bound_receipt_id,
            "receipt_sha256": contract.run_bound_receipt_sha256,
            "receipt_class": "INVENTED_CONFORMANCE_FIXTURE",
            "actual_receipt_issued": False,
            "actual_authority_effective": False,
        },
        "credential_binding": {
            "credential_id": contract.credential_id,
            "key_id": contract.key_id,
            "algorithm": "HMAC-SHA256",
            "credential_class": "PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET",
            "key_fingerprint_sha256": contract.key_fingerprint_sha256,
            "claimed_operator_id": contract.claimed_operator_id,
        },
        "authentication": {
            "authenticated_at_utc": contract.authenticated_at_utc,
            "verification_status": "INVENTED_MAC_VERIFIED_CONFORMANCE_ONLY",
            "exact_decision_digest_acknowledged": True,
            "actual_identity_verified": False,
            "non_repudiation_provided": False,
        },
        "authorization_token": {
            "token_id": contract.token_id,
            "token_class": "INVENTED_SINGLE_USE_CONFORMANCE_TOKEN",
            "run_id": contract.run_id,
            "valid_from_utc": contract.valid_from_utc,
            "valid_until_utc": contract.valid_until_utc,
            "single_use": True,
            "initial_state": "PERSISTED_UNUSED",
            "automatic_retry": False,
            "actual_execution_authority": False,
            "actual_retention_authority": False,
            "dataset_split_access": False,
        },
        "authority": dict(_AUTHORITY),
        "claim_ceiling": dict(_CLAIM_CEILING),
    }
    value["signed_payload_sha256"] = _signed_payload_sha256(value)
    value["mac_sha256"] = hmac.new(
        key,
        value["signed_payload_sha256"].encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    value["content_sha256"] = _content_sha256(value)
    return value


def build_invented_authenticated_activation_decision_envelope(
    repo_root: Path,
    *,
    key: bytes = PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET,
) -> dict[str, Any]:
    """Build the one exact invented and non-effective B0.20 envelope."""

    root = repo_root.resolve()
    contract = load_development_authenticated_decision_conformance_contract(root)
    value = _invented_authenticated_decision_envelope(
        root,
        contract,
        key=key,
        verify_upstream=True,
    )
    report = validate_invented_authenticated_activation_decision_envelope(
        value,
        repo_root=root,
        key=key,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise AssertionError(f"invented B0.20 envelope is invalid: {rendered}")
    return value


def validate_invented_authenticated_activation_decision_envelope(
    value: Any,
    *,
    repo_root: Path,
    key: bytes = PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET,
) -> ProtocolValidationReport:
    """Validate exact fixture, HMAC, authority ceiling, and lineage binding."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="AUTHENTICATED_DECISION_ENVELOPE_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    required = {
        "schema_uri",
        "schema_version",
        "envelope_id",
        "envelope_class",
        "fixture_id",
        "decision_binding",
        "run_bound_preflight_binding",
        "credential_binding",
        "authentication",
        "authorization_token",
        "authority",
        "claim_ceiling",
        "signed_payload_sha256",
        "mac_sha256",
        "content_sha256",
    }
    if set(value) != required:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="AUTHENTICATED_DECISION_ENVELOPE_SHAPE",
                    path="$",
                    message=f"must contain exactly {sorted(required)!r}",
                ),
            )
        )
    try:
        contract = load_development_authenticated_decision_conformance_contract(
            repo_root.resolve()
        )
    except (OSError, ValueError) as exc:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_LIVE_CONTRACT_INVALID",
            path="$",
            message=str(exc),
        )
        return ProtocolValidationReport(tuple(issues))
    try:
        _assert_public_invented_key(key, contract)
    except AuthenticatedDecisionAuthorizationError as exc:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_KEY_INVALID",
            path="$.credential_binding",
            message=str(exc),
        )
        return ProtocolValidationReport(tuple(issues))

    try:
        expected_signed = _signed_payload_sha256(value)
        expected_mac = hmac.new(
            key,
            expected_signed.encode("ascii"),
            hashlib.sha256,
        ).hexdigest()
        expected_content = _content_sha256(value)
    except (TypeError, ValueError) as exc:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_ENVELOPE_ENCODING",
            path="$",
            message=str(exc),
        )
        return ProtocolValidationReport(tuple(issues))
    if not hmac.compare_digest(
        str(value.get("signed_payload_sha256")), expected_signed
    ):
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_SIGNED_DIGEST_INVALID",
            path="$.signed_payload_sha256",
            message="must digest the exact authenticated payload",
        )
    if not hmac.compare_digest(str(value.get("mac_sha256")), expected_mac):
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_MAC_INVALID",
            path="$.mac_sha256",
            message="must be the HMAC of the exact signed-payload digest",
        )
    if not hmac.compare_digest(str(value.get("content_sha256")), expected_content):
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_CONTENT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact envelope excluding content_sha256",
        )
    try:
        expected = _invented_authenticated_decision_envelope(
            repo_root.resolve(),
            contract,
            key=key,
            verify_upstream=False,
        )
    except (OSError, ValueError, AuthenticatedDecisionAuthorizationError) as exc:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_UPSTREAM_BINDING_INVALID",
            path="$",
            message=str(exc),
        )
    else:
        if value != expected:
            _issue(
                issues,
                code="AUTHENTICATED_DECISION_FIXTURE_MISMATCH",
                path="$",
                message="must equal the exact frozen invented B0.20 envelope",
            )
    return ProtocolValidationReport(tuple(issues))


def _resolve_external_store(store_root: Path, repo_root: Path) -> Path:
    supplied = Path(store_root)
    if supplied.is_symlink():
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 external store must not be a symbolic link"
        )
    try:
        external = supplied.resolve(strict=True)
    except OSError as exc:
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 external store must already exist"
        ) from exc
    if not external.is_dir():
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 external store must be an existing directory"
        )
    root = repo_root.resolve()
    try:
        external.relative_to(root)
    except ValueError:
        return external
    raise AuthenticatedDecisionAuthorizationError(
        "B0.20 persistent conformance writes are allowed only outside the repository"
    )


def _atomic_publish_no_clobber(
    value: Mapping[str, Any],
    destination: Path,
    *,
    label: str,
) -> tuple[str, int]:
    if destination.exists() or destination.is_symlink():
        raise AuthenticatedDecisionAuthorizationError(
            f"{label} refuses to overwrite an existing destination"
        )
    payload = _canonical_json_bytes(value)
    expected_sha = hashlib.sha256(payload).hexdigest()
    descriptor = -1
    temporary_path: Path | None = None
    published = False
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.",
            suffix=".tmp",
            dir=destination.parent,
        )
        temporary_path = Path(temporary_name)
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = -1
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary_path, destination)
        published = True
        temporary_path.unlink()
        temporary_path = None
        directory_descriptor = os.open(destination.parent, os.O_RDONLY)
        try:
            os.fsync(directory_descriptor)
        finally:
            os.close(directory_descriptor)
        actual = destination.read_bytes()
        if actual != payload or not hmac.compare_digest(
            hashlib.sha256(actual).hexdigest(), expected_sha
        ):
            destination.unlink(missing_ok=True)
            published = False
            raise AuthenticatedDecisionAuthorizationError(
                f"{label} post-publish verification failed"
            )
        if destination.stat().st_mode & 0o777 != 0o600:
            destination.unlink(missing_ok=True)
            published = False
            raise AuthenticatedDecisionAuthorizationError(
                f"{label} destination mode verification failed"
            )
    except FileExistsError as exc:
        raise AuthenticatedDecisionAuthorizationError(
            f"{label} refuses a duplicate or competing transition"
        ) from exc
    except OSError as exc:
        if published:
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass
        raise AuthenticatedDecisionAuthorizationError(
            f"{label} atomic publication failed before verified completion"
        ) from exc
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return expected_sha, len(payload)


def persist_invented_authenticated_activation_decision(
    envelope: Mapping[str, Any],
    store_root: Path,
    *,
    repo_root: Path,
    key: bytes = PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET,
) -> AuthenticatedDecisionPersistenceReceipt:
    """Persist only the exact invented envelope in an external store."""

    root = repo_root.resolve()
    contract = load_development_authenticated_decision_conformance_contract(root)
    report = validate_invented_authenticated_activation_decision_envelope(
        envelope,
        repo_root=root,
        key=key,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise AuthenticatedDecisionAuthorizationError(
            f"B0.20 envelope cannot be persisted: {rendered}"
        )
    external = _resolve_external_store(store_root, root)
    destination = external / contract.envelope_filename
    payload_sha, byte_count = _atomic_publish_no_clobber(
        envelope,
        destination,
        label="B0.20 invented envelope",
    )
    return AuthenticatedDecisionPersistenceReceipt(
        fixture_id=contract.fixture_id,
        destination=str(destination),
        envelope_sha256=payload_sha,
        byte_count=byte_count,
        mode_octal="0600",
        atomic_no_clobber_publish=True,
        post_publish_verified=True,
        actual_decision_persisted=False,
        evidence_class=contract.evidence_class,
        scientific_claim_ready=False,
    )


def _load_persisted_envelope(
    external: Path,
    contract: DevelopmentAuthenticatedDecisionConformanceContract,
    *,
    repo_root: Path,
    key: bytes,
) -> dict[str, Any]:
    destination = external / contract.envelope_filename
    if destination.is_symlink() or not destination.is_file():
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 exact invented envelope is not durably present"
        )
    if destination.stat().st_mode & 0o777 != 0o600:
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 persisted envelope mode drifted"
        )
    try:
        value = json.loads(destination.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 persisted envelope cannot be decoded"
        ) from exc
    report = validate_invented_authenticated_activation_decision_envelope(
        value,
        repo_root=repo_root,
        key=key,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise AuthenticatedDecisionAuthorizationError(
            f"B0.20 persisted envelope failed authentication: {rendered}"
        )
    return value


def _invented_terminal_event(
    envelope: Mapping[str, Any],
    contract: DevelopmentAuthenticatedDecisionConformanceContract,
    *,
    event_type: AuthenticatedDecisionLifecycleState,
    event_id: str,
    actor_id: str,
    observed_at_utc: str,
) -> dict[str, Any]:
    if event_type not in {
        AuthenticatedDecisionLifecycleState.CONSUMED,
        AuthenticatedDecisionLifecycleState.REVOKED,
    }:
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 persists only consumed or revoked terminal events"
        )
    consumed = event_type is AuthenticatedDecisionLifecycleState.CONSUMED
    value: dict[str, Any] = {
        "schema_uri": AUTHENTICATED_DECISION_EVENT_SCHEMA_URI,
        "schema_version": "0.1",
        "event_id": event_id,
        "event_class": (
            "INVENTED_AUTHENTICATED_DECISION_LIFECYCLE_CONFORMANCE_FIXTURE"
        ),
        "fixture_id": contract.fixture_id,
        "envelope_binding": {
            "envelope_id": envelope["envelope_id"],
            "envelope_sha256": canonical_json_sha256(envelope),
            "token_id": envelope["authorization_token"]["token_id"],
            "run_id": envelope["authorization_token"]["run_id"],
        },
        "event_type": event_type.value,
        "actor_id": actor_id,
        "observed_at_utc": observed_at_utc,
        "prior_state": "PERSISTED_UNUSED",
        "resulting_state": event_type.value,
        "atomic_claim_acquired": True,
        "effect": {
            "conformance_token_consumed": consumed,
            "conformance_token_revoked": not consumed,
            "event_persisted": True,
            "dataset_split_consumed": False,
            "activation_request_authorized": False,
            "execution_authorized": False,
            "retention_authorized": False,
        },
    }
    value["content_sha256"] = _content_sha256(value)
    return value


def validate_invented_authenticated_decision_lifecycle_event(
    value: Any,
    *,
    envelope: Mapping[str, Any],
    repo_root: Path,
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    required = {
        "schema_uri",
        "schema_version",
        "event_id",
        "event_class",
        "fixture_id",
        "envelope_binding",
        "event_type",
        "actor_id",
        "observed_at_utc",
        "prior_state",
        "resulting_state",
        "atomic_claim_acquired",
        "effect",
        "content_sha256",
    }
    if not isinstance(value, Mapping) or set(value) != required:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="AUTHENTICATED_DECISION_EVENT_SHAPE",
                    path="$",
                    message="must contain the exact closed lifecycle fields",
                ),
            )
        )
    contract = load_development_authenticated_decision_conformance_contract(
        repo_root.resolve()
    )
    event_type = value.get("event_type")
    effect = value.get("effect")
    binding = value.get("envelope_binding")
    if (
        value.get("schema_uri") != AUTHENTICATED_DECISION_EVENT_SCHEMA_URI
        or value.get("schema_version") != "0.1"
        or value.get("event_class")
        != "INVENTED_AUTHENTICATED_DECISION_LIFECYCLE_CONFORMANCE_FIXTURE"
        or value.get("fixture_id") != contract.fixture_id
        or event_type not in {"CONSUMED", "REVOKED"}
        or value.get("actor_id") != contract.lifecycle_actor_id
        or value.get("prior_state") != "PERSISTED_UNUSED"
        or value.get("resulting_state") != event_type
        or value.get("atomic_claim_acquired") is not True
    ):
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_EVENT_STATE_INVALID",
            path="$",
            message="must be the exact invented terminal transition",
        )
    if not isinstance(binding, Mapping) or binding != {
        "envelope_id": envelope.get("envelope_id"),
        "envelope_sha256": canonical_json_sha256(envelope),
        "token_id": envelope.get("authorization_token", {}).get("token_id"),
        "run_id": envelope.get("authorization_token", {}).get("run_id"),
    }:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_EVENT_BINDING_INVALID",
            path="$.envelope_binding",
            message="must bind the exact persisted envelope and token",
        )
    expected_effect = {
        "conformance_token_consumed": event_type == "CONSUMED",
        "conformance_token_revoked": event_type == "REVOKED",
        "event_persisted": True,
        "dataset_split_consumed": False,
        "activation_request_authorized": False,
        "execution_authorized": False,
        "retention_authorized": False,
    }
    if effect != expected_effect:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_EVENT_AUTHORITY_INVALID",
            path="$.effect",
            message="event may affect only the invented conformance token",
        )
    try:
        observed = _parse_utc(value.get("observed_at_utc"))
        valid_from = _parse_utc(envelope["authorization_token"]["valid_from_utc"])
        valid_until = _parse_utc(envelope["authorization_token"]["valid_until_utc"])
    except (KeyError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_EVENT_TIME_INVALID",
            path="$.observed_at_utc",
            message=str(exc),
        )
    else:
        if not (valid_from <= observed < valid_until):
            _issue(
                issues,
                code="AUTHENTICATED_DECISION_EVENT_TIME_INVALID",
                path="$.observed_at_utc",
                message="terminal transition requires a fresh invented token",
            )
    try:
        expected_content = _content_sha256(value)
    except (TypeError, ValueError):
        expected_content = ""
    if value.get("content_sha256") != expected_content:
        _issue(
            issues,
            code="AUTHENTICATED_DECISION_EVENT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact event excluding content_sha256",
        )
    return ProtocolValidationReport(tuple(issues))


def transition_persisted_invented_authenticated_decision(
    store_root: Path,
    *,
    repo_root: Path,
    event_type: AuthenticatedDecisionLifecycleState,
    event_id: str,
    actor_id: str,
    observed_at_utc: str,
    key: bytes = PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET,
) -> AuthenticatedDecisionLifecycleReceipt:
    """Atomically consume or revoke one persisted invented token."""

    root = repo_root.resolve()
    contract = load_development_authenticated_decision_conformance_contract(root)
    _assert_public_invented_key(key, contract)
    external = _resolve_external_store(store_root, root)
    envelope = _load_persisted_envelope(
        external,
        contract,
        repo_root=root,
        key=key,
    )
    event = _invented_terminal_event(
        envelope,
        contract,
        event_type=event_type,
        event_id=event_id,
        actor_id=actor_id,
        observed_at_utc=observed_at_utc,
    )
    report = validate_invented_authenticated_decision_lifecycle_event(
        event,
        envelope=envelope,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise AuthenticatedDecisionAuthorizationError(
            f"B0.20 terminal event is invalid: {rendered}"
        )
    destination = external / contract.terminal_event_filename
    _, _ = _atomic_publish_no_clobber(
        event,
        destination,
        label="B0.20 invented terminal event",
    )
    return AuthenticatedDecisionLifecycleReceipt(
        fixture_id=contract.fixture_id,
        terminal_event_destination=str(destination),
        event_type=event_type,
        event_sha256=canonical_json_sha256(event),
        atomic_claim_acquired=True,
        post_publish_verified=True,
        conformance_token_consumed=(
            event_type is AuthenticatedDecisionLifecycleState.CONSUMED
        ),
        actual_execution_authorized=False,
        dataset_split_consumed=False,
    )


def run_development_authenticated_decision_persistence_conformance(
    repo_root: Path,
    external_store_root: Path,
) -> DevelopmentAuthenticatedDecisionConformanceResult:
    """Run consume and revoke sentinels in two caller-supplied external stores."""

    root = repo_root.resolve()
    external = _resolve_external_store(external_store_root, root)
    contract = load_development_authenticated_decision_conformance_contract(root)
    envelope = build_invented_authenticated_activation_decision_envelope(root)
    consumption_store = external / "b0-20-consumption-sentinel"
    revocation_store = external / "b0-20-revocation-sentinel"
    try:
        consumption_store.mkdir(mode=0o700)
        revocation_store.mkdir(mode=0o700)
    except OSError as exc:
        raise AuthenticatedDecisionAuthorizationError(
            "B0.20 conformance requires two new external sentinel directories"
        ) from exc

    consume_persistence = persist_invented_authenticated_activation_decision(
        envelope,
        consumption_store,
        repo_root=root,
    )
    persistence_no_clobber = False
    try:
        persist_invented_authenticated_activation_decision(
            envelope,
            consumption_store,
            repo_root=root,
        )
    except AuthenticatedDecisionAuthorizationError:
        persistence_no_clobber = True
    consumed = transition_persisted_invented_authenticated_decision(
        consumption_store,
        repo_root=root,
        event_type=AuthenticatedDecisionLifecycleState.CONSUMED,
        event_id="b0-20-invented-consumption-event",
        actor_id=contract.lifecycle_actor_id,
        observed_at_utc=contract.consumed_at_utc,
    )
    duplicate_rejected = False
    try:
        transition_persisted_invented_authenticated_decision(
            consumption_store,
            repo_root=root,
            event_type=AuthenticatedDecisionLifecycleState.REVOKED,
            event_id="b0-20-invented-competing-revocation-event",
            actor_id=contract.lifecycle_actor_id,
            observed_at_utc=contract.revoked_at_utc,
        )
    except AuthenticatedDecisionAuthorizationError:
        duplicate_rejected = True

    persist_invented_authenticated_activation_decision(
        envelope,
        revocation_store,
        repo_root=root,
    )
    revoked = transition_persisted_invented_authenticated_decision(
        revocation_store,
        repo_root=root,
        event_type=AuthenticatedDecisionLifecycleState.REVOKED,
        event_id="b0-20-invented-revocation-event",
        actor_id=contract.lifecycle_actor_id,
        observed_at_utc=contract.revoked_at_utc,
    )

    common: dict[str, Any] = {
        "schema_version": "0.1",
        "contract_id": contract.contract_id,
        "contract_sha256": file_sha256(
            root / AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH
        ),
        "status": (
            AuthenticatedDecisionConformanceStatus
            .INVENTED_AUTHENTICATED_PERSISTENCE_AND_SINGLE_USE_CONFORMANT
        ),
        "fixture_id": contract.fixture_id,
        "envelope_sha256": canonical_json_sha256(envelope),
        "mac_verified": True,
        "envelope_persisted": consume_persistence.post_publish_verified,
        "persistence_no_clobber_conformant": persistence_no_clobber,
        "consumed_event_persisted": consumed.post_publish_verified,
        "revoked_event_persisted": revoked.post_publish_verified,
        "persistent_single_use_conformant": duplicate_rejected,
        "actual_identity_verified": False,
        "actual_decision_issued": False,
        "execution_authorized": False,
        "retention_authorized": False,
        "remaining_blockers": contract.remaining_blockers,
        "development_split_consumed": False,
        "reserved_splits_consumed": False,
        "execution_ready": False,
        "evidence_class": contract.evidence_class,
        "scientific_claim_authority": contract.scientific_claim_authority,
    }
    provisional = DevelopmentAuthenticatedDecisionConformanceResult(
        **common,
        content_sha256="",
    )
    return DevelopmentAuthenticatedDecisionConformanceResult(
        **common,
        content_sha256=canonical_json_sha256(
            provisional._mapping(include_content_sha256=False)
        ),
    )
