"""Presentation-aligned research pages that reuse existing analytical views and SSOT helpers.

Separates the communicative website experience from the technical 10-stage notebook workflow:
- Pola & Konsistensi Tidur (reuses `patterns` + `consistency`)
- Pola Aktivitas Fisik (reuses `activity`)
- Hubungan Aktivitas & Tidur (reuses `relationship`)
- Data & Kualitas Dataset (aligned with PPT Slide 5: Data Acquisition, variables, quality, limits)
- Benchmark Model & Kesimpulan (actual chronological benchmark + research conclusions)
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from common import (
    analysis_data,
    empty_state,
    format_date_dmy,
    metric_cards,
    render_analysis_filter_popover,
    require_active_dataset,
    section_header,
    setup,
)
from sot import (
    CANONICAL_AUDIT_FACTS,
    CANONICAL_DATA_DICTIONARY,
    STAGE_BY_NUMBER,
    STAGE_REGISTRY,
    compute_descriptive_table,
    compute_quality_audit,
)
from ui_components import (
    KPIItem,
    render_alert,
    render_callout,
    render_content_panel,
    render_data_table,
    render_insight_panel,
    render_tabs,
)

from views import activity, consistency, patterns, relationship, stages


def render_sleep_page() -> None:
    """Pola & Konsistensi Tidur: durasi, jadwal tidur/bangun, hari kerja vs akhir pekan, tren."""
    setup(
        "Pola & Konsistensi Tidur",
        "Distribusi durasi tidur, ritme jam tidur dan bangun, perbandingan hari kerja vs "
        "akhir pekan, serta konsistensi jadwal dari waktu ke waktu.",
    )
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    tab = render_tabs(
        ["Pola & Distribusi Tidur", "Konsistensi & Tren Mingguan"],
        key="sleep_page_tab",
        default="Pola & Distribusi Tidur",
        label="Tampilan analisis tidur",
    )
    if tab == "Pola & Distribusi Tidur":
        patterns.render(df=df, embedded=True)
    else:
        consistency.render(df=df, embedded=True)


def render_activity_page() -> None:
    """Pola Aktivitas Fisik: tren langkah & waktu aktif, distribusi, variasi mingguan."""
    setup(
        "Pola Aktivitas Fisik",
        "Eksplorasi jumlah langkah harian dan waktu aktif (*active_time_minutes*) "
        "berdasarkan tren periode, distribusi, serta perbedaan hari kerja dan akhir pekan.",
    )
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return
    activity.render(df=df, embedded=True)


def render_relationship_page() -> None:
    """Hubungan Aktivitas & Tidur: korelasi eksploratif, kuartil aktivitas, dan subkelompok."""
    setup(
        "Hubungan Aktivitas Fisik & Pola Tidur",
        "Analisis korelasi eksploratif (Pearson & Spearman), perbandingan kuartil aktivitas, "
        "dan pemisahan hari kerja vs akhir pekan — bersifat deskriptif, bukan kausal.",
    )
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return
    relationship.render(df=df, embedded=True)


def render_data_quality_page() -> None:
    """Data & Kualitas Dataset: sumber Samsung Health, alur penyiapan, variabel, audit kualitas."""
    setup(
        "Data & Kualitas Dataset",
        "Sumber data Samsung Health, alur akuisisi & pembersihan non-destruktif, "
        "kamus 12 variabel, statistik deskriptif, serta keterbatasan data.",
    )
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    # 1. KPI Ringkas Akuisisi Data (Sesuai Slide 5 PPT-PlanUAS-DS.pdf)
    metric_cards(
        [
            KPIItem(
                label="Dataset gabungan",
                value=f"{CANONICAL_AUDIT_FACTS['full_rows']} baris",
                caption=f"{CANONICAL_AUDIT_FACTS['full_cols']} kolom terverifikasi",
                help_text="Rentang kalender penuh: 9 Nov 2024 – 18 Nov 2026.",
            ),
            KPIItem(
                label="Periode utama analisis",
                value=f"{CANONICAL_AUDIT_FACTS['main_rows']} hari",
                caption="413 tidur valid (99,8%)",
                help_text="1 Okt 2025 – 18 Nov 2026; hanya 1 hari tanpa durasi tidur (2026-10-28).",
            ),
            KPIItem(
                label="Catatan mentah sumber",
                value="653 tidur · 740 aktivitas",
                caption="dari 6.575 berkas ekspor lokal",
                help_text="653 catatan tidur mentah menjadi 649 tanggal tidur setelah agregasi.",
            ),
            KPIItem(
                label="Target tidur valid (penuh)",
                value=f"{CANONICAL_AUDIT_FACTS['full_sleep_duration_valid']} / 740",
                caption="321 kosong (43,4%, tanpa imputasi)",
                help_text="Nilai hilang dipertahankan sebagai NaN sesuai prinsip non-destruktif.",
            ),
        ]
    )

    tab = render_tabs(
        ["Sumber & Variabel", "Audit Kualitas & Statistik", "Keterbatasan Data"],
        key="data_quality_tab",
        default="Sumber & Variabel",
        label="Bagian data & kualitas",
    )

    if tab == "Sumber & Variabel":
        c1, c2 = st.columns([5, 7], gap="medium")
        with c1:
            with render_content_panel(
                "Alur Perolehan & Penyiapan Data", icon=":material/account_tree:"
            ):
                st.markdown(
                    "1. **Ekspor Samsung Health:** 6.575 berkas lokal (CSV + JSON), "
                    "data mentah tetap lokal untuk menjaga privasi.\n"
                    "2. **Audit & Pembersihan:** 653 catatan tidur mentah → **649 tanggal tidur**; "
                    "dipadukan dengan **740 catatan aktivitas harian**.\n"
                    "3. **Integrasi Harian:** Tabel kanonik **740 baris × 12 kolom** "
                    "(`9 Nov 2024 – 18 Nov 2026`).\n"
                    "4. **Pemisahan Periode Utama:** Fokus analisis pada "
                    "**1 Okt 2025 – 18 Nov 2026** (**414 hari**, 413 tidur valid) karena "
                    "pencatatan tidur sebelum Okt 2025 masih jarang."
                )
        with c2:
            with render_content_panel(
                "5 Field Sumber Utama Terverifikasi", icon=":material/fact_check:"
            ):
                st.markdown(
                    "- `sleep_start_local` & `sleep_end_local` — waktu mulai dan berakhir sesi "
                    "tidur utama (konversi asumsi UTC → Asia/Jakarta).\n"
                    "- `sleep_duration_minutes` — durasi tidur tersimpan (menit); menjadi "
                    "variabel tidur utama dan target benchmark regresi.\n"
                    "- `step_count` — jumlah langkah harian dari ringkasan aktivitas.\n"
                    "- `active_time_minutes*` — durasi aktif harian (`active_time / 60000`, "
                    "konversi empiris yang masih memiliki catatan verifikasi).\n\n"
                    "Ditambah 7 variabel turunan kalender dan konteks jadwal sehingga total "
                    "menjadi **12 kolom kanonik**."
                )

        section_header(
            "Kamus 12 Variabel Dataset Kanonik",
            "Definisi, tipe, satuan, dan peran setiap kolom pada dataset gabungan.",
            icon=":material/table_rows:",
        )
        render_data_table(
            pd.DataFrame(CANONICAL_DATA_DICTIONARY),
            alt="Kamus 12 variabel dataset Samsung Health",
        )

    elif tab == "Audit Kualitas & Statistik":
        _, checks_table = compute_quality_audit(df)
        section_header(
            "Hasil Pemeriksaan Kualitas Data (Sesuai Filter Aktif)",
            "Seluruh penanganan bersifat non-destruktif: tidak ada imputasi buatan dan "
            "outlier langkah (1,5×IQR) tetap dipertahankan.",
            icon=":material/verified_user:",
        )
        render_data_table(checks_table, alt="Tabel pemeriksaan kualitas data aktif")

        section_header(
            "Statistik Deskriptif Variabel Utama (Sesuai Filter Aktif)",
            "Ringkasan sebaran variabel tidur dan aktivitas pada periode yang sedang dipilih.",
            icon=":material/table_chart:",
        )
        render_data_table(
            compute_descriptive_table(df),
            alt="Tabel statistik deskriptif variabel utama",
        )

    else:
        render_insight_panel(
            "Keterbatasan Data & Transparansi Metodologis",
            [
                "**Satu Pengguna (N = 1):** Hasil mencerminkan pola personal satu individu "
                "dan tidak dapat digeneralisasikan ke populasi luas.",
                "**Missing Values Tidak Diimputasi:** Pada dataset penuh (740 hari), "
                "`sleep_duration_minutes` kosong pada **321 hari (43,4%)**. Pada periode utama "
                "(414 hari), hanya **1 hari** kosong (`2026-10-28`).",
                "**Verifikasi Sumber Mentah:** Batas hari agregasi aktivitas (UTC vs "
                "Asia/Jakarta), konversi cap waktu tidur, dan satuan `active_time_minutes` "
                "(`active_time / 60000`) masih memerlukan konfirmasi tambahan terhadap "
                "skema internal aplikasi Samsung Health.",
                "**Fitur Tidak Tersedia:** Tahapan tidur (REM/Deep), *Sleep Score*, detak "
                "jantung, serta faktor eksternal (stres, kafein, jadwal kuliah/kerja) tidak "
                "tersedia pada dataset ini.",
            ],
            icon=":material/warning_amber:",
        )


def render_modeling_conclusions_page() -> None:
    """Benchmark Model & Kesimpulan: hasil aktual regresi kronologis + kesimpulan & rekomendasi."""
    setup(
        "Benchmark Model & Kesimpulan",
        "Hasil aktual benchmark regresi kronologis untuk prediksi durasi tidur, "
        "interpretasi fitur, serta kesimpulan dan rekomendasi penelitian.",
    )
    if not require_active_dataset():
        return

    res = stages._load_model_results()
    metrics = res.get("metrics", [])
    rf_imp = res.get("rf_feature_importance", {})
    lr_coef = res.get("lr_standardized_coef", {})
    train_n = int(res.get("train_samples", 335))
    test_n = int(res.get("test_samples", 84))
    train_range = res.get("train_date_range", ["2025-09-25", "2026-08-25"])
    test_range = res.get("test_date_range", ["2026-08-26", "2026-11-18"])

    # 1. Context note bridging Proposal vs Final Execution
    render_callout(
        "Pada tahap rencana proposal, pemodelan ditetapkan sebagai opsi lanjutan bersyarat. "
        "Pada tahap akhir proyek, **benchmark regresi kronologis eksploratif telah dijalankan** "
        f"pada **{train_n + test_n} observasi valid** (split 80/20 tanpa pengacakan: "
        f"{train_n} latih `{format_date_dmy(train_range[0])}–{format_date_dmy(train_range[1])}` "
        f"dan {test_n} uji `{format_date_dmy(test_range[0])}–{format_date_dmy(test_range[1])}`) "
        "menggunakan 7 fitur bebas *data leakage* (berbasis lag H-1, rata-rata 7 hari, "
        "dan kalender).",
        title="Status Pemodelan: Benchmark Eksploratif Selesai Dijalankan",
        kind="info",
    )

    tab = render_tabs(
        ["Hasil Benchmark Model", "Interpretasi Fitur", "Kesimpulan & Rekomendasi"],
        key="modeling_conclusions_tab",
        default="Hasil Benchmark Model",
        label="Bagian model & kesimpulan",
    )

    if tab == "Hasil Benchmark Model":
        metric_cards(
            [
                KPIItem(
                    label="Model terbaik (Test MAE)",
                    value="72,28 mnt",
                    caption="LinearRegression (Test R² = 0,0859)",
                ),
                KPIItem(
                    label="RandomForest (Test MAE)",
                    value="73,95 mnt",
                    caption="Test R² = 0,0108 (indikasi overfitting)",
                ),
                KPIItem(
                    label="Baseline Dummy (Test MAE)",
                    value="75,81 mnt",
                    caption="Median baseline (Test R² = -0,0355)",
                ),
                KPIItem(
                    label="Split kronologis 80/20",
                    value=f"{train_n} / {test_n}",
                    caption="latih / uji (tanpa shuffle)",
                ),
            ]
        )

        if metrics:
            stages._render_train_vs_test_mae_chart(metrics)
            stages._render_test_error_and_r2_charts(metrics)
            section_header(
                "Tabel Perbandingan Metrik Evaluasi",
                "Seluruh metrik dihitung pada data uji kronologis (holdout 20%).",
                icon=":material/table_chart:",
            )
            render_data_table(
                pd.DataFrame(metrics),
                alt="Perbandingan metrik Train/Test MAE, RMSE, dan R²",
            )

        render_alert(
            "**Interpretasi Hasil Model:** `LinearRegression` unggul tipis atas "
            "`RandomForestRegressor` dan baseline `DummyRegressor`, sedangkan "
            "`RandomForestRegressor` menunjukkan celah *overfitting* lebih besar "
            "(Train MAE 63,26 mnt vs Test MAE 73,95 mnt). Namun, nilai **R² = 0,0859** "
            "menunjukkan bahwa fitur aktivitas dan riwayat tidur saja hanya menjelaskan "
            "sebagian kecil variasi durasi tidur. Sesuai prinsip awal proyek, **model ini "
            "bersifat benchmark eksploratif**, bukan sistem prediksi siap pakai.",
            title="Makna Hasil Evaluasi",
            kind="info",
            icon=":material/insights:",
        )

    elif tab == "Interpretasi Fitur":
        if rf_imp or lr_coef:
            stages._render_feature_interpretation_charts(rf_imp, lr_coef)
        render_insight_panel(
            "Interpretasi Singkat Kontribusi Fitur",
            [
                "**Riwayat Tidur 7 Hari (`rolling_7d_sleep`):** Memiliki kontribusi terbesar "
                "pada Random Forest (**0,2369**), menandakan kebiasaan tidur sepekan terakhir "
                "lebih informatif dibanding fluktuasi satu hari.",
                "**Aktivitas 7 Hari (`rolling_7d_steps`):** Kontributor kedua pada Random Forest "
                "(**0,1898**), diikuti durasi tidur malam sebelumnya (**0,1571**).",
                "**Catatan Kollinearitas pada Linear Regression:** Koefisien berlawanan arah "
                "pada `prev_step_count` (-52,99) dan `prev_active_time_minutes` (+55,62) "
                "muncul karena kedua variabel sangat berkorelasi (r = 0,9968), sehingga tidak "
                "boleh ditafsirkan sebagai efek kausal terpisah.",
            ],
            icon=":material/psychology:",
        )

    else:
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            render_insight_panel(
                "Kesimpulan Penelitian",
                [
                    "**1. Dataset Terstruktur Berhasil Disusun:** Integrasi ekspor Samsung Health "
                    "menghasilkan 740 hari × 12 kolom dengan Periode Utama 414 hari (99,8% tidur "
                    "valid) secara non-destruktif tanpa imputasi buatan.",
                    "**2. Pola Tidur & Aktivitas Berbeda antara Hari Kerja vs Akhir Pekan:** "
                    "Rata-rata tidur periode utama 407,1 menit (~6,79 jam). Akhir pekan memiliki "
                    "tidur lebih panjang (+28,9 menit) dan jam bangun lebih siang "
                    "(~07:07 vs ~05:56), sedangkan aktivitas langkah lebih tinggi pada hari "
                    "kerja (2.058 vs 1.415 langkah).",
                    "**3. Hubungan Aktivitas–Tidur Lemah & Non-Kausal:** Korelasi langkah dengan "
                    "durasi tidur pada hari yang sama tergolong lemah negatif (r = -0,1353; "
                    "ρ = -0,1806) dan dipengaruhi konteks jadwal mingguan.",
                    "**4. Daya Prediksi Model Terbatas:** `LinearRegression` menjadi model terbaik "
                    "pada benchmark kronologis (Test MAE 72,28 mnt; R² = 0,0859), sehingga fokus "
                    "utama proyek tepat berada pada analisis deskriptif dan dashboard interaktif.",
                ],
                icon=":material/check_circle:",
            )
        with c2:
            render_insight_panel(
                "Rekomendasi",
                [
                    "**Konsistensi Jadwal Tidur:** Memperkecil selisih jam tidur dan bangun antara "
                    "hari kerja dan akhir pekan (*social jetlag*) agar ritme tidur lebih stabil.",
                    "**Pemantauan Aktivitas Akhir Pekan:** Aktivitas langkah menurun cukup tajam "
                    "pada Sabtu–Minggu (median ~447 langkah); menjaga aktivitas ringan akhir pekan "
                    "dapat membantu konsistensi kebugaran harian.",
                    "**Pengembangan Data di Masa Depan:** Jika ingin meningkatkan akurasi prediksi "
                    "tidur, diperlukan variabel kontekstual tambahan (detak jantung, tahapan "
                    "tidur, kafein, tingkat stres, serta verifikasi zona waktu/satuan sumber "
                    "mentah).",
                    "**Pemanfaatan Dashboard & Notebook:** Gunakan website ini untuk komunikasi "
                    "hasil dan eksplorasi pola, sementara "
                    "`notebooks/samsung_health_modeling.ipynb` digunakan sebagai dokumentasi "
                    "teknis tahapan Data Science.",
                ],
                icon=":material/recommend:",
            )


def render_ten_stages_page() -> None:
    """3-column profile-style stage cards -> AdminCN-style profile detail view."""
    import html

    active_detail = st.session_state.get("ten_stages_open_detail")
    if isinstance(active_detail, int) and 1 <= active_detail <= len(STAGE_REGISTRY):
        info = STAGE_BY_NUMBER[active_detail]
        clean_title = info.title.split(". ", 1)[1] if ". " in info.title else info.title
        is_done = info.status.upper() == "COMPLETED"
        pill_bg = "rgba(16,185,129,0.14)" if is_done else "rgba(245,158,11,0.14)"
        pill_fg = "#34d399" if is_done else "#fbbf24"
        pill_bd = "rgba(52,211,153,0.35)" if is_done else "rgba(251,191,36,0.35)"

        # Minimal AdminCN-style Breadcrumb Bar (no bulky Prev/Next buttons)
        bc_l, bc_r = st.columns([2.1, 9.9], vertical_alignment="center")
        with bc_l:
            if st.button(
                "10 Tahap Data Science",
                key="back_to_ten_stages_btn",
                icon=":material/arrow_back:",
                type="tertiary",
            ):
                st.session_state["ten_stages_open_detail"] = None
                st.rerun()
        with bc_r:
            st.html(
                f'<div style="font-size:0.84rem;color:#94a3b8;padding-top:2px;">'
                f'<span style="margin-right:0.5rem;color:#475569;">›</span>'
                f'<span style="color:#f1f5f9;font-weight:500;">{html.escape(info.title)}</span>'
                f'</div>'
            )

        # Hero Profile Banner (AdminCN-style)
        st.html(
            f"""
            <style>
            .si-hero-wrap {{
                border: 1px solid rgba(148,163,184,0.18);
                border-radius: 14px;
                overflow: hidden;
                background: rgba(15,23,42,0.55);
                margin-bottom: 1rem;
            }}
            .si-hero-banner {{
                height: 86px;
                background-color: rgba(15,23,42,0.85);
                background-image:
                    linear-gradient(rgba(148,163,184,0.07) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(148,163,184,0.07) 1px, transparent 1px);
                background-size: 28px 28px;
                border-bottom: 1px solid rgba(148,163,184,0.12);
            }}
            .si-hero-body {{
                display: flex;
                align-items: flex-end;
                justify-content: space-between;
                gap: 1rem;
                padding: 0 1.4rem 1.15rem 1.4rem;
                margin-top: -32px;
                flex-wrap: wrap;
            }}
            .si-hero-left {{
                display: flex;
                align-items: flex-end;
                gap: 1rem;
            }}
            .si-hero-avatar {{
                width: 72px;
                height: 72px;
                border-radius: 14px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.65rem;
                font-weight: 750;
                color: #f8fafc;
                background: linear-gradient(135deg, #4f46e5, #0891b2);
                border: 3px solid #0f172a;
                box-shadow: 0 8px 20px rgba(0,0,0,0.35);
                flex-shrink: 0;
            }}
            .si-hero-name {{
                font-size: 1.35rem;
                font-weight: 700;
                color: #f8fafc;
                margin: 0 0 0.2rem 0;
                line-height: 1.2;
            }}
            .si-hero-meta {{
                font-size: 0.82rem;
                color: #94a3b8;
                display: flex;
                flex-wrap: wrap;
                gap: 0.85rem;
            }}
            .si-hero-badge {{
                font-size: 0.76rem;
                font-weight: 600;
                padding: 0.35rem 0.85rem;
                border-radius: 9999px;
                color: {pill_fg};
                background: {pill_bg};
                border: 1px solid {pill_bd};
                white-space: nowrap;
            }}
            </style>
            <div class="si-hero-wrap">
              <div class="si-hero-banner"></div>
              <div class="si-hero-body">
                <div class="si-hero-left">
                  <div class="si-hero-avatar">{info.number:02d}</div>
                  <div>
                    <div class="si-hero-name">{html.escape(clean_title)}</div>
                    <div class="si-hero-meta">
                      <span>Tahap {info.number} dari 10</span>
                      <span>•</span>
                      <span>{len(info.substages)} Sub-tahap</span>
                      <span>•</span>
                      <span>N = 1 · Samsung Health</span>
                    </div>
                  </div>
                </div>
                <span class="si-hero-badge">{html.escape(info.status)}</span>
              </div>
            </div>
            """
        )

        # 2-Column AdminCN Profile Body (Left Info + Controls Rail | Right Stage Content)
        left_rail, main_area = st.columns([3.4, 8.6], gap="medium")

        with left_rail:
            with st.container(border=True):
                st.html(
                    f"""
                    <div style="display:flex;flex-direction:column;gap:0.65rem;">
                      <div>
                        <div style="font-size:0.70rem;font-weight:600;letter-spacing:0.06em;
                                    color:#64748b;margin-bottom:0.25rem;">
                          TENTANG TAHAP
                        </div>
                        <div style="font-size:0.84rem;color:#cbd5e1;line-height:1.45;">
                          {html.escape(info.summary)}
                        </div>
                      </div>
                      <div style="border-top:1px solid rgba(148,163,184,0.14);padding-top:0.6rem;">
                        <div style="font-size:0.70rem;font-weight:600;letter-spacing:0.06em;
                                    color:#64748b;margin-bottom:0.25rem;">
                          BUKTI &amp; ARTEFAK
                        </div>
                        <div style="font-size:0.80rem;color:#94a3b8;line-height:1.4;
                                    overflow-wrap:anywhere;word-break:break-word;">
                          {html.escape(info.evidence)}
                        </div>
                      </div>
                    </div>
                    """
                )

            # Sub-stage vertical nav (AdminCN Mailboxes style) placed below BUKTI & ARTEFAK
            sub_state_key = f"left_rail_substage_{active_detail}"
            if (
                sub_state_key not in st.session_state
                or st.session_state[sub_state_key] not in info.substages
            ):
                st.session_state[sub_state_key] = info.substages[0]
            selected_sub = st.session_state[sub_state_key]

            st.html(
                """
                <style>
                .st-key-si_substage_nav [data-testid="stVerticalBlock"] {
                    gap: 0.25rem !important;
                }
                .st-key-si_substage_nav button {
                    display: flex !important;
                    justify-content: flex-start !important;
                    align-items: flex-start !important;
                    text-align: left !important;
                    padding: 0.48rem 0.7rem !important;
                    border-radius: 10px !important;
                    border: none !important;
                    min-height: 0 !important;
                    height: auto !important;
                    width: 100% !important;
                }
                .st-key-si_substage_nav button > div,
                .st-key-si_substage_nav button [data-testid="stMarkdownContainer"] {
                    display: flex !important;
                    justify-content: flex-start !important;
                    text-align: left !important;
                    width: 100% !important;
                }
                .st-key-si_substage_nav button p {
                    white-space: normal !important;
                    text-align: left !important;
                    line-height: 1.35 !important;
                    font-size: 0.84rem !important;
                    width: 100% !important;
                }
                .st-key-si_substage_nav button[kind="secondary"] {
                    background: rgba(148, 163, 184, 0.14) !important;
                    color: #f8fafc !important;
                    font-weight: 600 !important;
                }
                .st-key-si_substage_nav button[kind="tertiary"] {
                    background: transparent !important;
                    color: #94a3b8 !important;
                }
                .st-key-si_substage_nav button[kind="tertiary"]:hover {
                    background: rgba(148, 163, 184, 0.08) !important;
                    color: #e2e8f0 !important;
                }
                </style>
                """
            )
            with st.container(border=True, key="si_substage_nav"):
                st.html(
                    '<div style="font-size:0.70rem;font-weight:600;letter-spacing:0.06em;'
                    'color:#64748b;margin-bottom:0.2rem;">SUB-TAHAP</div>'
                )
                for idx, sub in enumerate(info.substages):
                    is_active = sub == selected_sub
                    if st.button(
                        sub,
                        key=f"substage_nav_{active_detail}_{idx}",
                        icon=":material/description:" if is_active else ":material/article:",
                        type="secondary" if is_active else "tertiary",
                        use_container_width=True,
                    ):
                        st.session_state[sub_state_key] = sub
                        st.rerun()

            # Active period & analysis filter placed in left rail
            with st.container(border=True):
                st.caption("PERIODE & FILTER ANALISIS")
                st.session_state["_suppress_filter_bar"] = True
                try:
                    filtered_preview = analysis_data()
                finally:
                    st.session_state["_suppress_filter_bar"] = False
                if not filtered_preview.empty:
                    p_start = format_date_dmy(filtered_preview["date"].min())
                    p_end = format_date_dmy(filtered_preview["date"].max())
                    p_sleep = int(filtered_preview["sleep_duration_minutes"].notna().sum())
                    p_act = int(filtered_preview["step_count"].notna().sum())
                    st.html(
                        f"""
                        <div style="font-size:0.78rem;color:#94a3b8;line-height:1.5;
                                    margin-bottom:0.5rem;">
                          <div><strong style="color:#e2e8f0;">{p_start} – {p_end}</strong></div>
                          <div>
                            {len(filtered_preview)} hari · {p_sleep} tidur · {p_act} aktivitas
                          </div>
                        </div>
                        """
                    )
                render_analysis_filter_popover()

        with main_area:
            st.session_state["_suppress_stage_header"] = True
            st.session_state["_suppress_filter_bar"] = True
            st.session_state["_external_stage_tab"] = selected_sub
            try:
                renderer = getattr(stages, f"render_stage_{active_detail}")
                renderer()
            finally:
                st.session_state["_suppress_stage_header"] = False
                st.session_state["_suppress_filter_bar"] = False
                st.session_state["_external_stage_tab"] = None
        return

    setup(
        "10 Tahap Data Science",
        "Dokumentasi terstruktur 10 tahapan Data Science (1.1 – 10.2). "
        "Klik tombol Lihat Detail pada masing-masing kartu untuk membuka halaman detailnya.",
    )

    st.html(
        """
        <style>
        .si-stage-card {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            padding: 0.75rem 0.4rem 0.4rem 0.4rem;
        }
        .si-stage-avatar {
            width: 58px;
            height: 58px;
            border-radius: 9999px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            color: #e2e8f0;
            background: linear-gradient(135deg, rgba(99,102,241,0.28), rgba(6,182,212,0.22));
            border: 1px solid rgba(148,163,184,0.25);
            margin-bottom: 0.75rem;
        }
        .si-stage-title {
            font-size: 1.02rem;
            font-weight: 650;
            color: #f8fafc;
            margin: 0 0 0.25rem 0;
            line-height: 1.3;
        }
        .si-stage-sub {
            font-size: 0.80rem;
            color: #94a3b8;
            margin: 0 0 0.75rem 0;
            min-height: 2.4rem;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }
        .si-stage-pills {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 0.4rem;
            margin-bottom: 0.85rem;
        }
        .si-stage-pill {
            font-size: 0.72rem;
            font-weight: 500;
            padding: 0.22rem 0.65rem;
            border-radius: 9999px;
            border: 1px solid rgba(148,163,184,0.25);
            color: #cbd5e1;
            background: rgba(15,23,42,0.45);
        }
        .si-stage-pill-ok {
            color: #34d399;
            border-color: rgba(52,211,153,0.35);
            background: rgba(16,185,129,0.10);
        }
        .si-stage-pill-warn {
            color: #fbbf24;
            border-color: rgba(251,191,36,0.35);
            background: rgba(245,158,11,0.10);
        }
        .si-stage-stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            width: 100%;
            padding: 0.55rem 0;
            margin-bottom: 0.5rem;
            border-top: 1px solid rgba(148,163,184,0.14);
            border-bottom: 1px solid rgba(148,163,184,0.14);
        }
        .si-stage-stat {
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 0 0.25rem;
        }
        .si-stage-stat + .si-stage-stat {
            border-left: 1px solid rgba(148,163,184,0.16);
        }
        .si-stage-stat-val {
            font-size: 0.92rem;
            font-weight: 700;
            color: #f1f5f9;
        }
        .si-stage-stat-lbl {
            font-size: 0.70rem;
            color: #94a3b8;
        }
        </style>
        """
    )

    cols_per_row = 3
    for row_start in range(0, len(STAGE_REGISTRY), cols_per_row):
        row_stages = STAGE_REGISTRY[row_start : row_start + cols_per_row]
        cols = st.columns(cols_per_row, gap="medium")
        for col, stage in zip(cols, row_stages, strict=False):
            clean_title = stage.title.split(". ", 1)[1] if ". " in stage.title else stage.title
            pill_cls = (
                "si-stage-pill-ok"
                if stage.status.upper() == "COMPLETED"
                else "si-stage-pill-warn"
            )
            status_short = "Selesai" if stage.status.upper() == "COMPLETED" else "Parsial"
            first_sub = stage.substages[0].split(" ", 1)[0] if stage.substages else "-"
            last_sub = stage.substages[-1].split(" ", 1)[0] if stage.substages else "-"
            sub_range = f"{first_sub}–{last_sub}" if first_sub != last_sub else first_sub

            with col, st.container(border=True):
                st.html(
                    f"""
                    <div class="si-stage-card">
                      <div class="si-stage-avatar">{stage.number:02d}</div>
                      <div class="si-stage-title">{html.escape(clean_title)}</div>
                      <div class="si-stage-sub">{html.escape(stage.summary)}</div>
                      <div class="si-stage-pills">
                        <span class="si-stage-pill {pill_cls}">{html.escape(stage.status)}</span>
                        <span class="si-stage-pill">{html.escape(sub_range)}</span>
                      </div>
                      <div class="si-stage-stats">
                        <div class="si-stage-stat">
                          <span class="si-stage-stat-val">{stage.number:02d}/10</span>
                          <span class="si-stage-stat-lbl">Tahap</span>
                        </div>
                        <div class="si-stage-stat">
                          <span class="si-stage-stat-val">{len(stage.substages)}</span>
                          <span class="si-stage-stat-lbl">Sub-tahap</span>
                        </div>
                        <div class="si-stage-stat">
                          <span class="si-stage-stat-val">{status_short}</span>
                          <span class="si-stage-stat-lbl">Status</span>
                        </div>
                      </div>
                    </div>
                    """
                )
                if st.button(
                    "Lihat Detail",
                    key=f"open_stage_page_{stage.number}",
                    type="primary",
                    icon=":material/arrow_forward:",
                    use_container_width=True,
                ):
                    st.session_state["ten_stages_open_detail"] = stage.number
                    st.rerun()
