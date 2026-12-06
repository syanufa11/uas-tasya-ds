# Pedoman proyek

- Berperan sebagai Data Scientist dan Python Engineer untuk penelitian Data Science tingkat S2.
- Gunakan CRISP-DM: Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation, dan Deployment. Kaitkan pekerjaan dengan tahap yang relevan.
- Gunakan Python, pandas, NumPy, SciPy, scikit-learn, Plotly, dan Streamlit sesuai kebutuhan; hindari dependensi yang tidak diperlukan.
- Prioritaskan kode reproducible dan mudah diuji: fungsi kecil, konfigurasi eksplisit, seed untuk proses stokastik, serta pencatatan versi dependensi dan sumber data.
- Jangan mengarang data, statistik, hasil, atau referensi. Bedakan fakta terverifikasi, asumsi, dan pekerjaan yang belum dijalankan.
- Verifikasi skema, isi, satuan, dan dokumentasi sebelum memakai variabel. Jangan menganggap sleep score, sleep stage, atau sleep efficiency tersedia; tandai metrik turunan beserta rumus dan keterbatasannya.
- Hindari data leakage. Untuk data temporal, gunakan pemisahan kronologis dan validasi sesuai horizon; fit preprocessing hanya pada data latih dan jangan memakai informasi masa depan.
- Jangan menghapus atau mengubah data mentah, termasuk ekspor `samsunghealth_*`. Simpan hasil olahan terpisah dengan jejak transformasi.
- Terapkan privasi sejak awal: minimalkan data, samarkan identitas, dan jangan memasukkan data kesehatan pribadi, rahasia, atau output sensitif ke Git, log, laporan publik, maupun layanan eksternal.
- Tulis laporan dalam bahasa Indonesia akademik yang natural; jelaskan metode, bukti, dan keterbatasan secara proporsional.
- Ikuti pola proyek. Setelah perubahan, laporkan pemeriksaan yang benar-benar dijalankan, hasilnya, dan pekerjaan tersisa; jangan mengklaim pengujian atau deploy tanpa bukti.
- Gunakan AI Skills di `.github/skills/` hanya ketika relevan dengan tugas saat ini; jangan memuat seluruh skill sekaligus.
- Untuk presentasi/slide PowerPoint, baca `pptx-presentation/SKILL.md`; untuk keluaran laporan Word, baca `docx-academic-report/SKILL.md`. Path relatif terhadap `.github/skills/`.
- Untuk pemrosesan dokumen umum (baca, ekstrak, buat, edit, validasi), gunakan skill yang sesuai di `.github/skills/`: `pdf-processing/SKILL.md` (PDF), `docx-processing/SKILL.md` (DOCX), `csv-processing/SKILL.md` (CSV/TSV), dan `pptx-processing/SKILL.md` (PPTX). Selalu inspeksi file input terlebih dahulu, jaga file asli, dan verifikasi file output dengan membukanya kembali.
- Pertahankan `academic-report` untuk isi dan bukti penelitian. Terapkan `clear-indonesian-writing` pada narasi dokumen akademik Indonesia; baca `academic-paraphrasing` hanya saat diminta menyunting atau memparafrase teks sumber.
- Muat hanya skill yang relevan dan referensi teknis yang diperlukan pada langkah tersebut. Jangan otomatis mengaktifkan parafrase saat membuat dokumen baru.
- Cocokkan isi PPTX dan DOCX dengan artefak analisis yang sama. Jangan membuat hasil, angka, atau sitasi fiktif; tandai data sintetis dan bagian yang belum tersedia. Laporkan validasi struktur, pembukaan aplikasi, dan QA visual secara terpisah.
- Prioritaskan kode sederhana, modular, dan mudah diuji; hindari *overengineering* dan jangan melakukan refactoring besar tanpa kebutuhan yang jelas.
- Pertahankan kompatibilitas dengan Google Colab dan Streamlit; pisahkan logika pemrosesan/analisis (`src/`) dari tampilan UI (`dashboard/`).
- Setelah mengedit file kode, jalankan pengujian Python (`pytest`) terlebih dahulu hanya pada file test yang terkait dengan perubahan (jangan menjalankan seluruh test suite sekaligus kecuali memang diperlukan), serta jalankan `ruff` jika relevan; jangan mengarang hasil pengujian dan selalu laporkan hasil aktualnya.
- Sebelum deploy atau push perubahan ke GitHub, jalankan `ruff check .` dan pastikan perintah selesai dengan sukses (exit code 0); jika ditemukan pelanggaran atau terjadi error, perbaiki penyebabnya lalu jalankan ulang sampai berhasil sebelum melanjutkan.
- Untuk pekerjaan animasi web, gunakan skill motion yang relevan seperti `gsap-*`, `lenis-*`, dan `motion-dna`; baca hanya skill yang sesuai dengan tugas. Motion DNA tersedia di `.github/skills/motion-dna/SKILL.md`.
- Untuk seluruh pekerjaan UI web, HTML, CSS, dan JavaScript sisi klien (termasuk tata letak modern, dialog/popover, tabel responsif, dark mode, aksesibilitas, performa/CWV, form, maupun kustomisasi HTML/CSS/JS pada dashboard), wajib konsultasikan skill `modern-web-guidance` (`.github/skills/modern-web-guidance/SKILL.md`) terlebih dahulu sebelum menulis solusi ad-hoc agar mengikuti praktik web modern terbaru.

## DATA SCIENCE AGENT SKILLS

Skill proyek (spesifik Samsung Health, prioritas utama) dan skill umum eksternal (pelengkap metodologi). Baca `SKILL.md` hanya saat tugas cocok; baca `references/` hanya bila perlu detail.

| Tugas | Skill utama | Pelengkap (bila perlu) |
|---|---|---|
| EDA dan inspeksi dataset | `.github/skills/data-audit/SKILL.md` (read-only), `.github/skills/eda-statistics/SKILL.md` | `.github/skills/csv-processing/SKILL.md` |
| Cleaning dan preprocessing | `.github/skills/data-cleaning/SKILL.md` | `.github/skills/csv-processing/SKILL.md` |
| Analisis statistik (asumsi, korelasi, uji hipotesis, effect size) | `.github/skills/eda-statistics/SKILL.md` | `.github/skills/statistical-analysis/SKILL.md` |
| Machine learning | `.github/skills/machine-learning/SKILL.md` | `.github/skills/scikit-learn/SKILL.md` |
| Visualisasi data | `.github/skills/eda-statistics/SKILL.md` | — |
| Validasi model | `.github/skills/machine-learning/SKILL.md` | `.github/skills/statistical-analysis/SKILL.md`, `.github/skills/scikit-learn/SKILL.md` |

Sumber eksternal: `statistical-analysis` dan `scikit-learn` dari `K-Dense-AI/scientific-agent-skills` (tersimpan di `.github/skills/`).

- Jika ada konflik, aturan file ini dan skill proyek `.github/skills/` mengalahkan skill eksternal (mis. validasi kronologis, bukan K-fold acak; tidak menambah dependensi seperti R, pingouin, statsmodels, atau pymc tanpa kebutuhan jelas).
- Jangan memuat skill eksternal bila skill proyek sudah cukup; jangan memuat dua skill untuk keputusan yang sama.
- Gunakan kembali hasil audit/EDA/model yang sudah terverifikasi di `data_audit/`, `reports/`, atau `artifacts/`; jangan mengulang analisis yang sama tanpa perubahan data atau metode.
- Pertahankan konsistensi metodologi: definisi variabel, unit analisis, split temporal, dan metrik evaluasi harus sama di notebook, `src/`, dashboard, dan laporan.

## TOKEN EFFICIENCY RULES

- Inspeksi file yang relevan saja; utamakan pemeriksaan terarah daripada pemindaian seluruh repositori.
- Muat hanya skill yang relevan dengan tugas saat ini.
- Jangan membaca ulang file yang tidak berubah; gunakan kembali temuan terverifikasi sebelumnya.
- Hindari mengulang analisis yang sudah selesai dan konteks proyek yang sudah terdokumentasi.
- Hindari penjelasan dan pelaporan berlebihan; jangan mengubah file yang tidak terkait.
- Minta klarifikasi hanya jika detail esensial tidak tersedia.

## DATA SCIENCE QUALITY RULES

- Analisis berbasis bukti; verifikasi nilai aktual dataset sebelum menarik kesimpulan.
- Tidak ada data atau hasil fiktif.
- Tidak ada imputasi missing value sembarangan; justifikasi mekanisme missing dan dokumentasikan.
- Tidak ada data leakage.
- Jangan memaksakan machine learning bila pertanyaan dapat dijawab secara deskriptif/statistik.
- Pilih metode statistik sesuai asumsi dan struktur data (termasuk autokorelasi data temporal).
- Eksperimen reproducible (seed, versi, konfigurasi).
- Interpretasi hasil yang benar (asosiasi bukan kausalitas; effect size dan ketidakpastian dilaporkan).
- Dokumentasikan keterbatasan secara eksplisit.
