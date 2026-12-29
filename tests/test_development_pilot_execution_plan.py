from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.execution_plan as execution_plan_module
from neural_observatory.folds import (
    _permutation_manifest,
    load_development_seed_fold_contract,
)
from neural_observatory.execution_plan import (
    PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    PILOT_EXECUTION_PLAN_SCHEMA_URI,
    load_development_pilot_execution_plan,
    validate_development_pilot_execution_plan,
)
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentPilotExecutionPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / PILOT_EXECUTION_PLAN_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.plan = load_development_pilot_execution_plan(REPO_ROOT)

    def test_contract_is_exact_bound_and_plan_only(self) -> None:
        report = validate_development_pilot_execution_plan(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(tuple(range(1101, 1113)), self.plan.development_seeds)
        self.assertEqual(96, self.plan.surface_steps)
        self.assertEqual(22, self.plan.artifact_count_per_seed)
        self.assertEqual(44, self.plan.nominal_record_count_per_seed)
        self.assertEqual(528, self.plan.nominal_total_record_count)
        self.assertEqual(6, self.plan.metric_decoder_comparison_count)
        self.assertEqual(12, self.plan.fold_count_per_comparison)
        self.assertEqual(72, self.plan.nominal_total_fold_count)
        self.assertEqual(
            "COMPLETE_DEVELOPMENT_EXECUTION_PLAN_VALIDATION_ONLY",
            self.plan.execution_authority,
        )
        self.assertEqual("NONE", self.plan.scientific_claim_authority)

    def test_schema_freezes_every_plan_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-pilot-execution-plan-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(PILOT_EXECUTION_PLAN_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "plan_scope",
            "execution_graph",
            "row_and_eligibility_plan",
            "meta_model_plan",
            "control_plan",
            "future_result_package",
            "activation_gate",
            "authority",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section],
                    schema["properties"][section]["const"],
                )

    def test_mutations_and_binding_drift_fail_closed(self) -> None:
        mutated = deepcopy(self.value)
        mutated["activation_gate"]["execution_ready"] = True
        report = validate_development_pilot_execution_plan(
            mutated,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PILOT_EXECUTION_PLAN_MISMATCH", report.codes)
        self.assertIn("PILOT_EXECUTION_PLAN_AUTHORITY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["numeric_operator_contract"] = []
        report = validate_development_pilot_execution_plan(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PILOT_EXECUTION_PLAN_BINDING_INVALID", report.codes)

        invalid_scope = deepcopy(self.value)
        invalid_scope["plan_scope"] = []
        report = validate_development_pilot_execution_plan(
            invalid_scope,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PILOT_EXECUTION_PLAN_SCOPE_INVALID", report.codes)

        falsely_resolved_control = deepcopy(self.value)
        falsely_resolved_control["control_plan"]["cross_fold_leakage_status"] = (
            "RESOLVED"
        )
        report = validate_development_pilot_execution_plan(
            falsely_resolved_control,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PILOT_EXECUTION_PLAN_MISMATCH", report.codes)
        self.assertIn("PILOT_EXECUTION_PLAN_CONTROL_INVALID", report.codes)

    def test_nominal_eligibility_and_fold_counts_are_derived(self) -> None:
        row_plan = self.value["row_and_eligibility_plan"]
        self.assertEqual(
            {
                "projection_shadow_fidelity": 528,
                "local_geodesic_distortion": 528,
                "distinguishability_collapse_rate": 192,
            },
            row_plan["nominal_metric_rows_all_decoders"],
        )
        self.assertEqual(
            {
                "projection_shadow_fidelity": 264,
                "local_geodesic_distortion": 264,
                "distinguishability_collapse_rate": 96,
            },
            row_plan["nominal_rows_per_metric_decoder_comparison"],
        )
        self.assertEqual(
            {"training": 88, "holdout": 8},
            row_plan["nominal_fold_rows_per_metric_decoder"][
                "distinguishability_collapse_rate"
            ],
        )

    def test_activation_result_and_split_gates_remain_closed(self) -> None:
        activation = self.value["activation_gate"]
        result = self.value["future_result_package"]
        control = self.value["control_plan"]
        self.assertEqual("CLOSED_NO_EXECUTION_AUTHORITY", activation["status"])
        self.assertFalse(activation["authorization_receipt_present"])
        self.assertFalse(self.plan.execution_ready)
        self.assertFalse(self.plan.execution_command_available)
        self.assertEqual("NOT_YET_FROZEN", result["result_schema_status"])
        self.assertEqual("NONE", result["current_retention_authority"])
        self.assertFalse(self.plan.result_written)
        self.assertFalse(control["seed_permuted_values_materialized"])
        self.assertEqual(
            (
                "UNRESOLVED_FULL_ROSTER_BIJECTION_CAN_SOURCE_HELDOUT_"
                "FEATURE_IN_TRAINING_ROWS"
            ),
            control["cross_fold_leakage_status"],
        )
        self.assertIn(
            "seed_permutation_fold_leakage_reconciliation_not_frozen",
            self.plan.current_blockers,
        )
        _, split = load_b0_records(REPO_ROOT)
        for role, partition in split.partitions:
            with self.subTest(role=role):
                self.assertFalse(partition.consumed)
        self.assertFalse(
            dict(split.partitions)[SplitRole.DEVELOPMENT].consumed
        )

    def test_full_roster_permutation_conflicts_with_fold_isolation(self) -> None:
        fold_contract = load_development_seed_fold_contract(REPO_ROOT)
        for metric_id in fold_contract.structural_metrics:
            for decoder_family in fold_contract.decoder_families:
                manifest = _permutation_manifest(
                    fold_contract,
                    metric_id=metric_id,
                    decoder_family=decoder_family,
                )
                for held_out_seed in fold_contract.development_seed_roster:
                    training_seeds = set(
                        fold_contract.development_seed_roster
                    ) - {held_out_seed}
                    targets_sourcing_holdout = {
                        target_seed
                        for target_seed, source_seed in manifest.seed_mapping
                        if source_seed == held_out_seed
                    }
                    self.assertEqual(1, len(targets_sourcing_holdout))
                    self.assertTrue(targets_sourcing_holdout <= training_seeds)

    def test_module_exposes_no_executor_or_generated_payload_path(self) -> None:
        for name in (
            "run_complete_development_pilot",
            "execute_development_pilot",
            "generate_development_surface",
            "fit_incremental_prediction_meta_model",
            "write_development_pilot_result",
        ):
            self.assertFalse(hasattr(execution_plan_module, name), name)
        source = Path(execution_plan_module.__file__).read_text(encoding="utf-8")
        self.assertNotIn("from .synthetic import", source)
        self.assertNotIn("from .provider_bridge import", source)
        self.assertNotIn("from .harness import", source)


if __name__ == "__main__":
    unittest.main()
