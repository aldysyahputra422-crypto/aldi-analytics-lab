# Catatan normalisasi

**RAW → 1NF.** Tabel Lampiran 1 melanggar 1NF: sel tanggal digabung untuk beberapa baris, satu sel berisi hari dan tanggal sekaligus ("Kamis, 29 Okt"), strip dipakai sebagai nilai, dan ada baris Total di tengah data. Setelah aturan C1–C5: satu baris per sub-kelompok, satu nilai per sel. Tab `04_1NF`.

**1NF → 2NF.** Kunci alami satu baris adalah (recheck_date, urutan dalam hari). `day_name` hanya bergantung pada `recheck_date`, bukan pada kunci lengkap, jadi dipindah ke tabel `recheck_day`. Tab `05_2NF`.

**2NF → 3NF.** `supplier` bergantung pada `part`, bukan pada baris recheck (dependensi transitif), jadi dipindah ke `part` dan `supplier`. Label kondisi permukaan dipindah ke tabel referensi `surface_condition`. Kronologi dipisah ke `case_event` dengan FK ke `bpm_step`. Tab `06_3NF`, DDL [create_tables.sql](../05-sql/create_tables.sql).

**Yang sengaja tidak dibuat.** `recheck_batch` tidak punya FK ke `lot`, karena Lampiran 1 tidak mencatat lot per baris. Membuat FK itu berarti mengarang data.

**Star schema.** `fact_recheck` (grain: satu sub-kelompok) dengan `dim_date` dan `dim_surface`; `reporting_mart` menjadi sumber workbook. Constraint dan 10 uji negatif ada di [constraints.sql](../05-sql/constraints.sql) dan [validation_queries.sql](../05-sql/validation_queries.sql).
