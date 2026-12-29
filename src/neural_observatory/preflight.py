"""B0.17 read-only runtime, provider, capacity, and output-root preflight."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from typing import Any

from .execution import load_development_execution_contract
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
from .provider_bridge import (
    BRIDGE_RELATIVE_PATH,
    PinnedNeuralGeometryProvider,
    ProviderExecutionError,
    load_development_provider_bridge_contract,
)
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
    load_b0_records,
)
from .result_package import (
    RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
    load_development_result_package_contract,
)


PREFLIGHT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-runtime-preflight-conformance-v0.1.schema.json"
)
PREFLIGHT_RECEIPT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-runtime-preflight-receipt-v0.1.schema.json"
)
PREFLIGHT_RELATIVE_PATH = Path(
    "protocols/b0/development-runtime-preflight-conformance-v0.1.json"
)
PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH = Path(
    "protocols/schemas/development-runtime-preflight-receipt-v0.1.schema.json"
)
EXPECTED_PREFLIGHT_CANONICAL_SHA256 = (
    "462930980f8892b01cb337546daddc87a53a79567bea505ab92b19a87360099a"
)

_RECEIPT_KEYS = {
    "schema_uri",
    "schema_version",
    "contract_id",
    "contract_sha256",
    "status",
    "preflight_id",
    "run_bound",
    "run_id",
    "source_repository",
    "runtime",
    "provider",
    "capacity",
    "output_root",
    "checks",
    "run_blockers",
    "read_only",
    "receipt_persisted",
    "development_split_consumed",
    "reserved_splits_consumed",
    "execution_ready",
    "execution_command_available",
    "evidence_class",
    "scientific_claim_authority",
    "content_sha256",
}
_BASE_RUN_BLOCKERS = (
    "run_bound_preflight_receipt_not_issued",
    "execution_authorization_not_granted",
    "result_retention_not_authorized",
)
_CHECK_IDS = (
    "source_repository_origin",
    "source_repository_branch",
    "source_repository_cleanliness",
    "python_implementation",
    "python_version",
    "runtime_system",
    "logical_cpu_count",
    "physical_memory_guardrail",
    "exact_provider_identity",
    "output_root_permission_precheck",
    "output_root_free_byte_guardrail",
    "output_root_mutation_sentinel",
    "atomic_publish_capability",
)
_SOURCE_KEYS = {
    "root",
    "origin",
    "branch",
    "head_revision",
    "working_tree_clean",
    "clean_revision_receipt_issued",
}
_RUNTIME_KEYS = {
    "python_implementation",
    "python_version",
    "system",
    "machine",
    "logical_cpu_count",
    "physical_memory_bytes",
}
_PROVIDER_KEYS = {
    "repository_root",
    "owner_repository",
    "reference_revision",
    "implementation_sha256",
    "protocol_file_sha256",
    "protocol_canonical_sha256",
    "exact_revision_verified",
    "provider_executed",
    "verification_error",
}
_CAPACITY_KEYS = {
    "classification",
    "estimated_peak_working_set_bytes",
    "minimum_physical_memory_bytes",
    "estimated_output_and_temp_bytes",
    "minimum_output_free_bytes",
    "observed_physical_memory_bytes",
    "observed_output_free_bytes",
    "guardrails_passed",
    "empirically_benchmarked",
}
_OUTPUT_KEYS = {
    "resolved_path",
    "exists",
    "is_directory",
    "is_symlink",
    "outside_repository",
    "permission_precheck_passed",
    "filesystem_device",
    "atomic_publish_capability",
    "unchanged_during_preflight",
}


class PreflightConformanceStatus(str, Enum):
    PASS_RUN_NOT_AUTHORIZED = (
        "PREFLIGHT_CONFORMANCE_PASS_RUN_NOT_AUTHORIZED"
    )
    FAIL_RUN_NOT_AUTHORIZED = (
        "PREFLIGHT_CONFORMANCE_FAIL_RUN_NOT_AUTHORIZED"
    )


class PreflightAuthorizationError(ValueError):
    """Raised when a B0.17 request exceeds read-only preflight authority."""


@dataclass(frozen=True, slots=True)
class DevelopmentRuntimePreflightContract:
    contract_id: str
    preflight_id: str
    required_origin: str
    required_branch: str
    required_python_implementation: str
    minimum_python_version: tuple[int, int, int]
    supported_systems: tuple[str, ...]
    minimum_logical_cpu_count: int
    estimated_peak_working_set_bytes: int
    minimum_physical_memory_bytes: int
    estimated_output_and_temp_bytes: int
    minimum_output_free_bytes: int
    remaining_blockers: tuple[str, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class DevelopmentRuntimePreflightReceipt:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: PreflightConformanceStatus
    preflight_id: str
    source_repository: Mapping[str, Any]
    runtime: Mapping[str, Any]
    provider: Mapping[str, Any]
    capacity: Mapping[str, Any]
    output_root: Mapping[str, Any]
    checks: tuple[Mapping[str, str], ...]
    run_blockers: tuple[str, ...]
    evidence_class: str
    scientific_claim_authority: str
    content_sha256: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_uri": PREFLIGHT_RECEIPT_SCHEMA_URI,
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "preflight_id": self.preflight_id,
            "run_bound": False,
            "run_id": None,
            "source_repository": dict(self.source_repository),
            "runtime": dict(self.runtime),
            "provider": dict(self.provider),
            "capacity": dict(self.capacity),
            "output_root": dict(self.output_root),
            "checks": [dict(check) for check in self.checks],
            "run_blockers": list(self.run_blockers),
            "read_only": True,
            "receipt_persisted": False,
            "development_split_consumed": False,
            "reserved_splits_consumed": False,
            "execution_ready": False,
            "execution_command_available": False,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
            "content_sha256": self.content_sha256,
        }


def _issue(
    issues: list[ProtocolIssue],
    *,
    code: str,
    path: str,
    message: str,
) -> None:
    issues.append(ProtocolIssue(code=code, path=path, message=message))


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _is_git_sha(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 40
        and all(character in "0123456789abcdef" for character in value)
    )


def _is_nonnegative_integer(value: Any) -> bool:
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
    )


def _is_positive_integer(value: Any) -> bool:
    return _is_nonnegative_integer(value) and value > 0


def _python_version_tuple(value: Any) -> tuple[int, int, int] | None:
    if not isinstance(value, str):
        return None
    components = value.split(".")
    if len(components) < 3:
        return None
    try:
        return tuple(int(component) for component in components[:3])
    except ValueError:
        return None


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_development_runtime_preflight_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate the frozen B0.17 contract without collecting a preflight."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="PREFLIGHT_CONTRACT_TYPE",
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
            code="PREFLIGHT_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_PREFLIGHT_CANONICAL_SHA256:
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.17 contract; "
                f"expected={EXPECTED_PREFLIGHT_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )

    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    expected_bindings = {
        "execution_plan_contract": PILOT_EXECUTION_PLAN_RELATIVE_PATH,
        "result_package_contract": RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
        "multi_seed_runner_contract": MULTI_SEED_RUNNER_RELATIVE_PATH,
        "provider_bridge_contract": BRIDGE_RELATIVE_PATH,
        "metric_provider_adapter_contract": ADAPTER_RELATIVE_PATH,
        "preflight_receipt_schema": PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH,
    }
    bindings = value.get("bindings")
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the six frozen bindings",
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
                    code="PREFLIGHT_CONTRACT_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    try:
        plan = load_development_pilot_execution_plan(root)
        result_contract = load_development_result_package_contract(root)
        multi_seed = load_development_multi_seed_runner_contract(root)
        bridge = load_development_provider_bridge_contract(root)
        adapter = load_metric_adapter_contract(root)
        execution = load_development_execution_contract(root)
        _, split = load_b0_records(root)
        receipt_schema = _read_json(root / PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH)
        capacity = value["capacity_model"]
        scope = value["preflight_scope"]
        activation = value["activation_effect"]
        authority = value["authority"]
        evidence = value["evidence_policy"]
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate upstream contracts: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    dimensions = execution.generator
    base_payload = (
        len(plan.development_seeds)
        * plan.surface_steps
        * (
            dimensions.state_dimension
            + dimensions.task_dimension
            + dimensions.observation_channels
        )
        * capacity["floating_scalar_bytes"]
        + len(plan.development_seeds)
        * plan.artifact_count_per_seed
        * plan.surface_steps
        * dimensions.observation_channels
        * capacity["floating_scalar_bytes"]
        + capacity["fold_row_visit_count"]
        * capacity["fold_scalar_upper_bound_per_row_visit"]
        * capacity["floating_scalar_bytes"]
    )
    capacity_valid = (
        capacity.get("development_seed_count") == len(plan.development_seeds)
        and capacity.get("surface_steps") == plan.surface_steps
        and capacity.get("state_dimension") == dimensions.state_dimension
        and capacity.get("task_dimension") == dimensions.task_dimension
        and capacity.get("observation_channel_count")
        == dimensions.observation_channels
        and capacity.get("artifact_count_per_seed")
        == plan.artifact_count_per_seed
        and capacity.get("nominal_aggregate_row_count")
        == plan.nominal_total_record_count
        and capacity.get("nominal_fold_count") == plan.nominal_total_fold_count
        and capacity.get("base_numerical_payload_bytes") == base_payload
        and capacity.get("estimated_peak_working_set_bytes")
        == base_payload * capacity.get("working_set_headroom_multiplier", 0)
        and capacity.get("minimum_physical_memory_bytes")
        == capacity.get("estimated_peak_working_set_bytes", 0)
        * capacity.get("minimum_physical_memory_multiplier", 0)
        and capacity.get("minimum_output_free_bytes")
        == capacity.get("estimated_output_and_temp_bytes", 0)
        * capacity.get("minimum_output_free_bytes_multiplier", 0)
        and capacity.get("capacity_values_empirically_benchmarked") is False
        and capacity.get("capacity_pass_is_success_guarantee") is False
    )
    if not capacity_valid:
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_CAPACITY_MODEL_INVALID",
            path="$.capacity_model",
            message="must preserve topology-derived conservative arithmetic",
        )

    split_consumed = any(partition.consumed for _, partition in split.partitions)
    if (
        scope.get("run_bound") is not False
        or scope.get("run_id") is not None
        or scope.get("output_root_written") is not False
        or scope.get("provider_executed") is not False
        or scope.get("split_consumed") is not False
        or split_consumed
    ):
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_SCOPE_INVALID",
            path="$.preflight_scope",
            message="must remain read-only, non-run-bound, and unconsumed",
        )

    if (
        activation.get("resolved_B0.13_blocker")
        != "runtime_capacity_not_preflighted"
        or activation.get("replacement_run_bound_blocker")
        != "run_bound_preflight_receipt_not_issued"
        or tuple(activation.get("remaining_B0.13_blockers_after_B0.17", ()))
        != _BASE_RUN_BLOCKERS
        or activation.get("actual_run_preflight_receipt_authorized") is not False
        or activation.get("development_pilot_result_retention_authorized")
        is not False
        or activation.get("execution_ready") is not False
        or activation.get("execution_command_available") is not False
    ):
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_ACTIVATION_INVALID",
            path="$.activation_effect",
            message="must refine the preflight blocker without opening a run",
        )

    denied = set(authority.get("denied_operations", ()))
    if (
        authority.get("execution_authority")
        != "READ_ONLY_RUNTIME_PROVIDER_CAPACITY_OUTPUT_ROOT_"
        "PREFLIGHT_CONFORMANCE_ONLY"
        or not {
            "create_or_write_output_root",
            "persist_preflight_receipt",
            "execute_metric_provider_or_decoder",
            "run_complete_12_seed_development_pilot",
            "consume_any_split",
        }.issubset(denied)
        or evidence.get("evidence_class")
        != "E1_READ_ONLY_PREFLIGHT_CONFORMANCE_ONLY"
        or evidence.get("scientific_claim_authority") != "NONE"
    ):
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_AUTHORITY_INVALID",
            path="$.authority",
            message="must preserve read-only conformance and no claim authority",
        )

    provider_identity = adapter.provider
    if (
        bridge.execution_authority
        != "SINGLE_TRAINING_BLOCK_PROVIDER_BRIDGE_CONFORMANCE_SENTINEL_ONLY"
        or not provider_identity.owner_repository
        or not provider_identity.reference_revision
        or result_contract.scientific_claim_authority != "NONE"
        or multi_seed.scientific_claim_authority != "NONE"
        or receipt_schema.get("$id") != PREFLIGHT_RECEIPT_SCHEMA_URI
        or receipt_schema.get("additionalProperties") is not False
    ):
        _issue(
            issues,
            code="PREFLIGHT_CONTRACT_UPSTREAM_POLICY_INVALID",
            path="$.bindings",
            message="upstream authority or receipt-schema closure changed",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_runtime_preflight_contract(
    repo_root: Path,
) -> DevelopmentRuntimePreflightContract:
    root = repo_root.resolve()
    value = _read_json(root / PREFLIGHT_RELATIVE_PATH)
    report = validate_development_runtime_preflight_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.17 preflight contract: {rendered}")
    return DevelopmentRuntimePreflightContract(
        contract_id=str(value["contract_id"]),
        preflight_id=str(value["preflight_scope"]["preflight_id"]),
        required_origin=str(value["source_repository_policy"]["required_origin"]),
        required_branch=str(value["source_repository_policy"]["required_branch"]),
        required_python_implementation=str(
            value["runtime_policy"]["required_python_implementation"]
        ),
        minimum_python_version=tuple(
            int(item) for item in value["runtime_policy"]["minimum_python_version"]
        ),
        supported_systems=tuple(value["runtime_policy"]["supported_systems"]),
        minimum_logical_cpu_count=int(
            value["runtime_policy"]["minimum_logical_cpu_count"]
        ),
        estimated_peak_working_set_bytes=int(
            value["capacity_model"]["estimated_peak_working_set_bytes"]
        ),
        minimum_physical_memory_bytes=int(
            value["capacity_model"]["minimum_physical_memory_bytes"]
        ),
        estimated_output_and_temp_bytes=int(
            value["capacity_model"]["estimated_output_and_temp_bytes"]
        ),
        minimum_output_free_bytes=int(
            value["capacity_model"]["minimum_output_free_bytes"]
        ),
        remaining_blockers=tuple(
            value["activation_effect"]["remaining_B0.13_blockers_after_B0.17"]
        ),
        execution_authority=str(value["authority"]["execution_authority"]),
        evidence_class=str(value["evidence_policy"]["evidence_class"]),
        scientific_claim_authority=str(
            value["evidence_policy"]["scientific_claim_authority"]
        ),
    )


def _git_read_only(repository: Path, arguments: Sequence[str]) -> str:
    environment = os.environ.copy()
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    environment["LC_ALL"] = "C"
    environment["LANG"] = "C"
    try:
        completed = subprocess.run(
            ["git", *arguments],
            cwd=repository,
            env=environment,
            check=True,
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise PreflightAuthorizationError(
            f"read-only source Git operation failed: {arguments[0]}"
        ) from exc
    return completed.stdout.strip()


def _physical_memory_bytes() -> int:
    if platform.system() == "Darwin":
        try:
            completed = subprocess.run(
                ["sysctl", "-n", "hw.memsize"],
                check=True,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return int(completed.stdout.strip())
        except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return 0
    try:
        page_size = int(os.sysconf("SC_PAGE_SIZE"))
        physical_pages = int(os.sysconf("SC_PHYS_PAGES"))
    except (AttributeError, OSError, TypeError, ValueError):
        return 0
    return max(0, page_size * physical_pages)


def _directory_fingerprint(path: Path) -> tuple[int, int, int, int, int, int]:
    metadata = path.stat()
    return (
        metadata.st_dev,
        metadata.st_ino,
        metadata.st_mode,
        metadata.st_size,
        metadata.st_mtime_ns,
        metadata.st_ctime_ns,
    )


def _check(check_id: str, status: str, detail: str) -> dict[str, str]:
    return {"check_id": check_id, "status": status, "detail": detail}


def _receipt_content_sha256(value: Mapping[str, Any]) -> str:
    content = dict(value)
    content.pop("content_sha256", None)
    return canonical_json_sha256(content)


def collect_development_runtime_preflight(
    repo_root: Path,
    *,
    provider_repository: Path,
    output_root: Path,
) -> DevelopmentRuntimePreflightReceipt:
    """Collect one ephemeral, read-only, explicitly non-run-bound receipt."""

    root = repo_root.resolve()
    contract = load_development_runtime_preflight_contract(root)

    requested_output_root = output_root.expanduser().absolute()
    if requested_output_root.is_symlink():
        raise PreflightAuthorizationError("output root must not be a symlink")
    if not requested_output_root.exists():
        raise PreflightAuthorizationError(
            "output root must already exist; B0.17 cannot create it"
        )
    if not requested_output_root.is_dir():
        raise PreflightAuthorizationError("output root must be a directory")
    resolved_output_root = requested_output_root.resolve()
    if resolved_output_root == root or root in resolved_output_root.parents:
        raise PreflightAuthorizationError(
            "output root must be outside the repository"
        )

    output_before = _directory_fingerprint(resolved_output_root)
    source_origin = _git_read_only(root, ("remote", "get-url", "origin"))
    source_branch = _git_read_only(root, ("branch", "--show-current"))
    source_head = _git_read_only(root, ("rev-parse", "HEAD"))
    source_status = _git_read_only(
        root,
        ("status", "--porcelain=v1", "--untracked-files=all"),
    )
    source_clean = source_status == ""

    python_implementation = platform.python_implementation()
    python_version = platform.python_version()
    version_tuple = tuple(sys.version_info[:3])
    runtime_system = platform.system()
    runtime_machine = platform.machine()
    logical_cpu_count = os.cpu_count() or 0
    physical_memory_bytes = _physical_memory_bytes()

    provider_root = provider_repository.expanduser().resolve()
    provider_identity = load_metric_adapter_contract(root).provider
    provider_verified = False
    provider_error: str | None = None
    try:
        PinnedNeuralGeometryProvider(
            provider_root,
            provider_identity,
        ).verify()
        provider_verified = True
    except ProviderExecutionError as exc:
        provider_error = str(exc)

    output_metadata = resolved_output_root.stat()
    permission_precheck = os.access(
        resolved_output_root,
        os.W_OK | os.X_OK,
    )
    output_free_bytes = shutil.disk_usage(resolved_output_root).free
    output_after = _directory_fingerprint(resolved_output_root)
    output_unchanged = output_before == output_after

    checks = (
        _check(
            "source_repository_origin",
            "PASS" if source_origin == contract.required_origin else "FAIL",
            "exact required origin observed" if source_origin == contract.required_origin else "origin mismatch",
        ),
        _check(
            "source_repository_branch",
            "PASS" if source_branch == contract.required_branch else "FAIL",
            "exact required branch observed" if source_branch == contract.required_branch else "branch mismatch",
        ),
        _check(
            "source_repository_cleanliness",
            "PASS" if source_clean else "BLOCKED_FOR_RUN",
            "working tree is clean" if source_clean else "dirty tree is observable but cannot bind a run",
        ),
        _check(
            "python_implementation",
            "PASS" if python_implementation == contract.required_python_implementation else "FAIL",
            f"observed {python_implementation}",
        ),
        _check(
            "python_version",
            "PASS" if version_tuple >= contract.minimum_python_version else "FAIL",
            f"observed {python_version}",
        ),
        _check(
            "runtime_system",
            "PASS" if runtime_system in contract.supported_systems else "FAIL",
            f"observed {runtime_system}",
        ),
        _check(
            "logical_cpu_count",
            "PASS" if logical_cpu_count >= contract.minimum_logical_cpu_count else "FAIL",
            f"observed {logical_cpu_count}",
        ),
        _check(
            "physical_memory_guardrail",
            "PASS" if physical_memory_bytes >= contract.minimum_physical_memory_bytes else "FAIL",
            f"observed {physical_memory_bytes} bytes",
        ),
        _check(
            "exact_provider_identity",
            "PASS" if provider_verified else "FAIL",
            "exact revision and digests verified" if provider_verified else (provider_error or "provider verification failed"),
        ),
        _check(
            "output_root_permission_precheck",
            "PASS" if permission_precheck else "FAIL",
            "write and search access reported" if permission_precheck else "write or search access not reported",
        ),
        _check(
            "output_root_free_byte_guardrail",
            "PASS" if output_free_bytes >= contract.minimum_output_free_bytes else "FAIL",
            f"observed {output_free_bytes} free bytes",
        ),
        _check(
            "output_root_mutation_sentinel",
            "PASS" if output_unchanged else "FAIL",
            "directory metadata unchanged" if output_unchanged else "directory metadata changed during preflight",
        ),
        _check(
            "atomic_publish_capability",
            "NOT_PROBED_READ_ONLY",
            "a write probe is forbidden; B0.15 writer remains fail-closed",
        ),
    )
    hard_failure = any(check["status"] == "FAIL" for check in checks)
    status = (
        PreflightConformanceStatus.FAIL_RUN_NOT_AUTHORIZED
        if hard_failure
        else PreflightConformanceStatus.PASS_RUN_NOT_AUTHORIZED
    )
    run_blockers = list(contract.remaining_blockers)
    if not source_clean:
        run_blockers.append("source_repository_not_clean")
    if hard_failure:
        run_blockers.append("preflight_guardrail_failed")

    source_repository = {
        "root": str(root),
        "origin": source_origin,
        "branch": source_branch,
        "head_revision": source_head,
        "working_tree_clean": source_clean,
        "clean_revision_receipt_issued": False,
    }
    runtime = {
        "python_implementation": python_implementation,
        "python_version": python_version,
        "system": runtime_system,
        "machine": runtime_machine,
        "logical_cpu_count": logical_cpu_count,
        "physical_memory_bytes": physical_memory_bytes,
    }
    provider = {
        "repository_root": str(provider_root),
        "owner_repository": provider_identity.owner_repository,
        "reference_revision": provider_identity.reference_revision,
        "implementation_sha256": provider_identity.implementation_sha256,
        "protocol_file_sha256": provider_identity.protocol_file_sha256,
        "protocol_canonical_sha256": provider_identity.protocol_canonical_sha256,
        "exact_revision_verified": provider_verified,
        "provider_executed": False,
        "verification_error": provider_error,
    }
    capacity = {
        "classification": "TOPOLOGY_DERIVED_CONSERVATIVE_ADMISSION_GUARDRAIL_NOT_BENCHMARK",
        "estimated_peak_working_set_bytes": contract.estimated_peak_working_set_bytes,
        "minimum_physical_memory_bytes": contract.minimum_physical_memory_bytes,
        "estimated_output_and_temp_bytes": contract.estimated_output_and_temp_bytes,
        "minimum_output_free_bytes": contract.minimum_output_free_bytes,
        "observed_physical_memory_bytes": physical_memory_bytes,
        "observed_output_free_bytes": output_free_bytes,
        "guardrails_passed": (
            physical_memory_bytes >= contract.minimum_physical_memory_bytes
            and output_free_bytes >= contract.minimum_output_free_bytes
        ),
        "empirically_benchmarked": False,
    }
    output = {
        "resolved_path": str(resolved_output_root),
        "exists": True,
        "is_directory": True,
        "is_symlink": False,
        "outside_repository": True,
        "permission_precheck_passed": permission_precheck,
        "filesystem_device": output_metadata.st_dev,
        "atomic_publish_capability": "NOT_PROBED_READ_ONLY",
        "unchanged_during_preflight": output_unchanged,
    }
    preliminary = {
        "schema_uri": PREFLIGHT_RECEIPT_SCHEMA_URI,
        "schema_version": "0.1",
        "contract_id": contract.contract_id,
        "contract_sha256": file_sha256(root / PREFLIGHT_RELATIVE_PATH),
        "status": status.value,
        "preflight_id": contract.preflight_id,
        "run_bound": False,
        "run_id": None,
        "source_repository": source_repository,
        "runtime": runtime,
        "provider": provider,
        "capacity": capacity,
        "output_root": output,
        "checks": list(checks),
        "run_blockers": run_blockers,
        "read_only": True,
        "receipt_persisted": False,
        "development_split_consumed": False,
        "reserved_splits_consumed": False,
        "execution_ready": False,
        "execution_command_available": False,
        "evidence_class": contract.evidence_class,
        "scientific_claim_authority": contract.scientific_claim_authority,
    }
    content_sha256 = canonical_json_sha256(preliminary)
    receipt = DevelopmentRuntimePreflightReceipt(
        schema_version="0.1",
        contract_id=contract.contract_id,
        contract_sha256=preliminary["contract_sha256"],
        status=status,
        preflight_id=contract.preflight_id,
        source_repository=source_repository,
        runtime=runtime,
        provider=provider,
        capacity=capacity,
        output_root=output,
        checks=checks,
        run_blockers=tuple(run_blockers),
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
        content_sha256=content_sha256,
    )
    report = validate_development_runtime_preflight_receipt(
        receipt.as_mapping(),
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise PreflightAuthorizationError(
            f"collected B0.17 receipt failed validation: {rendered}"
        )
    return receipt


def validate_development_runtime_preflight_receipt(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate a B0.17 receipt without converting it into run authority."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping) or set(value) != _RECEIPT_KEYS:
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="PREFLIGHT_RECEIPT_SHAPE_INVALID",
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
            code="PREFLIGHT_RECEIPT_ENCODING_INVALID",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )

    content_sha256 = value.get("content_sha256")
    if not _is_sha256(content_sha256) or content_sha256 != _receipt_content_sha256(value):
        _issue(
            issues,
            code="PREFLIGHT_RECEIPT_DIGEST_INVALID",
            path="$.content_sha256",
            message="must digest the exact receipt excluding content_sha256",
        )

    try:
        checks = value["checks"]
        source = value["source_repository"]
        runtime = value["runtime"]
        provider = value["provider"]
        capacity = value["capacity"]
        output = value["output_root"]
        blockers = value["run_blockers"]
    except KeyError as exc:
        _issue(
            issues,
            code="PREFLIGHT_RECEIPT_SHAPE_INVALID",
            path="$",
            message=f"missing field: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    source_valid = (
        isinstance(source, Mapping)
        and set(source) == _SOURCE_KEYS
        and isinstance(source.get("root"), str)
        and bool(source.get("root"))
        and isinstance(source.get("origin"), str)
        and bool(source.get("origin"))
        and isinstance(source.get("branch"), str)
        and bool(source.get("branch"))
        and _is_git_sha(source.get("head_revision"))
        and isinstance(source.get("working_tree_clean"), bool)
        and source.get("clean_revision_receipt_issued") is False
    )
    runtime_version = (
        _python_version_tuple(runtime.get("python_version"))
        if isinstance(runtime, Mapping)
        else None
    )
    runtime_valid = (
        isinstance(runtime, Mapping)
        and set(runtime) == _RUNTIME_KEYS
        and isinstance(runtime.get("python_implementation"), str)
        and bool(runtime.get("python_implementation"))
        and runtime_version is not None
        and isinstance(runtime.get("system"), str)
        and bool(runtime.get("system"))
        and isinstance(runtime.get("machine"), str)
        and bool(runtime.get("machine"))
        and _is_nonnegative_integer(runtime.get("logical_cpu_count"))
        and _is_nonnegative_integer(runtime.get("physical_memory_bytes"))
    )
    provider_error = (
        provider.get("verification_error")
        if isinstance(provider, Mapping)
        else None
    )
    provider_verified = (
        provider.get("exact_revision_verified")
        if isinstance(provider, Mapping)
        else None
    )
    provider_valid = (
        isinstance(provider, Mapping)
        and set(provider) == _PROVIDER_KEYS
        and isinstance(provider.get("repository_root"), str)
        and bool(provider.get("repository_root"))
        and isinstance(provider.get("owner_repository"), str)
        and bool(provider.get("owner_repository"))
        and _is_git_sha(provider.get("reference_revision"))
        and _is_sha256(provider.get("implementation_sha256"))
        and _is_sha256(provider.get("protocol_file_sha256"))
        and _is_sha256(provider.get("protocol_canonical_sha256"))
        and isinstance(provider_verified, bool)
        and provider.get("provider_executed") is False
        and (
            (provider_verified is True and provider_error is None)
            or (
                provider_verified is False
                and isinstance(provider_error, str)
                and bool(provider_error)
            )
        )
    )
    capacity_valid = (
        isinstance(capacity, Mapping)
        and set(capacity) == _CAPACITY_KEYS
        and capacity.get("classification")
        == "TOPOLOGY_DERIVED_CONSERVATIVE_ADMISSION_GUARDRAIL_NOT_BENCHMARK"
        and all(
            _is_positive_integer(capacity.get(key))
            for key in (
                "estimated_peak_working_set_bytes",
                "minimum_physical_memory_bytes",
                "estimated_output_and_temp_bytes",
                "minimum_output_free_bytes",
            )
        )
        and _is_nonnegative_integer(
            capacity.get("observed_physical_memory_bytes")
        )
        and _is_nonnegative_integer(capacity.get("observed_output_free_bytes"))
        and isinstance(capacity.get("guardrails_passed"), bool)
        and capacity.get("empirically_benchmarked") is False
        and capacity.get("guardrails_passed")
        is (
            capacity.get("observed_physical_memory_bytes", 0)
            >= capacity.get("minimum_physical_memory_bytes", 1)
            and capacity.get("observed_output_free_bytes", 0)
            >= capacity.get("minimum_output_free_bytes", 1)
        )
    )
    output_path = (
        Path(output.get("resolved_path"))
        if isinstance(output, Mapping)
        and isinstance(output.get("resolved_path"), str)
        and output.get("resolved_path")
        else None
    )
    output_valid = (
        isinstance(output, Mapping)
        and set(output) == _OUTPUT_KEYS
        and output_path is not None
        and output_path.is_absolute()
        and output.get("exists") is True
        and output.get("is_directory") is True
        and output.get("is_symlink") is False
        and output.get("outside_repository") is True
        and isinstance(output.get("permission_precheck_passed"), bool)
        and _is_nonnegative_integer(output.get("filesystem_device"))
        and output.get("atomic_publish_capability") == "NOT_PROBED_READ_ONLY"
        and isinstance(output.get("unchanged_during_preflight"), bool)
    )
    if not all(
        (
            source_valid,
            runtime_valid,
            provider_valid,
            capacity_valid,
            output_valid,
        )
    ):
        _issue(
            issues,
            code="PREFLIGHT_RECEIPT_POLICY_INVALID",
            path="$",
            message=(
                "receipt must preserve closed and internally consistent "
                "source, runtime, provider, capacity, and output policy"
            ),
        )

    check_keys = {"check_id", "status", "detail"}
    checks_valid = (
        isinstance(checks, list)
        and len(checks) == len(_CHECK_IDS)
        and all(
            isinstance(check, Mapping)
            and set(check) == check_keys
            and check.get("check_id") == _CHECK_IDS[index]
            and check.get("status")
            in {"PASS", "FAIL", "BLOCKED_FOR_RUN", "NOT_PROBED_READ_ONLY"}
            and isinstance(check.get("detail"), str)
            and bool(check.get("detail"))
            for index, check in enumerate(checks)
        )
    )
    if not checks_valid:
        _issue(
            issues,
            code="PREFLIGHT_RECEIPT_CHECKS_INVALID",
            path="$.checks",
            message="checks must preserve the exact ordered frozen check roster",
        )
    elif all(
        (
            source_valid,
            runtime_valid,
            provider_valid,
            capacity_valid,
            output_valid,
        )
    ):
        assert runtime_version is not None
        expected_check_statuses = (
            "PASS"
            if source.get("origin")
            in {
                "git@github.com:InvariantDynamics/neural-observatory-mitnc.git",
                "https://github.com/InvariantDynamics/neural-observatory-mitnc.git",
                "https://github.com/InvariantDynamics/neural-observatory-mitnc",
            }
            else "FAIL",
            "PASS" if source.get("branch") == "main" else "FAIL",
            "PASS"
            if source.get("working_tree_clean") is True
            else "BLOCKED_FOR_RUN",
            "PASS"
            if runtime.get("python_implementation") == "CPython"
            else "FAIL",
            "PASS" if runtime_version >= (3, 11, 0) else "FAIL",
            "PASS" if runtime.get("system") in {"Darwin", "Linux"} else "FAIL",
            "PASS" if runtime.get("logical_cpu_count", 0) >= 1 else "FAIL",
            "PASS"
            if runtime.get("physical_memory_bytes", 0)
            >= capacity.get("minimum_physical_memory_bytes", 1)
            else "FAIL",
            "PASS" if provider_verified is True else "FAIL",
            "PASS"
            if output.get("permission_precheck_passed") is True
            else "FAIL",
            "PASS"
            if capacity.get("observed_output_free_bytes", 0)
            >= capacity.get("minimum_output_free_bytes", 1)
            else "FAIL",
            "PASS"
            if output.get("unchanged_during_preflight") is True
            else "FAIL",
            "NOT_PROBED_READ_ONLY",
        )
        actual_check_statuses = tuple(check["status"] for check in checks)
        if actual_check_statuses != expected_check_statuses:
            _issue(
                issues,
                code="PREFLIGHT_RECEIPT_CHECKS_INVALID",
                path="$.checks",
                message="check statuses must agree with the observed receipt fields",
            )
        has_failure = any(check["status"] == "FAIL" for check in checks)
        expected_status = (
            PreflightConformanceStatus.FAIL_RUN_NOT_AUTHORIZED.value
            if has_failure
            else PreflightConformanceStatus.PASS_RUN_NOT_AUTHORIZED.value
        )
        if value.get("status") != expected_status:
            _issue(
                issues,
                code="PREFLIGHT_RECEIPT_STATUS_INVALID",
                path="$.status",
                message="status must agree with fail-closed check results",
            )

    if (
        value.get("schema_uri") != PREFLIGHT_RECEIPT_SCHEMA_URI
        or value.get("schema_version") != "0.1"
        or value.get("contract_id")
        != "b0-development-runtime-preflight-conformance-v0.1"
        or value.get("preflight_id") != "b0-17-read-only-conformance"
        or value.get("run_bound") is not False
        or value.get("run_id") is not None
        or value.get("read_only") is not True
        or value.get("receipt_persisted") is not False
        or value.get("development_split_consumed") is not False
        or value.get("reserved_splits_consumed") is not False
        or value.get("execution_ready") is not False
        or value.get("execution_command_available") is not False
        or value.get("evidence_class")
        != "E1_READ_ONLY_PREFLIGHT_CONFORMANCE_ONLY"
        or value.get("scientific_claim_authority") != "NONE"
    ):
        _issue(
            issues,
            code="PREFLIGHT_RECEIPT_AUTHORITY_INVALID",
            path="$",
            message="receipt must remain ephemeral, non-run-bound, and nonclaiming",
        )

    expected_blockers = list(_BASE_RUN_BLOCKERS)
    if source_valid and source.get("working_tree_clean") is False:
        expected_blockers.append("source_repository_not_clean")
    if checks_valid and any(check["status"] == "FAIL" for check in checks):
        expected_blockers.append("preflight_guardrail_failed")
    if not isinstance(blockers, list) or blockers != expected_blockers:
        _issue(
            issues,
            code="PREFLIGHT_RECEIPT_BLOCKERS_INVALID",
            path="$.run_blockers",
            message="must exactly preserve base and observed run blockers in order",
        )

    if repo_root is not None:
        root = repo_root.resolve()
        try:
            contract = load_development_runtime_preflight_contract(root)
        except (OSError, ValueError) as exc:
            _issue(
                issues,
                code="PREFLIGHT_RECEIPT_CONTRACT_INVALID",
                path="$.contract_sha256",
                message=f"cannot validate live contract: {exc}",
            )
        else:
            identity = load_metric_adapter_contract(root).provider
            output_inside_repository = (
                output_path is None
                or output_path == root
                or root in output_path.parents
            )
            if (
                not isinstance(source, Mapping)
                or not isinstance(provider, Mapping)
                or not isinstance(capacity, Mapping)
                or value.get("contract_sha256")
                != file_sha256(root / PREFLIGHT_RELATIVE_PATH)
                or source.get("root") != str(root)
                or value.get("evidence_class") != contract.evidence_class
                or output_inside_repository
                or capacity.get("estimated_peak_working_set_bytes")
                != contract.estimated_peak_working_set_bytes
                or capacity.get("minimum_physical_memory_bytes")
                != contract.minimum_physical_memory_bytes
                or capacity.get("estimated_output_and_temp_bytes")
                != contract.estimated_output_and_temp_bytes
                or capacity.get("minimum_output_free_bytes")
                != contract.minimum_output_free_bytes
                or provider.get("owner_repository")
                != identity.owner_repository
                or provider.get("reference_revision")
                != identity.reference_revision
                or provider.get("implementation_sha256")
                != identity.implementation_sha256
                or provider.get("protocol_file_sha256")
                != identity.protocol_file_sha256
                or provider.get("protocol_canonical_sha256")
                != identity.protocol_canonical_sha256
            ):
                _issue(
                    issues,
                    code="PREFLIGHT_RECEIPT_CONTRACT_INVALID",
                    path="$.contract_sha256",
                    message="must bind the exact live B0.17 contract and repository",
                )

    return ProtocolValidationReport(tuple(issues))
