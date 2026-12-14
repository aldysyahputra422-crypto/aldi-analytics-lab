# Catatan Normalisasi Bertahap (1NF → 2NF → 3NF) — Project 07

Normalisasi diterapkan bertahap dari tabel datar hasil penggabungan (`2.388` baris) di PostgreSQL 14 (`schema p07`) dan didemonstrasikan secara konkret pada tab `04_1NF`, `05_2NF`, dan `06_3NF` di workbook.

## 1. Ketergantungan Fungsional (Functional Dependencies)
Kunci kandidat komposit observasi: **`K = (period_code, economy_code, market_code)`**.
- **Ketergantungan parsial (melanggar 2NF):**
  - `period_code → period_label, year_num, semester_num, period_start`
  - `economy_code → economy_name, region_code, region_name, benchmark_group, is_world`
  - `market_code → market_name, segment_code, segment_name, is_all_ships`
- **Ketergantungan transitif (melanggar 3NF):**
  - `economy_code → region_code → region_name, benchmark_group`
  - `market_code → segment_code → segment_name`
  - `calls_missing_id → status_label` dan `median_days_missing_id → status_label`
- **Ketergantungan penuh pada kunci komposit `K`:**
  - `(period_code, economy_code, market_code) → calls, calls_missing_id, median_days, median_days_missing_id, avg_age_years, avg_size_gt, avg_capacity_dwt, avg_capacity_teu, max_size_gt, max_capacity_dwt, max_capacity_teu`.

## 2. Tahap 1NF (`04_1NF`) — Diperlukan
- **Alasan:** Data mentah memiliki kode periode gabungan `2018S01` (menyimpan tahun dan semester dalam satu sel) serta 13 kolom *Footnote* kosong dan inkonsistensi ejaan `Roll-on/ roll-off ships`.
- **Hasil:** Setiap sel atomik (`year_num`, `semester_num`, `period_start` terpisah), kunci primer komposit `(period_code, economy_code, market_code)` unik untuk seluruh `2.388` baris, tanpa kolom berulang.

## 3. Tahap 2NF (`05_2NF`) — Diperlukan
- **Alasan:** Atribut deskriptif periode, ekonomi, dan jenis kapal hanya bergantung pada sebagian kunci komposit — terulang hingga ratusan kali (mis. `Indonesia` dan kawasan `ASEAN` terulang 108 kali; `2023-S2` terulang 203 kali).
- **Hasil:** Memisahkan 3 tabel entitas (`period` 12 baris, `economy` 23 baris, `commercial_market` 9 baris) dari tabel observasi `port_call_observation` (2.388 baris).

## 4. Tahap 3NF (`06_3NF`) — Diperlukan
- **Alasan:** Di dalam `economy`, `region_name` dan `benchmark_group` bergantung secara transitif pada `region_code`. Di dalam `commercial_market`, `segment_name` bergantung pada `segment_code`. Di dalam `port_call_observation`, label status data hilang (`Not publishable`, `Not available or not separately reported`) berulang pada 668 sel.
- **Hasil:** 7 tabel 3NF penuh di schema `p07`:
  1. `region` (6 baris)
  2. `economy` (23 baris, FK → `region`)
  3. `cargo_segment` (5 baris)
  4. `commercial_market` (9 baris, FK → `cargo_segment`)
  5. `period` (12 baris)
  6. `missing_status` (2 baris)
  7. `port_call_observation` (2.388 baris, PK komposit 3 FK + 2 FK opsional → `missing_status`)
- **Bukti lossless:** Rekonstruksi `p07.reporting_mart` dari 7 tabel 3NF diuji dengan `EXCEPT ALL` dua arah terhadap tabel staging dan menghasilkan **0 baris selisih**.

## 5. Lapisan Star Schema (`07_FACT_PORT_CALL`)
Untuk analitik dan BI, lapisan star mendenormalisasi hierarki `region` ke `dim_economy` (23 baris) dan `cargo_segment` ke `dim_market` (9 baris), melengkapi `dim_period` (12 baris), `dim_missing_status` (3 baris termasuk `Reported`), dan `fact_port_call` (2.388 baris) dengan kunci pengganti (*surrogate keys*) dan metrik turunan (`calls_prev_year`, `calls_yoy_pct`, `median_hours`).
