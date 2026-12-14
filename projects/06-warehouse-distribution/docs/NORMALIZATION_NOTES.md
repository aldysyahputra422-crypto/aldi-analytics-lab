# Catatan Normalisasi (1NF → 2NF → 3NF) — Project 06

## 1. Ketergantungan Fungsional (Functional Dependencies)
Pada data hasil pembersihan (`02_CLEAN_DATA`, grain = `pick_id`):
- `pick_id → wave_number, reference, size_us, size_nonstandard_flag, location_code, operator_name, quantity_to_pick`
- `wave_number → wave_date, order_count, ordered_units`
- `reference → abc_code, sector`
- `abc_code → class_label` (ketergantungan transitif melalui `reference`)
- `location_code → aisle_code, is_mapped, coord_x, coord_y, coord_z`
- `aisle_code → zone_group` (ketergantungan transitif melalui `location_code`)
- Relasi `wave_number ↔ operator_name` bersifat **many-to-many (M:N)**: 23 dari 1.568 gelombang dikerjakan oleh 2 operator (total 1.591 pasangan unik).

## 2. Evaluasi Tahap demi Tahap

### 1NF — Diperlukan
- **Masalah pada raw:** `Picking_Wave.csv` belum memiliki primary key eksplisit, kolom `locations` membawa spasi kanan, dan `wave_date` berada di tabel terpisah (`Customer_Order.csv`) dengan banyak baris per gelombang.
- **Tindakan (tab `04_1NF`):** Menambahkan primary key atomik `pick_id`, memangkas spasi, memastikan setiap sel berisi satu nilai atomik, dan memetakan satu `wave_date` deterministik per gelombang.

### 2NF — Diperlukan
- **Masalah pada 1NF:** Atribut gelombang (`wave_date`, `order_count`, `ordered_units`), produk (`abc_code`, `sector`), dan lokasi (`aisle_code`, `is_mapped`, `coord_x/y/z`) berulang hingga puluhan ribu kali di setiap baris picking. Selain itu, relasi gelombang–operator adalah M:N.
- **Tindakan (tab `05_2NF`):** Memisahkan entitas `wave`, `product`, `storage_location`, `operator`, serta tabel jembatan `wave_operator(wave_number, operator_id)` dari transaksi `pick_event`.

### 3NF — Diperlukan
- **Masalah pada 2NF:** Masih terdapat dua ketergantungan transitif pada atribut non-kunci:
  1. `product_id → abc_code → class_label`
  2. `location_id → aisle_code → zone_group`
- **Tindakan (tab `06_3NF` dan schema PostgreSQL `p06`):** Memisahkan `abc_class(abc_code, class_label)` dan `aisle(aisle_code, zone_group)`. Hasil akhir terdiri dari **8 tabel 3NF** dengan PK, FK, UK, dan CHECK constraint penuh.

## 3. Verifikasi Lossless Join
Join balik seluruh 8 tabel 3NF ke `p06.reporting_mart` menghasilkan tepat **36.465 baris**, **36.465 total unit**, **1.568 gelombang**, dan **18.865 pasangan wave-lokasi** — selisih `0` terhadap tabel staging (terverifikasi pada `05-sql/validation_queries.sql`).
