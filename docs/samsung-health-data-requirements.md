# Kebutuhan Data Project Samsung Health

Dokumen ini merangkum kebutuhan data untuk analisis aktivitas fisik dan tidur,
serta kelayakan supervised regression. Variabel yang tersedia belum otomatis
layak menjadi fitur model. Semantik, satuan, waktu ketersediaan, dan urutan
temporalnya harus diverifikasi terlebih dahulu.

## Cakupan variabel

- `date`
- `sleep_duration_minutes`
- `sleep_interval_minutes`
- `sleep_start_local`
- `sleep_end_local`
- `bedtime_hour`
- `wake_hour`
- `step_count`
- `active_time_minutes`
- `secondary_sleep_session_count`
- `day_of_week`
- `is_weekend`

## 1. Kebutuhan informasi analisis aktivitas fisik dan tidur

Data perlu mendukung ringkasan harian mengenai:

- **Tidur:** durasi, waktu mulai dan berakhir, jam tidur dan bangun, serta
  jumlah sesi sekunder.
- **Aktivitas fisik:** jumlah langkah dan durasi aktif.
- **Konteks kalender:** tanggal, hari dalam minggu, dan status akhir pekan.
- **Kualitas data:** kelengkapan, tanggal tanpa observasi, duplikasi, nilai
  tidak wajar, dan konsistensi atribusi tanggal.

Analisis hubungan aktivitas dan tidur harus mempertimbangkan urutan waktu.
Aktivitas yang tercatat pada tanggal kalender yang sama belum tentu terjadi
sebelum sesi tidur. Analisis aktivitas sebelum tidur memerlukan aturan cutoff
yang ditetapkan relatif terhadap waktu mulai tidur. Hubungan yang ditemukan
bersifat deskriptif dan tidak membuktikan sebab-akibat.

## 2. Kebutuhan fitur supervised regression

Sebelum memilih fitur, tetapkan waktu prediksi dan dokumentasikan kapan setiap
nilai tersedia. Fitur hanya dapat digunakan jika sudah diketahui pada saat
prediksi. Kandidat yang mungkin dipertimbangkan setelah validasi:

- `day_of_week` dan `is_weekend` sebagai konteks kalender;
- aktivitas dari hari sebelumnya, misalnya `step_count` atau
  `active_time_minutes` dalam bentuk lag;
- riwayat tidur sebelumnya, jika tidak tumpang-tindih dengan sesi target dan
  sudah tersedia sebelum prediksi.

Aktivitas pada tanggal target hanya dapat dipakai jika pencatatannya lengkap
sebelum waktu prediksi. Jika tidak, gunakan nilai lag yang memang tersedia saat
itu. Kolom waktu tidur target tidak boleh dipilih sebagai fitur hanya karena
berkorelasi dengan durasi tidur.

## 3. Variabel target yang direncanakan

Target yang direncanakan adalah `sleep_duration_minutes` untuk sesi tidur
berikutnya. Definisi sesi berikutnya harus ditetapkan tanpa memilih sesi
berdasarkan durasi yang baru diketahui setelah sesi selesai. Pemilihan sesi
terpanjang per tanggal bangun bersifat retrospektif, sehingga belum memenuhi
definisi target prospektif.

Sumber `sleep_duration_minutes` dan konsistensinya dengan waktu mulai serta
berakhir harus diverifikasi sebelum target dinyatakan layak. Belum ada model
yang dilatih berdasarkan target ini.

## 4. Variabel yang berpotensi menyebabkan data leakage

Untuk target durasi tidur, variabel dari sesi target berikut berisiko
membocorkan target secara langsung atau tidak langsung:

- `sleep_interval_minutes`
- `sleep_start_local`
- `sleep_end_local`
- `bedtime_hour`
- `wake_hour`
- `secondary_sleep_session_count`, jika baru dihitung setelah semua sesi pada
  tanggal target diketahui

`step_count` dan `active_time_minutes` pada tanggal target juga berisiko jika
nilainya baru lengkap setelah waktu prediksi. `date`, `day_of_week`, dan
`is_weekend` perlu dinilai sesuai rancangan waktu prediksi. Variabel-variabel
tersebut tidak otomatis leakage, tetapi juga tidak otomatis layak sebagai
fitur. Catat waktu ketersediaan setiap fitur dan gunakan hanya informasi yang
telah tersedia saat prediksi.

## 5. Konsistensi tanggal dan satuan

- Tetapkan format tanggal dan zona waktu secara konsisten. Integrasi saat ini
  menggunakan format `dd/mm/yyyy`.
- Verifikasi semantik `sleep_start_local` dan `sleep_end_local`, termasuk
  offset zona waktu dan cara mengatribusikan sesi ke tanggal.
- Integrasi saat ini mengatribusikan tidur ke tanggal bangun Asia/Jakarta
  berdasarkan asumsi sumber waktu yang masih perlu dikonfirmasi.
- Nyatakan `sleep_duration_minutes`, `sleep_interval_minutes`, dan
  `active_time_minutes` dalam menit secara konsisten.
- Verifikasi konversi satuan sumber untuk `active_time_minutes`, serta definisi
  batas hari dan cakupan pencatatan `step_count` dan durasi aktif.
- Bedakan nilai hilang dari nol. Hari tanpa observasi tidak boleh otomatis
  diisi dengan nilai nol.

## 6. Kebutuhan jumlah data untuk evaluasi kronologis

Evaluasi memerlukan observasi valid yang tersusun kronologis dan rentang waktu
yang cukup untuk pelatihan, validasi temporal, serta pengujian. Periode paling
baru disisihkan sebagai test set dan tidak digunakan untuk fitting atau tuning.
Jika jendela fitur atau label sesi tumpang-tindih, terapkan purge atau embargo
temporal yang sesuai agar informasi tidak bocor antar-split.

Kecukupan data harus dinilai dari jumlah observasi valid, cakupan waktu,
kelengkapan, serta variasi target aktual. Tidak ada ambang jumlah sampel yang
dapat ditetapkan tanpa memeriksa data yang tersedia. Pemisahan kronologis tidak
menjamin evaluasi bermakna bila bagian train atau test terlalu kecil atau
targetnya tidak bervariasi.

## Status dan prasyarat

Validasi batas hari aktivitas, satuan aktivitas, atribusi zona waktu, dan
definisi target prospektif belum tuntas. Karena itu, supervised regression
masih tertahan dan belum ada klaim performa model. Pelatihan baru dapat
dipertimbangkan setelah semantik sumber, satuan, waktu ketersediaan fitur,
definisi target, dan kelayakan evaluasi kronologis dikonfirmasi.
