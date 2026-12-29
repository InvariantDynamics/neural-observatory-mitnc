from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.operational_authorization import (
    OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_RELATIVE_PATH,
    OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_URI,
    OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH,
    OPERATIONAL_AUTHORIZATION_DESIGN_SCHEMA_RELATIVE_PATH,
    OPERATIONAL_AUTHORIZATION_DESIGN_SCHEMA_URI,
    OperationalAuthorizationReadinessStatus,
    assess_development_operational_authorization_readiness,
    load_development_operational_authorization_design,
    validate_development_operational_authorization_design,
)
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentOperationalAuthorizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.design = load_development_operational_authorization_design(REPO_ROOT)

    def test_design_is_frozen_bound_and_decision_required(self) -> None:
        report = validate_development_operational_authorization_design(
            self.value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            OperationalAuthorizationReadinessStatus.DECISION_REQUIRED,
            self.design.readiness_status,
        )
        self.assertEqual(
            "WORKFLOW_DESIGN_ONLY_NO_OPERATIONAL_AUTHORITY",
            self.design.execution_authority,
        )
        self.assertEqual("NONE", self.design.scientific_claim_authority)

    def test_two_schemas_are_closed_and_have_exact_identity(self) -> None:
        expected = (
            (
                OPERATIONAL_AUTHORIZATION_DESIGN_SCHEMA_RELATIVE_PATH,
                OPERATIONAL_AUTHORIZATION_DESIGN_SCHEMA_URI,
            ),
            (
                OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_RELATIVE_PATH,
                OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_URI,
            ),
        )
        for path, schema_uri in expected:
            with self.subTest(path=path):
                schema = json.loads((REPO_ROOT / path).read_text(encoding="utf-8"))
                self.assertEqual(schema_uri, schema["$id"])
                self.assertEqual("object", schema["type"])
                self.assertFalse(schema["additionalProperties"])

    def test_design_mutation_and_bad_binding_fail_closed(self) -> None:
        widened = deepcopy(self.value)
        widened["approval_policy"]["execution_authorized"] = True
        report = validate_development_operational_authorization_design(
            widened, repo_root=REPO_ROOT
        )
        self.assertIn("OPERATIONAL_AUTHORIZATION_DESIGN_MISMATCH", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["prospective_decision_schema"] = []
        report = validate_development_operational_authorization_design(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("OPERATIONAL_AUTHORIZATION_BINDING_INVALID", report.codes)

    def test_roles_identity_scope_and_approval_remain_unresolved(self) -> None:
        self.assertEqual(
            "UNRESOLVED_NAMED_HUMAN_REQUIRED", self.design.issuer_subject
        )
        self.assertEqual(
            "UNRESOLVED_NAMED_HUMAN_REQUIRED", self.design.revoker_subject
        )
        self.assertEqual(
            "UNRESOLVED_NAMED_HUMAN_REQUIRED", self.design.runner_subject
        )
        self.assertTrue(self.design.issuer_and_revoker_must_be_distinct)
        self.assertEqual("UNRESOLVED", self.design.identity_provider)
        self.assertFalse(self.design.identity_adapter_implemented)
        self.assertEqual("development", self.design.candidate_split_role)
        self.assertEqual(tuple(range(1101, 1113)), self.design.allowed_development_seed_ids)
        self.assertEqual((), self.design.approved_development_seed_ids)
        self.assertEqual("UNRESOLVED_EXTERNAL_ABSOLUTE_PATH", self.design.output_root)
        self.assertFalse(self.design.execution_authorized)
        self.assertFalse(self.design.retention_authorized)
        self.assertFalse(self.design.automatic_retry_authorized)

    def test_prospective_decision_schema_requires_governed_surface(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT / OPERATIONAL_AUTHORIZATION_DECISION_SCHEMA_RELATIVE_PATH
            ).read_text(encoding="utf-8")
        )
        self.assertIn("Schema validity is never execution authority", schema["$comment"])
        self.assertEqual(
            ["DRAFT", "APPROVED", "DENIED", "REVOKED"],
            schema["properties"]["status"]["enum"],
        )
        for section in (
            "issuer",
            "revoker",
            "runner",
            "approval_evidence_verifier",
            "scope",
            "approvals",
            "failure_policy",
            "evidence_package",
            "authority",
            "claim_ceiling",
        ):
            with self.subTest(section=section):
                self.assertFalse(
                    schema["properties"][section]["additionalProperties"]
                )
        self.assertTrue(
            {
                "issuer",
                "revoker",
                "runner",
                "approval_evidence_verifier",
                "scope",
                "approvals",
                "failure_policy",
                "evidence_package",
            }.issubset(schema["required"])
        )
        self.assertTrue(
            {
                "subject_id",
                "identity_provider",
                "execution_identity_must_match",
            }.issubset(schema["properties"]["runner"]["required"])
        )
        self.assertTrue(
            {
                "verifier_id",
                "verifier_version",
                "verifier_policy_sha256",
            }.issubset(
                schema["properties"]["approval_evidence_verifier"]["required"]
            )
        )
        self.assertIn(
            "storage_destination_id",
            schema["properties"]["evidence_package"]["required"],
        )
        self.assertEqual(
            "development",
            schema["properties"]["scope"]["properties"]["split_role"]["const"],
        )
        self.assertFalse(
            schema["properties"]["approvals"]["properties"][
                "automatic_retry_authorized"
            ]["const"]
        )
        self.assertEqual(3, len(schema["allOf"]))
        self.assertEqual(
            "APPROVED",
            schema["allOf"][0]["if"]["properties"]["status"]["const"],
        )
        self.assertIn(
            "run_bound_preflight_receipt_sha256",
            schema["allOf"][0]["then"]["properties"]["approvals"]["required"],
        )
        approved_authority = schema["allOf"][0]["then"]["properties"][
            "authority"
        ]["properties"]
        for field in (
            "actual_identity_verified",
            "actual_runner_identity_verified",
            "approval_evidence_verified",
            "actual_receipt_issued",
            "decision_effective",
            "execution_authorized",
        ):
            with self.subTest(approved_authority_field=field):
                self.assertTrue(approved_authority[field]["const"])

    def test_readiness_assessment_is_deterministic_and_non_authorizing(self) -> None:
        first = assess_development_operational_authorization_readiness(REPO_ROOT)
        second = assess_development_operational_authorization_readiness(REPO_ROOT)
        self.assertEqual(first, second)
        self.assertEqual(
            OperationalAuthorizationReadinessStatus.DECISION_REQUIRED,
            first.status,
        )
        self.assertEqual(10, len(first.unresolved_decisions))
        self.assertEqual(
            (
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ),
            first.operational_blockers,
        )
        self.assertFalse(first.approved_decision_present)
        self.assertFalse(first.task_level_authorization_recorded)
        self.assertFalse(first.actual_run_bound_receipt_issued)
        self.assertFalse(first.execution_authorized)
        self.assertFalse(first.retention_authorized)
        self.assertFalse(first.execution_ready)
        self.assertNotIn("subject_id", first.as_mapping())
        self.assertNotIn("output_root", first.as_mapping())

    def test_all_dataset_splits_remain_unconsumed(self) -> None:
        _, split_manifest = load_b0_records(REPO_ROOT)
        partitions = dict(split_manifest.partitions)
        self.assertEqual(
            {
                SplitRole.DEVELOPMENT: False,
                SplitRole.CALIBRATION: False,
                SplitRole.PRIMARY: False,
                SplitRole.REPLICATION: False,
            },
            {role: partition.consumed for role, partition in partitions.items()},
        )
        readiness = assess_development_operational_authorization_readiness(
            REPO_ROOT
        )
        self.assertFalse(readiness.development_split_consumed)
        self.assertFalse(readiness.reserved_splits_consumed)

    def test_module_exposes_no_identity_persistence_or_execution_path(self) -> None:
        source = (
            REPO_ROOT / "src/neural_observatory/operational_authorization.py"
        ).read_text(encoding="utf-8")
        for forbidden in (
            "subprocess",
            "persist_",
            "write_",
            "execute_",
            "generate_development_surface",
            "run_development_multi_seed_runner",
            "validate_prospective_operational_authorization_decision",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)
        self.assertFalse(self.value["decision_surface"]["approved_decision_present"])
        self.assertFalse(self.value["current_gate"]["execution_ready"])


if __name__ == "__main__":
    unittest.main()
