from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.harness as harness_module
from neural_observatory.baselines import BaselineStatus
from neural_observatory.distinguishability import CollapseStatus
from neural_observatory.harness import (
    HARNESS_RELATIVE_PATH,
    HARNESS_SCHEMA_URI,
    HarnessAuthorizationError,
    HarnessStatus,
    _decoder_score,
    _training_block_baselines,
    load_development_harness_contract,
    run_development_harness_sentinel,
    validate_development_harness_contract,
)
from neural_observatory.synthetic import generate_development_surface


class DevelopmentHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract_value = json.loads(
            (REPO_ROOT / HARNESS_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_harness_contract(REPO_ROOT)
        cls.surface = generate_development_surface(
            REPO_ROOT, seed=1101, steps=96
        )

    def test_frozen_contract_is_valid_bound_and_narrow(self) -> None:
        report = validate_development_harness_contract(
            self.contract_value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(1101, self.contract.seed)
        self.assertEqual(96, self.contract.surface_steps)
        self.assertEqual("channel_loss", self.contract.artifact_kind)
        self.assertEqual(0.5, self.contract.artifact_level)
        self.assertEqual(
            "SINGLE_DEVELOPMENT_ARTIFACT_CONFORMANCE_SENTINEL_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

        mutated = deepcopy(self.contract_value)
        mutated["authority"]["denied_operations"].remove(
            "run_complete_development_pilot"
        )
        report = validate_development_harness_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("HARNESS_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.contract_value)
        malformed["bindings"]["pilot_preregistration"] = []
        report = validate_development_harness_contract(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("HARNESS_BINDING_INVALID", report.codes)

        unsafe_partition = deepcopy(self.contract_value)
        unsafe_partition["temporal_partition"][
            "train_validation_purge_indices"
        ] = "[48,52)"
        unsafe_partition["temporal_partition"]["purge_width_steps"] = 4
        report = validate_development_harness_contract(
            unsafe_partition, repo_root=REPO_ROOT
        )
        self.assertIn("HARNESS_CONTRACT_MISMATCH", report.codes)
        self.assertIn("HARNESS_PARTITION_INVALID", report.codes)

    def test_schema_freezes_every_harness_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols"
                / "schemas"
                / "development-harness-conformance-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(HARNESS_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "sentinel_scope",
            "temporal_partition",
            "implementation",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.contract_value[section],
                    schema["properties"][section]["const"],
                )

    def test_only_exact_seed_steps_and_artifact_are_authorized(self) -> None:
        wrong_seed = generate_development_surface(
            REPO_ROOT, seed=1102, steps=96
        )
        with self.assertRaisesRegex(HarnessAuthorizationError, "exact development"):
            run_development_harness_sentinel(REPO_ROOT, surface=wrong_seed)

        wrong_steps = generate_development_surface(
            REPO_ROOT, seed=1101, steps=95
        )
        with self.assertRaisesRegex(HarnessAuthorizationError, "96-step"):
            run_development_harness_sentinel(REPO_ROOT, surface=wrong_steps)

        self.assertFalse(hasattr(harness_module, "run_complete_development_pilot"))
        self.assertFalse(hasattr(harness_module, "fit_incremental_prediction_meta_model"))

    def test_ephemeral_sentinel_is_deterministic_finite_and_aggregate_only(self) -> None:
        first = run_development_harness_sentinel(
            REPO_ROOT, surface=self.surface
        )
        repeated = run_development_harness_sentinel(
            REPO_ROOT, surface=self.surface
        )
        self.assertEqual(first, repeated)
        self.assertEqual(
            HarnessStatus.MEASURED_CONFORMANCE_SENTINEL, first.status
        )
        self.assertEqual(48, first.training_block_baselines.sample_count)
        self.assertEqual(3, len(first.training_block_baselines.measurements))
        for measurement in first.training_block_baselines.measurements:
            self.assertEqual(BaselineStatus.MEASURED, measurement.status)
            self.assertIsNotNone(measurement.value)
            self.assertTrue(math.isfinite(measurement.value))
        self.assertEqual(
            CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL,
            first.distinguishability.status,
        )
        for family in (
            first.decoder_losses,
            first.target_shift_controls,
            first.randomized_observer_controls,
        ):
            self.assertEqual(2, len(family))
            for result in family:
                self.assertEqual(
                    HarnessStatus.MEASURED_CONFORMANCE_SENTINEL,
                    result.status,
                )
                self.assertIsNotNone(result.normalized_squared_error_loss)
                self.assertTrue(math.isfinite(result.normalized_squared_error_loss))

        mapping = first.as_mapping()
        self.assertFalse(mapping["raw_observations_embedded"])
        self.assertFalse(mapping["task_targets_embedded"])
        self.assertFalse(mapping["predictions_embedded"])
        self.assertFalse(mapping["model_parameters_embedded"])
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        self.assertEqual(
            {
                "projection_shadow_fidelity": (
                    "ABSTAIN_PROVIDER_EXECUTION_NOT_AUTHORIZED"
                ),
                "local_geodesic_distortion": (
                    "ABSTAIN_PROVIDER_EXECUTION_NOT_AUTHORIZED"
                ),
            },
            mapping["provider_metric_statuses"],
        )
        serialized = json.dumps(mapping, sort_keys=True)
        for forbidden in (
            '"observations"',
            '"task_targets"',
            '"predictions"',
            '"weights"',
            '"covariance"',
            '"states"',
        ):
            self.assertNotIn(forbidden, serialized)

    def test_feature_measurement_cannot_read_future_blocks(self) -> None:
        artifact = next(
            item
            for item in self.surface.degradations
            if item.kind == "channel_loss" and item.level == 0.5
        )
        original = _training_block_baselines(
            REPO_ROOT, self.surface, artifact
        )
        future_mutated = replace(
            artifact,
            observations=(
                *artifact.observations[:48],
                *tuple(
                    tuple(value + 1000.0 for value in row)
                    for row in artifact.observations[48:]
                ),
            ),
        )
        mutated = _training_block_baselines(
            REPO_ROOT, self.surface, future_mutated
        )
        self.assertEqual(original.measurements, mutated.measurements)
        self.assertEqual(original.sample_count, mutated.sample_count)
        self.assertEqual(original.channel_count, mutated.channel_count)
        self.assertNotEqual(
            original.source_artifact_sha256, mutated.source_artifact_sha256
        )
        self.assertNotEqual(
            original.block_payload_sha256, mutated.block_payload_sha256
        )

    def test_top_level_status_includes_baseline_abstention(self) -> None:
        artifact = next(
            item
            for item in self.surface.degradations
            if item.kind == "channel_loss" and item.level == 0.5
        )
        baselines = _training_block_baselines(
            REPO_ROOT, self.surface, artifact
        )
        first = baselines.measurements[0]
        abstaining = replace(
            baselines,
            measurements=(
                replace(
                    first,
                    status=BaselineStatus.ABSTAIN_ZERO_ENERGY,
                    value=None,
                    reason="test abstention",
                ),
                *baselines.measurements[1:],
            ),
        )
        with patch.object(
            harness_module,
            "_training_block_baselines",
            return_value=abstaining,
        ):
            result = run_development_harness_sentinel(
                REPO_ROOT, surface=self.surface
            )
        self.assertEqual(HarnessStatus.ABSTAIN_NUMERICAL_FAILURE, result.status)

    def test_purge_observations_do_not_affect_decoder_selection_or_score(self) -> None:
        artifact = next(
            item
            for item in self.surface.degradations
            if item.kind == "channel_loss" and item.level == 0.5
        )
        targets = self.surface.oracle.task_target.values
        observations = artifact.observations
        mutated = (
            *observations[:48],
            *tuple(
                tuple(value + 500.0 for value in row)
                for row in observations[48:56]
            ),
            *observations[56:72],
            *tuple(
                tuple(value - 500.0 for value in row)
                for row in observations[72:80]
            ),
            *observations[80:],
        )
        for family in ("ridge_linear", "kalman_filter"):
            with self.subTest(family=family):
                original = _decoder_score(
                    family,
                    observations,
                    targets,
                    shift_training_targets=False,
                )
                changed = _decoder_score(
                    family,
                    mutated,
                    targets,
                    shift_training_targets=False,
                )
                self.assertEqual(original, changed)


if __name__ == "__main__":
    unittest.main()
