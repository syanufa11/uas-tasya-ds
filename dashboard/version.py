"""Automatic application version and Git build metadata for the footer."""

from __future__ import annotations

import subprocess
import tomllib
from functools import lru_cache
from pathlib import Path

import streamlit as st

_REPO_ROOT = Path(__file__).resolve().parents[1]
_PYPROJECT_PATH = _REPO_ROOT / "pyproject.toml"


def _read_pyproject_version() -> str:
    """Read project version from pyproject.toml, falling back to '0.0.0'."""
    try:
        if _PYPROJECT_PATH.is_file():
            with _PYPROJECT_PATH.open("rb") as f:
                data = tomllib.load(f)
            version = data.get("project", {}).get("version")
            if isinstance(version, str) and version.strip():
                return version.strip()
    except Exception:
        pass
    return "0.0.0"


def _run_git(args: list[str]) -> str | None:
    """Run a read-only git command in the repository root and return stdout."""
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=str(_REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if result.returncode == 0:
            value = result.stdout.strip()
            return value or None
    except Exception:
        pass
    return None


@lru_cache(maxsize=1)
def get_version_info() -> dict[str, str]:
    """Return app version and automatic Git commit metadata."""
    version = _read_pyproject_version()
    commit_hash = _run_git(["rev-parse", "--short", "HEAD"]) or "local"
    commit_date = _run_git(["log", "-1", "--format=%cd", "--date=format:%Y-%m-%d %H:%M"]) or ""
    branch = _run_git(["rev-parse", "--abbrev-ref", "HEAD"]) or ""
    return {
        "version": version,
        "commit": commit_hash,
        "date": commit_date,
        "branch": branch,
    }


def render_app_footer() -> None:
    """Render a subtle footer with automatic version and Git build info."""
    info = get_version_info()
    parts = [f"v{info['version']}", f"commit `{info['commit']}`"]
    if info["date"]:
        parts.append(info["date"])
    if info["branch"] and info["branch"] != "HEAD":
        parts.append(f"branch `{info['branch']}`")

    st.divider()
    left, right = st.columns([2, 1], vertical_alignment="center")
    with left:
        st.caption("Sleep Insights — Analisis Pola Tidur & Aktivitas Fisik (N = 1)")
    with right:
        st.caption(" · ".join(parts), text_alignment="right")
