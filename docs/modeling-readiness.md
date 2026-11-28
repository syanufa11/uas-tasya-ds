# Kesiapan pemodelan

Status penelitian: **tertahan validasi data; belum ada model yang dilatih**.
Laporan integrasi masih menyatakan batas hari aktivitas, satuan aktivitas,
dan atribusi zona waktu sebagai kandidat. CSV memilih sesi terpanjang per
tanggal bangun secara retrospektif; ini belum memenuhi target prospektif
“sesi tidur berikutnya”. Tidak ada asumsi yang diubah menjadi konfirmasi.

## Tujuan teknis berdasarkan objektif bisnis

Objektif bisnis proyek adalah membantu satu pengguna memahami pola aktivitas
fisik dan tidur dalam catatan Samsung Health miliknya melalui analisis yang
terstruktur, dapat ditinjau, dan memperhatikan kualitas serta privasi data.
Analisis bersifat deskriptif untuk pengguna tersebut; korelasi tidak
membuktikan sebab-akibat dan hasil tidak digeneralisasi ke populasi.

### Exploratory Data Analysis (EDA)

EDA bertujuan memeriksa struktur, cakupan waktu, tipe, satuan, kelengkapan,
duplikasi, nilai tidak wajar, dan konsistensi pencatatan. EDA juga merangkum
distribusi dan tren aktivitas serta tidur, termasuk `sleep_duration_minutes`
bila target tersebut tersedia dan definisinya tervalidasi. Hubungan antarfitur
dapat dieksplorasi secara deskriptif, tanpa ditafsirkan sebagai sebab-akibat.
Pemeriksaan ini menentukan apakah data dapat ditafsirkan dan apakah prasyarat
analisis temporal maupun pemodelan terpenuhi.

### Tujuan dashboard

Dashboard bertujuan menyajikan metrik dan tren aktivitas serta tidur agar
pengguna dapat memantau perubahan dari waktu ke waktu, membandingkan periode,
dan memahami kelengkapan serta keterbatasan data. Dashboard mendukung
eksplorasi dan pemantauan; visualisasi tidak menyatakan hubungan kausal.
Dashboard publik saat ini menggunakan data demo sintetis, bukan hasil analisis
aktual pengguna.

### Rencana supervised regression

Jika dan hanya jika seluruh prasyarat data lolos, rencana pemodelan adalah
regresi terawasi dengan target `sleep_duration_minutes`. Definisi target dan
satuannya harus konsisten. Fitur harus tersedia pada waktu prediksi yang telah
ditetapkan dan tidak boleh memuat informasi masa depan atau informasi yang
hanya diketahui setelah sesi tidur target selesai. Waktu prediksi, urutan
observasi, dan batas sesi harus ditetapkan terlebih dahulu. Data akan diurutkan
secara kronologis; periode terdahulu digunakan untuk pelatihan dan periode yang
lebih baru untuk pengujian. Sampai prasyarat tersebut terpenuhi, pelatihan
tidak dijalankan dan tidak ada klaim hasil prediksi.

### Kebutuhan data dan kelayakan fitur

Variabel yang tercakup dalam rancangan dataset adalah `date`,
`sleep_duration_minutes`, `sleep_interval_minutes`, `sleep_start_local`,
`sleep_end_local`, `bedtime_hour`, `wake_hour`, `step_count`,
`active_time_minutes`, `secondary_sleep_session_count`, `day_of_week`, dan
`is_weekend`. Kehadiran kolom dalam dataset tidak otomatis menjadikannya fitur
model.

Untuk analisis deskriptif, data perlu mendukung ringkasan tidur (durasi,
waktu mulai/selesai, jam tidur/bangun, sesi sekunder), aktivitas (langkah dan
waktu aktif), serta konteks kalender (hari dalam minggu dan akhir pekan).
Pemeriksaan kelengkapan, tanggal tanpa observasi, nilai tidak wajar, duplikasi,
dan konsistensi atribusi tanggal diperlukan sebelum menafsirkan pola. Hubungan
aktivitas-tidur harus mempertimbangkan urutan waktu: aktivitas pada tanggal
kalender yang sama belum tentu mendahului sesi tidur. Analisis aktivitas sebelum
tidur memerlukan aturan cutoff yang ditetapkan relatif terhadap waktu mulai
tidur.

Kandidat fitur regresi baru dapat dipilih setelah waktu prediksi dan waktu
ketersediaan masing-masing nilai ditentukan. Konteks kalender (`day_of_week`,
`is_weekend`), aktivitas terdahulu, atau riwayat tidur terdahulu dapat
dipertimbangkan jika memang tersedia sebelum prediksi. Langkah dan waktu aktif
pada hari target hanya boleh dipakai bila pencatatannya telah selesai sebelum
waktu prediksi; bila tidak, gunakan nilai lag yang valid secara temporal.

Target yang direncanakan adalah `sleep_duration_minutes` untuk sesi tidur
berikutnya. Target ini belum siap digunakan: sumber durasi dan kesesuaiannya
dengan waktu mulai/selesai harus divalidasi, serta sesi berikutnya harus
ditetapkan tanpa memilih sesi berdasarkan durasi yang baru diketahui setelah
sesi berakhir. Pemilihan sesi terpanjang per tanggal bangun yang dilakukan
pipeline saat ini bersifat retrospektif dan bukan definisi target prospektif.

Untuk target durasi sesi, `sleep_interval_minutes`, `sleep_start_local`,
`sleep_end_local`, `bedtime_hour`, dan `wake_hour` dari sesi target berpotensi
membocorkan target secara langsung atau tidak langsung. `secondary_sleep_session_count`
juga berisiko jika dihitung setelah semua sesi pada tanggal target diketahui.
Tanggal dan fitur kalender perlu dinilai menurut rancangan prediksi. Aktivitas
pada tanggal target berpotensi leakage bila nilainya baru lengkap setelah
prediksi. Setiap fitur harus memiliki waktu ketersediaan yang terdokumentasi;
korelasi dengan target tidak cukup untuk menyatakan fitur layak.

Kontrak data harus menetapkan format tanggal dan zona waktu, semantik waktu
lokal beserta offset-nya, serta satuan durasi. Integrasi saat ini memakai
`dd/mm/yyyy` dan mengatribusikan tidur ke tanggal bangun Asia/Jakarta dengan
asumsi sumber waktu yang belum terkonfirmasi sepenuhnya. `sleep_duration_minutes`,
`sleep_interval_minutes`, dan `active_time_minutes` harus konsisten dalam menit;
konversi sumber aktivitas serta definisi batas hari `step_count` dan waktu aktif
perlu diverifikasi. Nilai hilang harus dibedakan dari nol, dan hari tanpa
observasi tidak boleh otomatis diisi nol.

Evaluasi memerlukan observasi valid yang berurutan secara kronologis dan cakupan
waktu yang memadai untuk train, validasi temporal, dan test. Periode terbaru
disisihkan sebagai test; jika jendela fitur atau label sesi tumpang-tindih,
gunakan purge/embargo yang sesuai. Kecukupan jumlah sampel dinilai dari jumlah
observasi valid, rentang waktu, dan variasi target aktual, bukan ambang jumlah
yang diasumsikan sebelumnya.

### Kandidat model

- **Linear Regression** direncanakan sebagai baseline yang sederhana dan
  relatif mudah ditafsirkan. Model ini mengasumsikan hubungan linear dan dapat
  melewatkan pola nonlinier.
- **Random Forest Regressor** direncanakan sebagai pembanding yang dapat
  menangkap hubungan nonlinier dan interaksi fitur. Model ini lebih sulit
  ditafsirkan dan tetap memerlukan pengendalian overfitting, terutama bila
  jumlah observasi terbatas.

Keduanya masih kandidat; belum ada model yang di-fit atau dipilih sebagai
model terbaik.

### Kriteria kelayakan pemodelan

Pelatihan hanya dapat dipertimbangkan setelah dipastikan bahwa:

1. Target tersedia, bermakna, tercatat konsisten, memiliki satuan yang jelas,
   dan nilainya masuk akal.
2. Fitur kandidat terdefinisi, tersedia pada waktu prediksi, dan tidak
   membocorkan target atau informasi masa depan.
3. Timestamp, urutan waktu, semantik sesi tidur, dan batas hari yang relevan
   telah diverifikasi.
4. Jumlah observasi dan cakupan waktunya cukup untuk membentuk data latih dan
   uji kronologis yang dapat dievaluasi; kelayakan ini dinilai dari data aktual,
   bukan dari ambang jumlah yang diasumsikan.
5. Nilai hilang, duplikasi, pencatatan tidak konsisten, serta potensi overlap
   atau perubahan proses pencatatan dapat ditangani secara sahih.

Jika satu atau lebih prasyarat penting gagal, pemodelan ditunda. Pekerjaan
dilanjutkan pada validasi sumber, perbaikan definisi target/fitur, atau analisis
deskriptif yang masih didukung data.

### Rencana evaluasi

Setelah kelayakan dikonfirmasi dan model benar-benar dilatih, evaluasi
menggunakan pemisahan kronologis: data terdahulu untuk pelatihan dan periode
lebih baru untuk pengujian. Data uji tidak digunakan untuk fitting atau tuning.
Jika label sesi saling tumpang-tindih, aturan purge/embargo temporal perlu
diterapkan agar informasi label tidak bocor lintas split. Kinerja kandidat
dibandingkan pada periode uji yang sama dengan:

- **MAE (Mean Absolute Error):** rata-rata galat absolut, dalam menit; lebih
  rendah menunjukkan galat absolut rata-rata yang lebih kecil.
- **RMSE (Root Mean Squared Error):** akar rata-rata kuadrat galat, dalam
  menit; lebih rendah menunjukkan galat lebih kecil dan memberi bobot lebih
  besar pada galat besar.
- **R²:** proporsi variasi target yang dijelaskan relatif terhadap baseline
  rata-rata pada data uji; nilai lebih tinggi umumnya lebih baik dan nilai
  negatif berarti kinerja dapat lebih buruk daripada baseline tersebut.

Nilai metrik belum tersedia karena model belum dilatih dan dievaluasi. Metrik,
grafik prediksi/residual, dan kesimpulan hanya akan dilaporkan setelah proses
evaluasi kronologis benar-benar dijalankan.

## Artefak

- `notebooks/16_samsung_health_modeling.ipynb`: notebook diagnostik lokal/Colab.
- `src/modeling/`: audit, EDA privat, pengunci pelatihan, spesifikasi Pipeline
  Dummy median, Linear Regression dan Random Forest yang belum fit.
- `reports/model_evaluation.md`: laporan aktual privat, diabaikan Git.
- `artifacts/modeling/`: audit JSON, ringkasan CSV, grafik dan notebook hasil
  eksekusi privat; seluruh direktori diabaikan Git.
- Halaman dashboard `Model Evaluation`: status dan metrik belum tersedia;
  tidak membaca dataset privat dan tidak menyajikan performa sintetis.

## Reproduksi

Sekali per environment lokal:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements/modeling.txt
```

Setiap input berubah, jalankan diagnostik dan notebook dari kernel bersih:

```powershell
.venv\Scripts\python.exe scripts/run_modeling_readiness.py
.venv\Scripts\python.exe scripts/execute_modeling_notebook.py
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m pytest -q
```

Notebook publik sengaja tidak menyimpan output kesehatan. Salinan hasil
eksekusi tetap lokal. Di Colab, simpan kode repo dan data privat di Drive,
sesuaikan `PROJECT_ROOT`, install requirements pada runtime, lalu Run all.
Tidak ada unduhan dataset kesehatan dari URL publik. Eksekusi lokal tidak
membuktikan mounting Drive atau tampilan Colab.

## Langkah yang diperlukan sebelum pelatihan

1. Konfirmasikan semantik timestamp tidur, batas hari aktivitas dan satuan
   dari bukti sumber/aplikasi; perbaiki integrasi dan kamus data bila perlu.
2. Definisikan waktu prediksi dan sesi berikutnya tanpa memilih sesi melalui
   durasi masa depan. Bentuk ulang dari seluruh sesi jika diperlukan.
3. Catat waktu tersedia setiap fitur. Riwayat harus selesai sebelum prediksi;
   jangan memakai durasi interval, akhir tidur atau jam bangun target.
4. Setelah gate data direvisi berdasarkan bukti, implementasikan split 80/20
   kronologis dengan purge overlap label dan validasi temporal pada train.
   Fit imputasi/scaling di dalam fold Pipeline; tuning RF terbatas hanya train.
5. Hitung MAE/RMSE/R² pada test identik, grafik prediksi/residual, importance
   dan analisis error. Belum ada model terbaik atau bukti mengungguli baseline.
6. Evaluasi kelayakan K-Means terpisah setelah satuan/semantik jelas;
   gunakan scaling dan silhouette/stabilitas tanpa memaksakan cluster.

Implementasi evaluasi, tuning, lag prediktif dan clustering belum dijalankan
atau dianggap selesai. Pengunci pelatihan sengaja tidak memiliki flag override.
Temuan pribadi dan tanggal sumber tidak disertakan dalam dokumentasi publik.

## Pemeriksaan lokal

Notebook diagnostik dieksekusi dari kernel bersih; salinan publik tanpa output.
Kelima grafik EDA diperiksa visual. Audit, laporan dan tabel yang dijalankan
ulang identik, dan hash CSV masukan tidak berubah. Ruff, compileall, pip check
dan pytest dijalankan; hasil rinci dilaporkan saat penyerahan. AppTest memeriksa
halaman baru dan navigasi tujuh halaman, tanpa membaca data penelitian.
Tampilan browser dashboard dan Google Colab belum diverifikasi.

Windows App Control menolak DLL PyZMQ 27.3.0 pada lingkungan lokal. Wheel
26.3.0 terverifikasi dapat menjalankan kernel; pin khusus Windows disertakan
di requirements/modeling.txt. Runner memakai direktori runtime privat di
artifacts/ dan tidak mengubah kebijakan keamanan Windows.
