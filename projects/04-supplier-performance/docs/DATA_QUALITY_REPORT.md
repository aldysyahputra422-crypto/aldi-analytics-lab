# Laporan Kualitas Data

Profil lengkap kolom mentah ada di [02-data/profile.csv](../02-data/profile.csv) dan ringkasan aturan di [02-data/cleaning_log.csv](../02-data/cleaning_log.csv). Seluruh contoh ID dan hitungan berasal dari baris aktual `awards_raw_public.csv`.

## 1. Ringkasan cakupan dan kelayakan
- **Total penetapan dalam lingkup:** 19.594 baris (nilai Rp71,60 T), seluruhnya `currency = IDR`, `award_value_idr > 0`, `tender_min_value_idr > 0`, dan `award_date` berada di rentang `2023-01-01` s.d. `2023-12-31`.
- **Populasi layak konsentrasi:** 19.590 baris (**99,98%**, nilai Rp71,59 T).
- **Baris dikecualikan dari penyebut konsentrasi (4 baris, 0,02%):**
  - 1 penetapan multi-pemasok (`supplier_count = 2`, nilai Rp10,84 M) karena sumber tidak memecah nilai per pemasok.
  - 3 penetapan tanpa `buyer_id` (nilai Rp1,93 M) tidak diimputasi agar tidak mendistorsi konsentrasi pembeli tertentu.

## 2. Temuan pembersihan (`before → after`)

|Aturan|Kolom|Sebelum|Sesudah|Baris terdampak|Alasan|
|---|---|---|---:|---:|---|
|C1|`buyer_name`|Kosong pada `buyer_id` valid|Dipulihkan lewat pemetaan 1:1 `buyer_id → buyer_name` dari `main.csv` penuh|343|Dependensi fungsional terverifikasi 1:1 di seluruh 133.846 baris `main.csv`|
|C1b|`buyer_id`|Kosong|Tetap `NULL`, `buyer_name = Tidak tercatat`|3|Tidak ada kode pembeli di sumber; dikecualikan dari HHI|
|C2|`tender_procuringEntity_name`|`LPSE Kementrian Pendidikan Nasional`|`LPSE Kementerian Pendidikan dan Kebudayaan`|172|Ejaan lama/typo pada `procuring_entity_id = 25`|
|C3|`tender_datePublished`|`1970-01-01T00:00:00.000000Z`|`NULL` + `placeholder_pub_date_flag = 1`|48|Tanggal epoch placeholder; dikeluarkan dari KPI jeda hari|
|C4|`award_date`, `tender_date_published`|Timestamp ISO UTC (`...T...Z`)|Tanggal kalender `YYYY-MM-DD`|19.594|Menyeragamkan grain tanggal harian|
|C5|`tender_statusDetails`|`' \| '` atau `'None \| None'`|`has_status_note = false` (`NULL`)|19.422|Menghapus string kosong/placeholder non-informatif|
|C6|`supplier_code`|7.121 ID pemasok mentah|6.654 kode kanonik `SUP-00001`..`SUP-06654` (467 ID duplikat digabung dari 384 entitas)|467|Satu entitas pemasok yang sama muncul dengan beberapa ID berbeda antar-LPSE|
|C7|`subcategory_code`|`additionalProcurementCategories` kosong|Dipetakan eksplisit ke `goods` atau `other_services`|6.904|Menghilangkan NULL pada hierarki kategori untuk dimensi star schema|

## 3. Verifikasi pasca-muat PostgreSQL (`validation_queries.sql`)
- **Rekonstruksi lossless:** `stage EXCEPT ALL reconstructed_3nf` = **0 baris** dan arah sebaliknya = **0 baris**.
- **Rekonsiliasi mart vs stage:** selisih jumlah baris, total nilai penetapan, total nilai HPS, dan nilai layak = **0**.
- **Uji constraint negatif:** seluruh percobaan sisipan melanggar PK, FK, CHECK (`award_value_idr <= 0`, tanggal luar 2023, format kode `SUP-xxxxx`, placeholder date tanpa flag) ditolak oleh PostgreSQL 14.
- **Rekonsiliasi workbook vs PostgreSQL (`09_QA_DICTIONARY`):** 0 sel berbeda.
