from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.operators as operators_module
from neural_observatory.operators import (
    NUMERIC_OPERATOR_RELATIVE_PATH,
    NUMERIC_OPERATOR_SCHEMA_URI,
    NumericOperatorAuthorizationError,
    NumericOperatorStatus,
    load_development_numeric_operator_contract,
    run_development_numeric_operator_conformance,
    validate_development_numeric_operator_contract,
)


class DevelopmentNumericOperatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / NUMERIC_OPERATOR_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = load_development_numeric_operator_contract(REPO_ROOT)
        cls.result = run_development_numeric_operator_conformance(REPO_ROOT)

    def test_contract_and_schema_are_frozen_and_fixture_only(self) -> None:
        report = validate_development_numeric_operator_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(6, self.contract.expected_case_count)
        self.assertEqual(0.000001, self.contract.ridge_alpha)
        self.assertEqual("NONE", self.contract.scientific_claim_authority)
        self.assertEqual(
            "INVENTED_FIXTURE_NUMERIC_OPERATOR_CONFORMANCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertFalse(self.value["fixture_scope"]["development_seed_ids_used"])
        self.assertFalse(
            self.value["fixture_scope"]["synthetic_surfaces_generated"]
        )
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-numeric-operator-conformance-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(NUMERIC_OPERATOR_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(self.value), set(schema["required"]))
        self.assertFalse(
            schema["properties"]["reference_oracle"]["additionalProperties"]
        )
        self.assertEqual(
            "numpy.linalg.solve_v2.3.5_contract_freeze_cross_check_only",
            self.value["reference_oracle"]["source"],
        )

    def test_contract_mutation_and_binding_drift_fail_closed(self) -> None:
        mutated = deepcopy(self.value)
        mutated["numeric_policy"]["ridge_alpha"] = 0.01
        report = validate_development_numeric_operator_contract(
            mutated,
            repo_root=REPO_ROOT,
        )
        self.assertIn("NUMERIC_OPERATOR_CONTRACT_MISMATCH", report.codes)
        self.assertIn("NUMERIC_OPERATOR_POLICY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["seed_fold_contract"] = []
        report = validate_development_numeric_operator_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("NUMERIC_OPERATOR_BINDING_INVALID", report.codes)

        invalid_fixture = deepcopy(self.value)
        invalid_fixture["fixtures"] = []
        report = validate_development_numeric_operator_contract(
            invalid_fixture,
            repo_root=REPO_ROOT,
        )
        self.assertIn("NUMERIC_OPERATOR_FIXTURE_INVALID", report.codes)

        invalid_reference = deepcopy(self.value)
        case = invalid_reference["reference_oracle"]["cases"][
            "projection_shadow_fidelity_x_ridge_linear"
        ]
        case["M1_parameters"].pop()
        report = validate_development_numeric_operator_contract(
            invalid_reference,
            repo_root=REPO_ROOT,
        )
        self.assertIn("NUMERIC_OPERATOR_CONTRACT_MISMATCH", report.codes)
        self.assertIn("NUMERIC_OPERATOR_REFERENCE_INVALID", report.codes)

    def test_six_cases_are_deterministic_training_only_and_unscored(self) -> None:
        result = self.result
        self.assertEqual(
            NumericOperatorStatus.PASSED_FIXTURE_NUMERIC_OPERATOR_CONFORMANCE_NO_PILOT,
            result.status,
        )
        self.assertEqual(6, len(result.case_summaries))
        self.assertEqual((6, 2), (result.training_row_count, result.probe_row_count))
        self.assertTrue(result.ridge_alpha_fixed)
        self.assertFalse(result.probe_loss_computed)
        self.assertFalse(result.fold_loss_computed)
        self.assertFalse(result.estimand_computed)
        self.assertFalse(result.development_seed_ids_used)
        self.assertFalse(result.synthetic_surfaces_generated)
        for summary in result.case_summaries:
            self.assertTrue(summary.row_identity_verified)
            self.assertTrue(summary.training_only_standardization_verified)
            self.assertTrue(summary.constant_feature_retained_with_scale_one)
            self.assertTrue(summary.independent_reference_verified)
        repeated = run_development_numeric_operator_conformance(REPO_ROOT)
        self.assertEqual(result, repeated)

    def test_probe_mutation_cannot_change_scaling_or_coefficients(self) -> None:
        case = self.contract.cases[0]
        training_count = len(self.contract.training_row_ids)
        m1_rows = tuple(
            row + (case.structural_values[index],)
            for index, row in enumerate(case.baseline_rows)
        )
        original = operators_module._fit_fixture_ridge(
            m1_rows,
            case.response,
            training_count=training_count,
            alpha=self.contract.ridge_alpha,
        )
        mutated_rows = m1_rows[:training_count] + tuple(
            tuple(-99999.0 for _ in row)
            for row in m1_rows[training_count:]
        )
        mutated_response = case.response[:training_count] + (88888.0, 77777.0)
        mutated = operators_module._fit_fixture_ridge(
            mutated_rows,
            mutated_response,
            training_count=training_count,
            alpha=self.contract.ridge_alpha,
        )
        self.assertEqual(original, mutated)
        self.assertAlmostEqual(0.5, original.statistics.means[0])
        self.assertAlmostEqual(
            math.sqrt(35.0 / 12.0),
            original.statistics.scales[0],
        )
        self.assertAlmostEqual(0.5, original.statistics.means[1])
        self.assertAlmostEqual(0.5, original.statistics.scales[1])
        self.assertEqual((2,), original.statistics.constant_columns)
        self.assertEqual(7.0, original.statistics.means[2])
        self.assertEqual(1.0, original.statistics.scales[2])
        self.assertEqual(4, len(original.coefficients))
        self.assertAlmostEqual(
            sum(case.response[:training_count]) / training_count,
            original.intercept,
        )

    def test_row_identity_and_fixed_alpha_fail_closed(self) -> None:
        case = self.contract.cases[0]
        mismatched = replace(case, row_ids=tuple(reversed(case.row_ids)))
        with self.assertRaisesRegex(
            NumericOperatorAuthorizationError,
            "exact ordered fixture row identity",
        ):
            operators_module._case_summary(self.contract, mismatched)
        with self.assertRaisesRegex(
            NumericOperatorAuthorizationError,
            "fixed ridge alpha",
        ):
            operators_module._fit_fixture_ridge(
                case.baseline_rows,
                case.response,
                training_count=len(self.contract.training_row_ids),
                alpha=0.01,
            )

    def test_independent_reference_drift_fails_closed(self) -> None:
        reference = self.contract.reference_cases[0]
        drifted_reference = replace(
            reference,
            m1_parameters=(
                reference.m1_parameters[0] + 0.000001,
                *reference.m1_parameters[1:],
            ),
        )
        drifted_contract = replace(
            self.contract,
            reference_cases=(
                drifted_reference,
                *self.contract.reference_cases[1:],
            ),
        )
        with self.assertRaisesRegex(
            AssertionError,
            "diverged from independent reference",
        ):
            operators_module._case_summary(
                drifted_contract,
                drifted_contract.cases[0],
            )

    def test_public_result_contains_digests_not_numeric_payloads(self) -> None:
        payload = self.result.as_mapping()
        self.assertEqual(
            "E1_NUMERIC_OPERATOR_FIXTURE_BEHAVIOR_ONLY",
            payload["evidence_class"],
        )
        self.assertEqual("NONE", payload["scientific_claim_authority"])
        serialized = json.dumps(payload, sort_keys=True)
        for forbidden_key in (
            "fixture_response",
            "baseline_columns",
            "structural_columns",
            "means",
            "scales",
            "coefficients",
            "intercept",
            "predictions",
            "fold_loss",
            "estimand",
        ):
            self.assertNotIn(f'"{forbidden_key}"', serialized)
        self.assertFalse(payload["fixture_rows_embedded"])
        self.assertFalse(payload["fixture_values_embedded"])
        self.assertFalse(payload["responses_embedded"])
        self.assertFalse(payload["predictions_embedded"])
        self.assertFalse(payload["standardization_values_embedded"])
        self.assertFalse(payload["model_parameters_embedded"])
        self.assertFalse(payload["probe_losses_embedded"])
        self.assertFalse(payload["fold_losses_embedded"])
        self.assertFalse(payload["estimands_embedded"])
        self.assertFalse(payload["formal_reports_embedded"])
        self.assertFalse(payload["scientific_claim_ready"])

    def test_numeric_module_does_not_import_surface_or_pilot_execution(self) -> None:
        source = Path(operators_module.__file__).read_text(encoding="utf-8")
        self.assertNotIn("generate_development_surface", source)
        self.assertNotIn("run_development_seed_fold_conformance", source)
        self.assertNotIn("run_development_degradation_matrix_sentinel", source)


if __name__ == "__main__":
    unittest.main()
