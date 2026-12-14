# Spesifikasi Looker Studio · Project 02 (SIMULASI)

**Status data:** SIMULASI deterministik FEFO (`seed = 202602`). Bukan data gudang atau rumah sakit nyata.

## 1. Sumber data

| Atribut | Nilai |
|---|---|
| Konektor | Google Sheets |
| Tab & rentang | `02_CLEAN_DATA!A1:Z1410` (1 baris header + 1.409 baris saldo) |
| Grain | 1 baris = 1 lot pada 1 tanggal potret (`lot_id`, `as_of`) |
| Aturan saldo semi-aditif | Saldo `qty` dan `stock_value_idr` **tidak boleh dijumlah lintas tanggal**. Filter tanggal bawaan wajib mengunci 1 tanggal potret (`2026-06-30`); grafik tren 12 minggu menampilkan setiap `as_of` sebagai titik terpisah. |

## 2. Tipe field (`02_CLEAN_DATA`)

| Field | Tipe Looker Studio | Agregasi bawaan |
|---|---|---|
| `lot_id`, `sku`, `sku_name`, `category`, `storage_zone`, `temp_range_c`, `supplier`, `uom`, `handling_flags`, `expiry_bucket` | Text | None |
| `as_of`, `received_on`, `expires_on` | Date (`YYYYMMDD`) | None |
| `is_latest_snapshot`, `expired_flag`, `at_risk_flag`, `active_lot_flag`, `cold_chain_flag`, `fefo_priority_flag` | Number | Sum |
| `qty`, `age_days`, `days_to_expiry` | Number | Sum (`qty`) / Average (`age_days`) |
| `unit_cost_idr`, `stock_value_idr`, `expired_value_idr`, `at_risk_value_idr` | Currency (IDR / `Rp`) | Sum |

## 3. Calculated fields (rumus persis)

> Catatan editor Looker Studio berbahasa Indonesia: pilih nama field dari daftar field (token) agar tidak muncul galat sintaksis.

| Nama field | Tipe | Rumus persis |
|---|---|---|
| `Porsi Nilai Berisiko` | Percent | `SUM(at_risk_value_idr) / SUM(stock_value_idr)` |
| `Porsi Nilai Kedaluwarsa` | Percent | `SUM(expired_value_idr) / SUM(stock_value_idr)` |
| `Lot Aktif Berisiko` | Number | `SUM(at_risk_flag * active_lot_flag)` |
| `Lot Aktif Kedaluwarsa` | Number | `SUM(expired_flag * active_lot_flag)` |
| `Umur Rata-Rata Aktif (hari)` | Number | `SUM(age_days * active_lot_flag) / SUM(active_lot_flag)` |

## 4. Tata letak satu halaman (`1600 × 1000 px`, tema terang)

**Palet warna:** Navy `#172F46` (judul & total stok), Teal `#096C69` (metrik sehat / pembanding), Koral `#B94E46` (berisiko 0–30 hari & kedaluwarsa `<0` hari), Abu `#5B6573` (label sekunder), Latar `#FFFFFF`, Garis `#C9CED6`.

### Baris atas (`y: 0–85`)
- Judul kiri: **SIMULASI · Lot mana harus diprioritaskan keluar (FEFO)?**
- Subjudul: `Potret mingguan 2026-04-14 s.d. 2026-06-30 · Seed 202602 · 40 SKU, 160 lot · Bukan data nyata`
- Kontrol filter kanan (`x: 920–1580`):
  1. **Dropdown `as_of`** (pilihan tunggal, bawaan **`2026-06-30`**) — berlaku untuk Scorecard, Bar Chart, dan Tabel Pengecualian (tidak memotong Grafik Tren 12 minggu).
  2. **Dropdown `storage_zone`** (multi-pilih, bawaan: semua).
  3. **Dropdown `category`** (multi-pilih, bawaan: semua).

### Baris KPI Scorecard (`y: 95–195`, 5 kartu sejajar)
1. **Total Nilai Stok (Rp)** — `SUM(stock_value_idr)` — warna `#172F46`
2. **Nilai Berisiko 0–30 Hari (Rp)** — `SUM(at_risk_value_idr)` — warna `#B94E46`
3. **Porsi Berisiko (%)** — `Porsi Nilai Berisiko` — warna `#B94E46`
4. **Nilai Kedaluwarsa <0 Hari (Rp)** — `SUM(expired_value_idr)` — warna `#945307` (dipisahkan dari berisiko)
5. **Lot Aktif / Total Lot** — `SUM(active_lot_flag)` (pembanding `COUNT(lot_id)`) — warna `#096C69`

### Baris Grafik Tengah (`y: 210–560`, 3 visual)
1. **Tren Mingguan Nilai Berisiko & Kedaluwarsa (`x: 20–620`)**
   - Jenis: Combo / Line chart, sumbu Y mulai dari **0**.
   - Dimensi: `as_of` (urut naik, 12 tanggal; abaikan filter tunggal `as_of` via grup chart terpisah atau rentang tetap `2026-04-14`–`2026-06-30`).
   - Metrik: `SUM(at_risk_value_idr)` (`#B94E46`) dan `SUM(expired_value_idr)` (`#172F46`).
2. **Nilai Berisiko & Kedaluwarsa per Zona Gudang (`x: 640–1100`)**
   - Jenis: Horizontal / vertical bar chart, sumbu mulai dari **0**.
   - Dimensi: `storage_zone`.
   - Metrik: `SUM(at_risk_value_idr)` (`#B94E46`), `SUM(expired_value_idr)` (`#172F46`).
   - Urutan: `SUM(at_risk_value_idr)` DESC.
3. **Distribusi Nilai Stok per Kelompok Kedaluwarsa (`x: 1120–1580`)**
   - Jenis: Bar chart, sumbu mulai dari **0**.
   - Dimensi: `expiry_bucket`.
   - Metrik: `SUM(stock_value_idr)` (`#096C69`).
   - Urutan: `SUM(stock_value_idr)` DESC (atau urutan kronologis bucket).

### Baris Bawah (`y: 575–980`, 2 visual)
4. **Nilai Berisiko per Kategori Produk (`x: 20–500`)**
   - Jenis: Bar chart, sumbu mulai dari **0**.
   - Dimensi: `category`.
   - Metrik: `SUM(at_risk_value_idr)` (`#B94E46`), `Porsi Nilai Berisiko`.
   - Urutan: `SUM(at_risk_value_idr)` DESC.
5. **Tabel Pengecualian: Antrean Prioritas FEFO & Karantina (`x: 520–1580`)**
   - Filter chart: `qty > 0` AND (`at_risk_flag = 1` OR `expired_flag = 1`).
   - Kolom: `lot_id`, `sku_name`, `storage_zone`, `expiry_bucket`, `days_to_expiry`, `qty`, `at_risk_value_idr`, `expired_value_idr`.
   - Urutan: `expired_flag` DESC, `at_risk_value_idr` DESC, `days_to_expiry` ASC.

## 5. Tabel nilai rekonsiliasi yang diharapkan (PostgreSQL `p02.reporting_mart`)

| Skenario filter | Total lot | Lot aktif | Unit | Total nilai stok (Rp) | Nilai berisiko 0–30h (Rp) | Porsi berisiko | Nilai kedaluwarsa <0h (Rp) | Porsi kedaluwarsa |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Default:** `as_of = 2026-06-30` | 160 | 126 | 6.586 | 173.257.000 | 9.527.000 | 5,50% | 28.944.500 | 16,71% |
| **Skenario 1:** `as_of = 2026-06-30` + `storage_zone = Zona Chiller` | 52 | 50 | 2.378 | 80.066.000 | 8.507.000 | 10,62% | 28.691.000 | 35,83% |
| **Skenario 2:** `as_of = 2026-05-12` + `category = Produk Susu & Olahan` | 29 | 29 | 1.712 | 63.873.000 | 16.004.500 | 25,06% | 8.511.000 | 13,32% |
