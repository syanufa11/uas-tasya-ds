"""Lecturer's 10 Data Science Stages (1.1 – 10.2) with Single Source of Truth metrics.

Every stage presents exact academic headings, sub-stage tabs, honest status badges
(COMPLETED / PARTIALLY COMPLETED / BLOCKED / NOT APPLICABLE), and auditable evidence
without duplicating KPIs, tables, or data explorers across pages.
"""

from __future__ import annotations

import base64

import altair as alt
import pandas as pd
import streamlit as st
from charts import show_altair_chart
from common import (
    PALETTE,
    active_data_source_label,
    analysis_data,
    empty_state,
    format_date_dmy,
    has_uploaded_dataset,
    load_focused_summary,
    load_research_dataset,
    metric_cards,
    section_header,
    setup,
)
from components import (
    KPIItem,
    render_alert,
    render_content_panel,
    render_data_table,
    render_tabs,
)
from sot import (
    CANONICAL_AUDIT_FACTS,
    CANONICAL_DATA_DICTIONARY,
    STAGE_BY_NUMBER,
    compute_descriptive_table,
    compute_quality_audit,
)

from views import activity, consistency, patterns, relationship


def _stage_header(stage_num: int, subtitle: str) -> None:
    """Render standardized page header + explicit academic stage status badge."""
    import html
    import re

    from common import has_active_real_data

    info = STAGE_BY_NUMBER[stage_num]
    setup(info.title, subtitle)
    if not has_active_real_data():
        return
    status_upper = info.status.upper()
    if status_upper == "COMPLETED":
        pill_cls = "si-ref-status-completed"
        icon_color = "#34d399"
        icon_svg = '<path d="M5 13l4 4L19 7"></path>'
    elif "PARTIAL" in status_upper:
        pill_cls = "si-ref-status-partial"
        icon_color = "#fbbf24"
        icon_svg = (
            '<circle cx="12" cy="12" r="10"></circle>'
            '<line x1="12" y1="8" x2="12" y2="12"></line>'
            '<line x1="12" y1="16" x2="12.01" y2="16"></line>'
        )
    else:
        pill_cls = "si-ref-status-other"
        icon_color = "#94a3b8"
        icon_svg = '<circle cx="12" cy="12" r="10"></circle>'

    status_icon = _svg_icon_img(icon_svg, color=icon_color, size=14)
    evidence_escaped = html.escape(info.evidence)
    evidence_html = re.sub(
        r"`([^`]+)`",
        r'<code class="si-ref-code">\1</code>',
        evidence_escaped,
    )
    evidence_html = re.sub(
        r"(?<!>)\b([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)\b",
        r'<code class="si-ref-code">\1</code>',
        evidence_html,
    )
    st.html(
        f"""
        <div class="si-ref-status-row">
          <span class="si-ref-status-pill {pill_cls}">
            {status_icon}
            <span>Status: {html.escape(info.status)}</span>
          </span>
          <span style="color:#475569;">•</span>
          <span>
            <strong style="color:#e2e8f0;font-weight:500;">Bukti &amp; Sumber:</strong>
            {evidence_html}
          </span>
        </div>
        """
    )


def _require_active_dataset() -> bool:
    """Display notice and return False when neither local CSV nor uploaded CSV is available."""
    from common import require_active_dataset

    return require_active_dataset()


def _svg_icon_img(svg_inner: str, color: str, size: int = 16) -> str:
    """Return an <img> tag with a base64-encoded SVG so st.html() never strips it."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{svg_inner}</svg>'
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" width="{size}" height="{size}" '
        f'alt="" style="display:block;" />'
    )


# =============================================================================
# TAHAP 1: BUSINESS UNDERSTANDING
# =============================================================================
def render_stage_1() -> None:
    """1. Business Understanding (1.1 & 1.2)."""
    _stage_header(
        1,
        "Perumusan objektif bisnis personal (N = 1) dan tujuan teknis Data Science.",
    )
    if not _require_active_dataset():
        return
    tab = render_tabs(
        [
            "1.1 Menentukan Objektif Bisnis",
            "1.2 Menentukan Tujuan Teknis Data Science",
        ],
        key="stage1_tab",
        default="1.1 Menentukan Objektif Bisnis",
        label="Sub-tahap Business Understanding",
    )

    if tab.startswith("1.1"):
        flag_img = _svg_icon_img(
            '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"></path>'
            '<line x1="4" x2="4" y1="22" y2="15"></line>',
            color="#60a5fa",
        )
        st.html(
            f"""
            <div class="si-ref-section-head">
              <div class="si-ref-section-icon">{flag_img}</div>
              <h2 class="si-ref-section-title">Latar Belakang &amp; Permasalahan</h2>
            </div>
            """
        )
        cards = [
            (
                "si-ref-icon-blue",
                "#60a5fa",
                '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>',
                "Latar Belakang",
                "Samsung Health merekam aktivitas fisik dan tidur secara berkala, namun "
                "catatan mentah yang tersebar per hari/sesi sulit dibaca utuh.",
            ),
            (
                "si-ref-icon-amber",
                "#fbbf24",
                '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 '
                '1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>'
                '<line x1="12" x2="12" y1="9" y2="13"></line>'
                '<line x1="12" x2="12.01" y1="17" y2="17"></line>',
                "Permasalahan",
                "Pengguna kesulitan merangkum rutinitas harian, mengenali variasi hari kerja "
                "vs akhir pekan, mengidentifikasi hari tanpa data lengkap, serta membedakan "
                "pola deskriptif dari klaim sebab-akibat.",
            ),
            (
                "si-ref-icon-emerald",
                "#34d399",
                '<circle cx="12" cy="12" r="10"></circle>'
                '<circle cx="12" cy="12" r="6"></circle>'
                '<circle cx="12" cy="12" r="2"></circle>',
                "Objektif Bisnis",
                "Membantu satu pengguna (N = 1) memahami pola tidur dan aktivitas fisik yang "
                "tercatat melalui analisis deskriptif yang terstruktur, dapat ditinjau, serta "
                "memperhatikan kualitas dan privasi data.",
            ),
            (
                "si-ref-icon-purple",
                "#d8b4fe",
                '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>'
                '<circle cx="9" cy="7" r="4"></circle>'
                '<path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>'
                '<path d="M16 3.13a4 4 0 0 1 0 7.75"></path>',
                "Pihak Penerima Manfaat",
                "Pengguna pemilik data (refleksi rutinitas pribadi) dan pengembang/peneliti "
                "Data Science (audit pipeline data aplikasi kesehatan smartphone).",
            ),
        ]
        card_html_items = []
        for icon_cls, icon_color, svg_inner, card_title, card_body in cards:
            icon_img = _svg_icon_img(svg_inner, color=icon_color)
            card_html_items.append(
                f"""
                <div class="si-ref-card">
                  <div class="si-ref-card-head">
                    <div class="si-ref-icon-box {icon_cls}">{icon_img}</div>
                    <h3 class="si-ref-card-title">{card_title}</h3>
                  </div>
                  <p class="si-ref-card-body">{card_body}</p>
                </div>
                """
            )
        st.html(f'<div class="si-ref-grid">{"".join(card_html_items)}</div>')
        shield_img = _svg_icon_img(
            '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>',
            color="#60a5fa",
        )
        st.html(
            f"""
            <div class="si-ref-callout">
              <div class="si-ref-callout-icon">{shield_img}</div>
              <div>
                <h3 class="si-ref-callout-title">Batasan Objektif Bisnis</h3>
                <p class="si-ref-callout-body">
                  Analisis ini <span class="si-ref-underline">bukan</span> alat pemeriksaan medis,
                  tidak mendiagnosis gangguan tidur, tidak membuktikan dampak
                  kesehatan/sebab-akibat, dan tidak dapat digeneralisasi ke populasi umum (N = 1).
                </p>
              </div>
            </div>
            """
        )
    else:
        with render_content_panel(
            "Tujuan Teknis & Pemisahan Jenis Analisis", icon=":material/track_changes:"
        ):
            render_data_table(
                pd.DataFrame(
                    [
                        {
                            "Jenis Analisis": "Deskriptif",
                            "Status": "Dijalankan (Utama)",
                            "Metode Aktual": (
                                "Mean, SD, Median, Q1–Q3, IQR, statistik sirkular jam "
                                "tidur/bangun, tren bulanan/kuartalan."
                            ),
                            "Pertanyaan Analitis": (
                                "Bagaimana distribusi durasi tidur, jadwal tidur–bangun, "
                                "dan langkah harian?"
                            ),
                        },
                        {
                            "Jenis Analisis": "Eksploratif & Korelasional",
                            "Status": "Dijalankan (Utama)",
                            "Metode Aktual": (
                                "Perbandingan hari kerja vs akhir pekan, kuartil aktivitas, "
                                "Pearson r & Spearman ρ (non-kausal)."
                            ),
                            "Pertanyaan Analitis": (
                                "Apakah durasi tidur dan aktivitas fisik tampak berubah "
                                "bersama pada hari yang sama?"
                            ),
                        },
                        {
                            "Jenis Analisis": "Pemodelan Prediktif (Supervised Regression)",
                            "Status": "COMPLETED (Benchmark Eksploratif)",
                            "Metode Aktual": (
                                "DummyRegressor (baseline), LinearRegression, & "
                                "RandomForestRegressor (split kronologis 80/20: "
                                "335 train / 84 test)."
                            ),
                            "Pertanyaan Analitis": (
                                "Seberapa jauh fitur aktivitas & tidur historis (lag/rolling) "
                                "dapat memprediksi durasi tidur berikutnya secara kronologis?"
                            ),
                        },
                    ]
                ),
                alt="Pemetaan tujuan teknis dan metode analisis Data Science",
            )


# =============================================================================
# TAHAP 2: MENGUMPULKAN DATA
# =============================================================================
def render_stage_2() -> None:
    """2. Mengumpulkan Data (2.1, 2.2, 2.3)."""
    _stage_header(
        2,
        "Kebutuhan data, ekstraksi sumber Samsung Health, dan integrasi dataset harian.",
    )
    if not _require_active_dataset():
        return
    tab = render_tabs(
        [
            "2.1 Menentukan Kebutuhan Data",
            "2.2 Mengambil Data",
            "2.3 Mengintegrasikan Data",
        ],
        key="stage2_tab",
        default="2.1 Menentukan Kebutuhan Data",
        label="Sub-tahap Mengumpulkan Data",
    )

    if tab.startswith("2.1"):
        with render_content_panel("Kebutuhan Variabel & Sumber Data", icon=":material/checklist:"):
            st.markdown(
                "- **Sumber Data:** Ekspor personal Samsung Health (satu individu, N = 1).\n"
                "- **Variabel Tidur:** `sleep_duration_minutes`, `sleep_interval_minutes`, "
                "`sleep_start_local`, `sleep_end_local`, `bedtime_hour`, `wake_hour`, "
                "`secondary_sleep_session_count`.\n"
                "- **Variabel Aktivitas Fisik:** `step_count` dan `active_time_minutes`.\n"
                "- **Konteks Kalender:** `date`, `day_of_week`, `is_weekend`.\n"
                "- **Periode Pengumpulan:** Cakupan penuh **9 November 2024 – 18 November 2026** "
                "(740 hari kalender); Periode analisis utama **1 Oktober 2025 – 18 November 2026** "
                "(414 hari kalender dengan cakupan tidur konsisten)."
            )
    elif tab.startswith("2.2"):
        metric_cards(
            [
                KPIItem(
                    "Sesi tidur sumber",
                    str(CANONICAL_AUDIT_FACTS["raw_sleep_sessions_historical"]),
                    "catatan historis ekspor",
                ),
                KPIItem(
                    "Sesi kandidat bersih",
                    str(CANONICAL_AUDIT_FACTS["cleaned_sleep_sessions"]),
                    "setelah aturan pipeline",
                ),
                KPIItem(
                    "Hari kalender penuh",
                    str(CANONICAL_AUDIT_FACTS["full_rows"]),
                    str(CANONICAL_AUDIT_FACTS["full_period_label"]),
                ),
                KPIItem(
                    "Atribut gabungan",
                    str(CANONICAL_AUDIT_FACTS["full_cols"]),
                    "format CSV kanonik",
                ),
            ]
        )
        with render_content_panel("Proses Pengambilan Data", icon=":material/download:"):
            st.markdown(
                "- **Entitas Sumber Tidur:** `com.samsung.shealth.sleep` "
                "(`start_time`, `end_time`, `time_offset`, `sleep_duration`).\n"
                "- **Entitas Sumber Aktivitas:** `com.samsung.shealth.activity.day_summary` "
                "(`day_time`, `step_count`, `active_time`).\n"
                "- **Format & Lokasi Kanonik:** `data_processed/samsung_health_merged.csv` "
                "(740 baris × 12 kolom).\n"
                "- **Catatan Privasi & Audit:** Direktori ekspor mentah `samsunghealth_*` "
                "disimpan lokal dan tidak dipublikasikan. Ringkasan metadata aktif dapat "
                "dilihat pada panel **Informasi Dataset** di halaman "
                "*Ringkasan & Peta 10 Tahap*."
            )
    else:
        with render_content_panel(
            "Proses & Keterbatasan Integrasi Data", icon=":material/merge_type:"
        ):
            st.markdown(
                "- **Kunci Penggabungan (Join Key):** `date` "
                "(tanggal kalender harian berformat `dd/mm/yyyy`).\n"
                "- **Granularitas:** 1 baris = 1 tanggal kalender "
                "(tanggal bangun lokal `Asia/Jakarta` untuk sesi tidur utama).\n"
                "- **Aturan Sesi Tidur:** Memilih 1 sesi terpanjang per tanggal bangun "
                "(seri: awal UTC paling awal); sesi tambahan dicatat di "
                "`secondary_sleep_session_count`.\n"
                "- **Hasil Integrasi:** 740 baris kalender berurutan (0 duplikasi tanggal), "
                "649 sesi tidur kandidat, 419 nilai `sleep_duration_minutes` terisi, "
                "dan 321 kosong."
            )
        render_alert(
            "**Catatan Temporal & Timezone:** Penggabungan berdasarkan tanggal kalender yang sama "
            "digunakan untuk eksplorasi deskriptif (EDA) dan tidak mengasumsikan urutan "
            "sebab-akibat bahwa seluruh aktivitas fisik terjadi *sebelum* sesi tidur. "
            "Karena ekspor ringkasan harian Samsung Health tidak menyertakan metadata "
            "batas jam agregasi eksplisit (`00:00–23:59` UTC vs lokal) maupun waktu "
            "sinkronisasi perangkat, analisis hubungan temporal/prediktif dimitigasi "
            "menggunakan penyelarasan tanggal aktivitas sebelumnya "
            "(`prior_activity_dates` / *lag* H-1).",
            title="Batasan Metodologi Temporal & Timezone",
            kind="info",
            icon=":material/schedule:",
        )


# =============================================================================
# TAHAP 3: MENELAAH DATA
# =============================================================================
def render_stage_3() -> None:
    """3. Menelaah Data (3.1, 3.2, 3.3) — Single home for descriptive stats & visual EDA."""
    _stage_header(
        3,
        "Analisis tipe/relasi variabel, karakteristik statistik, pola tidur–aktivitas, "
        "dan laporan telaah.",
    )
    if not _require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    tab = render_tabs(
        [
            "3.1 Tipe & Relasi Data Statistik",
            "3.2 Karakteristik Data Statistik",
            "3.3 Laporan Telaah Data Statistik",
        ],
        key="stage3_tab",
        default="3.2 Karakteristik Data Statistik",
        label="Sub-tahap Menelaah Data",
    )

    if tab.startswith("3.1"):
        section_header(
            "Struktur, Tipe Variabel & Kandidat Analisis",
            "Ringkasan tipe numerik, kategorikal, dan peran analitis setiap kolom.",
            icon=":material/schema:",
        )
        type_rows = [
            {
                "Variabel": item["Atribut"],
                "Tipe Statistik": item["Tipe"],
                "Skala/Satuan": item["Satuan"],
                "Peran Analisis": item["Peran"],
            }
            for item in CANONICAL_DATA_DICTIONARY
        ]
        render_data_table(pd.DataFrame(type_rows), alt="Tabel tipe dan peran statistik variabel")
        render_alert(
            "`step_count` dan `active_time_minutes` memiliki kolinearitas sangat tinggi "
            "(r = 0,9968 pada periode utama kanonik), sedangkan relasi keduanya terhadap "
            "`sleep_duration_minutes` bersifat eksploratif pada tanggal bangun yang sama.",
            title="Relasi Antarvariabel",
            kind="info",
        )
    elif tab.startswith("3.2"):
        section_header(
            "Tabel Statistik Deskriptif Kanonik",
            "Satu-satunya tabel statistik deskriptif utama di aplikasi "
            "(mengikuti filter periode aktif).",
            icon=":material/table_chart:",
        )
        desc_df = compute_descriptive_table(df)
        render_data_table(desc_df, alt="Tabel statistik deskriptif kanonik")

        eda_sub = render_tabs(
            [
                "Pola Tidur",
                "Konsistensi Tidur",
                "Aktivitas Fisik",
                "Relasi Tidur vs Aktivitas",
            ],
            key="stage3_eda_sub",
            default="Pola Tidur",
            label="Visualisasi Karakteristik Data",
        )
        if eda_sub == "Pola Tidur":
            patterns.render(df=df, embedded=True)
        elif eda_sub == "Konsistensi Tidur":
            consistency.render(df=df, embedded=True)
        elif eda_sub == "Aktivitas Fisik":
            activity.render(df=df, embedded=True)
        else:
            relationship.render(df=df, embedded=True)
    else:
        summary = load_focused_summary()
        section_header(
            "Laporan Interpretatif Telaah Data Statistik",
            "Sintesis temuan utama, anomali, dan implikasi metodologis (bukan salinan tabel).",
            icon=":material/summarize:",
        )
        sleep_desc = summary.get("main_period_sleep_descriptive", {}).get(
            "sleep_duration_minutes", {}
        )
        act_desc = summary.get("main_period_activity_descriptive", {}).get("step_count", {})
        corr_main = summary.get("correlations_main_period", {}).get(
            "step_count__sleep_duration_minutes", {}
        )

        with render_content_panel(
            "Temuan Kunci & Implikasi Tahap Berikutnya", icon=":material/insights:"
        ):
            st.markdown(
                f"1. **Karakteristik Tidur (Periode Utama Kanonik, "
                f"n={sleep_desc.get('n', 413)}):** "
                f"Rata-rata durasi tidur {sleep_desc.get('mean', 407.14)} menit "
                f"(median {sleep_desc.get('median', 420.0)} menit, "
                f"SD {sleep_desc.get('std', 100.23)} menit, rentang "
                f"{sleep_desc.get('min', 190.0)}–{sleep_desc.get('max', 690.0)} menit). "
                "Durasi tidur akhir pekan cenderung lebih panjang dibanding hari kerja "
                "dengan pergeseran jadwal bangun.\n"
                f"2. **Karakteristik Aktivitas (Periode Utama Kanonik, "
                f"n={act_desc.get('n', 414)}):** "
                "Distribusi langkah condong ke kanan (*right-skewed*) dengan rata-rata "
                f"{act_desc.get('mean', 1874.49)} langkah dan median "
                f"{act_desc.get('median', 1694.0)} langkah; terdapat "
                f"{act_desc.get('iqr_outlier_total_n', 16)} outlier ekor atas (1,5×IQR) "
                "yang mencerminkan hari beraktivitas tinggi.\n"
                "3. **Asosiasi Eksploratif:** Korelasi langkah vs durasi tidur pada periode "
                "utama tergolong lemah negatif "
                f"(Pearson r = {corr_main.get('pearson_r', -0.1353)}, "
                f"Spearman ρ = {corr_main.get('spearman_rho', -0.1806)}) "
                "dan **tidak bersifat kausal**.\n"
                "4. **Implikasi Tahap Validasi & Pembersihan:** Perbedaan cakupan tidur "
                "sebelum dan sesudah 1 Okt 2025 menjadi dasar pemisahan Periode Utama "
                "(414 hari) vs Dataset Penuh (740 hari) tanpa melakukan imputasi buatan."
            )


# =============================================================================
# TAHAP 4: MEMVALIDASI DATA
# =============================================================================
def render_stage_4() -> None:
    """4. Memvalidasi Data (4.1 & 4.2)."""
    _stage_header(
        4,
        "Pengecekan kelengkapan, konsistensi format, validitas rentang, "
        "dan rekomendasi penanganan.",
    )
    if not _require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    tab = render_tabs(
        [
            "4.1 Melakukan Pengecekan Kelengkapan Data",
            "4.2 Membuat Rekomendasi Kelengkapan Data",
        ],
        key="stage4_tab",
        default="4.1 Melakukan Pengecekan Kelengkapan Data",
        label="Sub-tahap Memvalidasi Data",
    )

    counts, checks_table = compute_quality_audit(df)

    if tab.startswith("4.1"):
        metric_cards(
            [
                KPIItem("Hari kalender aktif", str(counts["total_days"]), "sesuai filter periode"),
                KPIItem(
                    "Tidur valid / hilang",
                    f"{counts['valid_sleep']} / {counts['missing_sleep']}",
                    "tanpa imputasi",
                ),
                KPIItem("Duplikasi tanggal", str(counts["dup_dates"]), "indeks kalender unik"),
                KPIItem(
                    "Outlier langkah (1,5×IQR)",
                    str(counts["step_outliers"]),
                    "dipertahankan (non-destruktif)",
                ),
            ]
        )
        section_header("Hasil Pemeriksaan Kualitas Data", icon=":material/fact_check:")
        render_data_table(checks_table, alt="Tabel hasil pengecekan kualitas dan kelengkapan data")
    else:
        with render_content_panel(
            "Rekomendasi Penanganan Kelengkapan Data", icon=":material/recommend:"
        ):
            st.markdown(
                "- **Variabel Belum Lengkap:** Pada dataset penuh kanonik (740 hari), "
                "`sleep_duration_minutes` kosong pada **321 hari** (43,38%), dan "
                "`sleep_start_local`/`sleep_end_local` kosong pada **91 hari**. "
                "Pada periode utama (414 hari), hanya **1 hari** kosong (`2026-10-28`).\n"
                "- **Penyebab Missing Values:** Hari sebelum pencatatan tidur konsisten dimulai "
                "(pra-Okt 2025) serta sesi yang tidak memiliki nilai durasi tersimpan.\n"
                "- **Keputusan Non-Imputasi:** Nilai hilang **tidak diimputasi** "
                "(tidak diisi mean/median/nol) karena tidak ada dasar metodologis untuk "
                "mengasumsikan durasi tidur pada hari tanpa rekaman.\n"
                "- **Kelayakan Data:** Layak untuk **analisis deskriptif & eksploratif** "
                "(terutama Periode Utama 414 hari); **belum layak** untuk supervised regression "
                "karena batas agregasi temporal & waktu finalisasi aktivitas belum terverifikasi."
            )


# =============================================================================
# TAHAP 5: MENENTUKAN OBJEK DATA
# =============================================================================
def render_stage_5() -> None:
    """5. Menentukan Objek Data (5.1 & 5.2)."""
    _stage_header(
        5,
        "Kriteria pemilihan records, pembedaan dataset mentah vs gabungan vs terpilih, "
        "serta kamus atribut.",
    )
    if not _require_active_dataset():
        return
    tab = render_tabs(
        [
            "5.1 Kriteria & Teknik Pemilihan Data",
            "5.2 Atribut (Kolom) & Records (Baris) Data",
        ],
        key="stage5_tab",
        default="5.1 Kriteria & Teknik Pemilihan Data",
        label="Sub-tahap Menentukan Objek Data",
    )

    if tab.startswith("5.1"):
        full_df = load_research_dataset()
        selected_df = analysis_data()

        total_rows = len(full_df)
        total_cols = len(full_df.columns)
        valid_sleep_full = (
            int(full_df["sleep_duration_minutes"].notna().sum())
            if "sleep_duration_minutes" in full_df.columns
            else 0
        )
        sleep_pct_full = (valid_sleep_full / total_rows * 100.0) if total_rows else 0.0
        if "date" in full_df.columns and total_rows > 0:
            full_dates = pd.to_datetime(full_df["date"], errors="coerce").dropna()
            start_str = format_date_dmy(full_dates.min()) if not full_dates.empty else "-"
            end_str = format_date_dmy(full_dates.max()) if not full_dates.empty else "-"
        else:
            start_str, end_str = "-", "-"

        sel_rows = len(selected_df)
        sel_cols = len(selected_df.columns)
        valid_sleep_sel = (
            int(selected_df["sleep_duration_minutes"].notna().sum())
            if "sleep_duration_minutes" in selected_df.columns
            else 0
        )
        sleep_pct_sel = (valid_sleep_sel / sel_rows * 100.0) if sel_rows else 0.0
        if "date" in selected_df.columns and sel_rows > 0:
            sel_dates = pd.to_datetime(selected_df["date"], errors="coerce").dropna()
            sel_start_str = format_date_dmy(sel_dates.min()) if not sel_dates.empty else "-"
            sel_end_str = format_date_dmy(sel_dates.max()) if not sel_dates.empty else "-"
        else:
            sel_start_str, sel_end_str = "-", "-"

        source_label = active_data_source_label()
        if has_uploaded_dataset():
            dataset_stage_label = "Dataset Aktif (File Di-upload)"
            dataset_status = st.session_state.get("uploaded_csv_name") or "dataset.csv"
        else:
            dataset_stage_label = "Dataset Aktif (Lokal)"
            dataset_status = "data_processed/samsung_health_merged.csv"

        with render_content_panel("Kriteria Inklusi, Eksklusi & Seleksi", icon=":material/rule:"):
            st.markdown(
                f"- **Sumber Dataset Aktif:** {source_label} — **{total_rows} hari kalender** "
                f"({start_str} – {end_str}), **{total_cols} kolom**, dengan "
                f"**{valid_sleep_full} hari tidur valid** ({sleep_pct_full:.2f}%).\n"
                "- **Kriteria Inklusi:** Hari kalender valid dengan indeks tanggal unik; "
                "untuk analisis tidur fokus pada observasi dengan "
                "`sleep_duration_minutes` terisi.\n"
                "- **Kriteria Eksklusi:** Baris tanpa durasi tidur tidak diikutsertakan "
                "dalam statistik durasi tidur namun tetap dipertahankan di tabel kalender "
                "untuk menjaga kontinuitas deret waktu.\n"
                f"- **Objek Terpilih (Filter Analisis Aktif):** **{sel_rows} hari kalender** "
                f"({sel_start_str} – {sel_end_str}) dengan kelengkapan tidur "
                f"**{sleep_pct_sel:.2f}%** ({valid_sleep_sel}/{sel_rows} hari)."
            )
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Tahap Dataset": dataset_stage_label,
                        "Records": f"{total_rows} hari kalender ({valid_sleep_full} tidur valid)",
                        "Atribut": f"{total_cols} kolom",
                        "Status": dataset_status,
                    },
                    {
                        "Tahap Dataset": "Objek Terpilih (Filter Analisis Aktif)",
                        "Records": f"{sel_rows} hari kalender ({valid_sleep_sel} tidur valid)",
                        "Atribut": f"{sel_cols} kolom",
                        "Status": f"{sel_start_str} – {sel_end_str} (tidur {sleep_pct_sel:.2f}%)",
                    },
                ]
            ),
            alt="Ringkasan dataset aktif dan objek terpilih berdasarkan filter",
        )
    else:
        section_header(
            "Kamus Atribut Kanonik (12 Kolom)",
            "Satu-satunya kamus data kanonik di aplikasi "
            "(digunakan sebagai rujukan seluruh tahap).",
            icon=":material/dictionary:",
        )
        render_data_table(
            pd.DataFrame(CANONICAL_DATA_DICTIONARY),
            alt="Kamus 12 atribut dataset kanonik",
        )


# =============================================================================
# TAHAP 6: MEMBERSIHKAN DATA
# =============================================================================
def render_stage_6() -> None:
    """6. Membersihkan Data (6.1 & 6.2)."""
    _stage_header(
        6,
        "Aturan pembersihan data non-destruktif serta laporan perbandingan "
        "sebelum dan sesudah cleaning.",
    )
    if not _require_active_dataset():
        return
    tab = render_tabs(
        [
            "6.1 Melakukan Pembersihan Data Kotor",
            "6.2 Laporan & Rekomendasi Hasil Pembersihan",
        ],
        key="stage6_tab",
        default="6.1 Melakukan Pembersihan Data Kotor",
        label="Sub-tahap Membersihkan Data",
    )

    if tab.startswith("6.1"):
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Aspek Cleaning": "Missing Values",
                        "Aturan Implementasi": "Dipertahankan sebagai NaN; 0 imputasi dilakukan.",
                        "Implementasi Kode": "src/samsung_health/merged.py",
                    },
                    {
                        "Aspek Cleaning": "Duplikasi Tanggal",
                        "Aturan Implementasi": (
                            "Validasi ketat menolak tanggal duplikat pada day_summary."
                        ),
                        "Implementasi Kode": "src/samsung_health/merged.py",
                    },
                    {
                        "Aspek Cleaning": "Overlap Sesi Tidur",
                        "Aturan Implementasi": (
                            "Record overlap dikarantina (653 → 649 sesi kandidat)."
                        ),
                        "Implementasi Kode": "src/samsung_health/sleep.py",
                    },
                    {
                        "Aspek Cleaning": "Normalisasi Format",
                        "Aturan Implementasi": (
                            "Parsing tanggal dd/mm/yyyy, konversi numerik eksplisit, "
                            "UTC → Asia/Jakarta."
                        ),
                        "Implementasi Kode": "dashboard/common.py & sleep.py",
                    },
                    {
                        "Aspek Cleaning": "Outlier (1,5×IQR)",
                        "Aturan Implementasi": (
                            "Hanya ditandai secara eksploratif (16 hari langkah tinggi); "
                            "tidak dihapus."
                        ),
                        "Implementasi Kode": "dashboard/sot.py (non-destruktif)",
                    },
                ]
            ),
            alt="Ringkasan aturan pembersihan data aktual",
        )
    else:
        metric_cards(
            [
                KPIItem("Sesi sebelum cleaning", "653", "ekspor historis"),
                KPIItem("Sesi sesudah cleaning", "649", "4 overlap dikarantina"),
                KPIItem("Records diimputasi", "0", "kebijakan non-destruktif"),
                KPIItem("Outlier dihapus", "0", "16 flag dipertahankan"),
            ]
        )
        with render_content_panel(
            "Laporan Kualitas Pasca-Cleaning & Rekomendasi", icon=":material/task_alt:"
        ):
            st.markdown(
                "- **Hasil:** Integritas kalender terjaga penuh (740 hari berurutan, "
                "0 duplikasi tanggal, 0 nilai aktivitas negatif, "
                "0 durasi di luar 0–1440 menit).\n"
                "- **Rekomendasi:** Pertahankan pemisahan antara nilai kosong (`NaN`) dan "
                "nilai nol (`0`) pada tahap transformasi dan visualisasi; gunakan statistik "
                "median/IQR bersama mean/SD untuk meredam pengaruh 16 observasi langkah ekstrem."
            )


# =============================================================================
# TAHAP 7: MENGKONSTRUKSI DATA
# =============================================================================
def render_stage_7() -> None:
    """7. Mengkonstruksi Data (7.1, 7.2, 7.3)."""
    _stage_header(
        7,
        "Analisis teknik transformasi, feature engineering aktual, "
        "dan dokumentasi dataset konstruksi.",
    )
    if not _require_active_dataset():
        return
    tab = render_tabs(
        [
            "7.1 Analisis Teknik Transformasi Data",
            "7.2 Melakukan Transformasi Data",
            "7.3 Dokumentasi Konstruksi Data",
        ],
        key="stage7_tab",
        default="7.1 Analisis Teknik Transformasi Data",
        label="Sub-tahap Mengkonstruksi Data",
    )

    if tab.startswith("7.1"):
        with render_content_panel(
            "Kebutuhan & Pemilihan Teknik Transformasi", icon=":material/tune:"
        ):
            st.markdown(
                "- **Konversi Satuan:** `sleep_duration_minutes / 60` → `duration_h` (jam) "
                "untuk keterbacaan visual; `active_time / 60000` → `active_time_minutes` "
                "(konversi empiris dengan catatan keterbatasan).\n"
                "- **Fitur Kalender & Siklus:** Ekstraksi `day_of_week`, `is_weekend`, "
                "bulan, dan kuartal untuk perbandingan ritme kerja vs akhir pekan.\n"
                "- **Statistik Sirkular:** Pergeseran jam tidur lintas tengah malam "
                "(`hours < 12 + 24`) agar rata-rata jam tidur tidak bias.\n"
                "- **Normalisasi/Scaling Model:** Tidak di-fit pada file CSV penuh "
                "(`preprocessing_fitted: false` pada `transformation_summary.json`) "
                "untuk mencegah *data leakage*; `SimpleImputer(median)` dan `StandardScaler` "
                "di-fit khusus di dalam `Pipeline` pada 335 data latih kronologis di Tahap 9."
            )
    elif tab.startswith("7.2"):
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Fitur Hasil": "duration_h",
                        "Rumus / Teknik": "sleep_duration_minutes / 60.0",
                        "Tujuan": "Visualisasi & acuan 7 jam tidur",
                    },
                    {
                        "Fitur Hasil": "active_time_minutes*",
                        "Rumus / Teknik": "active_time / 60000 (empiris)",
                        "Tujuan": "Durasi aktif harian dalam menit",
                    },
                    {
                        "Fitur Hasil": "weekday / is_weekend",
                        "Rumus / Teknik": "Ekstraksi atribut kalender dari date",
                        "Tujuan": "Segmentasi hari kerja vs akhir pekan",
                    },
                    {
                        "Fitur Hasil": "rolling_7d",
                        "Rumus / Teknik": "Rata-rata bergerak 7 hari (min_periods=1)",
                        "Tujuan": "Menghaluskan fluktuasi tren harian",
                    },
                    {
                        "Fitur Hasil": "Kuartil Aktivitas (Q1–Q4)",
                        "Rumus / Teknik": "pd.qcut(q=4) pada pasangan valid",
                        "Tujuan": "Eksplorasi non-linear aktivitas vs tidur",
                    },
                ]
            ),
            alt="Daftar transformasi dan feature engineering yang benar-benar dilakukan",
        )
    else:
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Artefak": "Sebelum Transformasi (Merged)",
                        "Berkas": "data_processed/samsung_health_merged.csv",
                        "Dimensi": "740 baris × 12 kolom",
                    },
                    {
                        "Artefak": "Sesudah Transformasi (EDA)",
                        "Berkas": "data_transformed/samsung_health_eda.csv",
                        "Dimensi": "740 baris × 22 kolom",
                    },
                    {
                        "Artefak": "Rancangan Split Kronologis",
                        "Berkas": "data_transformed/samsung_health_model_split.csv",
                        "Dimensi": "Train 592 (80%) / Test 148 (20%) — belum di-fit",
                    },
                ]
            ),
            alt="Dokumentasi dimensi dataset sebelum dan sesudah konstruksi",
        )


# =============================================================================
# TAHAP 8: MENENTUKAN LABEL DATA
# =============================================================================
def _load_model_results() -> dict:
    """Load validated model benchmark results from reports/focused_analysis/model_results.json."""
    import json
    from pathlib import Path

    path = (
        Path(__file__).resolve().parents[2]
        / "reports"
        / "focused_analysis"
        / "model_results.json"
    )
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def render_stage_8() -> None:
    """8. Menentukan Label Data (8.1 & 8.2)."""
    _stage_header(
        8,
        "Penetapan target regresi `sleep_duration_minutes` dan laporan kelengkapan label.",
    )
    if not _require_active_dataset():
        return
    res = _load_model_results()
    tab = render_tabs(
        [
            "8.1 Melakukan Pelabelan Data",
            "8.2 Laporan Hasil Pelabelan Data",
        ],
        key="stage8_tab",
        default="8.1 Melakukan Pelabelan Data",
        label="Sub-tahap Menentukan Label Data",
    )

    if tab.startswith("8.1"):
        with render_content_panel(
            "Pendekatan Pelabelan Supervised Regression",
            icon=":material/label_important:",
        ):
            st.markdown(
                "- **Target Variable (`y`):** `sleep_duration_minutes` "
                "(variabel kontinu dalam menit).\n"
                "- **Sumber Label:** Nilai durasi tidur tersimpan dari sesi utama harian pada "
                "`data_processed/samsung_health_merged.csv`.\n"
                "- **Aturan Non-Imputasi Target:** Hanya observasi dengan target valid "
                "(**419 baris**) yang digunakan sebagai sampel berlabel; 321 baris tanpa target "
                "tidak diimputasi dan tidak diberi label sintetis.\n"
                "- **Pencegahan Leakage:** Fitur prediktor dibatasi pada nilai lag hari sebelumnya "
                "(`shift(1)`), rata-rata bergerak 7 hari sebelum sesi, dan atribut kalender."
            )
    else:
        metric_cards(
            [
                KPIItem(
                    "Total sampel berlabel",
                    str(res.get("total_labeled", 419)),
                    "56,62% dari 740 hari",
                ),
                KPIItem("Baris tanpa target", "321", "43,38% (tidak diimputasi)"),
                KPIItem(
                    "Train set (80% kronologis)",
                    str(res.get("train_samples", 335)),
                    "25/09/2025 s.d. 25/08/2026",
                ),
                KPIItem(
                    "Test set (20% kronologis)",
                    str(res.get("test_samples", 84)),
                    "26/08/2026 s.d. 18/11/2026",
                ),
            ]
        )
        render_alert(
            "Data berlabel siap digunakan untuk **benchmark pemodelan regresi kronologis** "
            "dengan tetap mencatat keterbatasan sumber data N = 1 dan konversi empiris "
            "`active_time_minutes`.",
            title="Kesiapan Data Pemodelan",
            kind="info",
            icon=":material/check_circle:",
        )


_MODEL_FEATURE_LABELS: dict[str, str] = {
    "prev_step_count": "Langkah H-1",
    "prev_active_time_minutes": "Waktu Aktif H-1 (mnt)",
    "prev_sleep_duration_minutes": "Durasi Tidur H-1 (mnt)",
    "rolling_7d_steps": "Rata-rata Langkah 7 Hari",
    "rolling_7d_sleep": "Rata-rata Tidur 7 Hari",
    "day_of_week_num": "Hari dalam Minggu",
    "is_weekend_int": "Akhir Pekan (0/1)",
}


def _render_train_vs_test_mae_chart(metrics: list[dict]) -> None:
    """Render grouped bar chart comparing Train MAE vs Test MAE using Altair global style."""
    rows = []
    for m in metrics:
        rows.append({"Model": m["Model"], "Split": "Train MAE", "MAE": m["Train MAE (menit)"]})
        rows.append({"Model": m["Model"], "Split": "Test MAE", "MAE": m["Test MAE (menit)"]})
    chart_df = pd.DataFrame(rows)

    with st.container(border=True):
        section_header(
            "Hasil Pelatihan: Train MAE vs Test MAE",
            "Perbandingan galat latih dan uji (menit) untuk memantau generalisasi model.",
            icon=":material/bar_chart:",
        )
        chart = (
            alt.Chart(chart_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Model:N", title="", axis=alt.Axis(labelAngle=0)),
                xOffset=alt.XOffset("Split:N"),
                y=alt.Y("MAE:Q", title="MAE (menit) — lebih rendah lebih baik"),
                color=alt.Color(
                    "Split:N",
                    scale=alt.Scale(
                        domain=["Train MAE", "Test MAE"],
                        range=[PALETTE["cyan"], PALETTE["indigo"]],
                    ),
                    legend=alt.Legend(orient="bottom", title=""),
                ),
                tooltip=[
                    alt.Tooltip("Model:N", title="Model"),
                    alt.Tooltip("Split:N", title="Metrik"),
                    alt.Tooltip("MAE:Q", title="MAE (menit)", format=".2f"),
                ],
            )
        )
        show_altair_chart(
            chart, "Perbandingan Train MAE vs Test MAE antar model regresi", height=320
        )


def _render_test_error_and_r2_charts(metrics: list[dict]) -> None:
    """Render side-by-side Test MAE/RMSE and Test R2 charts using Altair global style."""
    err_rows = []
    r2_rows = []
    for m in metrics:
        err_rows.append({"Model": m["Model"], "Metrik": "Test MAE", "Menit": m["Test MAE (menit)"]})
        err_rows.append(
            {"Model": m["Model"], "Metrik": "Test RMSE", "Menit": m["Test RMSE (menit)"]}
        )
        r2_val = m["Test R2"]
        r2_rows.append(
            {
                "Model": m["Model"],
                "Test R2": r2_val,
                "Arah": "Positif" if r2_val >= 0 else "Negatif",
            }
        )
    err_df = pd.DataFrame(err_rows)
    r2_df = pd.DataFrame(r2_rows)

    col_left, col_right = st.columns(2)
    with col_left, st.container(border=True):
        section_header(
            "Perbandingan Error Uji (MAE & RMSE)",
            "Galat prediksi pada test set kronologis (menit).",
            icon=":material/bar_chart:",
        )
        fig_err = (
            alt.Chart(err_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Model:N", title="", axis=alt.Axis(labelAngle=-12)),
                xOffset=alt.XOffset("Metrik:N"),
                y=alt.Y("Menit:Q", title="Error (menit)"),
                color=alt.Color(
                    "Metrik:N",
                    scale=alt.Scale(
                        domain=["Test MAE", "Test RMSE"],
                        range=[PALETTE["indigo"], PALETTE["cyan"]],
                    ),
                    legend=alt.Legend(orient="bottom", title=""),
                ),
                tooltip=[
                    alt.Tooltip("Model:N", title="Model"),
                    alt.Tooltip("Metrik:N", title="Metrik"),
                    alt.Tooltip("Menit:Q", title="Nilai (menit)", format=".2f"),
                ],
            )
        )
        show_altair_chart(fig_err, "Perbandingan Test MAE dan Test RMSE antar model", height=320)

    with col_right, st.container(border=True):
        section_header(
            "Koefisien Determinasi (Test R²)",
            "Proporsi varians durasi tidur yang dijelaskan model.",
            icon=":material/insights:",
        )
        bars_r2 = (
            alt.Chart(r2_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Model:N", title="", axis=alt.Axis(labelAngle=-12)),
                y=alt.Y("Test R2:Q", title="Test R² (lebih tinggi lebih baik)"),
                color=alt.Color(
                    "Arah:N",
                    scale=alt.Scale(
                        domain=["Positif", "Negatif"],
                        range=[PALETTE["indigo"], PALETTE["rose"]],
                    ),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("Model:N", title="Model"),
                    alt.Tooltip("Test R2:Q", title="Test R²", format="+.4f"),
                ],
            )
        )
        zero_rule = (
            alt.Chart(pd.DataFrame({"y": [0]}))
            .mark_rule(strokeDash=[4, 4], color=PALETTE["amber"])
            .encode(y="y:Q")
        )
        show_altair_chart(
            bars_r2 + zero_rule, "Perbandingan Test R2 antar model regresi", height=320
        )


def _render_feature_interpretation_charts(
    rf_imp: dict[str, float], lr_coef: dict[str, float]
) -> None:
    """Render side-by-side RF Feature Importance and LR Coefficients using Altair global style."""
    col_left, col_right = st.columns(2)
    with col_left, st.container(border=True):
        section_header(
            "Feature Importance — RandomForest",
            "Kontribusi relatif 7 fitur historis bebas leakage.",
            icon=":material/tune:",
        )
        if rf_imp:
            rf_df = pd.DataFrame(
                [
                    {"Fitur": _MODEL_FEATURE_LABELS.get(k, k), "Importance": v}
                    for k, v in rf_imp.items()
                ]
            )
            fig_rf = (
                alt.Chart(rf_df)
                .mark_bar(
                    color=PALETTE["indigo"],
                    cornerRadiusTopRight=4,
                    cornerRadiusBottomRight=4,
                )
                .encode(
                    x=alt.X("Importance:Q", title="Importance Score"),
                    y=alt.Y("Fitur:N", sort="-x", title=""),
                    tooltip=[
                        alt.Tooltip("Fitur:N", title="Fitur"),
                        alt.Tooltip("Importance:Q", title="Importance", format=".4f"),
                    ],
                )
            )
            show_altair_chart(
                fig_rf, "Grafik Feature Importance RandomForestRegressor", height=320
            )

    with col_right, st.container(border=True):
        section_header(
            "Koefisien Terstandarisasi — LinearRegression",
            "Arah dan besar pengaruh tiap fitur (menit per 1 SD).",
            icon=":material/show_chart:",
        )
        if lr_coef:
            lr_df = pd.DataFrame(
                [
                    {
                        "Fitur": _MODEL_FEATURE_LABELS.get(k, k),
                        "Koefisien": v,
                        "Arah": "Positif" if v >= 0 else "Negatif",
                    }
                    for k, v in lr_coef.items()
                ]
            )
            bars_lr = (
                alt.Chart(lr_df)
                .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                .encode(
                    x=alt.X("Koefisien:Q", title="Koefisien (menit / 1 SD)"),
                    y=alt.Y("Fitur:N", sort="-x", title=""),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Positif", "Negatif"],
                            range=[PALETTE["cyan"], PALETTE["rose"]],
                        ),
                        legend=None,
                    ),
                    tooltip=[
                        alt.Tooltip("Fitur:N", title="Fitur"),
                        alt.Tooltip("Koefisien:Q", title="Koefisien (mnt/SD)", format="+.2f"),
                    ],
                )
            )
            zero_x = (
                alt.Chart(pd.DataFrame({"x": [0]}))
                .mark_rule(strokeDash=[4, 4], color=PALETTE["amber"])
                .encode(x="x:Q")
            )
            show_altair_chart(
                bars_lr + zero_x,
                "Grafik Koefisien Terstandarisasi LinearRegression",
                height=320,
            )


# =============================================================================
# TAHAP 9: MEMBANGUN MODEL
# =============================================================================
def render_stage_9() -> None:
    """9. Membangun Model (9.1 & 9.2)."""
    _stage_header(
        9,
        "Konfigurasi parameter 2 model regresi (`LinearRegression` & `RandomForestRegressor`) "
        "dibanding baseline `DummyRegressor`.",
    )
    if not _require_active_dataset():
        return
    res = _load_model_results()
    metrics = res.get("metrics", [])
    tab = render_tabs(
        [
            "9.1 Menyiapkan Parameter Model",
            "9.2 Menggunakan Tools Pemodelan",
        ],
        key="stage9_tab",
        default="9.1 Menyiapkan Parameter Model",
        label="Sub-tahap Membangun Model",
    )

    if tab.startswith("9.1"):
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Algoritma": "DummyRegressor (Baseline Median)",
                        "Parameter Utama": "strategy='median'",
                        "Split Kronologis": "80% Train (335) / 20% Test (84)",
                        "Status": "COMPLETED",
                    },
                    {
                        "Algoritma": "LinearRegression (Model 1)",
                        "Parameter Utama": "SimpleImputer(median) + StandardScaler + OLS",
                        "Split Kronologis": "80% Train (335) / 20% Test (84)",
                        "Status": "COMPLETED",
                    },
                    {
                        "Algoritma": "RandomForestRegressor (Model 2)",
                        "Parameter Utama": (
                            "n_estimators=200, max_depth=6, "
                            "min_samples_leaf=5, random_state=42"
                        ),
                        "Split Kronologis": "80% Train (335) / 20% Test (84)",
                        "Status": "COMPLETED",
                    },
                ]
            ),
            alt="Konfigurasi parameter model regresi yang dilatih",
        )
        st.caption(
            f"**Fitur Input (7 fitur bebas leakage):** `{', '.join(res.get('features', []))}`"
        )
        if metrics:
            _render_train_vs_test_mae_chart(metrics)
    else:
        with render_content_panel(
            "Tools, Pipeline & Eksekusi Training", icon=":material/terminal:"
        ):
            st.markdown(
                "- **Tools & Library:** Python 3.11, `scikit-learn` (`Pipeline`, `SimpleImputer`, "
                "`StandardScaler`, `DummyRegressor`, `LinearRegression`, `RandomForestRegressor`), "
                "`pandas`, `numpy`, `matplotlib`.\n"
                "- **Notebook Eksekusi:** `notebooks/samsung_health_modeling.ipynb` "
                "(seluruh 5 sel kode telah dieksekusi dengan output lengkap).\n"
                "- **Artefak Output:** `reports/focused_analysis/model_results.json` dan "
                "`artifacts/modeling/model_evaluation_comparison.png`."
            )
        rf_imp = res.get("rf_feature_importance", {})
        lr_coef = res.get("lr_standardized_coef", {})
        if rf_imp or lr_coef:
            _render_feature_interpretation_charts(rf_imp, lr_coef)


# =============================================================================
# TAHAP 10: MENGEVALUASI HASIL PEMODELAN
# =============================================================================
def render_stage_10() -> None:
    """10. Mengevaluasi Hasil Pemodelan (10.1 & 10.2)."""
    _stage_header(
        10,
        "Hasil inferensi pada test set kronologis (n = 84) dan perbandingan metrik "
        "MAE, RMSE, serta R².",
    )
    if not _require_active_dataset():
        return
    res = _load_model_results()
    tab = render_tabs(
        [
            "10.1 Menggunakan Model pada Data",
            "10.2 Menilai Hasil Pemodelan",
        ],
        key="stage10_tab",
        default="10.2 Menilai Hasil Pemodelan",
        label="Sub-tahap Mengevaluasi Hasil Pemodelan",
    )

    if tab.startswith("10.1"):
        test_range = res.get("test_date_range", ["2026-08-26", "2026-11-18"])
        with render_content_panel(
            "Penerapan Model pada Data Uji Kronologis", icon=":material/model_training:"
        ):
            st.markdown(
                f"- **Periode Uji (Holdout 20%):** `{format_date_dmy(test_range[0])}` s.d. "
                f"`{format_date_dmy(test_range[1])}` "
                f"(**{res.get('test_samples', 84)} observasi**).\n"
                "- Seluruh transformasi (`SimpleImputer` & `StandardScaler`) hanya di-fit "
                "pada 335 observasi latih, lalu diterapkan untuk memprediksi 84 observasi uji.\n"
                "- **Fitur Paling Berpengaruh (RandomForestRegressor):** `rolling_7d_sleep` "
                "(0,2369), `rolling_7d_steps` (0,1898), dan `prev_sleep_duration_minutes` (0,1571)."
            )
        rf_imp = res.get("rf_feature_importance", {})
        lr_coef = res.get("lr_standardized_coef", {})
        if rf_imp or lr_coef:
            _render_feature_interpretation_charts(rf_imp, lr_coef)
        if rf_imp:
            imp_df = pd.DataFrame(
                [
                    {"Fitur": k, "RF Importance": v}
                    for k, v in sorted(rf_imp.items(), key=lambda x: -x[1])
                ]
            )
            render_data_table(imp_df, alt="Tabel feature importance RandomForestRegressor")
    else:
        metrics = res.get("metrics", [])
        if metrics:
            _render_test_error_and_r2_charts(metrics)
            render_data_table(
                pd.DataFrame(metrics),
                alt="Perbandingan metrik evaluasi MAE, RMSE, dan R² pada test set kronologis",
            )
        render_alert(
            "**Interpretasi Hasil:** Kedua model (`LinearRegression` dengan Test MAE "
            "**72,28 menit**, R² **0,0859**; dan `RandomForestRegressor` dengan Test MAE "
            "**73,95 menit**, R² **0,0108**) berhasil mengungguli baseline `DummyRegressor` "
            "(Test MAE **75,81 menit**, R² **-0,0355**). Nilai R² yang modest wajar pada data "
            "tidur personal (N = 1) karena faktor eksternal di luar pencatatan HP "
            "(stres, kafein, jadwal) tidak tercatat.",
            title="Kesimpulan Evaluasi Pemodelan",
            kind="info",
            icon=":material/insights:",
        )
