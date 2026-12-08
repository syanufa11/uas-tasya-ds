# Audit konten dan alur cerita data

## Cakupan dan sumber

Audit ini menelaah navigasi dan renderer Streamlit yang saat ini terpasang di `dashboard/app.py`, halaman penelitian, tampilan analisis tidur/aktivitas/relasi, workflow 10 tahap, pipeline sumber data, dan artefak ringkasan/model. Angka kanonik diverifikasi dari `data_processed/samsung_health_merged.csv` dan `data_transformed/transformation_summary.json`. Aplikasi juga mendukung CSV yang diunggah; angka pada halaman yang memakai file aktif berubah mengikuti unggahan dan filter.

## Temuan utama

- Struktur sidebar sudah membentuk tiga bagian penelitian, tetapi bagian ketiga memuat dua halaman yang mirip: benchmark/kesimpulan untuk pembaca dan dokumentasi teknis 10 tahap. Tujuan halaman 10 tahap belum cukup jelas bagi pengunjung umum.
- Halaman ringkasan memiliki empat KPI, latar belakang, tujuan, dua panel temuan, catatan data, dan tabel eksplorasi. Beberapa informasi (filter, cakupan, tidur valid) diulang; judul aplikasi cukup panjang dan deskripsi pembuka mencampur ringkasan, aktivitas, dan model.
- Halaman tidur menampilkan histogram dan rata-rata harian, jadwal, perbandingan kelompok, tren mingguan, serta konsistensi. Penjelasan umumnya menerangkan bentuk visual tetapi kerap tidak menyebut angka hasil aktual di dekat grafik. Rata-rata harian dan perbandingan hari kerja/akhir pekan beririsan.
- Halaman aktivitas menampilkan tren, distribusi, ringkasan hari kerja/akhir pekan, hari nol langkah, outlier, serta tabel sebaran. Ringkasan berulang dalam KPI/panel/grafik; satuan waktu aktif belum terverifikasi dan perlu dinyatakan dekat grafik.
- Halaman hubungan menghitung Pearson, Spearman, kuartil, serta subkelompok. Nilai statistik ditampilkan, namun label kekuatan korelasi tanpa konteks sampel mudah disalahartikan; penjelasan kausalitas sudah ada tetapi berulang.
- Halaman kualitas data menyajikan kamus, audit, tabel deskriptif, dan keterbatasan. Sebagian definisi teknis dan hasil audit juga ada pada workflow 10 tahap.
- Halaman benchmark menampilkan KPI model, dua visual metrik, tabel, dan interpretasi yang mengulang model terbaik. Metrik perlu disertai baseline dan arti MAE/R² dalam bahasa umum.
- Workflow 10 tahap penting sebagai dokumentasi metodologi, tetapi beberapa angka/pernyataan naratif tetap statis atau memiliki nilai fallback. Halaman ini bukan jalur ideal bagi pengunjung umum dan perlu diberi konteks sebagai dokumentasi proses.

## Verifikasi data dan integritas analisis

Dataset kanonik saat ini memuat 740 tanggal unik tanpa baris duplikat, dari 9 November 2024 sampai 18 November 2026. `sleep_duration_minutes` tersedia pada 419 tanggal dan kosong pada 321 tanggal (43,4%); nilai kosong dipertahankan. Rata-rata durasi tersimpan pada tanggal berlabel adalah 408,0 menit (6 jam 48 menit), median 420 menit. Langkah rata-rata 1.784,9 per hari; korelasi hari yang sama dengan durasi tidur sekitar -0,131 (419 pasangan).

Rata-rata durasi berlabel adalah 399,6 menit pada 299 hari kerja dan 428,9 menit pada 120 akhir pekan. Ini deskripsi catatan satu pengguna, bukan uji signifikansi atau bukti efek akhir pekan. Data berasal dari satu pengguna (N=1).

Temuan historis tentang korelasi hampir sempurna antara `sleep_interval_minutes` dan target terkonfirmasi: r = 0,999999986 pada 649 baris berpasangan. Variabel interval adalah selisih cap waktu sesi yang sama; bukan sinonim target dan tidak boleh mengisi nilai hilang atau dipakai sebagai prediktor. Pipeline benchmark saat ini tidak memasukkannya.

Status lama “BLOCKED” tidak lagi sesuai. Ringkasan transformasi dan artefak resmi saat ini menandai benchmark kronologis `READY`/selesai secara eksploratif: 419 target, 335 latih dan 84 uji. Pada holdout, MAE adalah 75,81 menit (baseline median), 72,28 menit (LinearRegression), dan 73,95 menit (RandomForest); R² masing-masing -0,0355, 0,0859, dan 0,0108. Hasil terbaik hanya sedikit di atas baseline dan R² rendah. Benchmark bukan validasi prospektif: pemilihan sesi utama retrospektif, batas hari aktivitas belum dikonfirmasi, satuan waktu aktif empiris, serta hanya satu pengguna.

## Rencana perbaikan konten

1. Pertajam pembuka ringkasan menjadi pertanyaan, cakupan, kelengkapan data, dan beberapa hasil terverifikasi; hindari mengulang tujuan penelitian di beberapa panel.
2. Letakkan interpretasi numerik ringkas di dekat visual utama tidur, aktivitas, dan relasi, dengan jumlah observasi dan batas makna yang relevan.
3. Jelaskan benchmark dengan bahasa sederhana, bandingkan terhadap baseline, serta nyatakan bahwa kinerja prediksi masih terbatas.
4. Perjelas sumber, satuan yang belum terverifikasi, missing value, leakage, dan cakupan satu pengguna pada halaman data/metode.
5. Pertahankan navigasi, filter, grafik, interaksi, dan sistem desain SERVER360 yang ada. Jelaskan bahwa halaman 10 tahap merupakan rincian proses teknis.

## Berkas kandidat perubahan

- `dashboard/views/overview.py`: pembuka, narasi temuan, dan pengurangan pengulangan.
- `dashboard/views/patterns.py`, `dashboard/views/consistency.py`, `dashboard/views/activity.py`, `dashboard/views/relationship.py`: interpretasi grafik yang ringkas dan berbasis hasil.
- `dashboard/views/research_pages.py`: bahasa metodologi, benchmark, kesimpulan, dan batasan.
- `dashboard/app.py` hanya bila judul/tujuan navigasi perlu diperjelas tanpa mengubah alur.

## Batas audit

Audit lokal membaca renderer dan data repositori; konten URL produksi tidak diperiksa karena perubahan harus tetap ditelusuri ke source lokal. Browser untuk pemeriksaan visual/responsif tidak tersedia dalam lingkungan ini. Detail angka di halaman menggunakan file unggahan dan filter aktif akan berbeda dari angka kanonik yang dicatat di sini.
