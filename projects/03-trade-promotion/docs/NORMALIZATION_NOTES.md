# Catatan Normalisasi · Project 03 (SIMULASI)

Normalisasi dilakukan bertahap **1NF → 2NF → 3NF** karena dataset mentah (`trade_promo_raw.csv`, 16 kolom) secara nyata melanggar ketiga bentuk normal tersebut.

## Mengapa setiap tahap diperlukan

### 1. Pelanggaran 1NF → Tab `04_1NF`
- **Masalah nyata:** kolom `execution_tags` menyimpan 1–3 nilai dalam satu sel dengan pemisah pipa `"|"` (contoh: `Endcap|Flyer`, `Endcap|Flyer|POSM` pada `447` baris promo).
- **Perbaikan:** kolom multi-nilai dipecah menjadi tabel anak atomik `sale_tag_1nf` (`sale_id`, `tag_name`) berjumlah **688 baris**, dengan kunci gabungan `(sale_id, tag_name)`.

### 2. Pelanggaran 2NF → Tab `05_2NF`
- **Masalah nyata:** pada tabel gabungan transaksi harian dengan kunci kandidat `(sku_code, sale_date)`, atribut produk (`sku_name`, `brand_name`, `category_name`, `list_price`, `cost`) hanya bergantung pada bagian kunci `sku_code` (dependensi parsial).
- **Perbaikan:** atribut produk dipisah ke tabel `sku_2nf` (`20` baris, PK `sku_code`), menyisakan `daily_sale_2nf` (`1.680` baris) dan `sale_tag_2nf` (`688` baris).

### 3. Pelanggaran 3NF → Tab `06_3NF` & PostgreSQL `p03` (8 tabel)
- **Masalah nyata (dependensi transitif):**
  1. `sku_code → brand_name → category_name` (kategori bergantung pada merek, bukan langsung pada SKU).
  2. `sale_id → promo_id → (promo_name, mechanic_name, discount_rate, start_date, end_date)` dan `mechanic_name → discount_rate`.
  3. Nama tag berulang (`Endcap`, `Flyer`, `POSM`) pada `688` baris `sale_tag`.
- **Perbaikan (8 tabel 3NF di PostgreSQL `p03`):**
  - `category` (4 baris) ← `brand` (8 baris) ← `sku` (20 baris)
  - `promo_mechanic` (3 baris) ← `promo_campaign` (6 baris)
  - `daily_sale` (1.680 baris, FK ke `sku` dan FK opsional ke `promo_campaign`)
  - `tag` (3 baris) ← `sale_tag` (688 baris, PK/FK `(sale_id, tag_id)`)

## Verifikasi lossless
Rekonstruksi join 8 tabel 3NF dibandingkan dua arah dengan `EXCEPT ALL` terhadap tabel bersih datar (`validation_queries.sql`): **0 baris hilang dan 0 baris tambahan**.

## Transformasi ke Star Schema (`05-sql/star_schema.sql`)
Untuk kebutuhan pelaporan dan Looker Studio, model 3NF didenormalisasi secara terkendali ke:
- **Dimensi:** `dim_date` (84 baris), `dim_sku` (20 baris), `dim_promo` (7 baris: 6 kampanye + 1 baris reguler).
- **Fakta:** `fact_daily_sale` (1.680 baris, grain 1 SKU × 1 tanggal) dengan metrik terhitung, baseline hari setara, unit impas, dan flag biner 0/1.
