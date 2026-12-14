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

## P09 · Kepala layanan · 14 Desember 2026 (bangun ulang per aduan)

Versi agregat 260 baris ditolak pemilik; lihat [audit](../projects/09-consumer-intelligence/docs/AUDIT.md).

|Gerbang|Status|Bukti dan tindak lanjut|
|---|---|---|
|A|PASS|[Masalah bisnis](../projects/09-consumer-intelligence/docs/BUSINESS_PROBLEM.md), [kontrak](../projects/09-consumer-intelligence/01-research/CONTRACT.md)|
|B|PASS|[Sumber](../projects/09-consumer-intelligence/docs/DATA_SOURCES.md), [kamus](../projects/09-consumer-intelligence/docs/DATA_DICTIONARY.md), [kualitas](../projects/09-consumer-intelligence/docs/DATA_QUALITY_REPORT.md). 23.074 aduan, hash cocok dengan D09-01.|
|C|PASS|[Normalisasi](../projects/09-consumer-intelligence/docs/NORMALIZATION_NOTES.md): 12 tabel 3NF, round trip ke staging tanpa selisih.|
|D|PASS|[ERD](../projects/09-consumer-intelligence/04-erd/) logis, fisik, star, lineage dari metadata PostgreSQL.|
|E|PASS|[Validasi](../projects/09-consumer-intelligence/05-sql/validation_queries.sql) PostgreSQL 14: total, kardinalitas dan delapan uji negatif lulus.|
|F|PASS|[Workbook](../projects/09-consumer-intelligence/03-spreadsheet/CFPB-2024.xlsx) 7 tab; ekspor Google Sheet cocok dengan mart (23.074 baris, 0 sel berbeda). Sheet terbuka tanpa login, hanya lihat.|
|G|PASS|[Rekonsiliasi Looker](../projects/09-consumer-intelligence/07-looker-studio/RECONCILIATION.md): 4 halaman, filter, lintas-filter, Reset, tampilan kosong; diuji tanpa login.|
|H|PASS|[Temuan](../projects/09-consumer-intelligence/docs/BUSINESS_INSIGHTS.md) dan [batas](../projects/09-consumer-intelligence/docs/LIMITATIONS.md).|
|I|BLOCKED|[Manifes](../projects/09-consumer-intelligence/docs/publication.md): Sheet, Looker, video baru 104 detik, PDF, empat ERD dan draw.io terbuka dan terunduh tanpa login. Menunggu red-team review dan rute Astro.|
