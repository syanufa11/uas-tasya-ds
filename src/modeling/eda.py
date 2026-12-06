"""Private EDA artefacts. Never load these outputs into the public dashboard."""

from __future__ import annotations

import json
import platform
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .models import run_chronological_benchmark  # noqa: E402
from .readiness import (  # noqa: E402
    NUMERIC,
    TARGET,
    audit_candidate,
    load_candidate,
    require_ready,
    source_hash,
)


def write_diagnostics(source: Path, output: Path) -> dict:
    """Create local-only EDA, readiness, and benchmark outputs."""
    frame = load_candidate(source)
    audit = audit_candidate(frame)
    require_ready(audit)
    benchmark = run_chronological_benchmark(frame)
    output.mkdir(parents=True, exist_ok=True)
    audit["source_sha256"] = source_hash(source)

    def installed_version(package: str) -> str | None:
        try:
            return version(package)
        except PackageNotFoundError:
            return None

    audit["versions"] = {
        "python": platform.python_version(),
        **{
            package: installed_version(package)
            for package in ("pandas", "numpy", "scikit-learn", "matplotlib", "nbformat", "nbclient")
        },
    }
    (output / "audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8"
    )
    (output / "model_results.json").write_text(
        json.dumps(benchmark, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8"
    )
    corr = frame[NUMERIC].corr()
    corr.to_csv(output / "descriptive_correlations.csv")
    by_day = frame.groupby("day_of_week")[NUMERIC[:3]].agg(["count", "mean", "median"])
    by_day.to_csv(output / "day_patterns.csv")
    figures = []

    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    frame[TARGET].dropna().plot.hist(bins=20, ax=ax)
    ax.set(
        xlabel="Durasi tersimpan (menit)",
        ylabel="Jumlah observasi",
        title="Distribusi tidur kandidat — privat",
    )
    figures.append((fig, "sleep_distribution.png"))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for ax, col, label in zip(axes, NUMERIC[1:3], ["Langkah", "Menit aktif kandidat"], strict=True):
        frame[col].plot.hist(bins=20, ax=ax)
        ax.set(xlabel=label, ylabel="Jumlah hari", title="Distribusi aktivitas — privat")
    figures.append((fig, "activity_distribution.png"))

    fig, axes = plt.subplots(1, 3, figsize=(12, 4), layout="constrained")
    for ax, col in zip(axes, NUMERIC[:3], strict=True):
        frame.groupby("day_of_week")[col].mean().plot.bar(ax=ax)
        ax.set(title=col, xlabel="Senin=0 … Minggu=6", ylabel="Rata-rata kandidat")
    figures.append((fig, "day_patterns.png"))

    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
    heat = ax.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
    labels = ["Tidur", "Langkah", "Aktif", "Hari", "Weekend"]
    ax.set_xticks(range(len(labels)), labels, rotation=30, ha="right")
    ax.set_yticks(range(len(labels)), labels)
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center")
    ax.set_title("Korelasi deskriptif tanggal sama; bukan prediksi atau kausalitas")
    fig.colorbar(heat, ax=ax, label="Pearson r, pairwise complete")
    figures.append((fig, "correlations.png"))

    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    frame.isna().mean().mul(100).sort_values().plot.barh(ax=ax)
    ax.set(xlabel="Missing (%)", title="Kelengkapan data — privat")
    figures.append((fig, "missing_values.png"))
    for fig, name in figures:
        fig.savefig(output / name, dpi=130)
        plt.close(fig)
    return audit
