# Laporan Audit Notebook dan Dataset Samsung Health

Tanggal pemeriksaan: 28 November 2026 (Asia/Jakarta). Pemeriksaan dilakukan read-only. Notebook dan CSV sumber tidak diubah, dan pipeline pembentukan dataset tidak dijalankan.

## Ringkasan eksekutif

CSV kandidat `data_processed/samsung_health_merged.csv` secara langsung mendukung jumlah **740 baris × 12 kolom**, cakupan **9 November 2024–18 November 2026**, **649 tanggal dengan catatan tidur**, dan target tersimpan pada **419 baris** (321 kosong). File memenuhi deskripsi struktur aktivitas dan tidur satu pengguna, tetapi belum terverifikasi sebagai dasar prediksi. Definisi target adalah durasi tersimpan dari ekspor, bukan durasi tidur fisiologis; interval waktu mulai–akhir disimpan terpisah. Label hari aktivitas, batas hari, zona waktu sumber, dan konversi satuan aktif masih kandidat.

Notebook `notebooks/samsung_health_modeling.ipynb` adalah notebook rancangan/diagnostik yang eksekusi pelatihannya ditahan oleh gate. Sel kode seluruhnya berstatus belum dijalankan dan tanpa output tersimpan. Karena ekspor mentah tidak ada dalam workspace (folder `data/` tidak memuat file ekspor), klaim jumlah 6.575 file dan 653 baris tidur mentah tidak dapat dihitung ulang langsung dalam audit ini; angka itu hanya ada pada JSON/laporan validasi lokal terdahulu.

## 1. File dan struktur yang diperiksa

File relevan:

| File | Peran | Status pemeriksaan |
| --- | --- | --- |
| `notebooks/samsung_health_modeling.ipynb` | EDA kandidat dan gate kesiapan model | JSON/cell source, metadata, execution count, output diperiksa |
| `data_processed/samsung_health_merged.csv` | Dataset aktivitas-tidur kandidat | Seluruh 740 baris dibaca dan dihitung ulang |
| `data_audit/task11a_verification.json` | Bukti agregat audit ekspor/konversi aktivitas | Dibaca; bukan pengganti data mentah |
| `data_audit/task13_validation.json` | Bukti integrasi dan validasi dataset | Dibaca dan dicocokkan dengan CSV |
| `data_audit/inventory.csv` | Inventaris skema ekspor | Ada; inventarisasi rinci tidak diulang dari ekspor |
| `data_audit/sleep_data_dictionary.csv` | Kamus field tidur | Ada; metadata ekspor |
| `reports/dataset_integration_report.md` | Metode, keterbatasan, dan bukti integrasi | Dibaca |
| `reports/model_evaluation.md` | Status diagnostik/model tersimpan | File ada; notebook menyatakan menampilkannya saat eksekusi |
| `presentations/narasi_presentasi.md` | Klaim yang diverifikasi | Dibaca |
| `scripts/build_merged_dataset.py`, `src/samsung_health/merged.py`, `src/modeling/readiness.py` | Kode pembentukan/join dan pengunci kesiapan | Dibaca untuk audit logika/path |

Struktur ringkas: sumber privat seharusnya berada dalam ekspor `samsunghealth_*/`, sedangkan hasil berada di `data_processed/`, diagnostik di `data_audit/`, notebook di `notebooks/`, dan narasi di `presentations/`. Pada workspace ini `data/` hanya menampilkan junction `skills`; tidak ditemukan folder ekspor Samsung Health. CSV olahan dan laporan privat tersedia lokal.

Hubungan file: pipeline `scripts/build_merged_dataset.py` membaca CSV tidur serta `activity.day_summary` dari ekspor, memakai `src/samsung_health/merged.py`, lalu membentuk `data_processed/samsung_health_merged.csv`. Notebook menunjuk path relatif `PROJECT_ROOT / data_processed/samsung_health_merged.csv`; dari root repo ini path benar dan file ada. Notebook juga memerlukan `reports/dataset_integration_report.md`, serta menghasilkan diagnostik ke `artifacts/modeling` dan `reports/model_evaluation.md` bila dijalankan. Colab memerlukan penyesuaian `PROJECT_ROOT` dan file privat di Drive.

Pencarian menemukan satu notebook proyek tersebut; template notebook lain berada di `.agents/skills/` dan bukan bagian analisis Samsung Health. CSV proyek yang relevan adalah CSV olahan di atas dan dua tabel audit; CSV dalam `.venv` merupakan data uji paket Python, bukan dataset proyek. File ekspor mentah tidak ada untuk diperiksa.

## 2. Audit notebook

- Notebook valid secara struktur nbformat 4, 13 sel: narasi metodologi, setup/path, pemuatan kandidat, diagnostik EDA, spesifikasi model/gate, dan kesimpulan.
- Urutan kode dari atas ke bawah koheren: mengidentifikasi root, memastikan kode dan CSV tersedia, membaca laporan integrasi, memuat CSV, menulis diagnostik, menampilkan ringkasan, membuat spesifikasi model, memanggil `require_ready`, lalu memastikan tidak ada model yang di-fit.
- Semua sel kode memiliki `execution_count: null` dan tidak memiliki output. Jadi notebook ini belum dieksekusi; tidak ada error/output lama tertanam. Klaim output saat runtime tidak dapat dinilai dari notebook itu sendiri. Catatan versi kernel di metadata adalah Python 3.14.3, sementara artefak validasi melaporkan Python 3.11.9; ini perbedaan metadata lingkungan, bukan bukti notebook dijalankan dengan salah satu versi.
- Impor utama: `sys`, `Path`, `IPython.display`, modul lokal `src.modeling.eda`, `readiness`, `models`, dan pandas. Dependensi model/EDA harus tersedia di environment sesuai `requirements-modeling.txt`. Versi Python serta environment perlu diselaraskan agar eksekusi dapat direproduksi.
- Pembacaan menggunakan `load_candidate(SOURCE)` yang menerapkan format tanggal eksplisit `%d/%m/%Y` dan validasi kolom/timestamp. Path lokal sesuai struktur repo. Path Colab adalah instruksi manual dan belum terverifikasi.
- Notebook tidak mengimplementasikan preprocessing untuk model atau train/test split aktual. Pipeline diagnostik membuat spesifikasi model saja; gate `require_ready(audit)` mencegah fit dan assert mengharuskan train/test samples nol. Ini konsisten dengan status belum ada model/metrik.
- Pipeline penggabungan melakukan agregasi tidur ke tanggal bangun lokal, karantina sesi overlap, memilih sesi terpanjang per tanggal (retrospektif), mencatat sesi sekunder tanpa menjumlahkannya, lalu outer join one-to-one ke aktivitas dan kalender kontinu. Tidak ada imputasi: tanggal aktivitas tanpa tidur tetap ada, dengan nilai tidur missing. Aktivitas tetap pada label `day_time` sumber.
- Transformasi turunan: `sleep_interval_minutes=(end-start)`, jam tidur/bangun desimal, hari dalam minggu, akhir pekan, dan `active_time_minutes=active_time/60000` empiris. Unit aktivitas dan batas hari belum dikonfirmasi.
- Potensi leakage dikenali dengan benar di dokumentasi: jam mulai/akhir, jam bangun, interval target dan hitungan sesi sekunder retrospektif tidak layak menjadi fitur prediksi durasi target. Aktivitas tanggal sama juga belum tentu tersedia saat prediksi. Pemilihan sesi terpanjang sendiri memakai informasi pasca-sesi dan tidak mendefinisikan target prospektif.
- Nilai 419 ialah jumlah target tersimpan, bukan otomatis 419 contoh model valid. Diagnostik terdahulu menandai efektivitas pelatihan nol di bawah aturan kesiapan/temporal; jumlah itu juga terlalu kecil untuk dianggap memadai tanpa rancangan split, jumlah train/test aktual, variasi label, dan evaluasi baseline.

## 3. Audit CSV

CSV UTF-8, pemisah koma, format `date` dd/mm/yyyy. Pemeriksaan ulang membaca `date` dengan format eksplisit.

| Kolom | Tipe saat dibaca | Missing | Rentang/nilai utama |
| --- | --- | ---: | --- |
| date | tanggal | 0 | 09/11/2024–18/11/2026, 740 unik |
| sleep_duration_minutes | float | 321 | 419 nilai; 190–690 menit |
| sleep_interval_minutes | float | 91 | 649 nilai; 190–690 menit |
| sleep_start_local | string ISO offset | 91 | offset tercatat +07:00 |
| sleep_end_local | string ISO offset | 91 | offset tercatat +07:00 |
| bedtime_hour | float | 91 | 0–23.8333 jam desimal |
| wake_hour | float | 91 | 0.3333–13 jam desimal |
| step_count | int | 0 | 0–9.887 langkah; 30 nilai nol |
| active_time_minutes | float | 0 | 0–100.4613 menit |
| secondary_sleep_session_count | float | 91 | 0 atau 1 |
| day_of_week | int | 0 | 0–6 |
| is_weekend | int | 0 | 0 atau 1 |

Dimensi CSV 740 × 12. Tidak ada duplikasi baris penuh maupun tanggal. Tidak ditemukan nilai negatif pada kolom numerik yang diperiksa; interval tidur positif dan di bawah 24 jam. Pemeriksaan ini hanya validitas rentang sederhana, bukan validasi fisiologis. `date` harian kontinu dengan 740 tanggal inklusif. Tidak ada missing pada fitur aktivitas yang disimpan, namun nol tidak membuktikan perangkat dipakai sepanjang hari.

Statistik deskriptif kandidat: target n=419, mean 408.02, median 420, simpangan baku 100.54 menit; interval n=649, mean 409.89, median 420 menit; langkah mean 1,784.9, median 1,611.5; menit aktif mean 19.09, median 17.29. Angka aktivitas sangat bergantung pada unit konversi kandidat dan label hari sumber, sehingga bukan angka yang sudah tervalidasi sebagai aktivitas harian lokal.

`sleep_duration_minutes` merupakan nilai `sleep_duration` yang tersimpan pada ekspor dan missing dipertahankan. `sleep_interval_minutes` adalah selisih timestamp akhir-awal. Nilainya dekat tetapi tidak identik: artefak validasi mencatat beda maksimum 0.2852 menit pada pasangan yang tersedia. Interval waktu di tempat tidur/tercatat bukan bukti durasi tidur aktual atau efisiensi. Missing target terjadi pada 321 baris; labelnya tidak boleh diganti dengan interval tanpa mendefinisikan perubahan target.

## 4. Verifikasi klaim narasi presentasi

| Klaim | Hasil pemeriksaan | Status dan bukti |
| --- | --- | --- |
| Ekspor Samsung Health terdiri dari 6.575 berkas | JSON audit menyimpan `raw_files_hash_verified_unchanged: 6575`; folder sumber mentah tidak tersedia untuk hitung ulang | **Belum dapat diverifikasi langsung**; didukung artefak audit terdahulu saja |
| Aktivitas berisi 740 catatan harian | CSV memiliki 740 tanggal dan JSON validasi melaporkan 740 input activity | **Sesuai**, terhadap CSV/artefak; sumber mentah tidak ada |
| Tidur berisi 653 catatan mentah | JSON validasi melaporkan input sleep 653 | **Belum dapat diverifikasi langsung**; didukung artefak audit terdahulu |
| Tidur menjadi 649 tanggal setelah cleaning/agregasi | CSV memiliki data tidur pada 649 tanggal (649 nonmissing start/end); JSON task13 juga 649 | **Sesuai** sebagai output CSV pipeline; definisi tanggal bergantung asumsi zona waktu |
| Dataset gabungan 740 baris dan 12 kolom | Dihitung ulang dari CSV | **Sesuai** |
| Periode 9 Nov 2024–18 Nov 2026 | Dihitung ulang dengan parsing dd/mm/yyyy | **Sesuai** |
| Target tersedia 419 dan kosong 321 | Dihitung ulang pada kolom sleep_duration_minutes | **Sesuai** |

Catatan penting: JSON `task11a_verification.json` memuat sensitivitas zona waktu. Interpretasi teks waktu sebagai UTC menghasilkan 647 sesi terpilih dan 650 tanggal bangun unik sebelum overlap (649 sesudah karantina overlap), sedangkan interpretasi sebagai waktu lokal menghasilkan 649 sesi/tanggal terpilih dan 550 tanggal bangun unik. CSV terintegrasi berisi 649 tanggal tidur dan waktu lokal +07:00, mengikuti asumsi parser saat ini. Perbedaan itu menunjukkan 649 adalah hasil pipeline kandidat, bukan fakta independen dari ambiguitas zona waktu.

## 5. Risiko validitas dan kelayakan Data Science

Dataset memang memuat pengukuran aktivitas (`step_count`, `active_time`) dan catatan interval tidur, tetapi merepresentasikan satu pengguna dan hasil ekspor dengan batas semantik yang belum tuntas. Ia layak untuk audit kualitas serta EDA deskriptif **dengan pelabelan kandidat dan keterbatasan yang eksplisit**.

Definisi target harus disebut “durasi tidur tersimpan Samsung Health (menit)”, bukan tidur aktual, sampai definisi aplikasi/sumber dikonfirmasi. `sleep_interval_minutes` ialah jarak waktu antara timestamp; ia berbeda secara konsep dan sedikit berbeda secara angka dari target tersimpan. Jangan menggunakannya untuk mengisi missing target.

`step_count` adalah agregat per label hari sumber; `active_time_minutes` berasal dari konversi empiris `active_time/60000`. Audit JSON memberi dukungan internal `mTimeUnit=600000`, tetapi tidak menetapkan batas hari lokal ataupun memastikan interpretasi satuan melalui dokumentasi ekspor/perangkat. Angka langkah/aktif pada tanggal join yang sama belum terbukti selesai sebelum awal tidur. Pairing aktivitas dengan tidur perlu aturan cutoff temporal dan validasi jam sumber.

Leakage potensial tinggi jika prediksi dibuat sebelum sesi tidur: akhir tidur, jam bangun, interval, jam tidur target, dan sesi sekunder tanggal target mengandung informasi setelah/selama target. Aktivitas tanggal target bisa mencakup waktu sesudah tidur. Pemilihan sesi terpanjang per tanggal juga retrospektif. Gunakan target sesi berikutnya yang dipilih menurut aturan sebelum durasi diketahui; tetapkan waktu prediksi dan availability tiap fitur, lalu bentuk fitur lag/aktivitas pra-prediksi.

419 label tersimpan adalah sampel terbatas untuk evaluasi kronologis, terlebih tersebar selama dua tahun dan dikelilingi 321 hari tanpa target. Split 80/20 secara nominal menyisakan sekitar 335/84 sebelum penyaringan fitur, tetapi ini bukan jaminan kecukupan: distribusi waktu, kontinuitas, variasi label dan kebocoran temporal harus dievaluasi. Belum cukup bukti untuk menyatakan Linear Regression atau Random Forest layak; keduanya baru kandidat setelah kontrak target/fitur/satuan ditetapkan. Gunakan baseline naif dan split temporal yang sama; fit imputasi/scaling hanya pada train.

## 6. Temuan dan rekomendasi

1. **Tidak ada sumber mentah pada workspace:** arsip 6.575 file dan 653 baris tidur tidak bisa dihitung ulang. Simpan bukti inventaris yang dapat direproduksi beserta lokasi/versi ekspor tanpa memasukkan data privat ke repositori publik.
2. **Ambiguitas zona waktu tidur:** interpretasi UTC dan lokal memberi agregasi/tanggal berbeda. Konfirmasi semantik timestamp dari dokumentasi/ekspor atau perangkat, lalu regenerasi dataset dan audit sebelum memakai klaim 649.
3. **Batas hari aktivitas belum dikonfirmasi:** `day_time` tetap label kandidat walau nilai aktivitas dipasangkan ke tanggal tidur. Definisikan periode pengukuran, zona waktu dan kelengkapan hari.
4. **Satuan active_time empiris:** dokumentasikan konversi dengan bukti format sumber; verifikasi beberapa hari terhadap tampilan aplikasi. Jangan menyajikan sebagai menit final sampai terkonfirmasi.
5. **Target missing dan semantik:** pertahankan missing; validasi makna kolom durasi tersimpan dan jangan substitusi interval.
6. **Perumusan prediksi:** definisikan momen prediksi serta target sesi berikutnya tanpa pemilihan retrospektif. Catat timestamp ketersediaan seluruh kandidat fitur; buang fitur pasca-target.
7. **Notebook belum dijalankan:** setelah audit kontrak data selesai, jalankan berurutan pada environment yang terkunci versinya, rekam output diagnostik privat, pastikan gate tetap tertutup sampai persyaratan lolos, dan bersihkan output sebelum publikasi.
8. **Klaim presentasi:** tandai 6.575 dan 653 sebagai bersumber dari inventaris/artefak terdahulu, bukan hasil hitung ulang audit ini. Jelaskan 649 sebagai hasil pipeline dengan asumsi waktu yang masih kandidat.

## Kesimpulan

Secara struktur, CSV konsisten dengan sebagian besar angka presentasi yang dapat diperiksa langsung: 740 × 12, rentang tanggal yang diklaim, 649 tanggal tidur pada hasil pipeline, serta target 419/321. Klaim 6.575 dan 653 tidak dapat diverifikasi ulang tanpa ekspor mentah. Perbedaan agregasi di bawah interpretasi waktu berbeda, satuan/batas hari aktivitas yang belum disahkan, dan target retrospektif membatasi interpretasi.

Dataset **layak untuk audit data dan EDA deskriptif terbatas**, bukan untuk klaim kausal atau generalisasi. Dataset **belum layak untuk pemodelan prediktif final** Linear Regression maupun Random Forest sampai zona waktu, satuan, periode aktivitas, target prospektif, ketersediaan fitur, serta split kronologis dinyatakan dan dibuktikan. Notebook saat ini secara benar belum melatih model; laporan UAS sebaiknya menunggu penyelesaian verifikasi tersebut.
