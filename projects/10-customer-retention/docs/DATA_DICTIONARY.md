# Kamus Data

## 1. Lapisan 3NF Operasional (`p10.*` di PostgreSQL 14)

| Tabel | Kolom | Tipe | Constraint | Definisi |
|---|---|---|---|---|
| `country` | `country_id` | `smallint` | PK | Kunci pengganti negara (1..37) |
| `country` | `country_name` | `text` | UNIQUE, NN | Nama negara pada invoice |
| `country` | `region_group` | `text` | NN, CHECK | `United Kingdom` atau `International` |
| `customer` | `customer_id` | `integer` | PK | ID pelanggan teridentifikasi (5 digit) |
| `customer` | `cohort_month` | `date` | NN | Hari pertama bulan invoice pertama pelanggan |
| `customer` | `first_invoice_date` | `date` | NN | Tanggal kalender invoice pertama pelanggan |
| `product` | `stock_code` | `text` | PK | Kode SKU / item huruf besar tanpa spasi tepi |
| `product` | `canonical_description` | `text` | NN | Deskripsi paling sering muncul untuk `stock_code` |
| `product` | `is_non_product` | `boolean` | NN | `true` untuk kode biaya/jasa (`POST`, `DOT`, `C2`, `M`, `BANK CHARGES`, `PADS`) |
| `invoice` | `invoice_no` | `text` | PK, CHECK 6 digit | Nomor invoice positif bersih |
| `invoice` | `customer_id` | `integer` | FK → `customer` | Pelanggan pemilik invoice |
| `invoice` | `country_id` | `smallint` | FK → `country` | Negara pengiriman/penagihan pada invoice |
| `invoice` | `invoice_date` | `date` | NN | Tanggal invoice |
| `invoice` | `invoice_ts` | `timestamp` | NN | Stempel waktu invoice |
| `invoice_line` | `line_id` | `integer` | PK | Kunci urut baris item bersih (1..397.884) |
| `invoice_line` | `invoice_no` | `text` | FK → `invoice` | Referensi invoice induk |
| `invoice_line` | `stock_code` | `text` | FK → `product` | Referensi SKU |
| `invoice_line` | `line_description` | `text` | NN | Deskripsi asli pada baris transaksi |
| `invoice_line` | `line_ts` | `timestamp` | NN | Stempel waktu asli baris transaksi (menjaga 3NF 100% lossless saat invoice melintasi pergantian menit) |
| `invoice_line` | `quantity` | `integer` | NN, `> 0` | Jumlah unit dibeli |
| `invoice_line` | `unit_price` | `numeric(12,4)` | NN, `> 0` | Harga satuan transaksi (£) |
| `invoice_line` | `line_revenue` | `numeric(14,4)` | NN, `= quantity * unit_price` | Nilai baris item (£) |

## 2. Lapisan Star Schema & `reporting_mart` (`02_CLEAN_DATA`, 18.532 baris × 23 kolom)

| Kolom | Tipe | Definisi |
|---|---|---|
| `invoice_no` | `text` | Kunci unik invoice bersih (PK `fact_invoice`) |
| `invoice_date` | `date` | Tanggal invoice |
| `order_month` | `date` | Awal bulan invoice (`YYYY-MM-01`) |
| `order_month_label` | `text` | Label bulan `YYYY-MM` |
| `customer_id` | `integer` | ID pelanggan |
| `cohort_month` | `date` | Awal bulan akuisisi pelanggan |
| `cohort_label` | `text` | Label kohort `YYYY-MM` |
| `cohort_status` | `text` | `Matang` (2010-12 s.d. 2011-10) atau `Tersensor` (2011-11, 2011-12) |
| `country_name` | `text` | Nama negara invoice |
| `region_group` | `text` | `United Kingdom` atau `International` |
| `first_order_tier` | `text` | Kelompok nilai order pertama (`<£150`, `£150–£300`, `£300–£600`, `≥£600`) |
| `rfm_segment` | `text` | Segmen RFM pelanggan (`Champion`, `Loyal`, `At Risk`, `Recent / New`, `One-Time / Hibernating`) |
| `invoice_seq` | `integer` | Urutan invoice pelanggan (`1` = invoice pertama) |
| `month_offset` | `smallint` | Selisih bulan terhadap `cohort_month` (`0..12`) |
| `line_item_count` | `integer` | Jumlah baris item pada invoice |
| `total_quantity` | `integer` | Total unit pada invoice |
| `revenue_gbp` | `numeric(14,2)` | Total pendapatan invoice (£) |
| `is_first_invoice_flag` | `0/1` | `1` hanya pada invoice pertama pelanggan (penyebut jumlah pelanggan) |
| `mature_cohort_customer_flag` | `0/1` | `1` pada invoice pertama pelanggan kohort matang (penyebut retensi M+1) |
| `m1_retained_customer_flag` | `0/1` | `1` pada invoice pertama pelanggan matang yang bertransaksi di `month_offset = 1` |
| `repeat_customer_flag` | `0/1` | `1` pada invoice pertama pelanggan yang memiliki `total_invoices >= 2` |
| `is_m1_invoice_flag` | `0/1` | `1` jika invoice terjadi pada `month_offset = 1` |
| `is_partial_month_flag` | `0/1` | `1` untuk invoice Desember 2011 (1–9 Des parsial) |
