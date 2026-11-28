# Audit dan Verifikasi Notebook serta Dataset Samsung Health

Tanggal pemeriksaan: 28 November 2026 (Asia/Jakarta). Pemeriksaan dilakukan read-only terhadap notebook, CSV kandidat, inventaris privat, kode pipeline, dan dokumentasi lokal. Notebook dan dataset tidak diubah; pipeline pembentukan dataset tidak dijalankan.

## Ringkasan

CSV `data_processed/samsung_health_merged.csv` dibaca ulang dan berisi 740 baris × 12 kolom, 740 tanggal unik dari 9 November 2024 sampai 18 November 2026, 649 tanggal dengan sesi tidur, serta `sleep_duration_minutes` terisi 419 dan kosong 321. Tidak ada baris penuh atau tanggal duplikat. File inventaris `data_audit/inventory.csv` berisi 6.575 entri: 6.536 JSON dan 39 CSV; statusnya 6.574 `ok` dan satu `empty_json`. Inventaris mencatat 653 baris/64 kolom untuk CSV tidur dan 740 baris/33 kolom untuk `activity.day_summary`. Karena folder ekspor mentah tidak tersedia di workspace, angka inventaris tidak dapat dibandingkan ulang dengan isi file mentah atau hash aslinya.

Notebook adalah rancangan diagnostik, bukan hasil pelatihan. Kode tersimpan menyatakan semua sel kode belum dijalankan (`execution_count: null`) dan tanpa output, tetapi metadata yang dibaca saat audit justru menunjukkan sel kode 3–11 memiliki execution count 1–5, dengan output pada sel 5, 7, 9, dan 11. Ini ketidaksesuaian material: laporan audit sebelumnya menyebut notebook belum memiliki execution count/output. Notebook JSON yang tersedia harus diperlakukan sebagai memiliki bukti eksekusi/output tertanam; konsistensi output dengan kode terkini belum dapat dipastikan tanpa menjalankan ulang notebook (tidak dilakukan atas instruksi read-only dan tanpa mengubah file).

Secara struktur dataset cocok untuk audit kualitas dan EDA deskriptif yang diberi label kandidat. Dataset belum layak untuk klaim prediksi final Linear Regression atau Random Forest: batas waktu aktivitas, makna timestamp, dan satuan aktif belum terselesaikan; pemilihan sesi terpanjang dilakukan retrospektif; dan target hanya tersedia pada 419 baris. Notebook benar memiliki gate yang selalu menolak pelatihan.

## 1. File dan struktur yang diperiksa

| File/lokasi | Peran dan hasil pemeriksaan |
|---|---|
| `notebooks/samsung_health_modeling.ipynb` | 13 sel; source kode, urutan, execution count, output, dan metadata dibaca. |
| `data_processed/samsung_health_merged.csv` | Dataset gabungan; seluruh 740 baris dihitung ulang. |
| `data_audit/inventory.csv` | 6.575 entri inventaris; dihitung ulang jenis berkas, status, entitas tidur dan aktivitas. |
| `data_audit/task11a_verification.json` | Bukti agregat terdahulu, termasuk klaim 6.575 hash sumber; dicocokkan secara struktural. |
| `data_audit/task13_validation.json` | Bukti pembuatan dataset kandidat dan statistik; dibandingkan dengan CSV aktual. |
| `data_audit/sleep_data_dictionary.csv` | Kamus metadata ekspor tidur. |
| `scripts/build_merged_dataset.py`, `src/samsung_health/merged.py`, `src/samsung_health/sleep.py` | Logika pembacaan, cleaning, agregasi dan join diperiksa tanpa dijalankan. |
| `src/modeling/readiness.py`, `src/modeling/eda.py`, `src/modeling/models.py` | Validasi kandidat, diagnostik, gate dan spesifikasi model diperiksa. |
| `reports/dataset_integration_report.md`, `reports/model_evaluation.md`, `reports/uas_dataset_feasibility.md`, `presentations/narasi_presentasi.md` | Metode, klaim presentasi dan batas kelayakan dibandingkan dengan data/artefak. |

Struktur relevan: sumber mentah semestinya berada di folder `samsunghealth_*`, hasil olahan di `data_processed/`, inventaris dan validasi di `data_audit/`, notebook di `notebooks/`, kode di `src/` dan `scripts/`, narasi di `presentations/`, serta laporan di `reports/`. Tidak ditemukan direktori `samsunghealth_*` pada workspace; `data/` tidak berisi ekspor, hanya junction skill. Dataset gabungan privat tetap tersedia.

Hubungan kode: `scripts/build_merged_dataset.py` membaca entitas `com.samsung.shealth.sleep` dan `com.samsung.shealth.activity.day_summary`, menerapkan logika `src/samsung_health/merged.py`, kemudian menghasilkan CSV gabungan. Notebook menunjuk `PROJECT_ROOT/data_processed/samsung_health_merged.csv`, yang benar jika dijalankan dari root workspace saat ini. Notebook juga membutuhkan `reports/dataset_integration_report.md`; path output diagnostiknya `artifacts/modeling/` dan `reports/model_evaluation.md`. Instruksi Colab memerlukan Drive berisi kode dan CSV privat serta pengaturan `PROJECT_ROOT` yang benar, belum diverifikasi.

## 2. Audit notebook

- JSON notebook valid sebagai nbformat 4 dengan 13 sel. Alur sumber: setup root/path → baca laporan integrasi dan CSV → EDA/diagnostik → buat spesifikasi model → gate kesiapan → pastikan pipeline belum fit → tampilkan laporan.
- **Execution state/output:** bertentangan dengan isi audit lama. Cell kode pada notebook memiliki execution count 1, 2, 3, 4, 5 dan output tersimpan pada empat sel; bukan `null`/tanpa output. Karena tidak ada execution timestamp yang bisa membuktikan kapan kode dijalankan dan apakah source kemudian berubah, output tertanam tidak dapat dinyatakan sinkron dengan source. Lakukan clear/restart-and-run hanya setelah izin menjalankan notebook; belum dilakukan.
- Import: `sys`, `Path`, `IPython.display`, pandas, modul lokal `src.modeling.eda`, `readiness`, `models`. EDA/model memakai NumPy, matplotlib, scikit-learn dan dependensi IPython. Dataset dibaca melalui `load_candidate`, yang mem-parse tanggal eksplisit `%d/%m/%Y`, mengharuskan timestamp ISO dengan `+07:00`, memeriksa skema dan nilai numerik.
- Prasyarat path lokal tersedia. Berkas `requirements-modeling.txt` yang disebut di notebook/pipeline tidak tampak pada daftar file; yang terlihat adalah `requirements/modeling.txt`. Bagian Colab yang memanggil path requirements tersebut kemungkinan gagal kecuali file itu disediakan di Drive. Perlu koreksi path sebelum eksekusi Colab.
- Tidak ada implementasi split train/test atau preprocessing yang dijalankan. `model_specs()` membangun pipeline Dummy, Linear Regression dan Random Forest, tetapi `require_ready()` selalu melempar `ValueError`; assert mensyaratkan train/test = 0 dan imputer belum fit. Ini mencegah pelatihan saat ini dengan aman.
- Proses gabungan dalam kode: sesi overlap dikarantina, dipilih interval terpanjang per tanggal bangun lokal, sesi sekunder hanya dihitung, aktivitas di-outer-join one-to-one pada label tanggal, kalender diisi kontinu. `sleep_interval_minutes` berasal dari selisih timestamp; `sleep_duration_minutes` tetap nilai tersimpan dan missing tidak diimputasi. `active_time_minutes=active_time/60000` adalah konversi empiris.
- Gate mengenali empat hambatan: batas hari aktivitas, satuan menit aktif, interpretasi timestamp tidur, dan seleksi target retrospektif. Korelasi pada tanggal sama di notebook disebut deskriptif dan tidak mewakili aktivitas sebelum tidur.
- Potensi leakage bila prediksi dilakukan sebelum tidur: jam akhir/bangun, interval durasi target, fitur sesi target dan pemilihan sesi terpanjang diketahui setelah sesi selesai; aktivitas pada tanggal kalender sama mungkin memuat waktu sesudah tidur. Variabel tersebut tidak boleh dipakai sebagai prediktor. Fitur lag aktivitas perlu cutoff waktu serta ketersediaan aktual yang dibuktikan. Pemilihan target sesi juga perlu ditetapkan sebelum hasil sesi diketahui.

## 3. Audit CSV kandidat

CSV UTF-8 dengan koma; `date` diformat dd/mm/yyyy. Tipe di bawah adalah tipe setelah interpretasi nilai: tanggal, numerik, atau timestamp ISO bertanda offset. Missing dihitung dari sel kosong.

| Kolom | Tipe/definisi | Terisi | Missing | Statistik/rentang |
|---|---|---:|---:|---|
| `date` | tanggal kandidat, hari bangun/kalender | 740 | 0 | 740 unik; 09/11/2024–18/11/2026 |
| `sleep_duration_minutes` | durasi tersimpan, menit (empiris) | 419 | 321 | 190–690; mean 408.02, median 420 |
| `sleep_interval_minutes` | end-start, menit | 649 | 91 | 190–690; mean 409.89, median 420 |
| `sleep_start_local` | timestamp ISO +07:00 | 649 | 91 | nilai terisi unik 649 |
| `sleep_end_local` | timestamp ISO +07:00 | 649 | 91 | nilai terisi unik 649 |
| `bedtime_hour` | jam desimal | 649 | 91 | 0–23.8333; mean aritmetika 14.51 tidak representatif untuk jam sirkular |
| `wake_hour` | jam desimal | 649 | 91 | 0.3333–13; median 6.3333 |
| `step_count` | langkah pada label hari sumber | 740 | 0 | 0–9.887; mean 1.784,9; median 1.611,5; 30 nol |
| `active_time_minutes` | active_time / 60.000, unit kandidat | 740 | 0 | 0–100.4613; mean 19.0853; median 17.291; 30 hari nol |
| `secondary_sleep_session_count` | jumlah sesi tambahan | 649 | 91 | 0 atau 1 |
| `day_of_week` | Senin=0…Minggu=6 | 740 | 0 | 0–6 |
| `is_weekend` | indikator akhir pekan | 740 | 0 | 0/1 |

Tidak ada baris identik penuh, tanggal duplikat, interval tidur tidak positif, interval >24 jam, target nol, atau nilai target dan interval berselisih ≥1 menit pada CSV. Selisih maksimum target tersimpan terhadap interval adalah 0,2852 menit. Tidak ditemukan nilai aktivitas negatif. Statistik ekstrem hanya diperiksa secara teknis, bukan dinyatakan secara fisiologis valid.

Makna dan unit:

- `sleep_duration_minutes` adalah nilai kolom `sleep_duration` yang disimpan Samsung Health dan dicopy ke unit menit berdasarkan kesesuaian empiris; bukan ukuran tidur fisiologis tervalidasi.
- `sleep_interval_minutes` adalah jarak antara timestamp mulai dan selesai. Ini berbeda secara definisi dari durasi tersimpan dan tidak boleh mengisi target yang hilang.
- `step_count` adalah agregat per `day_time` sumber. Angka 740 lengkap, tetapi periode tepat pengukuran, zona waktu label, dan pemakaian perangkat sepanjang hari belum dibuktikan. Nilai nol tidak berarti pasti tidak aktif.
- `active_time_minutes` merupakan hasil pembagian 60.000; inventaris validasi menyatakan 740 JSON dirujuk, nilai `mTimeUnit=600000` pada bin yang tersedia, dan selisih penjumlahan aktivitas ≤1 unit mentah. Ini mendukung konsistensi internal/hipotesis milidetik, bukan konfirmasi semantik atau batas hari lokal.
- Semua waktu tidur ditulis +07:00 di CSV, tetapi kode mengasumsikan waktu teks mentah UTC lalu mengonversinya. Artefak menunjukkan interpretasi waktu alternatif memberi tanggal/jumlah sesi berbeda. Offset output saja tidak membuktikan asumsi sumber benar.

Kolom CSV aktivitas dan kalender lengkap tidak berarti sleep tersedia setiap hari. CSV adalah kalender harian hasil union sumber, bukan 740 sesi tidur. 91 baris tidak memiliki interval tidur; 321 label durasi tersimpan kosong.

## 4. Verifikasi klaim narasi

| Klaim | Hitung/bukti aktual | Putusan |
|---|---|---|
| Ekspor berisi 6.575 berkas | Inventaris memiliki 6.575 baris/entri, 6.536 `.json` + 39 `.csv`; 6.574 status `ok`, satu `empty_json`. JSON validasi lama mencatat 6.575 hash mentah tidak berubah. Ekspor mentah tidak ada untuk hitung/hash ulang. | **Didukung inventaris terdahulu; tidak diverifikasi ulang terhadap ekspor asli.** |
| Aktivitas 740 catatan harian | Inventaris mencatat entitas `activity.day_summary` 740 baris/33 kolom; CSV gabungan memiliki 740 hari aktivitas nonmissing. | **Sesuai artefak dan CSV kandidat; file sumber tidak tersedia.** |
| Tidur 653 catatan mentah | Inventaris mencatat CSV tidur 653 baris/64 kolom; JSON validasi lama juga 653 input. | **Didukung inventaris terdahulu; tidak dapat hitung ulang dari sumber mentah.** |
| Tidur menjadi 649 tanggal setelah cleaning/agregasi | CSV kandidat memiliki 649 tanggal/interval tidur; task13 menyimpan `daily_sleep_rows=649`. Ini bergantung asumsi timestamp UTC → lokal, aturan karantina overlap dan pemilihan sesi. | **Sesuai sebagai output kandidat, bukan angka bebas asumsi.** |
| Dataset gabungan 740 baris × 12 kolom | Dihitung langsung dari CSV. | **Terverifikasi.** |
| Periode 9 Nov 2024–18 Nov 2026 | Parsing eksplisit `date`; rentang inklusif 740 tanggal kalender. | **Terverifikasi untuk tanggal CSV.** |
| Target ada pada 419, kosong pada 321 | Dihitung langsung pada `sleep_duration_minutes`; 419+321=740. | **Terverifikasi untuk target tersimpan.** |

## 5. Kelayakan Data Science

Dataset memang mengandung dua domain: agregat aktivitas (langkah dan waktu aktif) dan timestamp/durasi sesi tidur dari satu pengguna. Tidak membuktikan tidur aktual atau aktivitas lengkap. Cocok untuk audit data dan eksplorasi deskriptif berlabel kandidat, dengan batas tunggal-subjek dan ketidakpastian pengukuran.

419 target tersedia adalah jumlah label, bukan 419 contoh independen/valid untuk model. Split kronologis 80/20 secara aritmetika dapat menyisakan sekitar 335 train dan 84 test hanya jika label tersusun cukup baik; missing tersebar, gap, ketergantungan serial, purge batas split, perubahan kebiasaan dan baseline belum dianalisis. Tidak ada ambang universal yang membuktikan 419 cukup. Ukuran tersebut memungkinkan eksperimen sederhana setelah definisi target/fitur beres, tetapi belum cukup untuk menyatakan model layak atau performanya dapat digeneralisasi.

Linear Regression dan Random Forest Regressor sama-sama dapat menjadi kandidat pembanding, bukan pilihan yang telah terbukti sesuai. Mulai dengan baseline naif, split kronologis/rolling-origin, MAE menit, dan semua preprocessing hanya fit di train. RF berisiko overfit pada sampel efektif kecil; Linear Regression perlu mengendalikan redundansi, tren, bentuk jam sirkular dan asumsi residual. Keduanya menunggu kontrak waktu dan target yang valid.

## 6. Temuan, risiko, rekomendasi

1. **Execution state notebook tidak konsisten dengan laporan audit lama:** metadata aktual memiliki execution counts/output. Bersihkan output atau jalankan ulang secara terkendali setelah audit, lalu pastikan output berasal dari source terkini. Jangan mengutip output tertanam sebelum verifikasi.
2. **Ekspor mentah tidak ada:** angka 6.575, 653 dan 740 sumber didukung inventaris lokal, bukan inspeksi file asli. Untuk audit independen, tempatkan ekspor di lokasi privat yang tidak terlacak lalu hitung ulang tanpa menyalin data kesehatan ke repositori publik.
3. **Waktu ambigu:** konfirmasi apakah timestamp tidur pada ekspor adalah UTC atau lokal dan apa arti `day_time`, idealnya cocokkan beberapa contoh lintas periode dengan aplikasi. Regenerasi hasil setelah keputusan itu.
4. **Hari/satuan aktivitas belum final:** verifikasi active time serta batas harian dengan dokumentasi ekspor atau contoh aplikasi. Cantumkan periode paparan yang tepat dan jangan menyebut sebagai aktivitas sebelum tidur sebelum cutoff terbukti.
5. **Definisi target:** gunakan frasa “durasi tersimpan Samsung Health” dan jaga missing. Jangan menggabungkannya dengan interval waktu sebagai satu variabel tanpa definisi dan analisis sensitivitas.
6. **Kebocoran temporal/seleksi:** rumuskan waktu prediksi serta aturan pemilihan sesi tanpa mengetahui durasi target. Fitur harus sudah tersedia sebelum saat itu; hindari akhir/bangun/durasi target dan variabel hasil seleksi pasca-sesi.
7. **Kelayakan model:** setelah kontrak selesai, buat target sesi berikutnya, hitung sampel per split setelah purge dan missing, bandingkan Dummy/naive dengan Linear dan RF dalam evaluasi waktu yang sama. Laporkan keterbatasan satu subjek dan ketidakpastian metrik.
8. **Lokasi dependensi Colab:** notebook merujuk `requirements-modeling.txt`, sedangkan workspace menunjukkan `requirements/modeling.txt`; validasi/perbaiki konfigurasi sebelum eksekusi Colab.

## Kesimpulan

Angka dataset olahan utama telah dihitung ulang dan cocok: 740×12, periode yang dinyatakan, 649 tanggal dengan sesi pada CSV kandidat, dan target 419/321. Inventaris lokal mendukung total 6.575 entri, 653 tidur mentah, dan 740 aktivitas, tetapi ekspor mentah tidak tersedia untuk verifikasi independen. Catatan eksekusi notebook berbeda dari klaim audit terdahulu dan perlu ditangani sebelum menjadikan output sebagai bukti.

Dataset **layak untuk audit kualitas dan EDA deskriptif terbatas**, dengan penamaan target yang hati-hati. Dataset **belum layak untuk pemodelan prediktif final** atau kesimpulan bahwa Linear Regression/Random Forest bekerja baik sebelum semantik waktu, satuan/periode aktivitas, pemilihan target prospektif, fitur yang tersedia pada waktu prediksi, serta evaluasi kronologis dikunci dan diverifikasi. Laporan UAS berbasis klaim prediktif perlu menunggu verifikasi tersebut.
