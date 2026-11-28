"""Reproducible descriptive audit and plots for the merged Samsung Health candidate.

Reads the canonical candidate without changing it. Activity labels, units and
temporal availability remain provisional as described in project documentation.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_processed" / "samsung_health_merged.csv"
VIS = ROOT / "docs" / "assets" / "visualizations"
OUT = ROOT / "docs" / "assets" / "visualizations" / "descriptive_analysis.json"


def stats(series: pd.Series) -> dict:
    x = pd.to_numeric(series, errors="coerce").dropna()
    return {
        "n": int(x.size),
        "mean": float(x.mean()) if len(x) else None,
        "median": float(x.median()) if len(x) else None,
        "std_sample": float(x.std()) if len(x) > 1 else None,
        "min": float(x.min()) if len(x) else None,
        "max": float(x.max()) if len(x) else None,
        "q1": float(x.quantile(0.25)) if len(x) else None,
        "q3": float(x.quantile(0.75)) if len(x) else None,
    }


def main() -> dict:
    VIS.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SOURCE)
    df["date"] = pd.to_datetime(df.date, format="%d/%m/%Y", errors="raise")
    for c in (
        "sleep_duration_minutes",
        "sleep_interval_minutes",
        "step_count",
        "active_time_minutes",
        "bedtime_hour",
        "wake_hour",
        "secondary_sleep_session_count",
    ):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    start = pd.to_datetime(df.sleep_start_local, format="ISO8601", utc=True, errors="coerce")
    end = pd.to_datetime(df.sleep_end_local, format="ISO8601", utc=True, errors="coerce")
    df["start_parsed"], df["end_parsed"] = start.notna(), end.notna()
    interval = (end - start).dt.total_seconds() / 60
    duration = df.sleep_duration_minutes
    delta = (duration - interval).abs()
    complete_pair = start.notna() & end.notna()
    mismatch_pair = duration.notna() & complete_pair
    per_day = df.date.dt.day_name()
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    audit = {
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "rows": len(df),
        "columns": len(df.columns) - 2,
        "duplicate_full_records": int(
            df.drop(columns=["start_parsed", "end_parsed"]).duplicated().sum()
        ),
        "duplicate_dates": int(df.date.duplicated().sum()),
        "missing": {
            c: {"n": int(df[c].isna().sum()), "pct": float(df[c].isna().mean() * 100)}
            for c in df.columns
            if c not in ("start_parsed", "end_parsed")
        },
        "dtypes": {
            c: str(df[c].dtype) for c in df.columns if c not in ("start_parsed", "end_parsed")
        },
        "date_range": [df.date.min().date().isoformat(), df.date.max().date().isoformat()],
        "timestamp": {
            "start_parseable": int(start.notna().sum()),
            "end_parseable": int(end.notna().sum()),
            "both_parseable": int(complete_pair.sum()),
            "nonpositive_intervals": int((complete_pair & interval.le(0)).sum()),
            "wake_date_matches_label": int(
                (end.notna() & end.dt.tz_convert("Asia/Jakarta").dt.date.eq(df.date.dt.date)).sum()
            ),
        },
        "duration_consistency": {
            "paired_n": int(mismatch_pair.sum()),
            "abs_diff_mean_min": float(delta[mismatch_pair].mean()),
            "abs_diff_max_min": float(delta[mismatch_pair].max()),
            "within_1_min": int((delta[mismatch_pair] < 1).sum()),
            "nonpositive_or_over_24h_stored": int(
                (duration.notna() & ((duration <= 0) | (duration > 1440))).sum()
            ),
        },
    }
    result = {
        "audit": audit,
        "sleep": {
            "stored_duration_minutes": stats(duration),
            "interval_minutes": stats(interval),
            "start_clock_hours": stats(df.loc[start.notna(), "bedtime_hour"]),
            "wake_clock_hours": stats(df.loc[end.notna(), "wake_hour"]),
            "by_weekday": {},
            "sessions_per_wake_date": stats(df.secondary_sleep_session_count + 1),
        },
        "activity": {
            "step_count": stats(df.step_count),
            "active_time_minutes_candidate": stats(df.active_time_minutes),
            "zeros": {c: int(df[c].eq(0).sum()) for c in ["step_count", "active_time_minutes"]},
            "by_weekday": {},
        },
        "association": {},
    }
    for day in day_order:
        m = per_day.eq(day)
        result["sleep"]["by_weekday"][day] = stats(duration[m])
        result["sleep"]["by_weekday"][day]["sessions_dates_n"] = int(
            df.loc[m & complete_pair, "date"].nunique()
        )
        result["activity"]["by_weekday"][day] = {
            c: stats(df.loc[m, c]) for c in ["step_count", "active_time_minutes"]
        }
    result["outlier_iqr_flags"] = {}
    for c in ["sleep_duration_minutes", "step_count", "active_time_minutes"]:
        x = df[c].dropna()
        q1, q3 = x.quantile([0.25, 0.75])
        lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        result["outlier_iqr_flags"][c] = {
            "n": int(((x < lo) | (x > hi)).sum()),
            "lower": float(lo),
            "upper": float(hi),
            "rule": "1.5*IQR descriptive flag; no records removed",
        }
    for xcol in ["step_count", "active_time_minutes"]:
        pair = df[[xcol, "sleep_duration_minutes"]].dropna()
        assoc = {"n": len(pair), "pearson": None, "spearman": None}
        if (
            len(pair) >= 3
            and pair[xcol].nunique() > 1
            and pair.sleep_duration_minutes.nunique() > 1
        ):
            pr, pp = pearsonr(pair[xcol], pair.sleep_duration_minutes)
            sr, sp = spearmanr(pair[xcol], pair.sleep_duration_minutes)
            assoc.update(
                pearson={"r": float(pr), "p_descriptive": float(pp)},
                spearman={"rho": float(sr), "p_descriptive": float(sp)},
            )
        result["association"][xcol] = assoc

    plt.style.use("seaborn-v0_8-whitegrid")

    def save(name):
        plt.tight_layout()
        plt.savefig(VIS / name, dpi=150, bbox_inches="tight")
        plt.close()

    x = duration.dropna()
    plt.figure(figsize=(8, 4.5))
    plt.hist(x, bins=24, color="#5470a8", edgecolor="white")
    plt.title("Distribusi durasi tidur tersimpan")
    plt.xlabel("Durasi tersimpan (menit)")
    plt.ylabel("Jumlah tanggal")
    save("deskriptif-histogram-durasi.png")
    plt.figure(figsize=(7, 4))
    plt.boxplot(x, vert=False, patch_artist=True, boxprops={"facecolor": "#94b4d2"})
    plt.title("Sebaran durasi tidur tersimpan")
    plt.xlabel("Durasi tersimpan (menit)")
    save("deskriptif-boxplot-durasi.png")
    for col, title, name in [
        (
            "bedtime_hour",
            "Distribusi jam mulai tidur (jam lokal kandidat)",
            "deskriptif-waktu-mulai.png",
        ),
        ("wake_hour", "Distribusi jam bangun (jam lokal kandidat)", "deskriptif-waktu-bangun.png"),
    ]:
        vals = df[col].dropna()
        plt.figure(figsize=(8, 4.5))
        plt.hist(vals, bins=np.arange(0, 25), color="#4f9b87", edgecolor="white")
        plt.xticks(range(0, 25, 2))
        plt.title(title)
        plt.xlabel("Jam dalam hari (0–24; representasi linear)")
        plt.ylabel("Jumlah sesi")
        save(name)
    wk = [result["sleep"]["by_weekday"][d]["mean"] for d in day_order]
    plt.figure(figsize=(9, 4.5))
    plt.bar(day_order, wk, color="#9a79b8")
    plt.ylabel("Durasi tersimpan rata-rata (menit)")
    plt.title("Durasi tidur tersimpan menurut hari tanggal bangun")
    plt.xticks(rotation=25)
    save("deskriptif-tidur-hari-minggu.png")
    for col, title, name in [
        ("step_count", "Distribusi step_count kandidat", "deskriptif-histogram-langkah.png"),
        (
            "active_time_minutes",
            "Distribusi active_time_minutes kandidat",
            "deskriptif-histogram-active-time.png",
        ),
    ]:
        vals = df[col].dropna()
        plt.figure(figsize=(8, 4.5))
        plt.hist(vals, bins=30, color="#d38b4a", edgecolor="white")
        plt.title(title)
        plt.xlabel(f"{col} (satuan/periodisasi sumber belum terverifikasi)")
        plt.ylabel("Jumlah tanggal")
        save(name)
    corr_cols = ["sleep_duration_minutes", "step_count", "active_time_minutes"]
    plt.figure(figsize=(6, 5))
    corr = df[corr_cols].corr(method="spearman")
    im = plt.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
    plt.colorbar(im, label="Korelasi Spearman")
    plt.xticks(range(3), corr_cols, rotation=35, ha="right")
    plt.yticks(range(3), corr_cols)
    plt.title("Korelasi Spearman — pasangan valid per sel")
    for i in range(3):
        for j in range(3):
            plt.text(
                j,
                i,
                f"{corr.iloc[i, j]:.2f}" if pd.notna(corr.iloc[i, j]) else "NA",
                ha="center",
                va="center",
            )
    save("deskriptif-heatmap-korelasi.png")
    for col, label, name, color in [
        ("step_count", "Langkah kandidat", "deskriptif-scatter-langkah-tidur.png", "#5470a8"),
        (
            "active_time_minutes",
            "Active time kandidat (satuan belum terverifikasi)",
            "deskriptif-scatter-active-time-tidur.png",
            "#d38b4a",
        ),
    ]:
        pair = df[[col, "sleep_duration_minutes"]].dropna()
        plt.figure(figsize=(7, 5))
        plt.scatter(pair[col], pair.sleep_duration_minutes, alpha=0.55, color=color)
        plt.title(f"Asosiasi deskriptif tanggal sama (n={len(pair)})")
        plt.xlabel(label)
        plt.ylabel("Durasi tidur tersimpan (menit)")
        save(name)
    result["visualizations"] = [p.name for p in sorted(VIS.glob("deskriptif-*.png"))]
    result["interpretation"] = {
        "FACT": (
            "Ringkasan menghitung nilai yang tersimpan pada CSV kandidat; "
            "tiap statistik memakai nilai non-missing metriknya."
        ),
        "INTERPRETATION": (
            "Grafik dan korelasi merangkum pola dalam catatan satu pengguna pada snapshot ini."
        ),
        "LIMITATION": (
            "Interval start-end adalah rentang sesi tercatat, bukan pengukuran tidur fisiologis. "
            "Pasangan bertanggal sama tidak menetapkan urutan waktu aktivitas relatif terhadap "
            "tidur; korelasi bukan kausalitas."
        ),
        "NOT_VERIFIED": (
            "Timezone sumber tidur, semantik resmi sleep_duration, satuan active_time_minutes, "
            "batas agregasi/tanggal aktivitas, kelengkapan pemakaian perangkat, dan waktu "
            "finalisasi aktivitas belum dapat dikonfirmasi dari export mentah yang tersedia."
        ),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "report": OUT.relative_to(ROOT).as_posix(),
                "rows": len(df),
                "visualizations": result["visualizations"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return result


if __name__ == "__main__":
    main()
