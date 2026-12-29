from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.datasets import (
    DATASET_MANIFEST_RELATIVE_PATH,
    DATASET_MANIFEST_SCHEMA_URI,
    EXPECTED_DATASET_IDS,
    EXPECTED_SPLIT_ROLES,
    load_bci_dataset_manifest,
    validate_bci_dataset_manifest,
    validate_bci_dataset_storage_binding,
)


LOCAL_DATA_ROOT = REPO_ROOT.parent / "neural-observatory-data" / "public-candidates"


class BciDatasetManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.path = REPO_ROOT / DATASET_MANIFEST_RELATIVE_PATH
        cls.value = json.loads(cls.path.read_text(encoding="utf-8"))
        cls.manifest = load_bci_dataset_manifest(REPO_ROOT)

    def test_frozen_manifest_is_valid_and_metadata_only(self) -> None:
        report = validate_bci_dataset_manifest(self.value)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(9, len(self.manifest.datasets))
        self.assertEqual(26, len(self.manifest.assets))
        self.assertEqual(EXPECTED_DATASET_IDS, tuple(
            candidate.dataset_id for candidate in self.manifest.datasets
        ))
        self.assertEqual(7_623_049_681, sum(
            asset.size_bytes for asset in self.manifest.assets
        ))
        self.assertEqual("SOURCE_SNAPSHOT_METADATA_ONLY", self.manifest.evidence_class)
        self.assertEqual("NONE", self.manifest.analysis_authority)
        self.assertTrue(all(
            not asset.analysis_authorized and not asset.payload_opened
            for asset in self.manifest.assets
        ))

    def test_schema_is_closed_and_has_expected_identity(self) -> None:
        schema_path = (
            REPO_ROOT
            / "protocols"
            / "schemas"
            / "bci-dataset-manifest-v0.1.schema.json"
        )
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(DATASET_MANIFEST_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for definition in (
            "storageBinding",
            "dataset",
            "subjectStructure",
            "sessionStructure",
            "preprocessing",
            "channelRoster",
            "asset",
            "deferredDataset",
        ):
            self.assertFalse(schema["$defs"][definition]["additionalProperties"])

    def test_split_firewall_and_unresolved_rosters_are_explicit(self) -> None:
        observed_roles = {asset.split_role for asset in self.manifest.assets}
        self.assertEqual(set(EXPECTED_SPLIT_ROLES), observed_roles)
        reserved = [
            asset
            for asset in self.manifest.assets
            if asset.split_role.startswith("reserved_")
        ]
        self.assertTrue(reserved)
        self.assertTrue(all(not asset.analysis_authorized for asset in reserved))
        for dataset in self.value["datasets"]:
            self.assertEqual([], dataset["channel_roster"]["channel_ids"])
            self.assertEqual(
                "UNINSPECTED_REQUIRED_BEFORE_ANALYSIS",
                dataset["channel_roster"]["status"],
            )
            self.assertFalse(dataset["preprocessing"]["payload_parsed"])

    def test_human_data_has_no_participant_identifiers(self) -> None:
        human = [
            dataset
            for dataset in self.value["datasets"]
            if dataset["human_subject_data"]
        ]
        self.assertEqual(["moabb-kumar2024"], [item["dataset_id"] for item in human])
        self.assertEqual([], human[0]["subject_structure"]["identifiers"])
        serialized = json.dumps(self.value, sort_keys=True)
        self.assertNotIn("/Users/", serialized)
        self.assertFalse(self.value["evidence_policy"]["payload_embedded"])

    def test_authority_roster_path_and_deferred_mutations_fail_closed(self) -> None:
        cases: list[tuple[dict, str]] = []

        authorized = deepcopy(self.value)
        authorized["assets"][0]["analysis_authorized"] = True
        cases.append((authorized, "DATASET_ASSET_AUTHORITY"))

        rostered = deepcopy(self.value)
        rostered["datasets"][0]["channel_roster"]["channel_ids"] = ["unit-1"]
        cases.append((rostered, "DATASET_CHANNEL_ROSTER"))

        identified = deepcopy(self.value)
        human = next(
            item for item in identified["datasets"] if item["human_subject_data"]
        )
        human["subject_structure"]["identifiers"] = ["participant-1"]
        cases.append((identified, "DATASET_HUMAN_IDENTIFIER"))

        escaped = deepcopy(self.value)
        escaped["assets"][0]["acquisition_path"] = "payloads/../reserved.nwb"
        cases.append((escaped, "DATASET_ASSET_PATH"))

        duplicated = deepcopy(self.value)
        duplicated["assets"].append(deepcopy(duplicated["assets"][0]))
        cases.append((duplicated, "DATASET_ASSET_DUPLICATE"))

        undeferred = deepcopy(self.value)
        undeferred["deferred_datasets"][0]["payload_downloaded"] = True
        cases.append((undeferred, "DATASET_DEFERRED_AUTHORITY"))

        expanded = deepcopy(self.value)
        expanded["authority"]["denied_operations"].remove("score_any_split")
        cases.append((expanded, "DATASET_AUTHORITY"))

        for mutated, expected_code in cases:
            with self.subTest(expected_code=expected_code):
                report = validate_bci_dataset_manifest(mutated)
                self.assertIn("DATASET_MANIFEST_MISMATCH", report.codes)
                self.assertIn(expected_code, report.codes)

    def test_storage_binding_rejects_inside_repo_and_missing_receipt(self) -> None:
        inside = validate_bci_dataset_storage_binding(
            self.value,
            repo_root=REPO_ROOT,
            data_root=REPO_ROOT / "public-candidates",
        )
        self.assertIn("DATASET_STORAGE_INSIDE_REPO", inside.codes)

        with tempfile.TemporaryDirectory() as temporary:
            missing_root = Path(temporary) / "public-candidates"
            missing_root.mkdir()
            missing = validate_bci_dataset_storage_binding(
                self.value,
                repo_root=REPO_ROOT,
                data_root=missing_root,
            )
        self.assertIn("DATASET_ACQUISITION_MISSING", missing.codes)

    def test_local_storage_binding_reads_only_sealed_metadata(self) -> None:
        if not LOCAL_DATA_ROOT.is_dir():
            self.skipTest("outside-Git public candidate root is not present")

        read_paths: list[Path] = []
        original_read_bytes = Path.read_bytes
        original_read_text = Path.read_text

        def tracked_read_bytes(path: Path) -> bytes:
            read_paths.append(path)
            return original_read_bytes(path)

        def tracked_read_text(path: Path, *args: object, **kwargs: object) -> str:
            read_paths.append(path)
            return original_read_text(path, *args, **kwargs)

        with patch.object(Path, "read_bytes", tracked_read_bytes), patch.object(
            Path, "read_text", tracked_read_text
        ):
            report = validate_bci_dataset_storage_binding(
                self.value,
                repo_root=REPO_ROOT,
                data_root=LOCAL_DATA_ROOT,
            )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(2, len(read_paths))
        self.assertEqual(
            {LOCAL_DATA_ROOT / "acquisition-manifest-v0.1.json"},
            set(read_paths),
        )
        self.assertTrue(all("payloads" not in path.parts for path in read_paths))


if __name__ == "__main__":
    unittest.main()
