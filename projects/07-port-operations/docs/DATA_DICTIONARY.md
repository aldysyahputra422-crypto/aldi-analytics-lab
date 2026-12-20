# Kamus Data — Project 07 (`p07.reporting_mart` & `02_CLEAN_DATA`)

Grain tabel datar (`2.388` baris × `31` kolom): **satu observasi per `period_code × economy_code × market_code`**.

| # | Kolom | Tipe SQL | Nullable | Definisi & Aturan Domain |
|---|---|---|---|---|
| 1 | `period_code` | `char(7)` | NOT NULL | Kunci periode UNCTAD (`YYYY'S0'[12]`, mis. `2023S02`) |
| 2 | `period_label` | `char(7)` | NOT NULL | Label tampilan periode (`2018-S1` s.d. `2023-S2`) |
| 3 | `year_num` | `smallint` | NOT NULL | Tahun kalender (`2018`–`2023`) |
| 4 | `semester_num` | `smallint` | NOT NULL | Semester (`1` = Jan–Jun, `2` = Jul–Des) |
| 5 | `period_start` | `date` | NOT NULL | Tanggal awal semester (`YYYY-01-01` atau `YYYY-07-01`) |
| 6 | `economy_code` | `text` | NOT NULL | Kode ekonomi UNCTAD (`360` = Indonesia, `0000` = World) |
| 7 | `economy_name` | `text` | NOT NULL | Nama resmi ekonomi UNCTADstat |
| 8 | `region_name` | `text` | NOT NULL | Kawasan geografis (dari `p07.region`) |
| 9 | `benchmark_group` | `text` | NOT NULL | Kelompok perbandingan (`ASEAN`, `Asia-Pasifik`, `Eropa`, `Amerika Utara`, `Benchmark Global`) |
| 10 | `market_code` | `char(2)` | NOT NULL | Kode pasar komersial (`00`–`08`) |
| 11 | `market_name` | `text` | NOT NULL | Nama jenis kapal (sudah dibakukan: `Roll-on/roll-off ships`) |
| 12 | `segment_name` | `text` | NOT NULL | Kelompok segmen kapal (5 segmen dari `p07.cargo_segment`) |
| 13 | `calls` | `integer` | NULL | Jumlah kunjungan kapal; `>= 0`. NULL hanya pada 72 baris Singapura (`Not publishable`). **Aditif hanya jika `is_world_flag=0` dan `is_all_ships_flag=0`.** |
| 14 | `calls_prev_year` | `integer` | NULL | Nilai `calls` pada semester yang sama 1 tahun sebelumnya (NULL untuk tahun 2018 atau bila `calls` tahun lalu NULL) |
| 15 | `calls_yoy_pct` | `numeric(9,4)` | NULL | `(calls - calls_prev_year) / calls_prev_year` |
| 16 | `median_days` | `numeric(8,4)` | NULL | Median waktu di pelabuhan (hari); `>= 0`. **Non-aditif** — jangan dijumlahkan lintas baris |
| 17 | `median_hours` | `numeric(8,2)` | NULL | `ROUND(median_days * 24, 2)` (jam). **Non-aditif** |
| 18 | `avg_age_years` | `numeric(5,1)` | NULL | Rata-rata usia kapal (tahun); `>= 0` |
| 19 | `avg_size_gt` | `integer` | NULL | Rata-rata tonase kotor kapal (*Gross Tonnage*) |
| 20 | `avg_capacity_dwt` | `integer` | NULL | Rata-rata kapasitas bobot mati (*Deadweight Tonnage*) |
| 21 | `avg_capacity_teu` | `integer` | NULL | Rata-rata kapasitas kontainer (*TEU*, terisi untuk `Container ships` dan `All ships`) |
| 22 | `max_size_gt` | `integer` | NULL | Ukuran maksimum kapal (GT); tervalidasi `>= avg_size_gt` |
| 23 | `max_capacity_dwt` | `integer` | NULL | Kapasitas maksimum kapal (DWT); tervalidasi `>= avg_capacity_dwt` |
| 24 | `max_capacity_teu` | `integer` | NULL | Kapasitas maksimum kontainer (TEU); tervalidasi `>= avg_capacity_teu` |
| 25 | `calls_status` | `text` | NOT NULL | `Reported` (2.316 baris) atau `Not publishable` (72 baris) |
| 26 | `median_days_status` | `text` | NOT NULL | `Reported` (1.792), `Not available or not separately reported` (540), atau `Not publishable` (56) |
| 27 | `is_world_flag` | `smallint` | NOT NULL | `1` jika `economy_code = '0000'`, selainnya `0` |
| 28 | `is_all_ships_flag` | `smallint` | NOT NULL | `1` jika `market_code = '00'`, selainnya `0` |
| 29 | `is_indonesia_flag` | `smallint` | NOT NULL | `1` jika `economy_code = '360'`, selainnya `0` |
| 30 | `has_calls_flag` | `smallint` | NOT NULL | `1` jika `calls IS NOT NULL`, selainnya `0` |
| 31 | `has_median_days_flag` | `smallint` | NOT NULL | `1` jika `median_days IS NOT NULL`, selainnya `0` |
