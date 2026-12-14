# Laporan Kualitas Data — Project 01

Seluruh angka di bawah dihasilkan langsung oleh `run.py` (`02-data/profile.csv`, `02-data/cleaning_log.csv`) dan divalidasi ulang oleh `05-sql/validation_queries.sql`.

## 1. Profil Umum (Kota 3, jendela evaluasi 2024-06-26 s.d. 2024-07-02)

| Pemeriksaan | Hasil | Status |
| --- | ---: | --- |
| Total baris evaluasi Kota 3 | 18.536 | OK |
| Duplikat kunci alami `(store_id, product_id, dt)` | 0 | OK |
| Nilai NULL pada 19 kolom sumber | 0 | OK |
| Panjang vektor `hours_sale` ≠ 24 | 0 | OK |
| Panjang vektor `hours_stock_status` ≠ 24 | 0 | OK |
| Selisih `stock_hour6_22_cnt` vs jumlah `hours_stock_status[6:21]` | 0 | OK |
| Selisih `pred_lag7` / `pred_ma4` tanpa pasangan di `train` | 0 | OK |

## 2. Masalah Data Nyata & Keputusan Penanganan (`Before → After`)

| ID | Masalah yang Ditemukan | Jumlah Baris | Contoh ID Asli | Tindakan |
| --- | --- | ---: | --- | --- |
| CL-01 | Vektor multi-nilai 24 jam (`hours_sale`, `hours_stock_status`) dalam satu sel melanggar 1NF | 18.536 | `store=106, sku=280, dt=2024-06-26` | Dipertahankan apa adanya di `01_RAW_DATA` (ditandai biru), diurai tanpa kehilangan di PostgreSQL `p01.hourly_observation` menjadi **444.864 baris** (`18.536 × 24`). |
| CL-02 | Nilai `discount = 0.0000` (tidak lazim dibandingkan rasio normal 0,6–1,0) | 32 | `store=115, sku=4, dt=2024-06-26` | Tidak diimputasi atau dihapus; ditandai oranye di workbook dan direkam pada kolom `discount_zero_flag = 1`. |
| CL-03 | Kekosongan penuh seluruh 16 jam siang (`stock_hour6_22_cnt = 16`) | 1.976 | `store=106, sku=4, dt=2024-06-26` | Dipertahankan; ditandai kuning dan direkam pada `full_day_oos_flag = 1` agar tidak bercampur dengan permintaan nol normal. |
| CL-04 | Penjualan nol (`sale_amount = 0`) yang didominasi hari stockout (1.742 dari 2.096 baris) | 2.096 | `store=106, sku=4, dt=2024-06-26` | Dipertahankan; ditandai `zero_sale_flag = 1` dan dipisah melalui `stockout_band` untuk mencegah bias evaluasi. |
| CL-05 | Penamaan kolom `stock_hour6_22_cnt` dapat disalahpahami sebagai 17 jam (`06..22`) | 18.536 | Seluruh baris | Diverifikasi terhadap vektor mentah: `sum(hours_stock_status[6:22])` cocok **100% (0 selisih)** — jendela operasional adalah 16 jam (`06..21` inklusif). |

## 3. Verifikasi Constraint & Rekonsiliasi
- **8 uji negatif constraint** di `05-sql/validation_queries.sql` (duplikat PK, duplikat UK alami, FK toko tidak ada, FK cuaca tidak ada, `sale_amount < 0`, `stock_hour6_22_cnt = 17`, `discount = 1.5`, `hour_of_day = 24`) semuanya ditolak sebagaimana mestinya.
- **Rekonsiliasi lossless**: `daily_observation` ↔ `stage` = 0 baris berbeda; `hourly_observation` = `18.536 × 24 = 444.864` baris dengan 0 selisih jam kosong siang.
- **Workbook QA (`09_QA_DICTIONARY`)**: seluruh 18 pemeriksaan terhadap PostgreSQL berstatus `OK`, dan `shared/quality-checks/workbook.py` lulus penuh (10 tab, 1.200.134 sel ≤ 2 juta, 5,00 MB ≤ 25 MB).
