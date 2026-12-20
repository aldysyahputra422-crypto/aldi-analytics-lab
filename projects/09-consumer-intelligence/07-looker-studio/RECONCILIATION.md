# Rekonsiliasi Looker Studio · 14 Desember 2026

Laporan: [09 - Respons pengaduan pembayaran | CFPB 2024](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81). Sumber: tab `02_CLEAN_DATA` di Google Sheet, satu baris per aduan. Rumus ukuran di [katalog KPI](../docs/KPI_CATALOG.md).

## Halaman

|Halaman|Isi|Tangkapan (tanpa login)|
|---|---|---|
|1 · Ringkasan eksekutif|6 KPI, tren aduan dan tingkat terlambat per bulan, isu terbanyak, jenis respons, tingkat terlambat per produk, tabel perusahaan|[01-ringkasan.png](01-ringkasan.png)|
|2 · Isu dan akar masalah|Tabel isu (volume, terlambat, tingkat, ganti rugi), isu × respons, sub-produk dengan keterlambatan terbanyak, tren per produk|[02-isu.png](02-isu.png)|
|3 · Perusahaan dan respons|Perusahaan dengan keterlambatan terbanyak, sebaran volume vs terlambat, tingkat per kanal dan wilayah, perusahaan × respons|[03-perusahaan.png](03-perusahaan.png)|
|4 · Detail dan pengecualian|6 KPI, filter tepat waktu/kanal/respons, tabel per aduan dengan baris terlambat di atas|[04-detail.png](04-detail.png)|

Filter tanggal, produk, isu, perusahaan dan wilayah tampil di semua halaman. Default: seluruh 2024, semua produk.

## Skenario uji (mode lihat)

|Skenario|Aduan|Tingkat tepat waktu|Tingkat terlambat|Ganti rugi uang|Perusahaan|SQL|
|---|---:|---:|---:|---:|---:|---|
|Default|23.074|96,43%|3,57%|3.103|436|Cocok|
|Produk = Prepaid card|6.323|93,09%|6,91%|1.687|124|Cocok|
|Tanggal 1 Okt–31 Des 2024|6.222|95,11%|4,89%|720|236|Cocok|
|Isu = Fraud or scam|6.173|98,49%|1,51%|425|268|Cocok|
|Perusahaan = Incomm Holdings Inc.|970|66,60%|33,40%|0|1|Cocok|
|Wilayah = Midwest|3.410|96,19%|3,81%|439|173|Cocok|
|Filter produk di halaman 1, lalu buka halaman 4 (Money transfer)|16.751|–|2,30%|1.416|407|Cocok (terlambat 386, ganti rugi apa pun 2.170)|
|Lintas-filter: klik bar `Trouble using the card`|3.319|91,77%|8,23%|–|–|Cocok|
|Halaman 4: Tepat waktu = Yes|22.251|–|0,00%|3.086|392|Cocok (ganti rugi apa pun 4.130)|
|Rentang Januari 2025 (di luar data)|0|Tidak ada data|Tidak ada data|Tidak ada data|0|Tampilan kosong wajar|

Reset mengembalikan nilai default setelah setiap skenario.

## Akses

Diuji dengan browser Chromium baru tanpa akun: keempat halaman memuat data, Sheet terbuka dalam mode hanya lihat, folder Drive dapat dibuka. Laporan terbuka dalam mode lihat; tidak ada akses sunting bagi pengunjung tanpa akun.
