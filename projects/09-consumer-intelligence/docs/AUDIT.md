# Audit artefak lama · 14 Desember 2026

Pilot pertama (commit `0a0eef3`) ditolak pemilik karena dangkal. Audit ini mencatat penyebabnya sebelum artefak diganti.

|Temuan|Akar masalah|Perbaikan|
|---|---|---|
|23.074 aduan diringkas menjadi 260 baris bulan × produk × isu|Agregasi dilakukan sebelum pemodelan. Perusahaan, negara bagian, sub-produk, sub-isu, kanal, respons dan tag ikut terbuang.|Grain dikembalikan ke satu baris per aduan. 14 dari 15 kolom terstruktur dipertahankan (tanpa ZIP code).|
|Model hanya dua dimensi (produk, isu)|Normalisasi dilakukan pada data agregat, sehingga dependensi asli tidak terlihat.|12 tabel 3NF dari data asli, termasuk tabel penghubung `complaint_tag`.|
|Dashboard Looker tersimpan dengan filter default "Kartu prabayar"|Filter tersimpan saat menyunting.|Default seluruh 2024 dan semua produk. Diuji ulang setelah Reset.|
|Label "Kompensasi" pada kartu KPI|Hitungan aduan berstatus `Closed with monetary relief` diberi nama yang terdengar seperti nilai uang.|Label diganti menjadi "Aduan ganti rugi uang", tanpa simbol mata uang.|
|Sheet 13 tab, pivot hanya dari ringkasan|Workbook dibangun dari agregat.|10 tab dari data mentah per aduan: log before → after, 1NF → 2NF → 3NF bertahap, rumus bernama, pivot asli dan kontrol QA.|
|ERD tiga halaman, dua entitas|Mengikuti model agregat.|Empat halaman hitam-putih: logis, fisik, star schema, lineage.|

**Cadangan sebelum perubahan** (di luar Git, berisi salinan Google): ekspor Sheet lama `09-sheet-before.xlsx`, tangkapan Looker lama `looker-before.png`, ekspor Sheet baru `09-sheet-after.xlsx`. Riwayat Git menyimpan semua berkas pilot lama.

**Yang dipertahankan:** tautan Google Sheet, laporan Looker Studio dan folder Drive yang sama. Laporan Looker disambungkan ulang ke tab per aduan, bukan dibuat duplikat.
