# Laporan Kualitas Data — Project 06

## 1. Profil Data Lingkup Analisis (Sep–Okt 2023)
Sumber profil: `02-data/profile.csv` (36.465 baris, 0 nilai NULL pada seluruh kolom kunci).

| Kolom | Terisi | Kosong/NULL | Nilai Unik | Catatan |
|---|---:|---:|---:|---|
| `pick_id` | 36.465 | 0 | 36.465 | Kunci unik buatan (berurutan per baris sumber) |
| `wave_number` | 36.465 | 0 | 1.568 | Seluruh gelombang terpetakan ke `Customer_Order` |
| `wave_date` | 36.465 | 0 | 28 | Rentang 2023-09-01 s.d. 2023-10-19 |
| `reference` | 36.465 | 0 | 171 | 100% cocok dengan `Product.csv` |
| `size_us` | 36.465 | 0 | 40 | 1.909 baris >20 (ditandai nonstandar) |
| `quantity_to_pick` | 36.465 | 0 | 1 | Konstan `1` pada seluruh baris |
| `location_code` | 36.465 | 0 | 1.081 | 1.075 terpetakan, 6 tanpa koordinat |
| `aisle_code` | 36.465 | 0 | 14 | 11 lorong terpetakan + 3 awalan tak terpetakan (`RC`, `ZN`, `C`) |
| `operator_name` | 36.465 | 0 | 10 | `Operator_1` s.d. `Operator_11` (tanpa `Operator_7`) |

## 2. Log Pembersihan (Perubahan Nyata Before → After)
Sumber: `02-data/cleaning_log.csv`.

| Aturan | Kolom | Sebelum (Asli) | Sesudah | Contoh `pick_id` | Baris Terdampak | Tindakan |
|---|---|---|---|---:|---:|---|
| C1 | `locations` | `'H-06-13     '` | `H-06-13` | 1 | 36.465 | Memangkas spasi kanan berlebih |
| C2 | `location_code -> aisle_code` | `H-06-13` | `H` | 1 | 36.465 | Mengekstrak awalan lorong sebelum `-` |
| C3 | `Size (US)` | `280.0` | `280.0 (flagged)` | 30310 | 1.909 | Menandai ukuran >20 (kemungkinan Mondopoint/mm) tanpa imputasi atau penghapusan |
| C4 | `Product.Sector` | `'PF      '` | `PF` | — | 208 | Memangkas spasi kanan di tabel master produk |
| C5 | `locations` (unmapped) | `K-26-20` | `K-26-20 (Unmapped)` | 354 | 1.818 | Mempertahankan baris tanpa koordinat dan menandai `is_mapped=FALSE` |
| C6 | `Customer_Order.creationDate` | `19/10/2023 07:18` | `2023-10-19` | 1 | 36.465 | Agregasi `Customer_Order` per `wave_number` ke 1 tanggal ISO per gelombang |
| C7 | Lingkup `Picking_Wave` | `215.192 baris (Jan-Okt)` | `36.465 baris (Sep-Okt)` | — | 178.727 | Membatasi jendela 2 bulan terakhir agar grain per baris muat di Google Sheets |

## 3. Temuan Kualitas Utama
1. **Spasi kanan sistemik:** Seluruh 36.465 baris `locations` dan seluruh 208 baris `Product.Sector` memiliki spasi kanan (`padding`) yang dapat menggagalkan join bila tidak dibersihkan.
2. **Enam lokasi tanpa koordinat di master:** `RC-01` (1.690 unit, 92,96%), `RC-05` (89 unit), `RC-04` (35 unit), `ZN-COR` (2 unit), `C-024` (1 unit), dan `K-26-20` (1 unit). Baris dipertahankan agar total unit tidak terdistorsi.
3. **Ukuran nonstandar (`size_us > 20`):** 1.909 baris memiliki nilai ukuran hingga `280.0` (kemungkinan skala mm/Mondopoint). Nilai asli disimpan dan diberi flag `size_nonstandard_flag = TRUE`.
4. **Selisih pesanan vs pengambilan:** Pada grain gelombang, 1.360 gelombang (86,73%) cocok persis (`picked = ordered`), sementara 208 gelombang (13,27%) memiliki `picked < ordered` (selisih bersih `-1.306` unit). Join `Customer_Order` dibatasi pada grain gelombang agar tidak terjadi duplikasi baris pengambilan.

## 4. Verifikasi Integritas (PostgreSQL & Workbook)
- **Uji constraint negatif (`05-sql/validation_queries.sql`):** 8/8 uji pelanggaran constraint (kuantitas 0, FK produk yatim, penugasan operator tidak valid, duplikat PK/UK, koordinat inkonsisten dengan `is_mapped`, flag fakta di luar 0/1) ditolak dengan benar oleh PostgreSQL 14.
- **Rekonsiliasi SQL vs Workbook (`09_QA_DICTIONARY`):** 15/15 kontrol QA berstatus `OK` dengan selisih `0`.
