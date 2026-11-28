"""Centralized real-time data refresh and automatic dataset change detection.

This module provides a pure-Python, Streamlit-agnostic pipeline for:
- Fingerprinting monitored dataset and summary artifact files (mtime, size, SHA-256).
- Detecting file creation, modification, replacement, or deletion reliably.
- Producing deterministic version tokens for cache invalidation and consistency.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class SourceFingerprint:
    """Immutable state fingerprint for a single monitored data source."""

    name: str
    path: str
    exists: bool
    mtime_ns: int
    size_bytes: int
    sha256: str


@dataclass(frozen=True)
class PipelineSnapshot:
    """Combined snapshot across all monitored data sources."""

    version_token: str
    sources: tuple[SourceFingerprint, ...]
    checked_at: str
    primary_exists: bool

    def source_map(self) -> dict[str, SourceFingerprint]:
        """Return monitored sources keyed by logical name."""
        return {src.name: src for src in self.sources}


def compute_file_fingerprint(name: str, path: Path) -> SourceFingerprint:
    """Compute a content-aware fingerprint for a file path."""
    resolved = Path(path)
    if not resolved.is_file():
        return SourceFingerprint(
            name=name,
            path=str(resolved),
            exists=False,
            mtime_ns=0,
            size_bytes=0,
            sha256="missing",
        )

    stat = resolved.stat()
    digest = hashlib.sha256()
    with resolved.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)

    return SourceFingerprint(
        name=name,
        path=str(resolved),
        exists=True,
        mtime_ns=stat.st_mtime_ns,
        size_bytes=stat.st_size,
        sha256=digest.hexdigest(),
    )


class DataRefreshManager:
    """Centralized manager for monitoring data sources and detecting changes."""

    def __init__(self, sources: dict[str, Path], primary_source: str = "dataset") -> None:
        if not sources:
            raise ValueError("At least one monitored data source must be configured.")
        self._sources: dict[str, Path] = {k: Path(v) for k, v in sources.items()}
        self._primary_source = primary_source

    @property
    def sources(self) -> dict[str, Path]:
        """Return a copy of the monitored source paths."""
        return dict(self._sources)

    def snapshot(self) -> PipelineSnapshot:
        """Capture the current combined fingerprint of all monitored sources."""
        fingerprints = tuple(
            compute_file_fingerprint(name, path) for name, path in self._sources.items()
        )
        combined = hashlib.sha256()
        for fp in fingerprints:
            payload = f"{fp.name}|{fp.exists}|{fp.mtime_ns}|{fp.size_bytes}|{fp.sha256}\n"
            combined.update(payload.encode("utf-8"))

        primary_fp = next((fp for fp in fingerprints if fp.name == self._primary_source), None)
        return PipelineSnapshot(
            version_token=combined.hexdigest()[:16],
            sources=fingerprints,
            checked_at=datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S"),
            primary_exists=bool(primary_fp and primary_fp.exists),
        )

    def detect_change(self, previous_token: str | None) -> tuple[bool, PipelineSnapshot]:
        """Compare current source state against a previously observed version token.

        Returns `(changed, current_snapshot)`. When `previous_token` is `None`,
        this establishes the baseline and returns `changed=False`.
        """
        current = self.snapshot()
        if previous_token is None:
            return False, current
        return current.version_token != previous_token, current
