# Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health

Pipeline dataset lokal: lihat [panduan integrasi](docs/dataset_integration.md).
CSV asli dan laporan hasil integrasi tetap privat; validasi waktu/satuan yang belum
selesai ditandai dalam laporan lokal.

Proyek Data Science tingkat S2 untuk audit, pembersihan, analisis pola dan konsistensi tidur, serta visualisasi dashboard berbasis ekspor data pribadi Samsung Health menggunakan kerangka kerja **CRISP-DM** (*Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation, Deployment*).

---

## 1. Tujuan Project

- Melakukan audit *read-only* terhadap struktur, skema, tipe data, kelengkapan, dan rentang waktu pada ekspor mentah Samsung Health.
- Menyiapkan alur pembersihan dan transformasi data yang *reproducible* tanpa mengubah data mentah dan tanpa *data leakage* pada data temporal.
- Menganalisis pola durasi, waktu tidur/bangun, serta konsistensi tidur (termasuk perbandingan hari kerja dan akhir pekan).
- Menyediakan dashboard interaktif berbasis Streamlit untuk eksplorasi metrik kualitas data, pola tidur, dan metodologi penelitian (saat ini menggunakan data demo sintetis yang aman untuk publikasi).

Dokumentasi latar belakang, masalah pengguna, objektif bisnis, manfaat, dan
luaran yang diharapkan tersedia di
[`docs/objektif-bisnis.md`](docs/objektif-bisnis.md).

---

## 2. Sumber Data dan Keterbatasannya

- **Sumber data utama**: Ekspor lokal Samsung Health (`samsunghealth_*/`) yang disimpan secara privat di komputer lokal dan **tidak** diunggah ke GitHub.
- **Data demo dashboard**: `src/samsung_health/dashboard_data.py` menyediakan dataset demo aktif; `dashboard/common.py` mempertahankan helper kompatibilitas (`synthetic_sleep()` dan `synthetic_quality()`) dengan penanda eksplisit bahwa data tersebut adalah **demo sintetis**, bukan data Samsung Health asli.
- **Keterbatasan data**:
  - Ekspor Samsung Health bersifat personal (*single-subject*), sehingga hasilnya tidak dapat digeneralisasikan ke populasi luas.
  - Skema ekspor Samsung Health memiliki *preamble* khusus (`com.samsung.*`), format waktu campuran (epoch ms/detik maupun string ISO), serta potensi *missing values*, sesi tumpang-tindih (*overlapping*), atau inkonsistensi zona waktu.
  - Variabel seperti *sleep score*, *sleep stage*, atau *sleep efficiency* tidak selalu tersedia di semua perangkat/ekspor dan tidak diasumsikan ada sebelum diverifikasi melalui audit.
  - Data mentah tidak disertakan di repositori demi menjaga privasi.

---

## 3. Struktur Project

```text
uas-tasya-ds/
├── .github/                 # Instruksi, skills, dan workflow CI
├── .agents/                 # Sumber skill dan integrasi agent lokal
│   ├── skills/              # Sumber skill bersama
│   └── integrations/        # Konfigurasi skill untuk berbagai agent (lokal)
├── .streamlit/              # Konfigurasi Streamlit tingkat project
├── dashboard/               # Aplikasi Streamlit, halaman, aset, dan dependensinya
├── docs/                    # Dokumentasi metode, dataset, dashboard, dan deployment
├── notebooks/               # Notebook eksplorasi dan pemodelan
├── presentations/           # Bahan presentasi (lokal/diabaikan Git)
├── reports/                 # Laporan analisis (laporan data privat diabaikan Git)
├── requirements/            # Daftar dependensi per kebutuhan
├── scripts/                 # Audit, validasi, dan pipeline yang dapat dijalankan
├── src/                     # Kode Python: samsung_health dan modeling
├── tests/                   # Pengujian pipeline, model, privasi, dan dashboard
├── data_audit/              # Hasil audit privat (lokal/diabaikan Git)
├── data_processed/          # Dataset olahan privat (lokal/diabaikan Git)
├── pyproject.toml            # Konfigurasi Ruff dan pytest
├── requirements.txt          # Dependensi utama
└── README.md                 # Panduan project
```

> Skill terkelola project berada di `.github/skills/`. Sumber bersama tersimpan di
> `.agents/skills/`, sedangkan integrasi berbagai agent telah dikelompokkan di
> `.agents/integrations/` dan diabaikan Git. `data/skills/` masih menjadi junction
> ke sumber skill bersama. Data Samsung Health, hasil audit, dan dataset olahan
> tetap lokal dan dikecualikan dari Git.
---

## 4. Teknologi

<p>
  <img src="dashboard/assets/icons/technology/Python-Dark.svg" width="40" height="40" alt="Python">
  <img src="dashboard/assets/icons/technology/Github-Dark.svg" width="40" height="40" alt="GitHub">
</p>

Logo teknologi: [Skill Icons](https://github.com/tandpfun/skill-icons), lisensi MIT.
Ikon antarmuka: [Lucide](https://lucide.dev/), SVG lokal berlisensi ISC dengan
atribusi Feather. Rincian: [sistem ikon dashboard](docs/icon_system.md).

- **Bahasa**: Python 3.x
- **Dashboard & Visualisasi**: Streamlit (`>=1.67,<2`), Plotly, Altair
- **Pengolahan Data**: pandas, NumPy
- **Kerangka Kerja & Dokumentasi**: CRISP-DM, Git, Markdown

---

## 5. Cara Instalasi

1. **Clone repositori:**
   ```bash
   git clone <url-repositori>
   cd uas-tasya-ds
   ```

2. **Buat dan aktifkan virtual environment (disarankan):**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. **Instal dependensi dashboard:**
   ```bash
   pip install -r dashboard/requirements.txt
   ```

---

## 6. Cara Menjalankan Dashboard

Jalankan perintah berikut dari root proyek:

```bash
streamlit run dashboard/app.py
```

Dashboard akan terbuka di browser (default `http://localhost:8501`) dengan struktur navigasi **Ringkasan Eksekutif + 10 Tahap Data Science** (sesuai `dashboard/app.py`):

- **Ringkasan Eksekutif:** *Ringkasan & Peta 10 Tahap* (`overview`)
- **Tahap 1–2 (Bisnis & Data):** *1. Business Understanding*, *2. Mengumpulkan Data*
- **Tahap 3–4 (Telaah & Validasi):** *3. Menelaah Data* (terintegrasi dengan analitik pola tidur, konsistensi, aktivitas fisik, dan relasi tidur–aktivitas), *4. Memvalidasi Data*
- **Tahap 5–7 (Persiapan & Konstruksi):** *5. Menentukan Objek Data*, *6. Membersihkan Data*, *7. Mengkonstruksi Data*
- **Tahap 8–10 (Label, Model & Evaluasi):** *8. Menentukan Label Data*, *9. Membangun Model*, *10. Mengevaluasi Hasil Pemodelan* (serta *UI Playground* opsional pada mode pengembang `?dev=1`)

Seluruh tampilan publik menggunakan data demo sintetis apabila dataset lokal privat tidak tersedia.

---

## 7. Cara Menjalankan Pengujian

Jalankan pemeriksaan berikut dari root proyek (tidak memerlukan data Samsung Health pribadi):

- **Pemeriksaan sintaks Python:**
  ```bash
  python -m compileall -q src dashboard scripts tests
  ```
- **Lint dengan Ruff (sama dengan GitHub Actions):**
  ```bash
  ruff check .
  ```
- **Pemeriksaan format kode dengan Ruff:**
  ```bash
  ruff format --check .
  ```
- **Unit test dan smoke test (`pytest`):**
  ```bash
  pytest -v
  ```
- **Pemeriksaan privasi & file sensitif sebelum commit:**
  ```bash
  python scripts/check_privacy.py
  ```
- **Menjalankan audit data lokal (hanya jika folder `samsunghealth_*` tersedia secara lokal):**
  ```bash
  python scripts/audit_samsung_health.py
  ```

---

## 8. CI/CD dan Deployment (Streamlit Community Cloud)

- **CI otomatis:** Workflow `.github/workflows/ci.yml` berjalan pada setiap `push` ke `main`, `pull_request` ke `main`, serta `workflow_dispatch` untuk menjalankan pemeriksaan sintaks, Ruff, `pytest`, validasi konfigurasi/import Streamlit, dan guard privasi.
- **Free Hosting:** Target deployment menggunakan **Streamlit Community Cloud** (`https://share.streamlit.io/`) dengan branch `main` dan entrypoint `dashboard/app.py` (mode demo sintetis, tanpa dataset pribadi).
- Panduan lengkap arsitektur CI/CD, langkah deployment, pembaruan dashboard, dan troubleshooting tersedia di [docs/deployment.md](docs/deployment.md).

### Checklist Command Sebelum Push / Deploy

Jalankan perintah berikut dari root proyek sebelum `git push` agar seluruh step di `.github/workflows/ci.yml` dipastikan lulus dan bebas error saat deploy:

**Windows (PowerShell):**
```powershell
python -m compileall -q src dashboard scripts tests; ruff check .; pytest -v; python scripts/check_privacy.py
```

**Linux / macOS (Bash):**
```bash
python -m compileall -q src dashboard scripts tests && ruff check . && pytest -v && python scripts/check_privacy.py
```

Jika ingin auto-fix error lint/format Ruff sebelum dicek ulang:
```bash
ruff check --fix . && ruff format .
```

---

## 9. Kebijakan Privasi

Proyek ini menerapkan prinsip *privacy-by-design*:

1. **Data mentah tetap lokal:** Folder ekspor `samsunghealth_*/` bersifat *read-only*, tidak dimodifikasi, dan dikecualikan melalui `.gitignore`.
2. **Audit dan hasil olahan bersifat privat:** Seluruh isi `data_audit/`, dataset mentah, maupun dataset hasil *cleaning* tidak pernah di-commit ke Git atau diunggah ke layanan eksternal.
3. **Pemisahan CSV demo sintetis:** `.gitignore` tidak memblokir `*.csv` secara global agar dataset sintetis yang aman untuk demo tetap dapat dikelola di repositori jika diperlukan, sementara seluruh folder data nyata dan file berpola identitas/kesehatan tetap diblokir.
4. **Tanpa kredensial atau PII di repositori:** File `.env`, kunci privat, token, serta informasi identitas pribadi (PII) dan kesehatan dilarang masuk ke riwayat Git, log, maupun laporan publik.

---

## 10. Atribusi & Lisensi Referensi

Praktik pengembangan perangkat lunak Python pada AI Skills (`.github/skills/python-*`) diadaptasi dari materi **Intermediate Research Software Development Skills (Python)** oleh [The Carpentries Incubator](https://github.com/carpentries-incubator/python-intermediate-development):

- Materi instruksional diadaptasi di bawah lisensi **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
- Contoh kode program mengikuti lisensi **MIT**.


## Dashboard analitik

Skill orisinal `build-admin-panel` tersedia untuk Copilot di `.github/skills/`.
Dashboard tetap Streamlit dengan Plotly dan analisis Altair yang dipertahankan.
Filter bersama meliputi periode, jendela hari, dan jenis hari. Tema terang/gelap
tersedia pada menu Settings > Appearance. Semua angka publik bersifat sintetis;
korelasi tidak menyatakan sebab-akibat.

Audit lisensi, keputusan Tailwind, desain, dan bukti pengujian dijelaskan dalam
[catatan dashboard](docs/dashboard-analytics.md). URL hosting produksi belum tercatat;
verifikasi CI dan tampilan deployment harus dilakukan terpisah.
## Model Machine Learning

Notebook pemodelan (`notebooks/samsung_health_modeling.ipynb`) dan pipeline diagnostik tersedia pada
[`docs/modeling-readiness.md`](docs/modeling-readiness.md).
Ringkasan pelabelan target, konfigurasi model (*LinearRegression*, *RandomForestRegressor*, dan *DummyRegressor* pada *split* kronologis 80/20), serta hasil evaluasi ditampilkan secara terintegrasi pada halaman **Tahap 8–10** di dashboard (*Menentukan Label Data*, *Membangun Model*, dan *Mengevaluasi Hasil Pemodelan*). Laporan dan grafik kesehatan aktual hanya disimpan lokal pada direktori yang diabaikan Git.


