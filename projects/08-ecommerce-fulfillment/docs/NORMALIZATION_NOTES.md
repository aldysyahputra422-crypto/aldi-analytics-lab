# Catatan Normalisasi Bertahap · Project 08

Dokumentasi transformasi dari tabel datar `02_CLEAN_DATA` (45.101 baris) ke bentuk normal 1NF → 2NF → 3NF sesuai `orchestration/DATA_MODEL_STANDARD.md`.

## 1. Tahap 1NF (`04_1NF`)

- **Pemeriksaan:** setiap sel pada data pesanan 2017 sudah bersifat atomik (tidak ada array/multi-nilai dalam satu sel) dan setiap baris memiliki kunci primer unik `order_id`.
- **Tindakan:** menstandarkan tipe tanggal ke `YYYY-MM-DD`, menghapus kolom turunan (`status_group`, `month_start`, flag 0/1, `lead_time_days`, `days_vs_estimate`), dan mempertahankan 15 atribut atomik per pesanan.
- **Hasil:** 1 tabel, 45.101 baris, grain 1 baris = 1 pesanan.

## 2. Tahap 2NF (`05_2NF`)

- **Pemeriksaan:** kunci primer `order_id` adalah kunci tunggal (bukan komposit), sehingga tidak terdapat ketergantungan parsial secara formal. Namun, atribut pembeli (`customer_unique_id`, `zip_prefix`, `city`, `state_code`) diulang bila suatu akun membeli lebih dari sekali, dan snapshot alamat terikat pada `customer_id`.
- **Tindakan:** memisahkan entitas `customer` (45.101 baris, PK `customer_id`) dan `customer_account` (43.713 baris, PK `account_id`, UK `customer_unique_id`) dari `orders` (45.101 baris, PK `order_id`, FK/UK `customer_id`).
- **Temuan kunci:** 1.388 pesanan merupakan pembelian berulang oleh akun yang sudah ada (45.101 pesanan / 43.713 akun = rata-rata 1,03 pesanan per akun).

## 3. Tahap 3NF (`06_3NF`)

- **Pemeriksaan ketergantungan transitif:**
  1. `customer_id → state_code → (state_name, ibge_region)`: nama negara bagian dan makro-wilayah IBGE bergantung pada `state_code`, bukan langsung pada `customer_id`.
  2. `order_id → status_code → (status_group, is_delivered, is_canceled)`: atribut kelompok status bergantung pada `status_code`, bukan pada `order_id`.
- **Tindakan:** mengekstrak 2 tabel referensi:
  - `brazil_state` (27 baris, PK `state_code`)
  - `order_status` (8 baris, PK `status_id`, UK `status_code`)
- **Hasil akhir 3NF:** 5 tabel (`brazil_state`, `order_status`, `customer_account`, `customer`, `orders`) terverifikasi lossless via `EXCEPT ALL` dua arah di `05-sql/validation_queries.sql`.

## 4. Lapisan Analitik (Star Schema & Mart)

- Dari 5 tabel 3NF dibangun star schema 4 tabel: `dim_date` (365 hari 2017), `dim_geography` (27 UF), `dim_status` (8 status), dan `fact_order` (45.101 baris, grain 1 pesanan).
- View `p08.reporting_mart` mengekspor 19 kolom datar yang menjadi sumber `02_CLEAN_DATA` dan Looker Studio.
