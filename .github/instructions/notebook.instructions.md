---
applyTo: "**/*.ipynb"
---

# Jupyter Notebook

- Susun bagian mengikuti CRISP-DM; jelaskan tujuan, asumsi, dan interpretasi melalui sel Markdown yang ringkas.
- Pastikan sel dapat dijalankan berurutan dari kernel bersih; pusatkan konfigurasi, seed, import, dan lokasi data di awal tanpa ketergantungan pada state tersembunyi.
- Gunakan fungsi pemrosesan yang dapat diuji dari modul proyek bila tersedia. Pertahankan alur Colab/Google Drive yang sudah digunakan kecuali diminta mengubahnya.
- Validasi data dan pemisahan temporal sebelum analisis/modeling; tampilkan ukuran sampel, periode, missing values, dan keterbatasan yang terverifikasi.
- Beri judul, satuan, label sumbu, dan legenda terbaca pada grafik; simpulkan hanya dari output yang benar-benar dihasilkan.
- Sebelum menyelesaikan perubahan notebook, jalankan `ruff check .`; perbaiki semua temuan hingga perintah berhasil dengan exit code 0.
- Sebelum dibagikan atau masuk Git, hapus output/metadata yang memuat identitas, data kesehatan pribadi, token, atau path sensitif. Laporkan apakah eksekusi penuh dari kernel bersih sudah diverifikasi.
