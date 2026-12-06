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
from sot import (
    CANONICAL_AUDIT_FACTS,
    CANONICAL_DATA_DICTIONARY,
    STAGE_BY_NUMBER,
    compute_descriptive_table,
    compute_quality_audit,
)
from ui_components import (
    KPIItem,
    render_alert,
    render_content_panel,
    render_data_table,
)
from ui_components import render_tabs as _ui_render_tabs


def render_tabs(options, *, key: str, default: str | None = None, label: str = "") -> str:
    """Delegate to external left-rail tab selection when embedded in AdminCN detail layout."""
    ext = st.session_state.get("_external_stage_tab")
    if ext is not None and any(opt.startswith(ext.split(" ", 1)[0]) for opt in options):
        for opt in options:
            if opt.startswith(ext.split(" ", 1)[0]):
                return opt
    return _ui_render_tabs(options, key=key, default=default, label=label)


def _stage_header(stage_num: int, subtitle: str) -> None:
    """Render standardized page header + explicit academic stage status badge."""
    if st.session_state.get("_suppress_stage_header", False):
        return
    import html
    import re

    from common import has_active_real_data
    from theme.tokens import get_color_tokens

    info = STAGE_BY_NUMBER[stage_num]
    setup(info.title, subtitle)
    if has_uploaded_dataset():
        render_alert(
            "Konten dan status tahapan ini mendokumentasikan pekerjaan pada dataset "
            "kanonik proyek; hasilnya tidak dihitung ulang dari CSV yang sedang diunggah. "
            "Gunakan halaman analisis untuk hasil dinamis file aktif.",
            title="Dokumentasi proyek kanonik",
            kind="info",
            icon=":material/info:",
        )
    if not has_active_real_data():
        return
    colors = get_color_tokens()
    status_upper = info.status.upper()
    if status_upper == "COMPLETED":
        pill_cls = "si-ref-status-completed"
        icon_color = colors.success
        icon_svg = '<path d="M5 13l4 4L19 7"></path>'
    elif "PARTIAL" in status_upper:
        pill_cls = "si-ref-status-partial"
        icon_color = colors.warning
        icon_svg = (
            '<circle cx="12" cy="12" r="10"></circle>'
            '<line x1="12" y1="8" x2="12" y2="12"></line>'
            '<line x1="12" y1="16" x2="12.01" y2="16"></line>'
        )
    else:
        pill_cls = "si-ref-status-other"
        icon_color = colors.text_muted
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
          <span style="color:{colors.text_muted};">•</span>
          <span>
            <strong style="color:{colors.text_primary};font-weight:500;">
              Bukti &amp; Sumber:
            </strong>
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
        from theme.tokens import get_color_tokens

        colors = get_color_tokens()
        flag_img = _svg_icon_img(
            '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"></path>'
            '<line x1="4" x2="4" y1="22" y2="15"></line>',
            color=colors.primary,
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
                colors.primary,
                '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>',
                "Latar Belakang",
                "Samsung Health merekam aktivitas fisik dan tidur secara berkala, namun "
                "catatan mentah yang tersebar per hari/sesi sulit dibaca utuh.",
            ),
            (
                "si-ref-icon-amber",
                colors.warning,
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
                colors.success,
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
                colors.violet,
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
            color=colors.primary,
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
        train_n = int(CANONICAL_AUDIT_FACTS["approved_training_samples"])
        total_pairs = int(CANONICAL_AUDIT_FACTS["verified_temporal_pairs"])
        test_n = max(total_pairs - train_n, 0)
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
                            "Status": str(CANONICAL_AUDIT_FACTS["model_readiness"]),
                            "Metode Aktual": (
                                "DummyRegressor (baseline), LinearRegression, & "
                                "RandomForestRegressor (split kronologis 80/20: "
                                f"{train_n} train / {test_n} test)."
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
        with render_content_panel(
            "Kebutuhan Variabel & Cakupan Temporal", icon=":material/checklist:"
        ):
            st.markdown(
                "- **Sumber Data:** Ekspor personal Samsung Health (satu individu, N = 1).\n"
                "- **Variabel Tidur:** `sleep_duration_minutes`, `sleep_interval_minutes`, "
                "`sleep_start_local`, `sleep_end_local`, `bedtime_hour`, `wake_hour`, "
                "`secondary_sleep_session_count`.\n"
                "- **Variabel Aktivitas Fisik:** `step_count` dan `active_time_minutes`.\n"
                "- **Konteks Kalender:** `date`, `day_of_week`, `is_weekend`.\n"
                "- **Periode Pengumpulan:** Cakupan penuh "
                f"**{CANONICAL_AUDIT_FACTS['full_period_label']}** "
                f"({CANONICAL_AUDIT_FACTS['full_rows']} hari kalender); Periode analisis utama "
                f"**{CANONICAL_AUDIT_FACTS['main_period_label']}** "
                f"({CANONICAL_AUDIT_FACTS['main_rows']} hari kalender dengan cakupan "
                "tidur konsisten)."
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
        section_header(
            "Skema Mentah Samsung Health",
            "Entitas mentah yang diekstrak sebelum integrasi harian "
            "(kamus 12 atribut kanonik berada di Tahap 5).",
            icon=":material/schema:",
        )
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Entitas Sumber": "com.samsung.shealth.sleep",
                        "Kolom Mentah Utama": "start_time, end_time, time_offset, sleep_duration",
                        "Granularitas": "Per sesi tidur",
                        "Catatan Konversi": (
                            "Konversi cap waktu ke Asia/Jakarta & seleksi 1 sesi utama/hari."
                        ),
                    },
                    {
                        "Entitas Sumber": "com.samsung.shealth.activity.day_summary",
                        "Kolom Mentah Utama": "day_time, step_count, active_time",
                        "Granularitas": "Ringkasan harian",
                        "Catatan Konversi": (
                            "active_time_minutes = active_time / 60000 (konversi empiris*)."
                        ),
                    },
                ]
            ),
            alt="Ringkasan skema mentah ekspor Samsung Health",
        )
        with render_content_panel("Proses Pengambilan & Privasi Data", icon=":material/download:"):
            st.markdown(
                f"- **Format & Lokasi Kanonik:** `{CANONICAL_AUDIT_FACTS['source_file']}` "
                f"({CANONICAL_AUDIT_FACTS['full_rows']} baris × "
                f"{CANONICAL_AUDIT_FACTS['full_cols']} kolom).\n"
                "- **Catatan Privasi & Audit:** Direktori ekspor mentah `samsunghealth_*` "
                "disimpan lokal (diabaikan oleh `.gitignore`) dan tidak dipublikasikan. "
                "Metadata singkat dataset aktif dapat dilihat pada panel **Informasi Dataset** "
                "di halaman *Ringkasan Eksekutif*."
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
                f"- **Hasil Integrasi:** {CANONICAL_AUDIT_FACTS['full_rows']} "
                "baris kalender berurutan (0 duplikasi tanggal), "
                f"{CANONICAL_AUDIT_FACTS['cleaned_sleep_sessions']} sesi tidur kandidat, "
                f"{CANONICAL_AUDIT_FACTS['full_sleep_duration_valid']} "
                "nilai `sleep_duration_minutes` terisi, "
                f"dan {CANONICAL_AUDIT_FACTS['full_sleep_duration_missing']} kosong."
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
            "Ringkasan statistik deskriptif variabel utama (mengikuti filter periode aktif).",
            icon=":material/table_chart:",
        )
        desc_df = compute_descriptive_table(df)
        render_data_table(desc_df, alt="Tabel statistik deskriptif kanonik")

        render_alert(
            "Untuk menghindari duplikasi, visualisasi interaktif lengkap disajikan terpisah "
            "pada menu **Hasil Analisis Pola** di sidebar:\n"
            "- **Pola & Konsistensi Tidur:** distribusi durasi, jam tidur/bangun, hari kerja vs "
            "akhir pekan, dan tren mingguan.\n"
            "- **Pola Aktivitas Fisik:** tren langkah & waktu aktif, histogram, serta variasi "
            "mingguan.\n"
            "- **Hubungan Aktivitas & Tidur:** scatter plot, korelasi Pearson/Spearman, kuartil "
            "aktivitas, dan pemisahan hari kerja vs akhir pekan.",
            title="Visualisasi Lengkap Tersedia di Menu Utama",
            kind="info",
            icon=":material/insights:",
        )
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
                f"({CANONICAL_AUDIT_FACTS['main_rows']} hari) vs Dataset Penuh "
                f"({CANONICAL_AUDIT_FACTS['full_rows']} hari) tanpa melakukan imputasi buatan."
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
        full_rows = int(CANONICAL_AUDIT_FACTS["full_rows"])
        full_missing = int(CANONICAL_AUDIT_FACTS["full_sleep_duration_missing"])
        full_missing_pct = (full_missing / full_rows * 100.0) if full_rows else 0.0
        with render_content_panel(
            "Rekomendasi Penanganan Kelengkapan Data", icon=":material/recommend:"
        ):
            st.markdown(
                f"- **Variabel Belum Lengkap:** Pada dataset penuh kanonik ({full_rows} hari), "
                f"`sleep_duration_minutes` kosong pada **{full_missing} hari** "
                f"({full_missing_pct:.2f}%), "
                "dan `sleep_start_local`/`sleep_end_local` kosong pada **91 hari**. "
                f"Pada periode utama ({CANONICAL_AUDIT_FACTS['main_rows']} hari), hanya "
                f"**{CANONICAL_AUDIT_FACTS['main_sleep_duration_missing']} hari** kosong "
                f"(`{CANONICAL_AUDIT_FACTS['main_missing_date']}`).\n"
                "- **Penyebab Missing Values:** Hari sebelum pencatatan tidur konsisten dimulai "
                "(pra-Okt 2025) serta sesi yang tidak memiliki nilai durasi tersimpan.\n"
                "- **Keputusan Non-Imputasi:** Nilai hilang **tidak diimputasi** "
                "(tidak diisi mean/median/nol) karena tidak ada dasar metodologis untuk "
                "mengasumsikan durasi tidur pada hari tanpa rekaman.\n"
                "- **Aturan Outlier & Validasi:** Nilai ekstrem langkah "
                f"({CANONICAL_AUDIT_FACTS['main_step_outliers_iqr']} hari pada periode utama, "
                "aturan 1,5×IQR) dan hari 0 langkah dipertahankan secara non-destruktif.\n"
                "- **Kelayakan Data:** Layak untuk **analisis deskriptif & eksploratif** "
                f"(terutama Periode Utama {CANONICAL_AUDIT_FACTS['main_rows']} hari) serta "
                "benchmark regresi eksploratif dengan mitigasi *lag* H-1 (`prior_activity_dates`), "
                "dengan tetap mencatat keterbatasan batas agregasi temporal sumber mentah."
            )


# =============================================================================
# TAHAP 5: MENENTUKAN OBJEK DATA
# =============================================================================
def render_stage_5() -> None:
    """5. Menentukan Objek Data (5.1 & 5.2)."""
    _stage_header(
        5,
        "Kriteria seleksi baris/kolom, daftar fitur dipilih vs dibuang beserta justifikasinya, "
        "dan kamus atribut kanonik.",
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
            dataset_status = str(CANONICAL_AUDIT_FACTS["source_file"])

        with render_content_panel("Kriteria Seleksi Baris & Kolom", icon=":material/rule:"):
            st.markdown(
                f"- **Sumber Dataset Aktif:** {source_label} — **{total_rows} hari kalender** "
                f"({start_str} – {end_str}), **{total_cols} kolom**, dengan "
                f"**{valid_sleep_full} hari tidur valid** ({sleep_pct_full:.2f}%).\n"
                "- **Kriteria Seleksi Baris (Inklusi):** 1 baris mewakili 1 tanggal kalender unik; "
                "untuk statistik tidur dan pemodelan, hanya observasi dengan "
                "`sleep_duration_minutes` terisi yang diikutsertakan.\n"
                "- **Kriteria Seleksi Baris (Eksklusi):** Baris tanpa durasi tidur tidak "
                "dimasukkan ke perhitungan durasi tidur/target, tetapi tetap dipertahankan di "
                "indeks kalender demi kontinuitas deret waktu.\n"
                "- **Kriteria Seleksi Kolom:** Hanya atribut yang relevan dengan pola tidur, "
                "aktivitas fisik, dan konteks kalender yang dipertahankan; metadata sistem "
                "ekspor mentah dibuang.\n"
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
            "Keputusan Seleksi Fitur: Dipilih vs Dibuang / Dibatasi",
            "Justifikasi inklusi dan eksklusi atribut untuk analisis EDA dan pemodelan.",
            icon=":material/filter_list:",
        )
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Kelompok Fitur": "`date`",
                        "Keputusan": "Dipilih (Kunci)",
                        "Justifikasi": (
                            "Indeks kalender harian unik untuk integrasi dan pengurutan kronologis."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`sleep_duration_minutes`",
                        "Keputusan": "Dipilih (Target / Utama)",
                        "Justifikasi": (
                            "Variabel tidur utama untuk analisis deskriptif dan target regresi."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`step_count`, `active_time_minutes`",
                        "Keputusan": "Dipilih (Aktivitas)",
                        "Justifikasi": (
                            "Indikator utama aktivitas fisik harian (digunakan via lag H-1 "
                            "pada pemodelan)."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`bedtime_hour`, `wake_hour`",
                        "Keputusan": "Dipilih (EDA Ritme)",
                        "Justifikasi": (
                            "Diperlukan untuk analisis konsistensi jadwal tidur–bangun sirkular."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`day_of_week`, `is_weekend`",
                        "Keputusan": "Dipilih (Kalender)",
                        "Justifikasi": (
                            "Membedakan rutinitas hari kerja vs akhir pekan secara eksplisit."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`sleep_interval_minutes`",
                        "Keputusan": "Dibuang dari Prediktor",
                        "Justifikasi": (
                            "Selisih langsung waktu mulai–selesai sesi tidur yang sama; "
                            "berisiko data leakage jika dijadikan fitur model."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`sleep_start_local`, `sleep_end_local`",
                        "Keputusan": "Dibuang dari Prediktor",
                        "Justifikasi": (
                            "Timestamp teks sesi berjalan; hanya untuk konteks jadwal, "
                            "bukan prediktor prospektif."
                        ),
                    },
                    {
                        "Kelompok Fitur": "`secondary_sleep_session_count`",
                        "Keputusan": "Dibatasi (Metadata)",
                        "Justifikasi": (
                            "Penanda sesi tidur tambahan per hari; bukan variabel prediktor utama."
                        ),
                    },
                    {
                        "Kelompok Fitur": "Metadata mentah (`datauuid`, `pkg_name`, `deviceuuid`)",
                        "Keputusan": "Dibuang saat Ekstraksi",
                        "Justifikasi": (
                            "Tidak bernilai analitis dan berisiko mengekspos identitas perangkat "
                            "(privasi N = 1)."
                        ),
                    },
                ]
            ),
            alt="Daftar fitur yang dipilih vs dibuang beserta justifikasinya",
        )
        section_header(
            f"Kamus Atribut Kanonik ({len(CANONICAL_DATA_DICTIONARY)} Kolom)",
            "Satu-satunya kamus data kanonik di aplikasi "
            "(digunakan sebagai rujukan seluruh tahap).",
            icon=":material/dictionary:",
        )
        render_data_table(
            pd.DataFrame(CANONICAL_DATA_DICTIONARY),
            alt="Kamus atribut dataset kanonik",
        )


# =============================================================================
# TAHAP 6: MEMBERSIHKAN DATA
# =============================================================================
def render_stage_6() -> None:
    """6. Membersihkan Data (6.1 & 6.2)."""
    _stage_header(
        6,
        "Penanganan missing values, duplikat, anomali/outlier, serta ringkasan perubahan "
        "sebelum vs sesudah pembersihan.",
    )
    if not _require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    counts, _ = compute_quality_audit(df)
    raw_sessions = int(CANONICAL_AUDIT_FACTS["raw_sleep_sessions_historical"])
    clean_sessions = int(CANONICAL_AUDIT_FACTS["cleaned_sleep_sessions"])
    quarantined_sessions = max(raw_sessions - clean_sessions, 0)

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
                        "Tindakan Pembersihan": (
                            f"Dipertahankan sebagai NaN ({counts['missing_sleep']} hari pada "
                            "filter aktif); 0 imputasi dilakukan agar tidak menciptakan durasi "
                            "tidur sintetis."
                        ),
                        "Implementasi Kode": "src/samsung_health/merged.py",
                    },
                    {
                        "Aspek Cleaning": "Duplikasi Tanggal",
                        "Tindakan Pembersihan": (
                            "Validasi ketat menolak tanggal duplikat pada ringkasan harian "
                            f"(hasil aktif: {counts['dup_dates']} duplikat)."
                        ),
                        "Implementasi Kode": "src/samsung_health/merged.py",
                    },
                    {
                        "Aspek Cleaning": "Anomali Overlap Sesi Tidur",
                        "Tindakan Pembersihan": (
                            f"Record sesi tidur tumpang-tindih dikarantina ({raw_sessions} → "
                            f"{clean_sessions} sesi kandidat; {quarantined_sessions} dikarantina)."
                        ),
                        "Implementasi Kode": "src/samsung_health/sleep.py",
                    },
                    {
                        "Aspek Cleaning": "Normalisasi Format & Rentang",
                        "Tindakan Pembersihan": (
                            "Parsing tanggal dd/mm/yyyy, konversi numerik eksplisit, konversi "
                            "UTC → Asia/Jakarta, serta verifikasi rentang fisiologis "
                            f"({counts['out_of_range_sleep']} di luar 0–1440 mnt; "
                            f"{counts['neg_activity']} aktivitas negatif)."
                        ),
                        "Implementasi Kode": "dashboard/common.py & sleep.py",
                    },
                    {
                        "Aspek Cleaning": "Outlier & Hari 0 Langkah",
                        "Tindakan Pembersihan": (
                            f"{counts['step_outliers']} outlier langkah (1,5×IQR) dan "
                            f"{counts['zero_steps']} hari 0 langkah ditandai secara non-destruktif "
                            "tanpa penghapusan."
                        ),
                        "Implementasi Kode": "dashboard/sot.py (non-destruktif)",
                    },
                ]
            ),
            alt="Ringkasan tindakan pembersihan data aktual",
        )
    else:
        metric_cards(
            [
                KPIItem("Sesi sebelum cleaning", str(raw_sessions), "ekspor historis"),
                KPIItem(
                    "Sesi sesudah cleaning",
                    str(clean_sessions),
                    f"{quarantined_sessions} overlap dikarantina",
                ),
                KPIItem("Records diimputasi", "0", "kebijakan non-destruktif"),
                KPIItem(
                    "Outlier dihapus",
                    "0",
                    f"{counts['step_outliers']} flag aktif dipertahankan",
                ),
            ]
        )
        section_header(
            "Ringkasan Perubahan Sebelum vs Sesudah Pembersihan",
            "Perbandingan ringkas kondisi data sebelum dan sesudah aturan cleaning diterapkan "
            "(audit kualitas mentah per pemeriksaan berada di Tahap 4).",
            icon=":material/compare_arrows:",
        )
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Dimensi Perubahan": "Sesi tidur kandidat",
                        "Sebelum Cleaning": f"{raw_sessions} sesi mentah",
                        "Sesudah Cleaning": f"{clean_sessions} sesi bersih",
                        "Ringkasan Dampak": f"{quarantined_sessions} sesi overlap dikarantina",
                    },
                    {
                        "Dimensi Perubahan": "Duplikasi tanggal harian",
                        "Sebelum Cleaning": "Berpotensi ganda saat ekspor",
                        "Sesudah Cleaning": f"{counts['dup_dates']} duplikat (filter aktif)",
                        "Ringkasan Dampak": "Indeks kalender 1 baris = 1 hari terjaga",
                    },
                    {
                        "Dimensi Perubahan": "Missing values tidur",
                        "Sebelum Cleaning": f"{counts['missing_sleep']} baris kosong (aktif)",
                        "Sesudah Cleaning": f"{counts['missing_sleep']} baris NaN (aktif)",
                        "Ringkasan Dampak": "0 imputasi; pemisahan NaN vs 0 dipertahankan",
                    },
                    {
                        "Dimensi Perubahan": "Outlier langkah (1,5×IQR)",
                        "Sebelum Cleaning": f"{counts['step_outliers']} hari ekstrem (aktif)",
                        "Sesudah Cleaning": f"{counts['step_outliers']} hari dipertahankan",
                        "Ringkasan Dampak": "0 baris dihapus; variasi alami tetap utuh",
                    },
                ]
            ),
            alt="Perbandingan ringkas kondisi data sebelum dan sesudah pembersihan",
        )
        with render_content_panel(
            "Rekomendasi Pasca-Pembersihan", icon=":material/task_alt:"
        ):
            st.markdown(
                f"- **Integritas Aktif:** Pada {counts['total_days']} hari kalender aktif, "
                f"tercatat {counts['dup_dates']} duplikasi tanggal, {counts['neg_activity']} "
                f"nilai aktivitas negatif, dan {counts['out_of_range_sleep']} durasi tidur "
                "di luar rentang 0–1440 menit.\n"
                "- **Rekomendasi Tahap Berikutnya:** Pertahankan pemisahan antara nilai kosong "
                "(`NaN`) dan nilai nol (`0`) saat konstruksi fitur; dampingi mean/SD dengan "
                f"median/IQR untuk meredam pengaruh {counts['step_outliers']} hari langkah "
                "ekstrem."
            )


# =============================================================================
# TAHAP 7: MENGKONSTRUKSI DATA
# =============================================================================
def render_stage_7() -> None:
    """7. Mengkonstruksi Data (7.1, 7.2, 7.3)."""
    _stage_header(
        7,
        "Feature engineering (fitur turunan, lag/rolling, encoding temporal) "
        "serta protokol pencegahan data leakage.",
    )
    if not _require_active_dataset():
        return
    full_rows = int(CANONICAL_AUDIT_FACTS["full_rows"])
    full_cols = int(CANONICAL_AUDIT_FACTS["full_cols"])
    eda_cols = int(CANONICAL_AUDIT_FACTS["eda_cols"])
    train_model_n = int(CANONICAL_AUDIT_FACTS["approved_training_samples"])
    split_train_rows = round(full_rows * 0.8)
    split_test_rows = full_rows - split_train_rows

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
            "Strategi Feature Engineering & Pencegahan Data Leakage", icon=":material/tune:"
        ):
            st.markdown(
                "- **Fitur Turunan (EDA):** Konversi `sleep_duration_minutes / 60` → `duration_h` "
                "untuk keterbacaan visual serta `active_time / 60000` → `active_time_minutes` "
                "(konversi empiris dengan catatan keterbatasan).\n"
                "- **Fitur Lag & Rolling Historis:** Pembentukan fitur H-1 (`shift(1)`) dan "
                "rata-rata bergerak 7 hari (`rolling(7)`) hanya menggunakan informasi masa lalu "
                "sebelum sesi tidur target.\n"
                "- **Encoding Temporal & Sirkular:** Ekstraksi `day_of_week_num` (0–6), "
                "`is_weekend_int` (0/1), serta pergeseran sirkular jam tidur lintas tengah malam "
                "(`hours < 12 + 24`) agar rata-rata jadwal tidur tidak bias.\n"
                "- **Pencegahan Data Leakage:** Normalisasi dan imputasi **tidak di-fit** pada "
                "file CSV penuh (`preprocessing_fitted: false` di `transformation_summary.json`); "
                "`SimpleImputer(median)` dan `StandardScaler` hanya di-fit di dalam `Pipeline` "
                f"pada **{train_model_n} data latih kronologis** di Tahap 9."
            )
    elif tab.startswith("7.2"):
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Kategori": "Fitur Turunan (EDA)",
                        "Fitur Hasil": "`duration_h`",
                        "Rumus / Teknik": "`sleep_duration_minutes / 60.0`",
                        "Tujuan": "Visualisasi & acuan durasi 7 jam tidur",
                    },
                    {
                        "Kategori": "Fitur Turunan (EDA)",
                        "Fitur Hasil": "`active_time_minutes*`",
                        "Rumus / Teknik": "`active_time / 60000` (empiris)",
                        "Tujuan": "Durasi aktif harian dalam satuan menit",
                    },
                    {
                        "Kategori": "Fitur Turunan (EDA)",
                        "Fitur Hasil": "Kuartil Aktivitas (Q1–Q4)",
                        "Rumus / Teknik": "`pd.qcut(q=4)` pada pasangan valid",
                        "Tujuan": "Eksplorasi pola non-linear aktivitas vs tidur",
                    },
                    {
                        "Kategori": "Lag & Rolling (Model)",
                        "Fitur Hasil": "`prev_step_count`, `prev_active_time_minutes`",
                        "Rumus / Teknik": "`shift(1)` aktivitas hari sebelumnya (H-1)",
                        "Tujuan": "Prediktor aktivitas bebas leakage temporal",
                    },
                    {
                        "Kategori": "Lag & Rolling (Model)",
                        "Fitur Hasil": "`prev_sleep_duration_minutes`",
                        "Rumus / Teknik": "`shift(1)` durasi tidur malam sebelumnya",
                        "Tujuan": "Menangkap autokorelasi / utang tidur jangka pendek",
                    },
                    {
                        "Kategori": "Lag & Rolling (Model)",
                        "Fitur Hasil": "`rolling_7d_steps`, `rolling_7d_sleep`",
                        "Rumus / Teknik": "Rata-rata bergerak 7 hari sebelum sesi (`shift(1)`)",
                        "Tujuan": "Menghaluskan fluktuasi harian menjadi tren mingguan",
                    },
                    {
                        "Kategori": "Encoding Temporal",
                        "Fitur Hasil": "`day_of_week_num`, `is_weekend_int`",
                        "Rumus / Teknik": "Encoding numerik hari (0–6) & biner akhir pekan (0/1)",
                        "Tujuan": "Representasi numerik pola hari kerja vs akhir pekan",
                    },
                    {
                        "Kategori": "Encoding Sirkular",
                        "Fitur Hasil": "Jam tidur sirkular (EDA)",
                        "Rumus / Teknik": "Pergeseran `hours < 12 + 24` pada `bedtime_hour`",
                        "Tujuan": "Menghitung rata-rata & SD jam tidur lintas tengah malam",
                    },
                ]
            ),
            alt=(
                "Daftar feature engineering aktual: fitur turunan, lag/rolling, "
                "dan encoding temporal"
            ),
        )
    else:
        render_data_table(
            pd.DataFrame(
                [
                    {
                        "Artefak": "Sebelum Transformasi (Merged)",
                        "Berkas": str(CANONICAL_AUDIT_FACTS["source_file"]),
                        "Dimensi": f"{full_rows} baris × {full_cols} kolom",
                        "Catatan Leakage": "Indeks harian mentah; belum ada fitur turunan/lag",
                    },
                    {
                        "Artefak": "Sesudah Transformasi (EDA)",
                        "Berkas": str(CANONICAL_AUDIT_FACTS["eda_file"]),
                        "Dimensi": f"{full_rows} baris × {eda_cols} kolom",
                        "Catatan Leakage": "Khusus eksplorasi visual & statistik deskriptif",
                    },
                    {
                        "Artefak": "Rancangan Split Kronologis",
                        "Berkas": str(CANONICAL_AUDIT_FACTS["split_file"]),
                        "Dimensi": (
                            f"Train {split_train_rows} (80%) / Test {split_test_rows} (20%) "
                            "— belum di-fit"
                        ),
                        "Catatan Leakage": (
                            f"Fit imputer & scaler ditangguhkan ke Pipeline Tahap 9 "
                            f"({train_model_n} train berlabel)"
                        ),
                    },
                ]
            ),
            alt="Dokumentasi dimensi dataset sebelum dan sesudah konstruksi serta kontrol leakage",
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
        "Definisi variabel target `sleep_duration_minutes`, distribusi label, "
        "serta aturan pelabelan dan split temporal.",
    )
    if not _require_active_dataset():
        return
    res = _load_model_results()
    full_df = load_research_dataset()
    total_rows = int(CANONICAL_AUDIT_FACTS["full_rows"])
    total_labeled = int(res.get("total_labeled", 419))
    unlabeled_rows = max(total_rows - total_labeled, 0)
    labeled_pct = (total_labeled / total_rows * 100.0) if total_rows else 0.0
    unlabeled_pct = (unlabeled_rows / total_rows * 100.0) if total_rows else 0.0
    train_n = int(res.get("train_samples", 335))
    test_n = int(res.get("test_samples", 84))
    train_range = res.get("train_date_range", ["2025-09-25", "2026-08-25"])
    test_range = res.get("test_date_range", ["2026-08-26", "2026-11-18"])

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
            "Definisi Target & Aturan Pelabelan Supervised Regression",
            icon=":material/label_important:",
        ):
            st.markdown(
                "- **Variabel Target (`y`):** `sleep_duration_minutes` "
                "(variabel kontinu dalam satuan menit).\n"
                "- **Sumber Label:** Nilai durasi tidur tersimpan dari sesi utama harian pada "
                "`data_processed/samsung_health_merged.csv`.\n"
                "- **Aturan Non-Imputasi Target:** Hanya observasi dengan target valid "
                f"(**{total_labeled} baris**) yang digunakan sebagai sampel berlabel; "
                f"**{unlabeled_rows} baris** tanpa target tidak diimputasi dan tidak diberi "
                "label sintetis.\n"
                "- **Aturan Split Temporal (80/20):** Pembagian data dilakukan secara kronologis "
                "berdasarkan tanggal tanpa pengacakan (*no random shuffle*) agar evaluasi "
                "mencerminkan prediksi ke masa depan.\n"
                "- **Batas Anti-Leakage Fitur:** Prediktor dibatasi pada nilai lag hari sebelumnya "
                "(`shift(1)`), rata-rata bergerak 7 hari sebelum sesi, dan atribut kalender."
            )
    else:
        metric_cards(
            [
                KPIItem(
                    "Total sampel berlabel",
                    str(total_labeled),
                    f"{labeled_pct:.2f}% dari {total_rows} hari",
                ),
                KPIItem(
                    "Baris tanpa target",
                    str(unlabeled_rows),
                    f"{unlabeled_pct:.2f}% (tidak diimputasi)",
                ),
                KPIItem(
                    "Train set (80% kronologis)",
                    str(train_n),
                    f"{format_date_dmy(train_range[0])} s.d. {format_date_dmy(train_range[1])}",
                ),
                KPIItem(
                    "Test set (20% kronologis)",
                    str(test_n),
                    f"{format_date_dmy(test_range[0])} s.d. {format_date_dmy(test_range[1])}",
                ),
            ]
        )

        target_series = (
            pd.to_numeric(full_df["sleep_duration_minutes"], errors="coerce").dropna()
            if "sleep_duration_minutes" in full_df.columns
            else pd.Series(dtype=float)
        )
        if not target_series.empty:
            section_header(
                "Distribusi Label Target & Pembagian Temporal",
                "Ringkasan sebaran `sleep_duration_minutes` pada sampel berlabel dan "
                "partisi kronologis 80/20.",
                icon=":material/analytics:",
            )
            q1 = float(target_series.quantile(0.25))
            q3 = float(target_series.quantile(0.75))
            render_data_table(
                pd.DataFrame(
                    [
                        {
                            "Komponen": "Distribusi Label (`sleep_duration_minutes`)",
                            "Jumlah (n)": f"{len(target_series)} hari",
                            "Ringkasan Statistik / Rentang": (
                                f"Mean {target_series.mean():.1f} mnt | "
                                f"Median {target_series.median():.1f} mnt | "
                                f"SD {target_series.std():.1f} mnt | "
                                f"IQR {q1:.0f}–{q3:.0f} mnt "
                                f"(Min {target_series.min():.0f}, Maks {target_series.max():.0f})"
                            ),
                        },
                        {
                            "Komponen": "Train Set (80% Kronologis)",
                            "Jumlah (n)": f"{train_n} hari",
                            "Ringkasan Statistik / Rentang": (
                                f"{format_date_dmy(train_range[0])} s.d. "
                                f"{format_date_dmy(train_range[1])} — digunakan untuk fit "
                                "imputer, scaler, dan model"
                            ),
                        },
                        {
                            "Komponen": "Test Set (20% Kronologis)",
                            "Jumlah (n)": f"{test_n} hari",
                            "Ringkasan Statistik / Rentang": (
                                f"{format_date_dmy(test_range[0])} s.d. "
                                f"{format_date_dmy(test_range[1])} — holdout murni untuk "
                                "evaluasi di Tahap 10"
                            ),
                        },
                    ]
                ),
                alt="Ringkasan distribusi label target dan pembagian split temporal",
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
        "Kandidat algoritma regresi, konfigurasi hyperparameter, skema validasi anti-leakage, "
        "dan ringkasan proses training.",
    )
    if not _require_active_dataset():
        return
    res = _load_model_results()
    train_n = int(res.get("train_samples", 335))
    test_n = int(res.get("test_samples", 84))
    features = res.get("features", [])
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
                        "Peran": "Baseline pembanding",
                        "Konfigurasi / Hyperparameter": "strategy='median'",
                        "Preprocessing Pipeline": "Langsung pada target latih",
                    },
                    {
                        "Algoritma": "LinearRegression (Model 1)",
                        "Peran": "Model linear terstandarisasi",
                        "Konfigurasi / Hyperparameter": "Ordinary Least Squares (default)",
                        "Preprocessing Pipeline": "SimpleImputer(median) → StandardScaler",
                    },
                    {
                        "Algoritma": "RandomForestRegressor (Model 2)",
                        "Peran": "Model ensemble non-linear",
                        "Konfigurasi / Hyperparameter": (
                            "n_estimators=200, max_depth=6, "
                            "min_samples_leaf=5, random_state=42"
                        ),
                        "Preprocessing Pipeline": "SimpleImputer(median)",
                    },
                ]
            ),
            alt="Kandidat algoritma dan konfigurasi hyperparameter model regresi",
        )
        st.caption(
            f"**Fitur Input ({len(features)} fitur bebas leakage):** `{', '.join(features)}`"
        )
        with render_content_panel(
            "Skema Validasi & Kontrol Anti-Leakage", icon=":material/verified_user:"
        ):
            st.markdown(
                f"- **Split Kronologis 80/20:** {train_n} sampel latih diikuti {test_n} sampel "
                "uji tanpa pengacakan (*no random shuffle*).\n"
                "- **Isolasi Preprocessing:** `SimpleImputer(median)` dan `StandardScaler` "
                "dibungkus dalam `sklearn.pipeline.Pipeline` sehingga statistik imputasi & "
                "skala hanya di-fit pada data latih.\n"
                "- **Kontrol Temporal:** Seluruh fitur aktivitas dan tidur historis menggunakan "
                "`shift(1)` (H-1) dan `rolling(7)` sebelum sesi tidur target; kolom sesi berjalan "
                "seperti `sleep_interval_minutes` tidak dimasukkan."
            )
    else:
        metric_cards(
            [
                KPIItem("Kandidat model dilatih", str(len(metrics) or 3), "1 baseline + 2 model"),
                KPIItem("Fitur input", str(len(features) or 7), "bebas data leakage"),
                KPIItem("Sampel latih (fit)", str(train_n), "80% kronologis awal"),
                KPIItem("Holdout uji", str(test_n), "dievaluasi di Tahap 10"),
            ]
        )
        with render_content_panel(
            "Tools, Pipeline & Ringkasan Proses Training", icon=":material/terminal:"
        ):
            st.markdown(
                "- **Tools & Library:** Python 3.11, `scikit-learn` (`Pipeline`, `SimpleImputer`, "
                "`StandardScaler`, `DummyRegressor`, `LinearRegression`, `RandomForestRegressor`), "
                "`pandas`, `numpy`, `matplotlib`.\n"
                "- **Notebook Eksekusi:** `notebooks/samsung_health_modeling.ipynb` "
                "(seluruh sel kode telah dieksekusi secara reproduksibel, `random_state=42`).\n"
                "- **Artefak Output:** `reports/focused_analysis/model_results.json` dan "
                "`artifacts/modeling/model_evaluation_comparison.png`.\n"
                "- **Evaluasi & Interpretasi:** Grafik perbandingan Train vs Test MAE, Test RMSE, "
                "Test R², serta *feature importance* disajikan secara terpusat di **Tahap 10**."
            )


# =============================================================================
# TAHAP 10: MENGEVALUASI HASIL PEMODELAN
# =============================================================================
def render_stage_10() -> None:
    """10. Mengevaluasi Hasil Pemodelan (10.1 & 10.2)."""
    _stage_header(
        10,
        "Perbandingan metrik evaluasi (Train vs Test MAE, RMSE, R²), interpretasi fitur, "
        "dan kesimpulan model terbaik pada test set kronologis.",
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
        train_n = int(res.get("train_samples", 335))
        test_n = int(res.get("test_samples", 84))
        with render_content_panel(
            "Penerapan Model pada Data Uji & Interpretasi Fitur",
            icon=":material/model_training:",
        ):
            st.markdown(
                f"- **Periode Uji (Holdout 20%):** `{format_date_dmy(test_range[0])}` s.d. "
                f"`{format_date_dmy(test_range[1])}` (**{test_n} observasi**).\n"
                f"- Seluruh transformasi (`SimpleImputer` & `StandardScaler`) hanya di-fit "
                f"pada {train_n} observasi latih, lalu diterapkan untuk memprediksi {test_n} "
                "observasi uji.\n"
                "- **Fitur Paling Berpengaruh (RandomForestRegressor):** `rolling_7d_sleep` "
                "(0,2369), `rolling_7d_steps` (0,1898), dan `prev_sleep_duration_minutes` (0,1571)."
            )
        rf_imp = res.get("rf_feature_importance", {})
        lr_coef = res.get("lr_standardized_coef", {})
        if rf_imp or lr_coef:
            _render_feature_interpretation_charts(rf_imp, lr_coef)
        if rf_imp or lr_coef:
            all_feats = sorted(
                set(rf_imp.keys()) | set(lr_coef.keys()),
                key=lambda k: -rf_imp.get(k, 0.0),
            )
            imp_df = pd.DataFrame(
                [
                    {
                        "Fitur": k,
                        "Label": _MODEL_FEATURE_LABELS.get(k, k),
                        "RF Importance": round(rf_imp[k], 4) if k in rf_imp else None,
                        "LR Koefisien (mnt/SD)": round(lr_coef[k], 2) if k in lr_coef else None,
                    }
                    for k in all_feats
                ]
            )
            render_data_table(
                imp_df,
                alt="Tabel feature importance RandomForestRegressor dan koefisien LinearRegression",
            )
    else:
        metrics = res.get("metrics", [])
        if metrics:
            _render_train_vs_test_mae_chart(metrics)
            _render_test_error_and_r2_charts(metrics)
            render_data_table(
                pd.DataFrame(metrics),
                alt=(
                    "Perbandingan metrik evaluasi Train/Test MAE, RMSE, dan R² "
                    "pada test set kronologis"
                ),
            )
        render_alert(
            "**Model Terbaik — `LinearRegression`:** Meraih performa uji terbaik pada holdout "
            "kronologis dengan Test MAE **72,28 menit**, Test RMSE **87,10 menit**, dan "
            "Test R² **0,0859** — mengungguli `RandomForestRegressor` (Test MAE **73,95 menit**, "
            "R² **0,0108**, yang menunjukkan celah *overfitting* lebih besar antara Train MAE "
            "63,26 mnt vs Test MAE 73,95 mnt) serta baseline `DummyRegressor` (Test MAE "
            "**75,81 menit**, R² **-0,0355**). Nilai R² yang modest wajar pada data tidur "
            "personal (N = 1) karena faktor eksternal di luar pencatatan HP (stres, kafein, "
            "jadwal) tidak tercatat.",
            title="Kesimpulan Evaluasi & Model Terbaik",
            kind="info",
            icon=":material/insights:",
        )
