from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
PROVIDER_REPO = REPO_ROOT.parent / "neural-geometry"
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.bundle as bundle_module
from neural_observatory.baselines import BaselineStatus
from neural_observatory.bundle import (
    BUNDLE_RELATIVE_PATH,
    BUNDLE_SCHEMA_URI,
    BundleAuthorizationError,
    BundleStatus,
    compose_development_measurement_bundle,
    load_development_measurement_bundle_contract,
    run_development_measurement_bundle_sentinel,
    validate_development_measurement_bundle_contract,
)
from neural_observatory.harness import run_development_harness_sentinel
from neural_observatory.metrics import (
    ADAPTER_RELATIVE_PATH,
    AdapterStatus,
    AdaptedDiagnostic,
    DiagnosticStatus,
    MetricAdapterResult,
    load_metric_adapter_contract,
)
from neural_observatory.protocols import file_sha256
from neural_observatory.provider_bridge import (
    BRIDGE_RELATIVE_PATH,
    ProviderBridgeResult,
    ProviderBridgeStatus,
)
from neural_observatory.synthetic import generate_development_surface


def _provider_fixture(surface, harness_result) -> ProviderBridgeResult:
    adapter = load_metric_adapter_contract(REPO_ROOT)
    values = {
        "projection_shadow_fidelity": 0.75,
        "local_geodesic_distortion": 0.25,
    }
    diagnostics = tuple(
        AdaptedDiagnostic(
            bci_metric_id=mapping.bci_metric_id,
            status=mapping.status,
            provider_metric_id=mapping.provider_metric_id,
            value=values.get(mapping.bci_metric_id),
            direction=mapping.direction,
            unit=mapping.unit,
            reason=(
                "NO_CANONICAL_PROVIDER_MAPPING"
                if mapping.provider_metric_id is None
                else None
            ),
        )
        for mapping in adapter.mappings
    )
    adapted = MetricAdapterResult(
        schema_version="b0.metric_adapter_result.v0.1",
        adapter_id=adapter.adapter_id,
        adapter_contract_sha256=file_sha256(REPO_ROOT / ADAPTER_RELATIVE_PATH),
        status=AdapterStatus.PARTIAL_WITH_REQUIRED_ABSTENTION,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        observer_artifact_id=harness_result.observer_artifact_id,
        formal_report_sha256="1" * 64,
        expected_provider=adapter.provider,
        observed_provider=adapter.provider,
        provider_conformant=True,
        diagnostics=diagnostics,
        issues=("DISTINGUISHABILITY_COLLAPSE_RATE_UNMAPPED",),
        raw_payloads_embedded=False,
        evidence_class=adapter.evidence_class,
        scientific_claim_authority=adapter.scientific_claim_authority,
    )
    return ProviderBridgeResult(
        schema_version="b0.development_provider_bridge_result.v0.1",
        contract_id="b0-development-provider-bridge-v0.1",
        contract_sha256=file_sha256(REPO_ROOT / BRIDGE_RELATIVE_PATH),
        status=ProviderBridgeStatus.MEASURED_PROVIDER_BRIDGE_CONFORMANCE,
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        observer_artifact_id=harness_result.observer_artifact_id,
        observer_artifact_sha256=harness_result.observer_artifact_sha256,
        training_block_payload_sha256=(
            harness_result.training_block_baselines.block_payload_sha256
        ),
        pair_count=1128,
        local_radius=0.5,
        provider_identity=adapter.provider,
        provider_verified=True,
        formal_report_sha256="1" * 64,
        provider_validation_sha256="2" * 64,
        adapted_result=adapted,
        issues=("DISTINGUISHABILITY_COLLAPSE_RATE_REMAINS_B0.4_ONLY",),
        raw_observations_embedded=False,
        latent_states_embedded=False,
        calculation_inputs_embedded=False,
        formal_report_embedded=False,
        evidence_class="E1_PROVIDER_BRIDGE_IMPLEMENTATION_BEHAVIOR_ONLY",
        scientific_claim_authority="NONE",
    )


class DevelopmentMeasurementBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / BUNDLE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_measurement_bundle_contract(REPO_ROOT)
        cls.surface = generate_development_surface(
            REPO_ROOT, seed=1101, steps=96
        )
        cls.harness = run_development_harness_sentinel(
            REPO_ROOT, surface=cls.surface
        )
        cls.provider = _provider_fixture(cls.surface, cls.harness)

    def test_frozen_contract_is_valid_bound_and_narrow(self) -> None:
        report = validate_development_measurement_bundle_contract(
            self.value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(1101, self.contract.seed)
        self.assertEqual(96, self.contract.surface_steps)
        self.assertEqual(("ridge_linear", "kalman_filter"), self.contract.decoder_families)
        self.assertEqual(2, self.contract.record_count)
        self.assertEqual(6, len(self.contract.feature_definitions))
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

        mutated = deepcopy(self.value)
        mutated["authority"]["denied_operations"].remove(
            "fit_incremental_prediction_meta_model"
        )
        report = validate_development_measurement_bundle_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("BUNDLE_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["provider_bridge_contract"] = []
        report = validate_development_measurement_bundle_contract(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("BUNDLE_BINDING_INVALID", report.codes)

    def test_schema_freezes_every_bundle_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols"
                / "schemas"
                / "development-measurement-bundle-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(BUNDLE_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "sentinel_scope",
            "join_contract",
            "feature_contract",
            "outcome_and_controls",
            "composition_policy",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.value[section], schema["properties"][section]["const"]
                )

    def test_composition_is_deterministic_complete_and_aggregate_only(self) -> None:
        first = compose_development_measurement_bundle(
            REPO_ROOT,
            surface=self.surface,
            harness_result=self.harness,
            provider_bridge_result=self.provider,
        )
        repeated = compose_development_measurement_bundle(
            REPO_ROOT,
            surface=self.surface,
            harness_result=self.harness,
            provider_bridge_result=self.provider,
        )
        self.assertEqual(first, repeated)
        self.assertEqual(
            BundleStatus.COMPOSED_BUNDLE_CONFORMANCE_SENTINEL,
            first.status,
        )
        self.assertEqual(2, len(first.records))
        self.assertEqual(
            ("ridge_linear", "kalman_filter"),
            tuple(record.decoder_family for record in first.records),
        )
        self.assertEqual(2, len({record.join_key for record in first.records}))
        for record in first.records:
            self.assertEqual(self.contract.feature_order, tuple(
                feature.feature_id for feature in record.features
            ))
            self.assertEqual(6, len(record.features))
            for feature in record.features:
                self.assertTrue(math.isfinite(feature.value))
            for measure in (
                record.outcome,
                record.target_shift_control,
                record.randomized_observer_control,
            ):
                self.assertTrue(math.isfinite(measure.value))

        mapping = first.as_mapping()
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        for key in (
            "raw_observations_embedded",
            "latent_states_embedded",
            "task_targets_embedded",
            "predictions_embedded",
            "model_parameters_embedded",
            "formal_report_embedded",
        ):
            self.assertFalse(mapping[key])
        serialized = json.dumps(mapping, sort_keys=True)
        for forbidden in (
            '"observations"',
            '"states"',
            '"task_targets"',
            '"predictions"',
            '"weights"',
            '"calculation_inputs"',
            '"formal_report"',
        ):
            self.assertNotIn(forbidden, serialized)

    def test_lineage_status_metadata_and_duplicate_failures_abstain_atomically(self) -> None:
        provider_lineage = replace(
            self.provider,
            observer_artifact_sha256="0" * 64,
        )
        duplicate_harness = replace(
            self.harness,
            decoder_losses=(
                self.harness.decoder_losses[0],
                self.harness.decoder_losses[0],
            ),
        )
        adapted = self.provider.adapted_result
        assert adapted is not None
        diagnostics = list(adapted.diagnostics)
        index = next(
            position
            for position, item in enumerate(diagnostics)
            if item.bci_metric_id == "projection_shadow_fidelity"
        )
        diagnostics[index] = replace(diagnostics[index], unit="wrong_unit")
        provider_metadata = replace(
            self.provider,
            adapted_result=replace(adapted, diagnostics=tuple(diagnostics)),
        )
        baseline = self.harness.training_block_baselines
        measurements = list(baseline.measurements)
        measurements[0] = replace(
            measurements[0],
            status=BaselineStatus.ABSTAIN_ZERO_ENERGY,
            value=None,
            reason="test abstention",
        )
        baseline_abstention = replace(
            self.harness,
            training_block_baselines=replace(
                baseline, measurements=tuple(measurements)
            ),
        )
        collapse_binding = replace(
            self.harness,
            distinguishability=replace(
                self.harness.distinguishability,
                metric_contract_sha256="0" * 64,
            ),
        )
        provider_verification = replace(
            self.provider,
            provider_verified=False,
        )
        cases = (
            ("lineage", self.harness, provider_lineage, "PROVIDER_LINEAGE_MISMATCH"),
            ("duplicate", duplicate_harness, self.provider, "DECODER_OUTCOME_DUPLICATE"),
            (
                "metadata",
                self.harness,
                provider_metadata,
                "FEATURE_projection_shadow_fidelity_METADATA_INVALID",
            ),
            (
                "abstention",
                baseline_abstention,
                self.provider,
                "FEATURE_signal_to_noise_ratio_STATUS_INVALID",
            ),
            (
                "collapse_binding",
                collapse_binding,
                self.provider,
                "COLLAPSE_CONTRACT_BINDING_MISMATCH",
            ),
            (
                "provider_verification",
                self.harness,
                provider_verification,
                "PROVIDER_VERIFICATION_INVALID",
            ),
        )
        for label, harness, provider, expected_issue in cases:
            with self.subTest(case=label):
                result = compose_development_measurement_bundle(
                    REPO_ROOT,
                    surface=self.surface,
                    harness_result=harness,
                    provider_bridge_result=provider,
                )
                self.assertEqual(BundleStatus.ABSTAIN_COMPONENT_INVALID, result.status)
                self.assertEqual((), result.records)
                self.assertIn(expected_issue, result.issues)

    def test_nonfinite_value_abstains_without_partial_records(self) -> None:
        decoder = self.harness.decoder_losses[0]
        invalid = replace(
            self.harness,
            decoder_losses=(
                replace(decoder, normalized_squared_error_loss=math.inf),
                self.harness.decoder_losses[1],
            ),
        )
        result = compose_development_measurement_bundle(
            REPO_ROOT,
            surface=self.surface,
            harness_result=invalid,
            provider_bridge_result=self.provider,
        )
        self.assertEqual(BundleStatus.ABSTAIN_COMPONENT_INVALID, result.status)
        self.assertEqual((), result.records)
        self.assertIn("HARNESS_CANONICAL_ENCODING_INVALID", result.issues)

    def test_wrong_provider_repository_abstains_and_wrong_scope_is_rejected(self) -> None:
        result = run_development_measurement_bundle_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=REPO_ROOT,
        )
        self.assertEqual(BundleStatus.ABSTAIN_COMPONENT_INVALID, result.status)
        self.assertEqual((), result.records)
        self.assertIn("PROVIDER_STATUS_INVALID", result.issues)

        wrong_seed = generate_development_surface(
            REPO_ROOT, seed=1102, steps=96
        )
        with self.assertRaisesRegex(BundleAuthorizationError, "exact development"):
            compose_development_measurement_bundle(
                REPO_ROOT,
                surface=wrong_seed,
                harness_result=self.harness,
                provider_bridge_result=self.provider,
            )
        self.assertFalse(hasattr(bundle_module, "run_complete_development_pilot"))
        self.assertFalse(
            hasattr(bundle_module, "fit_incremental_prediction_meta_model")
        )

    @unittest.skipUnless(
        (PROVIDER_REPO / ".git").exists(),
        "exact Neural Geometry sibling checkout is required",
    )
    def test_exact_provider_runner_composes_same_bounded_shape(self) -> None:
        result = run_development_measurement_bundle_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=PROVIDER_REPO,
        )
        self.assertEqual(
            BundleStatus.COMPOSED_BUNDLE_CONFORMANCE_SENTINEL,
            result.status,
        )
        self.assertEqual(2, len(result.records))
        self.assertEqual(6, len(result.records[0].features))


if __name__ == "__main__":
    unittest.main()
