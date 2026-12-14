# Laporan Kualitas Data · Project 08

Ringkasan temuan profil dan pembersihan dari `02-data/profile.json` dan `02-data/cleaning_log.csv`. Semua angka berasal langsung dari eksekusi `run.py`.

## 1. Cakupan & integritas kunci

- **Sumber penuh:** 99.441 pesanan (Sep 2016–Okt 2018), 0 `order_id` duplikat, 100% cocok dengan `olist_customers_dataset.csv` pada `customer_id`.
- **Lingkup 2017 (C1):** 45.101 pesanan dipertahankan (`2017-01-01` s.d. `2017-12-31`); 329 pesanan 2016 dan 54.011 pesanan 2018 dikecualikan untuk menjaga perbandingan tahun kalender penuh.
- **Spasi berlebih (C7):** 0 baris ditemukan pada seluruh kolom teks.
- **Validitas wilayah:** seluruh 27 kode UF pada 45.101 pesanan cocok 100% dengan tabel referensi IBGE (`brazil_state.csv`).

## 2. Nilai kosong (NULL) — C2

|Kolom|Baris kosong (2017)|Persen|Tindakan|
|---|---:|---:|---|
|`order_approved_at`|72|0,16%|Dibiarkan `NULL` (tidak diimputasi)|
|`order_delivered_carrier_date`|1.144|2,54%|Dibiarkan `NULL` (pesanan belum/tidak diserahkan ke kurir)|
|`order_delivered_customer_date`|1.675|3,71%|Dibiarkan `NULL` (1.673 non-`delivered` + 2 `delivered` tanpa tanggal)|

## 3. Anomali yang ditemukan & kebijakan penanganan

|Aturan|Anomali|Jumlah baris|Contoh ID asli|Tindakan|
|---|---|---:|---|---|
|C3|Timestamp lokal & estimasi berakhiran `00:00:00`|45.101|`e481f51cbdc54678b7cc49136f2d6af7`|Diseragamkan ke tanggal kalender ISO `YYYY-MM-DD` untuk konsistensi perbandingan SLA harian|
|C4|Timestamp `delivered < carrier`|19 (16 pada level tanggal)|`1cc3ae63c2c76878602c60e4979702c7`|Ditandai `carrier_after_delivered = true`; tanggal asli dipertahankan tanpa diubah|
|C5|Timestamp `carrier < approved`|84 (57 pada level tanggal)|`1378f960135061501c5870067432a362`|Ditandai `approved_after_carrier = true`; tanggal asli dipertahankan tanpa diubah|
|C6|Status `delivered` tetapi `delivered_date` kosong|2|`2d1e2d5bf4dc7227b3bfebb81328c15f`, `f5dd62b788049ad9fc0526e3ad11a097`|Baris dipertahankan, namun dikecualikan dari penyebut SLA (`delivered_eval_flag = 0`)|

## 4. Validasi PostgreSQL & Spreadsheet

- **Round-trip lossless 3NF:** `p08.stage` vs join 5 tabel 3NF menghasilkan 0 baris selisih (`EXCEPT ALL` dua arah).
- **Uji constraint negatif:** 8 skenario pelanggaran (PK duplikat, FK tidak valid, UK `customer_id` duplikat, pembelian di luar 2017, `delivered < purchase`, `estimated < purchase`, flag `on_time + late != delivered_eval`, dan `status_code` duplikat) seluruhnya ditolak oleh PostgreSQL 14.
- **Rekonsiliasi Sheet vs SQL:** tab `09_QA_DICTIONARY` mencocokkan 8 metrik utama workbook terhadap PostgreSQL dengan status `OK` (selisih = 0).
