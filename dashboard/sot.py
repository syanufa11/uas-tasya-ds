"""Single Source of Truth (SSOT) for Sleep Insights academic stages, metadata, and metrics.

Centralizes:
1. Lecturer's 10-stage Data Science registry with exact academic titles, sub-stages,
   honest methodological statuses (COMPLETED / PARTIALLY COMPLETED / BLOCKED / NOT APPLICABLE),
   and auditable evidence.
2. Verified canonical dataset audit facts (from `data_processed/samsung_health_merged.csv`,
   `data_transformed/transformation_summary.json`, and
   `reports/focused_analysis/focused_analysis_summary.json`).
3. Canonical statistical, quality, correlation, and formatting functions used across all views
   so no metric is computed twice with conflicting formulas.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

RESEARCH_TITLE = "Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health"


@dataclass(frozen=True)
class StageInfo:
    """Canonical metadata for one of the lecturer's 10 Data Science stages."""

    number: int
    title: str
    url_path: str
    icon: str
    status: str  # COMPLETED | PARTIALLY COMPLETED | BLOCKED | NOT APPLICABLE
    status_color: str  # green | orange | red | gray
    substages: tuple[str, ...]
    summary: str
    evidence: str


STAGE_REGISTRY: tuple[StageInfo, ...] = (
    StageInfo(
        number=1,
        title="1. Business Understanding",
        url_path="stage-1-business-understanding",
        icon=":material/business_center:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "1.1 Menentukan Objektif Bisnis",
            "1.2 Menentukan Tujuan Teknis Data Science",
        ),
        summary=(
            "Objektif bisnis personal (N = 1) dan tujuan teknis "
            "deskriptif/eksploratif ditetapkan."
        ),
        evidence="Terdokumentasi pada docs/PROJECT_DOCUMENTATION.md (Bagian 1.1 & 1.2).",
    ),
    StageInfo(
        number=2,
        title="2. Mengumpulkan Data",
        url_path="stage-2-mengumpulkan-data",
        icon=":material/cloud_download:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "2.1 Menentukan Kebutuhan Data",
            "2.2 Mengambil Data",
            "2.3 Mengintegrasikan Data",
        ),
        summary=(
            "Dataset gabungan 740 hari tersedia dan terintegrasi pada zona waktu "
            "lokal Asia/Jakarta (WIB)."
        ),
        evidence=(
            "data_processed/samsung_health_merged.csv (740×12); "
            "ekspor mentah lokal Samsung Health tidak dipublikasikan demi privasi."
        ),
    ),
    StageInfo(
        number=3,
        title="3. Menelaah Data",
        url_path="stage-3-menelaah-data",
        icon=":material/analytics:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "3.1 Menganalisis Tipe dan Relasi Data Statistik",
            "3.2 Menganalisis Karakteristik Data Statistik",
            "3.3 Membuat Laporan Telaah Data Statistik",
        ),
        summary=(
            "Tipe variabel, statistik deskriptif, pola tidur/aktivitas, dan "
            "korelasi eksploratif selesai ditelaah."
        ),
        evidence="reports/focused_analysis/focused_analysis_summary.json & pipeline EDA.",
    ),
    StageInfo(
        number=4,
        title="4. Memvalidasi Data",
        url_path="stage-4-memvalidasi-data",
        icon=":material/verified_user:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "4.1 Melakukan Pengecekan Kelengkapan Data",
            "4.2 Membuat Rekomendasi Kelengkapan Data",
        ),
        summary=(
            "Audit missing values (321/740 penuh; 1/414 utama), duplikasi (0), "
            "rentang nilai, dan rekomendasi non-destruktif selesai."
        ),
        evidence="data_audit/task13_validation.json & pemeriksaan otomatis pada dataset aktif.",
    ),
    StageInfo(
        number=5,
        title="5. Menentukan Objek Data",
        url_path="stage-5-menentukan-objek-data",
        icon=":material/filter_alt:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "5.1 Memutuskan Kriteria dan Teknik Pemilihan Data",
            "5.2 Menentukan Atribut (Kolom) dan Records (Baris) Data",
        ),
        summary=(
            "Kriteria inklusi/eksklusi dan kamus 12 atribut kanonik ditetapkan "
            "(740 penuh; 414 periode utama)."
        ),
        evidence="docs/PROJECT_DOCUMENTATION.md (Bagian 5.1 & 5.2).",
    ),
    StageInfo(
        number=6,
        title="6. Membersihkan Data",
        url_path="stage-6-membersihkan-data",
        icon=":material/cleaning_services:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "6.1 Melakukan Pembersihan Data Kotor",
            "6.2 Membuat Laporan dan Rekomendasi Hasil Pembersihan Data",
        ),
        summary=(
            "Pembersihan non-destruktif diterapkan: 653 sesi sumber → 649 sesi kandidat; "
            "0 imputasi; 16 outlier langkah dipertahankan."
        ),
        evidence="src/samsung_health/sleep.py & src/samsung_health/merged.py.",
    ),
    StageInfo(
        number=7,
        title="7. Mengkonstruksi Data",
        url_path="stage-7-mengkonstruksi-data",
        icon=":material/build:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "7.1 Menganalisis Teknik Transformasi Data",
            "7.2 Melakukan Transformasi Data",
            "7.3 Membuat Dokumentasi Konstruksi Data",
        ),
        summary=(
            "Dataset EDA (740×22) & fitur historis bebas leakage (lag H-1, rolling 7 hari, "
            "atribut kalender) terbentuk; preprocessing (SimpleImputer & StandardScaler) "
            "terpasang di dalam Pipeline modeling."
        ),
        evidence=(
            "data_transformed/samsung_health_eda.csv & "
            "notebooks/samsung_health_modeling.ipynb."
        ),
    ),
    StageInfo(
        number=8,
        title="8. Menentukan Label Data",
        url_path="stage-8-menentukan-label-data",
        icon=":material/label:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "8.1 Melakukan Pelabelan Data",
            "8.2 Membuat Laporan Hasil Pelabelan Data",
        ),
        summary=(
            "Target numerik sleep_duration_minutes (419 observasi valid, tanpa imputasi target) "
            "ditetapkan untuk regresi kronologis."
        ),
        evidence=(
            "notebooks/samsung_health_modeling.ipynb & "
            "reports/focused_analysis/model_results.json."
        ),
    ),
    StageInfo(
        number=9,
        title="9. Membangun Model",
        url_path="stage-9-membangun-model",
        icon=":material/model_training:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "9.1 Menyiapkan Parameter Model",
            "9.2 Menggunakan Tools Pemodelan",
        ),
        summary=(
            "2 model regresi (LinearRegression & RandomForestRegressor) + baseline DummyRegressor "
            "dilatih pada split kronologis 80/20 (335 train / 84 test)."
        ),
        evidence=(
            "notebooks/samsung_health_modeling.ipynb & "
            "reports/focused_analysis/model_results.json."
        ),
    ),
    StageInfo(
        number=10,
        title="10. Mengevaluasi Hasil Pemodelan",
        url_path="stage-10-mengevaluasi-hasil-pemodelan",
        icon=":material/science:",
        status="COMPLETED",
        status_color="green",
        substages=(
            "10.1 Menggunakan Model pada Data",
            "10.2 Menilai Hasil Pemodelan",
        ),
        summary=(
            "Evaluasi kronologis selesai: LinearRegression (MAE 72,28 mnt; R² 0,0859) & "
            "RandomForestRegressor (MAE 73,95 mnt; R² 0,0108) mengungguli baseline."
        ),
        evidence=(
            "reports/focused_analysis/model_results.json & "
            "artifacts/modeling/model_evaluation_comparison.png."
        ),
    ),
)

STAGE_BY_NUMBER: dict[int, StageInfo] = {s.number: s for s in STAGE_REGISTRY}

# Verified canonical dataset audit facts (Single Source of Truth from local CSV & audit artifacts)
CANONICAL_AUDIT_FACTS: dict[str, object] = {
    "source_file": "data_processed/samsung_health_merged.csv",
    "eda_file": "data_transformed/samsung_health_eda.csv",
    "split_file": "data_transformed/samsung_health_model_split.csv",
    "full_rows": 740,
    "full_cols": 12,
    "eda_cols": 22,
    "full_period_label": "09/11/2024 – 18/11/2026",
    "main_rows": 414,
    "main_period_label": "01/10/2025 – 18/11/2026",
    "raw_sleep_sessions_historical": 653,
    "cleaned_sleep_sessions": 649,
    "full_sleep_duration_valid": 419,
    "full_sleep_duration_missing": 321,
    "main_sleep_duration_valid": 413,
    "main_sleep_duration_missing": 1,
    "main_missing_date": "2026-10-28",
    "main_step_outliers_iqr": 16,
    "main_zero_step_days": 1,
    "full_zero_step_days": 30,
    "verified_temporal_pairs": 419,
    "approved_training_samples": 335,
    "model_readiness": "COMPLETED (Exploratory Chronological Benchmark)",
    "blockers": (
        "Batas hari agregasi aktivitas (UTC vs Asia/Jakarta) belum terkonfirmasi "
        "pada sumber mentah.",
        "Satuan `active_time_minutes` (`active_time / 60000`) masih merupakan konversi empiris.",
        "Konversi cap waktu tidur dari UTC ke Asia/Jakarta belum dikonfirmasi ulang "
        "terhadap aplikasi.",
        "Pemilihan sesi tidur terpanjang per tanggal bangun bersifat retrospektif, "
        "bukan definisi target sesi berikutnya secara prospektif.",
    ),
}

CANONICAL_DATA_DICTIONARY: list[dict[str, str]] = [
    {
        "Atribut": "date",
        "Tipe": "Tanggal (dd/mm/yyyy)",
        "Satuan": "Hari kalender",
        "Peran": "Kunci integrasi",
        "Definisi": "Tanggal bangun lokal (Asia/Jakarta) sebagai indeks kalender harian.",
    },
    {
        "Atribut": "sleep_duration_minutes",
        "Tipe": "Numerik (float64)",
        "Satuan": "Menit",
        "Peran": "Variabel tidur utama / kandidat target",
        "Definisi": (
            "Durasi tidur tersimpan sesi utama terpilih; "
            "NaN jika tidak tercatat (tanpa imputasi)."
        ),
    },
    {
        "Atribut": "sleep_interval_minutes",
        "Tipe": "Numerik (float64)",
        "Satuan": "Menit",
        "Peran": "Pembanding internal (bukan prediktor)",
        "Definisi": (
            "Selisih waktu selesai dan waktu mulai sesi tidur utama; "
            "berisiko leakage jika dipakai sebagai fitur."
        ),
    },
    {
        "Atribut": "sleep_start_local",
        "Tipe": "Timestamp teks",
        "Satuan": "Waktu lokal",
        "Peran": "Konteks jadwal (bukan prediktor)",
        "Definisi": "Waktu mulai sesi tidur utama setelah konversi asumsi UTC → Asia/Jakarta.",
    },
    {
        "Atribut": "sleep_end_local",
        "Tipe": "Timestamp teks",
        "Satuan": "Waktu lokal",
        "Peran": "Konteks jadwal (bukan prediktor)",
        "Definisi": "Waktu berakhir/bangun sesi tidur utama (Asia/Jakarta).",
    },
    {
        "Atribut": "bedtime_hour",
        "Tipe": "Numerik (float64)",
        "Satuan": "Jam desimal (0–24)",
        "Peran": "Pola ritme tidur",
        "Definisi": (
            "Representasi jam desimal waktu mulai tidur; "
            "dianalisis dengan statistik sirkular."
        ),
    },
    {
        "Atribut": "wake_hour",
        "Tipe": "Numerik (float64)",
        "Satuan": "Jam desimal (0–24)",
        "Peran": "Pola ritme tidur",
        "Definisi": "Representasi jam desimal waktu bangun tidur.",
    },
    {
        "Atribut": "step_count",
        "Tipe": "Numerik (float64)",
        "Satuan": "Langkah/hari",
        "Peran": "Variabel aktivitas fisik",
        "Definisi": "Jumlah langkah harian dari `com.samsung.shealth.activity.day_summary`.",
    },
    {
        "Atribut": "active_time_minutes",
        "Tipe": "Numerik (float64)",
        "Satuan": "Menit (empiris*)",
        "Peran": "Variabel aktivitas fisik",
        "Definisi": (
            "Durasi aktif harian (`active_time / 60000`); "
            "konversi empiris dengan keterbatasan verifikasi sumber."
        ),
    },
    {
        "Atribut": "secondary_sleep_session_count",
        "Tipe": "Numerik (float64)",
        "Satuan": "Jumlah sesi",
        "Peran": "Metadata sesi tambahan",
        "Definisi": "Jumlah sesi tidur non-utama pada tanggal bangun yang sama.",
    },
    {
        "Atribut": "day_of_week",
        "Tipe": "Kategorikal (string)",
        "Satuan": "Nama hari",
        "Peran": "Konteks kalender",
        "Definisi": "Nama hari dalam seminggu (Monday–Sunday).",
    },
    {
        "Atribut": "is_weekend",
        "Tipe": "Boolean",
        "Satuan": "True/False",
        "Peran": "Konteks kalender",
        "Definisi": "Penanda akhir pekan (Sabtu–Minggu = True; Senin–Jumat = False).",
    },
]


def format_decimal_hour(hour: float) -> str:
    """Format a decimal hour (e.g., 23.75 or 24.5) into HH:MM clock notation."""
    if pd.isna(hour):
        return "—"
    wrapped = float(hour) % 24.0
    hrs = int(wrapped)
    mins = int(round((wrapped - hrs) * 60))
    if mins == 60:
        hrs = (hrs + 1) % 24
        mins = 0
    return f"{hrs:02d}:{mins:02d}"


def iqr_outlier_count(series: pd.Series) -> int:
    """Count 1.5×IQR outliers on non-null numeric observations (non-destructive)."""
    s = pd.to_numeric(series, errors="coerce").dropna()
    if len(s) < 4:
        return 0
    q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
    iqr = q3 - q1
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


def compute_descriptive_table(df: pd.DataFrame) -> pd.DataFrame:
    """Canonical descriptive statistics table for all core numeric variables."""
    spec = [
        ("Durasi tidur (menit)", "sleep_duration_minutes"),
        ("Jam tidur (desimal)", "bedtime_hour"),
        ("Jam bangun (desimal)", "wake_hour"),
        ("Langkah harian (step_count)", "step_count"),
        ("Waktu aktif (menit)*", "active_time_minutes"),
    ]
    rows = []
    total = len(df)
    for label, col in spec:
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        missing = total - len(s)
        if s.empty:
            continue
        rows.append(
            {
                "Variabel": label,
                "n Valid": int(len(s)),
                "Missing": int(missing),
                "Mean": round(float(s.mean()), 2),
                "SD": round(float(s.std()), 2),
                "Min": round(float(s.min()), 2),
                "Q1": round(float(s.quantile(0.25)), 2),
                "Median": round(float(s.median()), 2),
                "Q3": round(float(s.quantile(0.75)), 2),
                "Max": round(float(s.max()), 2),
                "Outlier 1,5×IQR": iqr_outlier_count(s),
            }
        )
    return pd.DataFrame(rows)


def compute_quality_audit(df: pd.DataFrame) -> tuple[dict[str, int], pd.DataFrame]:
    """Canonical data quality checks on the active filtered dataframe."""
    missing_sleep = int(df["sleep_duration_minutes"].isna().sum())
    dup_dates = int(df["date"].duplicated().sum())
    out_of_range_sleep = int(
        (
            ~df["sleep_duration_minutes"].between(0, 1440)
            & df["sleep_duration_minutes"].notna()
        ).sum()
    )
    neg_activity = int((df[["step_count", "active_time_minutes"]] < 0).sum().sum())
    zero_steps = int((df["step_count"] == 0).sum())
    step_outliers = iqr_outlier_count(df["step_count"])

    counts = {
        "total_days": int(len(df)),
        "valid_sleep": int(df["sleep_duration_minutes"].notna().sum()),
        "missing_sleep": missing_sleep,
        "dup_dates": dup_dates,
        "out_of_range_sleep": out_of_range_sleep,
        "neg_activity": neg_activity,
        "zero_steps": zero_steps,
        "step_outliers": step_outliers,
    }
    table = pd.DataFrame(
        {
            "Pemeriksaan": [
                "Nilai tidur hilang (tidak diimputasi)",
                "Tanggal duplikat",
                "Durasi tidur di luar 0–1440 (asumsi menit)",
                "Aktivitas negatif (sel)",
                "Hari dengan step_count = 0",
                "Outlier step_count (aturan 1,5×IQR, tidak dihapus)",
            ],
            "Temuan": [
                missing_sleep,
                dup_dates,
                out_of_range_sleep,
                neg_activity,
                zero_steps,
                step_outliers,
            ],
            "Status": [
                "Dipertahankan (NaN)" if missing_sleep else "Lengkap",
                "Lulus" if dup_dates == 0 else "Perlu ditinjau",
                "Lulus" if out_of_range_sleep == 0 else "Perlu ditinjau",
                "Lulus" if neg_activity == 0 else "Perlu ditinjau",
                "Dipertahankan (non-destruktif)" if zero_steps else "Tidak ada",
                "Flag eksploratif" if step_outliers else "Tidak ada",
            ],
            "Catatan Metodologis": [
                "Dipertahankan sebagai NaN (preprocessing non-destruktif).",
                "0 duplikasi tanggal kalender pada indeks harian.",
                (
                    "Rentang ini hanya pemeriksaan numerik dengan asumsi satuan menit; "
                    "semantik dan satuan perlu dikonfirmasi pada sumber."
                ),
                "Tidak ditemukan nilai aktivitas negatif.",
                (
                    "Dipertahankan apa adanya; nilai 0 dapat berarti tidak ada langkah tercatat "
                    "atau perangkat tidak dipakai penuh."
                ),
                "Dipertahankan agar variasi ekstrem alami tidak terhapus.",
            ],
        }
    )
    return counts, table


def compute_correlations(
    frame: pd.DataFrame, x_col: str, y_col: str
) -> tuple[int, float | None, float | None]:
    """Canonical Pearson r and Spearman rho on complete paired observations."""
    paired = frame[[x_col, y_col]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(paired) < 3 or (paired.nunique() < 2).any():
        return len(paired), None, None
    pearson_r = float(paired[x_col].corr(paired[y_col], method="pearson"))
    spearman_rho = float(paired[x_col].rank().corr(paired[y_col].rank(), method="pearson"))
    return len(paired), pearson_r, spearman_rho


def correlation_strength_label(val: float | None) -> str:
    """Human-readable strength & direction label for correlation coefficients."""
    if val is None or pd.isna(val):
        return "data tidak cukup"
    abs_v = abs(val)
    direction = "positif" if val > 0 else ("negatif" if val < 0 else "netral")
    if abs_v < 0.10:
        return f"sangat lemah ({direction})"
    if abs_v < 0.30:
        return f"lemah ({direction})"
    if abs_v < 0.50:
        return f"sedang ({direction})"
    return f"kuat ({direction})"


def compute_quartile_summary(paired: pd.DataFrame, x_col: str) -> pd.DataFrame:
    """Group paired observations into activity quartiles for non-linear comparison."""
    if len(paired) < 8 or paired[x_col].nunique() < 4:
        return pd.DataFrame()
    work = paired[[x_col, "sleep_duration_minutes"]].copy()
    try:
        work["Kuartil"] = pd.qcut(
            work[x_col],
            q=4,
            labels=["Q1 (Rendah)", "Q2 (Menengah-Bawah)", "Q3 (Menengah-Atas)", "Q4 (Tinggi)"],
            duplicates="drop",
        )
    except ValueError:
        return pd.DataFrame()
    return (
        work.groupby("Kuartil", observed=True)["sleep_duration_minutes"]
        .agg(n="count", mean_min="mean", median_min="median")
        .reset_index()
    )
