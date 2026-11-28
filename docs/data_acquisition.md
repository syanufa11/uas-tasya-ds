# Akuisisi Data Samsung Health

Dokumen ini merangkum sumber, ekspor, format, jumlah, rentang waktu, dan tata letak hasil akuisisi untuk project UAS. Ekspor asli, inventaris audit, dan dataset olahan memuat data kesehatan pribadi dan disimpan lokal. Dataset mentah tidak diubah.

## Sumber dan cara pengambilan

Sumber adalah ekspor lokal dari aplikasi Samsung Health pada satu profil/subjek. Ini merupakan riwayat personal, bukan sampel populasi. Artefak project mencatat ekspor lokal yang diaudit pada **18 November 2026**. Tidak ada pengambilan melalui API atau layanan jarak jauh.

Project hanya menyimpan bukti ekspor yang sudah dihasilkan. Versi aplikasi, model perangkat, dan langkah/menu yang diklik saat ekspor tidak tercatat cukup untuk direproduksi secara persis; karena itu cara yang dapat diverifikasi adalah ekspor lokal Samsung Health, bukan urutan klik tertentu. Audit berjalan dengan membaca berkas secara rekursif dan menghitung SHA-256 sebelum/sesudah, tanpa mengedit isi ekspor. Audit mencatat hash sama untuk 6.575 berkas.

## Format ekspor

Inventaris audit mencatat **6.575 berkas** dalam ekspor: **39 CSV** dan **6.536 JSON**, dalam 132 direktori turunan. Seluruh CSV menggunakan delimiter koma, satu baris preamble metadata, header di baris kedua, dan satu field kosong terminal pada baris data. Sebanyak 35 CSV ber-encoding UTF-8 dan 4 UTF-8 dengan BOM. JSON ber-encoding UTF-8; 6.535 dapat diparse dan satu berkas JSON kosong.

Parser proyek memperlakukan baris kedua sebagai header, mempertahankan field sumber, dan menolak baris malformed. Data aktivitas harian juga mempunyai JSON detail yang dirujuk oleh record CSV, sehingga pemeriksaan silang memakai 740 JSON aktivitas; JSON tersebut termasuk bagian dari total ekspor, bukan tambahan di luar 6.575.

## Berkas dan jumlah record yang relevan

| Sumber | Entitas/file CSV | File relevan | Record sumber | Hasil yang dipakai |
| --- | --- | ---: | ---: | --- |
| Aktivitas | `com.samsung.shealth.activity.day_summary` | 1 CSV, serta 740 JSON detail untuk pemeriksaan silang | 740 ringkasan harian | 740 label hari; menjadi sumber langkah dan active time |
| Tidur | `com.samsung.shealth.sleep` | 1 CSV | 653 sesi mentah | 649 tanggal bangun setelah pembersihan, pemilihan sesi, dan agregasi |

Jumlah file relevan adalah **2 CSV** untuk input tabel pipeline, ditambah **740 JSON aktivitas** yang direferensikan dan digunakan dalam pemeriksaan silang. File relevan ini merupakan subset dari inventaris 6.575 berkas. JSON lain dalam ekspor tidak otomatis menjadi fitur dataset kandidat.

Pipeline mempertahankan nilai kosong durasi tidur, tidak menjumlahkan sesi tambahan, dan mengarantina duplikasi interval/record overlap sesuai aturan implementasi. Ringkasan validasi mencatat satu kelebihan duplikasi interval dan dua record overlap yang dikarantina; hasil akhirnya 649 tanggal tidur unik. Dataset gabungan kandidat berisi 740 tanggal aktivitas, 649 tanggal dengan tidur, dan 91 tanggal aktivitas tanpa tanggal tidur berpasangan.

## Periode data

Periode aktivitas dan kalender dataset gabungan kandidat adalah **9 November 2024 sampai 18 November 2026**, inklusif. Ini adalah rentang label hari aktivitas (`day_time`), bukan bukti pengukuran kontinu tanpa celah pada setiap metrik.

Untuk tidur, timestamp mulai mentah yang tercatat berkisar **1 Februari 2025 sampai 17 November 2026**. Dataset kandidat mengatribusikan tidur ke tanggal bangun lokal Asia/Jakarta; agregat tanggal tidur mempunyai 649 tanggal. Batas hari aktivitas dan interpretasi timestamp tidur masih berstatus asumsi pipeline, sehingga periode gabungan tidak boleh dibaca sebagai konfirmasi zona waktu atau cakupan sensor.

## Struktur direktori

Folder ekspor `samsunghealth_*` tidak tersedia di workspace saat dokumentasi ini diperiksa. Nama dan tata letak berikut direkonstruksi dari path relatif inventaris audit; nama berkas sesi ekspor dapat berubah.

```text
samsunghealth_<ekspor-lokal>/             # ekspor asli, lokal dan read-only
├── csvs/
│   ├── com.samsung.shealth.activity.day_summary*.csv
│   ├── com.samsung.shealth.sleep*.csv
│   └── ...                                # entitas ekspor lainnya
└── jsons/
    ├── com.samsung.shealth.activity.day_summary/
    │   └── ...                            # detail aktivitas yang dirujuk CSV
    ├── com.samsung.shealth.sleep/
    │   └── ...                            # detail/cache terkait tidur bila tersedia
    └── ...                                # entitas dan metadata lain

data_audit/                                # hasil audit lokal, privat
├── audit_report.md
├── inventory.csv
├── sleep_data_dictionary.csv
├── task11a_verification.json
└── task13_validation.json

data_processed/                            # hasil pipeline lokal, bukan data mentah
├── samsung_health_merged.csv
└── samsung_health_merged_pretty.xlsx

scripts/
├── audit_samsung_health.py                # inventarisasi read-only ekspor
└── build_merged_dataset.py                # pembersihan, agregasi, dan integrasi

reports/
└── dataset_integration_report.md           # rincian integrasi privat
```

File hasil gabungan adalah CSV dengan satu baris per tanggal kalender dan tanggal berformat `dd/mm/yyyy`; workbook XLSX adalah salinan presentasi lokal. Inventaris dan kamus data audit berupa CSV UTF-8 dengan BOM; ringkasan validasi berupa JSON; laporan audit/integrasi berupa Markdown. Folder data lokal dan ekspor dikecualikan dari Git untuk menjaga privasi.

## Verifikasi dan reproduksi

Angka di atas dicocokkan dengan `data_audit/audit_report.md`, `data_audit/inventory.csv`, `data_audit/task13_validation.json`, dan `reports/dataset_integration_report.md`. Ringkasan pipeline menyatakan input 653 sesi tidur dan 740 aktivitas, 649 tanggal tidur, 740 baris gabungan tanpa tanggal duplikat, serta hash 6.575 file mentah terverifikasi tidak berubah pada pemeriksaan sebelumnya.

Folder ekspor mentah tidak hadir di workspace ini, jadi inventaris sumber tidak dihitung ulang saat dokumentasi ditulis. Angka berkas dan skema di sini merujuk snapshot audit lokal yang tersimpan, bukan pemindaian langsung baru. Bila ekspor tersedia pada komputer pemilik, audit dapat diulang dari root project:

```powershell
python scripts/audit_samsung_health.py
python scripts/build_merged_dataset.py
```

Audit meminta tepat satu folder `samsunghealth_*`. Pipeline build menulis artefak ke `data_audit/` dan `data_processed/`; jalankan hanya bila memang ingin memperbarui hasil olahan. Dataset mentah tidak menjadi target tulis skrip audit maupun pipeline.

## Rujukan project

- [Panduan integrasi dataset](dataset_integration.md)
- [Kebutuhan data Samsung Health](samsung-health-data-requirements.md)
- [Laporan integrasi lokal](../reports/dataset_integration_report.md)
- [Skrip audit read-only](../scripts/audit_samsung_health.py)
- [Skrip pipeline dataset kandidat](../scripts/build_merged_dataset.py)
