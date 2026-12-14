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
