# Kamus Data — Project 06 (`p06.reporting_mart` & `02_CLEAN_DATA`)

Grain utama: **1 baris = 1 unit pengambilan (`pick_id`)**. Total: **36.465 baris**.

## 1. Tabel Pelaporan (`02_CLEAN_DATA` / `p06.reporting_mart`)

| Kolom | Tipe SQL | Tipe Sheets/Looker | Contoh | Definisi |
|---|---|---|---|---|
| `pick_id` | `integer` (PK) | Number | `36442` | Nomor urut baris picking hasil penomoran deterministik pada lingkup Sep–Okt 2023. |
| `wave_number` | `integer` (FK) | Text (ID) | `41569` | Nomor gelombang picking dari `Picking_Wave.csv`. |
| `wave_date` | `date` | Date | `2023-09-01` | Tanggal pembuatan gelombang hasil agregasi `Customer_Order.creationDate` per `wave_number`. |
| `month_start` | `date` | Date | `2023-09-01` | Hari pertama bulan `wave_date`. |
| `week_start` | `date` | Date | `2023-08-28` | Hari Senin awal minggu ISO `wave_date`. |
| `reference` | `text` | Text | `8N10W9` | Kode produk (SKU) dari `Product.csv`. |
| `abc_code` | `char(1)` | Text | `A` | Kelas ABC produk (`A`, `B`, atau `C`). |
| `size_us` | `numeric(5,1)` | Number | `7.0` | Ukuran produk dari `Picking_Wave.csv`; nilai `>20` ditandai pada flag nonstandar di 3NF (`size_nonstandard_flag`). |
| `location_code` | `text` | Text | `H-04-22` | Kode lokasi rak setelah pemangkasan spasi kanan (`RTRIM`). |
| `aisle_code` | `text` | Text | `H` | Awalan lorong/zona sebelum tanda hubung pertama pada `location_code`. |
| `location_mapped` | `text` | Text | `Mapped` | Status keberadaan koordinat di `Storage_Location.csv` (`Mapped` atau `Unmapped`). |
| `operator_name` | `text` | Text | `Operator_8` | Nama operator yang melakukan pengambilan. |
| `wave_location_key` | `text` | Text | `41569\|H-04-22` | Kunci komposit `wave_number\|location_code` untuk menghitung kunjungan wave-lokasi unik. |
| `location_band` | `text` | Text | `>=20 lokasi` | Kelompok jumlah lokasi unik per gelombang (`1 lokasi`, `2-5 lokasi`, `6-10 lokasi`, `11-17 lokasi`, `18-19 lokasi`, `>=20 lokasi`). |
| `quantity_to_pick` | `smallint` | Number | `1` | Jumlah unit diambil pada baris tersebut (selalu `1` pada dataset ini). |
| `first_wave_flag` | `smallint` | Number (0/1) | `1` | Bernilai `1` hanya pada `pick_id` terkecil dalam setiap `wave_number`; `SUM = 1.568`. |
| `first_wave_loc_flag` | `smallint` | Number (0/1) | `1` | Bernilai `1` hanya pada `pick_id` terkecil dalam setiap pasangan `(wave_number, location_code)`; `SUM = 18.865`. |
| `unmatched_loc_flag` | `smallint` | Number (0/1) | `0` | Bernilai `1` bila `location_mapped = 'Unmapped'`; `SUM = 1.818`. |
| `high_loc_wave_first_flag` | `smallint` | Number (0/1) | `1` | Bernilai `1` pada baris pertama gelombang dengan `unique_locations >= 18`; `SUM = 386`. |

## 2. Tabel Model 3NF (`schema p06`)

| Tabel | Baris | Primary Key | Keterangan |
|---|---:|---|---|
| `abc_class` | 3 | `abc_code` | Lookup kelas ABC (`A`, `B`, `C`) dan label kelas. |
| `product` | 171 | `product_id` | Master SKU (`reference` unik, `abc_code` FK, `sector`). |
| `aisle` | 14 | `aisle_code` | Lookup lorong/zona dan `zone_group` (`Storage Aisle` / `Unmapped Zone`). |
| `storage_location` | 1.081 | `location_id` | Master lokasi rak (`location_code` unik, `aisle_code` FK, `is_mapped`, `coord_x/y/z`). |
| `operator` | 10 | `operator_id` | Master operator picking (`operator_name` unik). |
| `wave` | 1.568 | `wave_number` | Master gelombang (`wave_date`, `order_count`, `ordered_units`). |
| `wave_operator` | 1.591 | `(wave_number, operator_id)` | Tabel jembatan M:N antara gelombang dan operator (23 gelombang dikerjakan 2 operator). |
| `pick_event` | 36.465 | `pick_id` | Transaksi pengambilan per unit (`wave_number`, `product_id`, `location_id`, `operator_id`, `size_us`, `size_nonstandard_flag`, `quantity_to_pick`). |
