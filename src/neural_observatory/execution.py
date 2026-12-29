"""B0.2 development-only execution authority and artifact bindings."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .protocols import (
    ClaimCeiling,
    PROTOCOL_RELATIVE_PATH,
    SPLIT_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    SplitRole,
    file_sha256,
    validate_b0_contract,
)


EXECUTION_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-execution-v0.1.schema.json"
)
RECEIPT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "generation-receipt-v0.1.schema.json"
)
EXECUTION_RELATIVE_PATH = Path("protocols/b0/development-execution-v0.1.json")

EXPECTED_DEGRADATIONS = (
    "channel_loss",
    "additive_noise",
    "correlated_noise",
    "temporal_aggregation",
    "drift",
)
EXPECTED_CONTROLS = ("matched_undegraded", "matched_randomized_observer")
DENIED_ROLES = (
    SplitRole.CALIBRATION,
    SplitRole.PRIMARY,
    SplitRole.REPLICATION,
)
FROZEN_GENERATOR_CONFIG: dict[str, object] = {
    "family_id": "controlled_switching_linear_dynamical_system_v0",
    "state_dimension": 6,
    "task_dimension": 2,
    "observation_channels": 6,
    "default_steps": 96,
    "minimum_steps": 16,
    "maximum_steps": 4096,
    "regime_period": 12,
    "process_noise_standard_deviation": 0.01,
    "correlated_noise_standard_deviation": 0.1,
}


@dataclass(frozen=True, slots=True)
class ArtifactBinding:
    path: str
    sha256: str


@dataclass(frozen=True, slots=True)
class GeneratorConfig:
    family_id: str
    state_dimension: int
    task_dimension: int
    observation_channels: int
    default_steps: int
    minimum_steps: int
    maximum_steps: int
    regime_period: int
    process_noise_standard_deviation: float
    correlated_noise_standard_deviation: float


@dataclass(frozen=True, slots=True)
class DevelopmentExecutionContract:
    schema_uri: str
    schema_version: str
    contract_id: str
    status: str
    phase: str
    observer_surface_protocol: ArtifactBinding
    split_manifest: ArtifactBinding
    execution_authority: str
    allowed_role: SplitRole
    denied_roles: tuple[SplitRole, ...]
    allowed_operations: tuple[str, ...]
    generator: GeneratorConfig
    supported_degradations: tuple[str, ...]
    required_controls: tuple[str, ...]
    generation_location: str
    repository_artifact: str
    raw_coordinates_in_git: bool
    evidence_class: str
    scientific_claim_authority: str
    claim_ceiling: ClaimCeiling

    @classmethod
    def from_mapping(
        cls, value: Mapping[str, Any]
    ) -> "DevelopmentExecutionContract":
        bindings = value["bindings"]
        authority = value["authority"]
        payload = value["payload_policy"]
        evidence = value["evidence_policy"]
        return cls(
            schema_uri=value["schema_uri"],
            schema_version=value["schema_version"],
            contract_id=value["contract_id"],
            status=value["status"],
            phase=value["phase"],
            observer_surface_protocol=ArtifactBinding(
                **bindings["observer_surface_protocol"]
            ),
            split_manifest=ArtifactBinding(**bindings["split_manifest"]),
            execution_authority=authority["execution_authority"],
            allowed_role=SplitRole(authority["allowed_role"]),
            denied_roles=tuple(SplitRole(role) for role in authority["denied_roles"]),
            allowed_operations=tuple(authority["allowed_operations"]),
            generator=GeneratorConfig(**value["generator"]),
            supported_degradations=tuple(value["supported_degradations"]),
            required_controls=tuple(value["required_controls"]),
            generation_location=payload["generation_location"],
            repository_artifact=payload["repository_artifact"],
            raw_coordinates_in_git=payload["raw_coordinates_in_git"],
            evidence_class=evidence["evidence_class"],
            scientific_claim_authority=evidence["scientific_claim_authority"],
            claim_ceiling=ClaimCeiling(evidence["claim_ceiling"]),
        )


class ExecutionAuthorizationError(ValueError):
    """Raised when a request falls outside the frozen B0.2 authority."""


def _issue(
    issues: list[ProtocolIssue], code: str, path: str, message: str
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def _closed_mapping(
    value: Any,
    expected: set[str],
    path: str,
    code: str,
    issues: list[ProtocolIssue],
) -> bool:
    if not isinstance(value, Mapping):
        _issue(issues, code, path, "must be an object")
        return False
    actual = set(value)
    if actual != expected:
        _issue(
            issues,
            code,
            path,
            f"closed keys required; missing={sorted(expected - actual)} "
            f"extra={sorted(actual - expected)}",
        )
        return False
    return True


def _valid_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _load_json_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def validate_development_execution_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    """Validate B0.2 authority without widening the frozen B0.1 contract."""

    issues: list[ProtocolIssue] = []
    root_keys = {
        "schema_uri",
        "schema_version",
        "contract_id",
        "status",
        "phase",
        "bindings",
        "authority",
        "generator",
        "supported_degradations",
        "required_controls",
        "payload_policy",
        "evidence_policy",
    }
    if not _closed_mapping(value, root_keys, "$", "EXECUTION_KEYS", issues):
        return ProtocolValidationReport(tuple(issues))

    expected_scalars = (
        ("schema_uri", EXECUTION_SCHEMA_URI, "EXECUTION_SCHEMA_URI"),
        ("schema_version", "0.1", "EXECUTION_SCHEMA_VERSION"),
        ("contract_id", "b0-development-execution-v0.1", "EXECUTION_ID"),
        ("status", "FROZEN_DEVELOPMENT_EXECUTION", "EXECUTION_STATUS"),
        ("phase", "B0.2_DEVELOPMENT_ONLY", "EXECUTION_PHASE"),
    )
    for field, expected, code in expected_scalars:
        if value[field] != expected:
            _issue(issues, code, f"$.{field}", f"must be {expected}")

    bindings = value["bindings"]
    if _closed_mapping(
        bindings,
        {"observer_surface_protocol", "split_manifest"},
        "$.bindings",
        "EXECUTION_BINDING_KEYS",
        issues,
    ):
        expected_bindings = {
            "observer_surface_protocol": PROTOCOL_RELATIVE_PATH,
            "split_manifest": SPLIT_RELATIVE_PATH,
        }
        for name, expected_path in expected_bindings.items():
            path = f"$.bindings.{name}"
            binding = bindings[name]
            if not _closed_mapping(
                binding, {"path", "sha256"}, path, "EXECUTION_BINDING_KEYS", issues
            ):
                continue
            if binding["path"] != expected_path.as_posix():
                _issue(
                    issues,
                    "EXECUTION_BINDING_PATH",
                    f"{path}.path",
                    f"must be {expected_path.as_posix()}",
                )
            if not _valid_sha256(binding["sha256"]):
                _issue(
                    issues,
                    "EXECUTION_BINDING_DIGEST",
                    f"{path}.sha256",
                    "must be a lowercase SHA-256 digest",
                )
            elif repo_root is not None:
                candidate = repo_root / expected_path
                try:
                    actual = file_sha256(candidate)
                except OSError as exc:
                    _issue(
                        issues,
                        "EXECUTION_BINDING_DIGEST",
                        f"{path}.sha256",
                        f"cannot read bound artifact: {exc}",
                    )
                else:
                    if actual != binding["sha256"]:
                        _issue(
                            issues,
                            "EXECUTION_BINDING_DIGEST",
                            f"{path}.sha256",
                            f"expected={binding['sha256']} actual={actual}",
                        )

    authority = value["authority"]
    authority_keys = {
        "execution_authority",
        "allowed_role",
        "denied_roles",
        "allowed_operations",
    }
    if _closed_mapping(
        authority, authority_keys, "$.authority", "EXECUTION_AUTHORITY_KEYS", issues
    ):
        expected_authority = {
            "execution_authority": "DEVELOPMENT_SYNTHETIC_GENERATION_ONLY",
            "allowed_role": SplitRole.DEVELOPMENT.value,
            "denied_roles": [role.value for role in DENIED_ROLES],
            "allowed_operations": [
                "generate_in_memory",
                "write_digest_receipt_outside_repository",
            ],
        }
        for field, expected in expected_authority.items():
            if authority[field] != expected:
                _issue(
                    issues,
                    "EXECUTION_AUTHORITY_INVALID",
                    f"$.authority.{field}",
                    f"must equal {expected!r}",
                )

    generator = value["generator"]
    generator_keys = {
        "family_id",
        "state_dimension",
        "task_dimension",
        "observation_channels",
        "default_steps",
        "minimum_steps",
        "maximum_steps",
        "regime_period",
        "process_noise_standard_deviation",
        "correlated_noise_standard_deviation",
    }
    if _closed_mapping(
        generator, generator_keys, "$.generator", "GENERATOR_CONFIG_KEYS", issues
    ):
        for field, expected in FROZEN_GENERATOR_CONFIG.items():
            actual = generator[field]
            if type(actual) is not type(expected) or actual != expected:
                _issue(
                    issues,
                    "GENERATOR_CONFIG_INVALID",
                    f"$.generator.{field}",
                    f"frozen value must be {expected!r}",
                )

    if value["supported_degradations"] != list(EXPECTED_DEGRADATIONS):
        _issue(
            issues,
            "DEGRADATION_AUTHORITY_INVALID",
            "$.supported_degradations",
            f"must equal {list(EXPECTED_DEGRADATIONS)}",
        )
    if value["required_controls"] != list(EXPECTED_CONTROLS):
        _issue(
            issues,
            "CONTROL_COVERAGE_INVALID",
            "$.required_controls",
            f"must equal {list(EXPECTED_CONTROLS)}",
        )

    payload = value["payload_policy"]
    if _closed_mapping(
        payload,
        {"generation_location", "repository_artifact", "raw_coordinates_in_git"},
        "$.payload_policy",
        "PAYLOAD_POLICY_KEYS",
        issues,
    ):
        expected_payload = {
            "generation_location": (
                "IN_MEMORY_OR_EXPLICIT_OUTSIDE_REPOSITORY_DIRECTORY"
            ),
            "repository_artifact": "DIGEST_ONLY_METADATA_RECEIPT",
            "raw_coordinates_in_git": False,
        }
        for field, expected in expected_payload.items():
            if payload[field] != expected:
                _issue(
                    issues,
                    "PAYLOAD_POLICY_INVALID",
                    f"$.payload_policy.{field}",
                    f"must be {expected!r}",
                )

    evidence = value["evidence_policy"]
    if _closed_mapping(
        evidence,
        {"evidence_class", "scientific_claim_authority", "claim_ceiling"},
        "$.evidence_policy",
        "EVIDENCE_POLICY_KEYS",
        issues,
    ):
        expected_evidence = {
            "evidence_class": "E1_IMPLEMENTATION_BEHAVIOR_ONLY",
            "scientific_claim_authority": "NONE",
            "claim_ceiling": ClaimCeiling.SYNTHETIC_ORACLE_FAMILY_ONLY.value,
        }
        for field, expected in expected_evidence.items():
            if evidence[field] != expected:
                _issue(
                    issues,
                    "EVIDENCE_POLICY_INVALID",
                    f"$.evidence_policy.{field}",
                    f"must be {expected!r}",
                )

    if repo_root is not None:
        b0_report = validate_b0_contract(repo_root)
        issues.extend(b0_report.issues)
    return ProtocolValidationReport(tuple(issues))


def load_development_execution_contract(
    repo_root: Path,
) -> DevelopmentExecutionContract:
    """Load the frozen contract only after all B0.1 and B0.2 checks pass."""

    path = repo_root / EXECUTION_RELATIVE_PATH
    value = _load_json_object(path)
    report = validate_development_execution_contract(value, repo_root=repo_root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.2 development execution contract: {rendered}")
    return DevelopmentExecutionContract.from_mapping(value)
