from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.execution import (
    EXECUTION_RELATIVE_PATH,
    ExecutionAuthorizationError,
    load_development_execution_contract,
    validate_development_execution_contract,
)
from neural_observatory.protocols import SplitRole, file_sha256
from neural_observatory.synthetic import (
    DegradationKind,
    apply_degradation,
    development_surface_payload_sha256,
    generate_development_surface,
    validate_development_surface,
    validate_generation_receipt,
    write_generation_receipt,
)


def _dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


def _matvec(matrix, vector):
    return tuple(_dot(row, vector) for row in matrix)


def _distance(left, right):
    return math.sqrt(
        sum(
            (a - b) ** 2
            for left_row, right_row in zip(left, right, strict=True)
            for a, b in zip(left_row, right_row, strict=True)
        )
    )


class SyntheticOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.surface = generate_development_surface(REPO_ROOT, seed=1101)

    def test_execution_contract_is_closed_and_digest_bound(self) -> None:
        path = REPO_ROOT / EXECUTION_RELATIVE_PATH
        value = json.loads(path.read_text(encoding="utf-8"))
        report = validate_development_execution_contract(value, repo_root=REPO_ROOT)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        contract = load_development_execution_contract(REPO_ROOT)
        self.assertEqual(SplitRole.DEVELOPMENT, contract.allowed_role)
        self.assertEqual("NONE", contract.scientific_claim_authority)
        self.assertFalse(contract.raw_coordinates_in_git)

        mutated = deepcopy(value)
        mutated["bindings"]["observer_surface_protocol"]["sha256"] = "0" * 64
        report = validate_development_execution_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("EXECUTION_BINDING_DIGEST", report.codes)

        for field, replacement in (
            ("default_steps", 97),
            ("regime_period", 13),
            ("process_noise_standard_deviation", 0.02),
        ):
            with self.subTest(generator_field=field):
                mutated = deepcopy(value)
                mutated["generator"][field] = replacement
                report = validate_development_execution_contract(
                    mutated, repo_root=REPO_ROOT
                )
                self.assertIn("GENERATOR_CONFIG_INVALID", report.codes)

    def test_generation_is_deterministic_and_seed_isolated(self) -> None:
        repeated = generate_development_surface(REPO_ROOT, seed=1101)
        different = generate_development_surface(REPO_ROOT, seed=1102)
        self.assertEqual(
            self.surface.receipt.payload_sha256, repeated.receipt.payload_sha256
        )
        self.assertEqual(
            self.surface.oracle.latent_system.states,
            repeated.oracle.latent_system.states,
        )
        self.assertNotEqual(
            self.surface.receipt.payload_sha256, different.receipt.payload_sha256
        )
        self.assertNotEqual(
            self.surface.oracle.latent_system.states,
            different.oracle.latent_system.states,
        )

    def test_shape_and_known_oracles_are_exact(self) -> None:
        oracle = self.surface.oracle
        system = oracle.latent_system
        target = oracle.task_target
        self.assertEqual(oracle.bindings, system.bindings)
        self.assertEqual(oracle.bindings, target.bindings)
        self.assertEqual(oracle.bindings, oracle.reference_operator.bindings)
        self.assertEqual(96, len(system.states))
        self.assertTrue(all(len(state) == 6 for state in system.states))
        self.assertTrue(all(len(control) == 2 for control in system.controls))
        self.assertTrue(all(regime in (0, 1) for regime in system.regime_trace))
        self.assertEqual(2, len(target.projection))
        self.assertTrue(all(len(value) == 2 for value in target.values))
        self.assertTrue(
            all(len(value) == 6 for value in oracle.reference_observations)
        )

        for state, expected_target, expected_observation in zip(
            system.states,
            target.values,
            oracle.reference_observations,
            strict=True,
        ):
            self.assertEqual(_matvec(target.projection, state), expected_target)
            self.assertEqual(
                _matvec(oracle.reference_operator.matrix, state),
                expected_observation,
            )

    def test_channel_loss_has_nested_rank_and_known_blind_sets(self) -> None:
        losses = [
            artifact
            for artifact in self.surface.degradations
            if artifact.kind == DegradationKind.CHANNEL_LOSS.value
        ]
        ranks = [artifact.operator.spatial_rank for artifact in losses]
        blind_dimensions = [
            len(artifact.operator.blind_set_basis) for artifact in losses
        ]
        self.assertEqual([6, 5, 4, 3, 1], ranks)
        self.assertEqual([0, 1, 2, 3, 5], blind_dimensions)
        self.assertTrue(all(right < left for left, right in zip(ranks, ranks[1:])))

        for artifact in losses:
            for observer_row in artifact.operator.matrix:
                for blind_direction in artifact.operator.blind_set_basis:
                    self.assertAlmostEqual(
                        0.0, _dot(observer_row, blind_direction), places=12
                    )

    def test_frozen_degradations_and_guaranteed_controls(self) -> None:
        by_kind = {
            kind.value: [
                artifact
                for artifact in self.surface.degradations
                if artifact.kind == kind.value
            ]
            for kind in DegradationKind
        }
        self.assertEqual(
            {
                "channel_loss": 5,
                "additive_noise": 5,
                "correlated_noise": 4,
                "temporal_aggregation": 4,
                "drift": 4,
            },
            {kind: len(artifacts) for kind, artifacts in by_kind.items()},
        )
        reference = self.surface.oracle.reference_observations
        additive_distances = [
            _distance(reference, artifact.observations)
            for artifact in by_kind["additive_noise"]
        ]
        self.assertEqual(0.0, additive_distances[0])
        self.assertTrue(
            all(
                right > left
                for left, right in zip(
                    additive_distances, additive_distances[1:]
                )
            )
        )
        self.assertEqual(
            reference, by_kind["temporal_aggregation"][0].observations
        )
        self.assertEqual(reference, by_kind["drift"][0].observations)
        self.assertTrue(
            all(
                artifact.operator.noise_model == "equicorrelated_gaussian"
                for artifact in by_kind["correlated_noise"]
            )
        )
        with self.assertRaises(ValueError):
            apply_degradation(
                self.surface.oracle, DegradationKind.ADDITIVE_NOISE, 0.123
            )

    def test_controls_are_lineage_bound_and_dimension_matched(self) -> None:
        surface = self.surface
        self.assertEqual(
            surface.oracle.reference_observations,
            surface.undegraded_control.observations,
        )
        randomized_by_channels = {
            len(control.operator.channel_ids): control
            for control in surface.randomized_observer_controls
        }
        self.assertEqual({1, 3, 4, 5, 6}, set(randomized_by_channels))
        self.assertNotEqual(
            surface.oracle.reference_operator.matrix,
            randomized_by_channels[6].operator.matrix,
        )
        for artifact in surface.degradations:
            channel_count = len(artifact.operator.channel_ids)
            matched = randomized_by_channels[channel_count]
            self.assertEqual(
                matched.artifact_id, artifact.matched_randomized_control_id
            )
            self.assertEqual(
                surface.undegraded_control.artifact_id,
                artifact.matched_undegraded_control_id,
            )
            self.assertEqual(surface.oracle.bindings, artifact.bindings)
            self.assertEqual(surface.oracle.bindings, artifact.operator.bindings)

        for control in surface.randomized_observer_controls:
            for observer_row in control.operator.matrix:
                for blind_direction in control.operator.blind_set_basis:
                    self.assertAlmostEqual(
                        0.0, _dot(observer_row, blind_direction), places=12
                    )

    def test_reserved_roles_and_cross_role_seeds_fail_closed(self) -> None:
        reserved = (
            (SplitRole.CALIBRATION, 2101),
            (SplitRole.PRIMARY, 3101),
            (SplitRole.REPLICATION, 4101),
        )
        for role, seed in reserved:
            with self.subTest(role=role.value):
                with self.assertRaises(ExecutionAuthorizationError):
                    generate_development_surface(REPO_ROOT, seed=seed, role=role)
        with self.assertRaises(ExecutionAuthorizationError):
            generate_development_surface(
                REPO_ROOT, seed=2101, role=SplitRole.DEVELOPMENT
            )
        with self.assertRaises(ExecutionAuthorizationError):
            generate_development_surface(REPO_ROOT, seed=999999)

    def test_receipt_is_digest_only_and_cannot_be_written_into_repo(self) -> None:
        receipt = self.surface.receipt
        mapping = receipt.as_mapping()
        report = validate_generation_receipt(receipt, repo_root=REPO_ROOT)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertFalse(mapping["contains_raw_coordinates"])
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        self.assertEqual(64, len(mapping["payload_sha256"]))
        self.assertEqual(
            file_sha256(REPO_ROOT / EXECUTION_RELATIVE_PATH),
            mapping["execution_contract_sha256"],
        )
        forbidden = {"states", "controls", "observations", "values", "matrix"}
        self.assertTrue(forbidden.isdisjoint(mapping))

        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "receipt.json"
            written = write_generation_receipt(
                receipt, destination, repo_root=REPO_ROOT
            )
            self.assertEqual(mapping, json.loads(written.read_text(encoding="utf-8")))
        with self.assertRaises(ExecutionAuthorizationError):
            write_generation_receipt(
                receipt,
                REPO_ROOT / "artifacts" / "forbidden-receipt.json",
                repo_root=REPO_ROOT,
            )

        invalid_receipts = (
            replace(receipt, contains_raw_coordinates=True),
            replace(receipt, scientific_claim_authority="CLAIM_ALLOWED"),
            replace(receipt, seed=2101),
            replace(receipt, protocol_sha256="0" * 64),
            replace(receipt, degradation_artifact_count=1),
        )
        with tempfile.TemporaryDirectory() as directory:
            for index, invalid in enumerate(invalid_receipts):
                with self.subTest(invalid_receipt=index):
                    report = validate_generation_receipt(
                        invalid, repo_root=REPO_ROOT
                    )
                    self.assertFalse(report.valid)
                    with self.assertRaises(ExecutionAuthorizationError):
                        write_generation_receipt(
                            invalid,
                            Path(directory) / f"invalid-{index}.json",
                            repo_root=REPO_ROOT,
                        )

    def test_complete_surface_digest_validation_fails_closed(self) -> None:
        report = validate_development_surface(
            self.surface, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])

        artifact = self.surface.degradations[0]
        tampered_artifact = replace(artifact, level=0.123)
        tampered = replace(
            self.surface,
            degradations=(tampered_artifact, *self.surface.degradations[1:]),
        )
        report = validate_development_surface(tampered, repo_root=REPO_ROOT)
        self.assertIn("SURFACE_PAYLOAD_DIGEST_INVALID", report.codes)

        self_consistent = replace(
            tampered,
            receipt=replace(
                tampered.receipt,
                payload_sha256=development_surface_payload_sha256(tampered),
            ),
        )
        report = validate_development_surface(
            self_consistent, repo_root=REPO_ROOT
        )
        self.assertNotIn("SURFACE_PAYLOAD_DIGEST_INVALID", report.codes)
        self.assertIn("SURFACE_CANONICAL_OUTPUT_INVALID", report.codes)


if __name__ == "__main__":
    unittest.main()
