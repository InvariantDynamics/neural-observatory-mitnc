from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.pilot as pilot_module
from neural_observatory.pilot import (
    PILOT_RELATIVE_PATH,
    PILOT_SCHEMA_URI,
    load_development_pilot_preregistration,
    validate_development_pilot_preregistration,
)


class DevelopmentPilotPreregistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / PILOT_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_pilot_preregistration(REPO_ROOT)

    def test_frozen_preregistration_is_valid_and_bound(self) -> None:
        report = validate_development_pilot_preregistration(
            self.value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            (
                "projection_shadow_fidelity",
                "local_geodesic_distortion",
                "distinguishability_collapse_rate",
            ),
            self.contract.structural_metrics,
        )
        self.assertEqual(
            (
                "signal_to_noise_ratio",
                "effective_rank",
                "random_projection_reconstruction_error",
            ),
            self.contract.measurement_baselines,
        )
        self.assertEqual(
            ("ridge_linear", "kalman_filter"), self.contract.decoder_families
        )

    def test_schema_freezes_every_design_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols"
                / "schemas"
                / "development-pilot-preregistration-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(PILOT_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "hypothesis",
            "measurement_bundle",
            "decoder_pilot",
            "meta_model",
            "controls",
            "split_policy",
            "authority",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section], schema["properties"][section]["const"]
                )

    def test_contract_mutations_and_malformed_bindings_fail_closed(self) -> None:
        mutated = deepcopy(self.value)
        mutated["authority"]["denied_operations"].remove("run_development_pilot")
        report = validate_development_pilot_preregistration(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("PILOT_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["distinguishability_collapse_contract"] = []
        report = validate_development_pilot_preregistration(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("PILOT_BINDING_INVALID", report.codes)

        incomplete = deepcopy(self.value)
        incomplete["measurement_bundle"]["baseline_features"].pop()
        report = validate_development_pilot_preregistration(
            incomplete, repo_root=REPO_ROOT
        )
        self.assertIn("PILOT_CONTRACT_MISMATCH", report.codes)
        self.assertIn("PILOT_MEASUREMENT_COVERAGE_INVALID", report.codes)

        unsafe_purge = deepcopy(self.value)
        unsafe_purge["decoder_pilot"]["temporal_partition"][
            "purge_width_steps"
        ] = 4
        report = validate_development_pilot_preregistration(
            unsafe_purge, repo_root=REPO_ROOT
        )
        self.assertIn("PILOT_CONTRACT_MISMATCH", report.codes)
        self.assertIn("PILOT_TEMPORAL_PARTITION_INVALID", report.codes)

    def test_split_and_decoder_design_are_frozen_without_execution(self) -> None:
        self.assertEqual(
            "PREREGISTRATION_ONLY_NO_PILOT_EXECUTION",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)
        self.assertEqual(
            "E1_PREREGISTRATION_CONFORMANCE_ONLY", self.contract.evidence_class
        )
        self.assertFalse(hasattr(pilot_module, "run_development_pilot"))
        self.assertFalse(hasattr(pilot_module, "fit_decoder"))

        authority = self.value["authority"]
        self.assertEqual(
            [
                "validate_preregistration_contract",
                "inspect_frozen_design",
            ],
            authority["allowed_operations"],
        )
        self.assertIn("fit_decoder", authority["denied_operations"])
        self.assertIn("execute_metric_provider", authority["denied_operations"])
        self.assertIn("persist_result_package", authority["denied_operations"])

        split_policy = self.value["split_policy"]
        self.assertEqual(12, len(split_policy["development_seeds"]))
        for role in ("calibration", "primary", "replication"):
            self.assertEqual("FORBIDDEN_AND_UNCONSUMED", split_policy[role])

    def test_leakage_and_missingness_rules_are_explicit(self) -> None:
        missingness = self.value["measurement_bundle"]["missingness_policy"]
        self.assertEqual("FORBIDDEN", missingness["imputation"])
        self.assertEqual(
            "EXCLUDE_ONLY_THAT_METRIC_ANALYSIS",
            missingness["structural_abstention"],
        )
        self.assertEqual(
            "NOT_PREREGISTERED", missingness["combined_structural_model"]
        )

        prohibitions = self.value["controls"]["leakage_prohibitions"]
        self.assertIn("test_block_use_for_decoder_selection", prohibitions)
        self.assertIn(
            "held_out_seed_use_for_meta_model_scaling_or_fitting", prohibitions
        )
        self.assertIn(
            "measurement_feature_access_to_validation_or_test_observations",
            prohibitions,
        )
        self.assertIn("post_outcome_eligibility_changes", prohibitions)

        bundle = self.value["measurement_bundle"]
        self.assertEqual("[0,48)", bundle["feature_estimation_indices"])
        oracle_policy = bundle["oracle_reference_policy"]
        self.assertEqual(
            "FORBIDDEN_TO_ALL_MEASUREMENT_FEATURES",
            oracle_policy["task_target_samples"],
        )
        self.assertEqual("FORBIDDEN", oracle_policy["deployment_interpretation"])

    def test_temporal_purges_and_controls_are_executable(self) -> None:
        temporal = self.value["decoder_pilot"]["temporal_partition"]
        self.assertEqual("[0,48)", temporal["train_indices"])
        self.assertEqual("[48,56)", temporal["train_validation_purge_indices"])
        self.assertEqual("[56,72)", temporal["validation_indices"])
        self.assertEqual("[72,80)", temporal["validation_test_purge_indices"])
        self.assertEqual("[80,96)", temporal["test_indices"])
        self.assertEqual(8, temporal["maximum_observation_window_steps"])
        self.assertGreaterEqual(
            temporal["purge_width_steps"],
            temporal["maximum_observation_window_steps"],
        )

        meta_model = self.value["meta_model"]
        self.assertEqual(
            "M0_and_M1_use_identical_metric_specific_complete_case_records",
            meta_model["comparison_rows"],
        )
        self.assertIn(
            "all_12_development_seeds",
            meta_model["eligible_seed_requirement"],
        )
        self.assertIn(
            "all_11_training_seeds",
            meta_model["fold_training_requirement"],
        )

        controls = self.value["controls"]
        self.assertIn("cyclic_rotation", controls["seed_permutation_algorithm"])
        self.assertIn("mod_11", controls["seed_permutation_algorithm"])
        self.assertIn("[0,48)", controls["training_target_shift"])
        self.assertIn(
            "unshifted_validation",
            controls["shifted_target_evaluation"],
        )


if __name__ == "__main__":
    unittest.main()
