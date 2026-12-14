# Spesifikasi Dashboard Looker Studio — Project 07 (Operasi Pelabuhan)

## 1. Sumber Data & Ruang Lingkup

- **Konektor:** Google Sheets (berkas hasil unggah `03-spreadsheet/UNCTAD-PortCalls-2018-2023.xlsx`)
- **Tab & Rentang Persis:** `02_CLEAN_DATA!A1:AE2389` (1 baris header + 2.388 baris observasi)
- **Kelas Data:** **OBSERVASI** — UNCTADstat *Port calls and time in port* (`US.PortCalls_S` + `US.PortCallsArrivals_S`, lisensi CC BY 3.0 IGO), semesteran **2018-S1 s.d. 2023-S2** (12 semester, 22 negara + agregat `World`, 8 jenis kapal komersial + agregat `All ships`).
- **Aturan Anti Double-Counting (Wajib):** `02_CLEAN_DATA` memuat baris agregat `World` (`is_world_flag = 1`) dan `All ships` (`is_all_ships_flag = 1`) untuk benchmarking langsung. **Jangan pernah** menjumlahkan `calls` lintas seluruh baris tanpa filter `is_world_flag = 0` dan `is_all_ships_flag = 0` (atau menggunakan *calculated field* khusus di bawah). Metrik `median_days` dan `median_hours` bersifat **non-aditif** — tampilkan pada grain asli (`period × economy × market`), jangan pernah `SUM(median_days)`.

---

## 2. Skema Field (`02_CLEAN_DATA!A1:AE2389`)

| Kol | Field | Tipe Looker | Agregasi Default | Catatan |
|---|---|---|---|---|
| A | `period_code` | Text | None | `2018S01`–`2023S02` |
| B | `period_label` | Text | None | `2018-S1`–`2023-S2` (label sumbu & filter) |
| C | `year_num` | Number | None | 2018–2023 |
| D | `semester_num` | Number | None | 1 atau 2 |
| E | `period_start` | Date (`YYYY-MM-DD`) | None | Tanggal awal semester (filter tanggal) |
| F | `economy_code` | Text | None | Kode UNCTAD (mis. `360` = Indonesia, `0000` = World) |
| G | `economy_name` | Text | None | Nama negara / `World` |
| H | `region_name` | Text | None | Kawasan UNCTAD / `Global Aggregate` |
| I | `benchmark_group` | Text | None | `ASEAN`, `Asia-Pasifik`, `Eropa`, `Amerika Utara`, `Benchmark Global` |
| J | `market_code` | Text | None | `00` (`All ships`) s.d. `08` (`LNG`) |
| K | `market_name` | Text | None | Nama jenis kapal komersial |
| L | `segment_name` | Text | None | Segmen pelaporan (5 kelompok) |
| M | `calls` | Number | Sum | Jumlah kunjungan kapal; NULL = tidak dipublikasikan (72 baris Singapura) |
| N | `calls_prev_year` | Number | Sum | Kunjungan semester yang sama tahun sebelumnya |
| O | `calls_yoy_pct` | Percent | Average | Perubahan kunjungan YoY (rasio desimal) |
| P | `median_days` | Number (2 desimal) | Average | Median waktu di pelabuhan (hari); **non-aditif** |
| Q | `median_hours` | Number (2 desimal) | Average | Median waktu di pelabuhan (jam = `median_days * 24`); **non-aditif** |
| R | `avg_age_years` | Number (1 desimal) | Average | Rata-rata usia kapal (tahun) |
| S | `avg_size_gt` | Number | Average | Rata-rata ukuran kapal (GT) |
| T | `avg_capacity_dwt` | Number | Average | Rata-rata kapasitas angkut (DWT) |
| U | `avg_capacity_teu` | Number | Average | Rata-rata kapasitas kontainer (TEU) |
| V | `max_size_gt` | Number | Max | Ukuran maksimum kapal (GT) |
| W | `max_capacity_dwt` | Number | Max | Kapasitas maksimum kapal (DWT) |
| X | `max_capacity_teu` | Number | Max | Kapasitas maksimum kontainer (TEU) |
| Y | `calls_status` | Text | None | `Reported` / `Not publishable` |
| Z | `median_days_status` | Text | None | `Reported` / `Not available or not separately reported` / `Not publishable` |
| AA | `is_world_flag` | Number | None | `1` jika `World`, selainnya `0` |
| AB | `is_all_ships_flag` | Number | None | `1` jika `All ships`, selainnya `0` |
| AC | `is_indonesia_flag` | Number | None | `1` jika `Indonesia`, selainnya `0` |
| AD | `has_calls_flag` | Number | Sum | `1` jika `calls` terisi, `0` jika NULL |
| AE | `has_median_days_flag` | Number | Sum | `1` jika `median_days` terisi, `0` jika NULL |

---

## 3. Calculated Fields (Rumus Persis Looker Studio)

Buat 6 *calculated fields* berikut pada level sumber data (sisipkan nama field dari daftar field Looker, bukan diketik manual):

1. **`calls_specific_countries`** (Number — anti double-count kunjungan lintas 22 negara & 8 jenis kapal):
   ```sql
   SUM(CASE WHEN is_world_flag = 0 AND is_all_ships_flag = 0 THEN calls ELSE 0 END)
   ```
2. **`calls_all_ships_countries`** (Number — total `All ships` lintas 22 negara, harus identik dengan `calls_specific_countries`):
   ```sql
   SUM(CASE WHEN is_world_flag = 0 AND is_all_ships_flag = 1 THEN calls ELSE 0 END)
   ```
3. **`calls_indonesia_all_ships`** (Number — kunjungan `All ships` khusus Indonesia):
   ```sql
   SUM(CASE WHEN is_indonesia_flag = 1 AND is_all_ships_flag = 1 THEN calls ELSE 0 END)
   ```
4. **`calls_yoy_weighted`** (Percent — pertumbuhan YoY berbobot volume untuk segmen/negara terpilih):
   ```sql
   (SUM(CASE WHEN is_world_flag = 0 AND is_all_ships_flag = 0 THEN calls ELSE 0 END)
    - SUM(CASE WHEN is_world_flag = 0 AND is_all_ships_flag = 0 THEN calls_prev_year ELSE 0 END))
   / NULLIF(SUM(CASE WHEN is_world_flag = 0 AND is_all_ships_flag = 0 THEN calls_prev_year ELSE 0 END), 0)
   ```
5. **`median_days_cell`** (Number, 2 desimal — hanya untuk chart pada grain `period × economy × market`, memakai `AVG` pada 1 sel agar tidak menjumlahkan median):
   ```sql
   AVG(median_days)
   ```
6. **`coverage_median_pct`** (Percent — kelengkapan observasi median waktu di pelabuhan):
   ```sql
   SUM(has_median_days_flag) / COUNT(period_code)
   ```

---

## 4. Tata Letak Satu Halaman (`1600 × 1000 px`, Palet DESIGN_STANDARD)

- **Palet Warna:**
  - Navy utama: `#172F46` (header, batang utama, Indonesia)
  - Teal pembanding: `#096C69` (benchmark dunia / seri pembanding positif)
  - Koral pengecualian / risiko: `#B94E46` (nilai tertinggi / melebihi benchmark dunia)
  - Abu netral: `#5B6573` (subjudul, label sumbu), `#C9CED6` (garis bantu/border), `#F4F6F9` (latar kartu KPI)
- **Tipografi:** Arial, tanpa gradien, tanpa 3D, tanpa pie chart.

### Baris 1 — Header & Kontrol Filter (`y: 0–115`)
- **Judul Keputusan (kiri, `x: 24–920`):**  
  `Operasi Pelabuhan: Kunjungan & Waktu Sandar Menurut Jenis Kapal`  
  Subjudul: `Data OBSERVASI · UNCTADstat 2018-S1 s.d. 2023-S2 (22 negara + World, 8 jenis kapal) · Risiko: kapasitas penanganan kapal`
- **3 Kontrol Filter (kanan, `x: 940–1576`):**
  1. **Rentang Tanggal (`period_start`)** — default: seluruh periode `2018-01-01` s.d. `2023-07-01` (atau pilih 1 semester untuk potongan silang).
  2. **Kelompok Benchmark (`benchmark_group`)** — dropdown multi-pilih (`ASEAN`, `Asia-Pasifik`, `Eropa`, `Amerika Utara`, `Benchmark Global`).
  3. **Negara (`economy_name`)** — dropdown multi-pilih (default: semua; disorot Indonesia pada skenario analisis).

### Baris 2 — 5 KPI Scorecard (`y: 125–225`)
| # | Judul Scorecard | Metrik / Rumus | Filter Khusus Scorecard | Format |
|---|---|---|---|---|
| 1 | Kunjungan Indonesia (2018–2023) | `calls_indonesia_all_ships` | `is_indonesia_flag = 1 AND is_all_ships_flag = 1` | `#,##0` |
| 2 | Kunjungan Indonesia (2023-S2) | `calls_indonesia_all_ships` | `period_code = '2023S02'` | `#,##0` |
| 3 | Median Waktu Indonesia (2023-S2) | `median_days_cell` | `is_indonesia_flag = 1 AND is_all_ships_flag = 1 AND period_code = '2023S02'` | `0.00 "hari"` |
| 4 | Median Waktu Dry Bulk IDN (2023-S2) | `median_days_cell` | `is_indonesia_flag = 1 AND market_code = '05' AND period_code = '2023S02'` | `0.00 "hari"` (aksen `#B94E46`) |
| 5 | Kelengkapan Median Waktu | `coverage_median_pct` | *(mengikuti filter halaman)* | `0.0%` |

### Baris 3 — Tren & Perbandingan (`y: 240–605`)
1. **Chart 1 (kiri, `x: 24–785` — Line Chart): Tren Kunjungan Indonesia Menurut Jenis Kapal Utama (2018-S1 s.d. 2023-S2)**
   - **Dimensi:** `period_label` (urut kronologis `period_code` ASC)
   - **Breakdown:** `market_name`
   - **Metrik:** `SUM(calls)`
   - **Filter Chart:** `is_indonesia_flag = 1 AND market_code IN ('02','03','04','05')` (`Liquid bulk`, `Container`, `Dry breakbulk`, `Dry bulk`)
   - **Sumbu Y:** Wajib mulai dari **0**. Warna: `#172F46` (Liquid bulk), `#096C69` (Container), `#5B6573` (Dry breakbulk), `#B94E46` (Dry bulk).
2. **Chart 2 (kanan, `x: 805–1576` — Line Chart): Tren Median Waktu di Pelabuhan Indonesia Menurut Jenis Kapal (Hari)**
   - **Dimensi:** `period_label` (urut `period_code` ASC)
   - **Breakdown:** `market_name`
   - **Metrik:** `median_days_cell`
   - **Filter Chart:** `is_indonesia_flag = 1 AND market_code IN ('00','02','03','05')`
   - **Sumbu Y:** Wajib mulai dari **0**. Garis referensi `0,99` hari (median dunia `All ships` 2023-S2, warna `#096C69` putus-putus).

### Baris 4 — Benchmark Negara & Tabel Pengecualian (`y: 620–980`)
3. **Chart 3 (kiri, `x: 24–545` — Horizontal Bar Chart): Benchmark Median Waktu `All ships` 2023-S2 (22 Negara + World)**
   - **Dimensi:** `economy_name`
   - **Metrik:** `median_days_cell`
   - **Sort:** `median_days_cell` DESC
   - **Filter Chart:** `period_code = '2023S02' AND is_all_ships_flag = 1`
   - **Sumbu X:** Mulai dari **0**. Conditional color: Indonesia `#B94E46`, World `#096C69`, negara lain `#172F46`.
4. **Chart 4 (tengah, `x: 565–1025` — Grouped Bar Chart): Indonesia vs Dunia vs Singapura Menurut Jenis Kapal (2023-S2, Hari)**
   - **Dimensi:** `market_name`
   - **Breakdown:** `economy_name`
   - **Metrik:** `median_days_cell`
   - **Sort:** `median_days_cell` DESC
   - **Filter Chart:** `period_code = '2023S02' AND economy_name IN ('Indonesia','World','Singapore') AND market_code IN ('02','03','04','05','07','08')`
   - **Sumbu Y:** Mulai dari **0**. Warna: Indonesia `#172F46`, World `#096C69`, Singapore `#8C96A5`.
5. **Chart 5 (kanan, `x: 1045–1576` — Tabel Pengecualian): Daftar Kombinasi Negara × Jenis Kapal Terlama (2023-S2)**
   - **Dimensi:** `economy_name`, `market_name`
   - **Metrik:** `calls` (`#,##0`), `calls_yoy_pct` (`+0.0%`), `median_days_cell` (`0.00`), `median_hours` (`AVG`, `0.0`)
   - **Filter Chart:** `period_code = '2023S02' AND is_world_flag = 0 AND is_all_ships_flag = 0 AND has_median_days_flag = 1`
   - **Sort:** `median_days_cell` DESC (baris teratas: Philippines × Dry bulk `4,78` hari; Indonesia × Dry bulk berada di posisi #10 dengan `2,58` hari dan volume 6.339 kunjungan).
   - **Conditional formatting:** Sorot `#B94E46` tipis pada `median_days_cell > 2,00` hari.

---

## 5. Tabel Nilai Rekonsiliasi (PostgreSQL `p07.reporting_mart` vs Looker Studio)

Verifikasi setiap angka berikut di Looker Studio setelah koneksi Google Sheets aktif. Toleransi: **0 sel berbeda** untuk bilangan bulat dan ≤ `0,0001` untuk pembulatan rasio.

### Skenario A — Default (Tanpa Filter: Seluruh 2018-S1 s.d. 2023-S2, 23 Ekonomi, 9 Pasar)
| Metrik Kontrol | Nilai Eksak PostgreSQL | Rumus / Filter Looker |
|---|---:|---|
| Total baris observasi | **2.388** | `COUNT(period_code)` |
| Baris dengan `calls` terisi | **2.316** | `SUM(has_calls_flag)` |
| Baris dengan `median_days` terisi | **1.792** | `SUM(has_median_days_flag)` |
| Kelengkapan `median_days` | **75,0%** (`0,7504`) | `coverage_median_pct` |
| Total kunjungan 22 negara (8 pasar spesifik) | **20.944.805** | `calls_specific_countries` |
| Total kunjungan 22 negara (`All ships`) | **20.944.805** | `calls_all_ships_countries` |
| Total kunjungan `World` (`All ships`, 12 semester) | **26.013.351** | `SUM(calls)` dgn `is_world_flag=1 AND is_all_ships_flag=1` |

### Skenario B — Filter 1: `economy_name = 'Indonesia'` (Seluruh 12 Semester)
| Metrik Kontrol | Nilai Eksak PostgreSQL |
|---|---:|
| Jumlah baris | **108** |
| Total kunjungan 2018–2023 (8 pasar spesifik) | **1.070.979** |
| Total kunjungan 2018–2023 (`All ships`) | **1.070.979** |
| Kunjungan `All ships` 2023-S2 | **101.886** |
| Median waktu `All ships` 2023-S2 | **1,27 hari** (`1,2660` hari / `30,38` jam) |
| Median waktu `Dry bulk carriers` 2023-S2 | **2,58 hari** (`2,5833` hari / `62,00` jam) |
| Median waktu `Liquid bulk carriers` 2023-S2 | **1,34 hari** (`1,3354` hari / `32,05` jam) |
| Median waktu `Container ships` 2023-S2 | **0,96 hari** (`0,9573` hari / `22,98` jam) |

### Skenario C — Filter 2: `period_label = '2023-S2'` DAN `benchmark_group = 'ASEAN'`
| Metrik Kontrol | Nilai Eksak PostgreSQL |
|---|---:|
| Jumlah baris (Indonesia 9 + Singapore 9 + Philippines 8) | **26** |
| Total kunjungan ASEAN 2023-S2 (pasar spesifik = `All ships`) | **162.588** |
| Median waktu `All ships` — Indonesia | **1,27 hari** (`1,2660`) |
| Median waktu `All ships` — Philippines | **0,84 hari** (`0,8382`) |
| Median waktu `All ships` — Singapore | **0,73 hari** (`0,7250`) |
