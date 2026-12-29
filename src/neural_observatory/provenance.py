"""Validation for provenance-frozen research snapshots."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class SourceSnapshot:
    snapshot_path: str
    source_path: str
    authority: str
    sha256: str
    source_repository: str | None = None
    source_revision: str | None = None

    @classmethod
    def from_mapping(cls, value: dict[str, Any]) -> "SourceSnapshot":
        required = {"snapshot_path", "source_path", "authority", "sha256"}
        missing = sorted(required.difference(value))
        if missing:
            raise ValueError(f"source-lock entry is missing: {', '.join(missing)}")
        digest = str(value["sha256"])
        if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
            raise ValueError(f"invalid sha256 for {value['snapshot_path']!r}")
        return cls(
            snapshot_path=str(value["snapshot_path"]),
            source_path=str(value["source_path"]),
            authority=str(value["authority"]),
            sha256=digest,
            source_repository=value.get("source_repository"),
            source_revision=value.get("source_revision"),
        )


def load_source_lock(lock_path: Path) -> tuple[SourceSnapshot, ...]:
    payload = json.loads(lock_path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("source-lock schema_version must be 1")
    entries = payload.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("source-lock entries must be a non-empty list")
    return tuple(SourceSnapshot.from_mapping(entry) for entry in entries)


def validate_source_lock(repo_root: Path, lock_path: Path) -> tuple[str, ...]:
    """Return deterministic validation errors; an empty tuple means valid."""

    errors: list[str] = []
    try:
        entries = load_source_lock(lock_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return (str(exc),)

    seen: set[str] = set()
    root = repo_root.resolve()
    for entry in entries:
        if entry.snapshot_path in seen:
            errors.append(f"duplicate snapshot_path: {entry.snapshot_path}")
            continue
        seen.add(entry.snapshot_path)

        candidate = (root / entry.snapshot_path).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            errors.append(f"snapshot escapes repository: {entry.snapshot_path}")
            continue
        if not entry.snapshot_path.startswith("research/"):
            errors.append(f"snapshot is outside research/: {entry.snapshot_path}")
        if not candidate.is_file():
            errors.append(f"snapshot is missing: {entry.snapshot_path}")
            continue
        actual = sha256(candidate.read_bytes()).hexdigest()
        if actual != entry.sha256:
            errors.append(
                f"snapshot digest mismatch: {entry.snapshot_path} "
                f"expected={entry.sha256} actual={actual}"
            )
    return tuple(errors)
