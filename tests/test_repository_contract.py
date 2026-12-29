from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.provenance import load_source_lock, validate_source_lock


class RepositoryContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.lock_path = REPO_ROOT / "research" / "provenance" / "source-lock.json"

    def test_frozen_sources_match_lock(self) -> None:
        self.assertEqual((), validate_source_lock(REPO_ROOT, self.lock_path))

    def test_canonical_bci_documents_are_uniquely_classified(self) -> None:
        canonical = [
            entry
            for entry in load_source_lock(self.lock_path)
            if entry.authority == "canonical_bci"
        ]
        self.assertEqual(2, len(canonical))
        self.assertEqual(2, len({entry.snapshot_path for entry in canonical}))

    def test_digest_mutation_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "research" / "sample.md"
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text("changed", encoding="utf-8")
            lock = root / "source-lock.json"
            lock.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "entries": [
                            {
                                "snapshot_path": "research/sample.md",
                                "source_path": "/source/sample.md",
                                "authority": "foundation",
                                "sha256": "0" * 64,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            errors = validate_source_lock(root, lock)
            self.assertEqual(1, len(errors))
            self.assertIn("digest mismatch", errors[0])


if __name__ == "__main__":
    unittest.main()
