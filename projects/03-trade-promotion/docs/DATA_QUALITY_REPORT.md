# Laporan Kualitas Data · Project 03 (SIMULASI)

## Ringkasan
- **Total baris mentah:** `1.680` (20 SKU × 84 hari)
- **Baris dihapus:** `0`
- **Nilai diimputasi:** `0`
- **Baris bersih:** `1.680` (unik 100% pada `sale_id` dan `(sku_code, sale_date)`)
- **Kontrol rekonsiliasi Workbook vs PostgreSQL:** `20/20 OK`

## Masalah ditemukan dan aturan pembersihan (`02-data/cleaning_log.csv`)

Setiap aturan terverifikasi langsung pada `01_RAW_DATA` dan `03_CLEANING_LOG` (dengan rumus `COUNTIF` hidup):

| ID | Kolom | Masalah nyata di raw | Aturan pembersihan | Jumlah baris | Contoh ID asli (`before -> after`) |
|---|---|---|---|---:|---|
| C1 | `promo_id` | Teks literal `"None"` pada hari reguler | Ubah `"None"` menjadi `NULL` | 1.176 | `sale_id=1`: `None -> NULL` |
| C1 | `promo_name` | Teks literal `"None"` pada hari reguler | Ubah `"None"` menjadi `NULL` | 1.176 | `sale_id=1`: `None -> NULL` |
| C1 | `mechanic_name` | Teks literal `"None"` pada hari reguler | Ubah `"None"` menjadi `NULL` | 1.176 | `sale_id=1`: `None -> NULL` |
| C1 | `execution_tags` | Teks literal `"None"` saat tanpa tag | Ubah `"None"` menjadi `NULL` | 1.233 | `sale_id=1`: `None -> NULL` |
| C2 | `discount_rate` | Format persen campuran (`"10%"`, `"20%"`) | Konversi ke desimal (`0.10`, `0.20`) | 504 | `sale_id=292`: `10% -> 0.10` |
| C2 | `sku_code` | Spasi tepi & huruf kecil (`" sku-11 "`) | Trim spasi + huruf besar | 18 | `sale_id=71`: `" sku-11 " -> "SKU-11"` |
| C3 | `sale_date` | Stempel waktu ISO UTC (`T00:00:00Z`) | Pangkas ke tanggal `YYYY-MM-DD` | 1.680 | `sale_id=1`: `2026-01-05T00:00:00Z -> 2026-01-05` |
| C4 | Semua kolom teks | Pemeriksaan spasi tepi tersisa | Pastikan `0` nilai berspasi tepi | 0 | — |

## Penanda warna di `01_RAW_DATA` (conditional formatting)
- **Kuning (`#FFF3CD`):** sel berisi teks literal `"None"` atau kosong (`promo_id`, `promo_name`, `mechanic_name`, `execution_tags`).
- **Oranye (`#FFE5CC`):** nilai tidak standar (`discount_rate` berakhiran `%`, `sku_code` tidak rapi, `sale_date` berakhiran `Z`).
- **Biru (`#D6EAF8`):** sel multi-nilai bertanda pipa `"|"` pada `execution_tags` (`241` baris dengan 2–3 tag, total `447` baris bertag yang dipecah ke `688` baris atomik pada 1NF).

## Uji integritas PostgreSQL (`05-sql/validation_queries.sql`)
1. **Round-trip lossless:** `EXCEPT ALL` dua arah antara tabel staging datar dan rekonstruksi join 8 tabel 3NF menghasilkan **0 baris selisih**.
2. **Rekonsiliasi total:** jumlah baris (`1.680`), unit (`70.075`), pendapatan bersih (`Rp1.959.452.600`), margin kotor (`Rp486.801.300`), hari margin negatif (`105`), hari volume nol (`42`), dan selisih margin promo (`-Rp46.944.233`) cocok persis antara 3NF, star schema, mart, dan workbook.
3. **8 uji negatif constraint:** semua ditolak sesuai desain (duplikat `(sku_code, sale_date)`, `units < 0`, `cost >= list_price`, rasio biaya di luar `55%–85%`, `discount_rate` di luar `0–0.50`, `end_date < start_date`, FK `promo_id` yatim, dan duplikat `sale_tag`).
