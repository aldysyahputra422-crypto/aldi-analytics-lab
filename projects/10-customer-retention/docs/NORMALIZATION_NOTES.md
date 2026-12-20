# Catatan Normalisasi (1NF → 2NF → 3NF → Star Schema)

Normalisasi dilakukan bertahap berdasarkan ketergantungan fungsional (*functional dependencies*) yang diverifikasi langsung pada 397.884 baris bersih di PostgreSQL 14.

## Tahap 1 — 1NF (First Normal Form)
- **Masalah pada data mentah**: satu invoice memiliki banyak item (dalam `01_RAW_DATA` dan sampel `04_1NF` terdapat beberapa `StockCode` per `InvoiceNo`, serta 5.192 pasangan `(InvoiceNo, StockCode)` yang muncul lebih dari sekali pada invoice yang sama).
- **Tindakan**: memecah struktur menjadi satu baris per item transaksi dan menetapkan kunci primer atomik `line_id` (1..397.884), setiap sel bernilai tunggal dan bertipe tegas (`date`, `integer`, `numeric`).

## Tahap 2 — 2NF (Second Normal Form)
- **Ketergantungan parsial yang ditemukan**:
  - `invoice_no → customer_id, invoice_date, invoice_ts, country_name` (berulang rata-rata 21,5× per invoice).
  - `stock_code → canonical_description, is_non_product` (berulang rata-rata 108,6× per SKU).
- **Verifikasi penting yang TIDAK dipindah ke `product`**:
  - `stock_code` **tidak** menentukan `unit_price` — harga satuan berubah antar waktu dan volume pembelian, sehingga `unit_price` wajib tetap di `invoice_line`.
  - Deskripsi per baris (`line_description`) juga memiliki variasi kecil historis; disimpan di `invoice_line`, sedangkan deskripsi paling sering disimpan sebagai `canonical_description` di `product`.
- **Tindakan**: memisahkan entitas `invoice`, `product`, dan `invoice_line`.

## Tahap 3 — 3NF (Third Normal Form)
- **Ketergantungan transitif yang ditemukan**:
  - `invoice_no → customer_id → cohort_month, first_invoice_date` (atribut kohort bergantung pada pelanggan, bukan pada tiap invoice).
  - `invoice_no → country_id → country_name, region_group` (`region_group` bergantung pada negara, bukan pada invoice).
- **Verifikasi penting yang TIDAK dipindah ke `customer`**:
  - Uji data menunjukkan ada pelanggan yang bertransaksi dari lebih dari satu negara (8 pelanggan memiliki ≥2 negara invoice). Oleh karena itu, `country_id` tetap menjadi FK pada `invoice`, bukan pada `customer`.
- **Hasil akhir 3NF (5 tabel)**: `country` (37 baris), `customer` (4.338 baris), `product` (3.665 baris), `invoice` (18.532 baris), `invoice_line` (397.884 baris).
- **Uji lossless**: `EXCEPT ALL` dua arah antara tabel staging dan join 5 tabel 3NF menghasilkan **0 baris selisih**.

## Lapisan analitik — Star Schema (`fact_invoice`)
- **Grain**: satu baris = satu invoice positif bersih (`invoice_no`, 18.532 baris).
- **Dimensi**: `dim_date` (374 hari), `dim_cohort` (13 bulan), `dim_customer` (4.338 pelanggan), `dim_country` (37 negara).
- **Flag non-aditif aman untuk BI**: atribut tingkat pelanggan (`is_first_invoice_flag`, `mature_cohort_customer_flag`, `m1_retained_customer_flag`, `repeat_customer_flag`) hanya diisi `1` pada `invoice_seq = 1` sehingga `SUM(...)` di Sheets dan Looker Studio selalu akurat tanpa hitung ganda.
