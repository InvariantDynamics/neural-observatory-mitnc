from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
PROVIDER_REPO = REPO_ROOT.parent / "neural-geometry"
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.preflight as preflight_module
from neural_observatory.preflight import (
    PREFLIGHT_RECEIPT_SCHEMA_URI,
    PREFLIGHT_RELATIVE_PATH,
    PREFLIGHT_SCHEMA_URI,
    PreflightAuthorizationError,
    PreflightConformanceStatus,
    collect_development_runtime_preflight,
    load_development_runtime_preflight_contract,
    validate_development_runtime_preflight_contract,
    validate_development_runtime_preflight_receipt,
)
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentRuntimePreflightContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / PREFLIGHT_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_runtime_preflight_contract(REPO_ROOT)

    def test_contract_is_exact_bound_and_run_closed(self) -> None:
        report = validate_development_runtime_preflight_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual("b0-17-read-only-conformance", self.contract.preflight_id)
        self.assertEqual((3, 11, 0), self.contract.minimum_python_version)
        self.assertEqual(589824000, self.contract.estimated_peak_working_set_bytes)
        self.assertEqual(2359296000, self.contract.minimum_physical_memory_bytes)
        self.assertEqual(1073741824, self.contract.minimum_output_free_bytes)
        self.assertEqual(
            (
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ),
            self.contract.remaining_blockers,
        )
        self.assertEqual(
            "READ_ONLY_RUNTIME_PROVIDER_CAPACITY_OUTPUT_ROOT_"
            "PREFLIGHT_CONFORMANCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

    def test_schemas_are_closed_and_freeze_policy_sections(self) -> None:
        contract_schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-runtime-preflight-conformance-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        receipt_schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-runtime-preflight-receipt-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(PREFLIGHT_SCHEMA_URI, contract_schema["$id"])
        self.assertEqual(PREFLIGHT_RECEIPT_SCHEMA_URI, receipt_schema["$id"])
        self.assertFalse(contract_schema["additionalProperties"])
        self.assertFalse(receipt_schema["additionalProperties"])
        checks_schema = receipt_schema["properties"]["checks"]
        self.assertEqual(13, checks_schema["minItems"])
        self.assertEqual(13, checks_schema["maxItems"])
        self.assertFalse(checks_schema["items"])
        self.assertEqual(13, len(checks_schema["prefixItems"]))
        for section in (
            "preflight_scope",
            "source_repository_policy",
            "runtime_policy",
            "provider_policy",
            "capacity_model",
            "output_root_policy",
            "activation_effect",
            "authority",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section],
                    contract_schema["properties"][section]["const"],
                )

    def test_contract_mutations_and_binding_drift_fail_closed(self) -> None:
        widened = deepcopy(self.value)
        widened["activation_effect"]["execution_ready"] = True
        report = validate_development_runtime_preflight_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PREFLIGHT_CONTRACT_MISMATCH", report.codes)
        self.assertIn("PREFLIGHT_CONTRACT_ACTIVATION_INVALID", report.codes)

        benchmark_claim = deepcopy(self.value)
        benchmark_claim["capacity_model"][
            "capacity_values_empirically_benchmarked"
        ] = True
        report = validate_development_runtime_preflight_contract(
            benchmark_claim,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PREFLIGHT_CONTRACT_CAPACITY_MODEL_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["multi_seed_runner_contract"] = []
        report = validate_development_runtime_preflight_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PREFLIGHT_CONTRACT_BINDING_INVALID", report.codes)

    def test_capacity_arithmetic_is_topology_derived_not_a_benchmark(self) -> None:
        capacity = self.value["capacity_model"]
        surface_bytes = 12 * 96 * (6 + 2 + 6) * 8
        artifact_bytes = 12 * 22 * 96 * 6 * 8
        fold_bytes = 14976 * 8 * 8
        expected_base = surface_bytes + artifact_bytes + fold_bytes
        self.assertEqual(expected_base, capacity["base_numerical_payload_bytes"])
        self.assertEqual(
            expected_base * 256,
            capacity["estimated_peak_working_set_bytes"],
        )
        self.assertFalse(capacity["capacity_values_empirically_benchmarked"])
        self.assertFalse(capacity["capacity_pass_is_success_guarantee"])

    def test_no_split_is_consumed_and_no_execution_path_is_exposed(self) -> None:
        _, split = load_b0_records(REPO_ROOT)
        for role in SplitRole:
            with self.subTest(role=role.value):
                self.assertFalse(dict(split.partitions)[role].consumed)
        source = (REPO_ROOT / "src/neural_observatory/preflight.py").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("build_and_validate(", source)
        self.assertNotIn("generate_development_surface(", source)
        self.assertNotIn("write_invented_development_result_fixture(", source)


@unittest.skipUnless(
    (PROVIDER_REPO / ".git").exists(),
    "requires sibling neural-geometry Git repository",
)
class DevelopmentRuntimePreflightIntegrationTests(unittest.TestCase):
    def test_live_preflight_is_read_only_ephemeral_and_non_run_bound(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output_root = Path(directory)
            before = preflight_module._directory_fingerprint(output_root)
            before_names = tuple(output_root.iterdir())
            with patch.object(
                preflight_module.PinnedNeuralGeometryProvider,
                "_execute",
                side_effect=AssertionError("provider execution is forbidden"),
            ):
                receipt = collect_development_runtime_preflight(
                    REPO_ROOT,
                    provider_repository=PROVIDER_REPO,
                    output_root=output_root,
                )
            after = preflight_module._directory_fingerprint(output_root)
            self.assertEqual(before, after)
            self.assertEqual(before_names, tuple(output_root.iterdir()))

        value = receipt.as_mapping()
        report = validate_development_runtime_preflight_receipt(
            value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            PreflightConformanceStatus.PASS_RUN_NOT_AUTHORIZED,
            receipt.status,
        )
        self.assertTrue(value["provider"]["exact_revision_verified"])
        self.assertFalse(value["provider"]["provider_executed"])
        self.assertTrue(value["capacity"]["guardrails_passed"])
        self.assertTrue(value["output_root"]["unchanged_during_preflight"])
        self.assertEqual(
            "NOT_PROBED_READ_ONLY",
            value["output_root"]["atomic_publish_capability"],
        )
        self.assertFalse(value["run_bound"])
        self.assertIsNone(value["run_id"])
        self.assertFalse(value["receipt_persisted"])
        self.assertFalse(value["execution_ready"])
        self.assertFalse(value["development_split_consumed"])
        self.assertFalse(value["reserved_splits_consumed"])
        self.assertNotIn("multi_seed_runner_not_implemented", value["run_blockers"])

    def test_invalid_output_roots_are_rejected_without_creation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            external = Path(directory)
            missing = external / "missing"
            with self.assertRaisesRegex(
                PreflightAuthorizationError,
                "must already exist",
            ):
                collect_development_runtime_preflight(
                    REPO_ROOT,
                    provider_repository=PROVIDER_REPO,
                    output_root=missing,
                )
            self.assertFalse(missing.exists())

            file_path = external / "file"
            file_path.touch()
            with self.assertRaisesRegex(
                PreflightAuthorizationError,
                "must be a directory",
            ):
                collect_development_runtime_preflight(
                    REPO_ROOT,
                    provider_repository=PROVIDER_REPO,
                    output_root=file_path,
                )

            target = external / "target"
            target.mkdir()
            symlink = external / "symlink"
            symlink.symlink_to(target, target_is_directory=True)
            with self.assertRaisesRegex(
                PreflightAuthorizationError,
                "must not be a symlink",
            ):
                collect_development_runtime_preflight(
                    REPO_ROOT,
                    provider_repository=PROVIDER_REPO,
                    output_root=symlink,
                )

        with self.assertRaisesRegex(
            PreflightAuthorizationError,
            "outside the repository",
        ):
            collect_development_runtime_preflight(
                REPO_ROOT,
                provider_repository=PROVIDER_REPO,
                output_root=REPO_ROOT,
            )

    def test_provider_and_capacity_failures_return_nonauthorizing_receipts(self) -> None:
        with tempfile.TemporaryDirectory() as output_directory:
            output_root = Path(output_directory)
            with tempfile.TemporaryDirectory() as provider_directory:
                provider_failure = collect_development_runtime_preflight(
                    REPO_ROOT,
                    provider_repository=Path(provider_directory),
                    output_root=output_root,
                ).as_mapping()
            self.assertEqual(
                "PREFLIGHT_CONFORMANCE_FAIL_RUN_NOT_AUTHORIZED",
                provider_failure["status"],
            )
            self.assertFalse(
                provider_failure["provider"]["exact_revision_verified"]
            )
            self.assertFalse(provider_failure["provider"]["provider_executed"])
            self.assertIn("preflight_guardrail_failed", provider_failure["run_blockers"])

            with (
                patch.object(preflight_module, "_physical_memory_bytes", return_value=0),
                patch.object(
                    preflight_module.shutil,
                    "disk_usage",
                    return_value=SimpleNamespace(total=1, used=1, free=0),
                ),
            ):
                capacity_failure = collect_development_runtime_preflight(
                    REPO_ROOT,
                    provider_repository=PROVIDER_REPO,
                    output_root=output_root,
                ).as_mapping()
            self.assertEqual(
                "PREFLIGHT_CONFORMANCE_FAIL_RUN_NOT_AUTHORIZED",
                capacity_failure["status"],
            )
            self.assertFalse(capacity_failure["capacity"]["guardrails_passed"])
            self.assertFalse(capacity_failure["execution_ready"])

    def test_receipt_mutations_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            receipt = collect_development_runtime_preflight(
                REPO_ROOT,
                provider_repository=PROVIDER_REPO,
                output_root=Path(directory),
            ).as_mapping()

        claim = deepcopy(receipt)
        claim["scientific_claim_authority"] = "BCI"
        report = validate_development_runtime_preflight_receipt(
            claim,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PREFLIGHT_RECEIPT_DIGEST_INVALID", report.codes)
        self.assertIn("PREFLIGHT_RECEIPT_AUTHORITY_INVALID", report.codes)

        run_bound = deepcopy(receipt)
        run_bound["run_bound"] = True
        report = validate_development_runtime_preflight_receipt(
            run_bound,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PREFLIGHT_RECEIPT_AUTHORITY_INVALID", report.codes)

        missing_blocker = deepcopy(receipt)
        missing_blocker["run_blockers"] = missing_blocker["run_blockers"][1:]
        report = validate_development_runtime_preflight_receipt(
            missing_blocker,
            repo_root=REPO_ROOT,
        )
        self.assertIn("PREFLIGHT_RECEIPT_BLOCKERS_INVALID", report.codes)

        spoofed_check = deepcopy(receipt)
        spoofed_check["checks"][8]["check_id"] = "invented_provider_check"
        spoofed_check["content_sha256"] = (
            preflight_module._receipt_content_sha256(spoofed_check)
        )
        report = validate_development_runtime_preflight_receipt(
            spoofed_check,
            repo_root=REPO_ROOT,
        )
        self.assertNotIn("PREFLIGHT_RECEIPT_DIGEST_INVALID", report.codes)
        self.assertIn("PREFLIGHT_RECEIPT_CHECKS_INVALID", report.codes)

        inconsistent_provider = deepcopy(receipt)
        inconsistent_provider["provider"]["exact_revision_verified"] = False
        inconsistent_provider["content_sha256"] = (
            preflight_module._receipt_content_sha256(inconsistent_provider)
        )
        report = validate_development_runtime_preflight_receipt(
            inconsistent_provider,
            repo_root=REPO_ROOT,
        )
        self.assertNotIn("PREFLIGHT_RECEIPT_DIGEST_INVALID", report.codes)
        self.assertIn("PREFLIGHT_RECEIPT_POLICY_INVALID", report.codes)

        inconsistent_capacity = deepcopy(receipt)
        inconsistent_capacity["capacity"]["guardrails_passed"] = False
        inconsistent_capacity["content_sha256"] = (
            preflight_module._receipt_content_sha256(inconsistent_capacity)
        )
        report = validate_development_runtime_preflight_receipt(
            inconsistent_capacity,
            repo_root=REPO_ROOT,
        )
        self.assertNotIn("PREFLIGHT_RECEIPT_DIGEST_INVALID", report.codes)
        self.assertIn("PREFLIGHT_RECEIPT_POLICY_INVALID", report.codes)


if __name__ == "__main__":
    unittest.main()
