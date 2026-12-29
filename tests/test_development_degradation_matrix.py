from __future__ import annotations

from copy import deepcopy
import json
import math
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
PROVIDER_REPO = REPO_ROOT.parent / "neural-geometry"
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.matrix import (
    MATRIX_RELATIVE_PATH,
    MATRIX_SCHEMA_URI,
    MatrixAuthorizationError,
    MatrixStatus,
    load_development_degradation_matrix_contract,
    run_development_degradation_matrix_sentinel,
    validate_development_degradation_matrix_contract,
)
from neural_observatory.synthetic import generate_development_surface


class DevelopmentDegradationMatrixContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / MATRIX_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_degradation_matrix_contract(REPO_ROOT)

    def test_frozen_contract_is_valid_bound_and_narrow(self) -> None:
        report = validate_development_degradation_matrix_contract(
            self.value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(1101, self.contract.seed)
        self.assertEqual(96, self.contract.surface_steps)
        self.assertEqual(22, self.contract.expected_artifact_count)
        self.assertEqual(44, self.contract.expected_record_count)
        self.assertEqual(16, self.contract.expected_collapse_eligible_rows)
        self.assertEqual(28, self.contract.expected_collapse_abstained_rows)
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

        mutated = deepcopy(self.value)
        mutated["authority"]["denied_operations"].remove(
            "fit_incremental_prediction_meta_model"
        )
        report = validate_development_degradation_matrix_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("MATRIX_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["measurement_bundle_contract"] = []
        report = validate_development_degradation_matrix_contract(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("MATRIX_BINDING_INVALID", report.codes)

    def test_schema_freezes_every_matrix_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols"
                / "schemas"
                / "development-degradation-matrix-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(MATRIX_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "sentinel_scope",
            "artifact_manifest",
            "execution_reuse",
            "row_contract",
            "missingness_policy",
            "expected_eligibility",
            "matrix_validation",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section], schema["properties"][section]["const"]
                )


@unittest.skipUnless(
    (PROVIDER_REPO / ".git").exists(),
    "requires sibling neural-geometry Git repository",
)
class DevelopmentDegradationMatrixIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = load_development_degradation_matrix_contract(REPO_ROOT)
        cls.surface = generate_development_surface(
            REPO_ROOT, seed=1101, steps=96
        )
        cls.result = run_development_degradation_matrix_sentinel(
            REPO_ROOT,
            surface=cls.surface,
            provider_repository=PROVIDER_REPO,
        )

    def test_matrix_is_complete_ordered_and_duplicate_free(self) -> None:
        result = self.result
        self.assertEqual(
            MatrixStatus.COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS,
            result.status,
        )
        self.assertTrue(result.provider_verified)
        self.assertEqual(22, len(result.artifact_bindings))
        self.assertEqual(44, len(result.records))
        self.assertEqual((), result.record_abstentions)
        self.assertEqual((), result.issues)
        self.assertIsNotNone(result.b0_9_reference_sha256)
        self.assertEqual(
            44, len({record.join_key for record in result.records})
        )
        expected_artifacts = tuple(
            (kind, level)
            for kind, levels in self.contract.artifact_manifest
            for level in levels
        )
        self.assertEqual(
            tuple(
                item
                for artifact in expected_artifacts
                for item in (artifact, artifact)
            ),
            tuple(
                (record.degradation_kind, record.degradation_level)
                for record in result.records
            ),
        )
        self.assertEqual(
            tuple(
                family
                for _ in expected_artifacts
                for family in self.contract.decoder_families
            ),
            tuple(record.decoder_family for record in result.records),
        )

    def test_metric_eligibility_preserves_structural_abstention_in_rows(self) -> None:
        summaries = {
            item.feature_id: item for item in self.result.eligibility_summaries
        }
        for feature_id in (
            "signal_to_noise_ratio",
            "effective_rank",
            "random_projection_reconstruction_error",
            "projection_shadow_fidelity",
            "local_geodesic_distortion",
        ):
            with self.subTest(feature_id=feature_id):
                self.assertEqual(44, summaries[feature_id].eligible_row_count)
                self.assertEqual(0, summaries[feature_id].abstained_row_count)
        collapse = summaries["distinguishability_collapse_rate"]
        self.assertEqual(16, collapse.eligible_row_count)
        self.assertEqual(28, collapse.abstained_row_count)
        abstentions = tuple(
            feature
            for record in self.result.records
            for feature in record.features
            if feature.feature_id == "distinguishability_collapse_rate"
            and not feature.metric_eligible
        )
        self.assertEqual(28, len(abstentions))
        for feature in abstentions:
            self.assertIsNone(feature.value)
            self.assertEqual(
                "ABSTAIN_UNSUPPORTED_OBSERVER", feature.source_status
            )
            self.assertIsNotNone(feature.exclusion_reason)

    def test_aggregate_result_is_deterministic_finite_and_payload_free(self) -> None:
        repeated = run_development_degradation_matrix_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=PROVIDER_REPO,
        )
        self.assertEqual(self.result, repeated)
        for record in self.result.records:
            for feature in record.features:
                if feature.metric_eligible:
                    assert feature.value is not None
                    self.assertTrue(math.isfinite(feature.value))
            for measure in (
                record.outcome,
                record.target_shift_control,
                record.randomized_observer_control,
            ):
                self.assertTrue(math.isfinite(measure.value))
        mapping = self.result.as_mapping()
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        for key in (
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
            '"observations"',
            '"states"',
            '"task_targets"',
            '"predictions"',
            '"weights"',
            '"calculation_inputs"',
            '"formal_report"',
        ):
            self.assertNotIn(forbidden, serialized)

    def test_wrong_provider_abstains_atomically_and_wrong_seed_is_rejected(self) -> None:
        result = run_development_degradation_matrix_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=REPO_ROOT,
        )
        self.assertEqual(MatrixStatus.ABSTAIN_MATRIX_INVALID, result.status)
        self.assertEqual((), result.records)
        self.assertEqual((), result.artifact_bindings)
        self.assertIn("PROVIDER_IDENTITY_OR_REVISION_INVALID", result.issues)

        other_surface = generate_development_surface(
            REPO_ROOT, seed=1102, steps=96
        )
        with self.assertRaises(MatrixAuthorizationError):
            run_development_degradation_matrix_sentinel(
                REPO_ROOT,
                surface=other_surface,
                provider_repository=PROVIDER_REPO,
            )


if __name__ == "__main__":
    unittest.main()
