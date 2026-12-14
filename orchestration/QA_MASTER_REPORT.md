# Gerbang penerimaan

`PASS`: bukti diperiksa; `FAIL`: uji menunjukkan cacat; `BLOCKED`: bukti atau prasyarat belum tersedia. Status awal semua gerbang 01–10: **BLOCKED**, menunggu hasil riset dan implementasi. Satu gerbang kritis belum lulus berarti proyek belum selesai.

|Gerbang|Bukti minimum|
|---|---|
|A Riset|Keputusan, sumber dan kutipan terlokasi; relevansi pekerjaan; batas klaim|
|B Data|Izin, hash raw, cakupan, profil, kamus, log, uji ulang|
|C Normalisasi|FD, kunci, 1–3NF dan perbandingan multiset|
|D Diagram|Kontrak SQL sama dengan model, relasi dan diagram terbaca|
|E PostgreSQL|Eksekusi bersih, uji constraint negatif, grain dan rekonsiliasi|
|F Sheets|Workbook nyata, tinjauan visual, tanpa freeze, filter, rumus relatif dan pivot sesuai SQL|
|G Looker Studio|Sumber tepat, tipe, waktu, filter, agregasi, refresh, kredensial dan akses keluar akun|
|H Insight|Temuan terukur, risiko, hipotesis, rekomendasi, prioritas dan batas|
|I Publikasi|Tautan berkas aman, SQL, demo, laporan dan rute Astro terbuka tanpa login|

Gerbang pilot sebelum replikasi: A–H serta distribusi Google dan demo tanpa login. Integrasi situs final lintas proyek tetap wajib untuk I. Catat pemilik, tanggal, bukti dan perbaikan per gerbang.

## P09 · Kepala layanan · 14 Desember 2026

|Gerbang|Status|Bukti dan tindak lanjut|
|---|---|---|
|A|PASS|[Keputusan dan batas geografis](../projects/09-consumer-intelligence/01-research/CONTRACT.md)|
|B|PASS|[Audit dan kamus](../projects/09-consumer-intelligence/02-data/METHOD.md), hash privat cocok dengan catatan D09-01.|
|C|PASS|[Normalisasi](../projects/09-consumer-intelligence/03-spreadsheet/prepare.py), 260 kombinasi sebelum dan sesudah join; selisih dua arah kosong.|
|D|PASS|[Model](../projects/09-consumer-intelligence/04-erd/) dan DDL: dua FK wajib, PK gabungan, dua dimensi dengan label unik.|
|E|PASS|[Validasi](../projects/09-consumer-intelligence/05-sql/validation_queries.sql) di PostgreSQL 14: skema uji baru, uji negatif dan rekonsiliasi lulus.|
|F|BLOCKED|[Workbook](../projects/09-consumer-intelligence/03-spreadsheet/CFPB-2024.xlsx), pivot Google dan kontrol cocok. Tautan Google masih memerlukan akun.|
|G|BLOCKED|[Lima skenario saat login](../projects/09-consumer-intelligence/07-looker-studio/RECONCILIATION.md) cocok. Ulangi tanpa akun setelah izin lihat tersimpan.|
|H|PASS|[Laporan](../projects/09-consumer-intelligence/08-insights/REPORT.md): perbandingan per produk dan triwulan, hipotesis serta uji dengan pembanding.|
|I|BLOCKED|[Manifes](../projects/09-consumer-intelligence/docs/publication.md). Periksa kembali izin folder, pemutaran video dan laporan tanpa akun sebelum replikasi. Rute Astro belum dibuat.|
