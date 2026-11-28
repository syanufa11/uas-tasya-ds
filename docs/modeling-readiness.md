# Tujuan teknis Data Science — Samsung Health

## Konteks dan status

Objektif bisnis proyek adalah membantu satu pengguna memahami pola aktivitas
fisik dan tidur dalam catatan Samsung Health miliknya melalui analisis yang
terstruktur, dapat ditinjau, serta memperhatikan kualitas dan privasi data.
Analisis ini ditujukan untuk refleksi atas catatan satu pengguna; hasil tidak
digeneralisasi ke populasi dan bukan penilaian atau rekomendasi medis.

**Status saat ini: model belum dilatih.** Regresi hanya akan dilakukan apabila
target, fitur, satuan, urutan waktu, dan jumlah data memenuhi prasyarat dalam
dokumen ini. Sampai saat itu, prediksi dan metrik performa belum tersedia dan
tidak boleh dinyatakan sebagai hasil proyek.

## 1. Tujuan Exploratory Data Analysis (EDA)

EDA bertujuan memahami isi dan mutu data sebelum membuat kesimpulan atau
memilih metode. Pemeriksaan mencakup struktur dan tipe kolom, cakupan waktu,
kelengkapan, nilai hilang, duplikasi, nilai tidak wajar, konsistensi pencatatan,
serta definisi dan satuan variabel. EDA merangkum distribusi dan perubahan
aktivitas serta tidur dari waktu ke waktu, termasuk `sleep_duration_minutes`
jika definisi target itu tersedia dan telah divalidasi.

EDA juga dapat mengeksplorasi pola bersama aktivitas dan tidur secara
deskriptif. Urutan temporal perlu diperhatikan: aktivitas pada tanggal yang
sama belum tentu mendahului sesi tidur. Korelasi atau pola bersama tidak
membuktikan sebab-akibat. Hasil EDA dipakai untuk menentukan apa yang dapat
ditafsirkan dan apakah analisis lanjutan, termasuk pemodelan, layak dilakukan.

## 2. Tujuan pengembangan dashboard

Dashboard bertujuan menyajikan ringkasan dan visualisasi yang membantu pengguna
memantau tren aktivitas dan tidur, membandingkan periode, serta memahami
kelengkapan dan keterbatasan catatan tanpa membaca setiap rekaman mentah.
Dashboard mendukung eksplorasi data, bukan diagnosis atau klaim kausal.

Dashboard publik saat ini menggunakan data demo sintetis. Karena itu, tampilan
demo bukan temuan atau hasil analisis aktual dari data kesehatan pengguna.
Data pribadi tetap perlu diproses secara lokal dan hanya diringkas setelah
validasi yang sesuai.

## 3. Rencana supervised regression

Jika prasyarat data dinyatakan lolos, rencana teknisnya adalah regresi terawasi
untuk memperkirakan `sleep_duration_minutes` pada sesi tidur berikutnya.
Rancangan harus menetapkan apa yang dimaksud dengan “sesi berikutnya”, kapan
prediksi dibuat, serta kapan setiap fitur tersedia. Hanya informasi yang telah
diketahui pada waktu prediksi yang boleh menjadi fitur; informasi dari masa
depan atau yang baru diketahui setelah sesi target berakhir tidak boleh
digunakan.

Data akan diurutkan menurut waktu. Bagian yang lebih awal digunakan untuk
pelatihan dan validasi temporal, sementara periode yang lebih baru disisihkan
untuk pengujian akhir. Jika label atau jendela fitur saling tumpang-tindih,
pemisahan perlu menerapkan purge/embargo yang sesuai agar informasi tidak
bocor antarbagiannya. Imputasi, penskalaan, dan pemilihan/tuning model harus
dipelajari hanya dari data pelatihan pada setiap fold.

Target belum otomatis layak hanya karena kolomnya ada. Sumber dan definisi
`sleep_duration_minutes` harus konsisten dengan semantik waktu mulai/selesai.
Pemilihan sesi terpanjang per tanggal bangun bersifat retrospektif sehingga
belum mendefinisikan target prospektif “sesi berikutnya”. Kolom sesi target
seperti `sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`,
`bedtime_hour`, dan `wake_hour` berpotensi membocorkan target. Fitur aktivitas
pada tanggal target juga berisiko bila nilainya baru lengkap setelah waktu
prediksi. Kehadiran variabel dalam dataset tidak otomatis menjadikannya fitur.

## 4. Alasan pemilihan kandidat model

- **Linear Regression** menjadi baseline karena sederhana dan relatif mudah
  ditafsirkan. Koefisiennya dapat membantu meninjau arah hubungan linear,
  tetapi model dapat kurang sesuai jika pola data nonlinier atau interaksinya
  penting.
- **Random Forest Regressor** menjadi pembanding karena dapat menangkap pola
  nonlinier dan interaksi tanpa menetapkan bentuk hubungan linear. Model ini
  lebih sulit ditafsirkan dan dapat overfit, terutama bila jumlah observasi
  terbatas.

Keduanya adalah kandidat yang direncanakan, bukan model yang telah dilatih,
dievaluasi, atau dipilih sebagai model terbaik.

## 5. Kriteria kelayakan pemodelan

Pemodelan hanya dapat dipertimbangkan setelah seluruh prasyarat berikut
terpenuhi berdasarkan bukti dari data dan sumbernya:

1. **Target:** `sleep_duration_minutes` tersedia, memiliki definisi sesi yang
   prospektif dan konsisten, satuan yang jelas, serta nilai yang masuk akal.
2. **Fitur:** waktu ketersediaan tiap fitur ditetapkan; fitur memang tersedia
   pada waktu prediksi dan tidak mengandung target, informasi masa depan, atau
   kebocoran tidak langsung.
3. **Satuan dan kontrak data:** durasi konsisten dalam menit; format tanggal,
   zona waktu/offset, semantik waktu lokal, batas hari aktivitas, dan konversi
   sumber telah diverifikasi. Nilai hilang dibedakan dari nol.
4. **Urutan waktu:** timestamp, atribusi tanggal, urutan observasi, dan aturan
   sesi tidur telah dipastikan sehingga split kronologis dapat dibuat dengan
   benar.
5. **Jumlah dan cakupan data:** terdapat cukup observasi valid dan rentang
   waktu untuk pelatihan, validasi temporal, dan pengujian yang bermakna.
   Kecukupan dinilai dari data aktual, variasi target, dan ukuran tiap bagian;
   tidak diasumsikan dari ambang jumlah sampel yang belum dibuktikan.
6. **Kualitas dan pemisahan:** duplikasi, data hilang, perubahan proses
   pencatatan, serta overlap fitur/label dapat ditangani tanpa merusak makna
   evaluasi.

Jika salah satu prasyarat penting tidak terpenuhi atau tidak dapat diverifikasi,
pelatihan ditunda. Analisis deskriptif tetap dapat dilakukan sejauh didukung
data yang valid.

## 6. Rencana evaluasi

Setelah gate kelayakan lolos dan model benar-benar dilatih, bandingkan kedua
kandidat pada periode uji kronologis yang sama. Data uji yang lebih baru tidak
digunakan untuk fitting, imputasi, penskalaan, maupun tuning. Laporkan metrik
dalam konteks satuan target, yaitu menit:

- **MAE (Mean Absolute Error):** rata-rata nilai absolut selisih prediksi dan
  aktual. Nilai lebih rendah menunjukkan galat absolut rata-rata yang lebih
  kecil.
- **RMSE (Root Mean Squared Error):** akar dari rata-rata kuadrat selisih.
  Satuannya menit; nilai ini lebih memberi bobot pada galat yang besar.
- **R² (koefisien determinasi):** membandingkan galat model dengan baseline
  prediksi rata-rata target pada data uji. Nilai lebih tinggi umumnya lebih
  baik; nilai negatif berarti model lebih buruk daripada baseline tersebut.

MAE, RMSE, dan R² belum dihitung untuk model karena model belum dilatih.
Kesimpulan performa atau klaim keberhasilan prediksi hanya dapat dibuat setelah
proses pelatihan dan evaluasi kronologis tersebut benar-benar dijalankan.

## Catatan data yang masih perlu dikonfirmasi

Rancangan dataset mencakup `date`, `sleep_duration_minutes`,
`sleep_interval_minutes`, `sleep_start_local`, `sleep_end_local`,
`bedtime_hour`, `wake_hour`, `step_count`, `active_time_minutes`,
`secondary_sleep_session_count`, `day_of_week`, dan `is_weekend`. Integrasi
saat ini masih memerlukan konfirmasi batas hari aktivitas, satuan aktivitas,
atribusi zona waktu, dan definisi target sesi prospektif. Sampai hal-hal ini
terverifikasi, status pemodelan tetap **belum layak dinyatakan siap**.
