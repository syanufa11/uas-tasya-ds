# Tujuan teknis Data Science — Samsung Health

## Konteks dan status

Objektif proyek adalah membantu satu pengguna memahami pola aktivitas fisik dan
tidur dalam catatan Samsung Health melalui analisis yang terstruktur dan
memperhatikan kualitas serta privasi data. Hasil dibatasi pada satu pengguna,
tidak digeneralisasi ke populasi, dan bukan penilaian atau rekomendasi medis.

Benchmark regresi kronologis telah dijalankan pada dataset kanonik
`data_processed/samsung_health_merged.csv` yang berisi 740 baris kalender dan
419 observasi berlabel `sleep_duration_minutes`. Pemisahan 80/20 tanpa shuffle
menghasilkan 335 observasi latih dan 84 observasi uji. Hasil model resmi beserta
metriknya dicatat di `reports/focused_analysis/model_results.json`.

## 1. Tujuan EDA

EDA memahami struktur, tipe, cakupan waktu, kelengkapan, duplikasi, nilai tidak
wajar, serta definisi dan satuan variabel sebelum menarik kesimpulan. Pola
aktivitas dan tidur disajikan secara deskriptif; aktivitas pada tanggal yang
sama belum tentu mendahului sesi tidur, sehingga korelasi tidak membuktikan
sebab-akibat.

## 2. Tujuan dashboard

Dashboard menyajikan ringkasan dan visualisasi untuk membantu eksplorasi tren
aktivitas, tidur, serta kelengkapan catatan. Dashboard mendukung eksplorasi
data, bukan diagnosis atau klaim kausal. Tampilan publik menggunakan data demo
sintetis, bukan temuan dari data kesehatan pengguna.

## 3. Rancangan benchmark regresi

Target adalah `sleep_duration_minutes`. Baris tanpa label tidak diimputasi
sebagai target. Tujuh prediktor terdiri atas aktivitas dan durasi tidur
terdahulu, ringkasan bergulir tujuh hari yang hanya memakai observasi
sebelumnya, serta fitur kalender. Model yang dibandingkan adalah
`DummyRegressor` sebagai baseline, `LinearRegression`, dan
`RandomForestRegressor`.

Observasi berlabel diurutkan berdasarkan tanggal dan dibagi secara kronologis
80/20 tanpa shuffle:

- **Train:** 335 observasi, 2025-09-25 s.d. 2026-08-25.
- **Test:** 84 observasi, 2026-08-26 s.d. 2026-11-18.

Imputasi median dan standardisasi `LinearRegression` berada di dalam pipeline
scikit-learn dan di-fit hanya pada fold latih. Informasi target masa depan
tidak digunakan untuk membentuk fitur historis.

## 4. Integritas data dan batasan metodologis

Gate kesiapan menandai data `READY` jika kolom wajib tersedia, tanggal tidak
hilang atau terduplikasi, nilai numerik tidak negatif atau tak hingga, dan
terdapat setidaknya satu target berlabel. Masalah lain tetap disajikan sebagai
peringatan atau batasan, tetapi tidak memblokir benchmark eksploratif.

Batasan dan asumsi yang perlu dipertimbangkan:

1. Batas hari aktivitas UTC/Asia-Jakarta belum dikonfirmasi secara independen.
2. Satuan `active_time_minutes` merupakan konversi empiris dari ekspor sumber.
3. Konversi timestamp tidur dari UTC ke `+07:00` mengacu pada metadata integrasi.
4. Dataset memilih sesi terpanjang per tanggal bangun secara retrospektif.
   Karena itu, hasil merupakan benchmark eksploratif, bukan validasi prediksi
   prospektif.
5. Seluruh data berasal dari satu pengguna (`N = 1`); hasil tidak dapat
   digeneralisasi ke populasi dan tidak mendukung kesimpulan klinis.

## 5. Evaluasi model

Metrik berikut berasal dari benchmark pada split yang sama dan dicatat dalam
artefak hasil resmi:

| Model | Train MAE (menit) | Test MAE (menit) | Test RMSE (menit) | Test R² |
| --- | ---: | ---: | ---: | ---: |
| DummyRegressor (Baseline Median) | 81,55 | 75,81 | 92,70 | -0,0355 |
| LinearRegression | 79,71 | 72,28 | 87,10 | 0,0859 |
| RandomForestRegressor | 63,26 | 73,95 | 90,60 | 0,0108 |

`LinearRegression` memperoleh Test MAE terkecil di antara ketiga model pada
benchmark ini. Test R² yang rendah menunjukkan daya jelas terbatas pada periode
uji. Perbandingan ini tidak membuktikan hubungan kausal atau performa pada
pengguna lain.

## 6. Reproduksibilitas

Audit dan split dapat diperiksa melalui `scripts/transform_samsung_health.py`;
model dijalankan melalui `src/modeling/models.py`
(`run_chronological_benchmark`) dan notebook
`notebooks/samsung_health_modeling.ipynb`. Notebook memverifikasi kesamaan
ukuran split dan metrik dengan artefak hasil resmi.
