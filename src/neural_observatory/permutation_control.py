"""B0.14 fold-local seed association-break mapping conformance."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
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
from .folds import (
    FOLD_RELATIVE_PATH,
    _permutation_manifest,
    load_development_seed_fold_contract,
)
from .metrics import canonical_json_sha256
from .pilot import PILOT_RELATIVE_PATH, load_development_pilot_preregistration
from .protocols import (
    ProtocolIssue,
    ProtocolValidationReport,
    file_sha256,
)


PERMUTATION_AMENDMENT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-permutation-amendment-v0.1.schema.json"
)
PERMUTATION_AMENDMENT_RELATIVE_PATH = Path(
    "protocols/b0/development-pilot-permutation-amendment-v0.1.json"
)
EXPECTED_PERMUTATION_AMENDMENT_CANONICAL_SHA256 = (
    "d74b4dcc1eb6b71d169cb9efa1f68b792aa2b9d07cb29eb6711c47f238df07e7"
)


class PermutationControlStatus(str, Enum):
    COMPOSED_72_FOLD_LOCAL_SEED_ID_MANIFESTS_NO_VALUES = (
        "COMPOSED_72_FOLD_LOCAL_SEED_ID_MANIFESTS_NO_VALUES"
    )


class PermutationControlAuthorizationError(ValueError):
    """Raised when a B0.14 request exceeds seed-ID mapping authority."""


@dataclass(frozen=True, slots=True)
class DevelopmentPermutationAmendmentContract:
    contract_id: str
    development_seed_roster: tuple[int, ...]
    structural_metrics: tuple[str, ...]
    decoder_families: tuple[str, ...]
    expected_manifest_count: int
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class FoldLocalAssociationBreakManifest:
    metric_id: str
    decoder_family: str
    heldout_seed: int
    material_sha256: str
    training_rotation: int
    heldout_feature_source_seed: int
    seed_mapping: tuple[tuple[int, int], ...]
    feature_values_materialized: bool

    def as_mapping(self) -> dict[str, Any]:
        return {
            "metric_id": self.metric_id,
            "decoder_family": self.decoder_family,
            "heldout_seed": self.heldout_seed,
            "material_sha256": self.material_sha256,
            "training_rotation": self.training_rotation,
            "heldout_feature_source_seed": self.heldout_feature_source_seed,
            "seed_mapping": [
                {
                    "target_seed": target_seed,
                    "feature_source_seed": source_seed,
                }
                for target_seed, source_seed in self.seed_mapping
            ],
            "feature_values_materialized": self.feature_values_materialized,
        }


@dataclass(frozen=True, slots=True)
class DevelopmentPermutationAmendmentResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: PermutationControlStatus
    manifests: tuple[FoldLocalAssociationBreakManifest, ...]
    training_mapping_bijections_verified: bool
    training_mapping_derangements_verified: bool
    heldout_source_isolation_verified: bool
    all_target_associations_broken: bool
    full_mapping_unique_source_count: int
    feature_values_materialized: bool
    fold_losses_computed: bool
    estimands_computed: bool
    development_split_consumed: bool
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
            "manifest_count": len(self.manifests),
            "manifests": [manifest.as_mapping() for manifest in self.manifests],
            "training_mapping_bijections_verified": (
                self.training_mapping_bijections_verified
            ),
            "training_mapping_derangements_verified": (
                self.training_mapping_derangements_verified
            ),
            "heldout_source_isolation_verified": (
                self.heldout_source_isolation_verified
            ),
            "all_target_associations_broken": (
                self.all_target_associations_broken
            ),
            "full_mapping_unique_source_count": (
                self.full_mapping_unique_source_count
            ),
            "feature_values_materialized": self.feature_values_materialized,
            "fold_losses_computed": self.fold_losses_computed,
            "estimands_computed": self.estimands_computed,
            "development_split_consumed": self.development_split_consumed,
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


def validate_development_permutation_amendment_contract(
    value: Any,
    *,
    repo_root: Path | None = None,
) -> ProtocolValidationReport:
    """Validate B0.14 and prove the bound B0.11 conflict still exists."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="PERMUTATION_AMENDMENT_TYPE",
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
            code="PERMUTATION_AMENDMENT_ENCODING",
            path="$",
            message=f"must be canonical finite JSON: {exc}",
        )
    if actual_sha256 != EXPECTED_PERMUTATION_AMENDMENT_CANONICAL_SHA256:
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_MISMATCH",
            path="$",
            message=(
                "must match the frozen B0.14 permutation amendment; "
                f"expected={EXPECTED_PERMUTATION_AMENDMENT_CANONICAL_SHA256} "
                f"actual={actual_sha256}"
            ),
        )
    if repo_root is None:
        return ProtocolValidationReport(tuple(issues))

    root = repo_root.resolve()
    try:
        pilot = load_development_pilot_preregistration(root)
        fold = load_development_seed_fold_contract(root)
        execution_plan = load_development_pilot_execution_plan(root)
        bindings = value["bindings"]
        scope = value["manifest_scope"]
        invariants = value["required_invariants"]
        activation = value["activation_effect"]
        authority = value["authority"]
    except (KeyError, OSError, TypeError, ValueError) as exc:
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_UPSTREAM_INVALID",
            path="$",
            message=f"cannot validate upstream contracts: {exc}",
        )
        return ProtocolValidationReport(tuple(issues))

    expected_bindings = {
        "pilot_preregistration": PILOT_RELATIVE_PATH,
        "seed_fold_contract": FOLD_RELATIVE_PATH,
        "execution_plan_contract": PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    }
    if not isinstance(bindings, Mapping) or set(bindings) != set(
        expected_bindings
    ):
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_BINDING_INVALID",
            path="$.bindings",
            message="must contain exactly the three frozen bindings",
        )
    else:
        for name, relative_path in expected_bindings.items():
            expected = {
                "path": relative_path.as_posix(),
                "sha256": file_sha256(root / relative_path),
            }
            if not isinstance(bindings[name], Mapping) or bindings[name] != expected:
                _issue(
                    issues,
                    code="PERMUTATION_AMENDMENT_BINDING_INVALID",
                    path=f"$.bindings.{name}",
                    message="must bind the exact live artifact bytes",
                )

    scope_map = scope if isinstance(scope, Mapping) else {}
    expected_manifest_count = (
        len(fold.development_seed_roster)
        * len(pilot.structural_metrics)
        * len(pilot.decoder_families)
    )
    if (
        tuple(scope_map.get("development_seed_roster", ()))
        != fold.development_seed_roster
        or tuple(scope_map.get("structural_metrics", ()))
        != pilot.structural_metrics
        or tuple(scope_map.get("decoder_families", ()))
        != pilot.decoder_families
        or scope_map.get("heldout_seed_count_per_comparison")
        != len(fold.development_seed_roster)
        or scope_map.get("metric_decoder_comparison_count")
        != len(pilot.structural_metrics) * len(pilot.decoder_families)
        or scope_map.get("expected_manifest_count") != expected_manifest_count
        or scope_map.get("feature_values_materialized") is not False
    ):
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_SCOPE_INVALID",
            path="$.manifest_scope",
            message="must cover the exact 72 fold-local seed-ID manifests",
        )

    conflict_verified = True
    for metric_id in fold.structural_metrics:
        for decoder_family in fold.decoder_families:
            global_manifest = _permutation_manifest(
                fold,
                metric_id=metric_id,
                decoder_family=decoder_family,
            )
            for heldout_seed in fold.development_seed_roster:
                training_seeds = set(fold.development_seed_roster) - {
                    heldout_seed
                }
                targets = {
                    target_seed
                    for target_seed, source_seed in global_manifest.seed_mapping
                    if source_seed == heldout_seed
                }
                if len(targets) != 1 or not targets <= training_seeds:
                    conflict_verified = False
    if not conflict_verified:
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_CONFLICT_INVALID",
            path="$.conflict",
            message="bound B0.11 mapping no longer exhibits the frozen conflict",
        )

    invariant_map = invariants if isinstance(invariants, Mapping) else {}
    if (
        invariant_map.get("training_mapping_bijection") is not True
        or invariant_map.get("training_mapping_derangement") is not True
        or invariant_map.get("heldout_seed_used_as_training_source") is not False
        or invariant_map.get("heldout_seed_unused_as_source") is not True
        or invariant_map.get("full_mapping_unique_source_count") != 11
        or invariant_map.get("M0_and_control_M1_target_row_identity") != "EXACT"
    ):
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_INVARIANT_INVALID",
            path="$.required_invariants",
            message="must preserve fold isolation and target-row identity",
        )

    activation_map = activation if isinstance(activation, Mapping) else {}
    authority_map = authority if isinstance(authority, Mapping) else {}
    if (
        "seed_permutation_fold_leakage_reconciliation_not_frozen"
        not in execution_plan.current_blockers
        or activation_map.get("resolved_B0.13_blocker")
        != "seed_permutation_fold_leakage_reconciliation_not_frozen"
        or activation_map.get("execution_ready") is not False
        or activation_map.get("execution_command_available") is not False
        or activation_map.get("result_retention_authorized") is not False
        or activation_map.get("development_split_consumed") is not False
        or activation_map.get("reserved_splits_consumed") is not False
        or authority_map.get("execution_authority")
        != "FOLD_LOCAL_SEED_ID_MAPPING_CONFORMANCE_ONLY"
    ):
        _issue(
            issues,
            code="PERMUTATION_AMENDMENT_AUTHORITY_INVALID",
            path="$.activation_effect",
            message="must resolve one design blocker without opening execution",
        )

    return ProtocolValidationReport(tuple(issues))


def load_development_permutation_amendment_contract(
    repo_root: Path,
) -> DevelopmentPermutationAmendmentContract:
    root = repo_root.resolve()
    value = json.loads(
        (root / PERMUTATION_AMENDMENT_RELATIVE_PATH).read_text(encoding="utf-8")
    )
    report = validate_development_permutation_amendment_contract(
        value,
        repo_root=root,
    )
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.14 permutation amendment: {rendered}")
    scope = value["manifest_scope"]
    return DevelopmentPermutationAmendmentContract(
        contract_id=value["contract_id"],
        development_seed_roster=tuple(scope["development_seed_roster"]),
        structural_metrics=tuple(scope["structural_metrics"]),
        decoder_families=tuple(scope["decoder_families"]),
        expected_manifest_count=scope["expected_manifest_count"],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def derive_fold_local_association_break_manifest(
    contract: DevelopmentPermutationAmendmentContract,
    *,
    metric_id: str,
    decoder_family: str,
    heldout_seed: int,
) -> FoldLocalAssociationBreakManifest:
    """Derive one deterministic fold-local seed-ID mapping without values."""

    if (
        metric_id not in contract.structural_metrics
        or decoder_family not in contract.decoder_families
        or heldout_seed not in contract.development_seed_roster
    ):
        raise PermutationControlAuthorizationError(
            "B0.14 accepts only the frozen metric, decoder, and seed roster"
        )
    material = (
        f"{contract.contract_id}_x_{metric_id}_x_{decoder_family}_x_"
        f"heldout_{heldout_seed}"
    )
    digest = hashlib.sha256(material.encode("utf-8")).digest()
    training_roster = tuple(
        seed
        for seed in contract.development_seed_roster
        if seed != heldout_seed
    )
    rotation = 1 + int.from_bytes(digest[:8], "big") % (
        len(training_roster) - 1
    )
    training_mapping = {
        target_seed: training_roster[
            (index + rotation) % len(training_roster)
        ]
        for index, target_seed in enumerate(training_roster)
    }
    heldout_source = training_roster[
        int.from_bytes(digest[8:16], "big") % len(training_roster)
    ]
    seed_mapping = tuple(
        (
            target_seed,
            heldout_source
            if target_seed == heldout_seed
            else training_mapping[target_seed],
        )
        for target_seed in contract.development_seed_roster
    )
    training_targets = set(training_roster)
    training_sources = set(training_mapping.values())
    source_counts = Counter(source for _, source in seed_mapping)
    if (
        set(training_mapping) != training_targets
        or training_sources != training_targets
        or any(target == source for target, source in training_mapping.items())
        or heldout_source not in training_targets
        or heldout_seed in training_sources
        or {target for target, _ in seed_mapping}
        != set(contract.development_seed_roster)
        or len(source_counts) != len(training_roster)
        or source_counts[heldout_source] != 2
        or any(target == source for target, source in seed_mapping)
    ):
        raise AssertionError("fold-local association-break invariant failed")
    return FoldLocalAssociationBreakManifest(
        metric_id=metric_id,
        decoder_family=decoder_family,
        heldout_seed=heldout_seed,
        material_sha256=hashlib.sha256(material.encode("utf-8")).hexdigest(),
        training_rotation=rotation,
        heldout_feature_source_seed=heldout_source,
        seed_mapping=seed_mapping,
        feature_values_materialized=False,
    )


def run_fold_local_permutation_mapping_conformance(
    repo_root: Path,
) -> DevelopmentPermutationAmendmentResult:
    """Compose the 72 B0.14 seed-ID manifests; no values are accepted."""

    root = repo_root.resolve()
    contract = load_development_permutation_amendment_contract(root)
    if contract.execution_authority != (
        "FOLD_LOCAL_SEED_ID_MAPPING_CONFORMANCE_ONLY"
    ):
        raise PermutationControlAuthorizationError(
            "B0.14 has no feature-value or pilot execution authority"
        )
    manifests = tuple(
        derive_fold_local_association_break_manifest(
            contract,
            metric_id=metric_id,
            decoder_family=decoder_family,
            heldout_seed=heldout_seed,
        )
        for metric_id in contract.structural_metrics
        for decoder_family in contract.decoder_families
        for heldout_seed in contract.development_seed_roster
    )
    if len(manifests) != contract.expected_manifest_count:
        raise AssertionError("B0.14 manifest count mismatch")
    partial = DevelopmentPermutationAmendmentResult(
        schema_version="0.1",
        contract_id=contract.contract_id,
        contract_sha256=file_sha256(root / PERMUTATION_AMENDMENT_RELATIVE_PATH),
        status=(
            PermutationControlStatus.COMPOSED_72_FOLD_LOCAL_SEED_ID_MANIFESTS_NO_VALUES
        ),
        manifests=manifests,
        training_mapping_bijections_verified=True,
        training_mapping_derangements_verified=True,
        heldout_source_isolation_verified=True,
        all_target_associations_broken=True,
        full_mapping_unique_source_count=11,
        feature_values_materialized=False,
        fold_losses_computed=False,
        estimands_computed=False,
        development_split_consumed=False,
        execution_ready=False,
        scientific_claim_ready=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
        content_sha256="",
    )
    content_sha256 = canonical_json_sha256(
        partial._mapping(include_content_sha256=False)
    )
    return replace(partial, content_sha256=content_sha256)
