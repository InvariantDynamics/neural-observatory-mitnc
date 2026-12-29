from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.distinguishability import (
    COLLAPSE_RELATIVE_PATH,
    CollapseStatus,
    compute_distinguishability_collapse,
    load_distinguishability_collapse_contract,
    task_blind_subspace_energy_ratio,
    validate_distinguishability_collapse_contract,
)
from neural_observatory.synthetic import DegradationKind, generate_development_surface


class DistinguishabilityCollapseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.surface = generate_development_surface(REPO_ROOT, seed=1101)
        cls.contract = load_distinguishability_collapse_contract(REPO_ROOT)

    def test_frozen_contract_is_valid_and_bound(self) -> None:
        value = json.loads(
            (REPO_ROOT / COLLAPSE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        report = validate_distinguishability_collapse_contract(
            value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            "task_blind_subspace_energy_ratio_v0.1",
            self.contract.estimator_id,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

        mutated = deepcopy(value)
        mutated["metric"]["direction"] = "lower_is_worse"
        report = validate_distinguishability_collapse_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("COLLAPSE_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(value)
        malformed["bindings"]["metric_provider_adapter_contract"] = []
        report = validate_distinguishability_collapse_contract(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("COLLAPSE_BINDING_INVALID", report.codes)

    def test_full_rank_is_zero_and_formula_endpoints_are_exact(self) -> None:
        result = compute_distinguishability_collapse(
            REPO_ROOT,
            surface=self.surface,
            artifact=self.surface.undegraded_control,
        )
        self.assertEqual(
            CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL, result.status
        )
        self.assertEqual(0.0, result.value)

        task_projection = self.surface.oracle.task_target.projection
        dimension = self.surface.oracle.latent_system.state_dimension
        identity = tuple(
            tuple(1.0 if row == column else 0.0 for column in range(dimension))
            for row in range(dimension)
        )
        self.assertEqual(
            0.0, task_blind_subspace_energy_ratio(task_projection, ())
        )
        self.assertAlmostEqual(
            1.0,
            task_blind_subspace_energy_ratio(task_projection, identity),
            places=12,
        )

    def test_nested_channel_loss_is_monotone_and_basis_invariant(self) -> None:
        artifacts = [
            artifact
            for artifact in self.surface.degradations
            if artifact.kind == DegradationKind.CHANNEL_LOSS.value
        ]
        results = [
            compute_distinguishability_collapse(
                REPO_ROOT, surface=self.surface, artifact=artifact
            )
            for artifact in artifacts
        ]
        values = [result.value for result in results]
        self.assertTrue(
            all(
                result.status is CollapseStatus.MEASURED_DEVELOPMENT_SENTINEL
                for result in results
            )
        )
        self.assertEqual(0.0, values[0])
        self.assertTrue(
            all(right >= left for left, right in zip(values, values[1:]))
        )

        original_basis = artifacts[-1].operator.blind_set_basis
        equivalent_basis = tuple(
            tuple(-value for value in row) for row in reversed(original_basis)
        )
        task_projection = self.surface.oracle.task_target.projection
        self.assertAlmostEqual(
            task_blind_subspace_energy_ratio(task_projection, original_basis),
            task_blind_subspace_energy_ratio(task_projection, equivalent_basis),
            places=12,
        )

    def test_unsupported_observers_abstain(self) -> None:
        cases = (
            next(
                artifact
                for artifact in self.surface.degradations
                if artifact.kind == DegradationKind.ADDITIVE_NOISE.value
                and artifact.level == 0.05
            ),
            next(
                artifact
                for artifact in self.surface.degradations
                if artifact.kind == DegradationKind.TEMPORAL_AGGREGATION.value
                and artifact.level == 2.0
            ),
            next(
                artifact
                for artifact in self.surface.degradations
                if artifact.kind == DegradationKind.DRIFT.value
                and artifact.level == 0.1
            ),
        )
        for artifact in cases:
            with self.subTest(kind=artifact.kind, level=artifact.level):
                result = compute_distinguishability_collapse(
                    REPO_ROOT, surface=self.surface, artifact=artifact
                )
                self.assertEqual(
                    CollapseStatus.ABSTAIN_UNSUPPORTED_OBSERVER, result.status
                )
                self.assertIsNone(result.value)

    def test_invalid_basis_surface_and_membership_fail_closed(self) -> None:
        original = next(
            artifact
            for artifact in reversed(self.surface.degradations)
            if artifact.kind == DegradationKind.CHANNEL_LOSS.value
        )
        duplicate_basis = (
            original.operator.blind_set_basis[0],
            original.operator.blind_set_basis[0],
            *original.operator.blind_set_basis[2:],
        )
        with self.assertRaises(ValueError):
            task_blind_subspace_energy_ratio(
                self.surface.oracle.task_target.projection, duplicate_basis
            )

        outsider = replace(original, artifact_id="outside-surface-sentinel")
        outside = compute_distinguishability_collapse(
            REPO_ROOT, surface=self.surface, artifact=outsider
        )
        self.assertEqual(
            CollapseStatus.ABSTAIN_ARTIFACT_NOT_IN_SURFACE, outside.status
        )

        tampered = replace(
            self.surface,
            receipt=replace(self.surface.receipt, payload_sha256="0" * 64),
        )
        invalid_surface = compute_distinguishability_collapse(
            REPO_ROOT, surface=tampered, artifact=original
        )
        self.assertEqual(
            CollapseStatus.ABSTAIN_INVALID_SURFACE, invalid_surface.status
        )

    def test_result_is_aggregate_only_and_non_claiming(self) -> None:
        result = compute_distinguishability_collapse(
            REPO_ROOT,
            surface=self.surface,
            artifact=self.surface.undegraded_control,
        )
        mapping = result.as_mapping()
        self.assertFalse(mapping["raw_payloads_embedded"])
        self.assertEqual("E1_METRIC_CONFORMANCE_ONLY", mapping["evidence_class"])
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        serialized = json.dumps(mapping, sort_keys=True)
        for forbidden in (
            "states",
            "observations",
            "task_projection",
            "blind_set_basis",
            "operator_matrix",
        ):
            self.assertNotIn(forbidden, serialized)


if __name__ == "__main__":
    unittest.main()
