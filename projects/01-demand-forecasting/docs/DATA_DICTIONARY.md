# Kamus Data — Project 01

## 1. Sumber Mentah Publik (`02-data/forecast_raw_public.csv`, 18.536 baris × 19 kolom)

| Kolom | Tipe | Arti |
| --- | --- | --- |
| `city_id` | integer | ID kota (seluruh baris bernilai `3`) |
| `store_id` | integer | ID toko (101 toko unik) |
| `management_group_id` | integer | ID kelompok manajemen tingkat atas (7 grup: 0–6) |
| `first_category_id` | integer | ID kategori tingkat 1 (23 kategori) |
| `second_category_id` | integer | ID kategori tingkat 2 (43 kategori) |
| `third_category_id` | integer | ID kategori tingkat 3 (96 kategori) |
| `product_id` | integer | ID SKU (173 SKU unik) |
| `dt` | date | Tanggal evaluasi (`2024-06-26` s.d. `2024-07-02`) |
| `sale_amount` | numeric(10,4) | Indeks penjualan harian terstandardisasi (bukan unit/rupiah) |
| `hours_sale` | text (CSV 24 elemen) | Vektor 24 angka indeks penjualan jam `00` s.d. `23` (melanggar 1NF di raw) |
| `stock_hour6_22_cnt` | smallint | Jumlah jam kosong pada jendela 06–21 (`0` s.d. `16`) |
| `hours_stock_status` | text (CSV 24 elemen) | Vektor 24 status biner `0`/`1` per jam `00` s.d. `23` (`1` = kosong) |
| `discount` | numeric(8,4) | Rasio harga setelah diskon (`0.0` s.d. `1.0`) |
| `holiday_flag` | smallint | `1` pada akhir pekan/hari libur (`2024-06-29`, `2024-06-30`), `0` lainnya |
| `activity_flag` | smallint | `1` bila ada aktivitas promosi, `0` tidak ada |
| `precpt` | numeric(8,4) | Curah hujan harian pada grain `(store_id, dt)` |
| `avg_temperature` | numeric(8,4) | Suhu rata-rata harian pada grain `(store_id, dt)` |
| `avg_humidity` | numeric(8,4) | Kelembapan rata-rata harian pada grain `(store_id, dt)` |
| `avg_wind_level` | numeric(8,4) | Tingkat angin rata-rata harian pada grain `(store_id, dt)` |

## 2. Mart Pelaporan & Tab `02_CLEAN_DATA` (`02_CLEAN_DATA!A1:AB18537`)

| Kolom | Nama | Tipe | Rumus / Definisi |
| --- | --- | --- | --- |
| A | `obs_id` | integer | Kunci pengganti unik 1..18536 untuk `(store_id, product_id, dt)` |
| B | `dt` | date | Tanggal evaluasi ISO (`YYYY-MM-DD`) |
| C | `day_name` | text | Nama hari bahasa Indonesia (`Senin`–`Minggu`) |
| D | `holiday_flag` | smallint (0/1) | Penanda akhir pekan / hari libur |
| E–F | `store_label`, `store_id` | text, integer | Label `Store <id>` dan ID numerik |
| G–H | `mgmt_group_label`, `management_group_id` | text, integer | Label `MG <id>` dan ID numerik |
| I–J | `first_cat_label`, `first_category_id` | text, integer | Label `Cat <id>` dan ID numerik |
| K–L | `product_label`, `product_id` | text, integer | Label `SKU <id>` dan ID numerik |
| M | `stockout_band` | text | `0 jam (tersedia)`, `1-4 jam`, `5-11 jam`, `12-16 jam (parah)` |
| N | `sale_amount` | numeric(10,4) | Indeks penjualan aktual |
| O | `pred_lag7` | numeric(10,4) | Indeks aktual `dt - 7 hari` dari `train` |
| P | `pred_ma4` | numeric(10,6) | Rata-rata aktual `dt - 7, 14, 21, 28 hari` dari `train` |
| Q | `abs_err_lag7` | numeric(10,4) | `|pred_lag7 - sale_amount|` |
| R | `abs_err_ma4` | numeric(10,6) | `|pred_ma4 - sale_amount|` |
| S | `signed_err_lag7` | numeric(10,4) | `pred_lag7 - sale_amount` |
| T | `signed_err_ma4` | numeric(10,6) | `pred_ma4 - sale_amount` |
| U | `stockout_hours` | smallint | Jam kosong pukul 06–21 (`0`–`16`) |
| V | `stockout_day_flag` | smallint (0/1) | `1` bila `stockout_hours > 0` |
| W | `full_day_oos_flag` | smallint (0/1) | `1` bila `stockout_hours = 16` |
| X | `zero_sale_flag` | smallint (0/1) | `1` bila `sale_amount = 0` |
| Y | `discount` | numeric(8,4) | Rasio diskon harian |
| Z | `discount_zero_flag` | smallint (0/1) | `1` bila `discount = 0` (32 baris) |
| AA | `activity_flag` | smallint (0/1) | Penanda promosi |
| AB | `train4w_oos_days` | smallint (0–4) | Jumlah hari kosong pada 4 observasi train pembentuk MA4 |
