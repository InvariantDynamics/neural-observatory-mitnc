from __future__ import annotations

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.permutation_control as permutation_control_module
from neural_observatory.permutation_control import (
    PERMUTATION_AMENDMENT_RELATIVE_PATH,
    PERMUTATION_AMENDMENT_SCHEMA_URI,
    PermutationControlAuthorizationError,
    derive_fold_local_association_break_manifest,
    load_development_permutation_amendment_contract,
    run_fold_local_permutation_mapping_conformance,
    validate_development_permutation_amendment_contract,
)
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentPermutationControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / PERMUTATION_AMENDMENT_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = load_development_permutation_amendment_contract(
            REPO_ROOT
        )

    def test_contract_is_exact_bound_and_mapping_only(self) -> None:
        report = validate_development_permutation_amendment_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(tuple(range(1101, 1113)), self.contract.development_seed_roster)
        self.assertEqual(3, len(self.contract.structural_metrics))
        self.assertEqual(2, len(self.contract.decoder_families))
        self.assertEqual(72, self.contract.expected_manifest_count)
        self.assertEqual(
            "FOLD_LOCAL_SEED_ID_MAPPING_CONFORMANCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

    def test_schema_freezes_every_scientific_and_authority_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-pilot-permutation-amendment-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(PERMUTATION_AMENDMENT_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "conflict",
            "amendment_scope",
            "manifest_scope",
            "fold_local_algorithm",
            "required_invariants",
            "future_numeric_control",
            "rejected_alternatives",
            "activation_effect",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section],
                    schema["properties"][section]["const"],
                )

    def test_mutations_and_binding_drift_fail_closed(self) -> None:
        mutated = deepcopy(self.value)
        mutated["activation_effect"]["execution_ready"] = True
        report = validate_development_permutation_amendment_contract(
            mutated,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PERMUTATION_AMENDMENT_MISMATCH", report.codes)
        self.assertIn("PERMUTATION_AMENDMENT_AUTHORITY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["execution_plan_contract"] = []
        report = validate_development_permutation_amendment_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PERMUTATION_AMENDMENT_BINDING_INVALID", report.codes)

        invalid_invariant = deepcopy(self.value)
        invalid_invariant["required_invariants"][
            "heldout_seed_used_as_training_source"
        ] = True
        report = validate_development_permutation_amendment_contract(
            invalid_invariant,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PERMUTATION_AMENDMENT_INVARIANT_INVALID", report.codes)

    def test_all_72_manifests_are_deterministic_and_fold_isolated(self) -> None:
        first = run_fold_local_permutation_mapping_conformance(REPO_ROOT)
        second = run_fold_local_permutation_mapping_conformance(REPO_ROOT)
        self.assertEqual(first, second)
        self.assertEqual(72, len(first.manifests))
        self.assertEqual(72, len({
            (manifest.metric_id, manifest.decoder_family, manifest.heldout_seed)
            for manifest in first.manifests
        }))
        full_roster = set(self.contract.development_seed_roster)
        for manifest in first.manifests:
            with self.subTest(
                metric=manifest.metric_id,
                decoder=manifest.decoder_family,
                heldout_seed=manifest.heldout_seed,
            ):
                training = full_roster - {manifest.heldout_seed}
                mapping = dict(manifest.seed_mapping)
                training_mapping = {
                    target: source
                    for target, source in manifest.seed_mapping
                    if target != manifest.heldout_seed
                }
                sources = [source for _, source in manifest.seed_mapping]
                counts = Counter(sources)
                self.assertEqual(full_roster, set(mapping))
                self.assertEqual(training, set(training_mapping))
                self.assertEqual(training, set(training_mapping.values()))
                self.assertTrue(
                    all(target != source for target, source in mapping.items())
                )
                self.assertIn(manifest.heldout_feature_source_seed, training)
                self.assertNotIn(manifest.heldout_seed, sources)
                self.assertEqual(11, len(set(sources)))
                self.assertEqual(
                    2,
                    counts[manifest.heldout_feature_source_seed],
                )
                self.assertGreaterEqual(manifest.training_rotation, 1)
                self.assertLessEqual(manifest.training_rotation, 10)
                self.assertFalse(manifest.feature_values_materialized)

    def test_requests_outside_the_frozen_roster_fail_closed(self) -> None:
        cases = (
            ("unknown_metric", "ridge_linear", 1101),
            ("projection_shadow_fidelity", "unknown_decoder", 1101),
            ("projection_shadow_fidelity", "ridge_linear", 2101),
        )
        for metric_id, decoder_family, heldout_seed in cases:
            with self.subTest(
                metric_id=metric_id,
                decoder_family=decoder_family,
                heldout_seed=heldout_seed,
            ):
                with self.assertRaises(PermutationControlAuthorizationError):
                    derive_fold_local_association_break_manifest(
                        self.contract,
                        metric_id=metric_id,
                        decoder_family=decoder_family,
                        heldout_seed=heldout_seed,
                    )

    def test_public_result_contains_ids_and_checks_but_no_values(self) -> None:
        result = run_fold_local_permutation_mapping_conformance(REPO_ROOT)
        payload = result.as_mapping()
        self.assertEqual(72, payload["manifest_count"])
        self.assertTrue(payload["training_mapping_bijections_verified"])
        self.assertTrue(payload["training_mapping_derangements_verified"])
        self.assertTrue(payload["heldout_source_isolation_verified"])
        self.assertTrue(payload["all_target_associations_broken"])
        self.assertEqual(11, payload["full_mapping_unique_source_count"])
        self.assertFalse(payload["feature_values_materialized"])
        self.assertFalse(payload["fold_losses_computed"])
        self.assertFalse(payload["estimands_computed"])
        self.assertFalse(payload["development_split_consumed"])
        self.assertFalse(payload["execution_ready"])
        self.assertFalse(payload["scientific_claim_ready"])
        forbidden_keys = {
            "feature_values",
            "decoder_outcomes",
            "fold_losses",
            "estimands",
            "observations",
            "states",
            "targets",
            "predictions",
            "parameters",
            "reports",
        }

        def collect_keys(value: object) -> set[str]:
            if isinstance(value, dict):
                return set(value) | {
                    nested
                    for child in value.values()
                    for nested in collect_keys(child)
                }
            if isinstance(value, list):
                return {
                    nested
                    for child in value
                    for nested in collect_keys(child)
                }
            return set()

        self.assertTrue(forbidden_keys.isdisjoint(collect_keys(payload)))

    def test_one_design_blocker_is_resolved_but_execution_stays_closed(self) -> None:
        activation = self.value["activation_effect"]
        self.assertEqual(
            "seed_permutation_fold_leakage_reconciliation_not_frozen",
            activation["resolved_B0.13_blocker"],
        )
        self.assertEqual(5, len(activation["remaining_B0.13_blockers"]))
        self.assertFalse(activation["execution_ready"])
        self.assertFalse(activation["execution_command_available"])
        self.assertFalse(activation["result_retention_authorized"])
        _, split = load_b0_records(REPO_ROOT)
        for role, partition in split.partitions:
            with self.subTest(role=role):
                self.assertFalse(partition.consumed)
        self.assertFalse(dict(split.partitions)[SplitRole.DEVELOPMENT].consumed)

    def test_module_exposes_no_value_or_pilot_executor_path(self) -> None:
        for name in (
            "materialize_permuted_feature_values",
            "fit_permuted_meta_model",
            "compute_permutation_p_value",
            "run_complete_development_pilot",
            "write_permutation_result",
        ):
            self.assertFalse(hasattr(permutation_control_module, name), name)
        source = Path(permutation_control_module.__file__).read_text(
            encoding="utf-8"
        )
        self.assertNotIn("from .synthetic import", source)
        self.assertNotIn("from .provider_bridge import", source)
        self.assertNotIn("from .matrix import", source)
        self.assertNotIn("from .harness import", source)


if __name__ == "__main__":
    unittest.main()
