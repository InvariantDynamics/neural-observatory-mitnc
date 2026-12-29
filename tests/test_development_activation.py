from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.activation import (
    ACTIVATION_CONFORMANCE_RELATIVE_PATH,
    ACTIVATION_CONFORMANCE_SCHEMA_URI,
    ACTIVATION_DECISION_SCHEMA_RELATIVE_PATH,
    ACTIVATION_DECISION_SCHEMA_URI,
    ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH,
    ACTIVATION_REQUEST_SCHEMA_URI,
    ActivationConformanceStatus,
    build_invented_development_activation_decision,
    build_invented_development_activation_request,
    load_development_activation_conformance_contract,
    run_development_activation_receipt_conformance,
    validate_development_activation_conformance_contract,
    validate_development_activation_decision,
    validate_development_activation_request,
)
from neural_observatory.metrics import canonical_json_sha256
from neural_observatory.protocols import SplitRole, load_b0_records


def _refresh_content_sha256(value: dict) -> None:
    value.pop("content_sha256", None)
    value["content_sha256"] = canonical_json_sha256(value)


class DevelopmentActivationConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / ACTIVATION_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = load_development_activation_conformance_contract(
            REPO_ROOT
        )
        cls.request = build_invented_development_activation_request(REPO_ROOT)
        cls.decision = build_invented_development_activation_decision(
            REPO_ROOT,
            cls.request,
        )

    def test_contract_is_exact_bound_and_leaves_three_blockers(self) -> None:
        report = validate_development_activation_conformance_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual("b0-18-invented-run", self.contract.run_id)
        self.assertEqual(tuple(range(1101, 1113)), self.contract.development_seeds)
        self.assertEqual(96, self.contract.surface_steps)
        self.assertEqual(528, self.contract.nominal_record_count)
        self.assertEqual(72, self.contract.nominal_fold_count)
        self.assertEqual(
            (
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ),
            self.contract.remaining_blockers,
        )
        self.assertEqual(
            "INVENTED_ACTIVATION_REQUEST_AND_DECISION_RECEIPT_"
            "CONFORMANCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

    def test_all_three_schemas_are_closed_and_policy_is_frozen(self) -> None:
        contract_schema = json.loads(
            (
                REPO_ROOT
                / "protocols/schemas/"
                "development-pilot-activation-receipt-conformance-v0.1."
                "schema.json"
            ).read_text(encoding="utf-8")
        )
        request_schema = json.loads(
            (REPO_ROOT / ACTIVATION_REQUEST_SCHEMA_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        decision_schema = json.loads(
            (REPO_ROOT / ACTIVATION_DECISION_SCHEMA_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(ACTIVATION_CONFORMANCE_SCHEMA_URI, contract_schema["$id"])
        self.assertEqual(ACTIVATION_REQUEST_SCHEMA_URI, request_schema["$id"])
        self.assertEqual(ACTIVATION_DECISION_SCHEMA_URI, decision_schema["$id"])
        self.assertFalse(contract_schema["additionalProperties"])
        self.assertFalse(request_schema["additionalProperties"])
        self.assertFalse(decision_schema["additionalProperties"])
        for section in (
            "invented_fixture",
            "request_policy",
            "decision_policy",
            "execution_scope_policy",
            "retention_policy",
            "activation_effect",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section],
                    contract_schema["properties"][section]["const"],
                )

    def test_contract_mutations_binding_drift_and_authority_fail_closed(self) -> None:
        widened = deepcopy(self.value)
        widened["activation_effect"]["execution_ready"] = True
        report = validate_development_activation_conformance_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_CONTRACT_MISMATCH", report.codes)
        self.assertIn("ACTIVATION_CONTRACT_ACTIVATION_INVALID", report.codes)

        authorized = deepcopy(self.value)
        authorized["decision_policy"]["actual_decision_issuance_authorized"] = True
        report = validate_development_activation_conformance_contract(
            authorized,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_CONTRACT_POLICY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["runtime_preflight_contract"] = []
        report = validate_development_activation_conformance_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_CONTRACT_BINDING_INVALID", report.codes)

    def test_invented_request_is_deterministic_non_submittable_and_unverified(
        self,
    ) -> None:
        second = build_invented_development_activation_request(REPO_ROOT)
        self.assertEqual(self.request, second)
        report = validate_development_activation_request(
            self.request,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual("INVENTED_CONFORMANCE_FIXTURE", self.request["request_class"])
        self.assertFalse(self.request["request_submittable"])
        self.assertFalse(self.request["execution_authority_requested"])
        self.assertFalse(self.request["run_identity"]["source_tree_clean"])
        self.assertEqual("0" * 40, self.request["run_identity"]["repository_commit"])
        self.assertFalse(
            self.request["run_bound_preflight_binding"]["receipt_validated"]
        )
        self.assertFalse(self.request["provider_binding"]["exact_revision_verified"])
        self.assertFalse(self.request["retention_request"]["retention_requested"])
        self.assertFalse(self.request["claim_ceiling"]["scientific_claim_ready"])

    def test_invented_decision_cross_binds_request_without_grants(self) -> None:
        second = build_invented_development_activation_decision(
            REPO_ROOT,
            self.request,
        )
        self.assertEqual(self.decision, second)
        report = validate_development_activation_decision(
            self.decision,
            request=self.request,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        request_sha256 = canonical_json_sha256(self.request)
        self.assertEqual(
            request_sha256,
            self.decision["request_binding"]["request_sha256"],
        )
        self.assertEqual(
            request_sha256,
            self.decision["execution_grant"]["request_sha256"],
        )
        self.assertEqual(
            request_sha256,
            self.decision["retention_grant"]["request_sha256"],
        )
        self.assertFalse(self.decision["execution_grant"]["authorized"])
        self.assertFalse(self.decision["retention_grant"]["authorized"])
        self.assertFalse(self.decision["decision_persisted"])
        self.assertFalse(self.decision["decision_effective"])
        self.assertEqual(
            {
                "run_bound_preflight_receipt": "UNRESOLVED",
                "execution_authorization": "UNRESOLVED",
                "result_retention_authority": "UNRESOLVED",
            },
            self.decision["blocker_disposition"],
        )

    def test_actual_request_and_decision_classes_are_rejected(self) -> None:
        actual_request = deepcopy(self.request)
        actual_request["request_class"] = "DEVELOPMENT_PILOT_ACTIVATION_REQUEST"
        actual_request["fixture_id"] = None
        actual_request["request_status"] = "READY_FOR_AUTHORIZATION_REVIEW"
        actual_request["request_submittable"] = True
        actual_request["execution_authority_requested"] = True
        actual_request["run_identity"]["source_tree_clean"] = True
        actual_request["run_bound_preflight_binding"][
            "receipt_status"
        ] = "RUN_BOUND_PREFLIGHT_PASS"
        for field in (
            "receipt_validated",
            "run_id_matches",
            "source_revision_matches",
            "output_root_matches",
        ):
            actual_request["run_bound_preflight_binding"][field] = True
        actual_request["retention_request"]["retention_requested"] = True
        actual_request["provider_binding"]["exact_revision_verified"] = True
        _refresh_content_sha256(actual_request)
        report = validate_development_activation_request(actual_request)
        self.assertIn("ACTIVATION_REQUEST_ACTUAL_CLASS_NOT_AUTHORIZED", report.codes)

        actual_decision = deepcopy(self.decision)
        actual_decision["decision_class"] = "DEVELOPMENT_PILOT_ACTIVATION_DECISION"
        actual_decision["fixture_id"] = None
        actual_decision["decision_status"] = "APPROVED"
        _refresh_content_sha256(actual_decision)
        report = validate_development_activation_decision(
            actual_decision,
            request=self.request,
        )
        self.assertIn("ACTIVATION_DECISION_ACTUAL_CLASS_NOT_AUTHORIZED", report.codes)
        self.assertIn("ACTIVATION_DECISION_AUTHORITY_INVALID", report.codes)

    def test_digest_run_and_output_cross_binding_mutations_fail(self) -> None:
        wrong_digest = deepcopy(self.decision)
        wrong_digest["request_binding"]["request_sha256"] = "0" * 64
        _refresh_content_sha256(wrong_digest)
        report = validate_development_activation_decision(
            wrong_digest,
            request=self.request,
        )
        self.assertIn("ACTIVATION_DECISION_CROSS_BINDING_INVALID", report.codes)

        wrong_root = deepcopy(self.decision)
        wrong_root["retention_grant"]["output_root"] = "/different-root"
        _refresh_content_sha256(wrong_root)
        report = validate_development_activation_decision(
            wrong_root,
            request=self.request,
        )
        self.assertIn("ACTIVATION_DECISION_CROSS_BINDING_INVALID", report.codes)

        claim = deepcopy(self.request)
        claim["claim_ceiling"]["scientific_claim_ready"] = True
        _refresh_content_sha256(claim)
        report = validate_development_activation_request(claim)
        self.assertIn("ACTIVATION_REQUEST_AUTHORITY_INVALID", report.codes)

    def test_aggregate_result_exposes_only_digests_and_no_authority(self) -> None:
        first = run_development_activation_receipt_conformance(REPO_ROOT)
        second = run_development_activation_receipt_conformance(REPO_ROOT)
        self.assertEqual(first, second)
        self.assertEqual(
            ActivationConformanceStatus
            .INVENTED_REQUEST_AND_DECISION_CONFORMANT_NO_AUTHORITY,
            first.status,
        )
        value = first.as_mapping()
        self.assertFalse(value["request_submittable"])
        self.assertFalse(value["decision_issued"])
        self.assertFalse(value["execution_authorized"])
        self.assertFalse(value["retention_authorized"])
        self.assertFalse(value["request_or_decision_persisted"])
        self.assertFalse(value["invented_request_embedded"])
        self.assertFalse(value["invented_decision_embedded"])
        self.assertFalse(value["execution_ready"])
        self.assertEqual(list(self.contract.remaining_blockers), value["remaining_blockers"])
        forbidden = {
            "request",
            "decision",
            "raw_observations",
            "latent_states",
            "features",
            "predictions",
            "model_parameters",
        }
        self.assertTrue(forbidden.isdisjoint(value))

    def test_no_split_was_consumed_and_source_exposes_no_writer_or_runner(
        self,
    ) -> None:
        _, split = load_b0_records(REPO_ROOT)
        for role in SplitRole:
            with self.subTest(role=role.value):
                self.assertFalse(dict(split.partitions)[role].consumed)
        source = (REPO_ROOT / "src/neural_observatory/activation.py").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("def issue_", source)
        self.assertNotIn("def approve_", source)
        self.assertNotIn("def run_complete_development_pilot", source)
        self.assertNotIn("write_invented_development_result_fixture", source)
        self.assertNotIn("generate_development_surface", source)


if __name__ == "__main__":
    unittest.main()
