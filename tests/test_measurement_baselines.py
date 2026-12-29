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

from neural_observatory.baselines import (
    BASELINE_IDS,
    BASELINE_RELATIVE_PATH,
    BaselineAuthorizationError,
    BaselineStatus,
    _measure_artifact,
    load_development_baseline_contract,
    measure_development_baselines,
    validate_development_baseline_contract,
)
from neural_observatory.synthetic import (
    development_surface_payload_sha256,
    generate_development_surface,
)


class DevelopmentMeasurementBaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = load_development_baseline_contract(REPO_ROOT)
        cls.surface = generate_development_surface(REPO_ROOT, seed=1101)

    def test_frozen_contract_is_valid_and_digest_bound(self) -> None:
        path = REPO_ROOT / BASELINE_RELATIVE_PATH
        value = json.loads(path.read_text(encoding="utf-8"))
        report = validate_development_baseline_contract(
            value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            BASELINE_IDS,
            tuple(definition.baseline_id for definition in self.contract.definitions),
        )
        self.assertEqual("development", self.contract.allowed_role)
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

        mutated = deepcopy(value)
        mutated["authority"]["denied_operations"].remove("score_primary")
        report = validate_development_baseline_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("BASELINE_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(value)
        malformed["bindings"]["observer_surface_protocol"] = []
        report = validate_development_baseline_contract(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("BASELINE_CONTRACT_BINDING_INVALID", report.codes)

    def test_complete_surface_measurement_is_deterministic_and_finite(self) -> None:
        first = measure_development_baselines(
            REPO_ROOT, surface=self.surface
        )
        repeated = measure_development_baselines(
            REPO_ROOT, surface=self.surface
        )
        self.assertEqual(first, repeated)
        self.assertEqual(28, len(first.records))
        self.assertEqual(
            self.surface.receipt.payload_sha256,
            first.source_generation_payload_sha256,
        )
        self.assertEqual("NONE", first.scientific_claim_authority)
        for record in first.records:
            self.assertEqual(3, len(record.measurements))
            self.assertEqual(
                BASELINE_IDS,
                tuple(item.baseline_id for item in record.measurements),
            )
            for measurement in record.measurements:
                self.assertEqual(BaselineStatus.MEASURED, measurement.status)
                self.assertIsNotNone(measurement.value)
                self.assertTrue(math.isfinite(measurement.value))
            by_id = {
                measurement.baseline_id: measurement.value
                for measurement in record.measurements
            }
            self.assertGreaterEqual(by_id["signal_to_noise_ratio"], 0.0)
            self.assertLessEqual(by_id["signal_to_noise_ratio"], 1.0)
            self.assertGreaterEqual(by_id["effective_rank"], 1.0)
            self.assertLessEqual(by_id["effective_rank"], record.channel_count)
            self.assertGreaterEqual(
                by_id["random_projection_reconstruction_error"], 0.0
            )
            self.assertLessEqual(
                by_id["random_projection_reconstruction_error"], 1.0
            )

    def test_result_is_aggregate_only(self) -> None:
        package = measure_development_baselines(
            REPO_ROOT, surface=self.surface
        )
        mapping = package.as_mapping()
        self.assertFalse(mapping["raw_observations_embedded"])
        self.assertFalse(mapping["latent_states_embedded"])
        self.assertFalse(mapping["task_targets_embedded"])
        self.assertFalse(mapping["decoder_outcomes_embedded"])
        self.assertFalse(mapping["structural_metrics_embedded"])
        serialized = json.dumps(mapping, sort_keys=True)
        for forbidden in (
            '"observations"',
            '"states"',
            '"controls"',
            '"task_target"',
            '"expected_distances"',
            '"guidance_vectors"',
        ):
            self.assertNotIn(forbidden, serialized)

    def test_closed_form_one_and_two_channel_fixtures(self) -> None:
        one_channel = next(
            artifact
            for artifact in self.surface.randomized_observer_controls
            if len(artifact.operator.channel_ids) == 1
        )
        one_channel = replace(
            one_channel,
            observations=((0.0,), (2.0,)),
            operator=replace(
                one_channel.operator,
                noise_standard_deviation=0.5,
            ),
        )
        one_record = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=one_channel,
        )
        one_values = {
            measurement.baseline_id: measurement.value
            for measurement in one_record.measurements
        }
        self.assertAlmostEqual(0.75, one_values["signal_to_noise_ratio"])
        self.assertAlmostEqual(1.0, one_values["effective_rank"])
        self.assertAlmostEqual(
            0.0, one_values["random_projection_reconstruction_error"]
        )

        two_channel = replace(
            self.surface.undegraded_control,
            observations=((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)),
            operator=replace(
                self.surface.undegraded_control.operator,
                channel_ids=("channel-b", "channel-a"),
                noise_standard_deviation=0.0,
            ),
        )
        two_record = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=two_channel,
        )
        two_values = {
            measurement.baseline_id: measurement.value
            for measurement in two_record.measurements
        }
        self.assertAlmostEqual(1.0, two_values["signal_to_noise_ratio"])
        self.assertAlmostEqual(2.0, two_values["effective_rank"])
        self.assertAlmostEqual(
            0.5, two_values["random_projection_reconstruction_error"]
        )

    def test_measurements_are_invariant_to_channel_reordering(self) -> None:
        original = self.surface.randomized_observer_controls[3]
        reordered = replace(
            original,
            observations=tuple(
                tuple(reversed(row)) for row in original.observations
            ),
            operator=replace(
                original.operator,
                channel_ids=tuple(reversed(original.operator.channel_ids)),
            ),
        )
        measured_original = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=original,
        )
        measured_reordered = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=reordered,
        )
        self.assertEqual(
            measured_original.centered_observation_power,
            measured_reordered.centered_observation_power,
        )
        self.assertEqual(
            measured_original.measurements,
            measured_reordered.measurements,
        )

    def test_noise_free_measurements_are_scale_invariant(self) -> None:
        original = self.surface.undegraded_control
        scaled = replace(
            original,
            observations=tuple(
                tuple(value * 1e-9 for value in row)
                for row in original.observations
            ),
        )
        measured_original = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=original,
        )
        measured_scaled = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=scaled,
        )
        original_values = {
            item.baseline_id: item.value for item in measured_original.measurements
        }
        scaled_values = {
            item.baseline_id: item.value for item in measured_scaled.measurements
        }
        for baseline_id in BASELINE_IDS:
            self.assertAlmostEqual(
                original_values[baseline_id],
                scaled_values[baseline_id],
                places=12,
            )

    def test_zero_energy_abstains_and_nonfinite_input_is_rejected(self) -> None:
        original = self.surface.undegraded_control
        constant = replace(
            original,
            observations=tuple(
                tuple(0.0 for _ in row) for row in original.observations
            ),
        )
        record = _measure_artifact(
            self.contract,
            source_seed=self.surface.receipt.seed,
            artifact=constant,
        )
        self.assertTrue(
            all(
                measurement.status is BaselineStatus.ABSTAIN_ZERO_ENERGY
                and measurement.value is None
                for measurement in record.measurements
            )
        )

        invalid_rows = list(original.observations)
        invalid_rows[0] = (float("nan"), *invalid_rows[0][1:])
        invalid = replace(original, observations=tuple(invalid_rows))
        huge_rows = list(original.observations)
        huge_rows[0] = (1e308, *huge_rows[0][1:])
        huge = replace(original, observations=tuple(huge_rows))
        for artifact in (invalid, huge):
            with self.subTest(artifact=artifact.artifact_id):
                with self.assertRaises(BaselineAuthorizationError):
                    _measure_artifact(
                        self.contract,
                        source_seed=self.surface.receipt.seed,
                        artifact=artifact,
                    )

    def test_tampered_surface_is_rejected_before_measurement(self) -> None:
        artifact = self.surface.degradations[0]
        tampered_artifact = replace(artifact, level=0.123)
        tampered_surface = replace(
            self.surface,
            degradations=(
                tampered_artifact,
                *self.surface.degradations[1:],
            ),
        )
        with self.assertRaises(BaselineAuthorizationError):
            measure_development_baselines(
                REPO_ROOT, surface=tampered_surface
            )

        malformed_surface = replace(
            self.surface,
            degradations=(None, *self.surface.degradations[1:]),
        )
        with self.assertRaises(BaselineAuthorizationError):
            measure_development_baselines(
                REPO_ROOT, surface=malformed_surface
            )

        self_consistent = replace(
            tampered_surface,
            receipt=replace(
                tampered_surface.receipt,
                payload_sha256=development_surface_payload_sha256(
                    tampered_surface
                ),
            ),
        )
        with self.assertRaises(BaselineAuthorizationError) as context:
            measure_development_baselines(
                REPO_ROOT, surface=self_consistent
            )
        self.assertIn("SURFACE_CANONICAL_OUTPUT_INVALID", str(context.exception))


if __name__ == "__main__":
    unittest.main()
