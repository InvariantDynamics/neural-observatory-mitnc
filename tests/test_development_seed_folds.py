from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.folds import (
    FOLD_RELATIVE_PATH,
    FOLD_SCHEMA_URI,
    FoldAuthorizationError,
    FoldStatus,
    compose_development_seed_fold_conformance,
    derive_fold_source_rows,
    load_development_seed_fold_contract,
    run_development_seed_fold_conformance,
    validate_development_seed_fold_contract,
)
from neural_observatory.synthetic import generate_development_surface


class DevelopmentSeedFoldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / FOLD_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_seed_fold_contract(REPO_ROOT)
        cls.surfaces = tuple(
            generate_development_surface(REPO_ROOT, seed=seed, steps=96)
            for seed in cls.contract.authorized_seeds
        )
        cls.rows = tuple(
            row
            for surface in cls.surfaces
            for row in derive_fold_source_rows(REPO_ROOT, surface=surface)
        )
        cls.result = run_development_seed_fold_conformance(
            REPO_ROOT,
            surfaces=cls.surfaces,
        )

    def test_contract_and_schema_are_frozen_and_pre_estimand(self) -> None:
        report = validate_development_seed_fold_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual((1101, 1102), self.contract.authorized_seeds)
        self.assertEqual(88, self.contract.expected_total_row_count)
        self.assertEqual(12, self.contract.expected_fold_count)
        self.assertEqual(11, self.contract.preregistered_training_seed_requirement)
        self.assertEqual("NONE", self.contract.scientific_claim_authority)
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/development-seed-fold-conformance-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(FOLD_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "sentinel_scope",
            "row_manifest",
            "fold_policy",
            "eligibility_policy",
            "permutation_policy",
            "validation",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            self.assertEqual(
                self.value[section],
                schema["properties"][section]["const"],
            )

    def test_contract_mutation_and_bad_binding_fail_closed(self) -> None:
        mutated = deepcopy(self.value)
        mutated["authority"]["denied_operations"].remove("compute_fold_loss")
        report = validate_development_seed_fold_contract(
            mutated,
            repo_root=REPO_ROOT,
        )
        self.assertIn("FOLD_CONTRACT_MISMATCH", report.codes)
        malformed = deepcopy(self.value)
        malformed["bindings"]["degradation_matrix_contract"] = []
        report = validate_development_seed_fold_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("FOLD_BINDING_INVALID", report.codes)

    def test_fold_manifests_are_isolated_complete_and_insufficient(self) -> None:
        result = self.result
        self.assertEqual(
            FoldStatus.COMPOSED_TWO_SEED_FOLD_CONFORMANCE_NO_ESTIMAND,
            result.status,
        )
        self.assertEqual(88, result.row_manifest_count)
        self.assertEqual(12, len(result.fold_manifests))
        self.assertEqual(6, len(result.permutation_manifests))
        self.assertEqual(
            ("INSUFFICIENT_TRAINING_SEEDS_FOR_ESTIMAND",),
            result.issues,
        )
        self.assertEqual(1, result.available_training_seed_count_per_fold)
        self.assertFalse(result.meta_model_fitted)
        self.assertFalse(result.fold_loss_computed)
        self.assertFalse(result.estimand_computed)
        for fold in result.fold_manifests:
            self.assertNotIn(fold.held_out_seed, fold.training_seeds)
            self.assertFalse(fold.training_holdout_seed_overlap)
            self.assertFalse(fold.training_holdout_join_key_overlap)
            self.assertEqual(
                fold.training_condition_set_sha256,
                fold.holdout_condition_set_sha256,
            )
            expected = (
                8
                if fold.metric_id == "distinguishability_collapse_rate"
                else 22
            )
            self.assertEqual(expected, fold.training_eligible_row_count)
            self.assertEqual(expected, fold.holdout_eligible_row_count)
            self.assertFalse(fold.estimand_eligible)

    def test_missingness_is_metric_local_and_not_imputed(self) -> None:
        summaries = {
            (item.metric_id, item.source_seed): item
            for item in self.result.eligibility_summaries
        }
        for seed in self.contract.authorized_seeds:
            collapse = summaries[("distinguishability_collapse_rate", seed)]
            self.assertEqual((16, 28), (
                collapse.eligible_row_count,
                collapse.abstained_row_count,
            ))
        index = next(
            index
            for index, row in enumerate(self.rows)
            if not row.eligible("distinguishability_collapse_rate")
        )
        row = self.rows[index]
        eligibility = tuple(
            (
                metric_id,
                True
                if metric_id == "distinguishability_collapse_rate"
                else eligible,
            )
            for metric_id, eligible in row.metric_eligibility
        )
        rows = list(self.rows)
        rows[index] = replace(row, metric_eligibility=eligibility)
        result = compose_development_seed_fold_conformance(
            REPO_ROOT,
            rows=rows,
        )
        self.assertEqual(FoldStatus.ABSTAIN_FOLD_CONSTRUCTION_INVALID, result.status)
        self.assertIn("METRIC_ELIGIBILITY_INVALID", result.issues)
        self.assertEqual((), result.fold_manifests)

    def test_permutation_plans_are_full_roster_bijections_not_values(self) -> None:
        self.assertEqual(
            (7, 5, 6, 5, 4, 3),
            tuple(item.rotation for item in self.result.permutation_manifests),
        )
        roster = set(self.contract.development_seed_roster)
        for manifest in self.result.permutation_manifests:
            self.assertEqual(roster, {item[0] for item in manifest.seed_mapping})
            self.assertEqual(roster, {item[1] for item in manifest.seed_mapping})
            self.assertTrue(all(a != b for a, b in manifest.seed_mapping))
            self.assertFalse(manifest.feature_values_permuted)
        repeated = run_development_seed_fold_conformance(
            REPO_ROOT,
            surfaces=self.surfaces,
        )
        self.assertEqual(self.result, repeated)

    def test_adversarial_inputs_abstain_atomically(self) -> None:
        duplicate_rows = self.rows[:-1] + (self.rows[0],)
        result = compose_development_seed_fold_conformance(
            REPO_ROOT,
            rows=duplicate_rows,
        )
        self.assertIn("DUPLICATE_JOIN_KEY", result.issues)
        self.assertEqual((), result.source_manifests)
        self.assertEqual((), result.fold_manifests)
        self.assertEqual((), result.permutation_manifests)
        bad_digest = list(self.rows)
        bad_digest[0] = replace(
            bad_digest[0],
            source_generation_payload_sha256="invalid",
        )
        result = compose_development_seed_fold_conformance(
            REPO_ROOT,
            rows=bad_digest,
        )
        self.assertIn("SOURCE_DIGEST_INVALID", result.issues)
        forged_digest = tuple(
            replace(
                row,
                source_generation_payload_sha256="0" * 64,
            )
            if row.source_seed == 1101
            else row
            for row in self.rows
        )
        result = compose_development_seed_fold_conformance(
            REPO_ROOT,
            rows=forged_digest,
        )
        self.assertIn("ROW_MANIFEST_CANONICAL_LINEAGE_INVALID", result.issues)
        unauthorized = generate_development_surface(
            REPO_ROOT,
            seed=1103,
            steps=96,
        )
        with self.assertRaises(FoldAuthorizationError):
            derive_fold_source_rows(REPO_ROOT, surface=unauthorized)
        with self.assertRaises(FoldAuthorizationError):
            run_development_seed_fold_conformance(
                REPO_ROOT,
                surfaces=tuple(reversed(self.surfaces)),
            )

    def test_output_is_digest_only_and_claim_free(self) -> None:
        mapping = self.result.as_mapping()
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        for key in (
            "row_keys_embedded",
            "feature_values_embedded",
            "decoder_outcomes_embedded",
            "control_outcomes_embedded",
            "raw_observations_embedded",
            "latent_states_embedded",
            "task_targets_embedded",
            "predictions_embedded",
            "model_parameters_embedded",
            "formal_reports_embedded",
        ):
            self.assertFalse(mapping[key])
        serialized = json.dumps(mapping, sort_keys=True)
        for forbidden in (
            '"rows":',
            '"observations":',
            '"task_targets":',
            '"feature_value":',
            '"decoder_outcome":',
            '"prediction":',
            '"weights":',
            '"fold_loss":',
            '"estimand_value":',
        ):
            self.assertNotIn(forbidden, serialized)


if __name__ == "__main__":
    unittest.main()
