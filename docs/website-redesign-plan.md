# Rencana Redesign Website Sleep Insights

## Sumber dan validasi

Notebook utama `notebooks/samsung_health_modeling.ipynb` menjadi acuan cakupan analisis. CSV kanonik `data_processed/samsung_health_merged.csv` berisi 740 baris dan 12 kolom; rentang yang dinyatakan notebook adalah 9 November 2024–18 November 2026. Target `sleep_duration_minutes` terisi 419 baris dan kosong pada 321 baris. Periode utama yang ditetapkan notebook adalah 1 Oktober 2025–18 November 2026 (414 tanggal kalender), dengan 413 catatan tidur dan 414 catatan aktivitas.

Notebook memuat parsing tanggal, pengurutan kronologis, pemisahan periode utama, pemeriksaan nilai hilang/duplikasi/rentang/outlier tanpa imputasi target, ringkasan deskriptif dan circular mean waktu tidur/bangun, pola hari dalam minggu dan weekday/weekend, distribusi/tren, serta korelasi Pearson dan Spearman kontemporer. Fitur benchmark adalah tujuh fitur lag/rolling dan kalender; `sleep_interval_minutes` tidak dipakai karena dibentuk dari interval sesi yang sama dengan target dan berisiko membocorkan informasi.

Audit saat ini berstatus `READY`; benchmark kronologis 80/20 benar-benar dijalankan pada 335 data latih dan 84 data uji. Artefak `reports/focused_analysis/model_results.json` mencatat DummyRegressor (MAE uji 75,81; RMSE 92,70; R² −0,0355), LinearRegression (MAE 72,28; RMSE 87,10; R² 0,0859), dan RandomForestRegressor (MAE 73,95; RMSE 90,60; R² 0,0108), dalam menit untuk MAE/RMSE. LinearRegression unggul pada MAE uji, tetapi R² rendah menunjukkan daya jelas prediktif terbatas. Angka historis pada prompt yang menyatakan status BLOCKED tidak cocok dengan notebook dan artefak yang sekarang tersedia.

Temuan deskriptif notebook: durasi tidur periode utama rata-rata 407,14 menit dan median 420 menit; circular mean mulai tidur 23:26 dan bangun 06:15. Korelasi tanggal yang sama lemah dan negatif (langkah r Pearson −0,1353; waktu aktif −0,1399; n=413). Ini asosiasi eksploratif, bukan sebab-akibat. Data berasal dari satu individu (N=1), bukan validasi fisiologis atau saran medis.

## Pemetaan alur riset ke website

| Halaman | Tujuan dan komponen |
|---|---|
| Ringkasan | Pertanyaan dan tujuan studi, cakupan dataset dan periode utama, jumlah catatan valid, temuan tidur/aktivitas/korelasi, status benchmark, dan batas generalisasi. Hindari mengulang KPI di bagian lain. |
| Hasil Analisis | Topik tidur, aktivitas, dan hubungan; tiap grafik menyebut variabel/satuan, interpretasi singkat, dan batas interpretasi. Filter tanggal memakai periode aktif dan harus terlihat. |
| Data & Kesimpulan | Struktur kolom, kelengkapan dan pemeriksaan kualitas, preprocessing non-destruktif, definisi fitur, kebocoran, split kronologis, metrik benchmark aktual, kesimpulan, keterbatasan, serta lampiran tahapan CRISP-DM. |

## Sistem presentasi

Pertahankan Streamlit dan komponen reusable yang ada. Gunakan Poppins, primary `#4e37b2`, latar `#fafbfe`, surface putih, teks `#585858`, radius panel 15px, serta palet grafik konsisten dan dapat dibedakan. Gunakan aksen semantik dengan hemat. Navigasi tetap tiga tujuan utama dengan selector topik untuk menghindari menu panjang. Komponen KPI hanya menampilkan angka yang menjawab pertanyaan riset; tabel mempertahankan format dan keterangan unit.

## Batas implementasi dan pemeriksaan

Tampilan membaca data aktif melalui helper SSOT yang ada; jangan menyalin angka dinamis sebagai konstanta UI. Dataset unggahan tetap diberi label sumber dan semantik yang belum terverifikasi. Jangan membuat grafik prediksi atau klaim kesehatan. Periksa konsistensi periode, jumlah observasi, filter, navigasi, unduhan, pemuatan halaman, dan keterbacaan pada lebar sempit setelah perubahan.
