from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
PROVIDER_REPO = REPO_ROOT.parent / "neural-geometry"
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.multi_seed_runner as runner_module
from neural_observatory.multi_seed_runner import (
    MULTI_SEED_RUNNER_RELATIVE_PATH,
    MULTI_SEED_RUNNER_SCHEMA_URI,
    MultiSeedRunnerAuthorizationError,
    MultiSeedRunnerStatus,
    SeedMatrixSummary,
    compose_invented_multi_seed_matrix_summaries,
    load_development_multi_seed_runner_contract,
    run_development_multi_seed_runner_conformance,
    validate_development_multi_seed_runner_contract,
)
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentMultiSeedRunnerContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / MULTI_SEED_RUNNER_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = load_development_multi_seed_runner_contract(REPO_ROOT)

    def test_contract_is_exact_bound_and_execution_closed(self) -> None:
        report = validate_development_multi_seed_runner_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            tuple(range(1101, 1113)),
            self.contract.development_seed_roster,
        )
        self.assertEqual(1101, self.contract.equivalence_seed)
        self.assertEqual(96, self.contract.surface_steps)
        self.assertEqual(22, self.contract.artifact_count_per_seed)
        self.assertEqual(44, self.contract.record_count_per_seed)
        self.assertEqual(528, self.contract.nominal_total_record_count)
        self.assertEqual(
            "INVENTED_MULTI_SEED_ORCHESTRATION_AND_SINGLE_SEED_B0_10_"
            "EQUIVALENCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)
        activation = self.value["activation_effect"]
        self.assertFalse(activation["execution_ready"])
        self.assertFalse(activation["execution_command_available"])
        self.assertFalse(
            activation["development_pilot_result_retention_authorized"]
        )

    def test_schema_freezes_every_runner_policy_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-multi-seed-matrix-runner-conformance-v0.1."
                "schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(MULTI_SEED_RUNNER_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "runner_scope",
            "invented_orchestration_fixture",
            "single_seed_equivalence",
            "atomic_failure_policy",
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
        widened = deepcopy(self.value)
        widened["runner_scope"][
            "public_all_development_numeric_runner_available"
        ] = True
        report = validate_development_multi_seed_runner_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("MULTI_SEED_RUNNER_CONTRACT_MISMATCH", report.codes)
        self.assertIn("MULTI_SEED_RUNNER_SCOPE_INVALID", report.codes)

        authorized = deepcopy(self.value)
        authorized["activation_effect"]["execution_ready"] = True
        report = validate_development_multi_seed_runner_contract(
            authorized,
            repo_root=REPO_ROOT,
        )
        self.assertIn("MULTI_SEED_RUNNER_AUTHORITY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["degradation_matrix_contract"] = []
        report = validate_development_multi_seed_runner_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("MULTI_SEED_RUNNER_BINDING_INVALID", report.codes)

    def test_invented_roster_is_complete_ordered_and_deterministic(self) -> None:
        first = compose_invented_multi_seed_matrix_summaries(REPO_ROOT)
        second = compose_invented_multi_seed_matrix_summaries(REPO_ROOT)
        self.assertEqual(first, second)
        self.assertEqual(12, len(first))
        self.assertEqual(tuple(range(1101, 1113)), tuple(
            summary.source_seed for summary in first
        ))
        self.assertEqual(528, sum(summary.record_count for summary in first))
        self.assertEqual(12, len({
            summary.matrix_result_sha256 for summary in first
        }))
        self.assertTrue(all(
            summary.matrix_status
            == "COMPOSED_WITH_EXPECTED_STRUCTURAL_ABSTENTIONS"
            and summary.artifact_count == 22
            and summary.record_count == 44
            and summary.record_abstention_count == 0
            for summary in first
        ))

    def test_atomic_orchestrator_rejects_failure_duplicates_and_bad_order(
        self,
    ) -> None:
        contract = self.contract
        calls: list[int] = []

        def failing_builder(seed: int) -> SeedMatrixSummary:
            calls.append(seed)
            if seed == 1103:
                raise RuntimeError("injected")
            return runner_module._invented_seed_summary(contract, seed)

        with self.assertRaisesRegex(
            MultiSeedRunnerAuthorizationError,
            "SEED_BUILDER_FAILED:1103",
        ):
            runner_module._compose_seed_matrix_summaries(
                contract.development_seed_roster,
                builder=failing_builder,
                expected_status=contract.expected_matrix_status,
                expected_artifact_count=contract.artifact_count_per_seed,
                expected_record_count=contract.record_count_per_seed,
            )
        self.assertEqual([1101, 1102, 1103], calls)

        with self.assertRaisesRegex(
            MultiSeedRunnerAuthorizationError,
            "EXPECTED_SEED_ROSTER_DUPLICATE",
        ):
            runner_module._compose_seed_matrix_summaries(
                (1101, 1101),
                builder=lambda seed: runner_module._invented_seed_summary(
                    contract, seed
                ),
                expected_status=contract.expected_matrix_status,
                expected_artifact_count=contract.artifact_count_per_seed,
                expected_record_count=contract.record_count_per_seed,
            )

        with self.assertRaisesRegex(
            MultiSeedRunnerAuthorizationError,
            "EXPECTED_SEED_ROSTER_NOT_CANONICAL",
        ):
            runner_module._compose_seed_matrix_summaries(
                (1102, 1101),
                builder=lambda seed: runner_module._invented_seed_summary(
                    contract, seed
                ),
                expected_status=contract.expected_matrix_status,
                expected_artifact_count=contract.artifact_count_per_seed,
                expected_record_count=contract.record_count_per_seed,
            )

        def duplicate_result(_seed: int) -> SeedMatrixSummary:
            return runner_module._invented_seed_summary(contract, 1101)

        with self.assertRaisesRegex(
            MultiSeedRunnerAuthorizationError,
            "SEED_SUMMARY_ID_INVALID:1102",
        ):
            runner_module._compose_seed_matrix_summaries(
                (1101, 1102),
                builder=duplicate_result,
                expected_status=contract.expected_matrix_status,
                expected_artifact_count=contract.artifact_count_per_seed,
                expected_record_count=contract.record_count_per_seed,
            )

        invalid = runner_module._invented_seed_summary(contract, 1101)
        invalid = SeedMatrixSummary(
            source_seed=invalid.source_seed,
            matrix_status=invalid.matrix_status,
            artifact_count=invalid.artifact_count,
            record_count=invalid.record_count + 1,
            record_abstention_count=invalid.record_abstention_count,
            matrix_content_sha256="not-a-digest",
            matrix_result_sha256=invalid.matrix_result_sha256,
        )
        with self.assertRaisesRegex(
            MultiSeedRunnerAuthorizationError,
            "SEED_SUMMARY_CONTENT_INVALID:1101",
        ):
            runner_module._compose_seed_matrix_summaries(
                (1101,),
                builder=lambda _seed: invalid,
                expected_status=contract.expected_matrix_status,
                expected_artifact_count=contract.artifact_count_per_seed,
                expected_record_count=contract.record_count_per_seed,
            )

    def test_no_split_was_consumed_and_no_pilot_runner_is_exposed(self) -> None:
        _, split = load_b0_records(REPO_ROOT)
        for role in SplitRole:
            with self.subTest(role=role.value):
                self.assertFalse(dict(split.partitions)[role].consumed)
        source = (REPO_ROOT / "src/neural_observatory/multi_seed_runner.py").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("def run_complete_development_pilot", source)
        self.assertNotIn("write_invented_development_result_fixture", source)
        self.assertNotIn("compute_fold_loss", source)


@unittest.skipUnless(
    (PROVIDER_REPO / ".git").exists(),
    "requires sibling neural-geometry Git repository",
)
class DevelopmentMultiSeedRunnerIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = run_development_multi_seed_runner_conformance(
            REPO_ROOT,
            provider_repository=PROVIDER_REPO,
        )

    def test_single_seed_runner_is_exactly_B0_10_equivalent(self) -> None:
        result = self.result
        self.assertEqual(
            MultiSeedRunnerStatus
            .COMPOSED_INVENTED_ROSTER_AND_SINGLE_SEED_B0_10_EQUIVALENCE,
            result.status,
        )
        self.assertTrue(result.b0_10_full_mapping_equivalent)
        self.assertEqual(
            result.b0_10_reference_result_sha256,
            result.b0_10_runner_result_sha256,
        )
        self.assertEqual(1101, result.actual_equivalence_seed)
        self.assertEqual(1101, result.actual_equivalence_summary.source_seed)
        self.assertEqual(22, result.actual_equivalence_summary.artifact_count)
        self.assertEqual(44, result.actual_equivalence_summary.record_count)
        self.assertEqual(
            result.b0_10_runner_result_sha256,
            result.actual_equivalence_summary.matrix_result_sha256,
        )
        self.assertEqual(1, result.development_surfaces_generated)
        self.assertEqual(1, result.actual_development_seed_count)

    def test_result_is_aggregate_only_nonexecuting_and_nonclaiming(self) -> None:
        result = self.result
        self.assertEqual(12, len(result.invented_seed_summaries))
        self.assertEqual(528, result.invented_nominal_record_count)
        self.assertFalse(result.multi_seed_development_values_materialized)
        self.assertFalse(result.matrix_rows_embedded)
        self.assertFalse(result.feature_or_decoder_values_embedded)
        self.assertFalse(result.fold_losses_computed)
        self.assertFalse(result.estimands_computed)
        self.assertFalse(result.result_package_written)
        self.assertFalse(result.development_split_consumed)
        self.assertFalse(result.reserved_splits_consumed)
        self.assertFalse(result.execution_ready)
        self.assertFalse(result.scientific_claim_ready)
        self.assertEqual("NONE", result.scientific_claim_authority)
        serialized = json.dumps(result.as_mapping(), sort_keys=True)
        for forbidden in (
            '"records"',
            '"features"',
            '"outcome"',
            '"observations"',
            '"states"',
            '"task_targets"',
            '"predictions"',
            '"weights"',
            '"formal_reports"',
        ):
            self.assertNotIn(forbidden, serialized)

    def test_wrong_provider_aborts_without_partial_conformance_result(self) -> None:
        with self.assertRaisesRegex(
            MultiSeedRunnerAuthorizationError,
            "B0_10_EXACT_EQUIVALENCE_INVALID",
        ):
            run_development_multi_seed_runner_conformance(
                REPO_ROOT,
                provider_repository=REPO_ROOT,
            )


if __name__ == "__main__":
    unittest.main()
