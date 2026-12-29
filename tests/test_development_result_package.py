from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.result_package as result_package_module
from neural_observatory.result_package import (
    RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
    RESULT_PACKAGE_CONFORMANCE_SCHEMA_URI,
    RESULT_PACKAGE_SCHEMA_RELATIVE_PATH,
    RESULT_PACKAGE_SCHEMA_URI,
    ResultPackageAuthorizationError,
    build_invented_development_result_fixture,
    load_development_result_package_contract,
    validate_development_result_package,
    validate_development_result_package_contract,
    write_invented_development_result_fixture,
)
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentResultPackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = load_development_result_package_contract(REPO_ROOT)
        cls.fixture = build_invented_development_result_fixture(REPO_ROOT)

    def test_contract_is_exact_bound_and_fixture_only(self) -> None:
        report = validate_development_result_package_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(tuple(range(1101, 1113)), self.contract.development_seeds)
        self.assertEqual(528, self.contract.aggregate_row_nominal_count)
        self.assertEqual(72, self.contract.fold_manifest_count)
        self.assertEqual(72, self.contract.association_break_manifest_count)
        self.assertEqual(72, self.contract.fold_result_count)
        self.assertEqual(6, self.contract.estimand_count)
        self.assertEqual(
            "INVENTED_RESULT_PACKAGE_SCHEMA_AND_EXTERNAL_WRITER_"
            "CONFORMANCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

    def test_contract_schema_freezes_every_policy_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-result-package-conformance-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(RESULT_PACKAGE_CONFORMANCE_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "package_schema_policy",
            "required_sections",
            "invented_fixture",
            "atomic_writer_policy",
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

    def test_result_schema_is_closed_and_full_cardinality(self) -> None:
        schema = json.loads(
            (REPO_ROOT / RESULT_PACKAGE_SCHEMA_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(RESULT_PACKAGE_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(12, schema["properties"]["seed_results"]["minItems"])
        self.assertEqual(12, schema["properties"]["seed_results"]["maxItems"])
        for field in (
            "fold_manifests",
            "association_break_manifests",
            "fold_results",
        ):
            with self.subTest(field=field):
                self.assertEqual(72, schema["properties"][field]["minItems"])
                self.assertEqual(72, schema["properties"][field]["maxItems"])
        self.assertEqual(6, schema["properties"]["estimands"]["minItems"])
        self.assertEqual(6, schema["properties"]["estimands"]["maxItems"])
        for definition in schema["$defs"].values():
            if isinstance(definition, dict) and definition.get("type") == "object":
                self.assertFalse(definition["additionalProperties"])

    def test_contract_mutations_and_binding_drift_fail_closed(self) -> None:
        mutated = deepcopy(self.value)
        mutated["activation_effect"][
            "development_pilot_result_retention_authorized"
        ] = True
        report = validate_development_result_package_contract(
            mutated,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RESULT_PACKAGE_CONTRACT_MISMATCH", report.codes)
        self.assertIn("RESULT_PACKAGE_CONTRACT_AUTHORITY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["result_package_schema"] = []
        report = validate_development_result_package_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RESULT_PACKAGE_CONTRACT_BINDING_INVALID", report.codes)

        widened = deepcopy(self.value)
        widened["atomic_writer_policy"]["destination_overwrite"] = "ALLOWED"
        report = validate_development_result_package_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RESULT_PACKAGE_CONTRACT_SCOPE_INVALID", report.codes)

    def test_invented_fixture_is_deterministic_complete_and_nonclaiming(self) -> None:
        first = deepcopy(self.fixture)
        second = build_invented_development_result_fixture(REPO_ROOT)
        self.assertEqual(first, second)
        report = validate_development_result_package(first, repo_root=REPO_ROOT)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual("INVENTED_CONFORMANCE_FIXTURE", first["run_class"])
        self.assertEqual(12, len(first["seed_results"]))
        self.assertEqual(528, first["aggregate_rows"]["nominal_count"])
        self.assertEqual(72, len(first["fold_manifests"]))
        self.assertEqual(72, len(first["association_break_manifests"]))
        self.assertEqual(72, len(first["fold_results"]))
        self.assertEqual(6, len(first["estimands"]))
        self.assertEqual(1, len(first["failures"]))
        self.assertEqual(1, len(first["counterevidence"]))
        self.assertFalse(first["claim_ceiling"]["scientific_claim_ready"])
        self.assertFalse(first["run_identity"]["development_split_consumed"])
        self.assertFalse(first["run_identity"]["reserved_splits_consumed"])
        self.assertTrue(
            all(
                manifest["heldout_seed_used_as_source"] is False
                for manifest in first["association_break_manifests"]
            )
        )
        first_estimand = first["estimands"][0]
        self.assertEqual("ABSTAINED", first_estimand["primary_status"])
        self.assertEqual(11, first_estimand["primary_complete_seed_count"])
        self.assertIsNone(first_estimand["primary_macro_mean"])

    def test_nonfinite_lineage_status_failure_and_claim_mutations_fail(self) -> None:
        cases: list[tuple[str, dict, str]] = []

        nonfinite = deepcopy(self.fixture)
        nonfinite["fold_results"][1]["M0"]["loss"] = math.inf
        cases.append(
            (
                "nonfinite",
                nonfinite,
                "RESULT_PACKAGE_UPSTREAM_OR_ENCODING_INVALID",
            )
        )

        wrong_difference = deepcopy(self.fixture)
        wrong_difference["fold_results"][1]["primary_difference"] = 99.0
        cases.append(
            (
                "wrong_difference",
                wrong_difference,
                "RESULT_PACKAGE_FOLD_RESULTS_INVALID",
            )
        )

        missing_failure = deepcopy(self.fixture)
        missing_failure["failures"] = []
        cases.append(
            (
                "missing_failure",
                missing_failure,
                "RESULT_PACKAGE_FAILURES_INCOMPLETE",
            )
        )

        missing_counterevidence = deepcopy(self.fixture)
        missing_counterevidence["counterevidence"] = []
        cases.append(
            (
                "missing_counterevidence",
                missing_counterevidence,
                "RESULT_PACKAGE_COUNTEREVIDENCE_INCOMPLETE",
            )
        )

        raw_payload = deepcopy(self.fixture)
        raw_payload["payload_policy"]["raw_observations_embedded"] = True
        cases.append(
            (
                "raw_payload",
                raw_payload,
                "RESULT_PACKAGE_PAYLOAD_POLICY_INVALID",
            )
        )

        claim = deepcopy(self.fixture)
        claim["claim_ceiling"]["scientific_claim_ready"] = True
        cases.append(
            ("claim", claim, "RESULT_PACKAGE_CLAIM_CEILING_INVALID")
        )

        digest = deepcopy(self.fixture)
        digest["run_identity"]["contract_digests"][
            "result_package_contract"
        ] = "0" * 64
        cases.append(
            (
                "digest",
                digest,
                "RESULT_PACKAGE_CONTRACT_DIGESTS_INVALID",
            )
        )

        wrong_mapping = deepcopy(self.fixture)
        wrong_mapping["association_break_manifests"][0][
            "mapping_sha256"
        ] = "0" * 64
        cases.append(
            (
                "wrong_mapping",
                wrong_mapping,
                "RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
            )
        )

        malformed_associations = deepcopy(self.fixture)
        malformed_associations["association_break_manifests"] = []
        cases.append(
            (
                "malformed_associations",
                malformed_associations,
                "RESULT_PACKAGE_ASSOCIATION_MANIFESTS_INVALID",
            )
        )

        for name, package, expected_code in cases:
            with self.subTest(name=name):
                report = validate_development_result_package(
                    package,
                    repo_root=REPO_ROOT,
                )
                self.assertIn(expected_code, report.codes)

        malformed_identity = deepcopy(self.fixture)
        malformed_identity["run_class"] = []
        report = validate_development_result_package(
            malformed_identity,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RESULT_PACKAGE_SHAPE_INVALID", report.codes)

    def test_atomic_writer_publishes_exact_fixture_once_outside_repo(self) -> None:
        fixture = deepcopy(self.fixture)
        with tempfile.TemporaryDirectory() as directory:
            external_root = Path(directory)
            receipt = write_invented_development_result_fixture(
                fixture,
                external_root,
                repo_root=REPO_ROOT,
            )
            destination = Path(receipt.destination)
            self.assertTrue(destination.is_file())
            payload = destination.read_bytes()
            self.assertEqual(receipt.byte_count, len(payload))
            self.assertEqual(receipt.content_sha256, hashlib.sha256(payload).hexdigest())
            self.assertTrue(receipt.atomic_no_clobber_publish)
            self.assertTrue(receipt.post_publish_verified)
            self.assertFalse(receipt.scientific_claim_ready)
            self.assertEqual(
                stat.S_IMODE(destination.stat().st_mode),
                0o600,
            )
            self.assertEqual(fixture, json.loads(payload))
            self.assertEqual(
                [destination.name],
                [path.name for path in external_root.iterdir()],
            )
            original = payload
            with self.assertRaises(ResultPackageAuthorizationError):
                write_invented_development_result_fixture(
                    fixture,
                    external_root,
                    repo_root=REPO_ROOT,
                )
            self.assertEqual(original, destination.read_bytes())

    def test_writer_rejects_repo_missing_symlink_mutated_and_actual_run(self) -> None:
        fixture = deepcopy(self.fixture)
        with self.assertRaises(ResultPackageAuthorizationError):
            write_invented_development_result_fixture(
                fixture,
                REPO_ROOT,
                repo_root=REPO_ROOT,
            )

        with tempfile.TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            missing = temporary_root / "not-created"
            with self.assertRaises(ResultPackageAuthorizationError):
                write_invented_development_result_fixture(
                    fixture,
                    missing,
                    repo_root=REPO_ROOT,
                )
            self.assertFalse(missing.exists())

            real_root = temporary_root / "real"
            real_root.mkdir()
            symlink_root = temporary_root / "link"
            symlink_root.symlink_to(real_root, target_is_directory=True)
            with self.assertRaises(ResultPackageAuthorizationError):
                write_invented_development_result_fixture(
                    fixture,
                    symlink_root,
                    repo_root=REPO_ROOT,
                )

            mutated = deepcopy(fixture)
            mutated["package_id"] = "different-invented-package"
            report = validate_development_result_package(
                mutated,
                repo_root=REPO_ROOT,
            )
            self.assertTrue(report.valid)
            with self.assertRaises(ResultPackageAuthorizationError):
                write_invented_development_result_fixture(
                    mutated,
                    real_root,
                    repo_root=REPO_ROOT,
                )

            actual = deepcopy(fixture)
            actual["run_class"] = "DEVELOPMENT_PILOT_RUN"
            actual["fixture_id"] = None
            for name, receipt in actual["receipts"].items():
                receipt["status"] = "VALIDATED"
                receipt["receipt_sha256"] = hashlib.sha256(
                    f"invented-structural-validation/{name}".encode("utf-8")
                ).hexdigest()
                receipt["details_sha256"] = hashlib.sha256(
                    f"invented-structural-details/{name}".encode("utf-8")
                ).hexdigest()
            report = validate_development_result_package(
                actual,
                repo_root=REPO_ROOT,
            )
            self.assertTrue(report.valid, [issue.render() for issue in report.issues])
            with self.assertRaises(ResultPackageAuthorizationError):
                write_invented_development_result_fixture(
                    actual,
                    real_root,
                    repo_root=REPO_ROOT,
                )
            self.assertEqual([], list(real_root.iterdir()))

    def test_writer_removes_unverified_publish_after_directory_fsync_failure(
        self,
    ) -> None:
        fixture = deepcopy(self.fixture)
        with tempfile.TemporaryDirectory() as directory:
            external_root = Path(directory)
            with patch.object(
                result_package_module.os,
                "fsync",
                side_effect=[None, OSError("injected directory fsync failure")],
            ):
                with self.assertRaises(ResultPackageAuthorizationError):
                    write_invented_development_result_fixture(
                        fixture,
                        external_root,
                        repo_root=REPO_ROOT,
                    )
            self.assertEqual([], list(external_root.iterdir()))

    def test_split_gates_and_module_import_boundary_remain_closed(self) -> None:
        _, split = load_b0_records(REPO_ROOT)
        for role, partition in split.partitions:
            with self.subTest(role=role):
                self.assertFalse(partition.consumed)
        self.assertFalse(dict(split.partitions)[SplitRole.DEVELOPMENT].consumed)
        source = Path(result_package_module.__file__).read_text(encoding="utf-8")
        self.assertNotIn("from .synthetic import", source)
        self.assertNotIn("from .provider_bridge import", source)
        self.assertNotIn("from .matrix import", source)
        self.assertNotIn("from .harness import", source)
        self.assertNotIn("from .operators import", source)
        for name in (
            "run_complete_development_pilot",
            "write_development_pilot_result",
            "execute_development_fold",
        ):
            self.assertFalse(hasattr(result_package_module, name), name)


if __name__ == "__main__":
    unittest.main()
