# Catatan Normalisasi (1NF → 2NF → 3NF → Star Schema)

Model relasional di skema PostgreSQL `p04` dan tab `04_1NF`–`07_FACT_AWARD` dibangun secara bertahap berdasarkan dependensi fungsional (FD) aktual pada dataset.

## 1. Bentuk Normal Pertama (1NF) — Diperlukan
- **Masalah di data mentah:** kolom `supplier_codes` pada `01_RAW_DATA` menyimpan lebih dari satu pemasok dalam satu sel dipisahkan koma untuk penetapan multi-pemasok (1 penetapan memiliki 2 pemasok, menghasilkan 19.595 pasangan `award_id × supplier_code` dari 19.594 penetapan).
- **Perbaikan (`04_1NF`):** memecah nilai majemuk sehingga setiap sel bernilai atomik pada tabel `award_supplier (ocid, award_id, supplier_id)`.

## 2. Bentuk Normal Kedua (2NF) — Diperlukan
- **Masalah di 1NF:** dengan kunci komposit `(award_id, supplier_id)`, atribut proses/penetapan (`award_date`, `award_value_idr`, `buyer_id`, `tender_min_value_idr`) hanya bergantung secara parsial pada `award_id` (dan `ocid`), sedangkan atribut pemasok (`supplier_code`, `raw_id_count`) hanya bergantung pada `supplier_id`.
- **Perbaikan (`05_2NF`):** memisahkan entitas `procurement_process (PK: ocid)`, `award (PK: ocid, award_id)`, `supplier (PK: supplier_id)`, dan tabel penghubung `award_supplier (PK: ocid, award_id, supplier_id)`.

## 3. Bentuk Normal Ketiga (3NF) — Diperlukan
- **Dependensi transitif aktual yang ditemukan:**
  1. `ocid → buyer_id → buyer_name` dan `buyer_id → buyer_type_code → buyer_type_name` (diverifikasi 1:1 pada seluruh `main.csv`).
  2. `ocid → procuring_entity_id → procuring_entity_name` (setelah pembakuan PE 25).
  3. `ocid → subcategory_id → category_id → category_label`.
  4. `award_id → currency_code → currency_name`.
- **Perbaikan (`06_3NF`, 10 tabel):** `buyer_type`, `buyer`, `procuring_entity`, `procurement_category`, `procurement_subcategory`, `currency`, `supplier`, `procurement_process`, `award`, dan `award_supplier`.
- **Bukti lossless:** rekonstruksi `JOIN` 3NF dibandingkan dua arah dengan `stage` memakai `EXCEPT ALL` menghasilkan **0 baris selisih**.

## 4. Star Schema dan Reporting Mart
- **`fact_award` (19.594 baris):** grain 1 baris per proses pengadaan (`ocid`), terhubung ke 5 dimensi (`dim_date`, `dim_buyer`, `dim_procuring_entity`, `dim_category`, `dim_supplier`).
- **Penanganan sentinel:** `dim_buyer` memuat baris sentinel `buyer_key = 0` (`Tidak tercatat`) untuk 3 baris tanpa `buyer_id`; `dim_supplier` memuat baris sentinel `supplier_key = 0` (`MULTI`) untuk 1 penetapan multi-pemasok, sehingga seluruh FK pada `fact_award` tetap `NOT NULL` tanpa fan-out.
- **`reporting_mart` (view):** 1 baris per `ocid`, 22 kolom, identik dengan tab `02_CLEAN_DATA`.

Diagram lengkap (Logical, Physical, Star, Lineage) tersedia di [04-erd/model.drawio](../04-erd/model.drawio) dan PNG/SVG di [04-erd/](../04-erd/).
