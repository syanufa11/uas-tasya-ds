# Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health

## Status modeling terkini — 7 Desember 2026

Snapshot audit historis di dokumen ini dapat memuat status `BLOCKED` dan split
kalender 592/148 yang benar untuk kondisi saat snapshot tersebut dibuat. Status
itu bukan gate aktif. Artefak modeling terbaru mencatat pemeriksaan integritas
`READY` pada `artifacts/modeling/audit.json`, benchmark eksploratif
`COMPLETED` pada `artifacts/modeling/model_results.json`, serta split kronologis
335/84 pada `data_transformed/transformation_summary.json`.

`READY` tidak berarti model siap untuk prediksi prospektif atau penggunaan
operasional. Benchmark memakai target tidur yang dipilih secara retrospektif
dan data satu individu (`N = 1`); batas hari aktivitas dan beberapa asumsi
provenance masih belum dikonfirmasi secara independen. Ekspor mentah
`samsunghealth_*` tidak ditemukan di workspace, sehingga isi dan hash sumber
belum diaudit ulang. Path direktori sumber lokal harus ditetapkan secara
eksplisit sebelum audit atau pengarsipan sumber dilakukan. Rincian verifikasi
terbaru tersedia pada [audit final proyek](../reports/FINAL_PROJECT_AUDIT.md).

## Source-Level Activity Aggregation and Sleep Session Pairing Audit

### Cakupan dan status bukti

Audit read-only ini memeriksa `data_processed/samsung_health_merged.csv`, hasil

transformasi di `data_transformed/`, kode pipeline, notebook, dokumentasi, serta

artefak audit terdahulu (`data_audit/task11a_verification.json`,

`data_audit/task13_validation.json`, `data_audit/audit_report.md`, dan laporan

audit notebook). Direktori ekspor `samsunghealth_*` tidak ditemukan pada

workspace saat audit ini dilakukan. Karena itu isi mentah dan hash sumber tidak

diperiksa ulang; ringkasan historis disebut sebagai bukti audit terdahulu,

bukan verifikasi sumber independen saat ini. Dataset maupun notebook tidak

diubah dan training tidak dijalankan.

Status bukti di bawah dibedakan sebagai **terverifikasi pada artefak saat ini**,

**indikasi dari artefak terdahulu**, dan **UNKNOWN** jika waktu atau semantik

tidak dapat dibuktikan.

### Asal fitur aktivitas

| Fitur hasil | Sumber yang tercatat | Kolom asli | Interpretasi dan bukti |

| --- | --- | --- | --- |

| `step_count` | `com.samsung.shealth.activity.day_summary` | `step_count` | Pipeline mengambil agregat yang tersimpan apa adanya; tidak menjumlahkan `step_daily_trend`, `pedometer_day_summary`, atau `pedometer_step_count`. Dalam artefak audit terdahulu, 740 nilai cocok tepat dengan jumlah `walkStep + runStep` pada JSON detail yang dirujuk. Konsistensi internal itu tidak membuktikan rentang jam agregasi atau kelengkapan sensor. |

| `active_time_minutes` | `com.samsung.shealth.activity.day_summary` | `active_time` | Pipeline mengubah nilai dengan `active_time / 60000`. Artefak JSON lama mencatat `mTimeUnit=600000` pada bin yang tersedia dan selisih rekonsiliasi maksimum satu unit mentah; tanpa skema resmi atau ekspor untuk diperiksa ulang, menit adalah konversi empiris/kandidat, bukan unit resmi yang terkonfirmasi. |

Nama entitas dan mapping kolom dapat diverifikasi dari kode (`scripts/build_merged_dataset.py`,

`src/samsung_health/merged.py`) dan dokumentasi hasil. Bukti audit lama mencatat

740 CSV aktivitas dan 740 JSON rujukan, 30 JSON tanpa bin untuk rekonsiliasi,

serta 5.559 entri per jam. Semua entri per jam cocok dengan tanggal UTC label

sumber dan 3.855 cocok dengan tanggal Asia/Jakarta. Ini indikasi bahwa label

hari mungkin berorientasi UTC; bukan bukti definisi periode harian atau zona

waktu resmi. Alternatif sumber langkah tersedia, tetapi sengaja bukan sumber

kanonis pipeline.

### Batas agregasi dan waktu ketersediaan

Kode mensyaratkan `day_time` dapat diparse dan tepat tengah malam, menolak

tanggal duplikat, kemudian mempertahankan satu nilai per tanggal label. Nilai

aktivitas tidak dihitung ulang dari event dengan timestamp individual pada

pipeline dataset; pipeline memakai ringkasan harian dan JSON hanya untuk

rekonsiliasi agregat/bin. Maka bukti yang tersedia menunjukkan \*\*label tanggal

kalender\*\* (740 label berturut-turut, 9 November 2024–18 November 2026 dalam

artefak), bukan batas awal/akhir pengukuran yang terverifikasi. Tidak terbukti

bahwa agregat selalu mencakup 00:00–23:59 UTC, waktu lokal, atau jendela rolling

24 jam. Zona waktu label `day_time` juga belum ditetapkan.

Audit terdahulu memperlihatkan ketidakselarasan tanggal pada detail per jam

(UTC dibanding Jakarta), dan bahwa pemetaan tanggal aktivitas yang konservatif

sebelum tidur adalah sebuah aturan analisis, bukan metadata agregat. Aktivitas

yang terjadi lintas tengah malam tidak dapat dialokasikan ulang dari CSV

harian. Dengan demikian, bagian agregat yang berasal dari sebelum/saat/setelah

cutoff pada tingkat jam **tidak diketahui**. Join `date` yang sama pada CSV

gabungan hanya join label kalender; ia tidak membuktikan aktivitas terjadi

sebelum sesi tidur.

Waktu finalisasi adalah **UNKNOWN**. CSV, pipeline, notebook, dan artefak audit

yang tersedia tidak mengukur kapan nilai harian pertama kali tersedia atau

berhenti berubah. Tidak ada bukti yang menetapkan pembaruan real-time, waktu

sinkronisasi perangkat/server, keterlambatan sinkronisasi, koreksi setelah hari

berakhir, atau agregasi ulang. `day_time` adalah label periode, bukan timestamp

publikasi/finalisasi. Oleh sebab itu agregat sehari penuh tidak boleh dianggap

tersedia pada awal hari berikutnya hanya berdasarkan label tanggal.

### Sesi tidur: pergantian tanggal dan kandidat pairing

Sumber tidur historis tercatat sebagai `com.samsung.shealth.sleep` dengan

`com.samsung.health.sleep.start_time`, `end_time`, `time_offset`, dan

`sleep_duration`. Artefak inventory lama menyebut 653 sesi sumber dan offset

`UTC+0700`, sementara dataset kandidat saat ini berisi 649 sesi setelah aturan

pipeline. Karena sumber mentah tidak ada, 653 tidak dihitung ulang. Kode

mengasumsikan timestamp teks adalah UTC, mengonversi ke Asia/Jakarta, lalu

menentukan tanggal sesi dari tanggal lokal saat sesi **berakhir/bangun**. Ini

menangani tidur lintas tengah malam dengan mengaitkan sesi ke tanggal bangun,

bukan tanggal mulai. Interpretasi UTC teks belum dikonfirmasi terhadap aplikasi;

artefak sensitivitas terdahulu menunjukkan interpretasi lokal menghasilkan

jumlah/tanggal berbeda. Hasil 649 karenanya tetap kandidat.

Aturan saat ini mengarantina record overlap, termasuk interval identik; dari

sesi layak pada tanggal bangun yang sama, pipeline memilih satu interval

terpanjang (seri: waktu mulai UTC paling awal), mencatat jumlah sesi tambahan,

dan tidak menjumlahkan durasi. Ini aturan dataset deskriptif yang retrospektif,

bukan definisi target prospective “sesi berikutnya”. Tidak ada dasar yang cukup

untuk menyebut sesi tambahan sebagai nap atau menetapkan sesi terpanjang sebagai

target prediksi final.

Aturan pairing yang dipertimbangkan:

| Aturan | Kelebihan | Keterbatasan untuk prediksi prospektif |

| --- | --- | --- |

| Join tanggal kalender sama | Mereproduksi CSV dan mudah untuk ringkasan deskriptif. | Tidak menyatakan apakah aktivitas mendahului tidur; tanggal bangun dapat mencakup waktu sesudah sesi. Tidak valid sebagai pairing temporal tanpa cutoff tambahan. |

| Aktivitas tanggal mulai tidur (lokal) | Secara kalender lebih dekat dengan hari ketika sesi dimulai. | Agregat harian dapat mencakup aktivitas setelah waktu mulai, sesi dapat dimulai dekat tengah malam, dan batas lokal agregat tidak terbukti. |

| Aktivitas tanggal bangun dikurangi satu | Mudah diturunkan dari target tanggal bangun. | Bisa mengabaikan tanggal aktivitas yang relevan dan tidak aman untuk sesi yang dimulai sebelum tengah malam; laporan lama mencatat aturan wake-minus-one beririsan dengan tanggal tidur pada 406/649 sesi. Jangan gunakan otomatis. |

| Aturan konservatif `prior_activity_dates` proyek: D = tanggal UTC awal sesi − 1 hari; minta akhir hari D (00:00 UTC D+1) ≤ awal sesi; lookup tanggal D | Mencegah label aktivitas hari yang masih berjalan saat sesi dimulai, menurut timestamp dan asumsi UTC dalam kode. Artefak task13 lama mencatat nol pelanggaran batas untuk 649 sesi. | Tetap bergantung pada asumsi zona waktu timestamp dan semantik label `day_time`; tidak membuktikan agregat telah difinalisasi/sinkron pada cutoff. Bisa melewatkan aktivitas hari yang sama yang memang sudah terjadi sebelum tidur. Bukan ketersediaan real-time yang terverifikasi. |

| Rekonstruksi event aktivitas per timestamp dengan cutoff eksplisit | Secara prinsip dapat menjumlahkan hanya event sebelum prediksi dan mendefinisikan periode observasi tepat. | Data event mentah atau timestamp/ketersediaan lengkap tidak tersedia dalam workspace; kelengkapan dan finalisasi tetap memerlukan bukti. |

### Hitungan pairing pada artefak saat ini

Hitungan berikut dihitung dari CSV gabungan yang tersedia, bukan dari ekspor

mentah. Sesi kandidat dihitung dari baris dengan `sleep_start_local`; target

tersedia dihitung dari nilai `sleep_duration_minutes` terisi. Candidate exposure

memakai aturan konservatif proyek di atas, dengan lookup tanggal aktivitas pada

CSV. CSV memiliki 740 baris kalender, 649 sesi kandidat, 419 target durasi

tersimpan, dan 321 baris kalender tanpa target. Untuk sesi dengan waktu mulai,

230 target tidak tersedia (missing), sehingga 419 sesi mempunyai target.

Aturan exposure menemukan baris aktivitas kandidat untuk 649/649 sesi dan

419/419 target tersedia. Pemeriksaan batas cutoff pada representasi timestamp

kode menghasilkan 0 pelanggaran di artefak task13 terdahulu; hitungan itu hanya

memvalidasi aturan aritmetika terhadap timestamp yang diasumsikan.

Jumlah pasangan yang lolos **verifikasi temporal dan ketersediaan fitur final**

adalah **0**. Semua 649 pasangan paparan berbasis label dan seluruh 419 pasangan

bertarget belum dapat diverifikasi karena waktu finalisasi/sinkronisasi dan

batas agregat aktivitas tidak diketahui. Tidak ada pasangan yang dapat

dinyatakan terbukti bebas leakage; jumlah pasangan yang teridentifikasi tidak

valid secara kalender saja bukan estimasi yang tersedia dari artefak. Target

419 adalah nilai tersimpan pada sesi utama yang dipilih retrospektif, bukan 419

label prospektif yang disetujui.

### Penilaian leakage dan kelayakan

- **Sebelum cutoff:** tidak dapat dipisahkan dari agregat harian tanpa rincian

  event dan batas periode terverifikasi.

- **Pada cutoff:** tidak ada timestamp ketersediaan atau bukti snapshot yang

  menjamin nilai yang tersedia saat itu.

- **Setelah cutoff:** agregat harian penuh berpotensi memuat aktivitas yang

  terjadi setelah waktu prediksi, terutama untuk tanggal yang sama dengan sesi.

- **Availability unknown:** sinkronisasi terlambat, koreksi/reaggregation, dan

  waktu finalisasi seluruh fitur aktivitas tidak tercatat. Risiko ini tidak

  dapat diklasifikasikan sebagai bebas leakage.

Kandidat yang secara tanggal dipilih sebelum tidur mengurangi satu jenis

overlap, tetapi tidak mengatasi keterlambatan nilai agregat. Fitur target sesi

seperti waktu selesai, interval/durasi, jam bangun, serta keputusan memilih

sesi terpanjang setelah sesi selesai tetap tidak boleh menjadi prediktor

prospektif. Target harus didefinisikan sebagai sesi yang akan datang sebelum

hasil sesi diketahui.

\*\*Kesimpulan audit: supervised regression tetap BLOCKED; 0 sampel training

disetujui.\*\* Dataset mendukung audit dan analisis deskriptif terbatas dengan

label kandidat. Untuk membuka gate, diperlukan ekspor mentah atau metadata

otoritatif mengenai definisi `day_time`, rentang agregasi/zona waktu, timestamp

event, waktu sinkronisasi dan finalisasi/koreksi; konfirmasi zona waktu sesi;

serta aturan target prospektif dan cutoff yang ditetapkan sebelum melihat hasil.

### Keterbatasan

Audit ini tidak dapat memeriksa ulang CSV/JSON Samsung Health mentah, metadata

ekspor lengkap, rekaman sinkronisasi, atau tampilan aplikasi untuk contoh sesi.

Inventaris dan hash dari audit terdahulu berguna sebagai jejak historis namun

tidak menggantikan pemeriksaan ulang terhadap sumber. Analisis kuantitatif

pasangan hanya menguji kecocokan label/tanggal kandidat pada CSV olahan, bukan

rekonstruksi paparan aktivitas. Tidak ada imputasi, penghapusan record,

perubahan dataset/notebook, atau training.

## 1.1 Menentukan Objektif Bisnis

### Latar Belakang Kebutuhan Analisis

Samsung Health mencatat aktivitas fisik dan tidur dari waktu ke waktu. Catatan

ini dapat membantu pengguna meninjau rutinitas hariannya, tetapi data mentah

yang tersebar per hari atau per sesi sulit digunakan untuk melihat gambaran

umum. Ringkasan dan visualisasi diperlukan agar perubahan, variasi, serta

keteraturan aktivitas dan tidur lebih mudah dieksplorasi.

Pemeriksaan kualitas data juga menjadi bagian dari kebutuhan analisis. Data

dapat memiliki tanggal yang tidak berpasangan, nilai kosong, atau asumsi waktu

dan satuan yang perlu divalidasi. Memahami keterbatasan tersebut membantu

pengguna membaca hasil dengan konteks yang tepat.

### Permasalahan Pengguna

Pengguna dapat kesulitan untuk:

- merangkum catatan aktivitas fisik dan tidur tanpa meninjau rekaman satu per

  satu;

- mengenali variasi dan pola rutinitas dari hari ke hari;

- memahami konsistensi catatan, termasuk hari dengan data yang tidak lengkap;

- mengeksplorasi apakah metrik aktivitas dan tidur tampak berubah bersama;

- membedakan pola yang terlihat dalam data dari kesimpulan yang tidak didukung

  oleh catatan.

### Objektif Bisnis

\*\*Membantu satu pengguna memahami pola aktivitas fisik dan tidur yang tercatat

dalam data Samsung Health miliknya melalui analisis deskriptif yang terstruktur,

dapat ditinjau, dan memperhatikan kualitas serta privasi data.\*\*

Untuk mendukung objektif tersebut, project akan:

- merangkum metrik aktivitas fisik dan tidur sepanjang periode data yang

  tersedia;

- memperlihatkan variasi dan konsistensi rutinitas, serta perbandingan menurut

  jenis hari jika cakupan data memadai;

- mengeksplorasi hubungan aktivitas dan tidur secara deskriptif, tanpa

  menyimpulkan sebab-akibat;

- mendokumentasikan kualitas, asumsi, dan keterbatasan data yang memengaruhi

  interpretasi.

### Manfaat Hasil Analisis bagi Pengguna

Hasil analisis diharapkan memberi pengguna gambaran rutinitas berdasarkan

catatannya, memudahkan peninjauan perubahan dari waktu ke waktu, dan membantu

menemukan bagian data yang kosong atau perlu ditafsirkan dengan hati-hati.

Informasi tersebut dapat menjadi bahan refleksi pribadi atas kebiasaan yang

tercatat dan membantu pengguna mengajukan pertanyaan lanjutan tentang

rutinitasnya.

Manfaat ini terbatas pada pemahaman data satu pengguna. Analisis bukan

pemeriksaan kesehatan, diagnosis, atau rekomendasi medis.

### Hasil Akhir yang Diharapkan

Hasil akhir project berupa alur pengolahan dan analisis yang terdokumentasi,

ringkasan serta visualisasi pola aktivitas fisik dan tidur, pemeriksaan kualitas

data, dan uraian temuan beserta batas interpretasinya. Luaran tersebut

diharapkan memungkinkan pengguna menjawab pertanyaan deskriptif tentang

rutinitasnya berdasarkan catatan yang benar-benar tersedia.

### Ruang Lingkup dan Batasan

Data yang menjadi konteks project berasal dari satu pengguna. Temuan hanya

menggambarkan catatan pengguna tersebut dan tidak dapat digeneralisasi ke

populasi umum. Hubungan atau pola yang terlihat tidak membuktikan sebab-akibat

dan tidak digunakan untuk membuat klaim medis. Data Samsung Health asli bersifat

pribadi dan disimpan lokal; dashboard publik menggunakan data demo sintetis,

bukan hasil analisis aktual pengguna.

## 1.2 Menentukan Tujuan Teknis Data Science

### Status dan Hubungan dengan Objektif Bisnis

Tujuan teknis mendukung objektif bisnis untuk membantu satu pengguna memahami

pola aktivitas fisik dan tidur yang tercatat melalui analisis deskriptif yang

terstruktur, dapat ditinjau, serta memperhatikan kualitas dan privasi data.

EDA dan dashboard menjadi sarana utama untuk merangkum serta mengeksplorasi

catatan. Regresi terawasi merupakan rencana analisis lanjutan bersyarat, bukan

hasil yang sudah dicapai.

**Model belum dilatih.** Prediksi dan metrik performa belum tersedia. Pemodelan

hanya dipertimbangkan apabila target, fitur, satuan, urutan waktu, dan jumlah

data memenuhi prasyarat pada bagian ini. Bila prasyarat penting tidak terpenuhi

atau tidak dapat diverifikasi, analisis tetap dibatasi pada hal deskriptif yang

didukung data valid.

### 1. Tujuan Exploratory Data Analysis (EDA)

EDA bertujuan memahami struktur, cakupan, dan mutu data sebelum menarik

kesimpulan atau menentukan metode lanjutan. Pemeriksaan meliputi tipe dan

definisi kolom, satuan, cakupan waktu, kelengkapan dan nilai hilang, duplikasi,

nilai tidak wajar, konsistensi pencatatan, serta asumsi tanggal dan zona waktu.

EDA merangkum distribusi dan perubahan metrik aktivitas serta tidur dari waktu

ke waktu, termasuk `sleep_duration_minutes` apabila definisi dan sumber target

telah divalidasi.

EDA juga mengeksplorasi pola aktivitas dan tidur secara deskriptif. Urutan

temporal harus diperhatikan karena aktivitas pada tanggal yang sama belum tentu

terjadi sebelum sesi tidur terkait. Korelasi atau pola bersama tidak

membuktikan sebab-akibat. Hasil EDA digunakan untuk menetapkan batas

interpretasi dan menilai kelayakan analisis lanjutan.

### 2. Tujuan Pengembangan Dashboard

Dashboard bertujuan menyajikan ringkasan dan visualisasi yang membantu pengguna

meninjau tren aktivitas dan tidur, membandingkan periode, serta memahami

kelengkapan dan keterbatasan catatan tanpa memeriksa rekaman satu per satu.

Dashboard mendukung eksplorasi data dan refleksi pribadi; dashboard bukan alat

diagnosis dan tidak menyajikan klaim kausal.

Dashboard publik saat ini menggunakan data demo sintetis. Oleh karena itu,

tampilan demo bukan temuan atau hasil analisis aktual dari data kesehatan

pengguna. Data pribadi diproses lokal dan hanya diringkas setelah validasi yang

sesuai.

### 3. Rencana Supervised Regression

Jika seluruh prasyarat data lolos, rencana analisis terawasi adalah regresi

untuk memperkirakan `sleep_duration_minutes` pada sesi tidur berikutnya.

Sebelum pemodelan, definisi “sesi berikutnya”, waktu saat prediksi dibuat, dan

waktu ketersediaan setiap fitur harus ditetapkan. Hanya informasi yang sudah

tersedia pada waktu prediksi yang dapat menjadi fitur; informasi masa depan atau

yang baru diketahui setelah sesi target berakhir tidak boleh digunakan.

Data direncanakan diurutkan berdasarkan waktu. Periode awal digunakan untuk

pelatihan dan, bila cakupan memadai, validasi temporal; periode yang lebih baru

disisihkan untuk pengujian akhir. Semua kandidat model memakai periode uji

kronologis yang sama. Jika label atau jendela fitur tumpang-tindih di batas

split, purge atau embargo yang sesuai diterapkan untuk mengurangi kebocoran.

Imputasi, penskalaan, pemilihan fitur, dan tuning dipelajari hanya dari data

pelatihan pada setiap fold.

Keberadaan kolom target di dataset tidak otomatis menjadikannya target

prospektif yang valid. Sumber dan definisi `sleep_duration_minutes` harus

konsisten dengan semantik waktu tidur. Pemilihan sesi terpanjang per tanggal

bangun bersifat retrospektif dan belum dengan sendirinya mendefinisikan sesi

berikutnya. Kolom yang mengungkap sesi target, misalnya durasi interval,

waktu mulai/selesai, jam tidur atau jam bangun, berisiko menjadi kebocoran.

Fitur aktivitas pada tanggal target juga hanya dapat digunakan jika terbukti

tersedia sebelum waktu prediksi.

### 4. Alasan Pemilihan Kandidat Model

- **Linear Regression** direncanakan sebagai kandidat sederhana dan relatif

  mudah ditafsirkan. Koefisiennya dapat membantu meninjau hubungan linear,

  meskipun bentuk ini mungkin tidak memadai jika pola nonlinier atau interaksi

  penting.

- **Random Forest Regressor** direncanakan sebagai pembanding yang dapat

  menangkap pola nonlinier dan interaksi tanpa menetapkan bentuk hubungan

  linear. Model ini lebih sulit ditafsirkan dan berisiko overfit, terutama

  ketika observasi valid terbatas.

Keduanya adalah kandidat untuk dievaluasi jika data layak; belum ada model yang

dilatih, dibandingkan, atau ditetapkan sebagai model terbaik.

### 5. Kriteria Kelayakan Pemodelan

Regresi hanya dapat dipertimbangkan setelah seluruh prasyarat berikut

diverifikasi dari data dan sumbernya:

1. **Target:** `sleep_duration_minutes` memiliki definisi sesi prospektif yang

   konsisten, satuan jelas, nilai masuk akal, dan sumber yang dapat ditelusuri.

2. **Fitur:** waktu ketersediaan setiap fitur ditetapkan; fitur tersedia pada

   waktu prediksi dan tidak memuat target, informasi masa depan, atau kebocoran

   tidak langsung.

3. **Satuan dan kontrak data:** durasi konsisten dalam menit; format tanggal,

   zona waktu/offset, semantik waktu lokal, batas hari aktivitas, dan konversi

   sumber telah diverifikasi. Nilai hilang dibedakan dari nilai nol.

4. **Urutan waktu:** timestamp, atribusi tanggal, urutan observasi, dan aturan

   pembentukan sesi telah dipastikan sehingga split kronologis valid.

5. **Jumlah dan cakupan data:** tersedia cukup observasi valid dan rentang waktu

   untuk pelatihan, validasi temporal, serta pengujian yang bermakna. Kecukupan

   dinilai dari variasi target dan ukuran masing-masing bagian, bukan dari

   ambang sampel yang diasumsikan.

6. **Kualitas dan pemisahan:** duplikasi, nilai hilang, perubahan proses

   pencatatan, serta overlap fitur/label dapat ditangani tanpa merusak makna

   evaluasi.

Jika satu prasyarat penting tidak terpenuhi atau tidak dapat diverifikasi,

pelatihan ditunda. EDA dan ringkasan deskriptif tetap dapat dilakukan sejauh

didukung data valid.

## 2.1 Menentukan Kebutuhan Data

Bagian ini menetapkan kebutuhan informasi dan prasyarat data untuk analisis

aktivitas fisik dan tidur serta rencana supervised regression. Kolom yang ada

di dataset tidak otomatis layak menjadi fitur; definisi, satuan, atribusi

waktu, dan kapan nilainya tersedia harus diperiksa terlebih dahulu.

### Kebutuhan informasi aktivitas fisik dan tidur

Analisis deskriptif memerlukan tanggal yang konsisten, durasi dan waktu sesi

tidur, jumlah sesi tidur sekunder, jumlah langkah, durasi aktif, serta konteks

hari dalam minggu dan akhir pekan. Variabel awal yang diperiksa adalah `date`,

`sleep_duration_minutes`, `sleep_interval_minutes`, `sleep_start_local`,

`sleep_end_local`, `bedtime_hour`, `wake_hour`, `step_count`,

`active_time_minutes`, `secondary_sleep_session_count`, `day_of_week`, dan

`is_weekend`. Kualitas data juga perlu ditinjau melalui kelengkapan, tanggal

tanpa observasi, duplikasi, nilai tak wajar, dan konsistensi atribusi tanggal.

Dataset gabungan lokal saat ini memiliki 740 tanggal kalender berurutan dari

09/11/2024 hingga 18/11/2026. Sebanyak 419 tanggal memiliki

`sleep_duration_minutes` dan 321 tanggal kosong. Data tidur diatribusikan ke

tanggal bangun lokal Asia/Jakarta; langkah dan durasi aktif berasal dari

ringkasan aktivitas harian. Tanggal tanpa observasi atau tidur yang tidak

tercatat tetap kosong, bukan dianggap bernilai nol. Nilai-nilai ini merupakan

inventaris dataset kandidat dan tidak membuktikan bahwa semua pengukuran sudah

tervalidasi.

Hubungan aktivitas dan tidur harus mempertimbangkan urutan waktu. Aktivitas

pada tanggal kalender yang sama belum tentu mendahului sesi tidur; analisis

aktivitas sebelum tidur memerlukan cutoff waktu yang ditetapkan relatif

terhadap awal sesi. Pola bersama bersifat deskriptif dan tidak menunjukkan

sebab-akibat.

### Kebutuhan fitur supervised regression

Rencana target adalah `sleep_duration_minutes` untuk sesi tidur berikutnya,

namun definisi sesi berikutnya dan waktu prediksi harus ditetapkan lebih dulu.

Fitur hanya dapat digunakan bila diketahui pada waktu prediksi. Kandidat yang

perlu diuji kesesuaiannya mencakup konteks kalender (`day_of_week`,

`is_weekend`), aktivitas hari sebelumnya seperti lag `step_count` dan

`active_time_minutes`, serta riwayat tidur yang telah tersedia sebelum sesi

target. Aktivitas pada tanggal target hanya dapat dipakai jika pencatatan

tersebut sudah lengkap sebelum prediksi.

Kolom sesi target berisiko menjadi data leakage: `sleep_interval_minutes`,

`sleep_start_local`, `sleep_end_local`, `bedtime_hour`, dan `wake_hour` dapat

mengungkap durasi atau waktu sesi. `secondary_sleep_session_count` juga

berisiko jika baru diketahui setelah seluruh sesi pada tanggal target

tercatat. `step_count` dan `active_time_minutes` pada tanggal target berisiko

jika belum lengkap saat prediksi. `date` serta fitur turunannya tidak otomatis

bocor, tetapi penggunaannya tetap harus sesuai rancangan prediksi dan waktu

ketersediaan. Pemilihan sesi terpanjang per tanggal bangun bersifat

retrospektif dan tidak dengan sendirinya mendefinisikan target prospektif.

### Konsistensi tanggal, waktu, dan satuan

Kolom `date` pada dataset gabungan menggunakan format `dd/mm/yyyy`. Waktu

mulai dan selesai tidur harus ditafsirkan dengan zona waktu dan offset yang

sesuai; integrasi saat ini mengatribusikan sesi ke tanggal bangun Asia/Jakarta

dengan asumsi sumber timestamp yang masih perlu dikonfirmasi. Durasi tidur,

interval tidur, dan waktu aktif dinyatakan dalam menit. Konversi sumber

`active_time_minutes` masih empiris dan perlu dikonfirmasi. Batas hari serta

kelengkapan pencatatan langkah dan aktivitas juga belum terverifikasi.

Perbedaan nilai hilang dan nol harus dipertahankan.

### Kebutuhan data untuk evaluasi kronologis

Dataset memerlukan observasi target valid yang cukup dan rentang waktu yang

memadai untuk pelatihan, validasi temporal (jika jumlahnya mendukung), dan

pengujian pada periode yang lebih baru. Saat ini hanya 419 dari 740 tanggal

kandidat memiliki target terisi; jumlah itu belum memastikan kecukupan karena

definisi target dan validitas label masih perlu dikonfirmasi. Kecukupan harus

dinilai dari jumlah observasi valid di tiap bagian kronologis, rentang waktu,

kelengkapan, dan variasi target aktual, bukan dari ambang sampel yang

diasumsikan. Periode test tidak boleh digunakan untuk fitting atau tuning.

Jika jendela fitur atau label tumpang-tindih antarbagian, terapkan purge atau

embargo temporal yang sesuai. Jika prasyarat tersebut tidak terpenuhi,

pemodelan ditunda dan analisis dibatasi pada ringkasan deskriptif yang

didukung data valid.

## Target Variable Identification, Validation, and Audit

### Identifikasi sumber dan definisi operasional

Target kandidat adalah kolom `sleep_duration_minutes` pada dataset hasil

transformasi `data_transformed/samsung_health_eda.csv`. Kolom ini diturunkan

dari field tersimpan `sleep_duration` pada record sesi tidur

`com.samsung.shealth.sleep` dalam ekspor lokal Samsung Health, sesuai kamus

kolom pipeline dan artefak audit sumber. Pipeline memilih satu sesi utama per

tanggal bangun lokal Asia/Jakarta (interval terpanjang; awal UTC paling awal

sebagai pemecah seri) dan mempertahankan durasi tersimpan sesi tersebut.

Dengan demikian, satu baris dataset kandidat mewakili tanggal kalender, bukan

satu record sesi mentah. Pemilihan sesi bersifat retrospektif.

Definisi operasional target adalah nilai numerik durasi tidur tersimpan untuk

sesi utama terpilih, dalam menit, dengan missing tetap kosong. Kolom

`sleep_interval_minutes` adalah selisih waktu akhir dan awal sesi dalam menit;

kolom tersebut merupakan pemeriksaan pembanding yang terpisah, bukan sumber

untuk mengisi target. Satuan menit didukung nama field hasil, kamus satuan,

rentang dan kecocokan terhadap interval pada artefak audit. Namun, kecocokan

ini tidak membuktikan bahwa durasi merupakan ukuran tidur fisiologis atau

bahwa semantik ekspor berlaku seragam untuk seluruh histori.

### Kelengkapan target

Hitungan dihitung ulang dari CSV EDA aktual yang tersedia. Penyebutnya adalah

seluruh baris kalender dataset kandidat.

| Status target | Jumlah record | Persentase dari total |

| --- | ---: | ---: |

| Terisi | 419 | 56,62% |

| Kosong (`null`/`NaN`) | 321 | 43,38% |

| **Total record** | **740** | **100,00%** |

Snapshot mencakup tanggal 09/11/2024–18/11/2026. Record kosong meliputi hari

tanpa sesi tidur terpilih dan sesi dengan durasi sumber kosong. Record tersebut

tetap tersedia dalam dataset untuk integritas kalender dan analisis lain,

namun tidak memenuhi syarat sebagai contoh berlabel.

### Hasil validasi target

Pemeriksaan langsung pada CSV menunjukkan tipe kolom target `float64` dan 419

nilai terisi dapat dibaca sebagai numerik. Nilai terisi berkisar 190–690 menit,

dengan 50 nilai unik. Tidak ditemukan nilai negatif atau nol. Rentang ini

merupakan hasil observasi, bukan bukti bahwa setiap nilai benar secara

fisiologis; tidak diterapkan ambang klinis atau batas kewajaran buatan.

Tidak ada tanggal duplikat pada 740 baris. Nilai target berulang ditemukan

(689 duplikasi setelah kemunculan pertama; 50 nilai unik), yang menunjukkan

pengulangan nilai durasi dan bukan duplikasi record kalender. Seluruh 419

baris dengan target terisi juga memiliki waktu mulai, waktu akhir, dan

`sleep_interval_minutes`. Sebanyak 416 target sama persis dengan interval;

tiga sisanya berbeda kurang dari satu menit, dengan selisih absolut maksimum

0,2852 menit menurut ringkasan pipeline. Kesamaan ini konsisten dengan durasi

yang merepresentasikan interval tercatat, tetapi sekaligus menunjukkan bahwa

kolom target bukan bukti independen atas durasi tidur fisiologis. Validasi

pipeline juga melaporkan interval positif dan paling lama 690 menit pada

record terpilih serta tidak menemukan interval di luar pemeriksaan awal 3–12

jam; aturan tersebut hanya pemeriksaan kewajaran, bukan validasi klinis.

Provenance yang tersedia mengidentifikasi field sumber dan aturan transformasi.

Ekspor mentah tidak tersedia di workspace pada pemeriksaan ini, sehingga

verifikasi ulang langsung terhadap setiap record sumber tidak dilakukan.

Artefak integrasi mencatat ekspor mentah pernah diperiksa dan hash sumber tidak

berubah pada saat pipeline terdahulu dijalankan. Timestamp tidur yang

diperlakukan sebagai UTC, konversi ke Asia/Jakarta, dan pemilihan sesi utama

tetap merupakan asumsi/aturan pipeline; konfirmasi semantik waktu pada histori

aplikasi belum lengkap.

### Penanganan record tanpa target

Tidak ada target kosong yang diisi dengan nol, interval, imputasi, atau

estimasi. Dataset sumber dan CSV kandidat tidak diubah dalam audit ini. Record

tanpa target tetap berada di antara 740 record tersedia, tetapi tidak dapat

menjadi sampel berlabel untuk pelatihan atau evaluasi regresi. Bila kelak

regresi disetujui, hanya record berlabel yang lolos validasi target,

ketersediaan fitur pada cutoff, dan pembagian temporal boleh dipertimbangkan;

jumlah efektif harus dihitung kembali pada tahap tersebut.

### Alasan target numerik dan tidak memerlukan pelabelan manual

Durasi dalam menit adalah besaran numerik dengan skala bermakna dan dapat

bervariasi sepanjang rentang, sehingga secara bentuk cocok sebagai target

kontinu untuk regresi. Pelabelan manual tidak dilakukan dan tidak diperlukan

untuk memperoleh nilai kandidat: field durasi sudah tersedia pada record

Samsung Health. Ketersediaan kolom numerik tersebut hanya membuktikan adanya

nilai sumber, bukan ketepatan semantik, validitas prediktif, atau kelayakan

seluruh dataset untuk supervised regression.

### Keputusan kelayakan supervised regression

**Status audit: `BLOCKED`. Jumlah sampel pelatihan yang disetujui: 0.**

Sebanyak 419 target terisi bukan berarti 419 sampel telah disahkan. Definisi

target prospektif dan cutoff prediksi belum ditetapkan; sesi terpanjang dipilih

secara retrospektif. Atribusi waktu tidur dan batas hari aktivitas masih perlu

dikonfirmasi, satuan `active_time_minutes` merupakan konversi empiris, serta

fitur terkait sesi target berisiko membocorkan durasi yang hendak diprediksi.

Kecukupan jumlah observasi untuk pembagian kronologis dan validasi fitur juga

belum disetujui. Tidak ada supervised regression yang dijalankan atau klaim

kesiapan model dalam audit ini. Status dapat ditinjau kembali setelah seluruh

prasyarat target, waktu, fitur, dan evaluasi temporal diverifikasi.

## 2.3 Mengintegrasikan Data

### Struktur dan kunci integrasi

Integrasi memakai dua tabel utama dari satu ekspor Samsung Health. Dataset aktivitas berasal dari `com.samsung.shealth.activity.day_summary`: 740 ringkasan harian dengan 740 nilai `day_time` unik. Kolom yang dipakai adalah `day_time`, `step_count`, dan `active_time`; satu baris aktivitas dipertahankan per label tanggal. Dataset tidur berasal dari `com.samsung.shealth.sleep`: 653 sesi mentah dengan waktu mulai, waktu selesai, offset, dan `sleep_duration`. Kolom sumber yang digunakan ialah `start_time`, `end_time`, `time_offset`, serta durasi tersimpan. Sumber aktivitas lain tidak dijumlahkan atau dicampur.

Kunci hasil adalah `date` bertipe tanggal kalender. Untuk aktivitas, `day_time` dipertahankan sebagai label hari sumber tanpa pergeseran. Untuk tidur, timestamp teks diasumsikan UTC, dikonversi ke Asia/Jakarta (+07:00), lalu sesi diatribusikan pada tanggal lokal saat bangun (`end_local`). Offset sumber diperiksa dan seluruh sesi pada snapshot ini sesuai UTC+0700. Asumsi representasi timestamp tidur didukung pemeriksaan cache ekspor, tetapi batas hari aktivitas dan semantik zona waktu belum terkonfirmasi sepenuhnya; karenanya pasangan tanggal yang sama merupakan integrasi kandidat untuk deskripsi, bukan bukti urutan aktivitas sebelum tidur.

### Agregasi sesi tidur

Sebelum agregasi, sesi dengan interval tidak valid dikarantina dan sesi yang bertumpang tindih—termasuk interval identik—dikeluarkan agar durasi tidak dihitung ganda. Dari sesi yang layak pada setiap tanggal bangun lokal, dipilih satu sesi dengan interval terpanjang; jika durasinya sama, waktu mulai UTC paling awal menjadi pemecah seri yang deterministik. Sesi layak lain dihitung pada `secondary_sleep_session_count`, tetapi tidak dijumlahkan dan tidak otomatis disebut tidur siang. `sleep_duration_minutes` tetap berasal dari durasi tersimpan sumber, sedangkan `sleep_interval_minutes` dihitung dari selisih waktu akhir dan awal. Durasi sumber yang kosong tetap kosong; nilai turunan interval tidak dipakai untuk mengisi target.

### Join kalender dan nilai yang tidak tercatat

Tabel tidur yang telah diringkas dan tabel aktivitas harian digabung dengan **outer join** pada `date` satu-ke-satu. Hasil kemudian dilengkapi menjadi kalender harian kontinu sepanjang rentang union kedua sumber. Dengan demikian, hari aktivitas yang tidak memiliki catatan tidur tetap ada; kolom tidur, termasuk `sleep_duration_minutes`, bernilai kosong (`NaN`), bukan nol atau perkiraan. Aktivitas yang tercatat nol dipertahankan sebagai nol sumber. Tidak ada imputasi target.

Dataset kandidat aktual memiliki **740 hari kalender**, dari 09/11/2024 sampai 18/11/2026, dan **12 kolom**: `date`, tujuh kolom rincian/fitur tidur (`sleep_duration_minutes`, `sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`, `bedtime_hour`, `wake_hour`, `secondary_sleep_session_count`), dua kolom aktivitas (`step_count`, `active_time_minutes`), serta `day_of_week` dan `is_weekend`. Pemeriksaan pipeline mencatat 649 tanggal dengan sesi tidur terpilih, 91 tanggal aktivitas tanpa pasangan tanggal tidur, dan tidak ada tanggal tidur di luar cakupan aktivitas. Dari 740 baris, **419 memiliki `sleep_duration_minutes`** dan **321 tidak memiliki nilai target**. Missing tersebut berasal dari catatan durasi sumber yang tidak tersedia dan hari tanpa sesi tidur terpilih; target tidak diisi sembarangan. Hasil ini cocok dengan hitungan kandidat yang diminta, namun tetap tunduk pada validasi lebih lanjut atas asumsi waktu dan satuan aktivitas.

## 2.2 Mengambil Data

### Sumber dan metode pengambilan

Data berasal dari ekspor lokal aplikasi Samsung Health milik satu pengguna,

bukan dari API atau layanan jarak jauh. Snapshot ekspor yang diaudit tercatat

pada 18 November 2026. Bukti proyek mengonfirmasi bentuk ekspor lokal; versi

aplikasi, perangkat yang digunakan untuk mengekspor, dan urutan menu ekspor

tidak tercatat sehingga langkah antarmuka tidak dapat direproduksi secara

persis. Skrip audit membaca ekspor secara rekursif dan memverifikasi hash

SHA-256 tanpa mengubah berkas sumber. Ekspor mentah bersifat privat dan tidak

disertakan dalam repository.

### Format dan jumlah berkas

Inventaris snapshot mencatat **6.575 berkas** pada 132 direktori turunan:

39 CSV dan 6.536 JSON. Sebanyak 6.574 JSON berhasil diparse dan satu JSON

kosong. CSV menggunakan delimiter koma, dengan preamble metadata pada baris

pertama dan header pada baris kedua; JSON menggunakan format teks JSON.

Aktivitas harian memiliki berkas CSV ringkasan dan JSON detail yang dirujuk

oleh CSV.

| Sumber | Berkas tabel yang relevan | Berkas detail relevan | Record mentah | Hasil pipeline |

| --- | ---: | ---: | ---: | --- |

| Aktivitas harian | 1 CSV (`com.samsung.shealth.activity.day_summary`) | 740 JSON detail | 740 ringkasan harian, 740 tanggal | 740 hari kalender |

| Tidur | 1 CSV (`com.samsung.shealth.sleep`) | Tidak ada yang dipakai pipeline | 653 sesi mentah | 649 tanggal tidur setelah pembersihan dan agregasi |

Dua CSV tersebut menjadi input tabel utama. Untuk aktivitas, 740 JSON yang

dirujuk CSV juga diperiksa silang; semuanya bagian dari total 6.575 berkas,

bukan tambahan di luarnya. Angka 649 adalah tanggal tidur hasil pipeline,

bukan jumlah sesi mentah: proses mempertahankan nilai kosong dan menangani

duplikasi interval serta sesi overlap menurut aturan integrasi. Dataset

gabungan kandidat memuat 740 tanggal aktivitas, 649 tanggal dengan tidur,

serta 91 tanggal aktivitas tanpa pasangan tanggal tidur.

### Periode data

Label hari aktivitas mencakup **9 November 2024 sampai 18 November 2026**,

inklusif, sesuai rentang `day_time` pada CSV aktivitas. Timestamp tidur mentah

berkisar dari **1 Februari 2025 sampai 17 November 2026**. Setelah atribusi

tanggal bangun lokal Asia/Jakarta dan agregasi pipeline, terdapat 649 tanggal

tidur. Atribusi waktu lokal merupakan aturan pipeline yang perlu dibaca dengan

keterbatasan asumsi zona waktu yang tercatat pada audit; periode aktivitas

adalah rentang label harian, bukan jaminan semua metrik tercatat tanpa jeda.

### Struktur direktori dan artefak

Ekspor mentah `samsunghealth_*` tidak tersedia langsung di workspace saat

dokumentasi ini diperbarui. Struktur ekspor berikut direkonstruksi dari path

relatif dalam inventaris audit; nama berkas spesifik dapat bervariasi.

```text

samsunghealth_<ekspor-lokal>/             # ekspor asli, privat, tidak diubah

├── csvs/

│   ├── com.samsung.shealth.activity.day_summary*.csv

│   ├── com.samsung.shealth.sleep*.csv

│   └── ...                                # entitas CSV lainnya

└── jsons/

    ├── com.samsung.shealth.activity.day_summary/

    │   └── ...                            # detail aktivitas yang dirujuk CSV

    └── ...                                # entitas JSON dan metadata lainnya



data_audit/

├── audit_report.md                        # metode dan ringkasan inventaris

├── inventory.csv                          # daftar path relatif dan hash

├── sleep_data_dictionary.csv

├── task11a_verification.json

└── task13_validation.json



data_processed/

├── samsung_health_merged.csv              # dataset harian hasil pipeline

└── samsung_health_merged_pretty.xlsx      # salinan untuk peninjauan



scripts/

├── audit_samsung_health.py                # audit baca-saja

└── build_merged_dataset.py                # pembersihan dan integrasi

```

Inventaris dan artefak audit/olah bersifat privat karena memuat rincian

struktur dan waktu data kesehatan. Angka di bagian ini diverifikasi terhadap

`data_audit/audit_report.md`, inventaris, validasi pipeline, dan laporan

integrasi yang tersimpan. Karena ekspor mentah tidak ada di workspace, jumlah

file mentah tidak dihitung ulang dari sumber pada pembaruan dokumentasi ini;

angka tersebut merujuk snapshot audit terdahulu yang hash-nya tercatat tetap

setelah pemeriksaan. Dataset mentah tidak diubah.

## 3.2 Menganalisis Karakteristik Data Statistik

Analisis deskriptif berikut dihitung dari dataset gabungan kandidat lokal `data_processed/samsung_health_merged.csv`, dengan 740 tanggal berurutan (9 November 2024–18 November 2026) dan 12 atribut termasuk tanggal. Untuk tidur, sebagian ringkasan memakai 649 hari dengan sesi terpilih, sedangkan durasi sumber tersedia pada 419 hari. Angka aktivitas tetap merupakan kandidat: batas hari aktivitas belum dikonfirmasi dan konversi menit aktif masih empiris. Missing tidur dipertahankan sebagai kosong, bukan nol.

### Jumlah records dan atribut

Dataset berisi **740 record × 12 atribut**. Satu record mewakili tanggal kalender. Dua kolom waktu dan tanggal melengkapi metrik, fitur kalender, serta hitungan sesi tidur tambahan. Ada 649 tanggal dengan sesi tidur terpilih, 419 tanggal memiliki durasi tidur tersimpan, dan 321 tanggal tanpa durasi tersimpan. Aktivitas tercatat pada semua 740 tanggal, termasuk 0 langkah dan 0 menit aktif pada sejumlah hari; nilai nol tidak membuktikan perangkat dipakai atau pengukuran lengkap.

### Statistik deskriptif

| Variabel | n | Rata-rata | Median | Q1–Q3 | Simpangan baku | Min–maks |

| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| `step_count` | 740 | 1.784,90 | 1.611,50 | 801,75–2.429,75 | 1.431,01 | 0–9.887 |

| `active_time_minutes` | 740 | 19,09 | 17,29 | 8,75–26,13 | 14,94 | 0–100,46 |

| `sleep_duration_minutes` | 419 | 408,02 | 420,00 | 340–480 | 100,54 | 190–690 |

Variasi relatif cukup besar untuk aktivitas (CV sekitar 0,80 untuk langkah dan 0,78 untuk menit aktif), sedangkan CV durasi tidur sekitar 0,25. Rata-rata durasi tidur lebih rendah daripada median, menunjukkan sebaran durasi tidak simetris sempurna. `active_time_minutes` adalah satuan kandidat dari pipeline dan perlu dibaca dengan keterbatasan validasi yang disebutkan di atas.

### Distribusi aktivitas dan durasi tidur

Histogram dan boxplot berikut memperlihatkan distribusi pada skala asli. Jumlah langkah serta waktu aktif terkonsentrasi pada nilai relatif rendah dengan ekor ke nilai tinggi. Durasi tidur lebih terkonsentrasi sekitar 340–480 menit. Boxplot memakai satuan dan rentang sumbu masing-masing sebagaimana data asli.

![Histogram langkah, waktu aktif, durasi tidur, dan boxplot](../artifacts/modeling/activity_distribution.png)

Aturan 1,5×IQR menandai **24 hari outlier atas** untuk `step_count` dan **24 hari outlier atas** untuk `active_time_minutes`; tidak ada outlier durasi tidur menurut aturan tersebut. Batas atas langkah sekitar 4.871,75 dan menit aktif sekitar 52,21. Ini adalah flag statistik untuk diperiksa, bukan alasan menghapus nilai: nilai maksimum yang tercatat masing-masing 9.887 langkah dan 100,46 menit aktif. Langkah dan menit aktif hampir redundan (Pearson r=0,998), kemungkinan karena keduanya berasal dari ringkasan aktivitas yang sama.

### Waktu mulai dan akhir tidur

![Distribusi jam lokal mulai tidur dan bangun](../artifacts/modeling/sleep_distribution.png)

Untuk 649 sesi terpilih, `bedtime_hour` memiliki median **21,33** (sekitar 21:20), namun rerata aritmetiknya 14,51 tidak representatif karena jam melingkar dan observasi melewati tengah malam. Rerata melingkar mulai tidur sekitar **22,08** (22:05). Waktu bangun (`wake_hour`) memiliki median dan rerata **6,33** (sekitar 06:20), dengan simpangan baku 1,56 jam serta rentang 00:20–13:00. Rentang yang lebar menunjukkan catatan dengan jadwal berbeda atau nilai yang perlu ditinjau; ringkasan ini tidak menetapkan penyebab. Jam lokal bersumber dari atribusi pipeline Asia/Jakarta.

### Pola aktivitas dan tidur menurut hari dalam minggu

![Rata-rata aktivitas dan durasi tidur per hari dalam minggu](../artifacts/modeling/day_patterns.png)

Rata-rata langkah paling tinggi pada **Jumat (2.083,91)** dan paling rendah pada **Minggu (1.265,17)**. Menit aktif mengikuti pola serupa: tertinggi Jumat (**22,33 menit**) dan terendah Minggu (**13,27 menit**). Rata-rata tidur terendah pada **Senin (359,68 menit; n=60 durasi)** dan tertinggi pada **Sabtu (434,72 menit; n=60)**. Setiap hari kalender memiliki 105–106 records; jumlah durasi tidur valid per hari hanya 59–60. Perbedaan ini bersifat deskriptif dan tidak mengendalikan kelengkapan pencatatan atau faktor lain.

### Hubungan aktivitas dengan durasi tidur

![Scatter plot aktivitas dan durasi tidur pada tanggal berlabel sama](../artifacts/modeling/correlations.png)

Pada 419 pasangan tanggal lengkap, langkah dengan durasi tidur menunjukkan Pearson r=−0,131, dan menit aktif dengan durasi tidur r=?0,135; keduanya asosiasi linear negatif lemah. Scatter memperlihatkan sebaran yang lebar, bukan hubungan yang kuat. Karena sesi tidur diatribusikan ke tanggal bangun sementara aktivitas adalah ringkasan tanggal kalender, pasangan tanggal sama tidak memastikan aktivitas terjadi sebelum tidur. Tidak ada interpretasi sebab-akibat.

### Pola berdasarkan urutan waktu

![Scatter harian dan rerata bergerak 30 hari](../artifacts/modeling/day_patterns.png)

Aktivitas sangat rendah di awal cakupan: pada 9 November 2024 langkah dan waktu aktif bernilai nol, sedangkan rerata langkah bulanan naik-turun, misalnya sekitar 1.068 pada Mei 2025, 2.582 pada Juni 2026, dan 2.417 pada Oktober 2026. Durasi tidur mulai tercatat belakangan dan juga berubah: rerata bulanannya sekitar 468 menit pada September 2025, turun ke sekitar 368 menit pada Februari 2026, kemudian 458 menit pada Agustus 2026. Titik-titik dan rerata bergerak 30 hari menunjukkan variasi waktu, bukan tren monoton. Awal/akhir rentang, missing tidur, nol aktivitas, perubahan cakupan, serta definisi pencatatan dapat menghasilkan pola semu; karena itu perubahan ini tidak langsung ditafsirkan sebagai perubahan kebiasaan nyata.

Secara keseluruhan, data menunjukkan variasi harian dan perbedaan rerata antarhari, dengan aktivitas akhir pekan lebih rendah pada snapshot ini. Temuan hanya menggambarkan data satu pengguna dan pipeline kandidat. Atribusi tanggal, cakupan aktivitas, durasi sumber yang hilang, dan sesi tidur terpilih membatasi interpretasi; analisis ini tidak membuat klaim klinis maupun populasi.

## 3.1 Menganalisis Tipe dan Relasi Data Statistik

Analisis berikut dijalankan dengan pandas pada `data_processed/samsung_health_merged.csv` (740 baris, 12 kolom). `date` dan dua kolom timestamp lokal dibaca sebagai tanggal/waktu, meskipun CSV menyimpannya sebagai teks. Angka pada tabel merupakan hasil aktual snapshot ini. Korelasi Pearson merangkum asosiasi linear; Spearman dihitung dari peringkat untuk meninjau asosiasi monotonik yang lebih tahan terhadap pencilan. Setiap korelasi memakai observasi yang lengkap untuk pasangan tersebut (pairwise deletion), sehingga ukuran sampel berbeda.

### Tipe kolom dan kelompok variabel

| Kolom | Tipe pandas setelah pembacaan yang sesuai | Kelompok / makna | Missing (dari 740) |

| --- | --- | --- | ---: |

| `date` | `datetime64[ns]` (parse dari teks `dd/mm/yyyy`) | Tanggal kalender | 0 |

| `sleep_duration_minutes` | `float64` | Numerik kontinu, durasi tersimpan (menit) | 321 |

| `sleep_interval_minutes` | `float64` | Numerik kontinu, selisih waktu akhir–awal (menit) | 91 |

| `sleep_start_local` | `datetime64[ns, +07:00]` (parse ISO 8601) | Timestamp waktu mulai lokal | 91 |

| `sleep_end_local` | `datetime64[ns, +07:00]` (parse ISO 8601) | Timestamp waktu selesai lokal | 91 |

| `bedtime_hour` | `float64` | Numerik kontinu, jam mulai desimal [0, 24) | 91 |

| `wake_hour` | `float64` | Numerik kontinu, jam bangun desimal [0, 24) | 91 |

| `step_count` | `int64` | Numerik diskrit, hitungan langkah | 0 |

| `active_time_minutes` | `float64` | Numerik kontinu, waktu aktif kandidat (menit) | 0 |

| `secondary_sleep_session_count` | `float64` | Hitungan sesi tambahan; float karena missing | 91 |

| `day_of_week` | `int64` | Kategorikal ordinal berkode: Senin=0 … Minggu=6 | 0 |

| `is_weekend` | `int64` | Kategorikal biner: 0=hari kerja, 1=akhir pekan | 0 |

Variabel numerik utama adalah metrik aktivitas, durasi/jam tidur dan jumlah sesi tambahan. `day_of_week` dan `is_weekend` sebaiknya diperlakukan sebagai kategori, bukan ukuran numerik kontinu. Tanggal dan timestamp memiliki urutan waktu tetapi bukan metrik numerik untuk korelasi tanpa transformasi yang bermakna. Nol pada aktivitas dipertahankan sebagai nilai tercatat; missing pada tidur bukan nol. Dataset memiliki durasi tidur tersimpan pada 419 hari; interval tidur dan waktu sesi tersedia pada 649 hari.

### Ringkasan numerik

| Variabel | n | Rata-rata | Median | Simpangan baku | Min–maks |

| --- | ---: | ---: | ---: | ---: | ---: |

| `sleep_duration_minutes` | 419 | 408.02 | 420.00 | 100.54 | 190–690 |

| `step_count` | 740 | 1,784.90 | 1,611.50 | 1,431.01 | 0–9,887 |

| `active_time_minutes` | 740 | 19.09 | 17.29 | 14.94 | 0–100.46 |

| `bedtime_hour` | 649 | 14.51\* | 21.33 | 10.13 | 0–23.83 |

| `wake_hour` | 649 | 6.33 | 6.33 | 1.56 | 0.33–13.00 |

\*Rata-rata `bedtime_hour` kurang representatif karena jam bersifat melingkar: mulai tidur pukul 23:50 dan 00:10 berdekatan dalam waktu tetapi jauh pada skala angka mentah. Median serta asosiasi jam di bawah juga perlu dibaca dengan batasan tersebut.

### Relasi aktivitas dan tidur

| Pasangan / pendekatan | n | Pearson r | Spearman ρ | Interpretasi |

| --- | ---: | ---: | ---: | --- |

| `step_count` – `sleep_duration_minutes` pada tanggal sama | 419 | -0.131 | -0.175 | Asosiasi negatif lemah: pada data ini, hari dengan langkah lebih tinggi cenderung berpasangan dengan durasi tersimpan sedikit lebih rendah. |

| `active_time_minutes` – `sleep_duration_minutes` pada tanggal sama | 419 | -0.135 | -0.174 | Asosiasi negatif lemah, konsisten arahnya dengan hitungan langkah. Kuartil langkah dari terendah ke tertinggi memiliki median durasi 450, 420, 395, dan 400 menit; untuk waktu aktif, 450, 420, 400, dan 400 menit. Pola bukan penurunan monoton sempurna. |

| Aktivitas hari sebelumnya: `step_count` – durasi tidur tanggal berikutnya | 419 | 0.002 | 0.019 | Hampir tidak ada asosiasi monotonik/linear pada pasangan tanggal yang tersedia. |

| Aktivitas hari sebelumnya: `active_time_minutes` – durasi tidur tanggal berikutnya | 419 | 0.007 | 0.019 | Hampir tidak ada asosiasi pada pendekatan lag satu hari. |

Perbandingan tanggal sama hanya eksplorasi: sesi tidur yang diatribusikan ke tanggal bangun dapat dimulai sebelum atau pada tanggal sebelumnya, sedangkan label aktivitas adalah hari sumber. Lag satu hari memberi pembanding temporal sederhana, tetapi batas hari aktivitas dan cutoff ketersediaan aktivitas belum tervalidasi; hasil ini bukan pengukuran pasti aktivitas sebelum tidur. Durasi sumber kosong dikeluarkan dari perhitungan, tidak diimputasi.

### Hubungan waktu mulai, waktu bangun, dan durasi

| Pasangan | n | Pearson r | Spearman ρ | Interpretasi |

| --- | ---: | ---: | ---: | --- |

| `bedtime_hour` – `wake_hour` | 649 | -0.363 | -0.190 | Asosiasi negatif lemah hingga sedang pada jam angka mentah; jam mulai melewati tengah malam membuat korelasi biasa kurang sesuai untuk waktu melingkar. |

| `bedtime_hour` – `sleep_duration_minutes` | 419 | 0.485 | 0.218 | Pearson menunjukkan asosiasi positif sedang, tetapi Spearman lebih lemah. Perbedaan ini dan sifat melingkar jam membatasi kesimpulan bahwa tidur lebih larut selalu berhubungan dengan durasi lebih panjang. |

| `wake_hour` – `sleep_duration_minutes` | 419 | 0.283 | 0.286 | Asosiasi positif lemah: waktu bangun lebih larut cenderung berpasangan dengan durasi lebih panjang dalam catatan ini. |

| `sleep_interval_minutes` – `sleep_duration_minutes` | 419 | 1.000 | 1.000 | Kedua metrik identik pada pasangan yang memiliki durasi sumber; interval adalah turunan selisih waktu dan pipeline memvalidasi kesesuaiannya. Korelasi ini bersifat tautologis, bukan bukti hubungan empiris antarvariabel independen. |

### Hubungan `step_count` dan `active_time_minutes`

| Pasangan | n | Pearson r | Spearman ρ | Interpretasi |

| --- | ---: | ---: | ---: | --- |

| `step_count` – `active_time_minutes` | 740 | 0.998 | 0.999 | Hubungan positif sangat kuat: hari dengan langkah lebih banyak hampir selalu memiliki waktu aktif lebih tinggi. Keduanya berasal dari ringkasan aktivitas yang sama dan karena itu tidak dapat dianggap sebagai bukti dua pengukuran independen. |

Secara keseluruhan, aktivitas tanggal sama hanya menunjukkan asosiasi negatif lemah dengan durasi tidur, sementara aktivitas hari sebelumnya nyaris tidak berkorelasi. Hasil deskriptif satu pengguna ini dipengaruhi oleh missing, pemilihan satu sesi tidur terpanjang per tanggal, pencatatan aktivitas nol, asumsi zona waktu, dan definisi kandidat menit aktif. Korelasi tidak membuktikan hubungan sebab-akibat; tidak ada uji inferensial atau klaim populasi yang dibuat.

## 3.3 Laporan Telaah Data Statistik

Telaah ini menyatukan hasil subtask 3.1 (tipe dan relasi variabel) dan 3.2 (karakteristik deskriptif) dari snapshot kandidat `data_processed/samsung_health_merged.csv`. Dataset memiliki 740 record harian dan 12 kolom, mencakup tanggal 9 November 2024–18 November 2026. Satu record mewakili tanggal kalender; data aktivitas tersedia pada seluruh tanggal, sesi tidur terpilih pada 649 tanggal, dan durasi tidur tersimpan pada 419 tanggal. Nilai durasi kosong dipertahankan sebagai missing, bukan nol.

### Tipe dan karakteristik variabel

Kolom mencakup tanggal kalender, timestamp mulai dan selesai lokal, metrik numerik kontinu (durasi tidur, interval, jam desimal, menit aktif), hitungan numerik diskrit (langkah), serta fitur kalender berkode (`day_of_week`, `is_weekend`). `secondary_sleep_session_count` adalah hitungan sesi tambahan yang dapat kosong. Fitur kalender sebaiknya diperlakukan kategorikal; jam dan tanggal tidak bermakna sebagai ukuran kontinu biasa. Definisi tipe, missing, serta ringkasan statistik terperinci tercantum pada bagian 3.1 dan 3.2.

### Statistik deskriptif dan pola aktivitas

Pada 740 hari, rata-rata langkah adalah 1.784,90 (median 1.611,50; rentang 0–9.887), sementara `active_time_minutes` rata-rata 19,09 (median 17,29; rentang 0–100,46). Pada 419 durasi terisi, durasi tersimpan rata-rata 408,02 menit dan median 420 menit (rentang 190–690). Distribusi aktivitas memiliki ekor atas dan masing-masing 24 hari ditandai aturan 1,5×IQR; tanda ini bukan alasan penghapusan otomatis.

Perbedaan menurut hari kalender terlihat dalam ringkasan 3.2: langkah dan menit aktif tertinggi pada Jumat (2.083,91 langkah; 22,33 menit) dan terendah pada Minggu (1.265,17 langkah; 13,27 menit). Nilai tengah langkah dan menit aktif pada Sabtu juga lebih rendah daripada reratanya, sehingga rerata akhir pekan perlu dibaca bersama sebaran. Perbandingan ini bersifat deskriptif, dengan jumlah hari aktivitas 105–106 per hari dalam minggu.

### Pola tidur

Jam mulai tidur memiliki median 21,33 (sekitar 21:20); rata-rata aritmetik 14,51 tidak mewakili waktu melingkar, sementara ringkasan sirkular pada 3.2 adalah sekitar 22,08. Jam bangun memiliki rata-rata dan median 6,33 (sekitar 06:20), simpangan baku 1,56 jam, dan rentang 00:20–13:00. Durasi menurut hari berkisar dari rerata terendah pada Senin (359,68 menit; n=60) hingga tertinggi pada Sabtu (434,72 menit; n=60). Hanya 59–60 durasi valid per kelompok hari, lebih sedikit daripada catatan aktivitas; keterbatasan cakupan ini membatasi perbandingan.

### Hubungan antarvariabel dan visualisasi

![Distribusi aktivitas fisik](../artifacts/modeling/activity_distribution.png)

_Distribusi jumlah langkah dan menit aktif kandidat, dari EDA lokal._

![Distribusi durasi tidur](../artifacts/modeling/sleep_distribution.png)

_Distribusi durasi tidur tersimpan; hanya observasi dengan nilai tersedia yang terwakili._

![Pola rata-rata menurut hari](../artifacts/modeling/day_patterns.png)

_Rata-rata aktivitas dan durasi tersimpan menurut kode hari (Senin=0 hingga Minggu=6); jumlah observasi antarmetrik berbeda._

![Korelasi deskriptif](../artifacts/modeling/correlations.png)

_Matriks Pearson dari pasangan lengkap. Korelasi tidur–langkah (r=−0,131) dan tidur–menit aktif (r=−0,135) pada tanggal berlabel sama lemah dan negatif. Aktivitas hari sebelumnya hampir tidak berkorelasi dengan durasi tanggal berikutnya (Pearson r=0,002 untuk langkah dan 0,007 untuk menit aktif; hasil rinci pada 3.1). Sebaliknya, langkah dan menit aktif sangat berkorelasi (r=0,998), sehingga keduanya bukan indikator independen yang kuat untuk ditafsirkan terpisah._

Relasi pada tanggal sama bukan bukti bahwa aktivitas terjadi sebelum sesi tidur: tidur diatribusikan ke tanggal bangun, sedangkan aktivitas memakai label hari sumber. Lag satu hari pun hanya pembanding kalender dan belum memvalidasi batas hari atau waktu ketersediaan aktivitas. Korelasi interval dengan durasi bernilai sempurna karena interval adalah turunan selisih timestamp yang identik pada pasangan lengkap, bukan hubungan dua ukuran independen.

### Temuan utama dan batas interpretasi

1. Dataset gabungan menyediakan cakupan harian aktivitas yang lebih lengkap daripada durasi tidur tersimpan; 321 dari 740 tanggal tidak memiliki durasi sumber.

2. Aktivitas bervariasi dan langkah bergerak searah hampir sempurna dengan menit aktif. Rerata aktivitas tertinggi tercatat Jumat dan terendah Minggu; hasil ini menggambarkan snapshot satu pengguna.

3. Durasi tersimpan memiliki median 420 menit; rerata per hari menunjukkan variasi, dengan Senin terendah dan Sabtu tertinggi pada ringkasan ini. Jumlah observasi tidur per kelompok lebih kecil daripada aktivitas.

4. Hubungan aktivitas pada tanggal sama dengan durasi tidur lemah dan negatif, sementara asosiasi lag satu hari nyaris nol pada ukuran linear maupun monotonik. Tidak ada dasar di sini untuk menyatakan pengaruh atau sebab-akibat.

5. Dataset dan ukuran aktivitas tetap berstatus kandidat: batas hari aktivitas, konversi menit aktif, seleksi retrospektif satu sesi terpanjang per tanggal bangun, serta missing durasi membatasi generalisasi. Jam tidur melingkar juga tidak tepat diringkas hanya dengan rata-rata aritmetik.

Dengan demikian, 3.1 menjelaskan struktur variabel dan kehati-hatian dalam membaca relasi, sedangkan 3.2 memberikan distribusi dan variasi aktualnya. Bersama-sama, hasil tersebut mendukung telaah deskriptif, tetapi belum mendukung klaim kausal, kesehatan, populasi, ataupun kesiapan pemodelan prediktif. Nilai dan label di atas tidak diubah dari hasil analisis terdokumentasi.

## 4.1 Melakukan Pengecekan Kelengkapan Data

Pemeriksaan dilakukan secara read-only pada snapshot `data_processed/samsung_health_merged.csv` (740 baris, 12 kolom; tanggal kalender 09/11/2024–18/11/2026). Nilai kosong dihitung per kolom sebagai missing, tanpa imputasi dan tanpa mengubah nilai nol yang tercatat. Angka target yang diinformasikan di awal terverifikasi: tersedia pada **419 dari 740 baris** dan kosong pada **321 baris** (56,62% dan 43,38%).

### Pemeriksaan missing per kolom

| Kolom | Terisi | Kosong | Kosong (%) |

| --- | ---: | ---: | ---: |

| `date` | 740 | 0 | 0,00 |

| `sleep_duration_minutes` | 419 | 321 | 43,38 |

| `sleep_interval_minutes` | 649 | 91 | 12,30 |

| `sleep_start_local` | 649 | 91 | 12,30 |

| `sleep_end_local` | 649 | 91 | 12,30 |

| `bedtime_hour` | 649 | 91 | 12,30 |

| `wake_hour` | 649 | 91 | 12,30 |

| `step_count` | 740 | 0 | 0,00 |

| `active_time_minutes` | 740 | 0 | 0,00 |

| `secondary_sleep_session_count` | 649 | 91 | 12,30 |

| `day_of_week` | 740 | 0 | 0,00 |

| `is_weekend` | 740 | 0 | 0,00 |

### Ringkasan validasi kelengkapan dan konsistensi

| Pemeriksaan | Hasil aktual | Catatan |

| --- | --- | --- |

| Target tidur | 419 terisi; 321 kosong dari 740 | Klaim awal terverifikasi. Missing tidak dianggap durasi nol. |

| `step_count` | 740 terisi; 0 kosong | 30 hari bernilai nol; rentang 0–9.887 langkah, tanpa nilai negatif atau pecahan. Nol dipertahankan sebagai catatan, bukan diperlakukan sebagai missing. |

| `active_time_minutes` | 740 terisi; 0 kosong | 30 hari bernilai nol; rentang 0–100,46 menit, tanpa nilai negatif atau nilai di atas 1.440 menit/hari. Nilai pecahan ada pada 710 baris dan wajar untuk hasil konversi durasi. |

| Tanggal | 740 terisi; 0 kosong | 740 tanggal unik; duplikasi tanggal 0. Rentang 09/11/2024–18/11/2026. |

| Waktu mulai/akhir tidur | Masing-masing 649 terisi dan 91 kosong | Missing mulai dan akhir berpasangan pada 91 baris. Dari 649 pasangan, akhir sesudah mulai pada seluruhnya; interval terhitung dari timestamp sama dengan `sleep_interval_minutes` pada 649 baris. |

| Durasi dan interval tidur | Interval: 649 terisi; durasi: 419 terisi | Tidak ada nilai negatif/nol pada keduanya; rentang masing-masing 190–690 menit. Tidak ada yang di luar rentang tinjauan 180–720 menit. Pada 419 pasangan dengan durasi tersimpan, 3 berbeda dari interval kurang dari 1 menit (maksimum 0,286 menit); tidak ada selisih ≥1 menit. |

| Jam tidur turunan | `bedtime_hour` dan `wake_hour`: masing-masing 649 terisi | Seluruh nilai terisi berada pada rentang [0,24), dan sesuai dengan jam lokal dari timestamp masing-masing. |

| Sesi tidur tambahan | 649 terisi; 91 kosong | Rentang 0–1; tidak ditemukan nilai negatif. Kosong sejalan dengan baris tanpa sesi tidur terpilih. |

| Satuan/rentang aktivitas | Aktivitas tercatat harian pada 740 tanggal | `step_count` berupa hitungan bulat, sedangkan `active_time_minutes` memiliki pecahan. Rentang yang tampak masuk akal secara numerik, tetapi konversi sumber `active_time` menjadi menit dan batas hari aktivitas masih asumsi pipeline yang belum diverifikasi terhadap kontrak sumber. |

Ambang 180–720 menit pada tabel hanya penanda tinjauan kewajaran sesi tidur, bukan batas klinis atau aturan untuk menghapus data. Konsistensi interval membuktikan bahwa kolom turunan cocok dengan selisih timestamp, tetapi tidak membuktikan durasi fisiologis tidur. Timestamp memiliki offset `+07:00`; tanggal tidur diatribusikan menurut tanggal bangun lokal, sementara label hari aktivitas masih perlu dikonfirmasi batas waktunya. Karena itu kelengkapan kolom aktivitas tidak dengan sendirinya membuktikan cakupan pengukuran penuh sepanjang hari. Dataset tidak diubah selama pemeriksaan ini.

## 4.2 Membuat Rekomendasi Kelengkapan Data

Rekomendasi berikut diturunkan dari hitungan aktual pada subtask 4.1 untuk snapshot 740 baris dan 12 kolom. Tujuan EDA dan supervised regression memiliki kebutuhan kelengkapan berbeda: EDA deskriptif masih dapat menggunakan observasi yang tersedia pada metrik terkait, sedangkan regresi memerlukan target valid serta fitur yang tersedia secara konsisten pada waktu prediksi.

### Kelompok kolom menurut kelengkapan

| Status | Kolom | Bukti dari 4.1 | Rekomendasi |

| --- | --- | --- | --- |

| Lengkap | `date`, `step_count`, `active_time_minutes`, `day_of_week`, `is_weekend` | Masing-masing 740/740 terisi; tanggal unik dan tidak ada duplikasi. Aktivitas memiliki 30 nilai nol yang tercatat, bukan missing. | Pertahankan untuk ringkasan EDA. Sebelum pemodelan, verifikasi definisi tanggal, satuan menit aktif, dan kapan nilai aktivitas tersedia. Jangan ubah nol menjadi missing tanpa bukti. |

| Missing sebagian | `sleep_duration_minutes` | 419/740 terisi dan 321/740 kosong (43,38% missing). | Untuk EDA tidur, laporkan ukuran sampel valid dan analisis hanya pada target yang tersedia. Jangan mengisi target untuk analisis utama atau pelatihan. |

| Missing berpasangan | `sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`, `bedtime_hour`, `wake_hour`, `secondary_sleep_session_count` | Masing-masing 649/740 terisi dan 91/740 kosong (12,30% missing); waktu mulai dan akhir sama-sama hilang pada baris tanpa tidur terpilih. | Gunakan hanya analisis tidur yang relevan dengan kolom tersebut; pertahankan missing sebagai ketiadaan catatan sesi terpilih. Jangan menyimpulkan bahwa pengguna tidak tidur. |

Penyebab yang dapat didukung data terbatas pada pola struktur: enam kolom terkait sesi tidur sama-sama kosong pada 91 tanggal yang tidak memiliki sesi tidur terpilih di dataset gabungan, sedangkan durasi tersimpan kosong pada 321 tanggal. Pola ini konsisten dengan tidak adanya sesi tidur yang masuk ke tabel harian atau tidak tersedianya durasi sumber pada catatan sesi. Snapshot gabungan sendiri tidak cukup untuk membedakan tidur yang tidak terjadi, tidak terekam, tidak tersinkron, atau tidak terpilih oleh aturan pipeline. Karena itu penyebab operasional missing tidak dapat dipastikan hanya dari nilai kosong.

### Dampak terhadap analisis dan rekomendasi penanganan

| Kebutuhan | Dampak missing/kelengkapan | Rekomendasi |

| --- | --- | --- |

| EDA aktivitas | Kolom aktivitas dan kalender lengkap pada 740 tanggal; catatan nol tetap dapat memengaruhi rerata dan distribusi. Kelengkapan teknis tidak menjamin pengukuran penuh atau batas hari yang benar. | Sajikan jumlah observasi, nol, rentang, dan definisi hari bersama ringkasan. Lakukan analisis deskriptif aktivitas pada seluruh tanggal dengan interpretasi cakupan yang hati-hati. |

| EDA tidur | Durasi hanya tersedia pada 419 tanggal; metrik sesi tersedia pada 649 tanggal. Ringkasan tiap metrik memiliki basis observasi berbeda dan dapat mewakili subset hari yang berbeda. | Laporkan `n` valid per tabel/grafik dan gunakan pasangan lengkap hanya untuk analisis relasi antarvariabel. Jangan menganggap tanggal yang hilang sebagai durasi nol atau ketiadaan tidur. |

| Supervised regression | 321 baris tanpa target tidak dapat menjadi contoh berlabel. Mengisi target akan menciptakan nilai respons yang tidak diamati dan dapat membias hasil evaluasi. | Batasi kandidat pelatihan pada baris dengan target aktual yang valid; pertahankan baris tanpa label untuk deskripsi atau penggunaan lain yang sesuai. Laporkan jumlah baris berlabel yang tersisa pada setiap split kronologis. |

| Fitur aktivitas untuk regresi | `step_count` dan `active_time_minutes` tidak missing pada tabel gabungan, tetapi tanggal sumber, cakupan harian, satuan konversi menit, dan ketersediaan pada waktu prediksi belum terverifikasi. Keduanya juga sangat berkorelasi (Pearson r=0,998 pada telaah 3.1). | Jangan menyatakan fitur siap hanya berdasarkan nol missing. Verifikasi kontrak sumber dan cutoff ketersediaan; gunakan hanya aktivitas yang telah terjadi/tersedia sebelum prediksi, pertimbangkan redundansi kedua metrik, dan evaluasi pada pasangan target-fitur yang benar-benar valid. |

Tidak direkomendasikan menghapus baris atau mengimputasi kolom secara otomatis pada tahap ini. Untuk EDA, pertahankan missing agar pola cakupan tetap terlihat dan gunakan metode perhitungan yang menangani pasangan/observasi tersedia. Untuk pemodelan, imputasi fitur hanya dapat dipertimbangkan setelah fitur dan waktu ketersediaannya lolos validasi; parameter imputasi harus dipelajari dari data train di dalam setiap split/fold, bukan dari keseluruhan dataset. Target tidak diimputasi. Bila kelak ditemukan alasan kuat untuk imputasi atau eksklusi, catat aturan, alasan, jumlah baris terdampak, dan analisis sensitivitasnya.

### Kelayakan target dan fitur

Target `sleep_duration_minutes` **belum layak dinyatakan siap untuk supervised regression**. Secara teknis terdapat 419 label (56,62%), rentang tercatat 190–690 menit, dan pada pasangan berlabel selisih terhadap interval kurang dari satu menit; namun 321 baris tidak berlabel. Lebih penting, definisi target masih merupakan durasi tersimpan untuk sesi terpilih secara retrospektif per tanggal bangun, bukan definisi prospektif “sesi berikutnya” dengan waktu prediksi yang ditentukan. Keberadaan dan kewajaran rentang saja tidak membuktikan kesesuaian semantik target. Regresi hanya dapat dipertimbangkan setelah target prospektif, aturan seleksi sesi, urutan waktu, serta ukuran dan variasi data pada split temporal tervalidasi.

`step_count` dan `active_time_minutes` **lengkap secara kolom tetapi kelayakannya sebagai fitur prediksi masih bersyarat**. Kelengkapan 740/740 dan tidak adanya nilai negatif adalah bukti kualitas dasar, bukan bukti bahwa data aktivitas mencakup hari penuh atau tersedia sebelum waktu prediksi. Perlu verifikasi satuan sumber `active_time`, batas hari, zona/atribusi tanggal, dan cutoff ketersediaan. Aktivitas pada tanggal yang sama dengan tanggal bangun tidur berpotensi terjadi setelah sesi tidur dimulai atau selesai; karena itu fitur tanggal sama tidak boleh dipakai tanpa definisi waktu prediksi yang memastikan tidak ada kebocoran. Lag aktivitas hari sebelumnya dapat menjadi kandidat untuk diuji, tetapi tetap membutuhkan verifikasi timestamp dan semantik hari. Sampai syarat tersebut terpenuhi, kedua kolom dapat dipakai untuk EDA deskriptif sesuai batasan pada 4.1, tetapi belum dapat disahkan sebagai fitur regresi.

## 5.1 Memutuskan Kriteria dan Teknik Pemilihan Data

Bagian ini menetapkan aturan pemilihan data untuk EDA dan rencana supervised

regression durasi tidur. Dataset gabungan harian yang tersedia adalah kandidat

analisis, bukan bukti bahwa seluruh kolom telah memenuhi syarat sebagai fitur

prediktif. Regresi hanya dilanjutkan setelah semantik target dan waktu

ketersediaan fitur dapat diverifikasi.

### Kriteria pemilihan records

Unit record untuk EDA deskriptif ditentukan oleh pertanyaan analisis. Ringkasan

harian dapat dipakai untuk tren aktivitas atau tidur, sedangkan pemeriksaan

durasi dan waktu sesi tidur sebaiknya menggunakan record sesi sebelum agregasi.

Record harus berasal dari tabel dan rentang ekspor yang diaudit, memiliki

struktur yang dapat dibaca, serta memenuhi pemeriksaan tipe dan aturan domain

yang relevan. Record dengan tanggal atau timestamp tidak dapat ditafsirkan,

interval sesi tidak valid, atau duplikasi yang tidak dapat diselesaikan dengan

aturan deterministik dikarantina dan jumlahnya dilaporkan. Sesi yang

bertumpang-tindih tidak dihitung ganda. Nilai hilang dipertahankan sebagai

missing, bukan diubah menjadi nol; nol hanya dipertahankan bila memang tercatat

sebagai nilai sumber yang sah.

Untuk supervised regression, satu record harus mewakili satu target tidur

prospektif yang definisinya konsisten, bukan sekadar satu tanggal kalender.

Record hanya masuk ke himpunan modeling bila label `sleep_duration_minutes`

valid, unitnya terkonfirmasi, waktu target dapat diurutkan, dan fitur yang

dipilih tersedia pada cutoff prediksi. Record tanpa label tidak dipakai untuk

fit atau evaluasi model. Record yang gagal validasi label atau waktu tidak

dihapus tanpa jejak, melainkan dikeluarkan dari modeling dan alasannya

dicatat. Target tidak diimputasi.

### Kriteria pemilihan variabel

Variabel dipilih berdasarkan definisi, relevansi terhadap pertanyaan, mutu,

satuan, granularitas, asal data, dan waktu kapan nilainya diukur serta tersedia.

Untuk EDA, kolom yang sesuai dapat mencakup `date`, `sleep_duration_minutes`,

`sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`,

`bedtime_hour`, `wake_hour`, `secondary_sleep_session_count`, `step_count`,

`active_time_minutes`, `day_of_week`, dan `is_weekend`. Pemakaian setiap kolom

tetap bergantung pada validasi maknanya. Variabel sesi tidur boleh digunakan

untuk menggambarkan sesi secara retrospektif dalam EDA.

Untuk regresi, kandidat terbatas pada konteks kalender yang diketahui pada

cutoff, aktivitas periode sebelumnya yang telah selesai dan tersedia, serta

riwayat tidur yang telah selesai sebelum cutoff. `sleep_interval_minutes`,

`sleep_start_local`, `sleep_end_local`, `bedtime_hour`, dan `wake_hour` dari

sesi target dikeluarkan karena berisi atau mengungkap informasi target.

`secondary_sleep_session_count` pada tanggal target juga dikeluarkan bila baru

diketahui setelah semua sesi tanggal tersebut tercatat. `step_count` dan

`active_time_minutes` pada tanggal yang sama hanya kandidat bersyarat sampai

batas hari aktivitas, kelengkapan agregasi, dan waktu ketersediaannya terbukti

mendahului prediksi. Fitur dengan definisi, satuan, atau lineage yang tidak

dapat diverifikasi tidak dipakai untuk regresi.

### Perbedaan kebutuhan data untuk EDA dan supervised regression

EDA dapat memakai semua observasi valid yang tersedia untuk variabel tertentu;

kelengkapan seluruh kolom pada satu baris tidak diwajibkan. Contohnya, distribusi

durasi tidur dihitung dari sesi dengan durasi valid, sementara tren langkah

dihitung dari hari dengan catatan langkah valid. Analisis pasangan variabel

menggunakan record yang valid untuk pasangan tersebut dan ukuran sampelnya

dilaporkan. Nilai sesi yang baru diketahui setelah tidur selesai boleh tampil

dalam deskripsi retrospektif, tetapi tidak boleh ditafsirkan sebagai informasi

yang sudah tersedia sebelum tidur.

Regresi memerlukan record berlabel dengan target valid dan semua fitur terpilih

tersedia sebelum atau pada cutoff prediksi. Populasi analisis regresi karena

itu dapat lebih kecil daripada populasi EDA. Urutan waktu dipertahankan; data

awal digunakan untuk train dan periode yang lebih baru untuk validasi/test jika

jumlah dan cakupan observasi memadai. Imputasi fitur, penskalaan, seleksi fitur,

dan tuning dipelajari hanya dari data train pada masing-masing split/fold.

Periode test tidak digunakan untuk memilih fitur atau keputusan model.

### Teknik pemilihan data

1. **Filter kualitas berbasis aturan:** periksa skema dan tipe, rentang nilai,

   tanggal/timestamp, duplikasi, overlap sesi, konsistensi durasi, serta satuan.

   Karantina record yang gagal dan simpan alasan serta jumlahnya.

2. **Subset sesuai tujuan:** bentuk subset EDA per variabel atau pasangan

   variabel yang dianalisis. Untuk regresi, tetapkan unit target prospektif,

   cutoff, dan daftar fitur terlebih dahulu, lalu pilih hanya record dengan

   label valid dan fitur yang tersedia tepat waktu.

3. **Pencocokan temporal:** hubungkan aktivitas dengan target memakai timestamp

   dan jendela pengukuran yang selesai sebelum cutoff. Jangan menganggap join

   berdasarkan tanggal bangun atau lag satu hari otomatis membuktikan urutan

   temporal.

4. **Split kronologis:** urutkan berdasarkan waktu target/cutoff lalu gunakan

   periode awal untuk train dan periode lebih baru untuk validasi/test. Hindari

   random row split untuk evaluasi prediksi masa depan. Jika jendela fitur atau

   label beririsan di batas split, terapkan purge/embargo yang sesuai.

5. **Seleksi variabel di dalam train:** daftar kandidat ditetapkan berdasarkan

   domain dan ketersediaan waktu. Seleksi statistik dan tuning dilakukan hanya

   pada train/fold train, bukan dengan melihat keseluruhan data atau test.

Jika jumlah target valid atau rentang waktunya tidak memadai untuk evaluasi

kronologis yang bermakna, regresi ditunda. Split acak tidak digunakan sebagai

jalan pintas untuk mengatasi keterbatasan tersebut.

### Kriteria validitas tanggal dan waktu

- Tanggal harus berhasil diparse memakai format sumber eksplisit, tidak kosong,

  dan berada dalam rentang ekspor yang diaudit. Kunci tanggal pada tabel harian

  harus unik setelah aturan agregasi yang terdokumentasi diterapkan.

- Timestamp sesi perlu memiliki zona waktu/offset yang dapat ditafsirkan.

  Validasi `end > start`, interval positif, dan kesesuaian durasi tersimpan

  terhadap selisih timestamp sebagai pemeriksaan konsistensi, bukan bukti bahwa

  interval sama dengan durasi tidur fisiologis.

- Konversi ke waktu lokal harus mempertahankan offset serta menangani sesi

  lintas tengah malam. Dataset kandidat mengatribusikan tidur ke tanggal bangun

  lokal Asia/Jakarta, sedangkan `day_time` aktivitas adalah label hari sumber;

  tanggal tersebut tidak otomatis menunjukkan urutan kejadian.

- Urutan fitur terhadap target ditentukan dari timestamp aktual serta waktu

  ketersediaan, bukan urutan baris, tanggal yang sama, atau asumsi bahwa hari

  sebelumnya selalu selesai sebelum cutoff.

- Timestamp tanpa offset, tanggal ambigu, tanggal duplikat yang tidak dapat

  diselesaikan, atau urutan waktu yang bertentangan dikeluarkan dari analisis

  temporal sampai sumbernya dapat diklarifikasi. Interpretasi tanggal lokal,

  batas hari aktivitas, dan konversi satuan yang belum terkonfirmasi dicatat

  sebagai keterbatasan.

### Kelayakan fitur berdasarkan waktu pengukuran

Tetapkan kapan prediksi dibuat relatif terhadap sesi target. Fitur layak hanya

jika periode yang diringkas telah berakhir dan nilainya sudah tersedia bagi

proses prediksi pada atau sebelum cutoff. Waktu akhir pengukuran saja tidak

cukup bila sinkronisasi, agregasi, atau pencatatan baru selesai kemudian.

Untuk agregat harian, batas hari, zona waktu, kelengkapan pencatatan, dan waktu

finalisasi harus diketahui.

Aktivitas pada tanggal kalender yang sama dengan tanggal bangun tidak otomatis

mendahului onset tidur; sebagian dapat terjadi sesudah tidur dimulai. Karena

batas hari aktivitas dan waktu ketersediaan `step_count` serta

`active_time_minutes` belum terverifikasi, keduanya tetap kandidat bersyarat.

Aktivitas tanggal sebelumnya pun harus dipastikan selesai dan tersedia sebelum

cutoff melalui timestamp dan semantik hari yang benar, bukan hanya operasi lag.

Riwayat tidur hanya boleh memakai sesi yang berakhir sebelum cutoff dan

dipilih tanpa melihat sesi target. Jika waktu pengukuran atau ketersediaannya

tidak dapat dibuktikan, fitur tersebut dikeluarkan dari regresi.

### Pencegahan data leakage

- Jangan gunakan target, salinan target, transformasi target, atau informasi

  sesi target sebagai prediktor. Ini mencakup durasi/interval, waktu mulai atau

  selesai, jam tidur/bangun, serta ringkasan yang dihitung setelah sesi target.

- Jangan gunakan aktivitas setelah onset tidur target atau agregat yang belum

  lengkap/tersedia pada cutoff. Tanggal bangun maupun tanggal kalender sama

  bukan bukti bahwa fitur mendahului target.

- Hindari pemilihan sesi target atau agregasi yang menggunakan informasi masa

  depan. Pemilihan sesi terpanjang per tanggal bangun bersifat retrospektif dan

  belum dengan sendirinya mendefinisikan target sesi berikutnya.

- Lakukan split kronologis sebelum mempelajari transformasi. Fit imputasi,

  penskalaan, seleksi fitur, dan tuning hanya pada data train setiap fold;

  jangan gunakan statistik dari test atau seluruh periode.

- Cegah overlap jendela fitur/label antarpartisi dengan purge/embargo bila

  diperlukan. Bandingkan model pada periode test kronologis yang sama.

- Catat lineage setiap fitur: sumber, definisi, unit, periode pengukuran, waktu

  tersedia, transformasi, dan hubungannya dengan target. Jika salah satu aspek

  waktu atau makna tidak terverifikasi, keluarkan fitur dari regresi sampai

  bukti tersedia.

Pada snapshot kandidat, data aktivitas harian tersedia secara teknis, tetapi

batas hari, satuan dan waktu finalisasi aktivitas belum seluruhnya

terkonfirmasi. Target sesi tidur prospektif juga belum ditetapkan dari

agregasi sesi terpanjang per tanggal bangun. Oleh sebab itu kriteria ini

menetapkan prosedur seleksi, namun belum menyatakan dataset atau kandidat fitur

siap digunakan untuk pelatihan.

## 5.2 Menentukan Atribut dan Records Data

Keputusan berikut berlaku untuk dataset gabungan kandidat berisi 740 record

harian dan 12 kolom. Kolom dipilih menurut tujuan analisis dan ketersediaan

informasinya; kolom hasil tidur tidak otomatis menjadi prediktor regresi.

### Keputusan atribut

| Atribut | EDA | Peran dalam regresi | Alasan dan batasan |

| --- | --- | --- | --- |

| `date` | Ya | Kunci urut/waktu, bukan fitur mentah | Menjaga urutan, cakupan, dan split kronologis. Tanggal bangun tidak otomatis menunjukkan kapan aktivitas terjadi. |

| `sleep_duration_minutes` | Ya, sebagai hasil tidur | Target kandidat | Durasi tersimpan sumber, 419 nilai terisi. Target sesi prospektif belum didefinisikan/terverifikasi sehingga regresi belum disahkan. Jangan menjadi prediktor bagi dirinya sendiri. |

| `sleep_interval_minutes` | Ya, diagnostik/deskriptif | Dikeluarkan | Turunan waktu akhir dikurangi waktu mulai; berpasangan hampir identik dengan durasi pada label terisi dan membocorkan target jika berasal dari sesi target. |

| `sleep_start_local` | Ya, analisis waktu tidur | Dikeluarkan untuk sesi target | Baru diketahui ketika sesi dimulai; bukan informasi yang tersedia pada cutoff prediksi sebelum sesi target. Dapat menjadi dasar validasi waktu dan rekayasa fitur historis yang telah selesai. |

| `sleep_end_local` | Ya, analisis waktu bangun | Dikeluarkan | Baru diketahui setelah sesi target berakhir dan menentukan tanggal atribusi; kebocoran langsung bila memprediksi durasi sesi tersebut. |

| `bedtime_hour` | Ya, pola jam mulai | Dikeluarkan untuk sesi target | Turunan `sleep_start_local`; mengungkap waktu target dan bersifat melingkar. Riwayat tidur terdahulu hanya kandidat setelah cutoff dipastikan. |

| `wake_hour` | Ya, pola jam bangun | Dikeluarkan | Turunan `sleep_end_local`, terjadi setelah sesi target dan berpotensi langsung membocorkan durasi. |

| `step_count` | Ya, aktivitas dan asosiasi deskriptif | Kandidat bersyarat; belum disahkan | Agregat aktivitas harian tersedia pada 740 baris, tetapi batas hari, zona/atribusi, kelengkapan hari, serta waktu finalisasi belum terkonfirmasi. Aktivitas tanggal sama dapat terjadi setelah tidur mulai. |

| `active_time_minutes` | Ya, aktivitas dan asosiasi deskriptif | Kandidat bersyarat; belum disahkan | Kelengkapan kolom tidak membuktikan satuan resmi maupun tersedianya nilai sebelum cutoff; agregat tanggal sama dapat mencakup waktu setelah onset tidur. |

| `secondary_sleep_session_count` | Ya, deskripsi sesi tambahan | Dikeluarkan | Dihitung setelah pemilihan sesi secara retrospektif; belum terbukti tersedia sebelum target. Bukan label nap dan dapat mengungkap struktur malam target. |

| `day_of_week` | Ya, pola kalender | Kandidat bersyarat | Turunan deterministik `date`; dapat dihitung sebelum cutoff bila tanggal target telah diketahui. Untuk model, gunakan pengkodean kategorikal/siklik dan hindari memasukkan redundansi kalender yang tidak perlu. |

| `is_weekend` | Ya, perbandingan hari kerja/akhir pekan | Kandidat bersyarat | Turunan `date` dan redundan sebagian dengan `day_of_week`; pilih salah satu representasi kalender berdasarkan rancangan model, hanya bila tanggal prediksi diketahui. |

EDA mencakup `date` sebagai indeks waktu, seluruh kolom tidur untuk deskripsi

catatan tidur yang valid, dan `step_count` serta `active_time_minutes` untuk

aktivitas. Statistik tiap kolom memakai nilai yang tersedia; korelasi memakai

pasangan lengkap dan dilaporkan sebagai asosiasi deskriptif, bukan prediksi

atau hubungan kausal. `day_of_week`/`is_weekend` dapat dipakai untuk

pengelompokan kalender. Tidak diwajibkan satu baris lengkap pada seluruh 12

kolom.

Target supervised regression yang direncanakan adalah `sleep_duration_minutes`

(menit) untuk satu sesi tidur mendatang yang didefinisikan sebelum prediksi.

Target ini adalah kandidat saja: dataset saat ini menyimpan sesi terpanjang

secara retrospektif menurut tanggal bangun, sehingga belum membuktikan unit

observasi “sesi berikutnya” ataupun waktu cutoff yang dapat direproduksi.

Karena itu, fitur regresi final belum ditetapkan dan model belum boleh

ditraining. Jika definisi target dan cutoff kelak tervalidasi, fitur kalender

serta agregat/riwayat aktivitas atau tidur hanya boleh masuk bila sumber,

satuan, dan ketersediaannya sebelum cutoff juga tervalidasi.

### Seleksi records dan jumlah

| Tahap/tujuan | Record | Kriteria |

| --- | ---: | --- |

| Dataset gabungan sebelum seleksi | 740 | Satu record per tanggal kalender kontinu, 09/11/2024–18/11/2026; 12 kolom; tidak ada tanggal duplikat. |

| EDA kalender/aktivitas | 740 | Pertahankan seluruh kalender, termasuk missing tidur dan nilai aktivitas nol yang tercatat; jangan tafsirkan missing tidur sebagai durasi nol. |

| EDA yang membutuhkan catatan tidur | 649 | Tanggal dengan sesi tidur terpilih dan kolom waktu tidur tersedia; 91 tanggal tanpa sesi terpilih tetap dipertahankan untuk EDA kalender/aktivitas, bukan dibuang global. |

| Record berlabel durasi | 419 | `sleep_duration_minutes` terisi; 321/740 tidak berlabel (43,38%) dan tidak diimputasi. Ini hanya hitungan label, bukan jumlah sampel latih yang disetujui. |

| Sampel supervised regression yang disetujui saat ini | 0 | Target prospektif dan fitur sebelum cutoff belum dapat diverifikasi; pipeline readiness mengunci training. |

Jumlah 740 adalah jumlah sebelum seleksi tujuan analisis. Dataset integrasi

telah melewati aturan pipeline: 653 sesi tidur mentah menghasilkan 649 tanggal

tidur setelah overlap/duplikasi sesi dikarantina; hasilnya digabung ke 740

tanggal aktivitas dan kalender. Tidak ada jumlah eksklusi tambahan yang

diterapkan untuk EDA. Untuk regresi, 321 record tanpa label tidak dapat

digunakan, namun 419 record berlabel juga belum dianggap layak latih karena

definisi labelnya retrospektif dan ketersediaan fitur belum terbukti. Jangan

mengubah jumlah potensial tersebut menjadi klaim train/test sebelum prasyarat

tersebut diselesaikan.

### Kriteria pemilihan records

- Gunakan hanya record dari ekspor Samsung Health pengguna yang sama dan

  sumber tabel yang telah ditetapkan. Jangan mencampur ekspor, pengguna, atau

  sumber aktivitas yang berbeda tanpa aturan integrasi yang terdokumentasi.

- Untuk EDA, pertahankan kalender kontinu dan record dengan nilai yang hilang

  agar cakupan pencatatan terlihat. Nilai aktivitas nol tetap bernilai nol;

  tanggal tanpa catatan tidur tidak ditafsirkan sebagai tidur berdurasi nol.

- Keluarkan atau karantina record yang gagal validasi struktural atau waktu,

  seperti tanggal/waktu tidak dapat diparse, interval tidur berakhir sebelum

  mulai, durasi negatif, atau record duplikat yang tidak dapat diselesaikan.

  Catat jumlah dan alasan eksklusi.

- Tangani sesi tidur yang bertumpang tindih sebelum agregasi supaya durasi

  tidak dihitung ganda. Aturan memilih satu sesi terpanjang per tanggal bangun

  adalah ringkasan retrospektif untuk EDA, bukan dengan sendirinya definisi

  label “sesi tidur berikutnya”.

- Untuk regresi, satu baris harus merepresentasikan satu target sesi tidur

  prospektif yang terdefinisi, memiliki label durasi aktual valid, serta fitur

  yang lolos aturan waktu di bawah. Baris tanpa label tidak menjadi contoh

  pelatihan; target tidak diimputasi. Jika sesi target belum dapat dibedakan

  dari ringkasan retrospektif, pemodelan ditunda.

### Kriteria pemilihan variabel

- Pertahankan `date`/timestamp sebagai kunci urutan dan validasi. Jadikan

  prediktor hanya variabel dengan definisi, satuan, sumber, dan waktu

  ketersediaan yang jelas.

- Untuk EDA, variabel aktivitas dan tidur dapat diringkas sesuai ketersediaan

  masing-masing. Laporkan `n` valid dan missing untuk setiap ringkasan; untuk

  korelasi gunakan pasangan observasi lengkap dan jelaskan bahwa asosiasi

  tanggal sama bersifat deskriptif.

- Kandidat target regresi adalah `sleep_duration_minutes`, setelah makna

  labelnya dipastikan sebagai durasi sesi target yang akan datang. Kandidat

  fitur aktivitas seperti `step_count` dan `active_time_minutes` tetap

  bersyarat pada satuan, batas hari, atribusi tanggal, dan bukti bahwa nilainya

  sudah tersedia pada cutoff prediksi.

- Fitur kalender seperti hari dalam minggu dapat dihitung hanya dari tanggal

  yang diketahui pada cutoff. Riwayat tidur sebelumnya dapat dipertimbangkan

  jika sesi tersebut telah selesai sebelum cutoff dan pemilihannya tidak

  bergantung pada target mendatang.

- `sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`,

  `bedtime_hour`, dan `wake_hour` dari sesi target bukan prediktor: nilai-nilai

  ini mengungkap atau dibentuk oleh periode target. `secondary_sleep_session_count`

  yang ditentukan setelah tanggal/sesi target juga tidak dipakai sebagai fitur

  prospektif tanpa bukti ketersediaan sebelum cutoff.

### Perbedaan kebutuhan EDA dan supervised regression

EDA dapat memakai record tanpa label tidur untuk memahami kalender, kelengkapan

aktivitas, pola missing, distribusi, dan perubahan waktu. Setiap statistik

memakai observasi yang tersedia untuk variabel terkait; perbandingan antar-

variabel memakai pasangan valid dan ukuran sampelnya dilaporkan. EDA boleh

memeriksa metrik tidur yang baru diketahui setelah sesi berakhir sebagai hasil

deskriptif, selama tidak menafsirkannya sebagai informasi yang tersedia

sebelumnya.

Regresi memerlukan pasangan contoh berlabel: target tidur valid dan seluruh

fitur terpilih tersedia pada waktu prediksi yang telah ditentukan. Record

tanpa target tidak dapat melatih atau mengevaluasi regresi. Seleksi harus

mempertahankan urutan waktu, lalu pemisahan dilakukan secara kronologis agar

periode uji lebih baru daripada periode latih. Transformasi yang belajar dari

data (imputasi fitur, penskalaan, seleksi fitur, dan tuning) hanya di-fit pada

bagian latih di setiap split/fold. Target tidak diimputasi.

### Teknik pemilihan data

1. **Filter berbasis aturan kualitas:** validasi skema, tipe, rentang,

   timestamp, duplikasi, overlap sesi, serta konsistensi satuan; karantina

   kasus gagal dan simpan jejak hitungannya.

2. **Seleksi berbasis tujuan:** bentuk subset EDA sesuai variabel yang sedang

   dianalisis, tanpa mensyaratkan semua kolom lengkap. Bentuk subset regresi

   hanya setelah unit observasi dan target prospektif ditetapkan, lalu pilih

   record berlabel valid dengan fitur yang tersedia sebelum cutoff.

3. **Seleksi temporal:** urutkan berdasarkan timestamp target/cutoff, bukan

   urutan baris atau tanggal bangun semata. Gunakan train/validasi/test

   kronologis; bila jendela fitur atau label beririsan di batas split, gunakan

   purge/embargo yang sesuai.

4. **Seleksi variabel berbasis domain dan waktu:** tetapkan daftar fitur

   sebelum evaluasi dan dokumentasikan alasan inklusi/eksklusi. Pemilihan

   statistik fitur atau tuning dilakukan hanya dalam data latih, bukan dengan

   melihat periode test.

Tidak dilakukan random row split untuk evaluasi prospektif karena dapat

mencampur masa depan ke pelatihan. Bila jumlah record berlabel atau rentang

waktu tidak cukup untuk split temporal yang bermakna, hasilnya adalah belum

layak dimodelkan, bukan alasan untuk mengganti split dengan acak.

### Validitas tanggal dan waktu

- Tanggal harus berhasil diparse dengan format sumber yang eksplisit, tidak

  kosong, dan sesuai rentang ekspor yang diaudit. Pastikan tanggal unik pada

  tabel harian; duplikasi sesi hanya boleh diselesaikan dengan aturan yang

  tercatat.

- Timestamp sesi harus memiliki offset/zona waktu yang dapat ditafsirkan.

  Validasi `end > start`, durasi positif, dan kesesuaian durasi tersimpan

  terhadap selisih timestamp sebagai pemeriksaan konsistensi, bukan bukti

  durasi fisiologis.

- Konversi ke waktu lokal harus mempertahankan offset serta menangani sesi

  lintas tengah malam dengan tanggal atribusi yang dinyatakan eksplisit.

  Dataset kandidat mengatribusikan tidur ke tanggal bangun lokal, sementara

  label hari aktivitas berasal dari `day_time`; kedua tanggal itu tidak boleh

  dianggap sebagai urutan kejadian yang setara.

- Validasi urutan berdasarkan timestamp aktual. Kecocokan tanggal yang sama,

  lag satu hari, atau timestamp hasil agregasi harian tidak membuktikan bahwa

  aktivitas mendahului onset tidur.

### Kelayakan fitur berdasarkan waktu pengukuran

Sebelum seleksi fitur, tetapkan cutoff prediksi untuk setiap sesi target.

Suatu fitur hanya layak bila nilai pengukurannya telah terjadi dan nilai itu

telah tersedia bagi proses prediksi pada atau sebelum cutoff. Timestamp akhir

periode pengukuran saja belum cukup jika data baru disinkronkan atau dihitung

kemudian; waktu ketersediaan juga perlu diketahui. Fitur agregat harian hanya

dapat dipakai jika batas hari dan cutoff menjamin agregat tersebut telah

lengkap sebelum prediksi.

Aktivitas pada tanggal kalender yang sama dengan tanggal bangun tidur tidak

otomatis layak: sebagian dapat terjadi setelah tidur dimulai. `step_count` dan

`active_time_minutes` tetap kandidat bersyarat sampai batas hari aktivitas,

satuan, dan waktu finalisasi/tersedianya agregat dikonfirmasi. Aktivitas hari

sebelumnya juga perlu pemeriksaan cutoff, zona waktu, dan batas hari; lag

kalender sendiri bukan bukti temporal. Riwayat tidur boleh digunakan hanya

untuk sesi yang selesai sebelum cutoff, dengan aturan pemilihan riwayat yang

tidak menggunakan informasi target.

### Pencegahan data leakage

- Jangan memasukkan durasi, interval, waktu mulai/selesai, jam tidur/bangun,

  skor, atau ringkasan lain dari sesi target sebagai fitur. Variabel turunan

  atau salinan yang secara langsung maupun tidak langsung mengodekan target

  juga dilarang.

- Jangan memakai aktivitas yang diukur setelah onset tidur target atau nilai

  agregat yang baru lengkap/tersedia setelah cutoff. Jangan memakai tanggal

  bangun sebagai pengganti bukti waktu ketersediaan.

- Susun split secara kronologis sebelum fitting transformasi; semua imputasi

  fitur, penskalaan, seleksi fitur, dan tuning dibatasi pada data latih tiap

  fold. Test akhir tidak digunakan untuk keputusan model.

- Hindari overlap jendela fitur/label di batas split dengan purge/embargo bila

  diperlukan. Jangan memilih fitur berdasarkan korelasi yang dihitung dari

  seluruh periode termasuk test.

- Lakukan audit lineage fitur: untuk setiap prediktor catat sumber, waktu

  pengukuran, waktu tersedia, transformasi, dan hubungan terhadap target.

  Jika salah satunya tidak dapat diverifikasi, keluarkan fitur itu dari regresi

  sampai bukti tersedia.

Pada snapshot saat ini, kolom aktivitas harian lengkap secara teknis tetapi

batas hari dan cutoff ketersediaannya belum terverifikasi; target sesi

prospektif juga belum didefinisikan dari ringkasan sesi terpanjang per tanggal

bangun. Karena itu aturan di atas menetapkan proses seleksi, tetapi belum

mengesahkan dataset atau fitur untuk pelatihan regresi.

### 6.1 Pembersihan Data Kotor

Pembersihan menggunakan kandidat gabungan harian yang sebelumnya divalidasi,

`data_processed/samsung_health_merged.csv`, dan menulis keluaran terpisah ke

`data_cleaned/samsung_health_cleaned.csv`. Ekspor Samsung Health mentah tidak

tersedia di workspace pada saat pengerjaan subtask ini; karena itu berkas

kandidat dipertahankan tanpa perubahan dan dipakai sebagai sumber pemrosesan

ulang. Keluaran tetap berstatus kandidat, sebab batas hari aktivitas, zona

waktu sumber, dan interpretasi menit aktif belum terkonfirmasi sepenuhnya.

Rincian hitungan pemeriksaan disimpan dalam

`data_cleaned/cleaning_validation.json`; skrip reproduksi adalah

`scripts/clean_validated_dataset.py`.

| Pemeriksaan | Tindakan dan bukti aktual |

| --- | --- |

| Duplikasi | Tidak ada duplikasi baris maupun tanggal pada kandidat harian (0/740). Di tahap pembentukan kandidat sesi ditemukan satu kelebihan interval duplikat; dua baris overlap dikarantina agar tidak dihitung ganda. Data sumber mentah tidak tersedia untuk audit ulang pada langkah ini. |

| Missing values | Missing dipertahankan. Dari 740 baris, target `sleep_duration_minutes` tersedia pada 419 dan tetap kosong pada 321; kolom waktu/interval tidur kosong pada 91 hari tanpa sesi terpilih. Tidak ada imputasi target atau pengubahan missing menjadi nol. |

| Tanggal dan waktu | Tanggal dibaca dengan format eksplisit `%d/%m/%Y`; 0 tanggal gagal parse. Timestamp lokal ISO 8601 dengan offset diperiksa; 0 timestamp gagal parse. |

| Durasi tidur | Tidak ditemukan durasi tersimpan atau interval ≤0 maupun >1.440 menit. Tidak ada urutan waktu mulai/akhir terbalik. Rentang durasi tersimpan aktual 190–690 menit. |

| Aktivitas fisik | Tidak ditemukan langkah negatif/pecahan, atau menit aktif negatif/>1.440. Nilai nol aktivitas dipertahankan; terdapat 30 hari bernilai nol. |

| Satuan | `active_time_minutes` pada kandidat tetap menggunakan konversi empiris `active_time/60.000`, didukung rekonsiliasi bin JSON terdahulu (`mTimeUnit=600000`, selisih maksimum 1 ms), tetapi statusnya masih kandidat dan tidak dikonversi ulang pada langkah ini. |

| Outlier | Tidak ada penghapusan berdasarkan IQR atau ekstrem statistik. Maksimum 9.887 langkah dan 100,46 menit aktif dipertahankan karena bukti validasi tidak menyatakan nilai tersebut keliru. |

| Agregasi tidur | Selisih durasi interval terhadap `end-start` kurang dari 1 menit pada seluruh pasangan valid; 0 inkonsistensi ≥1 menit dan 0 pola missing mulai/interval yang tidak selaras. Tahap kandidat sebelumnya mengarantina dua baris overlap dan tidak menjumlahkan sesi sekunder. |

Hasil pembersihan aktual tetap **740 baris dan 12 kolom**, tanpa penghapusan

baris atau pengisian nilai. Batas outlier biologis tidak disimpulkan dari

distribusi satu pengguna; nilai ekstrem yang valid tetap dipertahankan. Untuk

mereproduksi pemeriksaan, jalankan `python scripts/clean_validated_dataset.py`.

### 6.2 Laporan Hasil Pembersihan Data

Laporan ini merangkum eksekusi aktual `python scripts/clean_validated_dataset.py`

pada `data_processed/samsung_health_merged.csv`. Sumber tersebut adalah

kandidat gabungan harian tervalidasi, bukan ekspor mentah Samsung Health;

ekspor mentah tidak tersedia di workspace. Karena itu hasil berikut

menggambarkan pemeriksaan kandidat dan tidak mengklaim audit ulang atas setiap

record sumber. Bukti hitungannya dicatat di

`data_cleaned/cleaning_validation.json`.

**Kondisi sebelum pembersihan.** Dataset sumber memiliki 740 records dan 12

kolom. Sebelum transformasi, skrip memeriksa duplikasi, tanggal, timestamp,

rentang numerik aktivitas dan tidur, urutan interval tidur, serta konsistensi

interval terhadap timestamp. Kolom target `sleep_duration_minutes` memiliki

419 nilai terisi dan 321 nilai kosong. Missing pada kolom interval dan waktu

tidur muncul pada 91 records.

**Permasalahan dan penanganan.** Pemeriksaan tidak menemukan record yang gagal

validasi: duplikasi baris/tanggal 0, tanggal tidak valid 0, timestamp tidak

valid 0, durasi atau interval tidur di luar rentang `(0, 1.440]` menit 0,

langkah negatif atau pecahan 0, menit aktif di luar rentang `[0, 1.440]` 0,

urutan waktu tidur terbalik 0, selisih agregasi tidur minimal 1 menit 0, dan

pola missing interval/waktu yang tidak selaras 0. Oleh sebab itu tidak ada

record yang perlu dikarantina atau dihapus.

Skrip membaca tanggal dengan format `%d/%m/%Y`, memvalidasi timestamp ISO 8601

dengan offset, serta mengonversi kolom numerik ke tipe numerik untuk pemeriksaan

domain. Tujuannya memastikan representasi dapat diparse dan nilai memenuhi

batas yang ditetapkan; nilai sumber yang lolos dipertahankan. Missing tidak

diimputasi atau diubah menjadi nol karena ketiadaan sesi tidur bukan durasi

tidur nol dan tidak ada dasar untuk menebak label. Tidak dilakukan pemangkasan

outlier statistik: nilai maksimum aktivitas 9.887 langkah dan 100,46 menit,

serta durasi tidur 190–690 menit dipertahankan karena pemeriksaan tidak

membuktikan nilai tersebut salah. Satuan tidak diskalakan ulang agar tidak

mengubah kontrak kandidat yang sedang dipakai.

**Jumlah perubahan atau penghapusan.** Jumlah records sumber 740 dan keluaran

740, sehingga **0 records dihapus** dan tidak ada pengisian atau penghapusan

nilai. Pemrosesan menghasilkan salinan keluaran terpisah dan menerapkan parsing,

konversi tipe numerik, serta serialisasi CSV; tidak ada perubahan nilai

semantik yang dicatat. Jumlah missing target tetap 321.

**Kondisi setelah pembersihan.** Hasil memiliki 740 records dan 12 kolom.

Tidak ditemukan pelanggaran validasi dalam pemeriksaan yang dijalankan.

Target `sleep_duration_minutes` tersedia pada **419 records** dan kosong pada

**321 records**. Kolom tidur `sleep_interval_minutes`, `sleep_start_local`,

`sleep_end_local`, `bedtime_hour`, `wake_hour`, dan

`secondary_sleep_session_count` masing-masing kosong pada 91 records;

kolom aktivitas dan kalender yang diperiksa tidak memiliki nilai kosong.

Keluaran berada di `data_cleaned/samsung_health_cleaned.csv`.

**Rekomendasi analisis selanjutnya.** EDA dapat melaporkan ukuran sampel valid

dan missing untuk setiap variabel serta mempertahankan kalender kontinu;

missing tidur jangan ditafsirkan sebagai tidur nol. Analisis berlabel hanya

menggunakan 419 nilai target valid tanpa imputasi target. Sebelum regresi,

verifikasi ekspor mentah, sumber dan definisi target, satuan serta batas hari

aktivitas, atribusi tanggal tidur, zona waktu, dan ketersediaan fitur terhadap

cutoff prediksi. Target sesi berikutnya belum terdefinisi secara prospektif

hanya dengan ringkasan sesi terpanjang per tanggal bangun; hindari fitur yang

mengungkap sesi target dan gunakan pemisahan kronologis setelah seluruh

prasyarat kelayakan terpenuhi. Selama verifikasi itu belum selesai, batasi

kesimpulan pada analisis deskriptif yang didukung kandidat ini.

### 6. Rencana Evaluasi

Setelah gate kelayakan lolos dan model benar-benar dilatih, evaluasi dilakukan

pada **chronological train-test split**: observasi awal untuk pelatihan dan

periode lebih baru untuk test. Test tidak digunakan untuk fitting, imputasi,

penskalaan, pemilihan model, maupun tuning. Bila ukuran data mendukung, validasi

temporal dilakukan hanya di dalam periode train. Prediksi semua kandidat

dibandingkan dengan nilai aktual pada test yang sama.

Metrik dilaporkan dalam konteks satuan target, yaitu menit:

- **MAE (Mean Absolute Error):** rata-rata nilai absolut selisih prediksi dan

  aktual; nilai lebih rendah berarti galat absolut rata-rata lebih kecil.

- **RMSE (Root Mean Squared Error):** akar dari rata-rata kuadrat selisih;

  satuannya menit dan galat besar mendapat bobot lebih besar.

- **R² (koefisien determinasi):** membandingkan galat model dengan baseline

  prediksi rata-rata target pada data uji. Nilai lebih tinggi umumnya lebih

  baik; nilai negatif menunjukkan performa di bawah baseline tersebut.

MAE, RMSE, dan R² belum dihitung karena model belum dilatih. Tidak ada klaim

performa atau keberhasilan prediksi sebelum pelatihan dan evaluasi kronologis

benar-benar dijalankan.

### Status Data untuk Pemodelan

Dataset gabungan saat ini masih kandidat. Konfirmasi batas hari aktivitas,

satuan aktivitas, atribusi waktu, dan definisi target sesi prospektif masih

diperlukan. Dengan demikian, status pemodelan belum dapat dinyatakan siap;

rencana regresi di atas tetap bersyarat pada verifikasi tersebut.

## 7.1 Menganalisis Teknik Transformasi Data

Transformasi berikut merupakan rancangan untuk analisis dan pemodelan dari

kandidat harian 740 tanggal. Nilai sumber dan missing dipertahankan; fitur

turunan dibuat sebagai kolom baru dan tidak menggantikan definisi sumber.

Penerapan untuk prediksi hanya dilakukan setelah cutoff prediksi, definisi

target, dan waktu ketersediaan setiap fitur ditetapkan.

### Konversi satuan durasi ke menit

Gunakan menit sebagai satuan analitis konsisten untuk durasi tidur tersimpan,

interval tidur, dan waktu aktif. `sleep_duration_minutes` sudah menyatakan

durasi tersimpan Samsung Health dalam menit; jangan mengubahnya lagi atau

mengganti missing dengan interval. `sleep_interval_minutes` juga sudah dalam

menit dan merupakan selisih timestamp, sehingga tetap menjadi ukuran terpisah.

`active_time_minutes` pada kandidat dibentuk dengan konversi empiris

`active_time / 60.000`; rekonsiliasi terdahulu mendukung faktor ini, tetapi

semantik/batas hari sumber masih perlu dikonfirmasi. Jika sumber mentah tersedia,

verifikasi satuan sebelum konversi dan catat faktor konversi agar konversi

berulang tidak terjadi. Menit memudahkan perbandingan dan interpretasi galat

model; jam dapat diturunkan untuk tampilan dengan membagi 60, tanpa mengubah

kolom analitis kanonik.

### Standardisasi dan normalisasi numerik

Penskalaan bukan keharusan untuk EDA atau model berbasis pohon, tetapi berguna

bagi regresi berregularisasi, regresi berbasis jarak, atau optimisasi yang

peka skala. Untuk fitur numerik kontinu, standardisasi z-score adalah pilihan

awal; robust scaling dapat dipertimbangkan bila distribusi miring dan pencilan

valid terbukti mengganggu. Normalisasi min-max hanya digunakan bila algoritme

atau interpretasi memang memerlukannya karena rentang hasil sensitif pada

nilai ekstrem. `step_count` yang menceng dapat dievaluasi dengan

`log1p(step_count)`; pertahankan juga makna nol dan dokumentasikan transformasi.

Jangan menskalakan identifier tanggal, kode kategori, target untuk pelaporan,

atau fitur biner secara otomatis. Imputer dan scaler harus di-fit hanya pada

bagian train masing-masing fold kronologis, lalu diterapkan tanpa fitting ulang

pada validation/test. Statistik seluruh dataset atau test tidak boleh dipakai.

### Ekstraksi tanggal dan waktu

Dari `date`, ekstrak tahun, bulan, hari dalam bulan, hari dalam tahun, dan

indeks hari dalam minggu bila ada alasan analitis. Untuk kalender, representasi

hari dalam tahun sebaiknya siklik; tahun kabisat perlu ditangani konsisten.

`sleep_start_local` dan `sleep_end_local` tetap diparse sebagai timestamp

berzona, setelah asumsi konversi Asia/Jakarta diverifikasi. Turunkan jam dan

menit lokal untuk analisis jadwal, tetapi untuk regresi gunakan transformasi

siklik (lihat bagian fitur waktu) alih-alih angka jam linear. Tanggal kalender

atau timestamp mentah tidak dimasukkan langsung sebagai angka kontinu kecuali

tren waktu memang menjadi prediktor yang disengaja dan valid secara prospektif.

### Transformasi variabel hari

`day_of_week` merupakan kategori nominal berurutan untuk pelaporan, bukan

besaran numerik kontinu. Gunakan one-hot encoding dengan urutan kategori

Senin–Minggu yang tetap, atau encoding siklik bila kontinuitas hari berdekatan

memang sesuai tujuan. `is_weekend` dapat dipertahankan sebagai indikator

boolean bila kontras akhir pekan relevan; hindari memasukkan keduanya secara

otomatis tanpa memeriksa redundansi dan definisi akhir pekan lokal. Untuk

prediksi, hari harus dihitung dari tanggal yang memang diketahui pada cutoff.

### Fitur aktivitas dengan rentang berbeda

`step_count` (0–9.887 pada snapshot) dan `active_time_minutes` (0–100,46)

memiliki skala berbeda. Pertahankan nilai asli untuk interpretasi dan EDA;

gunakan scaler khusus pipeline model sesuai kebutuhan algoritme. Distribusi

langkah yang miring dapat diuji dengan `log1p`, sementara nol aktivitas

dipertahankan sebagai nol sumber dan tidak dianggap bukti perangkat lengkap.

Jangan membuang nilai tinggi hanya karena berbeda skala; lakukan validasi

sumber/domain dahulu. `secondary_sleep_session_count` adalah hitungan diskret,

bukan ukuran kontinu biasa. Bandingkan model dengan dan tanpa transformasi

secara kronologis pada train/validation, bukan memilih berdasarkan test.

### Feature engineering yang relevan

Kandidat fitur yang dapat dibentuk setelah lolos pemeriksaan waktu ketersediaan:

- Komponen siklik jam tidur/bangun dan hari dalam minggu.

- Indikator akhir pekan serta hari libur hanya jika kalender dan konteks lokal

  tersedia serta dapat diketahui saat prediksi.

- Fitur lag aktivitas yang benar-benar telah tersedia sebelum cutoff, misalnya

  langkah hari sebelumnya; rolling mean/median 7 hari yang dihitung dengan

  jendela tertinggal (`shift(1)` sebelum rolling), bukan termasuk hari target.

- Ringkasan histori tidur terdahulu seperti lag durasi atau rolling mean,

  hanya jika target sesi sebelumnya telah teramati sebelum cutoff dan missing

  serta jumlah observasi pembentuk ringkasan ikut diperlakukan secara eksplisit.

Jangan membentuk prediktor dari tidur target yang hendak diperkirakan.

`sleep_duration_minutes`, `sleep_interval_minutes`, `sleep_start_local`,

`sleep_end_local`, `bedtime_hour`, `wake_hour`, dan ringkasan turunannya pada

tanggal target mengungkap hasil sesi itu. Pasangan aktivitas dan tidur pada

tanggal kalender yang sama juga belum terbukti tersedia sebelum onset tidur;

statusnya tidak aman sebagai prediktor sampai batas hari dan cutoff sumber

diverifikasi. Korelasi kontemporer boleh dideskripsikan sebagai EDA dengan

batas interpretasi, tetapi tidak otomatis menjadi fitur prediksi.

### Risiko data leakage dan urutan transformasi

Untuk estimasi sesi berikutnya, pertama tetapkan waktu prediksi (cutoff),

definisi sesi target, serta timestamp saat setiap sumber aktivitas tersedia.

Kemudian buat fitur hanya dari informasi dengan waktu tersedia tidak lebih

akhir daripada cutoff. Buat split kronologis sebelum fitting imputasi,

encoding yang mempelajari kategori, scaling, pemilihan fitur, atau tuning.

Transformasi deterministik seperti konversi satuan dan encoding siklik boleh

didefinisikan sebelumnya, tetapi tidak boleh memakai statistik masa depan.

Rolling dan lag harus bergeser agar observasi target maupun hari sesudahnya

tidak masuk. Hindari random split, agregasi yang memakai seluruh seri,

normalisasi sebelum split, pemilihan fitur berdasarkan seluruh periode, dan

penggunaan test untuk keputusan model. Terapkan purge/embargo bila jendela

fitur atau label tumpang-tindih di batas split. Catat lineage tiap fitur:

sumber, waktu ukur, waktu ketersediaan, rumus, dan hubungan dengan target.

Saat ini definisi target prospektif dan cutoff ketersediaan aktivitas belum

terkonfirmasi. Karena itu rekomendasi feature engineering di atas bersyarat;

dataset kandidat belum menyatakan fitur aktivitas hari yang sama aman untuk

prediksi tidur. Analisis deskriptif dapat memakai transformasi representasi

yang terdokumentasi, tetapi klaim prediktif menunggu verifikasi tersebut.

## 7.2 Melakukan Transformasi Data

Transformasi direproduksi dengan `python scripts/transform_samsung_health.py`

dari kandidat `data_processed/samsung_health_merged.csv`. Seluruh hasil berada

terpisah di `data_transformed/` (direktori privat/lokal, diabaikan Git); sumber

gabungan tidak ditimpa. Pada eksekusi ini terdapat 740 baris bertanggal

2024-11-09 sampai 2026-11-18.

### Dataset EDA

`data_transformed/samsung_health_eda.csv` memuat 740 baris dan 22 kolom.

Kolom sumber dipertahankan, termasuk missing; tidak ada imputasi maupun

penghapusan observasi. Tanggal diparse memakai format eksplisit dd/mm/yyyy

untuk operasi, lalu diturunkan menjadi `year`, `month`, `day_of_month`,

`day_of_year`, dan nama hari. `step_count_log1p = log1p(step_count)` ditambahkan

sebagai representasi alternatif; hitungan asli dan nilai nol tetap tersedia.

Timestamp tidur ber-offset +07:00 dikonversi untuk ekstraksi jam lokal, lalu

direpresentasikan sebagai pasangan sinus/kosinus `bedtime_hour_*` dan

`wake_hour_*`; timestamp dan kolom jam asal tetap ada. Karena durasi tidur dan

aktivitas kandidat telah bersatuan menit, tidak dilakukan konversi ulang.

Encoding nama hari adalah label deskriptif, bukan encoding fitted untuk model.

Ringkasan missing dari sumber: durasi tidur tersimpan 321, interval 91, waktu

mulai/akhir tidur masing-masing 91, jam tidur/bangun masing-masing 91, dan

jumlah sesi sekunder 91. Tanggal, langkah, waktu aktif, hari dalam minggu, dan

indikator akhir pekan tidak missing. Missing tidak diisi nol.

### Dataset dan preprocessing pemodelan

`data_transformed/samsung_health_model_split.csv` menyimpan kandidat mentah

dengan penanda split kronologis: 592 baris pertama (2024-11-09–2026-06-23)

untuk train dan 148 baris terakhir (2026-06-24–2026-11-18) untuk test.

Split ini hanya menetapkan batas urutan waktu. Tidak ada imputasi, encoding

yang dipelajari, standardisasi, fitting model, maupun metrik evaluasi yang

dijalankan: pemeriksaan kesiapan tetap `BLOCKED` karena batas hari aktivitas,

satuannya, atribusi timestamp, serta definisi target prospektif belum

terverifikasi. Dengan demikian belum ada fitur prediktif yang disahkan.

Setelah blocker diselesaikan, imputasi dan scaler (serta encoder bila fitur

kategorikal dipakai) harus dimasukkan ke pipeline dan di-fit hanya pada train

pada setiap fold kronologis; objek fitted yang sama kemudian mentransformasi

validation/test. Target dan fitur yang mengungkap sesi target tidak diskalakan

atau digunakan sebagai prediktor. `data_transformed/transformation_summary.json`

mencatat jumlah baris, tanggal split, missing, status readiness, dan alasan

belum fitting. Skrip transformasi tidak mengubah sumber maupun melatih model.

## 7.3 Dokumentasi Konstruksi Dataset

Bagian ini merangkum konstruksi dataset dari kandidat gabungan harian yang dibahas pada 7.1 (pilihan teknik) dan dieksekusi pada 7.2 (hasil transformasi). Sumber operasionalnya adalah `data_processed/samsung_health_merged.csv`, yaitu kandidat hasil integrasi/validasi, bukan ekspor mentah. Konstruksi menghasilkan representasi deskriptif untuk EDA dan salinan berindeks waktu untuk pemeriksaan kesiapan supervised regression. Keduanya ditulis terpisah di `data_transformed/` agar sumber tidak tertimpa.

### Struktur sebelum konstruksi

Snapshot aktual berisi **740 baris × 12 kolom**, satu baris per tanggal dari 2024-11-09 sampai 2026-11-18. Kolomnya adalah `date`, `step_count`, `active_time_minutes`, `day_of_week`, `is_weekend`, `sleep_duration_minutes`, `sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`, `bedtime_hour`, `wake_hour`, dan `secondary_sleep_session_count`. Aktivitas serta kalender lengkap; target durasi tidur memiliki 419 nilai terisi dan 321 missing, sedangkan masing-masing dari lima ringkasan sesi/interval tidur memiliki 91 missing. Nilai nol aktivitas tetap merupakan nilai tercatat.

### Teknik, alasan, dan parameter

Konstruksi mempertahankan kolom sumber dan missing. Teknik deterministik menambah representasi yang berguna untuk deskripsi kalender dan pola siklik tanpa menghapus makna kolom asli. Parameter yang benar-benar diterapkan:

| Atribut hasil | Konstruksi aktual | Alasan |

|---|---|---|

| `year`, `month`, `day_of_month`, `day_of_year` | Komponen dari `date`; tipe bilangan bulat masing-masing int16, int8, int8, int16 | Memudahkan pengelompokan kalender dan tren deskriptif. |

| `day_of_week_name` | Nama hari dari tanggal | Label kategori yang mudah dibaca; bukan encoder hasil fitting. |

| `step_count_log1p` | `ln(1 + step_count)` (`numpy.log1p`) | Menyediakan representasi alternatif untuk hitungan yang dapat menceng; `step_count` asli tetap ada. |

| `bedtime_hour_sin`, `bedtime_hour_cos` | Jam lokal `sleep_start_local` dikonversi ke `Asia/Jakarta`; `sin/cos(2π × jam/24)` | Jam 23:xx dan 00:xx berdekatan secara siklik, tidak diperlakukan sebagai ujung skala yang berjauhan. |

| `wake_hour_sin`, `wake_hour_cos` | Rumus sama untuk `sleep_end_local` | Menyediakan representasi siklik waktu bangun. |

Jam desimal dihitung dari jam + menit/60 + detik/3600. Timestamp sumber tetap dipertahankan. Tidak dilakukan konversi ulang satuan durasi/aktivitas, imputasi, penghapusan baris, pemangkasan pencilan, encoding fitted, atau scaling.

### Perbandingan aktual sebelum dan sesudah

| Keluaran | Baris × kolom | Perubahan dan kondisi |

|---|---:|---|

| Kandidat sumber sebelum konstruksi | 740 × 12 | Satu record harian; rentang tanggal 2024-11-09–2026-11-18. |

| Dataset EDA `samsung_health_eda.csv` | 740 × 22 | 12 kolom sumber dipertahankan dan 10 atribut di atas ditambahkan; tidak ada baris dihapus atau missing yang diisi. |

| Dataset split `samsung_health_model_split.csv` | 740 × 13 | 12 kolom sumber ditambah penanda `split`; 592 baris train dan 148 test. Ini kandidat berlabel campuran, bukan matriks fitur yang telah disetujui atau data yang sudah siap dilatih. |

Dataset EDA mempertahankan missing: 321 pada `sleep_duration_minutes` dan 91 pada masing-masing kolom tidur/interval yang disebutkan di atas. Atribut waktu turunan dari timestamp yang hilang juga tetap kosong. Jadi konstruksi menambah representasi, bukan observasi; tidak mengubah jumlah sampel maupun cakupan label.

### Struktur untuk EDA

`samsung_health_eda.csv` adalah data harian lengkap sebanyak 740 baris dengan seluruh 12 kolom sumber plus 10 fitur kalender, logaritmik, dan siklik. Gunakan kolom sumber untuk interpretasi kanonik dan kolom turunan sebagai alternatif eksplorasi. Ringkasan tidur harus memakai observasi valid per metrik dan melaporkan `n`; missing tidur bukan nol atau bukti tidak tidur. Atribut jam tidur/bangun dan relasinya dengan aktivitas bersifat deskriptif/retrospektif.

### Struktur untuk supervised regression

`samsung_health_model_split.csv` menyimpan kolom kandidat sumber tanpa transformasi fitted, diurutkan kronologis, ditambah `split`. 80% pertama (592; 2024-11-09–2026-06-23) ditandai `train`, 20% terakhir (148; 2026-06-24–2026-11-18) ditandai `test`. Kolom `sleep_duration_minutes` merupakan kandidat target tersimpan, tetapi 321 baris tanpa label tidak menjadi contoh berlabel. Dataset ini belum menetapkan target prospektif atau fitur prediksi yang disahkan. Status readiness masih **BLOCKED**, sehingga jumlah sampel regresi yang disetujui saat ini **0**; split hanya artefak persiapan kronologis, bukan bukti model layak dilatih.

### Pencegahan data leakage

Skrip menetapkan split berdasarkan urutan tanggal sebelum transformasi apa pun yang memerlukan parameter terpelajar. Tidak ada scaler, imputasi, encoder fitted, pemilihan fitur, atau model yang di-fit; karena itu statistik test tidak masuk ke proses train. Bila prasyarat kelayakan kelak lolos, pipeline tersebut harus di-fit hanya pada train (dan ulang per fold temporal), lalu diaplikasikan ke validation/test. Target tidak diimputasi.

Secara semantik, kolom tidur pada tanggal target (`sleep_duration_minutes`, `sleep_interval_minutes`, waktu mulai/akhir, jam tidur/bangun, serta turunannya) mengungkap sesi yang hendak diprediksi dan tidak boleh menjadi fitur. Aktivitas tanggal yang sama juga belum terbukti tersedia sebelum cutoff tidur. Definisi target prospektif, cutoff, zona/atribusi tanggal, dan waktu ketersediaan aktivitas masih perlu diverifikasi; gunakan hanya informasi yang tersedia pada atau sebelum cutoff dan hitung lag/rolling dengan menggeser jendela agar target serta masa depan tidak ikut. Uraian teknik dan batas ini mengikuti rancangan 7.1; angka serta nama berkasnya merujuk eksekusi aktual 7.2.

## 8.1 Melakukan Pelabelan Data

### Identifikasi dan definisi target

Target kandidat untuk rencana supervised regression adalah

`sleep_duration_minutes`, nilai numerik kontinu dalam menit. Nilainya diturunkan

dari kolom `com.samsung.health.sleep.sleep_duration` pada ekspor Samsung

Health, bukan label kategori yang dibuat manual. Dataset gabungan

`data_processed/samsung_health_merged.csv` dibentuk dari catatan sesi tidur:

catatan dengan interval tidak valid atau tumpang-tindih dikarantina, lalu satu

sesi terpanjang dipilih untuk setiap tanggal bangun lokal Asia/Jakarta.

Nilai durasi tersimpan sumber dipertahankan; durasi interval dari selisih

timestamp disimpan terpisah sebagai `sleep_interval_minutes` dan tidak dipakai

untuk mengisi target yang kosong. Pemeriksaan pipeline memastikan nilai target

positif, tidak melebihi 1.440 menit, dan berbeda kurang dari satu menit dari

interval sesi yang tercatat.

Definisi tersebut menjelaskan label observasi retrospektif pada dataset

kandidat, tetapi belum cukup untuk menetapkannya sebagai label prospektif

“sesi tidur berikutnya”. Pemilihan sesi terpanjang per tanggal bangun dan

atribusi tanggal belum membuktikan bahwa setiap record adalah unit sesi target

yang ditentukan sebelum prediksi. Representasi timestamp dan batas hari

aktivitas juga masih memiliki asumsi yang belum seluruhnya diverifikasi.

### Kelengkapan dan ketersediaan label

Pada snapshot 740 record harian (9 November 2024–18 November 2026),

`sleep_duration_minutes` bertipe numerik (`float64` pada tabel hasil), dengan

419 nilai terisi (56,62%) dan 321 nilai kosong (43,38%). Label terisi berasal

dari durasi tersimpan pada sesi tidur terpilih. Missing muncul ketika tidak ada

sesi tidur terpilih pada tanggal tersebut atau nilai durasi sumber tidak

tersedia. Record tanpa target tidak merupakan contoh berlabel untuk regresi;

missing tidak berarti nol, dan tidak diimputasi atau diganti nilai sintetis.

Karena itu target tersedia pada sebagian, bukan setiap, record.

### Kebocoran target dan status pelabelan tambahan

Kolom tidur yang mengungkap hasil sesi target tidak boleh menjadi prediktor

untuk sesi yang sama: `sleep_interval_minutes`, `sleep_start_local`,

`sleep_end_local`, `bedtime_hour`, `wake_hour`, dan turunan atau ringkasannya.

Sebagian kolom tersebut secara langsung mengungkap durasi atau baru diketahui

setelah sesi selesai. `step_count` dan `active_time_minutes` pada tanggal

target juga belum aman dipakai karena ketersediaan sebelum cutoff tidur belum

diverifikasi. Fitur kandidat harus dibentuk dari informasi yang telah tersedia

pada waktu prediksi, misalnya riwayat tidur/aktivitas ber-lag setelah cutoff

dan semantik waktunya dipastikan. Transformasi saat ini belum mengesahkan

fitur prediktif; status kesiapan model tetap **BLOCKED**.

Pelabelan manual tambahan tidak diperlukan untuk target regresi ini karena

durasi numerik sudah tersedia dari catatan sumber pada 419 record. Yang masih

diperlukan adalah verifikasi definisi dan lineage label, penetapan unit sesi

target serta cutoff prospektif, dan penanganan missing sesuai metode tanpa

mengada-adakan nilai. Tidak dibuat kelas seperti “tidur baik/buruk”, tidak

dilakukan pelabelan kategori tidur manual, dan tidak dibuat target sintetis.

## 8.2 Laporan Hasil Pelabelan Data

### Target dan definisi operasional

Target kandidat yang dilaporkan adalah `sleep_duration_minutes`, variabel

numerik kontinu dalam menit untuk durasi tidur tersimpan pada sesi terpilih.

Pada konstruksi dataset harian, satu sesi terpanjang yang layak dipilih untuk

setiap tanggal bangun lokal Asia/Jakarta. Karena itu target saat ini merupakan

label observasional retrospektif pada record tanggal bangun, bukan label kelas

dan belum terbukti sebagai durasi “sesi tidur berikutnya” yang ditetapkan

sebelum prediksi.

Nilai label bersumber dari kolom `sleep_duration` pada catatan sesi

`com.samsung.shealth.sleep` dalam ekspor lokal Samsung Health. Nilai tersimpan

dipertahankan sebagai `sleep_duration_minutes`. `sleep_interval_minutes`

dihitung terpisah dari selisih waktu selesai dan mulai; ia bukan sumber

pengganti atau imputasi label. Tidak dilakukan pelabelan manual, pembuatan

label sintetis, maupun klasifikasi baik/buruk. Pelabelan tambahan tidak

diperlukan karena sumber sudah menyediakan durasi numerik untuk sesi yang

memiliki catatan; pekerjaan yang tersisa adalah verifikasi semantik dan

kesiapan pemakaiannya sebagai target prediksi.

### Jumlah target dan penanganan record kosong

Pada snapshot kandidat berisi 740 record harian bertanggal 9 November 2024

sampai 18 November 2026, terdapat **419 target terisi (56,62%)** dan \*\*321

target kosong (43,38%)\*\*. Angka kosong mencakup tanggal tanpa sesi tidur

terpilih serta durasi sumber yang tidak tersedia. Tidak ada target kosong yang

diubah menjadi nol, diturunkan dari interval, atau diimputasi. Record tanpa

target tetap dipertahankan untuk integritas kalender dan analisis lain, tetapi

bukan contoh berlabel untuk supervised regression. Jika pemodelan kelak

disetujui, baris tanpa target dikeluarkan dari himpunan contoh berlabel untuk

fit/evaluasi; jumlah efektif harus dihitung lagi setelah validasi target,

cutoff waktu, dan pembagian temporal.

### Validasi label

Pemeriksaan pipeline memvalidasi bahwa target terisi bernilai positif, tidak

lebih dari 1.440 menit, dan berbeda kurang dari satu menit dari interval sesi

tercatat. Audit kandidat juga memeriksa konsistensi tanggal bangun dengan

`date`, kelengkapan dan urutan timestamp mulai/selesai, tanggal unik, serta

nilai target nol atau negatif. Ini adalah pemeriksaan konsistensi dan rentang

atas data kandidat, bukan konfirmasi independen terhadap makna atau akurasi

sensor Samsung Health. Catatan sumber kosong tetap kosong.

### Kelayakan untuk supervised regression

Secara tipe data, durasi dalam menit adalah target kontinu yang sesuai untuk

formulasi regresi. Namun dataset \*\*belum layak dinyatakan siap untuk supervised

regression**: status audit tetap **BLOCKED\*\* dan jumlah sampel pelatihan yang

disahkan saat ini **0**. Selain 321 record tanpa target, pemilihan sesi

terpanjang dilakukan retrospektif dan belum menetapkan sesi target/cutoff

prospektif. Batas hari aktivitas UTC atau Asia/Jakarta, satuan waktu aktif,

serta atribusi timestamp tidur juga masih memerlukan verifikasi. Kolom tidur

pada sesi target membocorkan hasil yang hendak diprediksi; aktivitas pada

tanggal terkait pun belum terbukti tersedia sebelum cutoff. Dengan demikian,

419 nilai terisi menunjukkan ketersediaan label sumber, bukan persetujuan

419 sampel untuk pelatihan. Regresi dapat dipertimbangkan setelah definisi

target prospektif, lineage, cutoff dan fitur yang tersedia sebelumnya

ditetapkan serta lolos validasi temporal.

## 9.1 Menyiapkan Parameter Model

### Kelayakan jumlah data

Dataset kandidat mencakup 740 tanggal kalender, dengan 419 nilai target

`sleep_duration_minutes` dan 321 target kosong. Secara jumlah, 419 label

memadai untuk **eksperimen awal dua model sederhana** dengan spesifikasi

terbatas dan satu test kronologis; jumlah ini tidak cukup untuk klaim

generalisasi yang kuat, dan tidak mengatasi bias satu subjek maupun missing

43,38%. Bila seluruh 419 label valid setelah gate semantik, pembagian 80/20

menghasilkan **335 sampel train dan 84 sampel test** (pembulatan ke bilangan

bulat dengan total tetap 419). Ukuran test 84 memungkinkan MAE/RMSE/R² awal,

tetapi hasil R² dapat tidak stabil pada rentang waktu dan variasi target yang

terbatas. Pelaporan tetap deskriptif dan eksploratif.

Jumlah tersebut adalah **rancangan bersyarat**, bukan jumlah yang disahkan

untuk fitting saat ini. Status readiness masih BLOCKED dan sampel supervised

yang disetujui saat ini 0: definisi target prospektif, cutoff prediksi,

atribusi waktu, serta ketersediaan fitur belum terverifikasi. Jangan melatih

model sampai gate ini lolos.

### Target dan fitur yang direncanakan

- **Target:** `sleep_duration_minutes`, numerik kontinu dalam menit, hanya

  setelah dipastikan merepresentasikan sesi tidur prospektif yang telah

  didefinisikan. Target kosong tidak diimputasi.

- **Kandidat input:** `day_of_week` (dikodekan kategorikal atau sin/cos, pilih

  satu representasi), serta `step_count` dan `active_time_minutes` dari

  periode yang benar-benar selesai dan tersedia sebelum cutoff. Aktivitas

  tanggal target hanya boleh dipakai setelah batas hari, satuan, atribusi, dan

  waktu finalisasi dibuktikan sesuai cutoff.

- **Kandidat tambahan bersyarat:** durasi tidur sebelumnya, dihitung dari

  sesi yang telah selesai sebelum cutoff dan disejajarkan menurut waktu;

  jangan memakai shift baris sederhana pada kalender yang memiliki label

  hilang. `is_weekend` redundant dengan `day_of_week`, jadi tidak dimasukkan

  bersamaan tanpa alasan dan pengujian khusus.

- **Dikeluarkan:** target itu sendiri; `sleep_interval_minutes`, waktu/jam

  mulai dan akhir, `bedtime_hour`, `wake_hour`, serta

  `secondary_sleep_session_count` dari sesi target karena mengungkap atau

  ditentukan setelah target. `date` berfungsi sebagai kunci urutan, bukan

  prediktor mentah. Tidak ada imputasi fitur atau transformasi yang boleh

  di-fit memakai test.

Daftar di atas adalah rancangan kandidat, bukan kontrak fitur final. Pilih

hanya fitur yang lolos audit lineage dan cutoff; jika belum ada fitur yang

terbukti tersedia sebelumnya, eksperimen tetap ditunda. Perbandingan model

harus menggunakan baris dan fitur yang sama.

### Split kronologis

Urutkan observasi berlabel menurut tanggal/waktu target, lalu alokasikan

**80% observasi berlabel paling awal untuk train (335)** dan \*\*20% paling akhir

untuk test (84)\*\*. Jangan melakukan random split atau mengacak urutan waktu.

Batas split ditentukan berdasarkan urutan 419 label valid, bukan 80/20 dari

740 tanggal dengan menganggap label kosong sebagai sampel. Pastikan semua

fitur tersedia pada cutoff terkait; purge record di sekitar batas bila

rentang informasi/label melintasi cutoff. Jika label kosong mengakibatkan

gap, split tetap mengikuti tanggal, tidak mengisi gap dengan target buatan.

Test hanya digunakan sekali untuk evaluasi final. Bila pemilihan atau tuning

parameter diperlukan, gunakan validasi expanding-window kronologis di dalam

train saja, dengan pemisahan berdasarkan tanggal dan purge yang sesuai; tanpa

tuning, parameter awal di bawah dikunci sebelum test dilihat.

### Parameter model yang direncanakan

| Model | Parameter awal yang direncanakan | Alasan |

| --- | --- | --- |

| Linear Regression (`sklearn.linear_model.LinearRegression`) | `fit_intercept=True`; parameter lainnya default pustaka | Baseline linear sederhana dengan intersep untuk mengukur hubungan linear tanpa menambah banyak derajat kebebasan pada sampel terbatas. Tidak ada `random_state` karena estimasi ini deterministik. |

| Random Forest Regressor (`sklearn.ensemble.RandomForestRegressor`) | `n_estimators=200`, `max_depth=3`, `min_samples_leaf=5`, `random_state=42`, `n_jobs=-1` | 200 pohon memberi agregasi stabil dengan biaya ringan pada data sekecil ini; kedalaman 3 dan minimal 5 sampel daun membatasi kompleksitas/overfit. Seed 42 membuat hasil dapat direproduksi; seluruh core dapat dipakai untuk komputasi lokal. |

Nilai tersebut adalah konfigurasi awal yang beralasan, bukan hasil tuning atau

klaim optimal. Jika validasi temporal train dilakukan, opsi tuning RF dibuat

terbatas dan dipilih hanya dari validasi train. `random_state=42` hanya

berlaku bagi Random Forest karena prosedur bootstrap/pemilihan fiturnya

melibatkan keacakan; jangan mengartikan seed sebagai pengacak split waktu.

### Evaluasi yang direncanakan dan status aktual

Laporkan semua metrik pada **test kronologis yang sama**, dalam satuan menit:

- **MAE** sebagai galat absolut rata-rata dan metrik utama;

- **RMSE** untuk memberi penalti lebih besar pada galat besar;

- **R²** sebagai perbandingan terhadap baseline rata-rata target test; nilai

  negatif berarti lebih buruk dari baseline tersebut.

Cantumkan jumlah sampel test dan rentang tanggal, serta interpretasikan R²

dengan hati-hati karena hanya satu subjek dan 84 sampel test rencana. Metrik

belum dihitung.

| Komponen | Direncanakan | Benar-benar digunakan saat ini |

| --- | --- | --- |

| Target valid | 419 kandidat; 335 train + 84 test bila gate lolos | 0 sampel disahkan untuk supervised training; model belum fit |

| Split | Kronologis 80/20 pada label valid | Artefak persiapan `samsung_health_model_split.csv` menandai 592/740 tanggal kalender sebagai train dan 148/740 sebagai test; ini bukan split 335/84 label berizin, dan belum dipakai untuk evaluasi model |

| Model/parameter | Linear Regression dan Random Forest dengan parameter pada tabel di atas | Belum digunakan; belum ada training atau tuning |

| Evaluasi | MAE, RMSE, R² pada test yang sama | Belum dihitung; tidak ada klaim performa |

## 9.2 Menggunakan Tools Pemodelan

### Keputusan kelayakan aktual

**Keputusan: training tidak dijalankan; status dataset tetap `BLOCKED`.**

Pemeriksaan ulang mengacu pada dataset kandidat lokal

`data_processed/samsung_health_merged.csv` (740 tanggal, 9 November 2024–18

November 2026) dan catatan transformasi/audit. Ada 419 nilai kandidat

`sleep_duration_minutes` dan 321 nilai kosong, tetapi hanya \*\*0 sampel yang

disahkan\*\* untuk supervised training. Jumlah nilai terisi tidak mengatasi

ketidakpastian definisi target dan waktu fitur.

Gate belum terpenuhi karena sesi tidur terpanjang dipilih retrospektif per

tanggal bangun, bukan berdasarkan definisi sesi target prospektif dan cutoff

prediksi; atribusi timestamp tidur dari UTC ke waktu lokal belum dikonfirmasi

terhadap histori sumber; batas hari aktivitas UTC/Asia-Jakarta belum

terverifikasi; dan `active_time_minutes` berasal dari konversi empiris. Waktu

ketersediaan fitur pada cutoff juga belum dapat dibuktikan. Memasukkan

`sleep_interval_minutes`, waktu/jam mulai atau akhir, maupun metrik sesi target

akan membocorkan target; aktivitas pada tanggal terkait belum terbukti sudah

final saat prediksi. Karena itu tidak ada fitur final yang disahkan dan tidak

ada split train/test berlabel yang layak dieksekusi.

### Rancangan model bersyarat

Konfigurasi berikut dicatat sebagai rancangan jika kelak kontrak data lolos;

konfigurasi ini **tidak dijalankan**:

| Komponen | Rancangan | Status aktual pada pemeriksaan ini |

| --- | --- | --- |

| Target | `sleep_duration_minutes` (menit), setelah definisi prospektif dan lineage dikonfirmasi | Kandidat saja; 419 terisi, 321 kosong; 0 disahkan |

| Fitur | Hanya fitur yang terbukti tersedia sebelum cutoff; kandidat kalender dan lag aktivitas/riwayat yang sudah selesai | Belum ditetapkan; tidak ada fitur yang disahkan |

| Kebocoran | Keluarkan metrik dan timestamp sesi target; jangan gunakan aktivitas yang belum final | Risiko belum dapat diselesaikan dari kontrak yang tersedia |

| Split | Urut waktu; rencana 80% label valid paling awal untuk train dan 20% terbaru untuk test, dengan purge bila jendela melintasi batas | Tidak dijalankan. Artefak kalender 592/148 bukan split sampel berlabel untuk evaluasi |

| Linear Regression | `fit_intercept=True`, parameter lain default scikit-learn | Tidak di-fit |

| Random Forest Regressor | `n_estimators=200`, `max_depth=3`, `min_samples_leaf=5`, `random_state=42`, `n_jobs=-1` | Tidak di-fit |

| Metrik | MAE, RMSE, dan R² pada test kronologis yang sama | Tidak dihitung; tidak ada hasil perbandingan |

Tanpa fitur dan label yang lolos gate, melakukan prediksi atau menghitung

metrik tidak bermakna. Tidak ada model terbaik dan tidak ada klaim keberhasilan.

Tidak dibuat artefak model terlatih. Spesifikasi pipeline kandidat di

`src/modeling/models.py` hanya membangun estimator; ia tidak melakukan fitting.

### Eksekusi dan artefak

Pemeriksaan kesiapan proyek berada di `src/modeling/readiness.py` dan

`scripts/run_modeling_readiness.py`; `require_ready` sengaja menghentikan

training untuk kandidat ini. Pada pemeriksaan ulang kali ini, skrip EDA lokal

tidak dapat dijalankan karena interpreter `.venv` tidak memiliki dependensi

`matplotlib` (`ModuleNotFoundError`). Tidak ada paket yang dipasang dan tidak

ada fitting yang dilakukan. Maka angka dataset di atas adalah hasil audit dan

artefak proyek yang telah tersedia, bukan hasil training baru.

Artefak split persiapan yang belum disahkan berada di

`data_transformed/samsung_health_model_split.csv`; ringkasan pembentukannya di

`data_transformed/transformation_summary.json`. EDA dan catatan evaluasi privat

yang sudah ada disimpan lokal di `artifacts/modeling/` dan

`reports/model_evaluation.md` (keduanya dikecualikan dari Git). \*\*Tidak ada

file model (`.pkl`/`.joblib`) maupun hasil prediksi/MAE/RMSE/R² untuk eksperimen

ini.\*\* Project dilanjutkan melalui EDA deskriptif dan dashboard; dashboard

publik tetap menggunakan data demo sintetis.

## 10.1 Menggunakan Model pada Data

### Keputusan pelaksanaan

**Prediksi pada data testing tidak dapat dilaksanakan.** Hasil readiness terakhir masih `BLOCKED`: tidak ada fitur dan label yang disahkan untuk supervised training (0 sampel), definisi sesi target prospektif belum ditetapkan, dan waktu ketersediaan fitur serta beberapa batas zona waktu belum terverifikasi. Artefak `samsung_health_model_split.csv` yang membagi 592 tanggal train dan 148 tanggal test hanya split kalender persiapan; ini bukan split sampel berlabel yang sah. Menggunakannya untuk melatih atau mengevaluasi model akan memberi kesan validitas yang tidak didukung kontrak data.

Akibatnya tidak ada model terbaik, model fit, atau prediksi test yang dapat dilaporkan. Nilai aktual dan prediksi, metrik MAE/RMSE/R², serta residual tidak dihitung. Tidak dibuat berkas hasil prediksi. Data testing tidak digunakan untuk melatih ulang model. Status dan alasan ini sejalan dengan evaluasi di bagian 9.2 dan audit kesiapan pada [`transformation_summary.json`](../data_transformed/transformation_summary.json).

### Alternatif output: pola deskriptif

Sebagai output project yang dapat dipertanggungjawabkan, pola tidur deskriptif yang telah tersedia ditampilkan di bawah. Grafik ini bukan aktual-vs-prediksi, bukan evaluasi model, dan tidak menunjukkan hubungan sebab-akibat. Nilai target adalah durasi tidur tersimpan Samsung Health pada kandidat sesi yang belum disahkan untuk prediksi.

![Distribusi durasi tidur tersimpan pada data kandidat; analisis deskriptif, bukan prediksi model](assets/visualizations/distribusi-statistik.png)

![Urutan waktu catatan tidur kandidat; analisis deskriptif, bukan prediksi model](assets/visualizations/urutan-waktu.png)

Dashboard project menjadi alternatif penyajian pola dan eksplorasi. Mode dashboard publik menggunakan data demo sintetis, bukan ekspor Samsung Health pribadi; karena itu dashboard tersebut tidak diperlakukan sebagai hasil prediksi atau evaluasi pada data testing. Prediksi baru dapat dilakukan setelah kontrak target prospektif, cutoff, lineage fitur, dan split temporal berlabel disahkan, kemudian model dipilih hanya dari evaluasi yang valid.

## 10.2 Menilai Hasil Pemodelan

### Evaluasi akhir terhadap tujuan project

Tujuan bisnis project adalah membantu **satu pengguna** memahami pola aktivitas

fisik dan tidur yang tercatat, dengan memperhatikan mutu data, privasi, dan

batas interpretasi. Bukti yang dapat dipertanggungjawabkan pada snapshot ini

berasal dari audit kualitas dan EDA deskriptif. Regresi terawasi belum berhasil

dibangun karena gate kesiapan data menahan fitting; ini merupakan keputusan

metodologis berdasarkan validasi, bukan kegagalan algoritme yang sudah diuji.

Dataset kandidat mencakup 740 tanggal kalender dari 9 November 2024 sampai

18 November 2026. Durasi tidur tersimpan tersedia pada 419 tanggal dan kosong

pada 321 tanggal. Angka 419 adalah jumlah nilai kandidat, bukan jumlah sampel

yang telah disahkan untuk regresi. Hasil readiness aktual adalah `BLOCKED`

dengan **0 sampel supervised yang disetujui**. Target berupa sesi terpanjang

retrospektif menurut tanggal bangun, sementara definisi sesi prospektif dan

cutoff prediksi belum ditetapkan. Zona waktu/atribusi tanggal aktivitas,

batas hari, satuan menit aktif, dan waktu ketika fitur agregat tersedia juga

belum seluruhnya terverifikasi. Karena itu split kalender 592/148 yang tersimpan

tidak merupakan train/test berlabel yang valid.

### Perbandingan metrik dan kandidat model

| Ukuran/kandidat | Hasil aktual | Interpretasi |

| --- | --- | --- |

| MAE | Belum dihitung | Tidak ada prediksi test yang sah untuk mengukur galat absolut dalam menit. |

| RMSE | Belum dihitung | Tidak tersedia; galat besar tidak dapat dibandingkan. |

| R² | Belum dihitung | Tidak tersedia; kemampuan menjelaskan variasi pada periode baru tidak diketahui. |

| Linear Regression | Belum dilatih | Tidak ada dasar untuk menilai kecocokan linear, koefisien, atau performanya. |

| Random Forest Regressor | Belum dilatih | Tidak ada dasar untuk menilai pola nonlinier, feature importance, atau apakah model overfit. |

Dengan demikian, MAE, RMSE, dan R² kedua kandidat **tidak dapat dibandingkan**,

dan tidak ada model terbaik. Konfigurasi yang dijelaskan pada bagian 9.1–9.2

adalah rancangan, bukan hasil eksperimen. R² yang tidak tersedia juga tidak

boleh ditafsirkan sebagai nol. Evaluasi performa baru bermakna setelah kedua

model dan baseline sederhana diuji pada sampel uji temporal yang sama, dengan

fitur yang sah dan preprocessing yang dipelajari hanya dari data latih.

### Evaluasi EDA dan dashboard sebagai hasil project

EDA tetap menjawab sebagian tujuan deskriptif. Pada 419 tanggal dengan durasi

tersimpan, median durasi adalah 420 menit dan rentang yang tercatat 190–690

menit. Pada pasangan tanggal yang sama, korelasi Pearson durasi dengan langkah

adalah −0,131 dan dengan menit aktif −0,135, yaitu asosiasi linear lemah.

Untuk aktivitas hari sebelumnya terhadap durasi tanggal berikutnya,

korelasinya masing-masing 0,002 dan 0,007, hampir nol dalam ukuran linear.

Pasangan tanggal sama maupun lag kalender satu hari tidak menjamin bahwa

aktivitas mendahului tidur atau bahwa agregat sudah tersedia pada cutoff.

Temuan ini mendeskripsikan catatan yang ada; tidak menunjukkan bahwa aktivitas

fisik menyebabkan perubahan durasi tidur.

Dashboard menyajikan status kesiapan, metrik model sebagai “Belum tersedia”,

serta keterangan bahwa plot aktual-vs-prediksi, residual, dan feature

importance belum ada. Mode publik menggunakan data demo sintetis, sehingga

berguna untuk memperlihatkan alur dan fungsi eksplorasi tetapi bukan bukti

hasil analisis privat pengguna. Dashboard mendukung penyampaian tujuan bisnis

secara transparan, sedangkan bukti pola aktual tetap berasal dari EDA kandidat

yang terdokumentasi.

### Generalisasi temporal dan keterbatasan

Generalisasi ke waktu mendatang **belum dapat dievaluasi**. Meskipun rencana

split kronologis 80/20 pernah dihitung secara aritmetika sebagai 335/84 dari

419 label, rencana tersebut bersyarat pada lolosnya validasi target dan fitur;

ia bukan split eksperimen aktual. Tidak ada validasi expanding-window,

pengujian pada periode terakhir, atau residual menurut waktu. Bahkan setelah

gate diperbaiki, hanya satu pengguna yang diamati selama sekitar dua tahun,

label tidur hilang pada 321 tanggal, dan perubahan kebiasaan atau pencatatan

dapat membuat distribusi masa depan berbeda. Hasil kelak hanya dapat

menjelaskan kinerja temporal untuk pengguna dan periode tersebut, bukan

generalisasi ke orang lain.

Keterbatasan utama yang menentukan kesimpulan ini adalah:

1. **Definisi target dan urutan kejadian:** sesi terpanjang per tanggal bangun

   dipilih retrospektif; ia belum menjadi label “sesi berikutnya” pada cutoff

   yang ditetapkan.

2. **Ketersediaan serta lineage fitur:** agregat aktivitas tanggal yang sama

   mungkin mencakup waktu setelah tidur dimulai; batas hari, zona waktu, dan

   waktu finalisasi belum dibuktikan. Konversi `active_time_minutes` masih

   kandidat empiris.

3. **Kelengkapan dan ukuran efektif:** 321 dari 740 tanggal tidak memiliki

   durasi sumber. Sebanyak 419 nilai terisi tidak otomatis valid, independen,

   atau cukup untuk evaluasi temporal setelah penyaringan dan purge.

4. **Cakupan satu pengguna dan sumber:** pola tidak mewakili populasi. Ekspor

   mentah tidak tersedia untuk verifikasi independen pada audit terakhir;

   beberapa kesimpulan bergantung pada CSV kandidat dan inventaris lokal.

5. **Sifat observasional:** faktor lain, kepatuhan pemakaian perangkat, serta

   perubahan rutinitas tidak dikendalikan. Asosiasi EDA bukan bukti kausal atau

   rekomendasi medis.

### Kesimpulan dan rekomendasi pengembangan

Berdasarkan bukti aktual, project berhasil menghasilkan audit data, EDA

deskriptif terbatas, dan dashboard yang mengkomunikasikan status model dengan

jujur. Project **belum menghasilkan model prediksi tidur yang tervalidasi**;

tidak ada bukti untuk menyatakan Linear Regression atau Random Forest lebih

baik. Keterbatasan ini tidak menggugurkan tujuan utama yang bersifat

deskriptif, tetapi membatasi klaim teknis pada pola dalam catatan kandidat.

Pengembangan berikutnya sebaiknya memverifikasi ekspor dan semantik waktu dari

sumber, menetapkan unit observasi tidur prospektif serta cutoff prediksi,

membuktikan waktu ketersediaan tiap fitur, dan mengonfirmasi satuan/batas hari

aktivitas. Setelah itu, susun sampel berlabel tanpa kebocoran, gunakan baseline

naif bersama Linear Regression dan Random Forest, lakukan validasi

rolling-origin di periode train, lalu laporkan MAE, RMSE, dan R² pada satu test

kronologis yang sama beserta rentang tanggal dan jumlah sampel. Jika data

berlabel yang valid tetap tidak cukup atau kontrak waktu tidak dapat

dibuktikan, pertahankan EDA dan dashboard sebagai keluaran akhir serta jangan

membuat klaim prediktif atau kausal.

## 10.3 Audit Konsistensi Notebook dan Dokumentasi (2026-11-28)

### Cakupan dan keputusan audit

Audit membaca seluruh 13 cell `notebooks/samsung_health_modeling.ipynb`, termasuk kode dan output tersimpan, lalu mencocokkannya dengan dokumentasi dan `src/modeling/`. Dataset tidak diubah dan training tidak dijalankan. Notebook sudah menjalankan EDA dan pemeriksaan readiness, tetapi belum mengimplementasikan supervised regression sebagai eksperimen yang dilatih dan dievaluasi. Status kesiapan tetap **`BLOCKED` dengan 0 sampel training yang disetujui**. Kesimpulan ini sejalan dengan bagian 1.2, 2.1, 9.2, dan 10.2.

### Tahapan yang sesuai

- Notebook membaca dataset privat `data_processed/samsung_health_merged.csv` melalui `load_candidate`. Parsing tanggal `dd/mm/yyyy`, timestamp dengan offset `+07:00`, pemeriksaan skema/nilai, dan pengurutan tanggal dilakukan oleh modul readiness. Output tersimpan menunjukkan 740 baris dan 12 kolom, sesuai inventaris dataset dan uraian EDA proyek.

- Target bernama `sleep_duration_minutes`, numerik dalam menit, dan missing target tidak diisi. Output menunjukkan 419 nilai terisi dan 321 kosong; kolom waktu tidur dan turunannya masing-masing memiliki 91 missing. Aktivitas harian dan fitur kalender lengkap pada snapshot tersebut.

- EDA menyajikan statistik, pola menurut hari, flag outlier IQR, serta grafik distribusi, korelasi, aktivitas, pola hari, dan missing. Notebook benar menyatakan korelasi tanggal sama bersifat deskriptif; outlier tidak dihapus otomatis, nol langkah tidak dianggap bukti perangkat dipakai, dan target kosong tidak diimputasi.

- Diagnostik membedakan 419 pasangan retrospektif kandidat dari 0 sampel training yang disetujui. Aturan tanggal UTC sebelum tidur dijelaskan sebagai diagnostik, bukan bukti ketersediaan fitur pada waktu prediksi.

- Kode modeling hanya membangun pipeline `DummyRegressor`, `LinearRegression`, dan `RandomForestRegressor`. `require_ready` menolak training berdasarkan blocker. Tidak ada kode split, validasi temporal, tuning, prediksi, atau perhitungan MAE, RMSE, dan R² yang dijalankan; output tersimpan tidak memuat metrik evaluasi rekaan.

### Belum diimplementasikan dan belum aman dijalankan

Supervised regression prospektif belum diimplementasikan sebagai eksperimen: definisi sesi berikutnya dan cutoff prediksi belum ditetapkan, fitur final belum dibentuk, sampel berlabel yang disahkan belum disusun, dan split/validasi kronologis belum dijalankan. Split 80/20 dan purge di markdown adalah rancangan bersyarat. Training Linear Regression dan Random Forest belum aman atau diizinkan oleh kontrak proyek saat ini. Ini bukan kesalahan algoritme dan bukan dasar untuk mengubah `BLOCKED`.

Tanpa training dan prediksi pada test temporal yang sah, MAE, RMSE, dan R² belum dapat dilaporkan. Ketiadaan metrik tepat dan konsisten dengan dokumentasi.

### Kesalahan dan ketidaksesuaian

Inspeksi statis tidak menemukan pemanggilan training tersembunyi, imputasi target, split acak, atau penggunaan kolom target sebagai fitur. Tidak ditemukan kesalahan eksekusi yang dapat dipastikan. Notebook tidak dijalankan ulang; output tersimpan hanya membuktikan hasil eksekusi sebelumnya, bukan ketersediaan environment saat ini.

Markdown cell 1 menyebut split kronologis 80/20 sebagai langkah setelah data layak, sementara cell modeling dengan benar menyatakan evaluasi final belum diimplementasikan. Pertahankan sifat bersyarat itu agar rancangan tidak terbaca sebagai hasil aktual.

Notebook menyimpan output diagnostik yang memuat statistik privat, sementara instruksinya meminta salinan publik tanpa output dan kebijakan proyek menetapkan artefak kesehatan lokal. Output tidak dihapus dalam audit ini sesuai instruksi. Sebelum publikasi atau commit salinan publik, output privat perlu ditangani menurut kebijakan privasi proyek.

Path input notebook (`data_processed/samsung_health_merged.csv`) berbeda dari artefak target transformasi yang disebut dokumentasi (`data_transformed/samsung_health_eda.csv`). Modul readiness memang membaca merged CSV; dokumentasi juga menerangkan EDA pada merged CSV. Bukti yang diperiksa tidak cukup untuk menyatakan keduanya berbeda secara nilai, tetapi notebook belum mencatat hash/manifest lineage secara eksplisit. Penautan lineage akan mengurangi ambiguitas reproduksi.

### Rekomendasi berprioritas

1. **Privasi publikasi:** pastikan output notebook berisi statistik lokal tidak disertakan pada salinan publik/commit. Audit ini tidak menghapus atau mengubah output.

2. **Kontrak target dan waktu:** verifikasi timestamp sumber, tanggal bangun, zona waktu, unit/batas hari aktivitas, serta waktu ketersediaan agregat. Tetapkan unit sesi berikutnya dan cutoff prediksi sebelum mengubah readiness.

3. **Lineage dataset:** dokumentasikan relasi merged CSV dengan dataset transformed, versi/hash input, dan artefak yang menghasilkan ringkasan notebook tanpa membagikan data privat.

4. **Setelah blocker selesai:** bentuk fitur yang tersedia pada cutoff, singkirkan fitur sesi target yang membocorkan label, susun sampel berlabel, audit overlap, lalu tentukan split kronologis dan purge/embargo. Fit imputasi dan scaler hanya pada fold train.

5. **Evaluasi terakhir:** bandingkan baseline median, Linear Regression, dan Random Forest pada test temporal identik setelah validasi temporal di train. Laporkan MAE, RMSE, dan R² hanya dari prediksi yang benar-benar dihasilkan pada split sah.

**Kesimpulan audit:** notebook konsisten dengan dokumentasi bahwa proyek saat ini berada pada EDA dan readiness, bukan hasil supervised regression. Notebook belum siap dilanjutkan ke training; status tetap **`BLOCKED`** sampai kontrak target prospektif, lineage/ketersediaan fitur, satuan-waktu, dan kecukupan split temporal tervalidasi dengan bukti. Audit ini tidak mengklaim metrik model.

## Dataset Lineage and Source Consistency Audit

### Cakupan dan metode

Audit read-only ini memeriksa inventaris file aktual, membaca CSV kandidat untuk menghitung ulang skema, jumlah baris, cakupan tanggal, dan kelengkapan target, serta menelaah notebook, script pipeline, modul transformasi, ringkasan validasi, dan dokumentasi proyek. Tidak ada dataset yang diubah dan training model tidak dijalankan. Jumlah baris berarti record kalender pada dataset harian kandidat, bukan jumlah sesi tidur mentah.

### Inventaris dataset

| Lokasi/nama | Format dan ukuran aktual | Isi yang terverifikasi | Peran/provenance |

| --- | --- | --- | --- |

| `data/raw/` | Direktori tidak tersedia. | Tidak ada file sumber mentah di lokasi ini. | Tidak dapat diverifikasi langsung pada audit ini. |

| `samsunghealth_*` pada root | Tidak ditemukan direktori ekspor pada workspace. | File CSV/JSON ekspor tidak tersedia untuk pembacaan ulang. | Dokumentasi dan artefak audit terdahulu mengidentifikasi ekspor Samsung Health lokal sebagai sumber awal, namun klaim tingkat-record tidak dapat direproduksi dari file mentah di snapshot ini. |

| `data_processed/samsung_health_merged.csv` | CSV, 84.249 byte; 740 × 12. | Tanggal 09/11/2024–18/11/2026; target terisi 419, kosong 321. | Dataset gabungan harian kandidat yang digunakan notebook dan sumber script cleaning serta transformasi. |

| `data_processed/samsung_health_merged_pretty.xlsx` | XLSX, 72.678 byte. | File tersedia; isinya tidak digunakan notebook. | Salinan presentasi/format; kesamaan nilai dengan CSV belum dibandingkan. |

| `data_cleaned/samsung_health_cleaned.csv` | CSV, 85.303 byte; 740 × 12. | Skema sama dengan merged CSV; target 419/321. | Salinan hasil parse dan validasi cleaning. Bukti cleaning menyebut input `data_processed/samsung_health_merged.csv`; tidak ada baris dibuang, imputasi, filter outlier, perubahan satuan, atau pengisian target. Kesamaan seluruh nilai tidak dibuktikan dalam audit ini. |

| `data_transformed/samsung_health_eda.csv` | CSV, 163.669 byte; 740 × 22. | 12 kolom dasar dan 10 fitur turunan; target 419/321. | Representasi EDA yang dibuat `scripts/transform_samsung_health.py` dari merged CSV. |

| `data_transformed/samsung_health_model_split.csv` | CSV, 89.601 byte; 740 × 13. | 12 kolom kandidat dan flag split; target 419/321; 592 train dan 148 test kalender. | Salinan kronologis persiapan, tanpa preprocessing fitted dan bukan dataset training yang disetujui. |

| `data_transformed/transformation_summary.json` | JSON, 1.480 byte. | Mencatat sumber merged CSV, 740 baris, tanggal, keluaran dan status `BLOCKED`. | Metadata proses yang diperiksa; bukan bukti independen kesamaan isi file. |

| `data_audit/inventory.csv`, `task11a_verification.json`, `task13_validation.json`, `audit_report.md` | CSV/JSON/Markdown lokal tersedia. | Memuat inventaris dan bukti agregat terdahulu, termasuk hitungan ekspor dan validasi integrasi. | Artefak pendukung historis; ekspor sumber yang diperlukan untuk mereproduksi klaim tidak tersedia sekarang. |

| `artifacts/modeling/` | PNG, CSV, dan JSON tersedia. | Artefak diagnostik EDA/notebook, termasuk audit, pola harian, korelasi deskriptif dan gambar. | Keluaran privat; audit ini tidak meregenerasi atau membuktikan kesesuaian tiap angka artefak dengan snapshot input terkini. |

Direktori `data/` ada, tetapi hanya berisi subdirektori `skills/`; bukan direktori data mentah. `data_processed/` tersedia dengan ejaan tersebut. Direktori `data_processed` yang dibahas di sini bukan `data/processed/`.

### Sumber dan alur transformasi

Provenance yang didokumentasikan menyatakan CSV tidur dan aktivitas harian (`activity.day_summary`) berasal dari ekspor Samsung Health. Artefak integrasi dan script `scripts/build_merged_dataset.py` mencatat pemilihan kedua entitas, rekonsiliasi referensi JSON aktivitas, dan pembuatan satu baris per tanggal. Namun, script mengharapkan direktori ekspor lokal `samsunghealth_*` dan audit ini tidak menemukannya. Oleh sebab itu, asal historis tersebut didukung kode serta dokumentasi/artefak terdahulu, tetapi isi CSV mentah dan hubungan record-per-record tidak dapat diverifikasi ulang.

Urutan yang ditunjukkan kode adalah:

1. Ekspor Samsung Health (sumber historis yang dirujuk) dibaca oleh parser dalam `src/samsung_health/sleep.py` dan script integrasi.

2. `src/samsung_health/merged.py` memvalidasi field sesi tidur, membuang sesi overlap ke karantina, mengatribusikan sesi ke tanggal bangun Asia/Jakarta, lalu memilih interval terpanjang per tanggal (seri memakai awal UTC paling awal). Durasi tersimpan dipertahankan sebagai `sleep_duration_minutes`; `sleep_interval_minutes` dihitung terpisah dari selisih waktu. Aktivitas berasal dari ringkasan harian kanonik; `active_time` dibagi 60.000 sebagai konversi menit empiris. Outer join membentuk kalender kontinu; missing dipertahankan.

3. `scripts/build_merged_dataset.py` menulis `data_processed/samsung_health_merged.csv` dan bukti agregat di `data_audit/task13_validation.json`. Script meminta ekspor sumber tepat satu dan gagal jika tidak tersedia; audit ini tidak menjalankannya.

4. `scripts/clean_validated_dataset.py` membaca merged CSV, memvalidasi tanggal, timestamp, numerik, rentang domain dan interval, lalu menulis salinan `data_cleaned/samsung_health_cleaned.csv`. Catatan validasi menyatakan tidak ada perubahan record atau nilai selain parsing/serialisasi eksplisit.

5. `scripts/transform_samsung_health.py` membaca merged CSV melalui `load_candidate`, mempertahankan missing, menambahkan fitur kalender, `log1p(step_count)` dan pasangan sinus/kosinus jam, kemudian menulis CSV EDA serta salinan berflag split 80/20. Ringkasan menyatakan readiness `BLOCKED`; scaler/imputer tidak di-fit dan training tidak dilakukan.

Nama berkas sendiri tidak dijadikan bukti transformasi. Hubungan di atas ditetapkan melalui kode sumber dan ringkasan proses yang tersedia. Skrip transformasi dapat direproduksi secara kode dari merged CSV jika dependensi dan input yang sama tersedia. Pembuatan ulang merged CSV dari ekspor mentah belum dapat direproduksi di workspace ini karena inputnya tidak tersedia. Pipeline tidak mencatat hash input ke ringkasan transformasi, sehingga identitas versi masing-masing file tidak terikat secara kriptografis.

### Dataset yang digunakan notebook dan konsistensi

Notebook `notebooks/samsung_health_modeling.ipynb` menetapkan sumber `PROJECT_ROOT / data_processed/samsung_health_merged.csv` dan memuatnya melalui `src/modeling/readiness.py::load_candidate`. Sel EDA memakai sumber yang sama untuk diagnostik dan menulis artefak di `artifacts/modeling/`. Jadi dataset yang benar-benar ditunjuk notebook adalah merged CSV, bukan `data_transformed/samsung_health_eda.csv`, split CSV, atau cleaned CSV. Path diturunkan dari root proyek (atau mount Drive Colab tetap `/content/drive/MyDrive/uas-tasya-ds`); bukan path absolut mesin lokal biasa, tetapi path mount Colab dan kebutuhan struktur repo merupakan dependensi lingkungan.

Pada file yang dibaca ulang, merged, cleaned, EDA, dan split memiliki 740 baris serta 419 target terisi dan 321 kosong. Dataset harian dasar memiliki 12 kolom; EDA mempunyai 22 kolom, dan split mempunyai 13. Rentang kalender sama pada keempatnya, meski EDA dan split menulis tanggal ISO sementara dua CSV dasar menulis `dd/mm/yyyy`. Loader notebook mensyaratkan format tanggal `dd/mm/yyyy` untuk merged CSV. Transformation EDA membangun tanggal ISO dari tanggal yang telah diurai. Hitungan dan skema ini cocok dengan dokumentasi untuk merged CSV, namun jumlah sama tidak membuktikan setiap nilai antarfile identik. Perbedaan byte/ukuran juga dapat timbul dari serialisasi atau kolom tambahan; perbandingan nilai penuh, hash, dan rekonsiliasi record lintas seluruh empat CSV tidak dilakukan.

Target `sleep_duration_minutes` pada snapshot kandidat tercatat dalam menit, bersumber menurut dokumentasi dari `sleep_duration` tersimpan pada sesi tidur terpilih. CSV mentah tidak tersedia untuk memastikan kembali satuan atau nilai sumber per sesi. Tidak ada target yang diimputasi: 419 terisi, 321 kosong dari 740 baris. Angka ini cocok dengan audit sebelumnya, tetapi berlaku khusus untuk snapshot kandidat lokal yang diperiksa. Statusnya bukan 419 sampel training yang disahkan; readiness supervised regression tetap **`BLOCKED`** dengan 0 sampel yang disetujui.

Dokumentasi sebelumnya pada 10.3 mengidentifikasi perbedaan antara sumber notebook (merged CSV) dan artefak transformasi EDA, serta ketiadaan manifest hash. Audit ini memastikan bahwa perbedaan itu adalah perbedaan peran/alur: notebook memang membaca merged CSV, sedangkan EDA transformed adalah cabang keluaran script transformasi. Belum ada bukti yang menunjukkan kedua dataset berbeda secara nilai pada kolom bersama; juga belum dilakukan uji kesamaan penuh. Jadi tidak boleh menyamakan keduanya hanya berdasarkan nama kolom atau jumlah target.

### Keterbatasan dan rekomendasi

- Ekspor Samsung Health asli tidak ada pada workspace yang diperiksa; jumlah, skema dan provenance sumber mentah tidak dapat diperiksa langsung. Inventaris privat terdahulu hanya menjadi bukti agregat historis.

- Audit ini membaca ulang CSV turunan untuk inventaris dan target, tetapi tidak menghitung hash file, membandingkan semua nilai antarturunan, menjalankan notebook, atau menjalankan pipeline. Snapshot keluaran mungkin tidak persis sejalan dengan eksekusi yang menghasilkan artefak EDA lama.

- Sumber menyebut target dalam menit dan aturan konversi aktivitas, namun semantik timestamp UTC, batas hari aktivitas, dan konfirmasi satuan aktif tetap terbatas sebagaimana blocker dokumentasi. Record kalender bukan sesi tidur independen.

Rekomendasi: simpan manifest privat lokal untuk setiap build yang mencatat path relatif, ukuran, SHA-256 input, versi kode/dependensi, skema, jumlah baris, rentang tanggal, jumlah target missing/terisi, dan hash keluaran; jangan memublikasikan hash atau metadata yang dapat mengidentifikasi data kesehatan tanpa peninjauan privasi. Tautkan setiap notebook dan artefak ke manifest serta nama dataset kanonik. Saat ekspor sumber tersedia dan build diizinkan, lakukan reproduksi terkontrol dan rekonsiliasi nilai record sumber-ke-gabungan, lalu bandingkan kolom bersama antara merged, cleaned, dan transformed. Pertahankan format tanggal eksplisit dan missing sebagai missing. Selesaikan verifikasi semantik target, zona waktu, batas hari, serta fitur sebelum readiness diubah.

**Status audit lineage: `PARTIAL`.** Struktur dan jalur file turunan dapat ditelusuri melalui kode dan bukti yang tersedia, tetapi asal mentah tidak dapat diverifikasi ulang dan kesetaraan nilai antarturunan belum dibuktikan. Status supervised regression tetap **`BLOCKED`** sampai seluruh persyaratan readiness terpenuhi; audit ini tidak memberi izin training.

## Feature Availability and Data Leakage Audit

### Lingkup dan metode

Audit ini menggunakan dataset kanonik `data_processed/samsung_health_merged.csv` yang ditunjuk notebook `notebooks/samsung_health_modeling.ipynb`. Dataset, notebook, dan pipeline tidak diubah; training dan imputasi tidak dilakukan. Skema, dtype teramati, missing, rentang, dan korelasi dihitung dari CSV saat audit. Asal historis kolom ditelusuri melalui `src/samsung_health/merged.py`, `src/modeling/readiness.py`, `scripts/build_merged_dataset.py`, `scripts/clean_validated_dataset.py`, dan `scripts/transform_samsung_health.py`, serta dokumentasi integrasi/EDA dan audit terdahulu. Direktori ekspor mentah tidak tersedia pada snapshot ini, sehingga provenance sumber dicatat sesuai kode/dokumentasi tetapi tidak direkonsiliasi ulang terhadap ekspor mentah.

Skenario temporal yang dipakai untuk klasifikasi adalah **estimasi durasi sesi tidur berikutnya pada cutoff sebelum sesi tidur berikutnya dimulai**. Ini konsisten dengan tujuan di notebook/dokumentasi, namun cutoff operasional dan unit observasi belum disahkan. Ketersediaan kolom pada CSV tidak dianggap bukti bahwa informasi tersebut tersedia di cutoff.

### Inventaris dataset dan fitur

Dataset berisi **740 baris ? 12 kolom**; `date` unik 740, target terisi 419 dan missing 321. Di tabel, missing dihitung langsung dari CSV. Rentang tanggal string `date` mengikuti format dd/mm/yyyy; timestamp lokal menggunakan ISO 8601 dengan offset +07:00. Rentang numerik untuk kolom berkardinalitas rendah/rentang kategori menunjukkan nilai minimum?maksimum yang teramati.

| Kolom | Definisi, sumber, dan satuan | Tipe teramati | Missing | Rentang teramati |

| --- | --- | --- | ---: | --- |

| `date` | Label tanggal kalender kandidat/tanggal bangun tidur; dibuat dari gabungan kalender dan tanggal tidur/aktivitas. Satuan: tanggal (dd/mm/yyyy). | string | 0 | 09/11/2024?18/11/2026 (tanggal kalender) |

| `sleep_duration_minutes` | `sleep_duration` sesi terpilih; menit kandidat berdasarkan kecocokan empiris, bukan ukuran fisiologis tervalidasi. | float64 | 321 | 190?690 menit |

| `sleep_interval_minutes` | Turunan `(end_time-start_time)` dalam menit; interval tercatat, bukan durasi fisiologis. | float64 | 91 | 190?690 menit |

| `sleep_start_local` | `start_time` sesi terpilih, dikonversi ke ISO +07:00/Asia Jakarta dari asumsi timestamp sumber UTC. | string | 91 | 2025-02-02T02:50:00+07:00?2026-11-17T23:30:00+07:00 |

| `sleep_end_local` | `end_time` sesi terpilih, dikonversi ke ISO +07:00/Asia Jakarta dari asumsi timestamp sumber UTC. | string | 91 | 2025-02-02T07:00:00+07:00?2026-11-18T06:20:00+07:00 |

| `bedtime_hour` | Jam desimal lokal dari `sleep_start_local`, dalam jam [0,24). | float64 | 91 | 0?23.8333 jam |

| `wake_hour` | Jam desimal lokal dari `sleep_end_local`, dalam jam [0,24). | float64 | 91 | 0.3333?13 jam |

| `step_count` | Ringkasan `activity.day_summary.step_count` pada label hari sumber; langkah. Batas hari belum terverifikasi. | int64 | 0 | 0?9,887 langkah |

| `active_time_minutes` | `activity.day_summary.active_time / 60000`; menit kandidat berdasarkan rekonsiliasi empiris. Batas hari dan availability belum dikonfirmasi. | float64 | 0 | 0?100.4613 menit |

| `secondary_sleep_session_count` | Jumlah sesi tambahan pada tanggal bangun selain sesi terpanjang terpilih; hitungan, tidak menyebut nap dan dihitung retrospektif. | float64 | 91 | 0?1 sesi |

| `day_of_week` | Hari dalam minggu dari `date`, Senin=0?Minggu=6; indeks kalender. | int64 | 0 | 0?6 |

| `is_weekend` | Flag kalender Sabtu/Minggu=1, selainnya 0, turunan `date`. | int64 | 0 | 0?1 |

Baris missing pada target, interval, timestamp, jam tidur/bangun, dan hitungan sesi sekunder adalah 321, 91, 91, 91, 91, dan 91. Lima kolom lainnya tidak memiliki missing pada snapshot. Missing tidak diimputasi. Kolom turunan tanggal tidur mewarisi ketersediaan sesi tidur dan bukan kandidat prediktor prospektif hanya karena tercatat. Sumber aktivitas historis adalah ringkasan harian `activity.day_summary`; sumber ekspor mentah tidak tersedia untuk pemeriksaan ulang.

### Ketersediaan temporal dan leakage

| Kolom | Ketersediaan terhadap cutoff sebelum sesi berikutnya | Temuan bukti |

| --- | --- | --- |

| `date` | CONDITIONAL / sebelum (secara kalender) | Kalender diketahui, tetapi definisi apakah tanggal prediksi merupakan tanggal sesi berikutnya atau tanggal bangun belum ditetapkan. |

| `sleep_duration_minutes` | Hanya setelah target period | Label durasi sesi yang sedang/akan diprediksi; nilai sesi terpilih bersifat retrospektif. Target, bukan prediktor. |

| `sleep_interval_minutes` | Hanya setelah target period | Dihitung langsung dari waktu mulai dan akhir sesi target; korelasi target hampir tepat 1. |

| `sleep_start_local` | Selama/ setelah target period | Waktu mulai sesi target tidak diketahui pada cutoff sebelum sesi dimulai. |

| `sleep_end_local` | Hanya setelah target period | Waktu akhir sesi target; endpoint sesi dipakai memilih tanggal dan menghitung interval. |

| `bedtime_hour` | Selama target period | Turunan jam dari awal sesi target; tidak tersedia pada cutoff sebelum sesi. |

| `wake_hour` | Hanya setelah target period | Turunan jam dari akhir sesi target. |

| `step_count` | Availability unknown | Agregat harian mencakup hari sumber yang batas waktunya belum dikonfirmasi. Tidak ada bukti kapan nilai/finalisasi agregat tersedia. |

| `active_time_minutes` | Availability unknown | Agregat dan satuan menit empiris; batas hari, waktu finalisasi, serta ketersediaan pada cutoff belum dibuktikan. |

| `secondary_sleep_session_count` | Hanya setelah target period | Dihitung setelah semua sesi pada tanggal bangun tersedia dan sesi terpilih diketahui; agregasi retrospektif terkait periode target. |

| `day_of_week` | CONDITIONAL / sebelum (secara kalender) | Turunan deterministik dari `date`; pemakaiannya bergantung pada definisi tanggal target/cutoff yang belum ditetapkan. |

| `is_weekend` | CONDITIONAL / sebelum (secara kalender) | Turunan deterministik dari kalender; pemakaiannya bergantung pada definisi tanggal target/cutoff yang belum ditetapkan. |

`previous_sleep_duration` atau fitur riwayat sesi yang telah selesai dapat dirancang sebagai kandidat baru, tetapi kolom tersebut tidak ada dalam kanonik 12 kolom ini; jangan menganggapnya tersedia. Transformasi EDA menambahkan fitur kalender, log langkah, dan pasangan sinus/kosinus jam tidur/bangun. Fitur jam tetap mewarisi waktu sesi target; fitur log langkah mewarisi availability agregat aktivitas. Tidak ada indikasi bahwa preprocessing pada script membocorkan statistik target melalui imputasi/normalisasi: tidak ada transformasi fitted atau imputasi. Namun, konstruksi dataset harian memilih sesi terpanjang berdasarkan interval akhir sesi secara retrospektif, sehingga label dan struktur pemilihan observasi tetap harus ditangani sebelum supervised learning.

### Analisis korelasi deskriptif

Pearson dihitung pairwise-complete pada dataset tanggal yang sama, tanpa klaim prediksi atau sebab-akibat. Dengan 419 pasangan target non-missing: `sleep_interval_minutes` r=0.999999986 (n=419); `bedtime_hour` r=0.484871; `wake_hour` r=0.282459; `step_count` r=?0.130911; `active_time_minutes` r=?0.135410; `secondary_sleep_session_count` r=?0.052614; `day_of_week` r=0.180235; `is_weekend` r=0.131751. `date` berupa string sehingga korelasi numerik tidak dihitung. Korelasi interval yang nyaris sempurna konsisten dengan hubungan matematis dalam konstruksi data dan merupakan sinyal leakage, bukan temuan kausal. Korelasi fitur aktivitas yang rendah tidak membuktikan availability temporal atau keamanan. Tiga record target tidak sama persis dengan interval karena pembulatan timestamp; aturan pembentukan tetap menunjukkan interval memakai endpoint target.

### Klasifikasi kelayakan fitur

Klasifikasi ini khusus untuk cutoff yang dinyatakan di atas. `ELIGIBLE` berarti tersedia sebelum cutoff dengan bukti yang cukup; belum ada kolom kanonik yang memenuhi standar tersebut.

| Kolom | Klasifikasi | Alasan |

| --- | --- | --- |

| `date` | CONDITIONAL | Dapat diketahui dari kalender, namun makna tanggal untuk sesi berikutnya belum ditetapkan. |

| `sleep_duration_minutes` | INELIGIBLE | Target/label; baru diketahui setelah sesi selesai. |

| `sleep_interval_minutes` | INELIGIBLE | Turunan langsung endpoint sesi target dan hubungan matematis langsung dengan label. |

| `sleep_start_local` | INELIGIBLE | Waktu mulai sesi target tidak tersedia sebelum sesi dimulai. |

| `sleep_end_local` | INELIGIBLE | Endpoint akhir target; pasca-periode. |

| `bedtime_hour` | INELIGIBLE | Turunan waktu mulai sesi target; tidak tersedia pada cutoff. |

| `wake_hour` | INELIGIBLE | Turunan waktu akhir sesi target; pasca-periode. |

| `step_count` | UNKNOWN | Sumber dikenal melalui pipeline, tetapi batas hari dan waktu ketersediaan agregat tidak terbukti. |

| `active_time_minutes` | UNKNOWN | Batas hari dan waktu ketersediaan/finalisasi agregat tidak terbukti; satuan empiris. |

| `secondary_sleep_session_count` | INELIGIBLE | Agregat retrospektif sesi pada tanggal bangun, mencakup informasi sesudah target. |

| `day_of_week` | CONDITIONAL | Secara kalender dapat diketahui; perlu mengunci tanggal sesi prediksi dan cutoff. |

| `is_weekend` | CONDITIONAL | Secara kalender dapat diketahui; perlu mengunci tanggal sesi prediksi dan cutoff. |

Ringkasan: **ELIGIBLE 0, CONDITIONAL 3, INELIGIBLE 6, UNKNOWN 2** (total 11 kandidat prediktor setelah `date` diperlakukan sebagai indeks waktu, tidak sebagai fitur model). Bila `date` dihitung sebagai kandidat kolom non-target, total kolom non-target 11 dengan hitungan yang sama. Tidak ada kelas yang dipromosikan menjadi aman berdasarkan korelasi.

### Keterbatasan dan rekomendasi

Ekspor mentah tidak tersedia di workspace sehingga sumber dan nilai per-record tidak diverifikasi ulang. Semantik unit durasi tidur dan menit aktivitas bersifat empiris; batas hari aktivitas, finalisasi agregat, serta timestamp aktual aplikasi belum dibuktikan. CSV merupakan kalender kandidat dengan missing target dan pemilihan sesi terpanjang retrospektif; satu baris per tanggal bukan otomatis satu contoh prediksi prospektif. Audit ini tidak dapat membuktikan bahwa fitur aktivitas tersedia pada cutoff tertentu. Korelasi dihitung dari nilai tanggal sama dan tidak mengatasi bias seleksi, ketergantungan temporal, missingness, atau confounding.

Tahap berikutnya: konfirmasi sumber/unit timestamp dan kontrak target sesi berikutnya; tetapkan cutoff prediksi dan tanggal aktivitas yang telah tertutup sebelum cutoff; buktikan kapan agregat langkah/aktivitas difinalisasi; rancang fitur riwayat hanya dari sesi sebelumnya; lalu bangun ulang sampel prospektif dan audit lineage/leakage pada tingkat record. Setelah itu lakukan readiness audit terpisah dan tinjau blocker serta kecukupan sampel temporal. Status supervised regression tetap **`BLOCKED`**, dengan **0 sampel training disetujui**. Audit fitur ini tidak membuka blocker dan tidak memberi izin training.

## Prospective Prediction Cutoff and Activity Feature Availability Audit

### Cakupan dan bukti yang diperiksa

Audit ini membaca `data_processed/samsung_health_merged.csv` sebagai dataset kanonik, memeriksa `notebooks/samsung_health_modeling.ipynb` (sumber yang ditunjuk notebook), serta menelusuri `src/samsung_health/merged.py`, `src/modeling/readiness.py`, `scripts/build_merged_dataset.py`, `scripts/clean_validated_dataset.py`, dan `scripts/transform_samsung_health.py`. Dokumentasi dan bukti terdahulu yang ditinjau mencakup bagian **Dataset Lineage and Source Consistency Audit**, **Feature Availability and Data Leakage Audit**, `reports/audit_verifikasi_notebook_dataset_2026-11-28.md`, `reports/audit_notebook_dataset.md`, `reports/dataset_integration_report.md`, `data_audit/audit_report.md`, `data_audit/task13_validation.json`, dan `data_audit/inventory.csv`. Ekspor mentah yang dirujuk pipeline tidak ada di workspace, sehingga pemeriksaan tingkat record sumber tidak dapat diulang. Notebook, dataset, dan pipeline tidak diubah; tidak ada imputasi atau training.

### Skenario prediksi dan cutoff

Skenario yang paling relevan untuk pertanyaan ini adalah estimasi `sleep_duration_minutes` pada sesi tidur yang akan datang, sebelum sesi tersebut dimulai, menggunakan aktivitas yang benar-benar telah selesai dan tersedia pada saat prediksi. Skenario ini realistis secara operasional, tetapi dataset tidak mencatat waktu permintaan prediksi atau log kapan ringkasan aktivitas difinalisasi. Prediksi pada waktu tetap sebelum tidur juga tidak dapat ditetapkan: tidak ada timestamp prediksi eksternal atau aturan waktu tidur yang diketahui sebelumnya. Prediksi dari total aktivitas pada tanggal kalender yang sama tidak sahih secara otomatis karena agregat bisa mencakup waktu setelah cutoff atau setelah sesi tidur.

| Elemen temporal | Hasil audit |

| --- | --- |

| Prediction timestamp | Tidak tercatat. Konsep yang diuji adalah waktu sebelum sesi target dimulai; waktu/jam operasional belum terverifikasi. |

| Prediction cutoff | Belum dapat ditetapkan secara terverifikasi. Timestamp mulai tidur di CSV adalah atribut sesi yang sudah diamati, bukan rekaman saat prediksi dibuat. |

| Target sleep session | CSV memuat sesi terpanjang per tanggal bangun lokal setelah sesi tersedia. Pemilihan ini retrospektif dan tidak menentukan sesi target prospektif sebelum hasil diketahui. |

| Activity observation window | Kandidat diagnostik historis dari helper pipeline: label hari `D = tanggal UTC mulai tidur ? 1 hari`, dengan tutup kandidat `D+1 00:00 UTC`. Ini aturan pemeriksaan konservatif, bukan batas hari sumber yang telah dikonfirmasi dan bukan definisi final fitur. |

| Batas akhir pengumpulan fitur | Harus tidak melewati cutoff prediksi; timestamp finalisasi ringkasan tidak tersedia. Maka batas aktual belum terverifikasi. |

Pola aktivitas yang direncanakan secara konsep adalah periode yang selesai sebelum cutoff. Namun, tanpa makna `day_time`, zona waktu, timestamp observasi, dan waktu finalisasi yang terbukti, periode aktivitas yang cocok tidak dapat dinyatakan telah tersedia sebelum sesi target. Karena itu tidak ada pasangan yang lolos verifikasi temporal penuh.

### Batas hari aktivitas

Pipeline menjaga `activity.day_summary.day_time` sebagai label hari, memvalidasi label tengah malam dan keunikan tanggal, lalu menggabungkannya dengan tanggal bangun lokal tidur melalui outer join satu-ke-satu. Kode tidak membuktikan bahwa nilai merupakan agregat kalender lokal 00.00?23.59, jendela rolling 24 jam, atau jendela yang berakhir pada waktu tertentu. Artefak historis melaporkan bin waktu aktivitas `mTimeUnit=600000` dan rekonsiliasi jumlah terhadap ringkasan; hal itu mendukung konsistensi internal, bukan batas hari atau ketersediaan saat aplikasi digunakan. Jadi batas hari aktivitas: **UNKNOWN**. Tanggal CSV bukan bukti bahwa aktivitas terjadi sebelum tidur.

### Ketersediaan kandidat aktivitas

| Fitur | Sumber dan definisi operasional di pipeline | Satuan | Timestamp/waktu agregasi/finalisasi | Missing pada CSV | Status terhadap cutoff |

| --- | --- | --- | --- | ---: | --- |

| `step_count` | `activity.day_summary.step_count`, ringkasan pada label `day_time`; ekspor mentah tidak tersedia untuk rekonsiliasi ulang. | Langkah | Timestamp observasi intra-hari, batas agregasi, dan saat nilai final tersedia tidak tercatat/terbukti. | 0/740 | **UNKNOWN**; berpotensi tersedia bila periode ditutup sebelum cutoff, tetapi syarat itu belum diverifikasi. |

| `active_time_minutes` | `activity.day_summary.active_time / 60000`; konversi empiris yang ditunjang rekonsiliasi bin historis, bukan konfirmasi semantik satuan. | Menit kandidat | Timestamp observasi, batas agregasi, dan waktu finalisasi tidak terbukti. | 0/740 | **UNKNOWN**; ketersediaan sebelum cutoff belum dibuktikan dan penggunaan dapat memasukkan waktu setelah cutoff. |

Kedua kolom lengkap pada 740 baris CSV. Kelengkapan snapshot tidak menunjukkan kapan nilai tersedia. Catatan inventaris terdahulu menyebut 740 ringkasan `activity.day_summary`; klaim itu tidak dapat dicek ulang terhadap ekspor sumber yang hilang. Nilai nol juga tidak membuktikan perangkat dipakai atau tidak dipakai sepanjang hari.

### Alignment target dan hitungan pasangan

CSV berisi 740 baris kalender dengan tanggal unik, 649 baris bertimestamp sesi tidur, 419 target `sleep_duration_minutes` terisi dan 321 kosong. Terdapat 3 target terisi tanpa timestamp mulai/akhir yang dapat mengidentifikasi sesi pada CSV. Fitur aktivitas masing-masing lengkap pada seluruh 740 baris. Berdasarkan aturan kandidat `tanggal UTC mulai ? 1 hari` yang telah ada di helper `retrospective_pairs`, semua 419 target berlabel memiliki label aktivitas tanggal sebelumnya di kalender CSV dan kedua nilai aktivitas tercatat. Ini hanya **419 kandidat pasangan label tanggal**, bukan pasangan sumber-terverifikasi: join tidak membawa ID sesi/rekaman aktivitas mentah dan tidak menyelesaikan batas hari maupun finalisasi.

| Ukuran | Jumlah | Makna |

| --- | ---: | --- |

| Total record kalender CSV | 740 | Baris tanggal unik, bukan 740 sesi tidur. |

| Target tersedia | 419 | Nilai durasi tersimpan nonmissing; bukan jumlah sampel training disetujui. |

| Kandidat pasangan target dengan label aktivitas `UTC start date ? 1` | 419 | Aturan tanggal diagnostik menghasilkan label aktivitas yang ada untuk setiap target terisi. |

| Pasangan lolos verifikasi temporal penuh | **0** | Tidak ada cutoff, batas hari, waktu finalisasi, atau pasangan sumber pada tingkat record yang terverifikasi. |

| Kandidat belum dapat diverifikasi | 419 | Label aktivitas tersedia, tetapi jendela/ketersediaan prospektif tidak terbukti. |

| Pasangan memenuhi syarat dan terbukti tidak valid | 0 teridentifikasi | Bukti tidak cukup untuk menyebut kandidat gagal secara definitif; statusnya belum terverifikasi. |

Sesi tidur malam melintasi pergantian tanggal lokal pada 411 dari 649 interval bertimestamp. Kolom `date` dibuat dari tanggal bangun lokal; karenanya label tanggal yang sama tidak mengidentifikasi aktivitas pra-tidur. Secara kode, sesi overlap dikarantina, sesi tersisa dipilih satu per tanggal bangun berdasarkan interval terpanjang, dan join harian mensyaratkan label unik. Namun, tanpa ekspor mentah, pasangan sumber-per-sumber dan potensi duplikasi sebelum proses tersebut tidak dapat diaudit ulang. Aturan `UTC start date ? 1` menghindari asumsi tanggal bangun?1, tetapi belum menjadi aturan pairing model yang disahkan.

### Leakage temporal dan keputusan

Aktivitas pada tanggal kalender yang sama dengan sesi target berisiko mengandung pengukuran setelah cutoff, saat sesi berlangsung, atau setelah sesi selesai. `step_count` maupun `active_time_minutes` tidak terbukti aman; korelasi tidak memberikan bukti availability. Selain itu, pemilihan sesi terpanjang per tanggal bangun menggunakan hasil interval yang baru diketahui setelah sesi. Gunakan informasi sesi tidur target (durasi, interval, mulai/akhir, jam tidur/bangun, dan hitungan sesi tambahan retrospektif) hanya sebagai label/diagnostik, bukan prediktor pra-sesi.

**Klasifikasi fitur:** `step_count` = **UNKNOWN**; `active_time_minutes` = **UNKNOWN**. Keduanya belum `VERIFIED_AVAILABLE`; tidak cukup bukti untuk menyatakan `CONDITIONAL` secara operasional. Cutoff dan timestamp prediksi: **belum terverifikasi**. Definisi periode aktivitas: label harian sumber dengan batas observasi/finalisasi **UNKNOWN**. Status audit: **`BLOCKED` untuk klaim kelayakan prospektif**, dengan temuan deskriptif dan hitungan kandidat di atas. Ini tidak mengubah status supervised regression: tetap **`BLOCKED`**, dan jumlah sampel training disetujui tetap **0**.

### Keterbatasan dan rekomendasi berikutnya

Audit dibatasi pada CSV turunan dan bukti kode/dokumentasi yang tersedia. Ekspor mentah, waktu event aplikasi, catatan sinkronisasi/finalisasi, kontrak zona waktu `day_time`, waktu permintaan prediksi, serta aturan pemilihan target prospektif tidak tersedia. Audit tidak dapat memastikan penggunaan perangkat, aktivitas setelah tengah malam, atau keterlambatan sinkronisasi. Jumlah kandidat tidak boleh dibaca sebagai jumlah observasi prospektif.

Tahap berikutnya adalah memperoleh dokumentasi/ekspor yang menetapkan semantik timestamp dan batas ringkasan aktivitas, serta bukti kapan agregat tersedia; menetapkan aturan sesi target yang dapat ditentukan sebelum hasil tidur terjadi; dan menyepakati cutoff prediksi operasional. Setelah sumber tersebut tersedia, lakukan pairing berbasis timestamp/ID dan audit tingkat record, hitung ulang pasangan yang benar-benar tersedia pada cutoff, lalu jalankan readiness audit terpisah. Jangan membuka readiness gate atau melatih model sebelum seluruh persyaratan dipenuhi.

## Data Feasibility and Modeling Strategy Decision

### Tujuan dan cakupan keputusan

Bagian ini menilai apakah snapshot Samsung Health mendukung supervised regression untuk memprediksi `sleep_duration_minutes`, atau apakah unsupervised clustering mempunyai tujuan analisis yang sesuai. Keputusan menggunakan hasil audit **Target Variable Validation**, **Dataset Lineage and Source Consistency Audit**, **Feature Availability and Data Leakage Audit**, **Prospective Prediction Cutoff and Activity Feature Availability Audit**, serta **Source-Level Activity Aggregation and Sleep Session Pairing Audit**. Tidak ada training, imputasi, perubahan dataset, atau perubahan notebook.

### Pemeriksaan perubahan artefak sejak audit

Dataset kanonik adalah `data_processed/samsung_health_merged.csv` (740 baris, 12 kolom; 9 November 2024–18 November 2026). `data_transformed/transformation_summary.json` menyebut 740 baris sumber/EDA, split kalender kronologis 592/148, status `BLOCKED`, dan tanpa fitting preprocessing atau model. `src/modeling/readiness.py` tetap mengembalikan nol sampel training efektif dan menolak training karena blocker provenance. Waktu modifikasi dataset adalah 18 November 2026; keluaran transformasi/verifikasi dan dokumentasi bertanggal 28 November 2026. Artefak audit sumber terdahulu bertanggal 18 November, sedangkan laporan verifikasi notebook/dataset bertanggal 28 November.

Pemeriksaan status perubahan Git tidak tersedia karena Git menolak repo akibat perbedaan kepemilikan direktori (`dubious ownership`); bagian ini tidak mengklaim diff Git. Waktu file dan isi artefak menunjukkan keluaran transformasi/verifikasi lebih baru daripada CSV kanonik, tetapi tidak cukup untuk membuktikan apakah byte dataset berubah setelah audit sumber. Tidak tersedia checksum historis yang dapat dibandingkan. Ekspor Samsung Health mentah juga tidak tersedia untuk mengulang lineage. Dengan demikian, perubahan byte dataset sejak audit **tidak dapat diverifikasi secara independen**.

### Fakta dan kecukupan sampel regresi

- Terdapat 740 baris tanggal kalender unik, 649 tanggal dengan sesi tidur terpilih, 419 target `sleep_duration_minutes` non-missing, dan 321 target missing. Missing tidak diimputasi.
- Tiga dari 419 target non-missing tidak memiliki timestamp mulai/akhir untuk mengidentifikasi sesi. Paling banyak 416 target memiliki timestamp sesi lengkap pada CSV; itu pun belum berarti sampel prospektif yang sah.
- `step_count` dan `active_time_minutes` tersedia pada 740/740 baris, tetapi batas hari agregasi, zona waktu label, waktu finalisasi dan sinkronisasi tidak terverifikasi. Satuan menit aktif masih empiris.
- Skenario konseptual adalah memperkirakan durasi sesi tidur berikutnya sebelum sesi dimulai. Waktu prediksi operasional dan definisi target yang dapat ditetapkan sebelum hasil diketahui belum ada. CSV memilih sesi terpanjang per tanggal bangun secara retrospektif.
- Audit tanggal menemukan 419 kandidat pasangan aktivitas bagi target berlabel, tetapi **0 pasangan lolos verifikasi temporal dan ketersediaan fitur final**. Semua 419 belum terverifikasi—bukan terbukti valid atau terbukti gagal. Nol pelanggaran aritmetika cutoff pada timestamp asumsi tidak membuktikan agregat tersedia saat cutoff.
- Audit fitur menemukan 0 `ELIGIBLE`, 3 `CONDITIONAL` (tanggal/kalender), 6 `INELIGIBLE` (informasi sesi target/retrospektif), dan 2 `UNKNOWN` (fitur aktivitas). Belum ada fitur final yang disetujui.
- Split ekspor 592/148 membagi kalender lengkap, bukan sampel target valid. Hitungan itu tidak membuktikan ukuran train/test cukup. Readiness menyetujui **0** sampel training. Kecukupan evaluasi performa baru bisa dinilai setelah sampel prospektif valid direkonstruksi.

### Evaluasi supervised regression

419 nilai target adalah label kandidat retrospektif, bukan target prospektif tervalidasi. Ketidakjelasan definisi sesi, tiga label tanpa timestamp sesi, pemilihan sesi terpanjang, asumsi konversi timestamp, dan availability agregat menghalangi penetapan unit observasi/cutoff bebas leakage. `sleep_interval_minutes`, waktu mulai/akhir, `bedtime_hour`, `wake_hour`, serta hitungan sesi tambahan terkait hasil sesi dan tidak layak sebagai fitur pra-sesi. `step_count` dan `active_time_minutes` belum aman digunakan karena waktu observasi/finalisasi tidak diketahui. Fitur kalender conditional sampai tanggal target dan cutoff dikunci.

Jadi **sampel training yang memenuhi syarat saat ini = 0**. Split temporal yang dapat dipertanggungjawabkan belum dapat ditetapkan. Split kronologis tetap sesuai setelah sampel prospektif direkonstruksi; split 592/148 saat ini bukan bukti kecukupan evaluasi dan tidak boleh dipakai untuk klaim performa.

### Evaluasi unsupervised clustering

Clustering dapat menjawab pertanyaan eksploratif yang berbeda: apakah hari tercatat memiliki profil aktivitas serupa, atau apakah sesi tidur yang diamati membentuk pola deskriptif. Analisis tersebut dapat mendukung eksplorasi pribadi, tetapi tidak menjawab apakah aktivitas sebelum tidur memprediksi durasi tidur dan tidak menunjukkan sebab-akibat. Objektif project yang tertulis saat ini berfokus pada ringkasan, visualisasi, dan eksplorasi deskriptif; tujuan segmentasi khusus belum dinyatakan.

Untuk profil aktivitas, kandidat fitur adalah `step_count` dan `active_time_minutes`, tetapi masalah batas agregasi, ketersediaan, dan satuan menit aktif tetap berlaku. Untuk profil tidur, target tersedia pada 419 tanggal; fitur waktu tidur bersifat sirkular, sementara memasukkan waktu mulai/akhir dan interval bersama dapat menggandakan informasi dan membuat cluster terutama mencerminkan durasi. Aktivitas dan tidur bertanggal sama tidak boleh dinamai sebagai paparan pra-tidur. Audit belum menetapkan matriks fitur clustering final.

K-Means dapat dieksplorasi secara teknis setelah tujuan segmentasi, unit observasi, dan fitur disepakati serta kualitas/missing ditangani secara eksplisit dan fitur numerik diskalakan. Elbow Method (inertia) dan Silhouette Score dapat membantu meninjau pilihan jumlah cluster, tetapi bukan bukti bahwa cluster bermakna. Interpretasi perlu meninjau kestabilan, ukuran cluster, profil fitur, dan konteks satu pengguna. Maksimum tersedia 740 baris aktivitas atau 419 label tidur sebelum filter; hitungan valid final belum ditetapkan. Tidak ada clustering dijalankan.

### Perbandingan pendekatan

| Aspek               | Supervised Regression                                                                                                              | Unsupervised Clustering                                                                                                                             |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tujuan analisis     | Memperkirakan durasi sesi tidur berikutnya sebelum sesi dimulai.                                                                   | Menemukan profil rutinitas hari/sesi untuk eksplorasi deskriptif, jika pertanyaan segmentasi disepakati.                                            |
| Target variable     | `sleep_duration_minutes` (419 nilai kandidat non-missing).                                                                         | Tidak ada target; cluster adalah hasil pengelompokan.                                                                                               |
| Kebutuhan fitur     | Fitur terbukti tersedia sebelum cutoff dan bebas informasi sesi target.                                                            | Fitur konsisten dengan unit observasi, dapat dijelaskan, dan memiliki skala yang ditangani.                                                         |
| Ketersediaan sampel | 419 label tersimpan; maksimal 416 bertimestamp sesi pada CSV; 0 pasangan prospektif terverifikasi dan 0 sampel training disetujui. | Maksimal 740 baris aktivitas atau 419 baris tidur berlabel sebelum filter; jumlah valid final belum ditetapkan.                                     |
| Risiko leakage      | Tinggi dan belum terselesaikan: target dipilih retrospektif, availability aktivitas unknown, cutoff belum ditetapkan.              | Tidak ada target prediksi, tetapi fitur tidur pasca-sesi atau aktivitas tanggal sama dapat menyesatkan; fitur redundan dan skala memengaruhi jarak. |
| Kelayakan saat ini  | **BLOCKED**; tidak layak untuk training/evaluasi.                                                                                  | Dapat dieksplorasi teknis, tetapi belum direkomendasikan sebagai pengganti; tujuan segmentasi dan fitur valid belum ditetapkan.                     |
| Keterbatasan        | Label dan split kalender tidak membuktikan contoh prediksi sah atau evaluasi cukup.                                                | Cluster tidak memprediksi/menyiratkan kausalitas dan sensitif pada fitur, scaling, missingness, jarak, serta jumlah cluster.                        |

### Keputusan

**Keputusan: INSUFFICIENT DATA.** Bukti eksplisit memblokir regresi: nol sampel prospektif terverifikasi, nol fitur final `ELIGIBLE`, cutoff dan pemilihan target belum terdefinisi operasional, serta split kalender 592/148 bukan split sampel berlabel valid. Clustering mungkin dapat dijalankan secara eksploratif, tetapi belum ada pertanyaan segmentasi yang disepakati atau set fitur dengan validitas sumber dan interpretasi memadai. Memilih clustering semata-mata untuk menghindari blocker regresi tidak didukung tujuan analisis. Analisis deskriptif yang sudah menjadi objektif project tetap didukung dalam batas audit; keputusan ini berarti belum cukup bukti untuk merekomendasikan pendekatan ML.

### Tahapan berikutnya

1. Untuk membuka kemungkinan regresi, dapatkan ekspor/dokumentasi yang memverifikasi zona waktu timestamp tidur, definisi sesi target prospektif, semantik `day_time`, batas observasi aktivitas, satuan aktivitas, serta waktu sinkronisasi/finalisasi/koreksi.
2. Tetapkan cutoff operasional yang diketahui sebelum sesi dimulai. Rekonstruksi target dan aktivitas berdasar waktu/ID sumber tanpa memilih sesi menggunakan hasil yang baru diketahui setelah target selesai.
3. Ulangi audit availability dan hitung pasangan valid serta distribusi tanggal. Baru setelah itu tetapkan split kronologis train/validasi/test dan nilai kecukupan tiap periode. Rencanakan baseline rerata/median training serta Linear Regression dan Random Forest Regressor sebagai pembanding. Belum ada training yang layak berdasarkan bukti saat ini.
4. Jika segmentasi memang dibutuhkan, rumuskan pertanyaan eksplisit, pilih unit (hari atau sesi) dan fitur setelah definisi sumber diverifikasi, tetapkan kebijakan missing dan scaling, lalu evaluasi kandidat jumlah cluster dengan Elbow dan Silhouette. Periksa kestabilan dan profil cluster serta batasi klaim pada pola deskriptif satu pengguna.

### Fakta, asumsi, rekomendasi, dan keterbatasan

**Fakta** bersumber dari CSV kanonik, `transformation_summary.json`, kode readiness, dan audit terdahulu yang disebut di atas. **Asumsi** perbandingan adalah skenario regresi pra-sesi pada audit cutoff; skenario itu belum terverifikasi dalam log operasional. Usulan clustering merupakan opsi bersyarat, bukan bukti bahwa kelompok alami ada. **Rekomendasi** adalah menahan pemilihan model ML sampai provenance dan tujuan jelas, sambil melanjutkan analisis deskriptif yang sesuai objektif. **Keterbatasan** utama: ekspor mentah tidak tersedia; status Git tidak dapat diperiksa akibat keamanan kepemilikan; checksum historis untuk membuktikan tidak ada perubahan byte tidak tersedia. Dataset dan notebook tidak diubah dalam subtask ini.

## Audit provenance waktu Samsung Health dan rekonstruksi temporal (2026-11-28)

### Ruang lingkup dan sumber yang ditemukan

Audit ini memeriksa berkas yang ada di workspace; ketiadaan berkas di workspace tidak berarti data tersebut tidak pernah ada. File export asli dengan nama/entitas `com.samsung.shealth.sleep` dan `com.samsung.shealth.activity.day_summary`, serta direktori `samsunghealth_*`, **tidak tersedia saat audit**. `scripts/build_merged_dataset.py` (baris 60–67) mensyaratkan tepat satu direktori tersebut untuk membaca sumber, sehingga pemeriksaan ulang field asli maupun contoh record mentah tidak dapat dilakukan.

Artefak turunan yang tersedia: `data_processed/samsung_health_merged.csv`, `data_processed/samsung_health_merged_pretty.xlsx`, `data_cleaned/samsung_health_cleaned.csv`, `data_transformed/samsung_health_eda.csv`, `data_transformed/samsung_health_model_split.csv`, `data_audit/inventory.csv`, `data_audit/sleep_data_dictionary.csv`, `data_audit/task11a_verification.json`, `data_audit/task13_validation.json`, dan `data_transformed/transformation_summary.json`. Kode terkait: `scripts/build_merged_dataset.py`, `scripts/transform_samsung_health.py`, `scripts/clean_validated_dataset.py`, `src/samsung_health/merged.py`, dan `src/samsung_health/sleep.py`. Catatan sebelumnya ada di `reports/audit_verifikasi_notebook_dataset_2026-11-28.md`, `reports/audit_notebook_dataset.md`, serta dokumentasi integrasi/feasibility. Inventaris dan JSON audit adalah bukti sekunder yang tersimpan, bukan pengganti akses ke export mentah. File `data/` juga tidak memuat direktori export yang dibutuhkan builder.

### Tidur: fakta, pengukuran, dan batas

**Fakta kode dan artefak.** `src/samsung_health/merged.py:28-44` memanggil `clean_sleep_sessions` dengan `source_is_utc=True`, mengonversi ke `Asia/Jakarta`, mengatribusikan sesi ke tanggal bangun lokal (`:38-40`), mengarantina overlap (`:36-37`), lalu memilih interval terpanjang per tanggal dan mencatat sesi sekunder (`:41-55`). Nilai `sleep_duration` sumber disalin ke `sleep_duration_minutes`; `sleep_interval_minutes` dihitung dari `end_time-start_time` dalam menit (`:45-50, :65-70`). Timestamp turunan diserialisasi sebagai ISO 8601 dengan offset +07:00.

**Hasil ukur CSV kandidat.** Ada 740 baris kalender, 649 baris dengan start/end tidur lengkap dan parseable, serta 419 nilai `sleep_duration_minutes`; 321 target kosong. Pada record terpilih yang targetnya terisi, validasi terdahulu mencatat beda absolut maksimum durasi tersimpan terhadap interval sebesar 0.2852 menit (`data_audit/task13_validation.json`). Ini menunjukkan kedekatan numerik pada hasil transformasi, bukan bukti bahwa nilai tersimpan adalah tidur fisiologis aktual. Timestamp sumber teks dilaporkan tidak memuat zona eksplisit; offset terpisah UTC+0700 dan asumsi teks sumber sebagai UTC dipakai pipeline. Zona timestamp tekstual dan maksud offset belum bisa dipastikan ulang tanpa export/perangkat.

Sesi lintas tengah malam ditangani oleh timestamp berurutan lalu tanggal bangun lokal; beberapa sesi pada satu tanggal bangun direduksi menjadi satu sesi terpanjang, dan sesi lain hanya dihitung. Aturan ini adalah kebijakan transformasi retrospektif, bukan bukti bahwa sesi terpanjang merupakan target yang akan dipilih pada waktu prediksi. Perbedaan perubahan setelah sinkronisasi, koreksi manual, atau backfill **UNKNOWN**: tidak ada histori snapshot/availability yang tersedia.

### Aktivitas: agregasi, satuan, dan batas waktu

**Fakta kode/artefak.** `src/samsung_health/merged.py:74-89` mengambil `day_time` yang dinormalisasi ke label tengah malam dan menolak label duplikat; `step_count` dipertahankan sebagai bilangan bulat. `active_time` dibagi 60.000 (`:86-89`). `scripts/build_merged_dataset.py:21-55` menjelaskan cross-check yang dahulu dijalankan pada JSON mentah: total bin `walkStep+runStep` dibandingkan dengan step summary; waktu aktif dijumlahkan dari `mWalkTime+mRunTime+mOthersTime`; nilai `mTimeUnit` yang tercatat adalah 600000; serta `hourlyDataList.startTime` dibandingkan untuk tanggal UTC dan Jakarta. Laporan tersimpan menyatakan perbedaan langkah maksimum 0 dan waktu aktif maksimum 1 unit mentah. Ini bukti rekonsiliasi internal dan pola unit bin, **bukan dokumentasi resmi bahwa output bernilai menit setelah dibagi 60.000**. `day_time` adalah label hari; batas awal/akhir periode agregasi dan zona label tidak terbukti. Karena data hourly dapat cocok dengan label UTC/Jakarta yang berbeda, hari kalender mana yang dijumlahkan juga tidak dipastikan.

Tidak ditemukan field/source yang menyatakan kapan agregasi difinalisasi atau kapan record tersedia bagi pengguna/model. Waktu finalisasi, latensi sinkronisasi, serta perubahan setelah sinkronisasi/backfill semuanya **UNKNOWN**. Maka bahkan jika label hari aktivitas sama/lebih awal daripada tidur, label itu tidak membuktikan semua aktivitas telah tersedia sebelum cutoff prediksi.

### Rekonstruksi dan penghitungan pasangan

Penghitungan dilakukan hanya pada CSV kandidat yang sudah ada, tanpa mengubah data. Definisi hitungan: satu sesi tidur terpilih per baris dengan timestamp lengkap; satu baris aktivitas per tanggal kalender pada kandidat gabungan. Ada **649 sesi tidur kandidat**, **649 timestamp lengkap**, **740 agregasi aktivitas pada kalender**, **649 pasangan kandidat berdasarkan tanggal label yang sama**, dan **649 kandidat label hari sebelumnya** menurut aturan kode `prior_activity_dates` (`src/samsung_health/merged.py:135`), yang menghitung tanggal UTC mulai tidur dikurangi satu hari. Kandidat tersebut bukan pasangan yang tervalidasi. Perhitungan tanggal hanya mengukur kandidat lookup; bukan bukti periode agregasi atau availability.

| Status pasangan                           |  Jumlah | Alasan                                                                                                                                                                         |
| ----------------------------------------- | ------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Kandidat label tanggal sama               |     649 | Join tanggal saja tidak membuktikan aktivitas mendahului tidur.                                                                                                                |
| Kandidat label hari sebelumnya            |     649 | Aturan cutoff pada kode memeriksa batas teoritis hari UTC; export tidak tersedia untuk mengulang pemeriksaan record-level dan tidak membuktikan kapan agregasi final/tersedia. |
| Lolos seluruh verifikasi temporal         |   **0** | Tidak ada bukti waktu finalisasi/ketersediaan dan batas periode agregasi aktivitas.                                                                                            |
| Tidak dapat diputuskan / gagal verifikasi | **649** | Availability agregasi UNKNOWN; seluruh kandidat dikeluarkan dari pasangan valid.                                                                                               |

Kegagalan ini berarti “belum terbukti”, bukan bukti aktivitas benar-benar terjadi setelah tidur. Waktu prediksi operasional dan horizon target juga belum didefinisikan. Contoh nilai pada CSV kandidat: baris pertama tanggal 09/11/2024 tidak berisi tidur; karena export asli tidak ada, tidak dicantumkan contoh record sumber yang tidak dapat diperiksa.

### Keputusan

**NOT VERIFIABLE** untuk tujuan membuktikan pasangan fitur aktivitas pra-prediksi dengan sumber yang tersedia. Sebagian struktur hasil transformasi dapat diverifikasi (format output ISO +07:00, definisi rumus kode, hitungan kandidat, serta hubungan numerik interval-durasi pada laporan tersimpan), tetapi provenance sumber, semantik resmi satuan, batas periode aktivitas, timezone label, waktu finalisasi/availability, dan perubahan pasca sinkronisasi tidak dapat diverifikasi ulang. Oleh sebab itu tidak ada pasangan valid yang diklaim.

Data masih memiliki potensi untuk supervised regression **setelah** sumber asli/dokumentasi atau log pengambilan yang memuat timestamp ketersediaan dan batas agregasi diperoleh, definisi cutoff dan target sesi berikutnya ditetapkan, lalu pasangan dibangun dan diverifikasi ulang. Untuk saat ini dataset mendukung audit dan deskripsi retrospektif dengan label kandidat saja; tidak cukup untuk menyatakan regresi prediktif valid. Data tambahan yang dibutuhkan: export raw untuk dua entitas beserta JSON bin, definisi/konfirmasi timezone `start_time`, `end_time`, dan `day_time`, dokumentasi satuan `active_time`, batas agregasi hari, serta log timestamp sinkronisasi/finalisasi/perubahan. Tidak ada imputasi atau training dilakukan.

## Analisis deskriptif kualitas data, pola tidur, dan aktivitas (2026-11-28)

Bagian ini menambahkan eksplorasi yang bisa diulang tanpa mengubah dataset atau notebook utama. Sumber adalah `data_processed/samsung_health_merged.csv` (kandidat gabungan hasil transformasi, bukan export mentah). Jalankan `python scripts/descriptive_analysis.py` dari root proyek; skrip membaca CSV, menulis ringkasan mesin `docs/assets/visualizations/descriptive_analysis.json`, dan menyimpan PNG. Missing tidak diimputasi. Semua statistik menggunakan observasi non-missing pada variabel yang dihitung; simpangan baku adalah sampel (`ddof=1`). Korelasi dan scatter menggunakan pasangan lengkap pada masing-masing dua variabel.

### Validasi dan cakupan

| Pemeriksaan                                         |                                                                                         Hasil | Arti dan batas                                                                                                            |
| --------------------------------------------------- | --------------------------------------------------------------------------------------------: | ------------------------------------------------------------------------------------------------------------------------- |
| Baris × kolom                                       |                                                                                      740 × 12 | Satu baris per tanggal kandidat, 9 November 2024–18 November 2026.                                                        |
| Record duplikat penuh / tanggal duplikat            |                                                                                         0 / 0 | Dihitung pada CSV; tanggal dapat dipakai sebagai kunci unik pada snapshot.                                                |
| Timestamp start dan end parseable                   |                                                                    649 / 649; 649 berpasangan | Format ISO 8601 dengan offset +07:00 pada output; bukan konfirmasi timezone teks sumber.                                  |
| Interval tidak positif / label tanggal bangun cocok |                                                                                       0 / 649 | Kecocokan diperiksa setelah konversi ke Asia/Jakarta sesuai representasi output pipeline.                                 |
| Durasi tersimpan dan interval berpasangan           |                n=419; beda absolut rerata 0,0013 menit, maksimum 0,2852; seluruh 419 <1 menit | Konsisten secara aritmetika dalam toleransi satu menit, tetapi interval sesi bukan durasi tidur fisiologis terverifikasi. |
| Durasi nonpositif atau >24 jam                      |                                                                                             0 | Pemeriksaan kewajaran aritmetika pada nilai tersimpan.                                                                    |
| Missing tidur                                       | `sleep_duration_minutes`: 321/740 (43,38%); timestamp/start/end dan interval: 91/740 (12,30%) | Missing dipertahankan; blank bukan nol atau bukti tidak tidur.                                                            |
| Missing aktivitas                                   |                                             `step_count`: 0/740; `active_time_minutes`: 0/740 | Lengkap secara kolom saja; tidak membuktikan cakupan hari penuh atau validitas satuan.                                    |

Tipe output yang dibaca: `date` tanggal parse, timestamp mulai/akhir string ISO 8601, `step_count`/`day_of_week`/`is_weekend` bilangan bulat, serta metrik numerik lain float karena terdapat missing. CSV memiliki 12 kolom. Hitungan sesi per tanggal bangun yang dapat dihitung dari kolom sesi utama dan jumlah sesi sekunder: 649 tanggal, rerata 1,003, median 1, maksimum 2; konstruksi hanya mempertahankan sesi terpanjang, bukan menjumlahkan interval atau mengklasifikasikan tidur siang.

### Statistik tidur

| Ukuran           | Durasi tersimpan (menit), n=419 | Interval end-start (menit), n=649 |
| ---------------- | ------------------------------: | --------------------------------: |
| Rata-rata        |                          408,02 |                            409,89 |
| Median           |                             420 |                               420 |
| Simpangan baku   |                          100,54 |                            102,21 |
| Minimum–maksimum |                         190–690 |                           190–690 |

Waktu mulai tercatat tersedia pada 649 sesi: jam desimal (0–24) memiliki median 21,33 (21:20), minimum 00:00, maksimum 23:50. Karena jam adalah variabel sirkular, rerata linear 14,51 tidak mewakili “jam tipikal”; histogram dipakai untuk memperlihatkan distribusi melewati tengah malam tanpa mengklaim distribusi fisiologis. Waktu bangun pada 649 sesi: median 6,33 (06:20), rentang 00:20–13:00. Nama hari berarti hari pada label tanggal bangun.

| Hari tanggal bangun | Durasi n | Rata-rata (menit) | Median |     SD | Minimum–maksimum |
| ------------------- | -------: | ----------------: | -----: | -----: | ---------------: |
| Senin               |       60 |            359,68 |    345 | 103,68 |          190–630 |
| Selasa              |       60 |            411,17 |    420 |  96,25 |          210–590 |
| Rabu                |       59 |            403,22 |    390 |  88,54 |          200–580 |
| Kamis               |       60 |            405,17 |    400 |  89,66 |          200–630 |
| Jumat               |       60 |            419,00 |    430 | 106,56 |          200–620 |
| Sabtu               |       60 |            434,72 |    445 | 114,04 |          210–690 |
| Minggu              |       60 |            423,08 |    435 |  89,40 |          210–580 |

**FACT:** Dalam label yang tersedia, durasi tersimpan bervariasi antarhari; rerata terendah Senin dan tertinggi Sabtu. **INTERPRETATION:** Perbedaan ringkasan kalender terlihat pada snapshot ini. **LIMITATION:** Jumlah label tidur per kelompok 59–60, sedangkan setiap hari kalender memiliki 105–106 baris; missing, satu pengguna, pemilihan retrospektif sesi terpanjang, dan variasi pencatatan dapat memengaruhi pola. Outlier tidur dengan aturan 1,5×IQR: 0 dari 419 (batas atas 690 menit); aturan ini hanya flag deskriptif. **NOT VERIFIED:** Timestamp sumber dan semantik resmi durasi belum dapat dipastikan ulang tanpa export asli. Durasi interval sesi tidak otomatis sama dengan tidur fisiologis.

### Statistik aktivitas dan asosiasi

| Variabel kandidat                                                             |   n | Rata-rata |   Median |       SD | Minimum–maksimum | Flag IQR |
| ----------------------------------------------------------------------------- | --: | --------: | -------: | -------: | ---------------: | -------: |
| `step_count` (unit mengikuti nama kolom; semantik periode belum diverifikasi) | 740 |  1.784,90 | 1.611,50 | 1.431,01 |          0–9.887 |       24 |
| `active_time_minutes` (konversi empiris, menit kandidat)                      | 740 |     19,09 |    17,29 |    14,94 |         0–100,46 |       24 |

Kedua metrik memiliki 30 nilai nol. Flag outlier memakai batas 1,5×IQR, tidak menghapus record, dan bukan penetapan bahwa nilai salah. Rerata aktivitas tertinggi pada Jumat (2.083,91 langkah; 22,33 menit kandidat) dan terendah pada Minggu (1.265,17; 13,27). Pola tersebut adalah ringkasan hari kalender, tidak membuktikan hari terukur penuh. **NOT VERIFIED:** Satuan resmi `active_time_minutes`, semantik langkah, batas agregasi harian, kelengkapan penggunaan perangkat, dan waktu nilai final/tersedia memerlukan sumber atau log asli.

Korelasi Pearson dan Spearman memakai pasangan non-missing dengan tanggal yang sama; masing-masing n=419 dari 649 tanggal bertimestamp sesi. Nilai p dicantumkan sebagai statistik deskriptif nominal dan tidak digunakan untuk klaim inferensial.

| Aktivitas vs durasi tersimpan | n pasangan | Pearson r | Spearman ? |
| ----------------------------- | ---------: | --------: | ---------: |
| `step_count`                  |        419 |    -0,131 |     -0,175 |
| `active_time_minutes`         |        419 |    -0,135 |     -0,174 |

Scatter plot menunjukkan sebaran pasangan tanggal sama. Asosiasi negatif yang kecil pada snapshot ini bukan sebab-akibat, bukan bukti bahwa aktivitas terjadi sebelum sesi tidur, dan tidak dapat dijadikan fitur prediksi terverifikasi. Korelasi tanggal sama tidak menetapkan urutan temporal; batas hari dan availability aktivitas masih UNKNOWN. Korelasi pasangan aktivitas dengan tidur dihitung terpisah per dua variabel, sementara sel heatmap menghitung setiap pasang variabel dengan pasangan non-missing masing-masing. Tidak ada imputasi, regresi, clustering, diagnosis, atau klaim kesehatan.

### Visualisasi yang dihasilkan

Seluruh berkas berada di `docs/assets/visualizations/`; label grafik menyebut durasi tersimpan, metrik aktivitas kandidat, jumlah observasi pada scatter, dan status satuan/periodisasi yang belum terverifikasi.

- `deskriptif-histogram-durasi.png` dan `deskriptif-boxplot-durasi.png`
- `deskriptif-waktu-mulai.png` dan `deskriptif-waktu-bangun.png`
- `deskriptif-tidur-hari-minggu.png`
- `deskriptif-histogram-langkah.png` dan `deskriptif-histogram-active-time.png`
- `deskriptif-scatter-langkah-tidur.png` dan `deskriptif-scatter-active-time-tidur.png`
- `deskriptif-heatmap-korelasi.png`
- `descriptive_analysis.json` memuat ringkasan audit, statistik, hitungan pasangan, flag IQR, korelasi, dan nama gambar untuk reproduksibilitas.

Kesimpulan subbagian ini dibatasi pada nilai yang tersimpan di CSV kandidat. Dataset mendukung ringkasan kualitas dasar, distribusi dan variasi catatan tidur, serta aktivitas dan asosiasi eksploratif. Ia belum membuktikan validitas temporal, semantik semua variabel, keterwakilan aktivitas harian, atau kelayakan supervised learning. Seluruh audit terdahulu di atas tetap dipertahankan.

## Investigasi Missing Values, Nilai Nol, Outlier, dan Konsistensi

### Cakupan dan batas bukti

Audit read-only dilakukan pada 740 baris `data_processed/samsung_health_merged.csv`. Skrip reproduksi adalah `scripts/data_quality_investigation.py`; ringkasan mesin ada di `docs/assets/visualizations/data_quality_audit.json`. Dataset dan notebook tidak diubah; tidak ada imputasi, penghapusan nilai, training, atau clustering. Missingness dihitung per sel. Pola pada satu snapshot dapat menunjukkan struktur, tetapi tidak membuktikan mekanisme penyebab dan tidak cukup untuk menetapkan MCAR/MAR/MNAR.

### 1. Audit missing seluruh kolom

| Kolom                           | Missing | Missing (%) | Rentang tanggal missing | Fakta pola                                                             |
| ------------------------------- | ------: | ----------: | ----------------------- | ---------------------------------------------------------------------- |
| `date`                          |       0 |        0,00 | -                       | tanggal tersedia seluruh baris                                         |
| `sleep_duration_minutes`        |     321 |       43,38 | 2024-11-09-2026-10-28   | 320 hari berturut-turut 2024-11-09-2025-09-24 dan satu hari 2026-10-28 |
| `sleep_interval_minutes`        |      91 |       12,30 | 2024-11-09-2026-10-28   | missing bersama seluruh timestamp tidur pada 91 baris                  |
| `sleep_start_local`             |      91 |       12,30 | 2024-11-09-2026-10-28   | missing bersama `sleep_end_local`                                      |
| `sleep_end_local`               |      91 |       12,30 | 2024-11-09-2026-10-28   | missing bersama `sleep_start_local`                                    |
| `bedtime_hour`                  |      91 |       12,30 | 2024-11-09-2026-10-28   | missing bersama timestamp tidur                                        |
| `wake_hour`                     |      91 |       12,30 | 2024-11-09-2026-10-28   | missing bersama timestamp tidur                                        |
| `step_count`                    |       0 |        0,00 | -                       | lengkap pada semua tanggal                                             |
| `active_time_minutes`           |       0 |        0,00 | -                       | lengkap pada semua tanggal                                             |
| `secondary_sleep_session_count` |      91 |       12,30 | 2024-11-09-2026-10-28   | missing bersama timestamp tidur                                        |
| `day_of_week`                   |       0 |        0,00 | -                       | fitur kalender tersedia                                                |
| `is_weekend`                    |       0 |        0,00 | -                       | fitur kalender tersedia                                                |

Rentang tanggal missing untuk kolom tidur adalah rentang minimum-maksimum; missing pada lima kolom dengan 91 nilai mengikuti tanggal yang sama, bukan seluruh hari dalam rentang. Missingness durasi berupa blok panjang, disusul periode dengan nilai, kemudian satu missing terisolasi. Pola tampak terkait waktu, bukan tersebar independen. Dengan data satu pengguna dan tanpa log akuisisi, MCAR/MAR/MNAR tidak dapat dipastikan.

### 2. Investigasi 321 `sleep_duration_minutes` kosong

**Fakta:** Dari 321 baris, 230 (71,65%) masih memiliki start, end, dan `sleep_interval_minutes`. Sebanyak 91 (28,35%) tidak memiliki start/end, interval, jam tidur, maupun jumlah sesi sekunder. Ada tambahan 7 dari 230 record bertimestamp parsial (indeks 97, 115, 157, 164, 165, 186, 227) yang start-nya ada namun end-nya hilang; 3 record start parsial lain (indeks 611, 658, 659) memiliki durasi tersimpan tetapi end kosong. Step dan active time tersedia pada semua 321 tanggal. Missing durasi membentuk blok 320 tanggal berturut-turut 2024-11-09 sampai 2025-09-24 (2024: 53; 2025: 267) dan satu tanggal 2026-10-28. Contoh indeks CSV 85 (2025-02-02): durasi kosong, interval 250 menit, timestamp 02:50-07:00. Indeks 318 (2025-09-23): durasi kosong, interval 540 menit, timestamp 21:00-06:00. Indeks 718 (2026-10-28) kosong untuk seluruh kolom tidur.

**Interpretasi:** Dua pola kelengkapan berbeda ada di target kosong: satu kelompok punya interval/timestamp namun tidak punya durasi tersimpan; kelompok lain tidak punya record tidur turunan. Ini menunjukkan ketersediaan yang bertanggal dan kemungkinan proses pembentukan berbeda, tetapi CSV tidak membuktikan penyebab. Durasi interval bukan pengganti otomatis untuk target dan bukan ukuran tidur fisiologis yang tervalidasi.

**Belum diketahui:** Apakah durasi dihilangkan oleh sumber, ekspor, atau pipeline; apakah tanggal 91 baris tanpa tidur berarti tidak tercatat, perangkat tidak dipakai, atau tidak ada sesi; serta mengapa durasi tidak terisi pada 230 interval lengkap. Tidak ada dasar untuk mengasumsikan missing acak atau mengimputasi.

### 3. Investigasi nilai nol

| Kolom                    | Nol | Tanggal/bukti ringkas                                                              | Penilaian                                                                                                                   |
| ------------------------ | --: | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `step_count`             |  30 | 2024-11-09-2024-12-05 (27 hari berturut-turut), 2025-03-06, 2025-07-06, 2026-01-01 | Dapat berarti nol langkah; blok 27 hari juga berpotensi tidak tercatat/tidak digunakan. Kelengkapan sensor tidak diketahui. |
| `active_time_minutes`    |  30 | tanggal sama persis dengan nol langkah                                             | Dapat berarti nihil waktu aktif atau tidak ada data; satuan/kelengkapan sumber belum dikonfirmasi.                          |
| `sleep_duration_minutes` |   0 | tidak ada durasi tidur nol                                                         | Missing tidak dikodekan sebagai nol.                                                                                        |

Semua 30 baris nol langkah juga nol active time; tiga tanggal nol memiliki beberapa kolom tidur teramati dan 27 tanggal lain tidak. Ini tidak menentukan apakah periode itu nihil aktivitas atau masalah pencatatan. Jangan otomatis mengubah nol menjadi missing.

### 4. Investigasi outlier aktivitas

Flag memakai batas 1,5xIQR pada 740 nilai non-missing. Kedua fitur menghasilkan 24 flag dengan tanggal yang bertepatan tepat; korelasi Pearson 0,9975 dan Spearman 0,9993.

| Variabel              |     Q1 |   Median |       Q3 |      IQR | Batas bawah | Batas atas |  Rentang | Flag |
| --------------------- | -----: | -------: | -------: | -------: | ----------: | ---------: | -------: | ---: |
| `step_count`          | 801,75 | 1.611,50 | 2.429,75 | 1.628,00 |   -1.640,25 |   4.871,75 |  0-9.887 |   24 |
| `active_time_minutes` |   8,75 |    17,29 |    26,13 |    17,38 |      -17,33 |      52,21 | 0-100,46 |   24 |

Semua flag berada di ekor atas; batas bawah negatif dan tidak ada observasi di bawahnya. Distribusi memiliki ekor kanan. Tanggal flag: 2024-12-09, 2024-12-29, 2025-01-26, 2025-02-12, 2025-02-22, 2025-04-05, 2025-07-13, 2025-08-22, 2025-11-30, 2025-12-02, 2025-12-21, 2026-01-25, 2026-03-28, 2026-04-09, 2026-04-11, 2026-06-01, 2026-06-12, 2026-06-13, 2026-06-27, 2026-07-11, 2026-10-01, 2026-10-03, 2026-11-07, dan 2026-11-17. Maksimum langkah: indeks 442, 2026-01-25, 9.887 langkah; maksimum active time: indeks 78, 2025-01-26, 100,46 menit kandidat. Indeks nol-based CSV, tidak termasuk header. Flag IQR adalah outlier statistik, bukan bukti kesalahan. Nilai tidak dihapus.

![Boxplot aktivitas](assets/visualizations/audit-boxplot-aktivitas.png)

![Distribusi aktivitas](assets/visualizations/audit-distribusi-aktivitas.png)

### 5. Pemeriksaan konsistensi

| Pemeriksaan                           | Hasil terukur                                                                     | Interpretasi/batas                                                               |
| ------------------------------------- | --------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Start dan end tersedia                | 639 pasangan; 91 baris keduanya missing; 10 baris start terisi tetapi end missing | Ada 10 record timestamp tidak lengkap; tanggal dan indeks tersedia di JSON audit |
| Start <= end                          | 0 interval nonpositif dari 639 pasangan lengkap                                   | Tidak ditemukan waktu terbalik pada pasangan lengkap                             |
| Durasi tersimpan vs end-start         | 416 pasangan; semua berbeda 0 menit                                               | Konsistensi aritmetis internal, bukan validasi tidur fisiologis                  |
| Label `date` vs tanggal end lokal     | 0 ketidaksesuaian pasangan lengkap                                                | Konsisten internal dengan offset lokal tersimpan                                 |
| `step_count` vs `active_time_minutes` | n=740; Pearson 0,9975; Spearman 0,9993                                            | Sangat berkaitan, bukan dua bukti independen                                     |
| Missing durasi vs aktivitas           | Aktivitas tersedia pada 321/321 baris missing dan 419/419 baris teramati          | Tidak ada missing langsung pada aktivitas; kelengkapan sumber tidak diketahui    |

`sleep_interval_minutes` sama dengan end-start pada pasangan yang tersedia. Ini menunjukkan konsistensi konstruksi di CSV, bukan verifikasi pengukuran independen atau definisi satuan resmi. Detail indeks dan nilai tersedia di JSON audit.

### 6. Dampak terhadap analisis dan rekomendasi

- **Statistik deskriptif:** statistik tidur memakai 419 durasi teramati dan tidak mewakili 740 tanggal tanpa syarat. Missing bukan nol. Outlier dapat menarik mean dan simpangan baku; tampilkan median/IQR bersama mean dan rentang.
- **Korelasi:** pasangan tidur-aktivitas berjumlah 419 (Pearson -0,131 untuk langkah; -0,135 untuk active time; Spearman -0,175 dan -0,174). Ini complete-case association pada periode yang dipilih oleh ketersediaan label dan berisiko bias seleksi. Korelasi aktivitas sesama fitur hampir sempurna, berpotensi redundan. Korelasi bukan kausalitas atau urutan temporal.
- **Ketersediaan observasi:** hanya 419 dari 740 tanggal memiliki durasi; 649 memiliki interval/timestamp sesi. Analisis target durasi terbatas pada 419 sebelum filter lain.
- **Supervised learning:** target hanya 419 baris dan missing terstruktur menurut periode. Split acak dapat menyamarkan pergeseran temporal. Satu seri pengguna, provenance target belum jelas, waktu ketersediaan fitur belum jelas, serta redundansi aktivitas membuat kelayakan prediktif belum dapat dinyatakan hanya karena algoritme dapat dijalankan. Jangan training sebelum definisi target, asal missingness, ketersediaan fitur saat prediksi, dan evaluasi temporal ditetapkan.
- **Clustering:** nol ambigu, missing tidur berkelompok, satu pengguna, dan dua fitur aktivitas nyaris redundan dapat membuat cluster mencerminkan periode/ketersediaan atau skala aktivitas. Validitas fitur dan tujuan segmentasi perlu ditetapkan sebelum menyimpulkan cluster bermakna.
- **Rekomendasi:** pertahankan sumber; telusuri ekspor/pipeline dan log ketersediaan untuk blok missing serta nol beruntun; verifikasi unit dan periodisasi aktivitas; laporkan jumlah complete-case per analisis; evaluasi sensitivitas periode dan statistik robust setelah provenance dipahami. Jangan imputasi, ubah nol, atau buang flag IQR tanpa bukti dan tujuan analisis yang jelas.

### Artefak

- Skrip audit read-only: `scripts/data_quality_investigation.py`.
- Ringkasan angka dan record lengkap: `docs/assets/visualizations/data_quality_audit.json`.
- Grafik: `docs/assets/visualizations/audit-boxplot-aktivitas.png` dan `docs/assets/visualizations/audit-distribusi-aktivitas.png`.

---

## Analisis Cakupan Temporal, Pola Missingness, Periode Nol Aktivitas, dan Representativitas Data (2026-11-28)

Bagian ini mendokumentasikan audit cakupan waktu, pola missingness, investigasi periode nol aktivitas, evaluasi representativitas, serta rekomendasi periode analisis deskriptif pada `data_processed/samsung_health_merged.csv` tanpa mengubah dataset, mengimputasi nilai kosong, menghapus record, atau melakukan pemodelan.

### 1. Fakta Audit Cakupan Waktu

| Metrik Cakupan | Nilai Terukur | Keterangan |

| --- | --- | --- |

| Tanggal pertama – terakhir | `2024-11-09` s.d. `2026-11-18` | Rentang pengamatan penuh |

| Jumlah hari kalender | 740 hari | Kontinu tanpa celah kalender |

| Jumlah tanggal dengan record | 740 tanggal (740 baris) | 100% hari kalender memiliki baris record |

| Tanggal tanpa record sama sekali | 0 tanggal | Tidak ada tanggal yang absen dari tabel |

| Record dengan target `sleep_duration_minutes` kosong | 321 tanggal (43,38%) | Ada baris tanggal, tetapi nilai target kosong |

| Periode aktif `sleep_duration_minutes` | `2025-09-25` s.d. `2026-11-18` (n=419) | 2 blok kontinu: `2025-09-25`–`2026-10-27` (398 hari) dan `2026-10-29`–`2026-11-18` (21 hari) |

| Periode aktif `sleep_start_local` & `sleep_end_local` | `2025-02-02` s.d. `2026-11-18` (n=649) | 6 blok kontinu; blok terpanjang `2025-03-18`–`2026-10-27` (589 hari) |

| Periode aktif aktivitas (non-null) | `2024-11-09` s.d. `2026-11-18` (n=740) | `step_count` dan `active_time_minutes` 100% terisi |

| Periode aktif aktivitas (non-zero) | `2024-12-06` s.d. `2026-11-18` (n=710) | 4 blok kontinu; 30 tanggal bernilai nol keduanya |

| Periode pencatatan lengkap (5 variabel fokus) | 419 hari (56,62%) | `2025-09-25`–`2026-10-27` (398 hari) & `2026-10-29`–`2026-11-18` (21 hari) |

| Periode pencatatan tidak lengkap | 321 hari (43,38%) | `2024-11-09`–`2025-09-24` (320 hari) & `2026-10-28` (1 hari) |

**Perbedaan penting:** seluruh 740 hari kalender memiliki baris record (`no_record_dates = 0`). Kekosongan data yang muncul bukan karena tanggal tidak tercatat di tabel, melainkan karena nilai variabel tidur kosong pada baris tanggal yang sudah ada (321 tanggal untuk `sleep_duration_minutes`, 91 tanggal untuk `sleep_start_local` dan `sleep_end_local`).

![Timeline kelengkapan data](assets/visualizations/temporal-timeline-kelengkapan.png)

### 2. Analisis Pola Missingness

#### a. Kelengkapan per Variabel Fokus (n = 740)

| Variabel | Teramati (n) | Missing (n) | Kelengkapan (%) | Missing (%) | Blok Missing Berurutan |

| --- | ---: | ---: | ---: | ---: | --- |

| `sleep_duration_minutes` | 419 | 321 | 56,62% | 43,38% | `2024-11-09`–`2025-09-24` (320 hari); `2026-10-28` (1 hari) |

| `sleep_start_local` | 649 | 91 | 87,70% | 12,30% | `2024-11-09`–`2025-02-01` (85 hari); `2025-02-03` (1); `2025-02-25` (1); `2025-03-08`–`09` (2); `2025-03-17` (1); `2026-10-28` (1) |

| `sleep_end_local` | 649 | 91 | 87,70% | 12,30% | Identik dengan `sleep_start_local` |

| `step_count` | 740 | 0 | 100,00% | 0,00% | Tidak ada |

| `active_time_minutes` | 740 | 0 | 100,00% | 0,00% | Tidak ada |

#### b. Kelengkapan per Tahun

| Tahun | Record | Lengkap 5 Var | `sleep_duration_minutes` | `sleep_start/end_local` | Aktivitas (`step`/`active`) | Nol Aktivitas |

| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| 2024 (`Nov–Des`) | 53 | 0 (0,00%) | 0 (0,00%) | 0 (0,00%) | 53 (100,00%) | 27 |

| 2025 (`Jan–Des`) | 365 | 98 (26,85%) | 98 (26,85%) | 328 (89,86%) | 365 (100,00%) | 2 |

| 2026 (`Jan–Nov`) | 322 | 321 (99,69%) | 321 (99,69%) | 321 (99,69%) | 322 (100,00%) | 1 |

#### c. Pola Berdasarkan Bulan, Hari dalam Minggu, dan Hubungan Antarvariabel

- **Perubahan kelengkapan bulanan:** terjadi dalam tiga fase tegas (_step-change_). Fase 1 (`2024-11` s.d. `2025-01`): 0% kelengkapan tidur. Fase 2 (`2025-02` s.d. `2025-09`): timestamp `sleep_start_local` dan `sleep_end_local` meningkat ke 89,29%–100%, namun `sleep_duration_minutes` tetap 0% hingga `2025-09-24` (mulai terisi 6 hari di akhir September 2025). Fase 3 (`2025-10` s.d. `2026-11`): seluruh 5 variabel mencapai kelengkapan 100% setiap bulan, kecuali `2026-10` sebesar 96,77% akibat 1 hari missing (`2026-10-28`).

- **Per hari dalam minggu (Senin–Minggu):** tingkat kelengkapan sangat seragam antarhari—`sleep_duration_minutes` berada di rentang 55,66%–57,14% dan `sleep_start/end_local` di rentang 86,79%–88,57%. Tidak ditemukan konsentrasi missingness pada hari tertentu dalam seminggu.

- **Hubungan missingness antarvariabel:** hanya terdapat 3 pola kombinasi eksak pada variabel tidur:
  1. Ketiganya terisi (`duration` + `start` + `end`): **419 hari**.

  2. Hanya `sleep_duration_minutes` kosong, sementara `sleep_start_local` & `sleep_end_local` terisi: **230 hari** (`2025-02-02`–`2025-09-24`).

  3. Ketiganya kosong bersamaan: **91 hari** (85 hari beruntun di awal hingga `2025-02-01`, 5 hari tersebar di Feb–Mar 2025, dan 1 hari `2026-10-28`).

- **Keterbatasan klasifikasi mekanisme missingness:** mekanisme MCAR, MAR, atau MNAR **tidak diklaim** karena tidak ada bukti log perangkat/ekspor maupun pengujian formal yang memadai. Secara deskriptif, missingness jelas terstruktur menurut periode kalender (berkelompok/blok).

![Heatmap missingness per bulan](assets/visualizations/temporal-missingness-heatmap.png)

![Jumlah observasi per bulan](assets/visualizations/temporal-observasi-per-bulan.png)

![Persentase kelengkapan per bulan](assets/visualizations/temporal-kelengkapan-per-bulan.png)

### 3. Investigasi Periode Nol Aktivitas (n = 30 Tanggal)

Terdapat tepat **30 tanggal** ketika `step_count == 0` dan `active_time_minutes == 0` secara bersamaan:

- **Distribusi & durasi beruntun:**
  - `2024-11-09` s.d. `2024-12-05`: **27 hari berturut-turut** (22 hari di `2024-11`, 5 hari di `2024-12`).

  - `2025-03-06`: **1 hari tunggal**.

  - `2025-07-06`: **1 hari tunggal**.

  - `2026-01-01`: **1 hari tunggal**.

- **Hubungan dengan missingness tidur:** 29 dari 30 tanggal nol aktivitas memiliki `sleep_duration_minutes` missing (27 hari blok awal 2024 juga missing `sleep_start/end_local`). Pada `2025-03-06` dan `2025-07-06`, timestamp tidur tetap tercatat meski durasi tidur missing. Hanya `2026-01-01` yang memiliki seluruh variabel tidur lengkap.

- **Pola 7 hari sebelum dan sesudah:**
  - Setelah blok 27 hari (`2024-11-09`–`2024-12-05`), median `step_count` 7 hari sesudahnya langsung mencapai 2.197 langkah, menandakan dimulainya pencatatan aktivitas non-nol pada `2024-12-06`.

  - Sekitar `2025-03-06`: median 7 hari sebelum 680 langkah, sesudah 1.058 langkah.

  - Sekitar `2025-07-06`: median 7 hari sebelum 1.311 langkah, sesudah 2.936 langkah.

  - Sekitar `2026-01-01`: median 7 hari sebelum 1.972 langkah, sesudah 1.150 langkah; pencatatan tidur tetap 7/7 sebelum dan sesudah.

- **Interpretasi & batas:** tidak disimpulkan bahwa pengguna tidak melakukan aktivitas fisik. Blok 27 hari di awal dataset konsisten dengan periode sebelum pelacakan aktivitas aktif atau pengisian nilai default 0 pada pipeline, sedangkan 3 kejadian tunggal dapat mencerminkan perangkat tidak dipakai, gangguan sinkronisasi, atau aktivitas sangat rendah—memerlukan verifikasi log sumber.

![Timeline periode nol aktivitas](assets/visualizations/temporal-periode-nol-aktivitas.png)

### 4. Evaluasi Representativitas Data

- **Cakupan tidak merata antarperiode:** 419 observasi `sleep_duration_minutes` hanya mencakup 56,62% rentang kalender dan seluruhnya terkonsentrasi pada `2025-09-25`–`2026-11-18`. Periode `2024Q4`, `2025Q1`, `2025Q2` (0 observasi) dan `2025Q3` (hanya 6 observasi) tidak terwakili.

- **Perubahan statistik deskriptif durasi tidur antarperiode:**
  - Keseluruhan (n=419): mean 408,02 menit, median 420,0, SD 100,54, IQR 140,0.

  - `2025Q4` (n=92): mean 424,13, median 450,0, IQR 120,0.

  - `2026Q1` (n=90): mean 384,56, median 395,0, IQR 165,0.

  - `2026Q2` (n=91): mean 394,95, median 410,0, IQR 110,0.

  - `2026Q3` (n=92): mean 428,58, median 425,0, IQR 140,0.

  - `2026Q4` parsial (n=48): mean 398,96, median 400,0, IQR 137,5.

- **Potensi bias complete-case:** pada 419 tanggal dengan durasi tidur teramati, aktivitas tercatat lebih tinggi dibandingkan 321 tanggal dengan durasi tidur missing (`step_count` median 1.683 vs 1.497; mean 1.865,06 vs 1.680,26; hanya 1 hari nol aktivitas vs 29 hari nol aktivitas pada periode missing).

- **Dampak missingness berkelompok:** analisis yang hanya memakai complete-case (n=419) berisiko bias seleksi temporal dan tidak dapat digeneralisasi ke seluruh rentang 2024–2026. Untuk analisis deret waktu, blok missing 320 hari di awal memutus kesinambungan historis.

### 5. Rekomendasi Periode Analisis Deskriptif

- **Periode kandidat yang direkomendasikan:** **`2025-10-01` s.d. `2026-11-18`** (batas bulan penuh; atau mulai `2025-09-25` untuk mencakup 6 hari awal aktif).

- **Kriteria pemilihan:** kelengkapan >=99% pada seluruh 5 variabel fokus, kontinuitas temporal tinggi (hanya 1 celah 1 hari pada `2026-10-28`), dan terbebas dari blok awal 27 hari nol aktivitas serta blok 320 hari missing target.

- **Jumlah observasi & variabel tersedia (`2025-10-01`–`2026-11-18`):** 414 tanggal kalender, dengan **413 observasi lengkap** (99,76%) untuk `sleep_duration_minutes`, `sleep_start_local`, `sleep_end_local`, `step_count`, dan `active_time_minutes` (hanya 1 tanggal nol aktivitas: `2026-01-01`).

- **Batasan penggunaan:** periode `2024-11-09`–`2025-09-30` **tidak dihapus** dari dataset. Periode rekomendasi hanya berlaku untuk analisis deskriptif pada jendela pengamatan tersebut bagi satu individu, dan **tidak** diklaim mewakili populasi umum maupun kondisi tahun 2024–awal 2025.

### 6. Artefak yang Dihasilkan

- Skrip analisis read-only: `scripts/analyze_temporal_missingness.py`.

- Ringkasan metrik JSON: `docs/assets/visualizations/temporal_missingness_report.json`.

- Visualisasi:
  - `docs/assets/visualizations/temporal-timeline-kelengkapan.png`

  - `docs/assets/visualizations/temporal-missingness-heatmap.png`

  - `docs/assets/visualizations/temporal-observasi-per-bulan.png`

  - `docs/assets/visualizations/temporal-kelengkapan-per-bulan.png`

  - `docs/assets/visualizations/temporal-periode-nol-aktivitas.png`

---

## Penyempurnaan Ruang Lingkup Analisis dan Penetapan Tujuan Penelitian Akhir (2026-11-28)

### 1. Dasar Keputusan dan Ringkasan Fakta Audit

Penetapan ruang lingkup akhir ini didasarkan pada seluruh audit read-only yang telah dilakukan terhadap dataset kanonik `data_processed/samsung_health_merged.csv` dan artefak pipeline terkait.

**Fakta terverifikasi:**

- **Cakupan dataset kanonik:** 740 baris kalender unik (`2024-11-09` s.d. `2026-11-18`) × 12 kolom, 0 duplikasi tanggal, tanpa imputasi.
- **Kelengkapan variabel tidur:** `sleep_duration_minutes` terisi pada **419/740** tanggal (56,62%) dan missing pada **321/740** tanggal (43,38%). Timestamp tidur (`sleep_start_local`, `sleep_end_local`) dan `sleep_interval_minutes` terisi pada **649/740** tanggal (87,70%) dan missing pada **91/740** tanggal (12,30%). Seluruh 419 nilai durasi terisi konsisten dengan `sleep_interval_minutes` dalam toleransi <1 menit (selisih absolut maksimum 0,2852 menit).
- **Kelengkapan variabel aktivitas:** `step_count` dan `active_time_minutes` terisi pada **740/740** tanggal (100%), namun terdapat **30 tanggal nol aktivitas** (`step_count == 0` dan `active_time_minutes == 0`), termasuk blok awal 27 hari berturut-turut (`2024-11-09` s.d. `2024-12-05`).
- **Missingness berkelompok:** 320 dari 321 tanggal missing `sleep_duration_minutes` membentuk blok kontinu di awal rentang (`2024-11-09` s.d. `2025-09-24`). Setelah `2025-09-25`, kelengkapan mencapai >99% dengan hanya 1 celah 1 hari (`2026-10-28`).
- **Status kelayakan temporal dan provenance:** Ekspor mentah `samsunghealth_*` tidak tersedia di workspace. Pemilihan sesi tidur terpanjang per tanggal bangun bersifat **retrospektif**. Batas periode agregasi harian (`day_time`), zona waktu sumber, satuan resmi `active_time_minutes`, dan waktu finalisasi/sinkronisasi aktivitas berstatus **UNKNOWN / NOT VERIFIABLE**. Akibatnya, terdapat **0 pasangan prospektif terverifikasi**, **0 fitur final `ELIGIBLE`**, dan status supervised regression adalah **`BLOCKED`** (0 sampel training disetujui).

### 2. Evaluasi dan Perbandingan Tiga Pendekatan Ruang Lingkup

| Aspek                        | A. Descriptive Data Science                                                                                           | B. Exploratory Relationship Analysis                                                                                   | C. Supervised Regression                                                                                            |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| **Pertanyaan inti**          | Distribusi durasi tidur, pola waktu mulai/bangun, pola aktivitas harian, dan perubahan antarperiode.                  | Asosiasi statistik aktivitas harian dan durasi tidur tercatat (Pearson vs Spearman) serta konsistensinya antarperiode. | Prediksi durasi sesi tidur berikutnya menggunakan informasi yang tersedia sebelum sesi dimulai.                     |
| **Dukungan data saat ini**   | **Didukung penuh** pada tingkat record kalender tercatat.                                                             | **Didukung secara terbatas** sebagai asosiasi non-kausal pada label tanggal yang sama.                                 | **Tidak didukung (`BLOCKED`)**.                                                                                     |
| **Syarat temporal / cutoff** | Tidak memerlukan cutoff prediksi prospektif; cukup transparansi definisi kolom.                                       | Tidak mengklaim urutan sebab-akibat; wajib menegaskan join tanggal sama ≠ aktivitas sebelum tidur.                   | Wajib cutoff operasional pra-sesi, fitur bebas leakage, dan waktu finalisasi terverifikasi (semua belum terpenuhi). |
| **Jumlah observasi valid**   | 740 hari kalender (penuh); 413 hari lengkap pada periode kandidat `2025-10-01`–`2026-11-18`.                            | 419 pasangan lengkap (penuh); 413 pasangan lengkap (periode kandidat).                                                 | **0 sampel prospektif valid** (0 sampel training disetujui).                                                        |
| **Risiko metodologis**       | Bias representativitas jika mengabaikan blok missing awal; kesalahan interpretasi rata-rata linear pada jam sirkular. | Salah tafsir korelasi sebagai kausalitas atau mendahului tidur; sensitivitas terhadap outlier dan distribusi miring.   | Kebocoran data (data leakage) parah, target retrospektif, dan validitas prediksi tidak dapat dibuktikan.            |
| **Keputusan**                | **DIREKOMENDASIKAN (Utama)**                                                                                          | **DIREKOMENDASIKAN (Pendukung, Non-Kausal)**                                                                           | **DITOLAK / TERBLOKIR**                                                                                             |

**Penegasan metodologis untuk Pendekatan B:** Kesamaan label `date` pada `samsung_health_merged.csv` semata-mata merupakan penggabungan berbasis tanggal kalender, **bukan bukti bahwa aktivitas fisik terjadi sebelum sesi tidur dimulai**, dan **tidak membuktikan hubungan kausal**.

### 3. Evaluasi Periode Analisis: Kandidat vs Seluruh Periode

Perbandingan langsung pada `data_processed/samsung_health_merged.csv` (tanpa imputasi dan tanpa menghapus baris):

| Metrik                                                            |      Seluruh Periode (`2024-11-09` – `2026-11-18`) |     Periode Kandidat (`2025-10-01` – `2026-11-18`) |
| ----------------------------------------------------------------- | -----------------------------------------------: | -----------------------------------------------: |
| Jumlah hari kalender                                              |                                              740 |                                              414 |
| Observasi lengkap (6 variabel fokus)                              |                                     419 (56,62%) |                                     413 (99,76%) |
| Missing `sleep_duration_minutes`                                  |                                     321 (43,38%) |                            1 (0,24%, `2026-10-28`) |
| Missing `sleep_start/end_local` & interval                        |                                      91 (12,30%) |                            1 (0,24%, `2026-10-28`) |
| Hari nol aktivitas (`step=0` & `active=0`)                         |                  30 (termasuk blok 27 hari awal) |                                   1 (`2026-01-01`) |
| `sleep_duration_minutes` mean ± SD (menit)                       |                         408,02 ± 100,54 (n=419) |                         407,14 ± 100,23 (n=413) |
| `sleep_duration_minutes` median / IQR (menit)                     |              420,00 / 140,00 (rentang 190–690) |              420,00 / 140,00 (rentang 190–690) |
| `step_count` mean ± SD / median (langkah)                        |          1.784,90 ± 1.431,01 / 1.611,50 (n=740) |          1.874,49 ± 1.434,28 / 1.694,00 (n=414) |
| `active_time_minutes` mean ± SD / median (menit)                  |                   19,09 ± 14,94 / 17,29 (n=740) |                   20,03 ± 14,90 / 18,22 (n=414) |
| Konsistensi timestamp (interval ≤ 0 / maks beda durasi)         |                         0 / 0,2852 menit (n=419) |                         0 / 0,2852 menit (n=413) |
| Korelasi `step_count` vs durasi (Pearson r / Spearman ρ)         | r = -0,1309 (p=0,0073) / ρ = -0,1747 (p=0,0003) | r = -0,1353 (p=0,0059) / ρ = -0,1806 (p=0,0002) |
| Korelasi `active_time_minutes` vs durasi (Pearson r / Spearman ρ) | r = -0,1354 (p=0,0055) / ρ = -0,1738 (p=0,0004) | r = -0,1399 (p=0,0044) / ρ = -0,1793 (p=0,0002) |

**Rekomendasi periode:**

- **Periode utama analisis:** `2025-10-01` s.d. `2026-11-18` (414 hari kalender; 413 observasi lengkap = 99,76%).
- **Alasan pemilihan:** Memenuhi kelengkapan ≥99% pada seluruh variabel tidur dan aktivitas, memiliki kontinuitas temporal tinggi (hanya 1 celah 1 hari), terbebas dari blok 320 hari missing durasi tidur serta blok 27 hari nol aktivitas di awal rekaman, dan menggunakan batas bulan penuh yang bersih untuk perbandingan antarperiode (kuartalan/bulanan).
- **Dampak pengecualian tanggal tidak lengkap:** Pengecualian 1 tanggal tidak lengkap (`2026-10-28`) pada periode kandidat berdampak sangat kecil (0,24%). Enam observasi lengkap pada `2025-09-25`–`2025-09-30` tidak masuk batas bulan penuh, namun perbandingan dengan n=419 menunjukkan distribusi target dan arah/besaran korelasi tetap sangat konsisten.
- **Pelaporan konteks penuh:** Seluruh 740 hari kalender **tetap dipertahankan dalam dataset** dan dilaporkan dalam konteks audit kualitas data serta cakupan temporal; tidak ada baris yang dihapus atau diimputasi.
- **Keterbatasan generalisasi:** Hasil hanya mencerminkan pola rekaman **satu individu** pada jendela Oktober 2025–November 2026, tidak mewakili kondisi akhir 2024–September 2025, dan tidak dapat digeneralisasi ke populasi umum.

### 4. Penetapan Unit Analisis

| Kandidat Unit                                      | Evaluasi dan Konsekuensi                                                                                                                                                                                                                                                                                                                     | Keputusan                               |
| -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| **Hari kalender (record harian terpilih)**         | Sesuai langsung dengan struktur 1 baris per tanggal pada `samsung_health_merged.csv` (1 sesi tidur terpanjang per tanggal bangun + 1 ringkasan aktivitas harian). Konsekuensi: sesi tidur sekunder (maksimal 1 per tanggal pada beberapa hari) tidak dianalisis terpisah, dan atribusi tanggal mengikuti aturan tanggal bangun Asia/Jakarta. | **DIPILIH sebagai unit analisis utama** |
| **Sesi tidur individual**                          | Memerlukan seluruh sesi mentah termasuk sesi sekunder yang saat ini tidak tersimpan sebagai baris terpisah dan tidak memiliki ekspor mentah untuk verifikasi ulang.                                                                                                                                                                          | Tidak dipilih                           |
| **Pasangan aktivitas dan sesi tidur (prospektif)** | Memerlukan bukti urutan waktu aktivitas mendahului tidur dan waktu finalisasi agregasi. Saat ini 0 pasangan lolos verifikasi temporal.                                                                                                                                                                                                       | **Tidak dipilih / Terblokir**           |

Seluruh analisis pada penelitian ini menggunakan **unit observasi hari kalender (record harian terpilih)** secara konsisten dan tidak mencampurkannya dengan unit sesi tidur mentah maupun pasangan prediktif prospektif.

### 5. Rekomendasi Metode Analisis

**Metode yang layak dilakukan:**

1. **Statistik deskriptif:** Ukuran pemusatan dan penyebaran (mean, SD, median, IQR, minimum–maksimum) untuk durasi tidur tercatat dan aktivitas harian; pendekatan sirkular/distribusi histogram untuk waktu mulai (`bedtime_hour`) dan bangun tidur (`wake_hour`).
2. **Visualisasi eksploratif:** Distribusi (histogram/boxplot), tren temporal bulanan/kuartalan, perbandingan hari kerja vs akhir pekan, serta scatter plot asosiasi deskriptif.
3. **Analisis asosiasi eksploratif (Pearson dan Spearman):** Membandingkan korelasi linear (Pearson) dan monotonik berbasis peringkat (Spearman) antara `step_count` / `active_time_minutes` dan `sleep_duration_minutes` pada periode kandidat (n=413) serta uji konsistensi pada seluruh observasi lengkap (n=419), tanpa klaim kausalitas.
4. **Analisis perbandingan antarperiode:** Perbandingan deskriptif antar kuartal (`2025Q4` s.d. `2026Q4` parsial) dan antar hari dalam minggu.

**Metode yang tidak direkomendasikan / terblokir:**

- **Supervised Regression:** **TERBLOKIR (`BLOCKED`)** hingga ekspor mentah, definisi cutoff operasional pra-sesi, semantik batas hari/finalisasi aktivitas, dan target non-retrospektif terverifikasi.
- **K-Means Clustering:** **TIDAK DIREKOMENDASIKAN** pada tahap ini karena tidak ada pertanyaan segmentasi yang mendesak/disepakati serta masih terdapat keterbatasan semantik pada fitur aktivitas (`active_time_minutes` konversi empiris, batas hari belum terverifikasi).

### 6. Rumusan Tujuan dan Pertanyaan Penelitian Akhir

- **Judul Penelitian:** _Analisis Deskriptif dan Eksploratif Pola Durasi Tidur serta Aktivitas Harian Berbasis Data Rekaman Samsung Health (Periode Oktober 2025–November 2026)_
- **Latar Belakang Singkat:** Aplikasi kesehatan pada smartphone seperti Samsung Health menghasilkan rekaman longitudinal tidur dan aktivitas harian yang berpotensi menggambarkan kebiasaan individu. Namun, audit menyeluruh terhadap dataset Samsung Health lokal (740 hari kalender) menunjukkan adanya missingness berkelompok pada awal periode (320 hari), ketiadaan ekspor mentah untuk verifikasi provenance, serta ketidakpastian batas waktu agregasi dan finalisasi aktivitas yang memblokir pemodelan prediksi prospektif. Oleh karena itu, pendekatan yang paling valid secara ilmiah adalah analisis deskriptif dan eksploratif yang transparan terhadap batas data pada periode pengamatan dengan kelengkapan tinggi (`2025-10-01` s.d. `2026-11-18`).
- **Rumusan Masalah:**
  1. Bagaimana distribusi durasi tidur tercatat serta pola waktu mulai dan bangun tidur pada periode pengamatan `2025-10-01` s.d. `2026-11-18`?
  2. Bagaimana pola aktivitas harian (`step_count` dan `active_time_minutes`) serta variasi pola tidur dan aktivitas antar hari dalam minggu dan antar kuartal?
  3. Bagaimana hubungan statistik (Pearson dan Spearman) antara aktivitas harian dan durasi tidur tercatat pada tanggal kalender yang sama, serta sejauh mana konsistensinya dibandingkan seluruh periode pengamatan?
- **Tujuan Penelitian:**
  1. Mendeskripsikan karakteristik distribusi durasi tidur, waktu mulai tidur, waktu bangun tidur, dan aktivitas harian pada periode pengamatan utama (`2025-10-01` s.d. `2026-11-18`).
  2. Mengidentifikasi variasi pola deskriptif tidur dan aktivitas antar hari dalam minggu (hari kerja vs akhir pekan) serta antar periode kuartalan.
  3. Mengevaluasi asosiasi statistik non-kausal antara aktivitas harian dan durasi tidur tercatat menggunakan korelasi Pearson dan Spearman serta menguji konsistensinya terhadap seluruh observasi lengkap.
- **Variabel Penelitian (Unit: Hari Kalender Terpilih):**
  - Identitas waktu: `date`, `day_of_week`, `is_weekend`.
  - Variabel tidur tercatat: `sleep_duration_minutes` (menit kandidat), `sleep_interval_minutes` (pembanding), `sleep_start_local`, `sleep_end_local`, `bedtime_hour`, `wake_hour`, `secondary_sleep_session_count`.
  - Variabel aktivitas harian tercatat: `step_count` (langkah), `active_time_minutes` (menit konversi empiris `active_time / 60000`).
- **Metode Analisis:** Statistik deskriptif (parametrik dan non-parametrik), visualisasi eksploratif, perbandingan antarperiode (kuartal dan hari dalam minggu), serta analisis korelasi Pearson dan Spearman pada pasangan lengkap tanpa imputasi.
- **Batasan Penelitian:**
  1. Data berasal dari satu individu; hasil tidak dapat digeneralisasi ke populasi umum.
  2. Periode utama `2025-10-01`–`2026-11-18` tidak merepresentasikan kondisi akhir 2024–September 2025 yang memiliki missingness tinggi.
  3. `sleep_duration_minutes` merupakan durasi interval tercatat dari sesi terpanjang terpilih per tanggal bangun, bukan ukuran tidur fisiologis tervalidasi klinis.
  4. Satuan `active_time_minutes` merupakan konversi empiris dan batas periode agregasi harian (`day_time`) belum dapat diverifikasi ulang tanpa ekspor mentah.
  5. Penelitian ini **tidak melakukan prediksi durasi tidur** dan **tidak menyimpulkan hubungan kausal** antara aktivitas dan tidur.

---

## Focused Descriptive & Exploratory Analysis Implementation (Periode Utama: 2025-10-01 s.d. 2026-11-18)

Bagian ini mendokumentasikan implementasi analisis deskriptif dan eksploratif sesuai ruang lingkup penelitian yang telah disetujui pada bagian _Analytical Scope Refinement_.

- **Judul Penelitian:** _Analisis Deskriptif dan Eksploratif Pola Durasi Tidur serta Aktivitas Harian Berbasis Data Rekaman Samsung Health (Periode Oktober 2025–November 2026)_

- **Dataset Kanonik (Read-Only):** `data_processed/samsung_health_merged.csv` (SHA-256: `FAB3EBC8A5AF6A1211DDA65BC2563FC13D5B8DA88213F2931A03BF541650332E`, tidak dimodifikasi).

- **Periode Analisis Utama:** `2025-10-01` s.d. `2026-11-18` (414 hari kalender).

- **Periode Perbandingan Sensitivitas:** Seluruh periode dataset, `2024-11-09` s.d. `2026-11-18` (740 hari kalender).

- **Skrip Reproduksibel:** `scripts/focused_descriptive_analysis.py`

- **Versi Library:** Python `3.11.9`, pandas `3.0.3`, numpy `2.4.6`, scipy `1.17.1`, matplotlib `3.10.8`.

### 1. Metodologi dan Rumus

1. **Statistik Deskriptif Linear:**
   - Rata-rata sampel ($\bar{x} = \frac{1}{n}\sum x_i$), simpangan baku sampel ($s = \sqrt{\frac{1}{n-1}\sum (x_i - \bar{x})^2}$), median ($Q_2$), kuartil ($Q_1, Q_3$), rentang interkuartil ($\text{IQR} = Q_3 - Q_1$), minimum, dan maksimum.

   - Penandaan outlier deskriptif menggunakan aturan pagar Tukey: $x < Q_1 - 1.5 \times \text{IQR}$ atau $x > Q_3 + 1.5 \times \text{IQR}$. **Tidak ada outlier yang dihapus dan tidak ada imputasi yang dilakukan.**

2. **Statistik Sirkular untuk Waktu Jam (`bedtime_hour` dan `wake_hour`):**
   - Mengingat jam dalam sehari bersifat melingkar (24 jam) dan waktu mulai tidur sering melintasi tengah malam (00:00), setiap jam $h \in [0, 24)$ dikonversi ke sudut $\theta = 2\pi h / 24$.

   - _Circular Mean:_ $\bar{\theta} = \text{atan2}(\frac{1}{n}\sum \sin \theta_i, \frac{1}{n}\sum \cos \theta_i) \pmod{2\pi}$, dikonversi kembali ke jam $\bar{h} = 24\bar{\theta}/(2\pi)$.

   - _Mean Resultant Length:_ $R = \sqrt{(\frac{1}{n}\sum \cos \theta_i)^2 + (\frac{1}{n}\sum \sin \theta_i)^2} \in [0, 1]$.

   - _Circular Standard Deviation:_ $s_{\text{circ}} = \frac{24}{2\pi}\sqrt{-2 \ln R}$ (dalam jam).

   - Untuk kuartil dan median `bedtime_hour`, digunakan representasi skala kontinu melintasi tengah malam (_shifted midnight_: jam $< 12$ ditambah 24) agar urutan waktu tidur malam terjaga.

3. **Analisis Asosiasi Eksploratif:**
   - Korelasi Pearson ($r$) dan Korelasi Spearman ($\rho$) dihitung hanya pada **pasangan observasi lengkap (_complete pairs_)** tanpa imputasi.

---

### 2. Statistik Deskriptif Periode Utama (`2025-10-01` s.d. `2026-11-18`)

#### Tabel 1. Statistik Deskriptif Variabel Tidur (Periode Utama)

| Variabel | n Valid | Mean | SD | Min | Q1 | Median | Q3 | IQR | Max | Outlier IQR |

| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |

| `sleep_duration_minutes` (menit kandidat) | 413 | 407,14 | 100,23 | 190,0 | 340,0 | 420,0 | 480,0 | 140,0 | 690,0 | 0 |

| `sleep_interval_minutes` (menit start–end) | 413 | 407,14 | 100,23 | 190,0 | 340,0 | 420,0 | 480,0 | 140,0 | 690,0 | 0 |

**Statistik Sirkular Waktu Tidur dan Bangun (`n = 413`):**

- **`bedtime_hour` (skala _shifted midnight_):** Circular Mean = **23:26** (`23,43` jam), $R = 0,8844$, Circular SD = `1,89` jam; Median = **23:10**, Q1 = **22:10**, Q3 = **00:30**, IQR = `2,33` jam.

- **`wake_hour` (skala 24 jam):** Circular Mean = **06:15** (`6,25` jam), $R = 0,9272$, Circular SD = `1,48` jam; Median = **06:00**, Q1 = **05:40**, Q3 = **06:40**, IQR = `1,00` jam.

#### Tabel 2. Statistik Deskriptif Variabel Aktivitas Harian (Periode Utama)

| Variabel | n Valid | Mean | SD | Min | Q1 | Median | Q3 | IQR | Max | Nilai Nol | Outlier IQR (Atas) |

| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |

| `step_count` (langkah) | 414 | 1.874,49 | 1.434,28 | 0,0 | 880,0 | 1.694,0 | 2.483,5 | 1.603,5 | 9.887,0 | 1 (0,24%) | 16 (> 4.888,75) |

| `active_time_minutes` (menit kandidat\*) | 414 | 20,03 | 14,90 | 0,0 | 9,30 | 18,22 | 26,58 | 17,28 | 93,61 | 1 (0,24%) | 16 (> 52,50) |

_\*Catatan: Satuan `active_time_minutes` merupakan hasil konversi empiris dan batas periode agregasi harian aktivitas belum terverifikasi dari ekspor mentah._

---

### 3. Analisis Pola Tidur & Aktivitas: Hari Kerja vs Akhir Pekan serta Kuartalan

#### Tabel 3. Perbandingan Hari Kerja dan Akhir Pekan (Periode Utama)

| Kelompok Hari | Total Hari | Sleep n | Sleep Mean ± SD (menit) | Sleep Median (IQR) | Bedtime Circ. Mean | Wake Circ. Mean | Step n | Step Mean | Step Median (IQR) | Active Mean | Active Median (IQR) |

| --- | ---: | ---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |

| Hari Kerja (Senin–Jumat) | 296 | 295 | 398,88 ± 98,20 | 400,0 (140,0) | 23:16 | 05:56 | 296 | 2.057,57 | 1.877,0 (1.292,5) | 22,09 | 20,02 (13,82) |

| Akhir Pekan (Sabtu–Minggu) | 118 | 118 | 427,78 ± 102,68 | 440,0 (115,0) | 23:53 | 07:07 | 118 | 1.415,24 | 447,0 (1.748,25) | 14,86 | 4,97 (19,04) |

**Pola per Hari dalam Minggu (`reports/focused_analysis/table_4_by_day_of_week.csv`):**

- Durasi tidur rata-rata terendah tercatat pada **Senin** (`360,69 ± 104,28` menit, median `350,0`, `n = 59`) dengan circular mean waktu mulai tidur `23:57` dan bangun `05:59`.

- Durasi tidur rata-rata tertinggi tercatat pada **Sabtu** (`433,44 ± 114,58` menit, median `440,0`, `n = 59`) dan **Minggu** (`422,12 ± 89,85` menit, median `430,0`, `n = 59`), dengan waktu bangun lebih siang (`06:42` dan `07:33`).

- Aktivitas tertinggi tercatat pada **Jumat** (`step_count` mean `2.183,02`, median `2.076,0`) dan terendah pada **Minggu** (mean `1.158,54`, median `412,0`).

#### Tabel 4. Perbandingan Antar Kuartal (Periode Utama)

| Kuartal | Total Hari | Sleep n | Sleep Mean ± SD (menit) | Sleep Median (IQR) | Step Mean | Step Median (IQR) | Active Mean | Active Median (IQR) | Hari Nol Langkah |

| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |

| `2025Q4` | 92 | 92 | 424,13 ± 101,71 | 450,0 (120,0) | 1.418,08 | 1.153,0 (1.046,75) | 15,27 | 12,53 (11,58) | 0 |

| `2026Q1` | 90 | 90 | 384,56 ± 115,38 | 395,0 (165,0) | 1.625,72 | 1.365,0 (1.294,25) | 17,34 | 15,02 (13,93) | 1 |

| `2026Q2` | 91 | 91 | 394,95 ± 87,88 | 410,0 (110,0) | 2.251,75 | 2.117,0 (1.651,50) | 23,74 | 22,28 (18,15) | 0 |

| `2026Q3` | 92 | 92 | 428,58 ± 91,42 | 425,0 (140,0) | 1.965,68 | 1.857,0 (1.669,50) | 21,06 | 19,69 (17,81) | 0 |

| `2026Q4` (parsial s.d. 18 Nov) | 49 | 48 | 398,96 ± 95,14 | 400,0 (137,5) | 2.316,51 | 2.232,0 (1.295,00) | 25,04 | 24,45 (14,89) | 0 |

---

### 4. Analisis Hubungan Eksploratif & Perbandingan Sensitivitas

#### Tabel 5. Perbandingan Korelasi Periode Utama vs Seluruh Periode (Complete Pairs)

| Pasangan Variabel | Periode | n Pasangan Lengkap | Pearson $r$ | $p$-value Pearson | Spearman $\rho$ | $p$-value Spearman |

| --- | --- | ---: | ---: | ---: | ---: | ---: |

| `step_count` vs `sleep_duration_minutes` | Periode Utama (`2025-10-01`–`2026-11-18`) | 413 | -0,1353 | 0,0059 | -0,1806 | 0,0002 |

| `step_count` vs `sleep_duration_minutes` | Seluruh Periode (`2024-11-09`–`2026-11-18`) | 419 | -0,1309 | 0,0073 | -0,1747 | 0,0003 |

| `active_time_minutes` vs `sleep_duration_minutes` | Periode Utama (`2025-10-01`–`2026-11-18`) | 413 | -0,1399 | 0,0044 | -0,1793 | 0,0002 |

| `active_time_minutes` vs `sleep_duration_minutes` | Seluruh Periode (`2024-11-09`–`2026-11-18`) | 419 | -0,1354 | 0,0055 | -0,1738 | 0,0004 |

| `step_count` vs `active_time_minutes` | Periode Utama (`2025-10-01`–`2026-11-18`) | 414 | 0,9968 | < 0,0001 | 0,9992 | < 0,0001 |

| `step_count` vs `active_time_minutes` | Seluruh Periode (`2024-11-09`–`2026-11-18`) | 740 | 0,9975 | < 0,0001 | 0,9993 | < 0,0001 |

---

### 5. Pemisahan Fakta Statistik, Interpretasi, dan Keterbatasan

- **Fakta Statistik:**
  1. Pada periode utama (`n = 413`), durasi tidur tercatat memiliki mean `407,14` menit (~6 jam 47 menit) dan median `420,0` menit (7 jam), tanpa outlier IQR.

  2. Waktu bangun tidur lebih terkonsentrasi ($R = 0,9272$, Circular SD = `1,48` jam, IQR = `1,00` jam) dibandingkan waktu mulai tidur ($R = 0,8844$, Circular SD = `1,89` jam, IQR = `2,33` jam).

  3. Pada akhir pekan, median durasi tidur lebih tinggi 40 menit dibandingkan hari kerja (`440,0` vs `400,0` menit), sedangkan median `step_count` akhir pekan jauh lebih rendah (`447,0` vs `1.877,0` langkah).

  4. `step_count` dan `active_time_minutes` berkorelasi sangat kuat hampir linear sempurna ($r = 0,9968$, $\rho = 0,9992$, `n = 414`).

  5. Korelasi antara aktivitas (`step_count` dan `active_time_minutes`) dengan `sleep_duration_minutes` pada tanggal kalender sama bernilai **negatif lemah** ($r \approx -0,135$ hingga $-0,140$; $\rho \approx -0,179$ hingga $-0,181$), dan **konsisten arah serta kekuatannya** ketika dibandingkan dengan seluruh periode (`n = 419`, $r \approx -0,131$ hingga $-0,135$; $\rho \approx -0,174$ hingga $-0,175$).

- **Interpretasi Deskriptif (Non-Kausal):**
  1. Pola tidur individu menunjukkan keteraturan waktu bangun yang lebih tinggi pada hari kerja (sekitar 05:56) dibandingkan akhir pekan (sekitar 07:07), sementara durasi tidur pada Senin cenderung paling pendek karena waktu mulai tidur Minggu malam yang lebih larut (23:57) berhadapan dengan waktu bangun hari kerja.

  2. Asosiasi negatif lemah antara aktivitas harian dan durasi tidur pada tanggal kalender sama kemungkinan besar mencerminkan struktur rutinitas hari kerja vs akhir pekan (hari kerja memiliki aktivitas lebih tinggi dan durasi tidur lebih pendek, sedangkan akhir pekan sebaliknya), **bukan** bukti bahwa aktivitas fisik mengurangi tidur.

- **Keterbatasan Penelitian:**
  1. **Urutan Temporal Tidak Terverifikasi:** Tanggal pada baris dataset merujuk pada tanggal bangun tidur (`sleep_end_local`), sedangkan aktivitas harian (`step_count`, `active_time_minutes`) merupakan agregasi harian pada tanggal yang sama. Dengan demikian, tidak dapat diasumsikan bahwa aktivitas terjadi _sebelum_ sesi tidur tersebut.

  2. **Semantik & Satuan Aktivitas:** Satuan `active_time_minutes` dan batas periode agregasi harian (`day_time`) belum terverifikasi ulang dari ekspor mentah.

  3. **Bukan Ukuran Klinis & Sampel Tunggal ($N = 1$):** Data berasal dari satu pengguna aplikasi Samsung Health di smartphone sehingga tidak dapat digeneralisasi ke populasi umum dan tidak merepresentasikan pengukuran tidur fisiologis klinis.

  4. **Non-Prediktif & Non-Kausal:** Analisis ini murni deskriptif dan eksploratif; tidak ada pemodelan regresi terawasi, klastering, ataupun klaim kausalitas.

---

### 6. Daftar Artefak, Tabel, dan Visualisasi

- **Skrip:** `scripts/focused_descriptive_analysis.py`

- **Ringkasan JSON:** `reports/focused_analysis/focused_analysis_summary.json`

- **Tabel CSV:**
  - `reports/focused_analysis/table_1_sleep_descriptive.csv`

  - `reports/focused_analysis/table_2_activity_descriptive.csv`

  - `reports/focused_analysis/table_3_weekday_vs_weekend.csv`

  - `reports/focused_analysis/table_4_by_day_of_week.csv`

  - `reports/focused_analysis/table_5_quarterly_comparison.csv`

  - `reports/focused_analysis/table_6_monthly_trends.csv`

  - `reports/focused_analysis/table_7_correlation_sensitivity.csv`

- **Visualisasi (`docs/assets/visualizations/`):**
  1. `fokus-histogram-durasi-tidur.png`

  2. `fokus-boxplot-durasi-tidur.png`

  3. `fokus-distribusi-waktu-tidur-bangun.png`

  4. `fokus-tidur-hari-minggu.png`

  5. `fokus-perbandingan-weekday-weekend.png`

  6. `fokus-tren-tidur-bulanan-kuartalan.png`

  7. `fokus-distribusi-step-count.png`

  8. `fokus-distribusi-active-time.png`

  9. `fokus-tren-aktivitas-bulanan.png`

  10. `fokus-scatter-aktivitas-tidur.png`

  11. `fokus-heatmap-korelasi.png`

---

## Final Report Alignment & Consistency Review

Tanggal Audit: 2026-11-28

### 1. File Laporan yang Diperiksa

- **Status Laporan UAS Utama (.docx / .pdf / .md):** **Belum ditemukan** di dalam repositori proyek (D:\KULIAH\S2\SEMESTER-2\Data Science\uas-tasya-ds). Tidak ada berkas .docx sama sekali, dan satu-satunya berkas .pdf yang ditemukan adalah materi presentasi rencana awal (presentations/PPT-PlanUAS-DS.pdf). Sesuai ketentuan audit, dokumen pengganti **tidak** dibuat tanpa persetujuan pengguna.

- **Dokumen Pendukung & Referensi yang Diperiksa:**
  - docs/PROJECT_DOCUMENTATION.md

  - presentations/narasi_presentasi.md (beserta keberadaan presentations/PPT-PlanUAS-DS.pptx dan presentations/PPT-PlanUAS-DS.pdf)

  - reports/focused_analysis/focused_analysis_summary.json

  - reports/focused_analysis/table_1_sleep_descriptive.csv s.d. table_7_correlation_sensitivity.csv

  - 11 visualisasi docs/assets/visualizations/fokus-\*.png

  - data_processed/samsung_health_merged.csv

### 2. Bagian yang Tidak Konsisten

1. **Ketiadaan Dokumen Laporan UAS Utama:** Belum ada naskah laporan UAS final di dalam repositori untuk diselaraskan secara langsung.

2. **Materi Presentasi Rencana Awal (presentations/narasi_presentasi.md, PPT-PlanUAS-DS.pptx, PPT-PlanUAS-DS.pdf):** Masih mencerminkan ruang lingkup rencana awal (_supervised regression_ untuk memprediksi durasi tidur dengan Linear Regression dan Random Forest Regressor), bukan ruang lingkup penelitian akhir (_Focused Descriptive & Exploratory Analysis_ pada periode utama 2025-10-01 s.d. 2026-11-18). Tidak diubah pada audit ini karena merupakan arsip presentasi rencana awal dan memerlukan konfirmasi pengguna sebelum dimodifikasi.

### 3. Angka yang Diverifikasi

Seluruh angka kunci diverifikasi silang antara reports/focused_analysis/focused_analysis_summary.json, 7 tabel CSV di reports/focused_analysis/, dan perhitungan ulang langsung terhadap data_processed/samsung_health_merged.csv (format tanggal dd/mm/yyyy):

- **Periode Utama (2025-10-01 s.d. 2026-11-18):**
  - Hari kalender: 414; observasi durasi tidur: n = 413; observasi aktivitas: n = 414.

  - Durasi tidur (sleep_duration_minutes): mean 407,14 menit; median 420,00 menit; SD 100,23 menit; min 190,0 menit; max 690,0 menit; Q1 340,0 menit; Q3 480,0 menit; IQR 140,0 menit; outlier IQR 0.

  - step_count: mean 1.874,49; median 1.694,00; SD 1.434,28; Q1 880,0; Q3 2.483,5; IQR 1.603,5; outlier atas 16; nilai nol 1 (0,24%).

  - active_time_minutes: mean 20,03; median 18,22; SD 14,90; Q1 9,30; Q3 26,58; IQR 17,28; outlier atas 16; nilai nol 1 (0,24%).

- **Pola Tidur & Perbandingan Temporal:**
  - Circular mean waktu tidur: 23:26 (R = 0,8844, circular SD 1,89 jam); circular mean waktu bangun: 06:15 (R = 0,9272, circular SD 1,48 jam).

  - Hari kerja (n = 295 tidur): mean 398,88 menit, median 400,0 menit. Akhir pekan (n = 118 tidur): mean 427,78 menit, median 440,0 menit.

  - Hari dalam minggu: mean tidur terendah pada Senin (360,69 menit, n = 59) dan tertinggi pada Sabtu (433,44 menit, n = 59).

  - Kuartalan: 2025Q4 (n = 92, mean 424,13), 2026Q1 (n = 90, mean 384,56), 2026Q2 (n = 91, mean 394,95), 2026Q3 (n = 92, mean 428,58), 2026Q4 parsial (49 hari kalender, n = 48 tidur, mean 398,96).

- **Korelasi (Periode Utama vs Seluruh Periode):**
  - Periode utama (n = 413): step_count vs sleep_duration_minutes Pearson r = -0,1353 (p = 0,0059), Spearman rho = -0,1806 (p = 0,0002); active_time_minutes vs sleep_duration_minutes Pearson r = -0,1399 (p = 0,0044), Spearman rho = -0,1793 (p = 0,0002).

  - Seluruh periode (n = 419): step_count vs sleep_duration_minutes Pearson r = -0,1309 (p = 0,0073), Spearman rho = -0,1747 (p = 0,0003); active_time_minutes vs sleep_duration_minutes Pearson r = -0,1354 (p = 0,0055), Spearman rho = -0,1738 (p = 0,0004).

### 4. Koreksi yang Dilakukan

- Tidak ada koreksi pada laporan UAS utama karena berkas laporan utama belum tersedia di repositori.

- Tidak ada koreksi pada angka analisis karena seluruh nilai pada focused_analysis_summary.json dan 7 tabel CSV cocok 100% dengan perhitungan ulang langsung dari dataset kanonik.

- Menambahkan bagian dokumentasi audit ini ke docs/PROJECT_DOCUMENTATION.md dengan metode append.

### 5. Visualisasi dan Tabel yang Diperiksa

- **Tabel (reports/focused_analysis/):** 7 dari 7 berkas CSV (table_1_sleep_descriptive.csv s.d. table_7_correlation_sensitivity.csv) tersedia, tidak kosong, dan konsisten dengan focused_analysis_summary.json.

- **Visualisasi (docs/assets/visualizations/):** 11 dari 11 berkas fokus-_.png tersedia dan tidak kosong. Di direktori yang sama juga masih terdapat visualisasi lama berawalan audit-_, deskriptif-_, temporal-_, dan visualisasi awal lainnya; saat penyusunan laporan UAS utama, hanya visualisasi fokus-\*.png yang boleh dirujuk sebagai hasil analisis akhir.

### 6. Keterbatasan yang Masih Tersisa

- Dokumen laporan UAS utama belum ditemukan di repositori sehingga audit teks naratif, nomor tabel/gambar, dan daftar pustaka pada laporan akhir belum dapat dieksekusi.

- Materi presentasi (presentations/narasi_presentasi.md, PPT-PlanUAS-DS.pptx, PPT-PlanUAS-DS.pdf) masih memuat narasi rencana regresi terawasi.

- Seluruh keterbatasan metodologis tetap berlaku: sampel tunggal (N = 1), rekaman aplikasi Samsung Health di smartphone (bukan laboratorium klinis), konsistensi aritmetis interval tidak membuktikan validitas fisiologis, satuan dan batas waktu agregasi active_time_minutes belum terverifikasi resmi, potensi bias seleksi periode utama, korelasi tidak membuktikan kausalitas maupun urutan temporal pada tanggal kalender yang sama, dan hasil tidak dapat digunakan untuk diagnosis/rekomendasi medis.

### 7. File yang Diubah dan Tidak Diubah

- **Diubah:** docs/PROJECT_DOCUMENTATION.md (append bagian audit ini saja).

- **Tidak Diubah:** data_processed/samsung_health_merged.csv, notebooks/samsung_health_modeling.ipynb, scripts/focused_descriptive_analysis.py, seluruh isi reports/focused_analysis/, seluruh visualisasi docs/assets/visualizations/, serta berkas presentasi di presentations/.

### 8. Status Integritas Dataset

- data_processed/samsung_health_merged.csv SHA-256 sebelum dan sesudah audit: FAB3EBC8A5AF6A1211DDA65BC2563FC13D5B8DA88213F2931A03BF541650332E (identik dengan metadata.source_sha256 di focused_analysis_summary.json).

- notebooks/samsung_health_modeling.ipynb SHA-256: B1F106567BCEE3F27C60439F483C7CEC3C29ACCAC5F4DFBE720911EF162D3140 (tidak diubah).

- scripts/focused_descriptive_analysis.py SHA-256: DE6E5909B2E4BA9F5D8A43B60DEDDF45E925FD650ACB4F1B0294B79BFBCFDF9F (tidak diubah).

---

## Final UAS Report Validation Against Main Notebook

**Tanggal Audit:** 2026-11-28  
**Objek Audit:** `reports/Laporan_UAS_DS_Samsung_Health_Final.docx` terhadap notebook utama `notebooks/samsung_health_modeling.ipynb`, `reports/Template_Laporan_UAS DS Ganjil 2627.docx`, `scripts/`, `reports/focused_analysis/`, `docs/assets/visualizations/`, dan `docs/PROJECT_DOCUMENTATION.md`.  
**Status Akhir:** **PASS WITH ISSUES**

### 1. Pemeriksaan Menyeluruh Notebook Utama (`notebooks/samsung_health_modeling.ipynb`)

Seluruh 13 cell pada `notebooks/samsung_health_modeling.ipynb` (8 Markdown cells dan 5 Code cells, dengan `execution_count` 6–10) telah diperiksa secara langsung beserta kode dan output-nya:

- **Cell 00–02 (Markdown):** Ringkasan, Business Understanding & metode, serta setup lokal/Google Colab. Menjelaskan bahwa pelatihan model regresi (`DummyRegressor`, `LinearRegression`, `RandomForestRegressor`) untuk memprediksi `sleep_duration_minutes` sesi berikutnya **ditunda (BLOCKED)** karena 4 penghambat kontrak data.
- **Cell 03 (Code, exec=6):** Setup path (`data_processed/samsung_health_merged.csv`, `artifacts/modeling`, `reports/model_evaluation.md`).
- **Cell 04–05 (Markdown + Code, exec=7):** Data Understanding & audit menggunakan `src.modeling.readiness.load_candidate` dan `src.modeling.eda.write_diagnostics`. Output: `status='BLOCKED'`, `rows=740`, `columns=12`, `five_source_fields_complete=419`, `retrospective_complete_pairs=419`, `effective_training_samples=0`, missing `sleep_duration_minutes=321`, `sleep_start_local/sleep_end_local=91`, serta 4 blocker resmi.
- **Cell 06–07 (Markdown + Code, exec=8):** EDA pada **seluruh periode (740 hari / 419 tidur)**: `sleep_duration_minutes` (mean 408,02; SD 100,54; median 420,0; IQR outlier 0), `step_count` (mean 1784,90; median 1611,5; IQR outlier 24), `active_time_minutes` (mean 19,09; median 17,29; IQR outlier 24), tabel `day_patterns.csv`, dan 5 visualisasi di `artifacts/modeling/`.
- **Cell 08–09 (Markdown + Code, exec=9):** Modeling — spesifikasi dan gate menggunakan `src.modeling.models.model_specs()` (`DummyRegressor`, `LinearRegression`, `RandomForestRegressor` dibuat namun **tidak di-fit**) dan `require_ready(audit)` yang memicu `ValueError: Training disabled...`, dengan `assert audit["train_samples"] == audit["test_samples"] == 0`.
- **Cell 10–11 (Markdown + Code, exec=10):** Evaluation dan temuan — menampilkan `reports/model_evaluation.md`, memverifikasi `Sampel efektif untuk pelatihan: **0` dan seluruh pipeline belum di-fit (`not hasattr(p.named_steps["imputer"], "statistics_")`). K-Means ditunda (tanpa perhitungan silhouette).
- **Cell 12 (Markdown):** Takeaways dan Deployment — tindak lanjut verifikasi sumber/satuan, keterbatasan N = 1, dan larangan klaim klinis.

### 2. Pemetaan 10 Bab Laporan terhadap Tahapan Notebook Utama

| Bab Laporan DOCX                     | Tahapan di `samsung_health_modeling.ipynb`                                                               | Kesesuaian Representasi                                                                                                                                                               |
| :----------------------------------- | :------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| BAB 1. Business Understanding        | Cell 00–01 (tujuan awal prediksi regresi yang ditunda)                                                 | Parsial — laporan langsung menetapkan pendekatan deskriptif-eksploratif tanpa menjelaskan sejarah rencana regresi di notebook.                                                      |
| BAB 2. Mengumpulkan Data             | Cell 03–05 (`samsung_health_merged.csv`, 740×12)                                                      | Sesuai pada dataset kanonik dan keterbatasan provenance.                                                                                                                              |
| BAB 3. Menelaah Data                 | Cell 06–07 (EDA 740 baris / 419 tidur)                                                                 | Berbeda cakupan — laporan menyajikan EDA periode utama (414 baris / 413 tidur) dari `focused_descriptive_analysis.py`, tidak merujuk EDA notebook.                                  |
| BAB 4. Memvalidasi Data              | Cell 04–05 (audit missingness & 4 blocker)                                                             | Sesuai pada angka missingness (321 tidur, 91 timestamp), namun 4 blocker spesifik gate notebook tidak dikutip langsung.                                                               |
| BAB 5. Menentukan Objek Data         | Tidak ada filter periode utama di notebook                                                               | Berasal dari `focused_descriptive_analysis.py` (414 hari utama vs 740 seluruh periode).                                                                                               |
| BAB 6. Membersihkan Data             | Cell 05–06 (non-destruktif, tanpa imputasi, tanpa hapus outlier)                                       | Sesuai secara prinsip, namun tidak menyebut `load_candidate` / `cleaning_report.md: False` di notebook.                                                                               |
| BAB 7. Mengkonstruksi Data           | Cell 08 (kandidat fitur sin/cos untuk modeling yang belum disahkan)                                      | Berasal dari `focused_descriptive_analysis.py` (statistik sirkular & agregasi kalender).                                                                                              |
| BAB 8. Menentukan Label Data         | Cell 01, 05, 08 (`sleep_duration_minutes` kandidat target, `effective_training_samples=0`)               | Sesuai keputusan tidak melabeli kelas, namun tidak merujuk mekanisme audit target di notebook.                                                                                        |
| BAB 9. Membangun Model               | Cell 08–09 (`model_specs()`: Dummy, LinearRegression, RandomForest tidak di-fit; gate `require_ready`) | **Kesenjangan utama** — laporan tidak menyebutkan sama sekali keberadaan `samsung_health_modeling.ipynb`, 3 pipeline regresi yang dirancang namun diblokir, maupun `src/modeling/`. |
| BAB 10. Mengevaluasi Hasil Pemodelan | Cell 10–12 (`reports/model_evaluation.md`, 0 model dilatih, tanpa MAE/RMSE/R²/silhouette)             | Sesuai dalam tidak mengklaim metrik ML palsu; seluruh evaluasi berasal dari `focused_descriptive_analysis.py`, tanpa merujuk output diagnostik notebook.                              |

### 3. Daftar Ketidaksesuaian yang Ditemukan

1. **Absennya Representasi Notebook Utama di Laporan DOCX (Major):** Kata kunci `notebook`, `ipynb`, `DummyRegressor`, `LinearRegression`, `RandomForest`, `src/modeling`, `artifacts/modeling`, dan `model_evaluation.md` muncul **0 kali** di `Laporan_UAS_DS_Samsung_Health_Final.docx` (terutama BAB 1, BAB 6–10). Laporan hanya merangkum output `scripts/focused_descriptive_analysis.py` dan dokumentasi.
2. **Perbedaan Cakupan EDA antara Notebook Utama dan Laporan (Minor — perlu penjelasan eksplisit):** Notebook utama melakukan EDA pada seluruh periode (`n = 740` aktivitas, `n = 419` tidur; mean tidur 408,02 menit; 24 outlier IQR aktivitas), sedangkan laporan menyajikan EDA periode utama (`n = 414` aktivitas, `n = 413` tidur; mean tidur 407,14 menit; 16 outlier IQR aktivitas). Kedua angka benar pada cakupannya masing-masing, tetapi laporan belum menjelaskan perbedaan ini terhadap notebook.
3. **Output Tersimpan pada Notebook Publik (Minor — kebersihan privasi):** `notebooks/samsung_health_modeling.ipynb` saat ini masih menyimpan `execution_count` (6–10) dan output statistik privat, padahal Cell 00 dan `scripts/execute_modeling_notebook.py` mensyaratkan salinan publik bebas output.
4. **Placeholder dan Navigasi pada DOCX (Major untuk kesiapan cetak):**
   - Cover (P013) masih berisi `NIM: [ISI NIM]`.
   - Cover (P004) masih berisi teks placeholder `LOGO Magister` tanpa gambar logo.
   - `DAFTAR ISI` (P015–P017) masih berupa instruksi `Update Field` tanpa nomor halaman.
   - `DAFTAR TABEL` (P019–P030) dan `DAFTAR GAMBAR` (P032–P043) berupa daftar statis tanpa nomor halaman.

### 4. Verifikasi Angka, Tabel, dan Visualisasi

- Seluruh angka pada 11 tabel dan narasi di `Laporan_UAS_DS_Samsung_Health_Final.docx` **100% cocok** dengan `reports/focused_analysis/focused_analysis_summary.json` dan ke-7 berkas CSV (`table_1_sleep_descriptive.csv` s.d. `table_7_correlation_sensitivity.csv`).
- Seluruh 11 visualisasi yang disematkan pada DOCX (`Gambar 3.1`–`3.5` dan `Gambar 10.1`–`10.6`) sesuai dengan 11 berkas `docs/assets/visualizations/fokus-*.png`.
- Tidak ditemukan klaim model yang tidak pernah dilatih, tidak ada metrik evaluasi fiktif (MAE/RMSE/R²/silhouette), dan tidak ada klaim proses pembersihan yang hanya berupa rekomendasi.

### 5. Klasifikasi Scripts Pendukung (`scripts/`)

Tidak ada script pada direktori `scripts/` yang dipanggil dari dalam `notebooks/samsung_health_modeling.ipynb` (notebook hanya mengimpor `src/modeling/{readiness,eda,models}.py`).

- **Analisis utama (implementasi fokus laporan final):** `focused_descriptive_analysis.py`.
- **Analisis pendukung & eksekusi pipeline:** `execute_modeling_notebook.py`, `run_modeling_readiness.py`, `descriptive_analysis.py`, `build_merged_dataset.py`, `clean_validated_dataset.py`, `transform_samsung_health.py`.
- **Audit kualitas data:** `audit_samsung_health.py`, `data_quality_investigation.py`, `temporal_coverage_analysis.py`, `analyze_temporal_missingness.py`.
- **Validasi / investigasi / QA:** `verify_dataset_feasibility.py`, `check_dashboard_schema.py`, `check_privacy.py`, `smoke_academic_documents.py`, `validate_academic_skills.py`.
- **Eksperimen / artefak non-final:** `build_task11_proposal.py`.

### 6. Pemeriksaan Struktur dan Layout DOCX

- **Struktur:** 10 BAB (Heading 1) + Daftar Pustaka dan 23 Subbab (Heading 2) sesuai 100% dengan `Template_Laporan_UAS DS Ganjil 2627.docx`.
- **Margin, Tabel, Gambar:** Ukuran halaman Letter (`8,50 × 11,00 in`), margin `1,00 in` (lebar cetak `6,50 in`). Seluruh 11 gambar berlebar `5,59 in` (aman di dalam margin). Dari 11 tabel, 8 tabel ≤ `6,50 in` dan 3 tabel (Tabel 4.1, 5.1, 10.5) tercatat `6,51 in` (selisih `0,01 in`). Header kosong; footer memiliki field nomor halaman (`different_first_page_header_footer=True` pada Section 0).
- **Keterbatasan Pemeriksaan Visual:** LibreOffice (`soffice`) tidak terpasang di PATH dan Microsoft Word COM automation tidak dapat diakses (`E_ACCESSDENIED`), sehingga konversi ke PDF dan inspeksi visual per halaman (halaman kosong, gambar terpotong, table overflow visual) **belum dapat dilakukan**.

### 7. Rekomendasi Perbaikan (Menunggu Persetujuan Pengguna)

1. Menambahkan penjelasan eksplisit mengenai peran `notebooks/samsung_health_modeling.ipynb`, modul `src/modeling/`, 4 blocker data readiness, serta 3 pipeline regresi yang sempat dirancang namun diblokir (`DummyRegressor`, `LinearRegression`, `RandomForestRegressor`) pada BAB 1, BAB 8, BAB 9, dan BAB 10, sekaligus menjelaskan hubungannya dengan `scripts/focused_descriptive_analysis.py`.
2. Mengisi `NIM: [ISI NIM]` dan mengganti placeholder `LOGO Magister` pada halaman sampul DOCX.
3. Memperbarui `DAFTAR ISI` melalui _Update Field_ di Microsoft Word serta menambahkan nomor halaman pada `DAFTAR TABEL` dan `DAFTAR GAMBAR`, lalu melakukan pengecekan visual setelah ekspor ke PDF.
4. Tidak ada berkas dataset, notebook, script, CSV, visualisasi, template, maupun laporan DOCX yang diubah selama audit ini.

---

## Complete UI/UX Transformation — Sleep Insights (Samsung Health Analytics)

### 1. UI/UX Audit Summary

An audit of the previous Streamlit dashboard (`dashboard/app.py`, `dashboard/common.py`, `dashboard/ui_components.py`, `dashboard/charts.py`, and `dashboard/views/*.py`) identified the following areas for transformation:

- **Brand Identity:** Previously used a generic Lucide `moon.svg` favicon with no custom sidebar logo or `st.logo()` lockup.
- **Header Density:** Repeating ALL-CAPS eyebrows and full-width `st.info` research banners consumed ~300px above the fold on every page.
- **Layout Balance:** `overview.py` and `activity.py` stacked full-width blocks vertically, and 5 KPI cards wrapped into an uneven 4+1 row on laptop viewports.
- **Typography & Charts:** Used generic `Inter` throughout and minimal Plotly/Altair wrappers without unified gridline, axis, or hoverlabel typography.

### 2. Selected Agent Skills & Technology Decisions

- **`developing-with-streamlit` (Streamlit 1.67.0 bundled reference):** Applied native dual-mode `.streamlit/config.toml` theming, `st.logo()`, `st.navigation()`, `st.grid()`, `st.popover()`, and `width="stretch"`.
- **`ui-ux-pro-max`:** Guided the nocturnal-scientific dual Light/Dark color palette, tabular numeric typography (`Fira Code`), and WCAG AA contrast / reduced-motion checklist.
- **`frontend-design`:** Guided visual restraint, asymmetric 8:4 dashboard layouts, and removal of repetitive template chrome.
- **Animation Evaluation:** Selected lightweight, `prefers-reduced-motion`-safe CSS transitions over GSAP/Lenis/React to preserve Streamlit Community Cloud compatibility and avoid rerun conflicts.

### 3. Brand Identity & Assets Created

- **Brand Name:** Sleep Insights — _Samsung Health Analytics_
- **Symbol:** Original crescent moon + rising activity/analytics waveform with data node (no generic medical cross, no official Samsung logo).
- **Assets Created:**
  - `dashboard/assets/brand/logo_mark.svg`
  - `dashboard/assets/brand/favicon.svg`
  - `dashboard/assets/brand/logo_full_light.svg`
  - `dashboard/assets/brand/logo_full_dark.svg`

### 4. Design System & Component Changes

- **Theme Configs (`.streamlit/config.toml`, `dashboard/.streamlit/config.toml`):** Dual Light/Dark Nocturnal Scientific palette (`#4338CA` / `#818CF8` Sleep Indigo, `#0891B2` / `#22D3EE` Activity Cyan, `#D97706` / `#FBBF24` Circadian Amber) with `Plus Jakarta Sans` headings/UI and `Fira Code` tabular code/metrics.
- **Navigation (`dashboard/app.py`):** Theme-aware `st.logo()` + structured sections (`Overview`, `Sleep Analytics`, `Physical Activity`, `Data Insights`, `System & Research`) mapped strictly to existing validated views.
- **UI Primitives (`dashboard/ui_components.py`):** Compact high-signal `render_page_header()` with `Konteks penelitian` popover, balanced 4-column `render_kpi_grid()`, new `render_insight_panel()` for grounded data storytelling, and tabular numerals + overflow protection in `MOTION_CSS`.
- **Charts (`dashboard/charts.py`):** Unified `Plus Jakarta Sans` typography, subtle dashed gridlines, clean axis styling, and refined hoverlabels across Plotly and Altair.
- **Views Upgraded:** `dashboard/views/overview.py` (4-col KPI grid + 8:4 Sleep Trend & Key Findings panel), `dashboard/views/activity.py` (8:4 Activity Trend & Weekday/Weekend Insight panel), `dashboard/views/sleep.py`, and `dashboard/views/relationship.py`.

### 5. Data Integrity Preservation

All analytical formulas, dataset filtering (`analysis_data()`), non-destructive preprocessing (missing sleep not imputed, 1.5×IQR outliers preserved), `N = 1` personal data scope, non-causal correlation framing, and `Modeling: BLOCKED` status remain 100% unchanged.


---

## Modern Dashboard UI Components & Analytics Redesign (AdminCN Reference)

### Ringkasan Pembaruan Komponen

Redesign komposisi konten, visualisasi data, dan komponen interaktif pada dashboard **Sleep Insights** dilakukan secara terstruktur dengan tetap mempertahankan seluruh pipeline data kanonik (`data_processed/samsung_health_merged.csv`), rumus statistik, preprocessing non-destruktif, serta batasan penelitian (*Descriptive Data Science & Exploratory Relationship Analysis*, `N = 1`, *Modeling: BLOCKED*).

#### 1. Reusable Dashboard Cards (`dashboard/ui_components.py`)
- **KPI Cards (`render_kpi_grid`, `KPIItem`):** Grid responsif berbasis `st.grid` + `st.metric(..., border=True, height="stretch")` dengan sparkline terintegrasi untuk durasi tidur, langkah harian, *active time*, dan cakupan observasi.
- **Trend Cards (`render_trend_cards`, `TrendItem`):** Ringkasan perubahan metrik antar-jendela waktu (30 observasi terakhir vs 30 observasi sebelumnya pada filter aktif) dilengkapi indikator arah (`up`, `down`, `flat`) dan persentase perubahan aktual.
- **Summary Cards (`render_summary_card`):** Kartu ringkasan statistik deskriptif (Mean, Median, SD, Q1–Q3, Min–Maks) berformat tabular rapi di samping grafik utama.
- **Information Cards (`render_info_card`):** Kartu metadata dataset yang menampilkan periode aktif, jumlah hari tercatat, sumber data, waktu sinkronisasi terakhir, dan *status badge* pembaruan real-time.
- **Insight Cards (`render_insight_panel`):** Panel temuan deskriptif yang dihasilkan langsung dari data terfilter aktual tanpa klaim sebab-akibat.

#### 2. Peningkatan Visualisasi & Komposisi Halaman
- **Dashboard Overview (`dashboard/views/overview.py`):**
  - Komposisi berjenjang: 4 KPI Cards → Information Card → 3 Trend Cards → Grafik Tren Utama (asimetris 8:4 bersama Insight Card & Summary Card) → Grafik Pelengkap 2 kolom (Donut Chart komposisi kategori durasi tidur `< 6 jam`, `6–7 jam`, `7–8 jam`, `> 8 jam` + Bar Chart rata-rata langkah per hari Senin–Minggu) → *Expandable* tabel statistik deskriptif lengkap → *Data Explorer* dengan pencarian, pemilih kolom, dan unduh CSV.
  - Kontrol interaktif baru: pemilih metrik tren (`Durasi Tidur`, `Langkah Harian`, `Active Time*`) dan agregasi periode (`Harian`, `Mingguan`, `Bulanan`).
- **Activity Overview (`dashboard/views/activity.py`):**
  - Penambahan agregasi periode (`Harian`, `Mingguan`, `Bulanan`) untuk grafik tren aktivitas (Bar Chart harian / Area Chart mingguan–bulanan).
  - Penambahan Summary Card statistik sebaran dan dua grafik distribusi pelengkap: **Histogram** frekuensi aktivitas (dengan garis acuan Mean & Median) serta **Box Plot** variasi hari kerja vs akhir pekan.
- **Sleep Overview & Patterns (`dashboard/views/patterns.py`):**
  - Penempatan ringkasan statistik hari kerja vs akhir pekan dalam *expandable section* yang rapi, melengkapi Histogram, Bar Chart per hari, Scatter jadwal tidur–bangun, Box Plot, Line Chart variasi jadwal, Area Chart tren mingguan, dan Calendar Heatmap.
- **Sleep vs Activity (`dashboard/views/relationship.py`):**
  - Komposisi asimetris 8:4 yang menempatkan Scatter Plot eksploratif berdampingan dengan Insight Card interpretasi Pearson `r`, Spearman `ρ`, dan selisih kuartil Q4 vs Q1 secara non-kausal.

#### 3. Hasil Validasi
- Pemeriksaan gaya kode (`ruff check dashboard/`): **lulus (0 error)**.
- Pengujian otomatis (`pytest tests/test_dashboard.py tests/test_dashboard_analytics.py -q`): seluruh pengujian halaman, filter bersama, konsistensi tema terang/gelap, dan *empty/error states* **lulus**.


---

## Global Reusable UI Component System

Sistem komponen UI global terpusat dibangun untuk aplikasi **Sleep Insights — Samsung Health Analytics** dengan arsitektur Python + Streamlit native-first, terinspirasi dari pendekatan modular AdminCN / shadcn/ui. Seluruh komponen menggunakan satu sumber design tokens (`dashboard/theme/tokens.py`) agar tampilan konsisten di seluruh halaman dan mudah dipelihara.

### 1. Arsitektur Direktori

```text
dashboard/
├── theme/
│   ├── __init__.py
│   ├── tokens.py         # Single source of truth: ColorTokens (light/dark), Typography, Spacing, Radius, Shadows, Sizing, Motion
│   └── styles.py         # Global CSS generator (GLOBAL_CSS, inject_global_styles)
├── components/
│   ├── __init__.py       # Public barrel export seluruh komponen global
│   ├── ui/               # Basic: badge, button, icon_button, download_button, divider, tooltip, avatar, loading, skeleton, empty_state, error_state, alert
│   ├── inputs/           # Inputs: search, text_input, select, multi_select, date_picker, date_range, checkbox, radio, toggle, slider, filter_control, clear_filter_button
│   ├── navigation/       # Navigation: tabs, breadcrumb, pagination, nav_group, active_nav_indicator, build_sidebar_navigation
│   ├── layout/           # Layout: page_header, page_container, section_header, content_panel, grid, two_column, expandable_panel
│   ├── cards/            # Cards: card, kpi_card, kpi_grid, statistics_card, trend_cards, insight_card, chart_card, info_card
│   ├── charts/           # Data Visualization: ChartConfig, apply_chart_theme, line, bar, area, histogram, box_plot, scatter_plot, heatmap, chart_header, chart_empty_state
│   └── data_display/     # Data Display: data_table, data_explorer, metric_summary, statistical_summary, data_info_panel, insight_panel, data_period_indicator, last_updated_indicator
├── ui_components.py      # Backward-compatible facade re-exporting from theme/ & components/
├── charts.py             # Backward-compatible chart helper delegating to components/charts/ & theme/tokens.py
└── views/
    └── ui_playground.py  # Developer Component Showcase / UI Playground (toggleable via sidebar / ?dev=1)
```

### 2. Design Tokens (`dashboard/theme/tokens.py`)

- **Color Palette (`LIGHT_COLORS`, `DARK_COLORS`, `BRAND_PALETTE`)**: primary, secondary, surface, muted, hover, border, semantic (`success`, `warning`, `danger`, `info`, `violet`), chart grid, dan 6-warna `chart_series`.
- **Typography (`TYPOGRAPHY`)**: `Inter` (sans), `JetBrains Mono` (mono), skala ukuran `xs`–`3xl`, dan bobot `400`–`700`.
- **Spacing & Radius (`SPACING`, `RADIUS`)**: skala spacing `4px`–`32px` dan radius `sm`/`md`/`lg`/`full`.
- **Shadows, Sizing & Motion (`SHADOWS`, `SIZING`, `MOTION`)**: elevasi halus, ukuran ikon/avatar/chart/KPI, serta durasi transisi dengan dukungan `prefers-reduced-motion: reduce`.

### 3. Contoh Penggunaan API

```python
from components import (
    KPIItem,
    render_badge,
    render_chart_card,
    render_date_range,
    render_kpi_grid,
    render_line_chart,
    render_search,
    render_select,
    render_tabs,
)

render_badge("Healthy Data", variant="success", icon=":material/check_circle:")
q = render_search(key="records_search", placeholder="Cari tanggal...")
period = render_select("Select Period", ["Periode Utama", "Seluruh Dataset"], key="period_select")
date_bounds = render_date_range("Rentang tanggal", key="period_range")
active_tab = render_tabs(["Overview", "Sleep", "Activity"], key="analytics_tabs")
render_kpi_grid([KPIItem(label="Average Sleep", value="6.9 jam", caption="415 mnt")])

with render_chart_card("Tren Durasi Tidur", "Durasi tidur harian"):
    render_line_chart(df, x="date", y="sleep_duration_minutes", alt_text="Tren durasi tidur")
```

### 4. Halaman & Modul yang Sudah Dimigrasikan

- `dashboard/app.py`: menggunakan `build_sidebar_navigation`, `NavItem`, `inject_global_styles`, dan akses terproteksi developer untuk `UI Playground` (`?dev=1` atau toggle sidebar).
- `dashboard/common.py`: menggunakan `BRAND_PALETTE`, `render_filter_control`, `render_clear_filter_button`, `render_select`, `render_toggle`, `render_button`, `render_expandable_panel`, `render_data_period_indicator`, dan `render_error_state`.
- `dashboard/ui_components.py` & `dashboard/charts.py`: direfaktor menjadi facade tipis yang mendelegasikan penuh ke `dashboard/theme/` dan `dashboard/components/` (menghilangkan duplikasi kode dan menjaga 100% kompatibilitas mundur).
- `dashboard/views/sleep.py`, `dashboard/views/quality.py`, `dashboard/views/model_evaluation.py`: dimigrasikan ke `render_tabs`, `render_data_table`, `render_content_panel`, dan `render_alert` tanpa mengubah perhitungan statistik apa pun.
- `dashboard/views/ui_playground.py`: katalog interaktif seluruh komponen global (Basic, Inputs, Cards & Layout, Charts & Data, Design Tokens).

### 5. Hasil Pengujian & Catatan Kompatibilitas

- Validasi otomatis ditambahkan pada `tests/test_ui_components_system.py` yang menguji seluruh token desain, kelengkapan ekspor komponen tanpa circular imports, kompatibilitas facade, serta rendering `UI Playground` dan `dashboard/app.py` melalui `streamlit.testing.v1.AppTest`.
- Seluruh komponen memprioritaskan widget native Streamlit (`width="stretch"`, `alt=`, `title=`, `st.badge`, `st.grid`, `st.segmented_control`) sehingga kompatibel penuh dengan Streamlit Community Cloud tanpa dependensi eksternal tambahan.


---

## Global UI Polish, Layout Refinement & Visual Consistency

### 1. Masalah Visual yang Ditemukan (Audit)

- **Ketidakkonsistenan Toolbar (Prioritas):** Kontrol grafik pada `overview.py`, `activity.py`, `relationship.py`, `patterns.py`, dan `consistency.py` menggunakan `st.columns` / widget polos tanpa wadah toolbar, sedangkan toolbar tabel pada `render_data_explorer` memiliki tata letak dan proporsi berbeda.
- **Inkonsistensi Tabel (Prioritas):** Beberapa tabel pada `overview.py`, `relationship.py`, `patterns.py`, dan `model_evaluation.py` masih menggunakan `st.dataframe` atau `st.table` secara langsung tanpa melalui `render_data_table`. Kolom `weekday` dan beberapa metrik korelasi belum memiliki konfigurasi label/format standar, dan `render_data_explorer` (termasuk **Tabel Data Aktivitas Harian**) belum dibungkus panel kartu dengan toolbar global.
- **Ukuran Kontrol & Typography:** Tinggi kontrol form/filter (`stTextInput`, `stSelectbox`, `stMultiSelect`, `stDateInput`, `stButton`, `stDownloadButton`) serta warna teks axis/legend pada grafik Plotly dan Altair perlu diseragamkan dengan semantic tokens untuk light & dark mode.

### 2. Pembaruan Design Tokens & Global Styling

- **`dashboard/theme/tokens.py` (`SizingTokens`):** Ditambahkan token global untuk tinggi kontrol (`control_height_sm/md/lg`), padding dan gap toolbar (`toolbar_padding_x`, `toolbar_padding_y`, `toolbar_gap`), `card_padding`, `table_row_height`, dan `table_header_height`.
- **`dashboard/theme/styles.py` (`build_global_css`):**
  - Menyeragamkan ritme container halaman (`.stMainBlockContainer`), hierarki heading/caption, serta permukaan kartu berborder (`[data-testid="stVerticalBlockBorderWrapper"]`).
  - Menambahkan styling **Global Toolbar** (`[class*="st-key-si_toolbar_"]`) dengan surface, border, radius, padding, dan alignment kontrol yang identik untuk toolbar grafik maupun toolbar tabel.
  - Menyeragamkan tinggi minimum (`2.375rem` / `38px`), font size (`0.875rem`), dan border radius (`0.375rem`) pada seluruh input, select, multi-select, date picker, dan tombol.
  - Menambahkan styling container `[data-testid="stDataFrame"]` dengan border radius dan `font-variant-numeric: tabular-nums`.

### 3. Komponen Global yang Ditambahkan & Direfaktor

- **Global Toolbar Component (`dashboard/components/layout/toolbar.py`):** Menambahkan `render_toolbar(key=...)` dan `render_toolbar_columns(ratios=...)` yang diekspor melalui `components` dan `ui_components`.
- **Tabel & Data Explorer (`dashboard/components/data_display/display.py`):**
  - Memperluas `_default_samsung_column_config` untuk format tanggal (`YYYY-MM-DD`), hari (`weekday` → `Hari`), durasi/interval tidur, langkah (`%,.0f`), waktu aktif, `n`, `Pearson r`, dan `Spearman ρ`.
  - Membungkus `render_data_explorer` (termasuk **Tabel Data Aktivitas Harian**) dalam panel berborder dengan Global Toolbar (`search`, `multi-select` kolom, dan `Unduh CSV`) serta indikator jumlah baris & kolom aktif.
- **Grafik (`dashboard/components/charts/charts.py`):** Memperbarui `apply_chart_theme` dan `render_altair_chart` agar warna teks, label axis, tick, dan legend mengikuti semantic tokens (`text_primary`, `text_secondary`, `text_muted`) secara konsisten di light dan dark mode.

### 4. Halaman yang Diperbarui

- `dashboard/views/overview.py`: Migrasi toolbar tren utama ke `render_toolbar` + `render_filter_control` dan tabel statistik deskriptif ke `render_data_table`.
- `dashboard/views/activity.py`: Migrasi toolbar tren aktivitas ke `render_toolbar` + `render_filter_control`; **Tabel Data Aktivitas Harian** otomatis menggunakan Global Toolbar & styling tabel baru.
- `dashboard/views/relationship.py`: Migrasi toolbar variabel aktivitas & garis tren ke `render_toolbar` + `render_filter_control` + `render_toggle`, serta kedua tabel korelasi ke `render_data_table`.
- `dashboard/views/patterns.py` & `dashboard/views/consistency.py`: Migrasi kontrol toggle grafik ke `render_toolbar` + `render_toggle`, serta tabel ringkasan ke `render_data_table`.
- `dashboard/views/model_evaluation.py`: Mengganti `st.table` mentah dengan `render_data_table`.

### 5. Hasil Pengujian

- Seluruh unit test, integration test (`AppTest`), dan pemeriksaan lint (`ruff`) dijalankan tanpa mengubah data, perhitungan, atau nilai statistik penelitian.


---

## Full Website Content Audit, Information Deduplication & Lecturer 10-Stage Alignment (2026-11-29)

### 1. Hasil Audit Website (`https://sleep-insights-tasya.streamlit.app/`)

Audit langsung melalui browser Chrome dilakukan terhadap seluruh 7 halaman pada website aktif (`Dashboard`, `Sleep Overview & Patterns`, `Activity Overview`, `Sleep vs Activity`, `Data Quality`, `Model Evaluation`, `Methodology`) pada viewport desktop dan mobile (390×844px), disertai audit kode sumber (`dashboard/`, `src/`) dan verifikasi angka langsung terhadap dataset kanonik (`data_processed/samsung_health_merged.csv`, `data_transformed/transformation_summary.json`, `reports/focused_analysis/focused_analysis_summary.json`).

**Temuan Kritis Audit:**
- **Ketidaksesuaian Sumber Data (Cloud vs Lokal):** Website online berjalan pada mode **`Synthetic Fallback`** karena berkas lokal `data_processed/samsung_health_merged.csv` tidak disertakan di deployment publik demi privasi. Akibatnya, halaman dinamis menampilkan angka sintetis (`414` tidur valid, `0` hilang, `0` outlier, rata-rata tidur `420,2` mnt, rata-rata langkah `6.288`, Pearson `r = 0,0126`), sementara teks statis di `Methodology` dan `Sleep vs Activity` menyebut angka dataset kanonik (`413` tidur valid, `1` hilang pada `2026-10-28`, `16` outlier langkah, `r = 0,9968`).
- **Struktur Belum Mengikuti 10 Tahapan Dosen:** Website sebelumnya menggunakan 7 halaman tematik umum tanpa pemetaan eksplisit ke 10 tahapan dan sub-tahapan akademik (`1.1`–`10.2`).
- **Tampilan Mobile:** Sidebar default terbuka menutup ~70% lebar layar pada 390px hingga ditutup manual; setelah ditutup, komponen menumpuk vertikal secara responsif.

### 2. Daftar Duplikasi Informasi & Data serta Keputusan Audit

| Lokasi Sebelumnya | Informasi / Data Duplikat | Keputusan | Alasan |
| --- | --- | --- | --- |
| `Dashboard`, `Sleep`, `Activity`, `Sleep vs Activity` | 4 tabel `render_data_explorer` terpisah untuk 414 baris harian yang sama | **CONSOLIDATE** | Dipusatkan menjadi 1 `Eksplorasi dataset terfilter` di *Ringkasan & Peta 10 Tahap*; halaman lain merujuk ke sana. |
| `Dashboard` & `Sleep` & `Activity` | KPI `Rata-rata durasi tidur`, `Rata-rata langkah`, `Rata-rata active time` berulang | **CONSOLIDATE** | Hero KPI hanya di *Ringkasan Eksekutif*; Tahap 3.2 menampilkan tabel statistik deskriptif kanonik tanpa mengulang KPI hero. |
| `Activity` & `Data Quality` | Fungsi deteksi outlier (`_iqr_outlier_count` vs `_iqr_outliers`) duplikat | **CONSOLIDATE** | Dipusatkan pada `dashboard/sot.py` (`iqr_outlier_count`) sebagai Single Source of Truth. |
| `Sleep vs Activity` | Panel `Interpretasi asosiasi eksploratif` menyalin 4 nilai KPI secara verbatim | **REVISE** | Fokus pada interpretasi metodologis dan analisis subgroup/kuartil tanpa menyalin KPI mentah. |
| `Dashboard`, `Activity`, `Sleep vs Activity`, `Data Quality`, `Model Evaluation`, `Methodology` | Disclaimer `active_time_minutes` konversi empiris diulang penuh di 6 halaman | **REFERENCE** | Penjelasan rinci ditempatkan pada Tahap 2, 5, dan 7; halaman visualisasi cukup menyertakan catatan kaki ringkas. |
| `Methodology` vs Halaman Dinamis | Angka hardcoded kanonik (`413` tidur, `16` outlier) bentrok saat mode `Synthetic Fallback` | **REVISE** | Ditambahkan banner transparansi otomatis saat `Synthetic Fallback` aktif untuk membedakan data demo vs audit lokal. |
| `Data Quality` & `Tahap 5` | Kamus data 6 kolom sebagian | **CONSOLIDATE** | Diperluas menjadi kamus 12 atribut kanonik tunggal di `dashboard/sot.py` (`CANONICAL_DATA_DICTIONARY`) dan ditampilkan pada Tahap 5.2. |

### 3. Struktur Website Sebelum dan Sesudah

- **Sebelum (7 halaman tematik):** `Dashboard`, `Sleep Overview & Patterns`, `Activity Overview`, `Sleep vs Activity`, `Data Quality`, `Model Evaluation`, `Methodology`.
- **Sesudah (1 Ringkasan Eksekutif + 10 Tahapan Dosen berurutan dalam 5 grup sidebar):**
  1. **Ringkasan Eksekutif:** `Ringkasan & Peta 10 Tahap`
  2. **Tahap 1–2: Bisnis & Data:** `1. Business Understanding` (1.1–1.2), `2. Mengumpulkan Data` (2.1–2.3)
  3. **Tahap 3–4: Telaah & Validasi:** `3. Menelaah Data` (3.1–3.3), `4. Memvalidasi Data` (4.1–4.2)
  4. **Tahap 5–7: Persiapan & Konstruksi:** `5. Menentukan Objek Data` (5.1–5.2), `6. Membersihkan Data` (6.1–6.2), `7. Mengkonstruksi Data` (7.1–7.3)
  5. **Tahap 8–10: Label, Model & Evaluasi:** `8. Menentukan Label Data` (8.1–8.2), `9. Membangun Model` (9.1–9.2), `10. Mengevaluasi Hasil Pemodelan` (10.1–10.2)

### 4. Pemetaan 10 Tahapan Dosen & Status Metodologis

| Tahap | Sub-tahapan | Status | Bukti / Alasan |
| --- | --- | --- | --- |
| **1. Business Understanding** | 1.1, 1.2 | `COMPLETED` | Objektif bisnis personal (N = 1) & tujuan teknis deskriptif/eksploratif terdokumentasi. |
| **2. Mengumpulkan Data** | 2.1, 2.2, 2.3 | `COMPLETED` | Dataset gabungan 740×12 tersedia dan terintegrasi pada zona waktu lokal Asia/Jakarta (WIB). |
| **3. Menelaah Data** | 3.1, 3.2, 3.3 | `COMPLETED` | Tipe variabel, tabel statistik deskriptif kanonik, visualisasi pola tidur/aktivitas/korelasi, dan laporan interpretatif lengkap. |
| **4. Memvalidasi Data** | 4.1, 4.2 | `COMPLETED` | Pengecekan missing values (321/740 penuh; 1/414 utama), 0 duplikasi, rentang nilai, dan rekomendasi non-destruktif selesai. |
| **5. Menentukan Objek Data** | 5.1, 5.2 | `COMPLETED` | Kriteria inklusi/eksklusi, pembedaan dataset mentah/gabungan/terpilih, dan kamus 12 atribut kanonik tersedia. |
| **6. Membersihkan Data** | 6.1, 6.2 | `COMPLETED` | Cleaning non-destruktif terverifikasi (653 → 649 sesi kandidat; 0 imputasi; 16 outlier dipertahankan). |
| **7. Mengkonstruksi Data** | 7.1, 7.2, 7.3 | `COMPLETED` | Dataset EDA (740×22) & fitur historis bebas leakage terbentuk; preprocessing (`SimpleImputer`, `StandardScaler`) terpasang di dalam `Pipeline` modeling. |
| **8. Menentukan Label Data** | 8.1, 8.2 | `COMPLETED` | Target numerik `sleep_duration_minutes` (419 observasi valid, tanpa imputasi target) ditetapkan untuk regresi kronologis. |
| **9. Membangun Model** | 9.1, 9.2 | `COMPLETED` | 2 model regresi (`LinearRegression` & `RandomForestRegressor`) + baseline `DummyRegressor` dilatih pada split kronologis 80/20 (335 train / 84 test). |
| **10. Mengevaluasi Hasil Pemodelan** | 10.1, 10.2 | `COMPLETED` | Evaluasi kronologis selesai: `LinearRegression` (MAE 72,28 mnt; R² 0,0859) & `RandomForestRegressor` (MAE 73,95 mnt; R² 0,0108) mengungguli baseline. |

### 5. Single Source of Truth (SSOT) & Perubahan Kode

- **File baru:**
  - `dashboard/sot.py`: Pusat `STAGE_REGISTRY`, `CANONICAL_AUDIT_FACTS`, `CANONICAL_DATA_DICTIONARY`, `compute_descriptive_table`, `compute_quality_audit`, `compute_correlations`, `compute_quartile_summary`, `iqr_outlier_count`, `format_decimal_hour`.
  - `dashboard/views/stages.py`: Implementasi seluruh 10 tahapan dosen (`render_stage_1` s.d. `render_stage_10`) dengan tab sub-tahapan (`1.1`–`10.2`) dan status transparan.
  - `tests/test_10_stages.py`: Automated AppTest untuk `dashboard/app.py`, 10 tahapan dosen, dan 7 legacy views.
- **File diperbarui:**
  - `dashboard/app.py`: Reorganisasi navigasi sidebar ke 10 tahapan dosen dalam 5 grup logis.
  - `dashboard/views/overview.py`: Ringkasan Eksekutif + Peta 10 Tahap + Banner transparansi `Synthetic Fallback` + 1 `render_data_explorer` terpusat.
  - `dashboard/views/patterns.py`, `dashboard/views/activity.py`, `dashboard/views/relationship.py`, `dashboard/views/quality.py`: Deduplikasi formula ke `sot.py`, penghapusan 3 data explorer duplikat, dan dukungan mode `embedded=True` untuk Tahap 3.2.

### 6. Hasil Pengujian & Keterbatasan Tersisa

- **Pengujian:** Seluruh 18 skenario `streamlit.testing.v1.AppTest` (`app.py`, Tahap 1–10, dan 7 legacy views) diverifikasi berjalan tanpa exception.
- **Keterbatasan Tersisa:**
  1. Deployment Streamlit Cloud publik menggunakan `Synthetic Fallback` selama `data_processed/samsung_health_merged.csv` tetap privat (ditangani secara transparan melalui banner peringatan).
  2. Status `COMPLETED` pada tabel tahap 8–10 merujuk pada benchmark retrospektif eksploratif yang telah dijalankan pada dataset kanonik. Status tersebut tidak berarti model siap untuk prediksi prospektif: kelayakan operasional tetap `BLOCKED` sampai batas agregasi harian, zona waktu, finalisasi aktivitas, dan definisi target prospektif diverifikasi.


---

## Penyelarasan Website dengan Materi Presentasi Final UAS (29 November 2026)

### 1. Hasil Evaluasi Website Sebelumnya
- **Struktur menyerupai notebook 10 tahap:** Navigasi sidebar sebelumnya memaksa pengunjung melewati 10 tahapan teknis Data Science (`Tahap 1–2` hingga `Tahap 8–10`) sehingga terasa seperti notebook yang dipindahkan ke browser.
- **Visualisasi utama tersembunyi:** Grafik inti (Pola Tidur, Konsistensi Tidur, Aktivitas Fisik, Relasi Tidur vs Aktivitas) tersembunyi di dalam sub-tab `3.2` pada halaman `Tahap 3 (Menelaah Data)`.
- **Halaman beranda kurang komunikatif:** Halaman utama (`overview.py`) sebelumnya menampilkan tabel peta 10 tahapan teknis, bukan ringkasan latar belakang, permasalahan, tujuan penelitian, temuan kunci, dan kesimpulan.
- **Elemen tidak relevan untuk audiens:** Toggle `Developer: UI Playground` dan rute `/ui-playground` tampil di sidebar pengaturan pengguna.

### 2. Temuan Berdasarkan Kedua Referensi Presentasi (`narasi_presentasi.md` & `PPT-PlanUAS-DS.pdf`)
- **Judul & Identitas:** *Analisis Pola Tidur dan Aktivitas Fisik Menggunakan Data Samsung Health* (N = 1, Samsung Health).
- **Permasalahan Utama:** Sulit melihat pola aktivitas dan kebiasaan tidur dari catatan harian Samsung Health dalam satu tampilan.
- **4 Tujuan Penelitian:** (1) Menyusun dataset terstruktur (cleaning & integrasi), (2) Menganalisis pola aktivitas & tidur (EDA), (3) Membandingkan model regresi (`DummyRegressor`, `LinearRegression`, `RandomForestRegressor`) dengan evaluasi kronologis (MAE, RMSE, R²) jika data memadai, (4) Menyajikan hasil melalui dashboard interaktif.
- **Fakta Data Acquisition (Slide 5):** 6.575 berkas ekspor lokal Samsung Health → 653 catatan tidur mentah (649 tanggal tidur) + 740 catatan aktivitas → dataset gabungan 740 baris × 12 kolom (`9 Nov 2024 – 18 Nov 2026`); target `sleep_duration_minutes` tersedia pada 419 hari dan kosong pada 321 hari (43,4%, tanpa imputasi).
- **Rekonsiliasi Proposal vs Hasil Aktual:** Pada slide rencana proposal, pemodelan belum dijalankan (*model belum di-fit*). Pada tahap akhir proyek aktual (`reports/focused_analysis/model_results.json`), benchmark regresi kronologis eksploratif telah dijalankan pada 419 observasi valid (335 latih / 84 uji) dengan hasil `LinearRegression` terbaik namun tetap berdaya prediksi rendah (Test MAE 72,28 mnt; Test R² = 0,0859), sehingga sejalan dengan prinsip awal bahwa fokus utama proyek tetap pada **analisis pola deskriptif dan dashboard**.

### 3. Perbedaan Kebutuhan Notebook vs Website
- **Notebook (`notebooks/samsung_health_modeling.ipynb`):** Dokumentasi teknis berurutan (preprocessing, eksperimen, kode, evaluasi detail).
- **Website (`dashboard/app.py`):** Media penyajian hasil penelitian yang ringkas, komunikatif, interaktif, menampilkan KPI, grafik dengan interpretasi singkat, serta kesimpulan dan rekomendasi berbasis data aktual.

### 4. Perubahan Struktur Konten, UI/UX, dan Teknis
- **Navigasi Sidebar Baru (`dashboard/app.py`):** Disederhanakan dari 10 halaman tahap teknis menjadi **6 halaman tematik** dalam 3 kelompok:
  1. *Ringkasan Penelitian:* `Ringkasan & Temuan Utama` (`overview`)
  2. *Hasil Analisis Pola:* `Pola & Konsistensi Tidur` (`sleep-patterns`), `Pola Aktivitas Fisik` (`physical-activity`), `Hubungan Aktivitas & Tidur` (`relationship`)
  3. *Data, Model & Kesimpulan:* `Data & Kualitas Dataset` (`data-quality`), `Benchmark Model & Kesimpulan` (`modeling-conclusions`)
- **Pembaruan Beranda (`dashboard/views/overview.py`):** Menampilkan KPI utama, Latar Belakang & Permasalahan, 4 Tujuan Penelitian, Ringkasan Temuan Utama (tidur, aktivitas, hubungan non-kausal, benchmark model), informasi sinkronisasi dataset, dan Eksplorasi Dataset Terfilter.
- **Komposisi Halaman Baru (`dashboard/views/research_pages.py`):** Menggunakan kembali (*reuse*) modul visualisasi yang sudah ada (`patterns.py`, `consistency.py`, `activity.py`, `relationship.py`) serta helper grafik evaluasi dari `stages.py` dan SSOT dari `sot.py` tanpa duplikasi logika maupun data.
- **Penghapusan `Developer: UI Playground`:** Menghapus toggle `Developer: UI Playground` dari `dashboard/common.py` dan rute `ui-playground` dari `dashboard/app.py`.
- **Pembaruan Badge & Referensi (`dashboard/common.py`, `patterns.py`, `activity.py`, `relationship.py`):** Menyelaraskan badge header dan catatan kaki halaman agar merujuk ke *Ringkasan & Temuan Utama*.

### 5. Hasil Validasi
- Kompilasi sintaks (`py_compile`) pada seluruh file yang dimodifikasi lulus tanpa error.
- Pengujian rendering halaman menggunakan `streamlit.testing.v1.AppTest` pada seluruh halaman utama berjalan tanpa exception.
- Seluruh angka KPI, korelasi (Pearson r = -0,1353; Spearman ρ = -0,1806), cakupan data (740 baris; 414 periode utama; 419 target valid), dan metrik model (MAE 72,28 mnt; R² 0,0859) diverifikasi konsisten dengan `reports/focused_analysis/focused_analysis_summary.json` dan `reports/focused_analysis/model_results.json`.

### 6. Masalah yang Belum Terselesaikan / Keterbatasan
- Keterbatasan sumber data mentah Samsung Health (verifikasi batas hari agregasi aktivitas UTC vs Asia/Jakarta, konversi empiris `active_time_minutes = active_time / 60000`, serta ketiadaan variabel fisiologis/eksternal seperti tahapan tidur, detak jantung, kafein, dan stres) tetap dipertahankan secara transparan pada halaman *Data & Kualitas Dataset* dan *Benchmark Model & Kesimpulan*.
- Modul `dashboard/views/stages.py` tetap dipertahankan di repository agar tidak merusak skrip pengujian lama (`tests/test_10_stages.py`), namun tidak lagi ditampilkan sebagai navigasi utama website.
