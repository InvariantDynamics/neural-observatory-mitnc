"""B0.11 two-seed, pre-estimand fold-manifest conformance sentinel."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
import hashlib
import json
from pathlib import Path
from typing import Any

from .matrix import (
    MATRIX_RELATIVE_PATH,
    load_development_degradation_matrix_contract,
)
from .metrics import canonical_json_sha256
from .pilot import (
    PILOT_RELATIVE_PATH,
    load_development_pilot_preregistration,
)
from .protocols import (
    SPLIT_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    SplitRole,
    file_sha256,
    load_b0_records,
)
from .synthetic import (
    DevelopmentSurface,
    generate_development_surface,
    validate_development_surface,
)


FOLD_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-seed-fold-conformance-v0.1.schema.json"
)
FOLD_RELATIVE_PATH = Path(
    "protocols/b0/development-seed-fold-conformance-v0.1.json"
)
EXPECTED_FOLD_CANONICAL_SHA256 = (
    "f9e8bd96085a0043bf8d2891e1fc9b1379c5e127f1124ed0a06961488cff1d93"
)


class FoldStatus(str, Enum):
    COMPOSED_TWO_SEED_FOLD_CONFORMANCE_NO_ESTIMAND = (
        "COMPOSED_TWO_SEED_FOLD_CONFORMANCE_NO_ESTIMAND"
    )
    ABSTAIN_FOLD_CONSTRUCTION_INVALID = (
        "ABSTAIN_FOLD_CONSTRUCTION_INVALID"
    )


class FoldAuthorizationError(ValueError):
    """Raised when a B0.11 request exceeds its two-seed authority."""


@dataclass(frozen=True, slots=True)
class DevelopmentSeedFoldContract:
    contract_id: str
    authorized_seeds: tuple[int, ...]
    surface_steps: int
    artifact_manifest: tuple[tuple[str, tuple[float, ...]], ...]
    decoder_families: tuple[str, ...]
    structural_metrics: tuple[str, ...]
    collapse_eligible: tuple[tuple[str, float], ...]
    expected_row_count_per_seed: int
    expected_total_row_count: int
    expected_fold_count: int
    development_seed_roster: tuple[int, ...]
    permutation_material_contract_id: str
    preregistered_training_seed_requirement: int
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class FoldSourceRow:
    """Value-free row metadata used only for fold-index construction."""

    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    degradation_kind: str
    degradation_level: float
    decoder_family: str
    metric_eligibility: tuple[tuple[str, bool], ...]

    @property
    def join_key(self) -> tuple[int, str, str, str]:
        return (
            self.source_seed,
            self.source_generation_payload_sha256,
            self.observer_artifact_id,
            self.decoder_family,
        )

    @property
    def condition_key(self) -> tuple[str, float, str]:
        return (
            self.degradation_kind,
            self.degradation_level,
            self.decoder_family,
        )

    def eligible(self, metric_id: str) -> bool:
        return dict(self.metric_eligibility).get(metric_id, False)

    def digest_mapping(self) -> dict[str, Any]:
        return {
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "observer_artifact_id": self.observer_artifact_id,
            "degradation_kind": self.degradation_kind,
            "degradation_level": self.degradation_level,
            "decoder_family": self.decoder_family,
            "metric_eligibility": dict(self.metric_eligibility),
        }


@dataclass(frozen=True, slots=True)
class SourceSeedManifest:
    source_seed: int
    source_generation_payload_sha256: str
    row_count: int

    def as_mapping(self) -> dict[str, Any]:
        return {
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "row_count": self.row_count,
        }


@dataclass(frozen=True, slots=True)
class SeedMetricEligibilitySummary:
    metric_id: str
    source_seed: int
    eligible_row_count: int
    abstained_row_count: int

    def as_mapping(self) -> dict[str, Any]:
        return {
            "metric_id": self.metric_id,
            "source_seed": self.source_seed,
            "eligible_row_count": self.eligible_row_count,
            "abstained_row_count": self.abstained_row_count,
        }


@dataclass(frozen=True, slots=True)
class MetricFoldManifest:
    metric_id: str
    decoder_family: str
    held_out_seed: int
    training_seeds: tuple[int, ...]
    training_eligible_row_count: int
    holdout_eligible_row_count: int
    training_row_keys_sha256: str
    holdout_row_keys_sha256: str
    training_condition_set_sha256: str
    holdout_condition_set_sha256: str
    training_holdout_seed_overlap: bool
    training_holdout_join_key_overlap: bool
    estimand_eligible: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "metric_id": self.metric_id,
            "decoder_family": self.decoder_family,
            "held_out_seed": self.held_out_seed,
            "training_seeds": list(self.training_seeds),
            "training_eligible_row_count": self.training_eligible_row_count,
            "holdout_eligible_row_count": self.holdout_eligible_row_count,
            "training_row_keys_sha256": self.training_row_keys_sha256,
            "holdout_row_keys_sha256": self.holdout_row_keys_sha256,
            "training_condition_set_sha256": (
                self.training_condition_set_sha256
            ),
            "holdout_condition_set_sha256": (
                self.holdout_condition_set_sha256
            ),
            "training_holdout_seed_overlap": (
                self.training_holdout_seed_overlap
            ),
            "training_holdout_join_key_overlap": (
                self.training_holdout_join_key_overlap
            ),
            "estimand_eligible": self.estimand_eligible,
        }


@dataclass(frozen=True, slots=True)
class SeedPermutationManifest:
    metric_id: str
    decoder_family: str
    material_sha256: str
    rotation: int
    seed_mapping: tuple[tuple[int, int], ...]
    feature_values_permuted: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "metric_id": self.metric_id,
            "decoder_family": self.decoder_family,
            "material_sha256": self.material_sha256,
            "rotation": self.rotation,
            "seed_mapping": [
                {"target_seed": target, "source_seed": source}
                for target, source in self.seed_mapping
            ],
            "feature_values_permuted": self.feature_values_permuted,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentSeedFoldResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: FoldStatus
    source_manifests: tuple[SourceSeedManifest, ...]
    row_manifest_count: int
    row_manifest_sha256: str
    eligibility_summaries: tuple[SeedMetricEligibilitySummary, ...]
    fold_manifests: tuple[MetricFoldManifest, ...]
    permutation_manifests: tuple[SeedPermutationManifest, ...]
    issues: tuple[str, ...]
    required_training_seed_count: int
    available_training_seed_count_per_fold: int
    meta_model_fitted: bool
    fold_loss_computed: bool
    estimand_computed: bool
    row_keys_embedded: bool
    feature_values_embedded: bool
    decoder_outcomes_embedded: bool
    control_outcomes_embedded: bool
    raw_observations_embedded: bool
    latent_states_embedded: bool
    task_targets_embedded: bool
    predictions_embedded: bool
    model_parameters_embedded: bool
    formal_reports_embedded: bool
    evidence_class: str
    scientific_claim_authority: str
    content_sha256: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "source_manifests": [
                item.as_mapping() for item in self.source_manifests
            ],
            "row_manifest_count": self.row_manifest_count,
            "row_manifest_sha256": self.row_manifest_sha256,
            "eligibility_summaries": [
                item.as_mapping() for item in self.eligibility_summaries
            ],
            "fold_manifest_count": len(self.fold_manifests),
            "fold_manifests": [
                item.as_mapping() for item in self.fold_manifests
            ],
            "permutation_manifest_count": len(self.permutation_manifests),
            "permutation_manifests": [
                item.as_mapping() for item in self.permutation_manifests
            ],
            "issues": list(self.issues),
            "required_training_seed_count": self.required_training_seed_count,
            "available_training_seed_count_per_fold": (
                self.available_training_seed_count_per_fold
            ),
            "meta_model_fitted": self.meta_model_fitted,
            "fold_loss_computed": self.fold_loss_computed,
            "estimand_computed": self.estimand_computed,
            "row_keys_embedded": self.row_keys_embedded,
            "feature_values_embedded": self.feature_values_embedded,
            "decoder_outcomes_embedded": self.decoder_outcomes_embedded,
            "control_outcomes_embedded": self.control_outcomes_embedded,
            "raw_observations_embedded": self.raw_observations_embedded,
            "latent_states_embedded": self.latent_states_embedded,
            "task_targets_embedded": self.task_targets_embedded,
            "predictions_embedded": self.predictions_embedded,
            "model_parameters_embedded": self.model_parameters_embedded,
            "formal_reports_embedded": self.formal_reports_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
            "content_sha256": self.content_sha256,
        }


def validate_development_seed_fold_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate the frozen B0.11 contract and exact live bindings."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="FOLD_CONTRACT_TYPE",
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
                code="FOLD_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_FOLD_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="FOLD_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.11 fold contract; "
                    f"expected={EXPECTED_FOLD_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            _, split = load_b0_records(root)
            pilot = load_development_pilot_preregistration(root)
            matrix = load_development_degradation_matrix_contract(root)
            bindings = value["bindings"]
            scope = value["sentinel_scope"]
            permutation = value["permutation_policy"]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="FOLD_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "split_manifest": SPLIT_RELATIVE_PATH,
                "pilot_preregistration": PILOT_RELATIVE_PATH,
                "degradation_matrix_contract": MATRIX_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="FOLD_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the three frozen bindings",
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
                                code="FOLD_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
            development_seeds = dict(split.partitions)[
                SplitRole.DEVELOPMENT
            ].seeds
            if tuple(scope.get("seeds", ())) != development_seeds[:2]:
                issues.append(
                    ProtocolIssue(
                        code="FOLD_SEED_SCOPE_INVALID",
                        path="$.sentinel_scope.seeds",
                        message="must use the first two development seeds",
                    )
                )
            if (
                tuple(scope.get("structural_metrics", ()))
                != pilot.structural_metrics
                or tuple(scope.get("decoder_families", ()))
                != matrix.decoder_families
            ):
                issues.append(
                    ProtocolIssue(
                        code="FOLD_COMPARISON_SCOPE_INVALID",
                        path="$.sentinel_scope",
                        message="must match the B0.6 metrics and decoders",
                    )
                )
            if (
                tuple(permutation.get("development_seed_roster", ()))
                != development_seeds
                or permutation.get("material_contract_id")
                != pilot.contract_id
            ):
                issues.append(
                    ProtocolIssue(
                        code="FOLD_PERMUTATION_SCOPE_INVALID",
                        path="$.permutation_policy",
                        message="must bind the full development seed roster",
                    )
                )
    return ProtocolValidationReport(tuple(issues))


def load_development_seed_fold_contract(
    repo_root: Path,
) -> DevelopmentSeedFoldContract:
    root = repo_root.resolve()
    value = json.loads((root / FOLD_RELATIVE_PATH).read_text(encoding="utf-8"))
    report = validate_development_seed_fold_contract(value, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.11 seed-fold contract: {rendered}")
    matrix = load_development_degradation_matrix_contract(root)
    scope = value["sentinel_scope"]
    fold = value["fold_policy"]
    permutation = value["permutation_policy"]
    return DevelopmentSeedFoldContract(
        contract_id=value["contract_id"],
        authorized_seeds=tuple(scope["seeds"]),
        surface_steps=scope["surface_steps"],
        artifact_manifest=matrix.artifact_manifest,
        decoder_families=tuple(scope["decoder_families"]),
        structural_metrics=tuple(scope["structural_metrics"]),
        collapse_eligible=matrix.expected_collapse_eligible,
        expected_row_count_per_seed=scope["row_count_per_seed"],
        expected_total_row_count=scope["total_row_manifest_count"],
        expected_fold_count=fold["expected_fold_manifest_count"],
        development_seed_roster=tuple(permutation["development_seed_roster"]),
        permutation_material_contract_id=permutation["material_contract_id"],
        preregistered_training_seed_requirement=fold[
            "preregistered_training_seed_requirement"
        ],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _is_sha256(value: str) -> bool:
    return len(value) == 64 and all(
        character in "0123456789abcdef" for character in value
    )


def derive_fold_source_rows(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
) -> tuple[FoldSourceRow, ...]:
    """Derive value-free row manifests from one canonical B0.2 surface."""

    root = repo_root.resolve()
    contract = load_development_seed_fold_contract(root)
    report = validate_development_surface(surface, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise FoldAuthorizationError(f"invalid B0.2 surface: {rendered}")
    if (
        surface.receipt.role != "development"
        or surface.receipt.seed not in contract.authorized_seeds
        or surface.receipt.steps != contract.surface_steps
    ):
        raise FoldAuthorizationError(
            "B0.11 permits only 96-step development seeds 1101 and 1102"
        )
    expected_manifest = tuple(
        (kind, level)
        for kind, levels in contract.artifact_manifest
        for level in levels
    )
    actual_manifest = tuple(
        (artifact.kind, float(artifact.level))
        for artifact in surface.degradations
    )
    if actual_manifest != expected_manifest:
        raise FoldAuthorizationError(
            "B0.11 requires the exact B0.10 degradation manifest"
        )
    collapse_eligible = set(contract.collapse_eligible)
    rows: list[FoldSourceRow] = []
    for artifact in surface.degradations:
        artifact_key = (artifact.kind, float(artifact.level))
        eligibility = tuple(
            (
                metric_id,
                metric_id != "distinguishability_collapse_rate"
                or artifact_key in collapse_eligible,
            )
            for metric_id in contract.structural_metrics
        )
        for decoder_family in contract.decoder_families:
            rows.append(
                FoldSourceRow(
                    source_seed=surface.receipt.seed,
                    source_generation_payload_sha256=(
                        surface.receipt.payload_sha256
                    ),
                    observer_artifact_id=artifact.artifact_id,
                    degradation_kind=artifact.kind,
                    degradation_level=float(artifact.level),
                    decoder_family=decoder_family,
                    metric_eligibility=eligibility,
                )
            )
    return tuple(rows)


def _row_key_digest(rows: Sequence[FoldSourceRow]) -> str:
    return canonical_json_sha256(
        {"join_keys": [list(row.join_key) for row in rows]}
    )


def _condition_digest(rows: Sequence[FoldSourceRow]) -> str:
    conditions = sorted({row.condition_key for row in rows})
    return canonical_json_sha256(
        {"condition_keys": [list(item) for item in conditions]}
    )


def _permutation_manifest(
    contract: DevelopmentSeedFoldContract,
    *,
    metric_id: str,
    decoder_family: str,
) -> SeedPermutationManifest:
    material = (
        f"{contract.permutation_material_contract_id}_x_"
        f"{metric_id}_x_{decoder_family}"
    )
    digest = hashlib.sha256(material.encode("utf-8")).digest()
    rotation = 1 + int.from_bytes(digest[:8], "big") % 11
    roster = contract.development_seed_roster
    mapping = tuple(
        (target_seed, roster[(index + rotation) % len(roster)])
        for index, target_seed in enumerate(roster)
    )
    if (
        any(target == source for target, source in mapping)
        or {target for target, _ in mapping} != set(roster)
        or {source for _, source in mapping} != set(roster)
    ):
        raise FoldAuthorizationError(
            "B0.6 seed permutation is not a derangement bijection"
        )
    return SeedPermutationManifest(
        metric_id=metric_id,
        decoder_family=decoder_family,
        material_sha256=hashlib.sha256(
            material.encode("utf-8")
        ).hexdigest(),
        rotation=rotation,
        seed_mapping=mapping,
        feature_values_permuted=False,
    )


def _result(
    contract: DevelopmentSeedFoldContract,
    *,
    repo_root: Path,
    status: FoldStatus,
    source_manifests: tuple[SourceSeedManifest, ...] = (),
    row_manifest_count: int = 0,
    row_manifest_sha256: str | None = None,
    eligibility_summaries: tuple[SeedMetricEligibilitySummary, ...] = (),
    fold_manifests: tuple[MetricFoldManifest, ...] = (),
    permutation_manifests: tuple[SeedPermutationManifest, ...] = (),
    issues: Sequence[str] = (),
) -> DevelopmentSeedFoldResult:
    normalized = tuple(sorted(set(issues)))
    row_digest = row_manifest_sha256 or canonical_json_sha256({"rows": []})
    content = {
        "status": status.value,
        "source_manifests": [item.as_mapping() for item in source_manifests],
        "row_manifest_count": row_manifest_count,
        "row_manifest_sha256": row_digest,
        "eligibility_summaries": [
            item.as_mapping() for item in eligibility_summaries
        ],
        "fold_manifests": [item.as_mapping() for item in fold_manifests],
        "permutation_manifests": [
            item.as_mapping() for item in permutation_manifests
        ],
        "issues": normalized,
    }
    return DevelopmentSeedFoldResult(
        schema_version="b0.development_seed_fold_result.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(repo_root / FOLD_RELATIVE_PATH),
        status=status,
        source_manifests=source_manifests,
        row_manifest_count=row_manifest_count,
        row_manifest_sha256=row_digest,
        eligibility_summaries=eligibility_summaries,
        fold_manifests=fold_manifests,
        permutation_manifests=permutation_manifests,
        issues=normalized,
        required_training_seed_count=(
            contract.preregistered_training_seed_requirement
        ),
        available_training_seed_count_per_fold=(
            1
            if status
            is FoldStatus.COMPOSED_TWO_SEED_FOLD_CONFORMANCE_NO_ESTIMAND
            else 0
        ),
        meta_model_fitted=False,
        fold_loss_computed=False,
        estimand_computed=False,
        row_keys_embedded=False,
        feature_values_embedded=False,
        decoder_outcomes_embedded=False,
        control_outcomes_embedded=False,
        raw_observations_embedded=False,
        latent_states_embedded=False,
        task_targets_embedded=False,
        predictions_embedded=False,
        model_parameters_embedded=False,
        formal_reports_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
        content_sha256=canonical_json_sha256(content),
    )


def compose_development_seed_fold_conformance(
    repo_root: Path,
    *,
    rows: Sequence[FoldSourceRow],
) -> DevelopmentSeedFoldResult:
    """Compose digest-only fold manifests without fitting or scoring."""

    root = repo_root.resolve()
    contract = load_development_seed_fold_contract(root)
    ordered_rows = tuple(rows)
    issues: list[str] = []
    if len(ordered_rows) != contract.expected_total_row_count:
        issues.append("ROW_MANIFEST_COUNT_INVALID")
    join_keys = tuple(row.join_key for row in ordered_rows)
    if len(join_keys) != len(set(join_keys)):
        issues.append("DUPLICATE_JOIN_KEY")
    expected_conditions = tuple(
        (kind, level, decoder)
        for kind, levels in contract.artifact_manifest
        for level in levels
        for decoder in contract.decoder_families
    )
    expected_order = tuple(
        (seed, condition)
        for seed in contract.authorized_seeds
        for condition in expected_conditions
    )
    if tuple(
        (row.source_seed, row.condition_key) for row in ordered_rows
    ) != expected_order:
        issues.append("ROW_MANIFEST_ORDER_OR_CONDITION_INVALID")
    canonical_rows = tuple(
        row
        for seed in contract.authorized_seeds
        for row in derive_fold_source_rows(
            root,
            surface=generate_development_surface(
                root,
                seed=seed,
                steps=contract.surface_steps,
            ),
        )
    )
    if ordered_rows != canonical_rows:
        issues.append("ROW_MANIFEST_CANONICAL_LINEAGE_INVALID")
    collapse_eligible = set(contract.collapse_eligible)
    for row in ordered_rows:
        if row.source_seed not in contract.authorized_seeds:
            issues.append("SOURCE_SEED_UNAUTHORIZED")
        if not _is_sha256(row.source_generation_payload_sha256):
            issues.append("SOURCE_DIGEST_INVALID")
        if not row.observer_artifact_id:
            issues.append("ARTIFACT_ID_INVALID")
        if row.decoder_family not in contract.decoder_families:
            issues.append("DECODER_FAMILY_INVALID")
        if tuple(key for key, _ in row.metric_eligibility) != (
            contract.structural_metrics
        ) or any(
            not isinstance(eligible, bool)
            for _, eligible in row.metric_eligibility
        ):
            issues.append("METRIC_ELIGIBILITY_SHAPE_INVALID")
            continue
        expected_eligibility = {
            "projection_shadow_fidelity": True,
            "local_geodesic_distortion": True,
            "distinguishability_collapse_rate": (
                row.degradation_kind,
                row.degradation_level,
            )
            in collapse_eligible,
        }
        if dict(row.metric_eligibility) != expected_eligibility:
            issues.append("METRIC_ELIGIBILITY_INVALID")
    source_manifests: list[SourceSeedManifest] = []
    summaries: list[SeedMetricEligibilitySummary] = []
    for seed in contract.authorized_seeds:
        seed_rows = tuple(row for row in ordered_rows if row.source_seed == seed)
        source_digests = {
            row.source_generation_payload_sha256 for row in seed_rows
        }
        if (
            len(seed_rows) != contract.expected_row_count_per_seed
            or len(source_digests) != 1
        ):
            issues.append("SOURCE_SEED_ROW_BINDING_INVALID")
            continue
        source_manifests.append(
            SourceSeedManifest(
                source_seed=seed,
                source_generation_payload_sha256=next(iter(source_digests)),
                row_count=len(seed_rows),
            )
        )
        for metric_id in contract.structural_metrics:
            eligible_count = sum(row.eligible(metric_id) for row in seed_rows)
            expected_count = (
                len(contract.collapse_eligible)
                * len(contract.decoder_families)
                if metric_id == "distinguishability_collapse_rate"
                else contract.expected_row_count_per_seed
            )
            if eligible_count != expected_count:
                issues.append("METRIC_ELIGIBILITY_COUNT_INVALID")
            summaries.append(
                SeedMetricEligibilitySummary(
                    metric_id=metric_id,
                    source_seed=seed,
                    eligible_row_count=eligible_count,
                    abstained_row_count=len(seed_rows) - eligible_count,
                )
            )
    if issues:
        return _result(
            contract,
            repo_root=root,
            status=FoldStatus.ABSTAIN_FOLD_CONSTRUCTION_INVALID,
            issues=issues,
        )
    fold_manifests: list[MetricFoldManifest] = []
    for metric_id in contract.structural_metrics:
        for decoder_family in contract.decoder_families:
            condition_sets = {
                seed: {
                    row.condition_key
                    for row in ordered_rows
                    if row.source_seed == seed
                    and row.decoder_family == decoder_family
                    and row.eligible(metric_id)
                }
                for seed in contract.authorized_seeds
            }
            if len({frozenset(items) for items in condition_sets.values()}) != 1:
                return _result(
                    contract,
                    repo_root=root,
                    status=FoldStatus.ABSTAIN_FOLD_CONSTRUCTION_INVALID,
                    issues=("ELIGIBLE_CONDITION_SET_MISMATCH",),
                )
            for held_out_seed in contract.authorized_seeds:
                training_seeds = tuple(
                    seed
                    for seed in contract.authorized_seeds
                    if seed != held_out_seed
                )
                training_rows = tuple(
                    row
                    for row in ordered_rows
                    if row.source_seed in training_seeds
                    and row.decoder_family == decoder_family
                    and row.eligible(metric_id)
                )
                holdout_rows = tuple(
                    row
                    for row in ordered_rows
                    if row.source_seed == held_out_seed
                    and row.decoder_family == decoder_family
                    and row.eligible(metric_id)
                )
                seed_overlap = bool(set(training_seeds) & {held_out_seed})
                key_overlap = bool(
                    {row.join_key for row in training_rows}
                    & {row.join_key for row in holdout_rows}
                )
                training_conditions = _condition_digest(training_rows)
                holdout_conditions = _condition_digest(holdout_rows)
                if (
                    seed_overlap
                    or key_overlap
                    or training_conditions != holdout_conditions
                ):
                    return _result(
                        contract,
                        repo_root=root,
                        status=FoldStatus.ABSTAIN_FOLD_CONSTRUCTION_INVALID,
                        issues=("TRAINING_HOLDOUT_ISOLATION_INVALID",),
                    )
                fold_manifests.append(
                    MetricFoldManifest(
                        metric_id=metric_id,
                        decoder_family=decoder_family,
                        held_out_seed=held_out_seed,
                        training_seeds=training_seeds,
                        training_eligible_row_count=len(training_rows),
                        holdout_eligible_row_count=len(holdout_rows),
                        training_row_keys_sha256=_row_key_digest(training_rows),
                        holdout_row_keys_sha256=_row_key_digest(holdout_rows),
                        training_condition_set_sha256=training_conditions,
                        holdout_condition_set_sha256=holdout_conditions,
                        training_holdout_seed_overlap=False,
                        training_holdout_join_key_overlap=False,
                        estimand_eligible=False,
                    )
                )
    if len(fold_manifests) != contract.expected_fold_count:
        return _result(
            contract,
            repo_root=root,
            status=FoldStatus.ABSTAIN_FOLD_CONSTRUCTION_INVALID,
            issues=("FOLD_MANIFEST_COUNT_INVALID",),
        )
    permutations = tuple(
        _permutation_manifest(
            contract,
            metric_id=metric_id,
            decoder_family=decoder_family,
        )
        for metric_id in contract.structural_metrics
        for decoder_family in contract.decoder_families
    )
    row_digest = canonical_json_sha256(
        {"rows": [row.digest_mapping() for row in ordered_rows]}
    )
    return _result(
        contract,
        repo_root=root,
        status=FoldStatus.COMPOSED_TWO_SEED_FOLD_CONFORMANCE_NO_ESTIMAND,
        source_manifests=tuple(source_manifests),
        row_manifest_count=len(ordered_rows),
        row_manifest_sha256=row_digest,
        eligibility_summaries=tuple(summaries),
        fold_manifests=tuple(fold_manifests),
        permutation_manifests=permutations,
        issues=("INSUFFICIENT_TRAINING_SEEDS_FOR_ESTIMAND",),
    )


def run_development_seed_fold_conformance(
    repo_root: Path,
    *,
    surfaces: Sequence[DevelopmentSurface],
) -> DevelopmentSeedFoldResult:
    """Run B0.11 from exactly two canonical in-memory development surfaces."""

    root = repo_root.resolve()
    contract = load_development_seed_fold_contract(root)
    ordered_surfaces = tuple(surfaces)
    if tuple(surface.receipt.seed for surface in ordered_surfaces) != (
        contract.authorized_seeds
    ):
        raise FoldAuthorizationError(
            "B0.11 requires ordered surfaces for seeds 1101 and 1102"
        )
    rows = tuple(
        row
        for surface in ordered_surfaces
        for row in derive_fold_source_rows(root, surface=surface)
    )
    return compose_development_seed_fold_conformance(root, rows=rows)
