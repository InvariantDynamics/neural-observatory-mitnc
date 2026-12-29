from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.activation_transaction import (
    ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH,
    ACTIVATION_TRANSACTION_CONFORMANCE_SCHEMA_RELATIVE_PATH,
    ACTIVATION_TRANSACTION_CONFORMANCE_SCHEMA_URI,
    ACTIVATION_TRANSACTION_EVENT_SCHEMA_RELATIVE_PATH,
    ACTIVATION_TRANSACTION_EVENT_SCHEMA_URI,
    ACTIVATION_TRANSACTION_SCHEMA_RELATIVE_PATH,
    ACTIVATION_TRANSACTION_SCHEMA_URI,
    ActivationTransactionAuthorizationError,
    ActivationTransactionConformanceStatus,
    ActivationTransactionEventType,
    build_invented_activation_transaction,
    load_development_activation_transaction_contract,
    persist_invented_activation_transaction,
    record_invented_activation_transaction_event,
    run_development_activation_transaction_conformance,
    validate_development_activation_transaction_contract,
    validate_invented_activation_transaction,
    validate_invented_activation_transaction_event,
)
from neural_observatory.metrics import canonical_json_sha256
from neural_observatory.protocols import SplitRole, file_sha256, load_b0_records


def _refresh_content_sha256(value: dict) -> None:
    value.pop("content_sha256", None)
    value["content_sha256"] = canonical_json_sha256(value)


class DevelopmentActivationTransactionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = load_development_activation_transaction_contract(REPO_ROOT)
        cls.transaction = build_invented_activation_transaction(REPO_ROOT)

    def test_contract_is_frozen_bound_and_leaves_live_blockers_open(self) -> None:
        report = validate_development_activation_transaction_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            (
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ),
            self.contract.remaining_blockers,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)
        self.assertIn("INVENTED_", self.contract.execution_authority)

    def test_three_schemas_are_closed_and_have_exact_identity(self) -> None:
        expected = (
            (
                ACTIVATION_TRANSACTION_CONFORMANCE_SCHEMA_RELATIVE_PATH,
                ACTIVATION_TRANSACTION_CONFORMANCE_SCHEMA_URI,
            ),
            (
                ACTIVATION_TRANSACTION_SCHEMA_RELATIVE_PATH,
                ACTIVATION_TRANSACTION_SCHEMA_URI,
            ),
            (
                ACTIVATION_TRANSACTION_EVENT_SCHEMA_RELATIVE_PATH,
                ACTIVATION_TRANSACTION_EVENT_SCHEMA_URI,
            ),
        )
        for path, schema_uri in expected:
            with self.subTest(path=path):
                schema = json.loads((REPO_ROOT / path).read_text(encoding="utf-8"))
                self.assertEqual(schema_uri, schema["$id"])
                self.assertEqual("object", schema["type"])
                self.assertFalse(schema["additionalProperties"])

    def test_contract_mutations_and_bad_bindings_fail_closed(self) -> None:
        widened = deepcopy(self.value)
        widened["activation_effect"]["execution_ready"] = True
        report = validate_development_activation_transaction_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_TRANSACTION_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["transaction_schema"] = []
        report = validate_development_activation_transaction_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_TRANSACTION_BINDING_INVALID", report.codes)

    def test_transaction_is_deterministic_bound_and_non_authorizing(self) -> None:
        second = build_invented_activation_transaction(REPO_ROOT)
        self.assertEqual(self.transaction, second)
        report = validate_invented_activation_transaction(
            self.transaction,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual("PREPARED", self.transaction["transaction_policy"]["initial_state"])
        self.assertTrue(self.transaction["transaction_policy"]["failure_path_only"])
        self.assertFalse(any(self.transaction["authority"].values()))

    def test_transaction_tamper_and_actual_authority_fail_closed(self) -> None:
        tampered = deepcopy(self.transaction)
        tampered["run_id"] = "substituted-run"
        _refresh_content_sha256(tampered)
        report = validate_invented_activation_transaction(
            tampered,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_TRANSACTION_FIXTURE_MISMATCH", report.codes)

        authorized = deepcopy(self.transaction)
        authorized["authority"]["execution_authorized"] = True
        _refresh_content_sha256(authorized)
        report = validate_invented_activation_transaction(
            authorized,
            repo_root=REPO_ROOT,
        )
        self.assertIn("ACTIVATION_TRANSACTION_FIXTURE_MISMATCH", report.codes)

    def test_external_transaction_write_is_mode_limited_and_no_clobber(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            receipt = persist_invented_activation_transaction(
                self.transaction,
                store,
                repo_root=REPO_ROOT,
            )
            destination = Path(receipt.destination)
            self.assertEqual(0o600, destination.stat().st_mode & 0o777)
            self.assertTrue(receipt.atomic_no_clobber_publish)
            self.assertTrue(receipt.post_publish_verified)
            self.assertFalse(receipt.actual_execution_started)
            with self.assertRaises(ActivationTransactionAuthorizationError):
                persist_invented_activation_transaction(
                    self.transaction,
                    store,
                    repo_root=REPO_ROOT,
                )

        with self.assertRaises(ActivationTransactionAuthorizationError):
            persist_invented_activation_transaction(
                self.transaction,
                REPO_ROOT,
                repo_root=REPO_ROOT,
            )

    def test_event_order_actor_and_time_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            persist_invented_activation_transaction(
                self.transaction,
                store,
                repo_root=REPO_ROOT,
            )
            with self.assertRaises(ActivationTransactionAuthorizationError):
                record_invented_activation_transaction_event(
                    store,
                    repo_root=REPO_ROOT,
                    event_type=ActivationTransactionEventType.FAILURE_RECORDED,
                    actor_id=self.contract.actor_id,
                    observed_at_utc=self.contract.failure_at_utc,
                )
            with self.assertRaises(ActivationTransactionAuthorizationError):
                record_invented_activation_transaction_event(
                    store,
                    repo_root=REPO_ROOT,
                    event_type=ActivationTransactionEventType.START_RECORDED,
                    actor_id="substituted-actor",
                    observed_at_utc=self.contract.start_at_utc,
                )
            with self.assertRaises(ActivationTransactionAuthorizationError):
                record_invented_activation_transaction_event(
                    store,
                    repo_root=REPO_ROOT,
                    event_type=ActivationTransactionEventType.START_RECORDED,
                    actor_id=self.contract.actor_id,
                    observed_at_utc="2000-01-01T00:03:01Z",
                )
            with self.assertRaises(ActivationTransactionAuthorizationError):
                record_invented_activation_transaction_event(
                    store,
                    repo_root=REPO_ROOT,
                    event_type="EXECUTION_COMPLETED",  # type: ignore[arg-type]
                    actor_id=self.contract.actor_id,
                    observed_at_utc=self.contract.start_at_utc,
                )

    def test_start_claim_is_atomic_under_concurrency(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            persist_invented_activation_transaction(
                self.transaction,
                store,
                repo_root=REPO_ROOT,
            )

            def attempt(_: int) -> bool:
                try:
                    record_invented_activation_transaction_event(
                        store,
                        repo_root=REPO_ROOT,
                        event_type=ActivationTransactionEventType.START_RECORDED,
                        actor_id=self.contract.actor_id,
                        observed_at_utc=self.contract.start_at_utc,
                    )
                except ActivationTransactionAuthorizationError:
                    return False
                return True

            with ThreadPoolExecutor(max_workers=8) as executor:
                outcomes = list(executor.map(attempt, range(8)))
            self.assertEqual(1, sum(outcomes))

    def test_tampered_predecessor_blocks_failure_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            persist_invented_activation_transaction(
                self.transaction,
                store,
                repo_root=REPO_ROOT,
            )
            receipt = record_invented_activation_transaction_event(
                store,
                repo_root=REPO_ROOT,
                event_type=ActivationTransactionEventType.START_RECORDED,
                actor_id=self.contract.actor_id,
                observed_at_utc=self.contract.start_at_utc,
            )
            start_path = Path(receipt.destination)
            start = json.loads(start_path.read_text(encoding="utf-8"))
            start["effect"]["execution_authorized"] = True
            _refresh_content_sha256(start)
            start_path.write_text(json.dumps(start), encoding="utf-8")
            start_path.chmod(0o600)
            with self.assertRaises(ActivationTransactionAuthorizationError):
                record_invented_activation_transaction_event(
                    store,
                    repo_root=REPO_ROOT,
                    event_type=ActivationTransactionEventType.FAILURE_RECORDED,
                    actor_id=self.contract.actor_id,
                    observed_at_utc=self.contract.failure_at_utc,
                )

    def test_crash_cleanup_removes_temporary_and_unverified_publish(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            with patch(
                "neural_observatory.activation_transaction.os.fsync",
                side_effect=OSError("invented pre-link crash"),
            ):
                with self.assertRaises(ActivationTransactionAuthorizationError):
                    persist_invented_activation_transaction(
                        self.transaction,
                        store,
                        repo_root=REPO_ROOT,
                    )
            self.assertEqual((), tuple(store.iterdir()))

        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            with patch(
                "neural_observatory.activation_transaction.os.fsync",
                side_effect=(None, OSError("invented post-link crash")),
            ):
                with self.assertRaises(ActivationTransactionAuthorizationError):
                    persist_invented_activation_transaction(
                        self.transaction,
                        store,
                        repo_root=REPO_ROOT,
                    )
            self.assertEqual((), tuple(store.iterdir()))

    def test_failure_flow_records_no_actual_execution_or_result(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            result = run_development_activation_transaction_conformance(
                REPO_ROOT,
                store,
            )
            start = json.loads(
                (store / self.contract.start_event_filename).read_text(
                    encoding="utf-8"
                )
            )
            failure = json.loads(
                (store / self.contract.failure_event_filename).read_text(
                    encoding="utf-8"
                )
            )
            disposition = json.loads(
                (store / self.contract.disposition_event_filename).read_text(
                    encoding="utf-8"
                )
            )
        self.assertEqual(
            ActivationTransactionConformanceStatus
            .INVENTED_FAILURE_PATH_CONFORMANT_NO_EXECUTION,
            result.status,
        )
        self.assertTrue(start["effect"]["receipt_conformance_consumption_recorded"])
        self.assertTrue(start["effect"]["decision_token_conformance_consumption_recorded"])
        self.assertTrue(start["effect"]["execution_start_recorded"])
        self.assertFalse(start["effect"]["actual_execution_started"])
        self.assertEqual("AUTHORITY_BLOCKED_BEFORE_EXECUTION", failure["effect"]["failure_code"])
        self.assertEqual("NO_RESULT_NOT_RETAINED", disposition["effect"]["retention_disposition"])
        self.assertFalse(result.actual_execution_started)
        self.assertFalse(result.actual_result_present)
        self.assertFalse(result.result_retained)
        self.assertEqual(
            file_sha256(REPO_ROOT / ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH),
            result.contract_sha256,
        )

    def test_split_state_and_source_execution_boundary_remain_closed(self) -> None:
        _, split = load_b0_records(REPO_ROOT)
        partitions = dict(split.partitions)
        for role in SplitRole:
            self.assertFalse(partitions[role].consumed, role)
        source = (
            REPO_ROOT / "src/neural_observatory/activation_transaction.py"
        ).read_text(encoding="utf-8")
        for forbidden in (
            "from .execution import",
            "generate_development_surface",
            "run_complete_development_pilot",
            "subprocess",
        ):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
