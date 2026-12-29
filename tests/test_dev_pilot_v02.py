from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from io import StringIO
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
PROVIDER_REPO = REPO_ROOT.parent / "neural-geometry"
LOCAL_DATA_ROOT = REPO_ROOT.parent / "neural-observatory-data" / "public-candidates"
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.cli import main as cli_main
from neural_observatory.datasets import (
    FALCON_M1_SUBJECT_COUNT_RECONCILIATION,
    load_bci_dataset_manifest,
)
from neural_observatory.dev_pilot_v02 import (
    DEV_PILOT_V02_BOUNDARY,
    V02_DEFAULT_STEPS,
    DevelopmentPilotV02Error,
    evaluate_decoder_loss_v02,
    generate_development_surface_v02,
    measure_artifact_baselines_v02,
    run_development_pilot_v02,
    temporal_partition_v02,
)
from neural_observatory.execution import ExecutionAuthorizationError
from neural_observatory.mc_maze_small import (
    McMazeSmallFirewallError,
    MissingNwbDependencyError,
    assert_allowed_mc_maze_small_asset,
    inspect_mc_maze_small_nwb_schema,
    probe_mc_maze_small_readiness,
)
from neural_observatory.metrics import canonical_json_sha256
from neural_observatory.protocols import SplitRole


class RepairedV02MathAndControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.surface = generate_development_surface_v02(
            REPO_ROOT, seed=1101, steps=V02_DEFAULT_STEPS
        )
        cls.partition = temporal_partition_v02(V02_DEFAULT_STEPS)

    def test_zero_duplicate_artifacts_and_exact_integer_channel_drops(self) -> None:
        artifacts = self.surface.degradations
        self.assertEqual(19, len(artifacts))
        self.assertEqual("undegraded_reference", artifacts[0].kind)
        self.assertEqual(0.0, artifacts[0].level)

        # Every artifact must have distinct observation bytes (no zero-degradation clones).
        obs_hashes = [canonical_json_sha256(a.observations) for a in artifacts]
        self.assertEqual(19, len(set(obs_hashes)))

        # Channel loss retains exactly 5, 4, 3, 2 channels (never drops to 1).
        ch_loss = [a for a in artifacts if a.kind == "channel_loss"]
        self.assertEqual(4, len(ch_loss))
        self.assertEqual(
            [5, 4, 3, 2],
            [len(a.operator.channel_ids) for a in ch_loss],
        )
        self.assertEqual(
            [1, 2, 3, 4],
            [len(a.operator.blind_set_basis) for a in ch_loss],
        )

    def test_forcing_spans_multiple_cycles_with_balanced_train_val_test_sign(
        self,
    ) -> None:
        controls = self.surface.oracle.latent_system.controls
        p = self.partition
        for block_name, start, end in (
            ("train", p.train_start, p.train_end),
            ("val", p.val_start, p.val_end),
            ("test", p.test_start, p.test_end),
        ):
            block = controls[start:end]
            for dim in (0, 1):
                vals = [row[dim] for row in block]
                mean_val = math.fsum(vals) / len(vals)
                with self.subTest(block=block_name, dim=dim):
                    # Both positive and negative signs well-represented; mean near 0.
                    self.assertGreater(max(vals), 0.7)
                    self.assertLess(min(vals), -0.7)
                    self.assertLess(abs(mean_val), 0.35)

    def test_random_projection_error_strictly_increases_under_channel_loss_and_abstains_at_1ch(
        self,
    ) -> None:
        ref_ids = self.surface.oracle.reference_operator.channel_ids
        p = self.partition
        ordered = [self.surface.degradations[0]] + [
            a for a in self.surface.degradations if a.kind == "channel_loss"
        ]
        rp_errors: list[float] = []
        for artifact in ordered:
            sliced = replace(
                artifact,
                observations=artifact.observations[p.train_start : p.train_end],
            )
            rec = measure_artifact_baselines_v02(
                source_seed=1101,
                artifact=sliced,
                reference_channel_ids=ref_ids,
            )
            rp = rec.by_id()["random_projection_reconstruction_error"]
            self.assertEqual("MEASURED", rp.status)
            assert rp.value is not None
            rp_errors.append(rp.value)

        # Strictly increasing across 6 -> 5 -> 4 -> 3 -> 2 retained channels!
        for left, right in zip(rp_errors, rp_errors[1:], strict=False):
            self.assertLess(left, right, f"expected strictly increasing RP error: {rp_errors}")

        # 1-channel artifact must abstain (never collapse to 0.0).
        one_ch = replace(
            self.surface.degradations[0],
            observations=tuple(
                (row[0],)
                for row in self.surface.degradations[0].observations[
                    p.train_start : p.train_end
                ]
            ),
            operator=replace(
                self.surface.degradations[0].operator,
                channel_ids=(ref_ids[0],),
            ),
        )
        one_rec = measure_artifact_baselines_v02(
            source_seed=1101,
            artifact=one_ch,
            reference_channel_ids=ref_ids,
        )
        one_rp = one_rec.by_id()["random_projection_reconstruction_error"]
        self.assertEqual("ABSTAIN_INSUFFICIENT_CHANNELS", one_rp.status)
        self.assertIsNone(one_rp.value)

    def test_snr_is_observation_only_and_decreases_with_additive_noise(self) -> None:
        ref_ids = self.surface.oracle.reference_operator.channel_ids
        p = self.partition
        base = replace(
            self.surface.degradations[0],
            observations=self.surface.degradations[0].observations[
                p.train_start : p.train_end
            ],
        )
        # Mutating oracle noise metadata must have ZERO effect on v0.2 SNR!
        oracle_mutated = replace(
            base,
            operator=replace(base.operator, noise_standard_deviation=999.0),
        )
        rec_base = measure_artifact_baselines_v02(
            source_seed=1101, artifact=base, reference_channel_ids=ref_ids
        )
        rec_mut = measure_artifact_baselines_v02(
            source_seed=1101,
            artifact=oracle_mutated,
            reference_channel_ids=ref_ids,
        )
        self.assertEqual(
            rec_base.by_id()["signal_to_noise_ratio"].value,
            rec_mut.by_id()["signal_to_noise_ratio"].value,
        )
        # Noiseless SNR should be < 1.0 (not oracle-pinned to exact 1.0).
        base_snr = rec_base.by_id()["signal_to_noise_ratio"].value
        assert base_snr is not None
        self.assertGreater(base_snr, 0.8)
        self.assertLess(base_snr, 1.0)

        # Additive noise ladder: SNR strictly decreases as noise increases.
        noisy = [
            a for a in self.surface.degradations if a.kind == "additive_noise"
        ]
        snrs = [base_snr]
        for artifact in noisy:
            sliced = replace(
                artifact,
                observations=artifact.observations[p.train_start : p.train_end],
            )
            val = measure_artifact_baselines_v02(
                source_seed=1101, artifact=sliced, reference_channel_ids=ref_ids
            ).by_id()["signal_to_noise_ratio"].value
            assert val is not None
            snrs.append(val)
        for left, right in zip(snrs, snrs[1:], strict=False):
            self.assertGreater(left, right, f"expected strictly decreasing SNR: {snrs}")

    def test_target_shift_control_is_strongly_positive_for_both_decoders(self) -> None:
        targets = self.surface.oracle.task_target.values
        undegraded = self.surface.undegraded_control
        artifact = next(
            a for a in self.surface.degradations if a.kind == "channel_loss"
        )
        for family in ("ridge_linear", "kalman_filter"):
            with self.subTest(family=family):
                ctrl = evaluate_decoder_loss_v02(
                    family,
                    artifact,
                    undegraded,
                    targets,
                    self.partition,
                    shift_artifact_targets=True,
                )
                assert ctrl.normalized_squared_error_loss is not None
                self.assertGreater(ctrl.normalized_squared_error_loss, 0.5)

    def test_reserved_splits_and_inside_repo_outputs_fail_closed(self) -> None:
        for role in (SplitRole.CALIBRATION, SplitRole.PRIMARY, SplitRole.REPLICATION):
            with self.subTest(role=role.value):
                with self.assertRaises(ExecutionAuthorizationError):
                    generate_development_surface_v02(
                        REPO_ROOT, seed=1101, role=role
                    )
        for seed in (2101, 3101, 4101):
            with self.subTest(seed=seed):
                with self.assertRaises(ExecutionAuthorizationError):
                    generate_development_surface_v02(REPO_ROOT, seed=seed)
        with self.assertRaises(DevelopmentPilotV02Error):
            run_development_pilot_v02(
                REPO_ROOT,
                output_dir=REPO_ROOT / "forbidden-v02-out",
                provider_repository=PROVIDER_REPO,
                seeds=(1101,),
            )


class CliDatasetAndMcMazeReadinessTests(unittest.TestCase):
    def test_cli_validate_checks_bci_dataset_manifest(self) -> None:
        stdout = StringIO()
        stderr = StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            rc = cli_main(["validate"], repo_root=REPO_ROOT)
        self.assertEqual(0, rc)
        self.assertEqual("", stderr.getvalue())
        self.assertIn("b0.d1 bci dataset manifest contract: valid", stdout.getvalue())

    def test_falcon_m1_subject_count_reconciliation_matches_manifest(self) -> None:
        manifest = load_bci_dataset_manifest(REPO_ROOT)
        self.assertEqual(1, FALCON_M1_SUBJECT_COUNT_RECONCILIATION["biological_subject_count"])
        self.assertEqual(3, FALCON_M1_SUBJECT_COUNT_RECONCILIATION["dandi_declared_subject_count"])
        self.assertEqual(
            3,
            len(FALCON_M1_SUBJECT_COUNT_RECONCILIATION["dandi_subject_split_namespaces"]),
        )
        falcon = next(d for d in manifest.datasets if d.dataset_id == "falcon-m1")
        self.assertEqual("DANDI:000941", falcon.source_identifier)

    def test_mc_maze_small_firewall_and_read_only_probe(self) -> None:
        manifest = load_bci_dataset_manifest(REPO_ROOT)
        mc_assets = [a for a in manifest.assets if a.dataset_id == "nlb-mc-maze-small"]
        test_asset = next(a for a in mc_assets if a.split_role == "reserved_test_no_analysis")
        dev_asset = next(a for a in mc_assets if a.split_role == "development_calibration")
        assert_allowed_mc_maze_small_asset(dev_asset)
        with self.assertRaises(McMazeSmallFirewallError):
            assert_allowed_mc_maze_small_asset(test_asset)

        report = probe_mc_maze_small_readiness(REPO_ROOT, data_root=LOCAL_DATA_ROOT)
        self.assertEqual("nlb-mc-maze-small", report.dataset_id)
        self.assertTrue(report.reserved_test_asset_blocked)
        self.assertEqual("NONE", report.scientific_claim_authority)
        if LOCAL_DATA_ROOT.is_dir():
            self.assertTrue(report.development_asset_present)
            self.assertTrue(report.hdf5_magic_verified)
            self.assertEqual(29_207_528, report.development_asset_size_bytes)
            if not report.runtime_dependencies["h5py"]:
                with self.assertRaises(MissingNwbDependencyError):
                    inspect_mc_maze_small_nwb_schema(
                        REPO_ROOT, data_root=LOCAL_DATA_ROOT
                    )

    @unittest.skipUnless(
        (PROVIDER_REPO / ".git").exists(),
        "requires sibling neural-geometry Git repository",
    )
    def test_cli_run_dev_pilot_v02_smoke_two_seeds(self) -> None:
        with tempfile.TemporaryDirectory(prefix="neural-observatory-v02-smoke-") as tmp:
            out_dir = Path(tmp)
            stdout = StringIO()
            stderr = StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                rc = cli_main(
                    [
                        "run-dev-pilot-v02",
                        "--output-dir",
                        str(out_dir),
                        "--provider-repository",
                        str(PROVIDER_REPO),
                        "--seeds",
                        "1101",
                        "1102",
                    ],
                    repo_root=REPO_ROOT,
                )
            self.assertEqual(0, rc, stderr.getvalue())
            summary = json.loads(stdout.getvalue())
            self.assertEqual(DEV_PILOT_V02_BOUNDARY, summary["boundary"])
            self.assertEqual("NONE", summary["scientific_claim_authority"])
            self.assertEqual(2, summary["seed_count"])
            self.assertEqual(76, summary["total_records"])
            self.assertTrue(
                summary["control_diagnostics"]["zero_duplicate_artifacts_verified"]
            )
            self.assertTrue(
                summary["control_diagnostics"]["target_shift_destructive_check_passed"]
            )
            readout_path = out_dir / "dev-pilot-v02-readout.json"
            self.assertTrue(readout_path.is_file())


if __name__ == "__main__":
    unittest.main()
