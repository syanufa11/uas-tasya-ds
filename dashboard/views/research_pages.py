"""Presentation-aligned research pages that reuse existing analytical views and SSOT helpers.

Separates the communicative website experience from the technical 10-stage notebook workflow:
- Pola & Konsistensi Tidur (reuses `patterns` + `consistency`)
- Pola Aktivitas Fisik (reuses `activity`)
- Hubungan Aktivitas & Tidur (reuses `relationship`)
- Data & Kualitas Dataset (aligned with PPT Slide 5: Data Acquisition, variables, quality, limits)
- Benchmark Model & Kesimpulan (actual chronological benchmark + research conclusions)
"""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd
import streamlit as st
from common import (
    active_data_source_label,
    analysis_data,
    empty_state,
    format_date_dmy,
    format_date_id,
    has_uploaded_dataset,
    load_uploaded_benchmark_results,
    load_research_dataset,
    metric_cards,
    render_analysis_filter_popover,
    require_active_dataset,
    section_header,
    setup,
)
from sot import (
    CANONICAL_DATA_DICTIONARY,
    STAGE_BY_NUMBER,
    STAGE_REGISTRY,
    compute_descriptive_table,
    compute_quality_audit,
)
from ui_components import (
    KPIItem,
    render_callout,
    render_content_panel,
    render_data_table,
    render_insight_panel,
    render_tabs,
    render_toggle,
)

from views import activity, consistency, patterns, relationship, stages


def render_analysis_page() -> None:
    """Group the three exploratory views behind one clear navigation destination."""
    setup("Hasil Analisis", "Pola tidur, aktivitas fisik, dan asosiasi pada tanggal yang sama.")
    topic = render_tabs(
        ["Tidur", "Aktivitas", "Hubungan"],
        key="analysis_topic",
        default="Tidur",
        label="Aspek analisis",
    )
    if topic == "Tidur":
        render_sleep_page(show_header=False)
    elif topic == "Aktivitas":
        render_activity_page(show_header=False)
    else:
        render_relationship_page(show_header=False)


def render_research_page() -> None:
    """Group source quality, model evaluation, and the technical appendix."""
    setup("Data & Kesimpulan", "Kualitas data, evaluasi prediksi, dan batas kesimpulan penelitian.")
    topic = render_tabs(
        ["Data", "Model", "Tahap"],
        key="research_topic",
        default="Data",
        label="Bagian laporan",
    )
    if topic == "Data":
        render_data_quality_page(show_header=False)
    elif topic == "Model":
        render_modeling_conclusions_page(show_header=False)
    else:
        render_ten_stages_page(show_header=False)


def _page_choice(label: str, options: Sequence[str], *, key: str, default: str) -> str:
    """Show one clear page selector in the sidebar instead of nested tab bars."""
    st.sidebar.selectbox(label, options, index=options.index(default), key=key)
    return str(st.session_state[key])


def render_sleep_page(*, show_header: bool = True) -> None:
    """Pola & Konsistensi Tidur: durasi, jadwal tidur/bangun, hari kerja vs akhir pekan, tren."""
    if show_header:
        setup("Pola & Konsistensi Tidur", "Durasi dan jadwal tidur sepanjang periode.")
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    tab = _page_choice(
        "Tampilan tidur",
        ["Pola & distribusi", "Jadwal & konsistensi"],
        key="sleep_page_tab",
        default="Pola & distribusi",
    )
    show_ref = True
    smooth_7d = False
    if tab == "Pola & distribusi":
        show_ref = render_toggle(
            "Tampilkan garis referensi 7 jam (420 menit)",
            value=True,
            key="sleep_patterns_ref_line",
            help_text="Garis 7 jam hanya pembanding visual, bukan target pribadi.",
        )
    else:
        smooth_7d = render_toggle(
            "Rata-ratakan 7 catatan tidur terakhir",
            value=False,
            key="sleep_consistency_smooth",
            help_text="Membuat perubahan jadwal lebih mudah dilihat; bukan ringkasan per minggu kalender.",
        )
    if tab == "Pola & distribusi":
        patterns.render(df=df, embedded=True, show_ref=show_ref)
    else:
        consistency.render(df=df, embedded=True, smooth_7d=smooth_7d)


def render_activity_page(*, show_header: bool = True) -> None:
    """Pola Aktivitas Fisik: tren langkah & waktu aktif, distribusi, variasi mingguan."""
    if show_header:
        setup("Pola Aktivitas Fisik", "Langkah dan waktu aktif selama periode terpilih.")
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return
    activity.render(df=df, embedded=True)


def render_relationship_page(*, show_header: bool = True) -> None:
    """Hubungan Aktivitas & Tidur: korelasi eksploratif, kuartil aktivitas, dan subkelompok."""
    if show_header:
        setup("Hubungan Aktivitas & Tidur", "Perbandingan aktivitas dan tidur pada tanggal yang sama.")
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return
    relationship.render(df=df, embedded=True)


def render_data_quality_page(*, show_header: bool = True) -> None:
    """Data & Kualitas Dataset: profile and audit the currently active CSV."""
    if show_header:
        setup("Data & Kualitas Dataset", "Asal, kelengkapan, dan batas data aktif.")
    if not require_active_dataset():
        return
    df = analysis_data()
    if df.empty:
        empty_state()
        return

    source_label = active_data_source_label()
    valid_sleep = int(df["sleep_duration_minutes"].notna().sum())
    sleep_pct = valid_sleep / len(df) * 100 if len(df) else 0.0
    date_range = (
        f"{format_date_id(df['date'].min())} – {format_date_id(df['date'].max())}"
    )
    metric_cards(
        [
            KPIItem(
                label="Hari dalam pilihan",
                value=f"{len(df):,}",
                caption=f"{len(df.columns)} kolom",
                help_text=f"Sumber: {source_label}.",
            ),
            KPIItem(
                label="Rentang tanggal",
                value=date_range,
                caption="sesuai filter aktif",
                help_text="Tanggal minimum dan maksimum dihitung dari file aktif.",
            ),
            KPIItem(
                label="Hari dengan catatan tidur",
                value=f"{valid_sleep:,} dari {len(df):,}",
                caption=f"{sleep_pct:.1f}% · {len(df) - valid_sleep:,} kosong",
                help_text="Nilai kosong tetap dipertahankan dan tidak diimputasi.",
            ),
            KPIItem(
                label="Duplikasi tanggal",
                value=f"{int(df['date'].duplicated().sum()):,}",
                caption="pada baris yang sedang dianalisis",
                help_text="Duplikasi tidak dihapus otomatis.",
            ),
        ]
    )

    tab = _page_choice(
        "Bagian data",
        ["Sumber data", "Pemeriksaan", "Batasan"],
        key="data_quality_tab",
        default="Sumber data",
    )

    if tab == "Sumber data":
        section_header(
            "Skema File Aktif",
            "Jumlah data terisi dan kosong dihitung ulang dari file aktif.",
            icon=":material/table_rows:",
        )
        if has_uploaded_dataset():
            schema = pd.DataFrame(
                [
                    {
                        "Kolom": column,
                        "Tipe": str(df[column].dtype),
                        "Valid": int(df[column].notna().sum()),
                        "Kosong": int(df[column].isna().sum()),
                        "Semantik": "Mengikuti file sumber; belum diverifikasi.",
                    }
                    for column in df.columns
                ]
            )
        else:
            schema = pd.DataFrame(CANONICAL_DATA_DICTIONARY)
        render_data_table(
            schema,
            alt="Skema dan kelengkapan kolom file aktif",
        )
        if has_uploaded_dataset():
            render_callout(
                "Dashboard menerima CSV harian Samsung Health terintegrasi. Nama kolom "
                "dikenali otomatis, tetapi arti, satuan, zona waktu, dan provenance tetap "
                "mengikuti dokumentasi pemilik file.",
                title="Batas interpretasi skema",
                kind="info",
            )
        else:
            with render_content_panel(
                "Asal dataset kanonik", icon=":material/account_tree:"
            ):
                st.markdown(
                    "File harian menggabungkan ringkasan aktivitas dan sesi tidur Samsung "
                    "menurut tanggal. Durasi tidur yang dianalisis adalah nilai tersimpan; "
                    "selisih waktu mulai-selesai merupakan kolom terpisah. Angka ini hanya "
                    "berlaku untuk dataset kanonik, bukan file yang diunggah."
                )
                st.caption(
                    "Catatan tanpa tidur tetap dipertahankan; nilai tidur yang hilang tidak diisi. "
                    "Nilai dan tanggal pada tabel mengikuti filter aktif."
                )
            canonical = load_research_dataset()
            canonical_sleep = int(canonical["sleep_duration_minutes"].notna().sum())
            canonical_missing = len(canonical) - canonical_sleep
            canonical_period = (
                f"{format_date_id(canonical['date'].min())} sampai "
                f"{format_date_id(canonical['date'].max())}"
            )
            st.caption(
                f"Dataset kanonik lengkap: {len(canonical):,} hari, "
                f"{len(canonical.columns)} kolom, {canonical_period}; "
                f"{canonical_sleep:,} catatan tidur terisi dan "
                f"{canonical_missing:,} kosong. Nilai kosong tidak diimputasi."
            )

    elif tab == "Pemeriksaan":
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
        limitations = [
            f"**Kelengkapan file aktif:** {valid_sleep} dari {len(df)} baris memiliki "
            "catatan durasi tidur; baris tanpa catatan tidak diisi dengan perkiraan.",
            "**Satuan dan waktu:** Makna kolom, batas hari aktivitas, dan zona waktu perlu "
            "dibaca bersama dokumentasi file sumber.",
        ]
        if has_uploaded_dataset():
            limitations.extend(
                [
                    "**Cakupan subjek:** Jumlah subjek dan asal data tidak dapat dipastikan "
                    "dari tabel harian saja.",
                    "**Interpretasi:** Hasil dan benchmark bergantung pada definisi variabel "
                    "serta waktu pencatatan dalam file yang diunggah.",
                ]
            )
        else:
            limitations.extend(
                [
                    "**Cakupan subjek:** Data kanonik berasal dari satu pengguna (N=1) dan "
                    "tidak mewakili populasi.",
                    "**Kebocoran informasi:** `sleep_interval_minutes` hampir identik dengan "
                    "target karena dihitung dari sesi yang sama. Kolom ini tidak dipakai "
                    "sebagai prediktor; benchmark menggunakan fitur hari sebelumnya.",
                ]
            )
        render_insight_panel(
            "Keterbatasan data dan metode",
            limitations,
            icon=":material/warning_amber:",
        )


def render_modeling_conclusions_page(*, show_header: bool = True) -> None:
    """Render the benchmark for the active upload or canonical project dataset."""
    if show_header:
        setup("Model & Kesimpulan", "Benchmark regresi kronologis yang dijalankan pada data berlabel.")
    if not require_active_dataset():
        return

    uploaded = has_uploaded_dataset()
    res = load_uploaded_benchmark_results() if uploaded else stages._load_model_results()
    if res.get("status") == "BLOCKED":
        render_callout(
            res.get("reason", "Data aktif belum memenuhi persyaratan benchmark."),
            title="Benchmark tidak dijalankan untuk file aktif",
            kind="warning",
        )
        return
    if res.get("status") == "UNAVAILABLE":
        render_callout(
            res.get("reason", "Dependency pemodelan belum tersedia."),
            title="Hasil benchmark belum tersedia",
            kind="warning",
        )
        return

    metrics = res.get("metrics", [])
    rf_imp = res.get("rf_feature_importance", {})
    lr_coef = res.get("lr_standardized_coef", {})
    train_n = int(res.get("train_samples", 0))
    test_n = int(res.get("test_samples", 0))
    train_range = res.get("train_date_range", ["-", "-"])
    test_range = res.get("test_date_range", ["-", "-"])
    if not metrics:
        render_callout(
            "Belum ada hasil benchmark yang dapat ditampilkan untuk sumber data ini.",
            title="Hasil benchmark tidak tersedia",
            kind="warning",
        )
        return

    best = min(metrics, key=lambda row: row["Test MAE (menit)"])
    baseline = next(
        (row for row in metrics if row["Model"] == "DummyRegressor (Baseline Median)"),
        None,
    )

    if uploaded:
        benchmark_scope = (
            "Perhitungan memakai seluruh CSV yang diunggah, terlepas dari filter visual "
            "tanggal/jenis hari."
        )
    else:
        benchmark_scope = (
            "Hasil ini adalah benchmark arsip dataset kanonik dan tidak dihitung ulang "
            "pada halaman ini."
        )
    render_callout(
        f"Benchmark membandingkan Dummy Regressor, Linear Regression, dan Random Forest, "
        f"dengan evaluasi MAE, RMSE, dan R². {benchmark_scope} Benchmark yang tersedia "
        f"mencakup "
        f"**{int(res.get('total_labeled', train_n + test_n))} target valid** "
        f"(split tanpa pengacakan: "
        f"{train_n} latih `{format_date_dmy(train_range[0])}–{format_date_dmy(train_range[1])}` "
        f"dan {test_n} uji `{format_date_dmy(test_range[0])}–{format_date_dmy(test_range[1])}`) "
        "dengan fitur lag, ringkasan 7 hari sebelumnya, dan kalender. Hasil ini eksploratif, "
        "bukan bukti kesiapan penggunaan operasional.",
        title="Cakupan & batas benchmark",
        kind="info",
    )

    tab = _page_choice(
        "Bagian model",
        ["Hasil model", "Fitur penting", "Kesimpulan"],
        key="modeling_conclusions_tab",
        default="Hasil model",
    )

    if tab == "Hasil model":
        metric_by_model = {row["Model"]: row for row in metrics}
        baseline = metric_by_model.get("DummyRegressor (Baseline Median)")
        random_forest = metric_by_model.get("RandomForestRegressor")

        metric_cards(
            [
                KPIItem(
                    label="Model terbaik (Test MAE)",
                    value=f"{best['Test MAE (menit)']:.2f} mnt",
                    caption=f"{best['Model']} · Test R² = {best['Test R2']:.4f}",
                ),
                KPIItem(
                    label="RandomForest (Test MAE)",
                    value=(
                        f"{random_forest['Test MAE (menit)']:.2f} mnt"
                        if random_forest
                        else "Tidak tersedia"
                    ),
                    caption=(
                        f"Test R² = {random_forest['Test R2']:.4f}"
                        if random_forest
                        else "Model tidak dihitung"
                    ),
                ),
                KPIItem(
                    label="Baseline Dummy (Test MAE)",
                    value=(
                        f"{baseline['Test MAE (menit)']:.2f} mnt"
                        if baseline
                        else "Tidak tersedia"
                    ),
                    caption=(
                        f"Test R² = {baseline['Test R2']:.4f}"
                        if baseline
                        else "Baseline tidak dihitung"
                    ),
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

        render_callout(
            f"{best['Model']} memiliki galat absolut rata-rata terendah pada periode uji "
            f"({best['Test MAE (menit)']:.1f} menit). R² = {best['Test R2']:.3f} menunjukkan "
            "bahwa model hanya menjelaskan sebagian kecil variasi pada periode ini. Satu "
            "periode uji belum membuktikan kinerja pada periode atau pengguna lain.",
            title="Interpretasi hasil evaluasi",
            kind="info",
        )
        st.caption(
            "MAE adalah rata-rata selisih absolut antara prediksi dan catatan aktual, dalam "
            "menit; lebih rendah berarti galat rata-rata lebih kecil. R² membandingkan "
            "kemampuan model menjelaskan variasi dengan patokan rata-rata."
        )

    elif tab == "Fitur penting":
        if rf_imp or lr_coef:
            stages._render_feature_interpretation_charts(rf_imp, lr_coef)
        feature_bullets = []
        if rf_imp:
            top_feature, importance = max(rf_imp.items(), key=lambda item: item[1])
            feature_bullets.append(
                f"Fitur dengan importance Random Forest terbesar adalah "
                f"`{top_feature}` ({importance:.4f}); importance bukan efek kausal."
            )
        if lr_coef:
            top_coef, coefficient = max(lr_coef.items(), key=lambda item: abs(item[1]))
            feature_bullets.append(
                f"Koefisien Linear Regression terbesar secara absolut adalah "
                f"`{top_coef}` ({coefficient:.4f}); interpretasi bergantung pada "
                "skala fitur dan kolinearitas."
            )
        if not feature_bullets:
            feature_bullets.append("Interpretasi fitur tidak tersedia untuk hasil ini.")
        render_insight_panel(
            "Interpretasi fitur dari benchmark aktif",
            feature_bullets,
            icon=":material/psychology:",
        )

    else:
        render_insight_panel(
            "Kesimpulan & rekomendasi",
            [
                f"Benchmark memakai {train_n} catatan untuk melatih dan {test_n} untuk menguji; "
                "pemisahan mengikuti urutan waktu.",
                (
                    f"Galat rata-rata terkecil pada periode uji berasal dari `{best['Model']}` "
                    f"({best['Test MAE (menit)']:.1f} menit), dibanding baseline sederhana "
                    f"({baseline['Test MAE (menit)']:.1f} menit)."
                    if baseline
                    else f"Galat rata-rata model terbaik adalah {best['Test MAE (menit)']:.1f} "
                    "menit; hasil baseline tidak tersedia untuk perbandingan."
                ),
                "Selisih dari baseline kecil dan R² rendah. Data tambahan, definisi waktu yang "
                "terverifikasi, dan pengujian pada periode lain diperlukan sebelum menilai "
                "manfaat prediksi.",
                "Periksa dokumentasi sumber untuk memastikan definisi target, satuan, dan "
                "ketersediaan fitur; hasil benchmark tidak menyelesaikan verifikasi provenance.",
            ],
            icon=":material/check_circle:",
        )


def render_ten_stages_page(*, show_header: bool = True) -> None:
    """3-column profile-style stage cards -> AdminCN-style profile detail view."""
    import html

    from theme.tokens import get_color_tokens

    colors = get_color_tokens()

    active_detail = st.session_state.get("ten_stages_open_detail")
    if isinstance(active_detail, int) and 1 <= active_detail <= len(STAGE_REGISTRY):
        info = STAGE_BY_NUMBER[active_detail]
        clean_title = info.title.split(". ", 1)[1] if ". " in info.title else info.title
        is_done = info.status.upper() == "COMPLETED"
        badge_cls = "si-hero-badge-ok" if is_done else "si-hero-badge-warn"

        # Hero Profile Banner (AdminCN-style; CSS lives globally in theme/styles.py)
        st.html(
            f"""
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
                <span class="si-hero-badge {badge_cls}">{html.escape(info.status)}</span>
              </div>
            </div>
            """
        )
        if st.button(
            "Kembali ke daftar tahap",
            icon=":material/arrow_back:",
            type="tertiary",
            key="back_to_ten_stages_btn",
        ):
            st.session_state["ten_stages_open_detail"] = None
            st.rerun()

        # 2-Column AdminCN Profile Body (Left Info + Controls Rail | Right Stage Content)
        left_rail, main_area = st.columns([3.4, 8.6], gap="medium")

        with left_rail:
            with st.container(border=True):
                st.html(
                    f"""
                    <div style="display:flex;flex-direction:column;gap:0.65rem;">
                      <div>
                        <div style="font-size:0.70rem;font-weight:600;letter-spacing:0.06em;
                                    color:{colors.text_muted};margin-bottom:0.25rem;">
                          TENTANG TAHAP
                        </div>
                        <div style="font-size:0.84rem;color:{colors.text_secondary};
                                    line-height:1.45;">
                          {html.escape(info.summary)}
                        </div>
                      </div>
                      <div style="border-top:1px solid {colors.border};padding-top:0.6rem;">
                        <div style="font-size:0.70rem;font-weight:600;letter-spacing:0.06em;
                                    color:{colors.text_muted};margin-bottom:0.25rem;">
                          BUKTI &amp; ARTEFAK
                        </div>
                        <div style="font-size:0.80rem;color:{colors.text_muted};line-height:1.4;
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

            with st.container(border=True, key="si_substage_nav"):
                st.html(
                    f'<div style="font-size:0.70rem;font-weight:600;letter-spacing:0.06em;'
                    f'color:{colors.text_muted};margin-bottom:0.2rem;">SUB-TAHAP</div>'
                )
                for idx, sub in enumerate(info.substages):
                    is_active = sub == selected_sub
                    if st.button(
                        sub,
                        key=f"substage_nav_{active_detail}_{idx}",
                        icon=":material/description:" if is_active else ":material/article:",
                        type="secondary" if is_active else "tertiary",
                        width="stretch",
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
                        <div style="font-size:0.78rem;color:{colors.text_muted};line-height:1.5;
                                    margin-bottom:0.5rem;">
                          <div>
                            <strong style="color:{colors.text_primary};">
                              {p_start} – {p_end}
                            </strong>
                          </div>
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

    if show_header:
        setup("Tahap Data Science", "Lampiran teknis berisi keputusan dan bukti tiap tahap.")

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
                    width="stretch",
                ):
                    st.session_state["ten_stages_open_detail"] = stage.number
                    st.rerun()
