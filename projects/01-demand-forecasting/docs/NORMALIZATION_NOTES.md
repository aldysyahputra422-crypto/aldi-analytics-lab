# Catatan Normalisasi Bertahap (1NF → 2NF → 3NF → Star Schema) — Project 01

Normalisasi diterapkan bertahap hanya pada pelanggaran yang benar-benar ada pada data Kota 3 FreshRetailNet-50K. Seluruh ketergantungan fungsional diverifikasi dengan kueri pada 18.536 baris.

## Tahap 1 — 1NF (Menghilangkan Kolom Multi-Nilai)
- **Pelanggaran yang ditemukan**: Dua kolom pada raw (`hours_sale` dan `hours_stock_status`) masing-masing menyimpan **24 nilai dipisah koma dalam satu sel** pada seluruh 18.536 baris.
- **Tindakan**:
  - Memecah keduanya ke tabel anak `p01.hourly_observation` dengan kunci majemuk `(obs_id, hour_of_day)` (`0..23`), menghasilkan **444.864 baris** (`18.536 × 24`).
  - Menyimpan metrik harian (`sale_amount`, `stock_hour6_22_cnt`, `discount`, `pred_lag7`, `pred_ma4`) **hanya sekali** di `p01.daily_observation` agar tidak terjadi penggandaan 24× saat agregasi harian.
- **Bukti lossless**: Penjumlahan ulang `is_stockout` untuk `hour_of_day BETWEEN 6 AND 21` di `hourly_observation` cocok 100% dengan `stock_hour6_22_cnt` pada seluruh 18.536 baris (`0` selisih).

## Tahap 2 — 2NF (Menghilangkan Ketergantungan Parsial pada Kunci Majemuk)
- **Pelanggaran yang ditemukan**: Kunci alami observasi harian adalah `(store_id, product_id, dt)`. Terdapat dua kelompok atribut yang hanya bergantung pada sebagian kunci:
  1. `holiday_flag` dan `iso_weekday` hanya bergantung pada `dt` → dipisah ke `p01.calendar_date` (7 baris).
  2. `precpt`, `avg_temperature`, `avg_humidity`, `avg_wind_level` bergantung hanya pada `(store_id, dt)` (terverifikasi 0 konflik nilai di seluruh produk pada toko dan hari yang sama) → dipisah ke `p01.store_day_weather` (707 baris = 101 toko × 7 hari).
- **Kunci di `daily_observation`**: `obs_id` sebagai PK pengganti dengan `UNIQUE (store_id, product_id, dt)` dan FK komposit `(store_id, dt) → store_day_weather`.

## Tahap 3 — 3NF (Menghilangkan Ketergantungan Transitif)
- **Pelanggaran yang ditemukan**:
  1. Geografi toko: `store_id → city_id` (terverifikasi 1:1 per toko) → dipisah ke `p01.city` (1 baris) dan `p01.store` (101 baris).
  2. Hierarki produk 5 tingkat: terverifikasi deterministik penuh (`0` pelanggaran pada 173 SKU):
     `product_id → third_category_id → second_category_id → first_category_id → management_group_id`.
     Dipisah menjadi 5 tabel: `management_group` (7), `first_category` (23), `second_category` (43), `third_category` (96), `product` (173).
- **Total model 3NF**: 11 tabel relasional dengan 12 constraint FK eksplisit.

## Tahap 4 — Star Schema & Reporting Mart (Untuk Analitik & BI)
- **Fakta**: `p01.fact_forecast_eval` (18.536 baris, 1 baris per `(store_id, product_id, dt)`) dengan ukuran aditif (`sale_amount`, `pred_lag7`, `pred_ma4`, `abs_err_*`, `signed_err_*`, `stockout_hours`) dan flag 0/1.
- **Dimensi**: `dim_date` (7), `dim_store` (101), `dim_product` (173), `dim_stockout_band` (4).
- **Reporting Mart**: View `p01.reporting_mart` (18.536 baris × 31 kolom) yang menjadi sumber tunggal bagi tab `02_CLEAN_DATA` dan Looker Studio.
