from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.metrics import canonical_json_sha256
from neural_observatory.protocols import SplitRole, load_b0_records
from neural_observatory.run_bound_preflight import (
    RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH,
    RUN_BOUND_PREFLIGHT_CONFORMANCE_SCHEMA_RELATIVE_PATH,
    RUN_BOUND_PREFLIGHT_CONFORMANCE_SCHEMA_URI,
    RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_RELATIVE_PATH,
    RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_URI,
    RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH,
    RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI,
    InventedRunBoundPreflightLifecycle,
    ReceiptEvaluationStatus,
    RunBoundPreflightAuthorizationError,
    RunBoundPreflightConformanceStatus,
    build_invented_development_run_bound_preflight_receipt,
    evaluate_development_run_bound_preflight_receipt,
    load_development_run_bound_preflight_conformance_contract,
    run_development_run_bound_preflight_lifecycle_conformance,
    validate_development_run_bound_preflight_conformance_contract,
    validate_development_run_bound_preflight_lifecycle_event,
    validate_development_run_bound_preflight_receipt,
)


def _refresh_content_sha256(value: dict) -> None:
    value.pop("content_sha256", None)
    value["content_sha256"] = canonical_json_sha256(value)


class DevelopmentRunBoundPreflightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = (
            load_development_run_bound_preflight_conformance_contract(REPO_ROOT)
        )
        cls.receipt = build_invented_development_run_bound_preflight_receipt(
            REPO_ROOT
        )

    def test_contract_is_exact_bound_and_leaves_actual_blockers_open(self) -> None:
        report = validate_development_run_bound_preflight_conformance_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual("b0-19-invented-run", self.contract.run_id)
        self.assertEqual(300, self.contract.maximum_validity_seconds)
        self.assertEqual(
            (
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ),
            self.contract.remaining_blockers,
        )
        self.assertEqual(
            "INVENTED_RUN_BOUND_PREFLIGHT_RECEIPT_LIFECYCLE_CONFORMANCE_ONLY",
            self.contract.execution_authority,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

    def test_three_schemas_are_closed_and_contract_policy_is_frozen(self) -> None:
        contract_schema = json.loads(
            (
                REPO_ROOT / RUN_BOUND_PREFLIGHT_CONFORMANCE_SCHEMA_RELATIVE_PATH
            ).read_text(encoding="utf-8")
        )
        receipt_schema = json.loads(
            (REPO_ROOT / RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        event_schema = json.loads(
            (REPO_ROOT / RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            RUN_BOUND_PREFLIGHT_CONFORMANCE_SCHEMA_URI,
            contract_schema["$id"],
        )
        self.assertEqual(RUN_BOUND_PREFLIGHT_RECEIPT_SCHEMA_URI, receipt_schema["$id"])
        self.assertEqual(RUN_BOUND_PREFLIGHT_EVENT_SCHEMA_URI, event_schema["$id"])
        for schema in (contract_schema, receipt_schema, event_schema):
            self.assertEqual("object", schema["type"])
            self.assertFalse(schema["additionalProperties"])
        for section in (
            "invented_fixture",
            "issuance_policy",
            "freshness_policy",
            "lifecycle_policy",
            "binding_policy",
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

    def test_contract_mutations_bindings_and_authority_fail_closed(self) -> None:
        widened = deepcopy(self.value)
        widened["activation_effect"]["execution_ready"] = True
        report = validate_development_run_bound_preflight_conformance_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RUN_BOUND_CONTRACT_MISMATCH", report.codes)
        self.assertIn("RUN_BOUND_CONTRACT_ACTIVATION_INVALID", report.codes)

        authorized = deepcopy(self.value)
        authorized["issuance_policy"]["actual_receipt_issuance_authorized"] = True
        report = validate_development_run_bound_preflight_conformance_contract(
            authorized,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RUN_BOUND_CONTRACT_POLICY_INVALID", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["activation_request_schema"] = []
        report = validate_development_run_bound_preflight_conformance_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RUN_BOUND_CONTRACT_BINDING_INVALID", report.codes)

    def test_invented_receipt_is_deterministic_bound_and_non_effective(self) -> None:
        second = build_invented_development_run_bound_preflight_receipt(REPO_ROOT)
        self.assertEqual(self.receipt, second)
        report = validate_development_run_bound_preflight_receipt(
            self.receipt,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            "INVENTED_CONFORMANCE_FIXTURE",
            self.receipt["receipt_class"],
        )
        self.assertEqual("0" * 40, self.receipt["source_binding"]["repository_commit"])
        self.assertFalse(self.receipt["source_binding"]["source_tree_clean"])
        self.assertFalse(self.receipt["issuance"]["receipt_persisted"])
        self.assertTrue(self.receipt["run_binding"]["single_use"])
        self.assertFalse(self.receipt["run_binding"]["reserved_split_access"])
        self.assertFalse(any(self.receipt["authority"].values()))
        self.assertEqual("NONE", self.receipt["claim_ceiling"]["scientific_claim_authority"])

    def test_actual_class_digest_and_cross_binding_mutations_fail(self) -> None:
        actual = deepcopy(self.receipt)
        actual["receipt_class"] = "DEVELOPMENT_RUN_BOUND_PREFLIGHT_RECEIPT"
        actual["fixture_id"] = None
        actual["source_binding"]["source_tree_clean"] = True
        actual["issuance"]["receipt_persisted"] = True
        _refresh_content_sha256(actual)
        report = validate_development_run_bound_preflight_receipt(actual)
        self.assertIn("RUN_BOUND_RECEIPT_ACTUAL_CLASS_NOT_AUTHORIZED", report.codes)
        self.assertIn("RUN_BOUND_RECEIPT_AUTHORITY_INVALID", report.codes)

        wrong_run = deepcopy(self.receipt)
        wrong_run["run_binding"]["run_id"] = "substituted-run"
        _refresh_content_sha256(wrong_run)
        report = validate_development_run_bound_preflight_receipt(
            wrong_run,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RUN_BOUND_RECEIPT_BINDING_INVALID", report.codes)

        wrong_digest = deepcopy(self.receipt)
        wrong_digest["base_preflight_binding"]["receipt_sha256"] = "0" * 64
        _refresh_content_sha256(wrong_digest)
        report = validate_development_run_bound_preflight_receipt(
            wrong_digest,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RUN_BOUND_RECEIPT_BINDING_INVALID", report.codes)

        wrong_root = deepcopy(self.receipt)
        wrong_root["run_binding"]["output_root_inode"] = 1
        _refresh_content_sha256(wrong_root)
        report = validate_development_run_bound_preflight_receipt(
            wrong_root,
            repo_root=REPO_ROOT,
        )
        self.assertIn("RUN_BOUND_RECEIPT_BINDING_INVALID", report.codes)

    def test_freshness_boundaries_are_exact_and_fail_closed(self) -> None:
        self.assertEqual(
            ReceiptEvaluationStatus.NOT_YET_VALID,
            evaluate_development_run_bound_preflight_receipt(
                self.receipt,
                evaluated_at_utc=self.contract.before_validity_utc,
            ),
        )
        self.assertEqual(
            ReceiptEvaluationStatus.ISSUED,
            evaluate_development_run_bound_preflight_receipt(
                self.receipt,
                evaluated_at_utc=self.contract.valid_from_utc,
            ),
        )
        self.assertEqual(
            ReceiptEvaluationStatus.EXPIRED,
            evaluate_development_run_bound_preflight_receipt(
                self.receipt,
                evaluated_at_utc=self.contract.valid_until_utc,
            ),
        )
        with self.assertRaises(ValueError):
            evaluate_development_run_bound_preflight_receipt(
                self.receipt,
                evaluated_at_utc="2000-01-01T00:02:00+00:00",
            )

    def test_consumption_revocation_and_expiration_are_one_way(self) -> None:
        consumed = InventedRunBoundPreflightLifecycle(REPO_ROOT, self.receipt)
        with self.assertRaises(RunBoundPreflightAuthorizationError):
            consumed.consume_for_conformance(
                event_id="too-early",
                actor_id=self.contract.lifecycle_actor_id,
                observed_at_utc=self.contract.before_validity_utc,
            )
        with self.assertRaises(RunBoundPreflightAuthorizationError):
            consumed.consume_for_conformance(
                event_id="too-late",
                actor_id=self.contract.lifecycle_actor_id,
                observed_at_utc=self.contract.expired_evaluation_utc,
            )
        with self.assertRaises(RunBoundPreflightAuthorizationError):
            consumed.consume_for_conformance(
                event_id="wrong-actor",
                actor_id="substituted-actor",
                observed_at_utc=self.contract.fresh_evaluation_utc,
            )
        event = consumed.consume_for_conformance(
            event_id="test-consume",
            actor_id=self.contract.lifecycle_actor_id,
            observed_at_utc=self.contract.fresh_evaluation_utc,
        )
        self.assertEqual(ReceiptEvaluationStatus.CONSUMED, consumed.terminal_state)
        self.assertTrue(event["effect"]["receipt_token_consumed"])
        self.assertFalse(event["effect"]["dataset_split_consumed"])
        report = validate_development_run_bound_preflight_lifecycle_event(
            event,
            receipt=self.receipt,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        with self.assertRaises(RunBoundPreflightAuthorizationError):
            consumed.consume_for_conformance(
                event_id="duplicate",
                actor_id=self.contract.lifecycle_actor_id,
                observed_at_utc=self.contract.fresh_evaluation_utc,
            )

        revoked = InventedRunBoundPreflightLifecycle(REPO_ROOT, self.receipt)
        revocation = revoked.revoke_for_conformance(
            event_id="test-revoke",
            actor_id=self.contract.lifecycle_actor_id,
            observed_at_utc=self.contract.fresh_evaluation_utc,
        )
        self.assertEqual(ReceiptEvaluationStatus.REVOKED, revoked.terminal_state)
        self.assertFalse(revocation["effect"]["receipt_token_consumed"])

        expired = InventedRunBoundPreflightLifecycle(REPO_ROOT, self.receipt)
        expiration = expired.record_expiration_for_conformance(
            event_id="test-expire",
            actor_id=self.contract.lifecycle_actor_id,
            observed_at_utc=self.contract.expired_evaluation_utc,
        )
        self.assertEqual(ReceiptEvaluationStatus.EXPIRED, expired.terminal_state)
        self.assertFalse(expiration["atomic_claim_acquired"])

    def test_single_use_claim_is_atomic_under_concurrency(self) -> None:
        lifecycle = InventedRunBoundPreflightLifecycle(REPO_ROOT, self.receipt)

        def attempt(index: int) -> bool:
            try:
                lifecycle.consume_for_conformance(
                    event_id=f"concurrent-{index}",
                    actor_id=self.contract.lifecycle_actor_id,
                    observed_at_utc=self.contract.fresh_evaluation_utc,
                )
            except RunBoundPreflightAuthorizationError:
                return False
            return True

        with ThreadPoolExecutor(max_workers=8) as executor:
            outcomes = list(executor.map(attempt, range(8)))
        self.assertEqual(1, sum(outcomes))
        self.assertEqual(ReceiptEvaluationStatus.CONSUMED, lifecycle.terminal_state)

    def test_event_binding_and_authority_mutations_fail(self) -> None:
        lifecycle = InventedRunBoundPreflightLifecycle(REPO_ROOT, self.receipt)
        event = lifecycle.consume_for_conformance(
            event_id="event-mutation-source",
            actor_id=self.contract.lifecycle_actor_id,
            observed_at_utc=self.contract.fresh_evaluation_utc,
        )
        wrong_binding = deepcopy(event)
        wrong_binding["receipt_binding"]["run_id"] = "other-run"
        _refresh_content_sha256(wrong_binding)
        report = validate_development_run_bound_preflight_lifecycle_event(
            wrong_binding,
            receipt=self.receipt,
        )
        self.assertIn("RUN_BOUND_EVENT_BINDING_INVALID", report.codes)

        widened = deepcopy(event)
        widened["effect"]["execution_authorized"] = True
        _refresh_content_sha256(widened)
        report = validate_development_run_bound_preflight_lifecycle_event(
            widened,
            receipt=self.receipt,
        )
        self.assertIn("RUN_BOUND_EVENT_AUTHORITY_INVALID", report.codes)

    def test_aggregate_result_is_digest_only_and_non_authorizing(self) -> None:
        first = run_development_run_bound_preflight_lifecycle_conformance(
            REPO_ROOT
        )
        second = run_development_run_bound_preflight_lifecycle_conformance(
            REPO_ROOT
        )
        self.assertEqual(first, second)
        self.assertEqual(
            RunBoundPreflightConformanceStatus
            .INVENTED_LIFECYCLE_CONFORMANT_NO_ACTUAL_ISSUANCE,
            first.status,
        )
        value = first.as_mapping()
        self.assertEqual("NOT_YET_VALID", value["before_validity_state"])
        self.assertEqual("ISSUED", value["fresh_state"])
        self.assertEqual("EXPIRED", value["expired_state"])
        self.assertTrue(value["duplicate_consumption_rejected"])
        self.assertTrue(value["atomic_single_use_conformant"])
        for field in (
            "actual_receipt_issued",
            "receipt_or_event_persisted",
            "activation_request_authorized",
            "execution_authorized",
            "retention_authorized",
            "receipt_or_events_embedded",
            "development_split_consumed",
            "reserved_splits_consumed",
            "execution_ready",
        ):
            self.assertFalse(value[field], field)
        forbidden = {
            "receipt",
            "events",
            "raw_observations",
            "features",
            "predictions",
            "model_parameters",
        }
        self.assertTrue(forbidden.isdisjoint(value))

    def test_no_dataset_split_writer_or_pilot_executor_is_exposed(self) -> None:
        _, split = load_b0_records(REPO_ROOT)
        for role in SplitRole:
            with self.subTest(role=role.value):
                self.assertFalse(dict(split.partitions)[role].consumed)
        source = (
            REPO_ROOT / "src/neural_observatory/run_bound_preflight.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn("def issue_", source)
        self.assertNotIn("def write_", source)
        self.assertNotIn("def run_complete_development_pilot", source)
        self.assertNotIn("generate_development_surface", source)
        self.assertNotIn("write_invented_development_result_fixture", source)


if __name__ == "__main__":
    unittest.main()
