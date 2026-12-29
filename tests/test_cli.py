from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.cli import main


def _invoke(*arguments: str) -> tuple[int, str, str]:
    stdout = StringIO()
    stderr = StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        status = main(arguments, repo_root=REPO_ROOT)
    return status, stdout.getvalue(), stderr.getvalue()


class CommandLineTests(unittest.TestCase):
    def test_no_arguments_preserves_validation_command(self) -> None:
        status, stdout, stderr = _invoke()
        self.assertEqual(0, status)
        self.assertEqual("", stderr)
        self.assertIn("source-lock: valid", stdout)
        self.assertIn("b0.2 development execution contract: valid", stdout)
        self.assertIn("b0.3 metric provider adapter contract: valid", stdout)
        self.assertIn(
            "b0.4 distinguishability-collapse metric contract: valid", stdout
        )
        self.assertIn(
            "b0.5 development measurement baseline contract: valid", stdout
        )
        self.assertIn("b0.6 development pilot preregistration: valid", stdout)
        self.assertIn(
            "b0.7 single-artifact harness conformance contract: valid", stdout
        )
        self.assertIn(
            "b0.8 training-block provider bridge contract: valid", stdout
        )
        self.assertIn(
            "b0.9 single-artifact measurement bundle contract: valid", stdout
        )
        self.assertIn(
            "b0.10 single-seed degradation matrix contract: valid", stdout
        )
        self.assertIn(
            "b0.11 two-seed fold-manifest conformance contract: valid", stdout
        )
        self.assertIn(
            "b0.12 fixture numeric-operator conformance contract: valid",
            stdout,
        )
        self.assertIn(
            "b0.13 complete-development execution plan contract: valid",
            stdout,
        )
        self.assertIn(
            "b0.14 fold-local permutation-control amendment: valid",
            stdout,
        )
        self.assertIn(
            "b0.15 aggregate result-package writer conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.16 bounded multi-seed matrix-runner conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.17 read-only runtime preflight conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.18 prospective activation receipt conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.19 invented run-bound preflight lifecycle conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.20 invented authenticated decision persistence conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.21 invented activation transaction coordinator conformance: valid",
            stdout,
        )
        self.assertIn(
            "b0.22 operational authorization workflow design: valid",
            stdout,
        )

    def test_operational_authorization_readiness_is_deterministic_and_safe(
        self,
    ) -> None:
        first_status, first_stdout, first_stderr = _invoke(
            "operational-authorization-readiness"
        )
        second_status, second_stdout, second_stderr = _invoke(
            "operational-authorization-readiness"
        )
        self.assertEqual(0, first_status)
        self.assertEqual(0, second_status)
        self.assertEqual("", first_stderr)
        self.assertEqual("", second_stderr)
        self.assertEqual(first_stdout, second_stdout)

        readiness = json.loads(first_stdout)
        self.assertEqual("DECISION_REQUIRED", readiness["status"])
        self.assertEqual([], readiness["approved_development_seed_ids"])
        self.assertEqual("NONE", readiness["scientific_claim_authority"])
        self.assertFalse(readiness["approved_decision_present"])
        self.assertFalse(readiness["actual_run_bound_receipt_issued"])
        self.assertFalse(readiness["execution_authorized"])
        self.assertFalse(readiness["retention_authorized"])
        self.assertFalse(readiness["execution_ready"])
        self.assertFalse(readiness["development_split_consumed"])
        self.assertFalse(readiness["reserved_splits_consumed"])
        self.assertEqual(
            [
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ],
            readiness["operational_blockers"],
        )
        self.assertRegex(readiness["content_sha256"], r"^[0-9a-f]{64}$")
        forbidden_keys = {
            "subject_id",
            "session_id",
            "output_root",
            "authentication_event_sha256",
            "approval_evidence_sha256",
            "signature_bundle_sha256",
        }
        self.assertTrue(forbidden_keys.isdisjoint(readiness))

    def test_preflight_development_emits_ephemeral_read_only_receipt(self) -> None:
        provider_repository = REPO_ROOT.parent / "neural-geometry"
        if not (provider_repository / ".git").exists():
            self.skipTest("requires sibling neural-geometry Git repository")
        with tempfile.TemporaryDirectory() as directory:
            output_root = Path(directory)
            before = output_root.stat()
            status, stdout, stderr = _invoke(
                "preflight-development",
                "--provider-repository",
                str(provider_repository),
                "--output-root",
                str(output_root),
            )
            after = output_root.stat()
            self.assertEqual(0, status)
            self.assertEqual("", stderr)
            self.assertEqual((), tuple(output_root.iterdir()))
            self.assertEqual(before.st_mtime_ns, after.st_mtime_ns)
            receipt = json.loads(stdout)
            self.assertEqual(
                "PREFLIGHT_CONFORMANCE_PASS_RUN_NOT_AUTHORIZED",
                receipt["status"],
            )
            self.assertFalse(receipt["run_bound"])
            self.assertFalse(receipt["provider"]["provider_executed"])
            self.assertFalse(receipt["receipt_persisted"])
            self.assertFalse(receipt["execution_ready"])

            missing = output_root / "missing"
            status, stdout, stderr = _invoke(
                "preflight-development",
                "--provider-repository",
                str(provider_repository),
                "--output-root",
                str(missing),
            )
            self.assertEqual(2, status)
            self.assertEqual("", stdout)
            self.assertIn("must already exist", stderr)
            self.assertFalse(missing.exists())

    def test_generate_development_prints_digest_only_receipt(self) -> None:
        status, stdout, stderr = _invoke(
            "generate-development",
            "--seed",
            "1101",
        )
        self.assertEqual(0, status)
        self.assertEqual("", stderr)
        receipt = json.loads(stdout)
        self.assertEqual("development", receipt["role"])
        self.assertEqual(1101, receipt["seed"])
        self.assertFalse(receipt["contains_raw_coordinates"])
        self.assertEqual("NONE", receipt["scientific_claim_authority"])
        forbidden = {"states", "controls", "observations", "values", "matrix"}
        self.assertTrue(forbidden.isdisjoint(receipt))

    def test_generate_can_write_only_an_outside_repository_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "receipt.json"
            status, stdout, stderr = _invoke(
                "generate-development",
                "--seed",
                "1102",
                "--steps",
                "32",
                "--receipt",
                str(destination),
            )
            self.assertEqual(0, status)
            self.assertEqual("", stderr)
            self.assertEqual(json.loads(stdout), json.loads(destination.read_text()))
            self.assertEqual(32, json.loads(stdout)["steps"])

        forbidden_path = REPO_ROOT / "artifacts" / "forbidden-cli-receipt.json"
        status, stdout, stderr = _invoke(
            "generate-development",
            "--seed",
            "1101",
            "--receipt",
            str(forbidden_path),
        )
        self.assertEqual(2, status)
        self.assertEqual("", stdout)
        self.assertIn("outside the repository", stderr)
        self.assertFalse(forbidden_path.exists())

    def test_reserved_and_unknown_seeds_fail_without_output(self) -> None:
        for seed in (2101, 3101, 4101, 999999):
            with self.subTest(seed=seed):
                status, stdout, stderr = _invoke(
                    "generate-development",
                    "--seed",
                    str(seed),
                )
                self.assertEqual(2, status)
                self.assertEqual("", stdout)
                self.assertIn("not development", stderr)

    def test_invalid_steps_fail_without_output(self) -> None:
        status, stdout, stderr = _invoke(
            "generate-development",
            "--seed",
            "1101",
            "--steps",
            "15",
        )
        self.assertEqual(2, status)
        self.assertEqual("", stdout)
        self.assertIn("outside the frozen development range", stderr)


if __name__ == "__main__":
    unittest.main()
