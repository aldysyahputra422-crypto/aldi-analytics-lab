# Catatan normalisasi · SIMULASI

Normalisasi dijalankan bertahap **1NF → 2NF → 3NF** pada `04_1NF`, `05_2NF`, `06_3NF` di workbook dan di `05-sql/create_tables.sql`. Setiap tahap dibuktikan memang dibutuhkan oleh struktur data mentah.

## 0NF → 1NF (diperlukan)

**Masalah di `02_CLEAN_DATA`:** kolom `handling_flags` memuat hingga 2 nilai sekaligus dalam satu sel (mis. `"Rantai Dingin, Prioritas FEFO"` pada 560 baris dari 1.409 baris; contoh `LOT-001-A`).

**Pemecahan:** tabel penghubung `lot_handling_flag(lot_id, flag_id)` + master `handling_flag(flag_id, flag_name)` sehingga setiap sel atomik. Tabel utama saldo tetap ber-PK `(lot_id, as_of)`.

## 1NF → 2NF (diperlukan)

**Masalah ketergantungan parsial:** PK saldo adalah gabungan `(lot_id, as_of)`. Namun `sku`, `received_on`, `expires_on`, `unit_cost_idr`, `supplier`, dan atribut SKU hanya bergantung pada `lot_id` (tidak berubah antar tanggal potret `as_of`), sehingga diulang hingga 12 kali per lot.

**Pemecahan:**
- `lot(lot_id PK, sku_id FK, received_on, expires_on, unit_cost_idr)` — 160 baris.
- `lot_balance(lot_id FK, as_of, qty, PK(lot_id, as_of))` — 1.409 baris.

## 2NF → 3NF (diperlukan)

**Masalah ketergantungan transitif:** pada tabel `lot`, `sku_name`, `uom`, `category_name`, `zone_name`, `temp_range_c`, `supplier_name`, dan `lead_time_days` bergantung secara transitif:
- `lot_id → sku_id → sku_name, uom, category_id, zone_id, supplier_id`
- `zone_id → zone_name, temp_range_c`
- `supplier_id → supplier_name, lead_time_days`

**Pemecahan (8 tabel 3NF):** `category` (4), `storage_zone` (3), `supplier` (5), `sku` (40), `lot` (160), `lot_balance` (1.409), `handling_flag` (3), `lot_handling_flag` (128).

## Model dimensi (Star schema)

Untuk kueri BI yang cepat tanpa join dalam, 8 tabel 3NF diproyeksikan menjadi `fact_lot_balance` (1.409 baris, semi-aditif) + 5 dimensi (`dim_date`, `dim_sku`, `dim_supplier`, `dim_lot`, `dim_expiry_bucket`). Lihat 4 diagram di [04-erd/](../04-erd/).
