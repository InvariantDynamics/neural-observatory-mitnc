"""B0.16 bounded multi-seed matrix-runner conformance.

The full roster is exercised with invented digest-only summaries. Numeric
equivalence is limited to the already-authorized B0.10 seed-1101 sentinel.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from enum import Enum
import hashlib
import json
from pathlib import Path
from typing import Any

from .execution_plan import (
    PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    load_development_pilot_execution_plan,
)
from .matrix import (
    MATRIX_RELATIVE_PATH,
    DevelopmentDegradationMatrixResult,
    MatrixStatus,
    load_development_degradation_matrix_contract,
    run_development_degradation_matrix_sentinel,
)
from .metrics import canonical_json_sha256
from .protocols import (
    SPLIT_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
    load_b0_records,
)
from .result_package import (
    RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
    load_development_result_package_contract,
)
from .synthetic import DevelopmentSurface, generate_development_surface


MULTI_SEED_RUNNER_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-multi-seed-matrix-runner-conformance-v0.1.schema.json"
)
MULTI_SEED_RUNNER_RELATIVE_PATH = Path(
    "protocols/b0/"
    "development-multi-seed-matrix-runner-conformance-v0.1.json"
)
EXPECTED_MULTI_SEED_RUNNER_CANONICAL_SHA256 = (
    "dc6a6e0dcc999ad91a5e943cb21905855c4a14426d0f6b550b3dc35c407f1324"
)


class MultiSeedRunnerStatus(str, Enum):
    COMPOSED_INVENTED_ROSTER_AND_SINGLE_SEED_B0_10_EQUIVALENCE = (
        "COMPOSED_INVENTED_ROSTER_AND_SINGLE_SEED_B0_10_EQUIVALENCE"
    )


class MultiSeedRunnerAuthorizationError(ValueError):
    """Raised when B0.16 scope or atomic orchestration invariants fail."""


@dataclass(frozen=True, slots=True)
class DevelopmentMultiSeedRunnerContract:
    contract_id: str
    development_seed_roster: tuple[int, ...]
    equivalence_seed: int
    surface_steps: int
    artifact_count_per_seed: int
    decoder_families: tuple[str, ...]
    record_count_per_seed: int
    nominal_total_record_count: int
    expected_matrix_status: str
    fixture_id: str
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class SeedMatrixSummary:
    source_seed: int
    matrix_status: str
    artifact_count: int
    record_count: int
    record_abstention_count: int
    matrix_content_sha256: str
    matrix_result_sha256: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "source_seed": self.source_seed,
            "matrix_status": self.matrix_status,
            "artifact_count": self.artifact_count,
            "record_count": self.record_count,
            "record_abstention_count": self.record_abstention_count,
            "matrix_content_sha256": self.matrix_content_sha256,
            "matrix_result_sha256": self.matrix_result_sha256,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentMultiSeedRunnerConformanceResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: MultiSeedRunnerStatus
    fixture_id: str
    invented_seed_summaries: tuple[SeedMatrixSummary, ...]
    invented_nominal_record_count: int
    actual_equivalence_seed: int
    actual_equivalence_summary: SeedMatrixSummary
    b0_10_full_mapping_equivalent: bool
    b0_10_reference_result_sha256: str
    b0_10_runner_result_sha256: str
    development_surfaces_generated: int
    actual_development_seed_count: int
    multi_seed_development_values_materialized: bool
    matrix_rows_embedded: bool
    feature_or_decoder_values_embedded: bool
    fold_losses_computed: bool
    estimands_computed: bool
    result_package_written: bool
    development_split_consumed: bool
    reserved_splits_consumed: bool
    execution_ready: bool
    scientific_claim_ready: bool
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
            "invented_seed_summary_count": len(self.invented_seed_summaries),
            "invented_seed_summaries": [
                summary.as_mapping()
                for summary in self.invented_seed_summaries
            ],
            "invented_nominal_record_count": (
                self.invented_nominal_record_count
            ),
            "actual_equivalence_seed": self.actual_equivalence_seed,
            "actual_equivalence_summary": (
                self.actual_equivalence_summary.as_mapping()
            ),
            "b0_10_full_mapping_equivalent": (
                self.b0_10_full_mapping_equivalent
            ),
            "b0_10_reference_result_sha256": (
                self.b0_10_reference_result_sha256
            ),
            "b0_10_runner_result_sha256": self.b0_10_runner_result_sha256,
            "development_surfaces_generated": (
                self.development_surfaces_generated
            ),
            "actual_development_seed_count": (
                self.actual_development_seed_count
            ),
            "multi_seed_development_values_materialized": (
                self.multi_seed_development_values_materialized
            ),
            "matrix_rows_embedded": self.matrix_rows_embedded,
            "feature_or_decoder_values_embedded": (
                self.feature_or_decoder_values_embedded
            ),
            "fold_losses_computed": self.fold_losses_computed,
            "estimands_computed": self.estimands_computed,
            "result_package_written": self.result_package_written,
            "development_split_consumed": self.development_split_consumed,
            "reserved_splits_consumed": self.reserved_splits_consumed,
            "execution_ready": self.execution_ready,
            "scientific_claim_ready": self.scientific_claim_ready,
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


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def validate_development_multi_seed_runner_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate B0.16 without opening a numeric multi-seed execution path."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="MULTI_SEED_RUNNER_CONTRACT_TYPE",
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
            code="MULTI_SEED_RUNNER_CONTRACT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_MULTI_SEED_RUNNER_CANONICAL_SHA256:
        _issue(
            issues,
            code="MULTI_SEED_RUNNER_CONTRACT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.16 runner contract; "
                f"expected={EXPECTED_MULTI_SEED_RUNNER_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )
    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    try:
        plan = load_development_pilot_execution_plan(root)
        matrix = load_development_degradation_matrix_contract(root)
        load_development_result_package_contract(root)
        _, split = load_b0_records(root)
        bindings = value["bindings"]
        scope = value["runner_scope"]
        fixture = value["invented_orchestration_fixture"]
        equivalence = value["single_seed_equivalence"]
        activation = value["activation_effect"]
        authority = value["authority"]
        result_package_value = json.loads(
            (root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="MULTI_SEED_RUNNER_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate upstream contracts: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    expected_bindings = {
        "execution_plan_contract": PILOT_EXECUTION_PLAN_RELATIVE_PATH,
        "degradation_matrix_contract": MATRIX_RELATIVE_PATH,
        "result_package_conformance_contract": (
            RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH
        ),
        "split_manifest": SPLIT_RELATIVE_PATH,
    }
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="MULTI_SEED_RUNNER_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the four frozen bindings",
        )
    else:
        for name, relative_path in expected_bindings.items():
            expected = {
                "path": relative_path.as_posix(),
                "sha256": file_sha256(root / relative_path),
            }
            if (
                not isinstance(bindings[name], Mapping)
                or bindings[name] != expected
            ):
                _issue(
                    issues,
                    code="MULTI_SEED_RUNNER_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    scope_map = scope if isinstance(scope, Mapping) else {}
    fixture_map = fixture if isinstance(fixture, Mapping) else {}
    equivalence_map = (
        equivalence if isinstance(equivalence, Mapping) else {}
    )
    split_consumed = any(
        partition.consumed for _, partition in split.partitions
    )
    if (
        tuple(scope_map.get("development_seed_roster", ()))
        != plan.development_seeds
        or scope_map.get("invented_orchestration_seed_count")
        != len(plan.development_seeds)
        or scope_map.get("actual_B0.10_equivalence_seed") != matrix.seed
        or scope_map.get("actual_B0.10_equivalence_seed_count") != 1
        or scope_map.get("surface_steps") != matrix.surface_steps
        or scope_map.get("artifact_count_per_seed")
        != matrix.expected_artifact_count
        or tuple(scope_map.get("decoder_families", ()))
        != matrix.decoder_families
        or scope_map.get("nominal_record_count_per_seed")
        != matrix.expected_record_count
        or scope_map.get("invented_nominal_total_record_count")
        != plan.nominal_total_record_count
        or scope_map.get("public_all_development_numeric_runner_available")
        is not False
        or scope_map.get("complete_development_pilot_executed") is not False
        or fixture_map.get("development_surfaces_generated") is not False
        or fixture_map.get("development_feature_values_read") is not False
        or fixture_map.get("provider_or_decoder_executed") is not False
        or fixture_map.get("matrix_rows_materialized") is not False
        or equivalence_map.get("seed") != matrix.seed
        or equivalence_map.get("expected_artifact_count")
        != matrix.expected_artifact_count
        or equivalence_map.get("expected_record_count")
        != matrix.expected_record_count
        or equivalence_map.get("values_retained_or_emitted") is not False
        or equivalence_map.get("result_package_written") is not False
        or split_consumed
    ):
        _issue(
            issues,
            code="MULTI_SEED_RUNNER_SCOPE_INVALID",
            path="$.runner_scope",
            message="must preserve invented roster and seed-1101-only scope",
        )

    activation_map = activation if isinstance(activation, Mapping) else {}
    authority_map = authority if isinstance(authority, Mapping) else {}
    previous_blockers = result_package_value.get(
        "activation_effect", {}
    ).get("remaining_B0.13_blockers_after_B0.14_and_B0.15", ())
    if (
        "multi_seed_runner_not_implemented" not in previous_blockers
        or activation_map.get("resolved_B0.13_blocker")
        != "multi_seed_runner_not_implemented"
        or activation_map.get("development_pilot_result_retention_authorized")
        is not False
        or activation_map.get("execution_ready") is not False
        or activation_map.get("execution_command_available") is not False
        or activation_map.get("development_split_consumed") is not False
        or activation_map.get("reserved_splits_consumed") is not False
        or authority_map.get("execution_authority")
        != (
            "INVENTED_MULTI_SEED_ORCHESTRATION_AND_SINGLE_SEED_B0_10_"
            "EQUIVALENCE_ONLY"
        )
    ):
        _issue(
            issues,
            code="MULTI_SEED_RUNNER_AUTHORITY_INVALID",
            path="$.activation_effect",
            message="must resolve implementation only while execution stays closed",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_multi_seed_runner_contract(
    repo_root: Path,
) -> DevelopmentMultiSeedRunnerContract:
    root = repo_root.resolve()
    value = json.loads(
        (root / MULTI_SEED_RUNNER_RELATIVE_PATH).read_text(encoding="utf-8")
    )
    report = validate_development_multi_seed_runner_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.16 multi-seed runner contract: {rendered}")
    scope = value["runner_scope"]
    fixture = value["invented_orchestration_fixture"]
    equivalence = value["single_seed_equivalence"]
    return DevelopmentMultiSeedRunnerContract(
        contract_id=value["contract_id"],
        development_seed_roster=tuple(scope["development_seed_roster"]),
        equivalence_seed=scope["actual_B0.10_equivalence_seed"],
        surface_steps=scope["surface_steps"],
        artifact_count_per_seed=scope["artifact_count_per_seed"],
        decoder_families=tuple(scope["decoder_families"]),
        record_count_per_seed=scope["nominal_record_count_per_seed"],
        nominal_total_record_count=scope[
            "invented_nominal_total_record_count"
        ],
        expected_matrix_status=equivalence["expected_status"],
        fixture_id=fixture["fixture_id"],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _invented_digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def _invented_seed_summary(
    contract: DevelopmentMultiSeedRunnerContract,
    source_seed: int,
) -> SeedMatrixSummary:
    prefix = f"{contract.fixture_id}:{source_seed}"
    return SeedMatrixSummary(
        source_seed=source_seed,
        matrix_status=contract.expected_matrix_status,
        artifact_count=contract.artifact_count_per_seed,
        record_count=contract.record_count_per_seed,
        record_abstention_count=0,
        matrix_content_sha256=_invented_digest(f"{prefix}:matrix-content"),
        matrix_result_sha256=_invented_digest(f"{prefix}:matrix-result"),
    )


def _summary_from_matrix_result(
    result: DevelopmentDegradationMatrixResult,
) -> SeedMatrixSummary:
    return SeedMatrixSummary(
        source_seed=result.source_seed,
        matrix_status=result.status.value,
        artifact_count=len(result.artifact_bindings),
        record_count=len(result.records),
        record_abstention_count=len(result.record_abstentions),
        matrix_content_sha256=result.matrix_content_sha256,
        matrix_result_sha256=canonical_json_sha256(result.as_mapping()),
    )


def _compose_seed_matrix_summaries(
    expected_seeds: Sequence[int],
    *,
    builder: Callable[[int], SeedMatrixSummary],
    expected_status: str,
    expected_artifact_count: int,
    expected_record_count: int,
) -> tuple[SeedMatrixSummary, ...]:
    """Compose validated summaries locally and return only a complete tuple."""

    canonical_seeds = tuple(expected_seeds)
    if not canonical_seeds or canonical_seeds != tuple(sorted(canonical_seeds)):
        raise MultiSeedRunnerAuthorizationError(
            "EXPECTED_SEED_ROSTER_NOT_CANONICAL"
        )
    if len(canonical_seeds) != len(set(canonical_seeds)):
        raise MultiSeedRunnerAuthorizationError(
            "EXPECTED_SEED_ROSTER_DUPLICATE"
        )

    pending: list[SeedMatrixSummary] = []
    for expected_seed in canonical_seeds:
        try:
            summary = builder(expected_seed)
        except Exception as exc:
            raise MultiSeedRunnerAuthorizationError(
                f"SEED_BUILDER_FAILED:{expected_seed}:{type(exc).__name__}"
            ) from exc
        if not isinstance(summary, SeedMatrixSummary):
            raise MultiSeedRunnerAuthorizationError(
                f"SEED_SUMMARY_TYPE_INVALID:{expected_seed}"
            )
        if summary.source_seed != expected_seed:
            raise MultiSeedRunnerAuthorizationError(
                f"SEED_SUMMARY_ID_INVALID:{expected_seed}"
            )
        if (
            summary.matrix_status != expected_status
            or summary.artifact_count != expected_artifact_count
            or summary.record_count != expected_record_count
            or summary.record_abstention_count != 0
            or not _is_sha256(summary.matrix_content_sha256)
            or not _is_sha256(summary.matrix_result_sha256)
        ):
            raise MultiSeedRunnerAuthorizationError(
                f"SEED_SUMMARY_CONTENT_INVALID:{expected_seed}"
            )
        pending.append(summary)

    completed = tuple(pending)
    if tuple(summary.source_seed for summary in completed) != canonical_seeds:
        raise MultiSeedRunnerAuthorizationError("SEED_SUMMARY_ORDER_INVALID")
    return completed


def compose_invented_multi_seed_matrix_summaries(
    repo_root: Path,
) -> tuple[SeedMatrixSummary, ...]:
    """Exercise exact 12-seed orchestration with invented summaries only."""

    contract = load_development_multi_seed_runner_contract(repo_root)
    return _compose_seed_matrix_summaries(
        contract.development_seed_roster,
        builder=lambda seed: _invented_seed_summary(contract, seed),
        expected_status=contract.expected_matrix_status,
        expected_artifact_count=contract.artifact_count_per_seed,
        expected_record_count=contract.record_count_per_seed,
    )


def _run_seed_matrix_adapter(
    repo_root: Path,
    *,
    contract: DevelopmentMultiSeedRunnerContract,
    seed: int,
    surface: DevelopmentSurface,
    provider_repository: Path,
) -> DevelopmentDegradationMatrixResult:
    if seed != contract.equivalence_seed or surface.receipt.seed != seed:
        raise MultiSeedRunnerAuthorizationError(
            "B0.16 adapter permits only the B0.10 seed-1101 sentinel"
        )
    return run_development_degradation_matrix_sentinel(
        repo_root,
        surface=surface,
        provider_repository=provider_repository,
    )


def run_development_multi_seed_runner_conformance(
    repo_root: Path,
    *,
    provider_repository: Path,
) -> DevelopmentMultiSeedRunnerConformanceResult:
    """Run invented roster orchestration and exact seed-1101 equivalence."""

    root = repo_root.resolve()
    contract = load_development_multi_seed_runner_contract(root)
    surface = generate_development_surface(
        root,
        seed=contract.equivalence_seed,
        steps=contract.surface_steps,
    )
    reference_result = run_development_degradation_matrix_sentinel(
        root,
        surface=surface,
        provider_repository=provider_repository,
    )
    runner_result = _run_seed_matrix_adapter(
        root,
        contract=contract,
        seed=contract.equivalence_seed,
        surface=surface,
        provider_repository=provider_repository,
    )
    reference_mapping = reference_result.as_mapping()
    runner_mapping = runner_result.as_mapping()
    reference_sha256 = canonical_json_sha256(reference_mapping)
    runner_sha256 = canonical_json_sha256(runner_mapping)
    if (
        reference_result.status
        is not MatrixStatus.COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS
        or runner_result.status
        is not MatrixStatus.COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS
        or reference_mapping != runner_mapping
        or reference_sha256 != runner_sha256
    ):
        raise MultiSeedRunnerAuthorizationError(
            "B0_10_EXACT_EQUIVALENCE_INVALID"
        )

    equivalence_summaries = _compose_seed_matrix_summaries(
        (contract.equivalence_seed,),
        builder=lambda _seed: _summary_from_matrix_result(runner_result),
        expected_status=contract.expected_matrix_status,
        expected_artifact_count=contract.artifact_count_per_seed,
        expected_record_count=contract.record_count_per_seed,
    )
    invented_summaries = compose_invented_multi_seed_matrix_summaries(root)
    result = DevelopmentMultiSeedRunnerConformanceResult(
        schema_version="b0.development_multi_seed_runner_conformance.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / MULTI_SEED_RUNNER_RELATIVE_PATH),
        status=(
            MultiSeedRunnerStatus
            .COMPOSED_INVENTED_ROSTER_AND_SINGLE_SEED_B0_10_EQUIVALENCE
        ),
        fixture_id=contract.fixture_id,
        invented_seed_summaries=invented_summaries,
        invented_nominal_record_count=contract.nominal_total_record_count,
        actual_equivalence_seed=contract.equivalence_seed,
        actual_equivalence_summary=equivalence_summaries[0],
        b0_10_full_mapping_equivalent=True,
        b0_10_reference_result_sha256=reference_sha256,
        b0_10_runner_result_sha256=runner_sha256,
        development_surfaces_generated=1,
        actual_development_seed_count=1,
        multi_seed_development_values_materialized=False,
        matrix_rows_embedded=False,
        feature_or_decoder_values_embedded=False,
        fold_losses_computed=False,
        estimands_computed=False,
        result_package_written=False,
        development_split_consumed=False,
        reserved_splits_consumed=False,
        execution_ready=False,
        scientific_claim_ready=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
        content_sha256="",
    )
    content_sha256 = canonical_json_sha256(
        result._mapping(include_content_sha256=False)
    )
    return replace(result, content_sha256=content_sha256)
