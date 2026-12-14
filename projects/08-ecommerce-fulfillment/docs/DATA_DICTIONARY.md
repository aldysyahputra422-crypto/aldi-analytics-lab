# Kamus Data · Project 08

## 1. Tabel datar bersih (`02-data/orders_clean.csv` & tab `02_CLEAN_DATA` & `p08.reporting_mart`)

Grain: **1 baris = 1 pesanan 2017** (45.101 baris).

|Kolom|Tipe|Wajib|Definisi|
|---|---|---|---|
|`order_id`|`text`|Ya|ID unik pesanan dari Olist (kunci primer)|
|`customer_id`|`text`|Ya|ID pembeli per pesanan (`1:1` dengan `order_id`)|
|`order_status`|`text`|Ya|Status pesanan Olist (8 nilai: `delivered`, `shipped`, `canceled`, `unavailable`, `invoiced`, `processing`, `created`, `approved`)|
|`status_group`|`text`|Ya|Kelompok status turunan (`delivered`, `canceled`, `unavailable`, `in_progress`)|
|`purchase_date`|`date`|Ya|Tanggal kalender pembelian (`YYYY-MM-DD`, rentang `2017-01-01` s.d. `2017-12-31`)|
|`month_start`|`date`|Ya|Hari pertama bulan pembelian (`YYYY-MM-01`) untuk agregasi bulanan|
|`approved_date`|`date`|Tidak|Tanggal persetujuan pembayaran (`NULL` pada 72 pesanan)|
|`carrier_date`|`date`|Tidak|Tanggal serah pesanan ke kurir (`NULL` pada 1.144 pesanan)|
|`delivered_date`|`date`|Tidak|Tanggal diterima pelanggan (`NULL` pada 1.675 pesanan)|
|`estimated_date`|`date`|Ya|Tanggal estimasi kirim yang dijanjikan ke pelanggan|
|`customer_state`|`char(2)`|Ya|Kode 2 huruf negara bagian Brasil (UF, 27 nilai)|
|`state_name`|`text`|Ya|Nama resmi negara bagian (IBGE)|
|`ibge_region`|`text`|Ya|Makro-wilayah IBGE (`Sudeste`, `Sul`, `Nordeste`, `Centro-Oeste`, `Norte`)|
|`delivered_eval_flag`|`int` (0/1)|Ya|`1` jika `order_status = 'delivered'` dan `delivered_date IS NOT NULL` (penyebut SLA; 43.426 baris)|
|`on_time_flag`|`int` (0/1)|Ya|`1` jika `delivered_eval_flag = 1` dan `delivered_date <= estimated_date` (40.973 baris)|
|`late_flag`|`int` (0/1)|Ya|`1` jika `delivered_eval_flag = 1` dan `delivered_date > estimated_date` (2.453 baris)|
|`canceled_flag`|`int` (0/1)|Ya|`1` jika `order_status = 'canceled'` (265 baris)|
|`lead_time_days`|`int`|Tidak|`delivered_date - purchase_date` dalam hari kalender (`NULL` jika `delivered_eval_flag = 0`)|
|`days_vs_estimate`|`int`|Tidak|`delivered_date - estimated_date` dalam hari kalender; `> 0` berarti terlambat (`NULL` jika `delivered_eval_flag = 0`)|

## 2. Tabel model 3NF (`p08`)

|Tabel|Kunci primer|Baris|Peran|
|---|---|---|---|
|`p08.brazil_state`|`state_code`|27|Referensi negara bagian & makro-wilayah IBGE|
|`p08.order_status`|`status_id`|8|Referensi kode status & kelompok status|
|`p08.customer_account`|`account_id`|43.713|Entitas akun pembeli unik (`customer_unique_id`)|
|`p08.customer`|`customer_id`|45.101|Snapshot alamat pembeli per pesanan (`zip_prefix`, `city`, `state_code`)|
|`p08.orders`|`order_id`|45.101|Fakta pesanan dengan tanggal, status, dan flag anomali timestamp|

## 3. Star schema (`p08`)

|Tabel|Kunci|Baris|Peran|
|---|---|---|---|
|`p08.dim_date`|`date_key` (`YYYYMMDD`)|365|Dimensi kalender 2017 (bulan, kuartal, akhir pekan)|
|`p08.dim_geography`|`geography_key`|27|Dimensi negara bagian & makro-wilayah IBGE|
|`p08.dim_status`|`status_key`|8|Dimensi status pesanan & flag status|
|`p08.fact_order`|`order_id`|45.101|Fakta pesanan (FK ke 3 dimensi + 5 flag 0/1 + 2 ukuran hari)|
