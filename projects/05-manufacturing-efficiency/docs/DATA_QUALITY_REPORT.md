# Laporan kualitas data

Profil per kolom: [profile.csv](../02-data/profile.csv). Log aturan pembersihan: [cleaning_log.csv](../02-data/cleaning_log.csv). Seluruh pemeriksaan dijalankan sebagai `assert` di [run.py](../run.py) dan `RAISE EXCEPTION` di [validation_queries.sql](../05-sql/validation_queries.sql).

## Pemeriksaan profil

| Pemeriksaan | Hasil |
|---|---|
| Bentuk `secom_labels.data` | 1.567 baris × 2 bidang (tanpa header) |
| Nilai kosong (`NULL`) pada label / cap waktu | 0 |
| Domain `raw_label` | Hanya `-1` (1.463) dan `1` (104) |
| Rentang waktu | `2008-07-19 11:55:00` s.d. `2008-10-17 06:07:00` |
| Urutan kronologis berkas | Monotonik naik (`0` selisih waktu negatif) |
| Cap waktu berulang | 32 cap waktu muncul >1× mencakup 65 baris (31 muncul 2×, 1 muncul 3× pada `2008-10-15 01:52:00`); 3 cap waktu berbagi label berbeda (`-1` dan `1`) |
| Tanggal tanpa uji dalam rentang 91 hari | 5 tanggal (`2008-07-24`, `2008-07-26`, `2008-08-14`, `2008-08-26`, `2008-09-06`) |

## Aturan pembersihan

| Aturan | Kolom | Baris | Contoh before → after (`source_row`) |
|---|---|---:|---|
| C1 | `raw_timestamp` | 1.567 | `"19/07/2008 11:55:00"` → `2008-07-19 11:55:00` (`source_row = 1`) |
| C2 | `source_row` | 1.567 | Tanpa ID unit → `1..1567` (urutan berkas; `source_row = 115, 116` memisahkan cap waktu identik `05/08/2008 07:12:00`) |
| C3 | `raw_label` | 1.567 | `-1` / `1` → `Lolos` / `Gagal` (`source_row = 3`: `1` → `Gagal`) |
| C4 | `test_date`, `hour_of_day` | 1.567 | Diekstrak dari `test_timestamp` ISO (`source_row = 1`: `2008-07-19`, jam `11`) |
| C5 | `secom.data` (590 sinyal) | 1.567 | Dikecualikan sesuai `CONTRACT.md` |

Baris dihapus: **0**. Baris disintesis: **0**. Imputasi: **0**. Outlier: tidak dihapus.

## Rekonsiliasi

| Dari → ke | Hasil |
|---|---|
| `stage` → 3NF (5 tabel) → star → `reporting_mart` → kembali ke `stage` | Selisih dua arah (`EXCEPT ALL`) = **0 baris** |
| Total mart | 1.567 uji, 104 gagal, 1.463 lolos, 107 baris minggu parsial, 34 baris minggu basis `< 30`, 65 baris cap waktu berulang |
| Kardinalitas entitas | `test_outcome` 2, `production_week` 14, `production_date` 91, `hour_shift` 24, `test_result` 1.567, `dim_date` 91, `dim_shift` 24, `dim_outcome` 2, `fact_test_result` 1.567 |
| Struktur workbook | `shared/quality-checks/workbook.py` → **10 tabs PASS (structure)**, 12 kontrol QA di tab `09_QA_DICTIONARY` |

## Uji negatif PostgreSQL (10 kasus)

Semua sisipan tidak sah berikut ditolak constraint pada `validation_queries.sql`:

| Sisipan tidak sah | Ditolak oleh |
|---|---|
| `raw_label = 0` di `test_outcome` | CHECK `outcome_raw_domain` |
| `fail_flag = 1` dan `pass_flag = 1` bersamaan | CHECK `outcome_flags_exclusive` |
| `week_start` bukan hari Senin | CHECK `week_monday` |
| `test_date` di luar rentang `2008-07-19..2008-10-17` | CHECK `date_window` |
| `test_timestamp::date` tidak cocok `test_date` | CHECK `result_ts_matches_date` |
| Jam `test_timestamp` tidak cocok `hour_of_day` | CHECK `result_ts_matches_hour` |
| `outcome_id = 99` tidak ada di `test_outcome` | FK `test_result_outcome_id_fkey` |
| `source_row` duplikat di `test_result` | PK `test_result_pkey` |
| `fail_flag = 1` & `pass_flag = 1` di `fact_test_result` | CHECK `fact_test_result_check` |
| `hour_of_day = 24` di `hour_shift` | CHECK `hour_range` |
