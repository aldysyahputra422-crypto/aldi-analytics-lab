# Spesifikasi Dashboard Looker Studio — Project 06 (Warehouse & Distribution)

## 1. Sumber Data & Rentang
- **Konektor:** Google Sheets
- **Workbook:** `Mendeley-Picking-2023.xlsx` (diimpor ke Google Sheets)
- **Tab:** `02_CLEAN_DATA`
- **Rentang persis:** `02_CLEAN_DATA!A1:S36466` (1 baris header + 36.465 baris data, grain = 1 baris per unit pengambilan / `pick_id`)
- **Kelas data:** **OBSERVASI** (Mendeley Data `pf2w725pw3` v1, CC BY 4.0)
- **Periode:** 1 September 2023 – 19 Oktober 2023 (28 hari operasi)

## 2. Skema Field Sumber (`02_CLEAN_DATA!A1:S36466`)

| Kolom | Nama Field | Tipe Looker Studio | Agregasi Default | Peran |
|---|---|---|---|---|
| A | `pick_id` | Number | Count Distinct | Primary key baris |
| B | `wave_number` | Text (ubah dari Number) | None | Dimensi gelombang (ID) |
| C | `wave_date` | Date (`YYYY-MM-DD`) | None | Dimensi tanggal utama |
| D | `month_start` | Date (`YYYY-MM-DD`) | None | Dimensi bulan |
| E | `week_start` | Date (`YYYY-MM-DD`) | None | Dimensi minggu ISO |
| F | `reference` | Text | None | Dimensi kode produk (SKU) |
| G | `abc_code` | Text | None | Dimensi kelas ABC (`A`, `B`, `C`) |
| H | `size_us` | Number | Average | Atribut ukuran |
| I | `location_code` | Text | None | Dimensi kode lokasi rak |
| J | `aisle_code` | Text | None | Dimensi lorong/zona |
| K | `location_mapped` | Text | None | Status pemetaan (`Mapped` / `Unmapped`) |
| L | `operator_name` | Text | None | Dimensi operator picking |
| M | `wave_location_key` | Text | None | Kunci komposit `wave_number|location_code` |
| N | `location_band` | Text | None | Pita lokasi/gelombang (`1 lokasi` s.d. `>=20 lokasi`) |
| O | `quantity_to_pick` | Number | Sum | Unit diambil (`=1` per baris) |
| P | `first_wave_flag` | Number | Sum | Flag `1` pada baris pertama tiap gelombang |
| Q | `first_wave_loc_flag` | Number | Sum | Flag `1` pada baris pertama tiap pasangan wave-lokasi |
| R | `unmatched_loc_flag` | Number | Sum | Flag `1` bila lokasi tanpa koordinat di master |
| S | `high_loc_wave_first_flag` | Number | Sum | Flag `1` pada baris pertama gelombang dengan ≥18 lokasi |

## 3. Calculated Fields (Rumus Persis Looker Studio)

| Nama Calculated Field | Rumus Persis | Format |
|---|---|---|
| `Total Unit` | `SUM(quantity_to_pick)` | Number (`#,##0`) |
| `Total Gelombang` | `COUNT_DISTINCT(wave_number)` | Number (`#,##0`) |
| `Pasangan Wave-Lokasi` | `COUNT_DISTINCT(wave_location_key)` | Number (`#,##0`) |
| `Rata-rata Lokasi/Gelombang` | `COUNT_DISTINCT(wave_location_key) / COUNT_DISTINCT(wave_number)` | Number (`0.00`) |
| `Intensitas Picking` | `SUM(quantity_to_pick) / COUNT_DISTINCT(wave_location_key)` | Number (`0.00`) |
| `Gelombang >=18 Lokasi` | `SUM(high_loc_wave_first_flag)` | Number (`#,##0`) |
| `Porsi Gelombang >=18 Lokasi` | `SUM(high_loc_wave_first_flag) / COUNT_DISTINCT(wave_number)` | Percent (`0.00%`) |
| `Unit Tanpa Koordinat` | `SUM(unmatched_loc_flag)` | Number (`#,##0`) |
| `Porsi Unit Tanpa Koordinat` | `SUM(unmatched_loc_flag) / SUM(quantity_to_pick)` | Percent (`0.00%`) |

> Catatan: pada filter per dimensi tingkat baris (mis. `operator_name` atau `abc_code`), gunakan `COUNT_DISTINCT(wave_number)` dan `COUNT_DISTINCT(wave_location_key)` agar gelombang multi-operator (23 gelombang memiliki 2 operator) tetap terhitung akurat pada dimensi tersebut.

## 4. Tata Letak Halaman Tunggal (`1600 × 1000 px`)

### Palet Warna (DESIGN_STANDARD)
- **Navy utama:** `#172F46` (header, batang utama, teks judul)
- **Teal sekunder:** `#096C69` (garis tren sekunder, status terpetakan)
- **Koral masalah:** `#B94E46` (gelombang ≥18 lokasi, lokasi tanpa koordinat, sorotan pengecualian)
- **Abu netral:** `#5B6573` (subjudul, sumbu), `#E6E9EE` (grid/garis tipis), `#FFFFFF` (kanvas)
- **Tipografi:** Arial

### Grid & Komponen

1. **Baris Header (`y: 0–84 px`, lebar penuh `1600 px`, latar `#172F46`, teks `#FFFFFF`)**
   - Kiri: Judul keputusan — **"Gelombang picking mana yang perlu ditata ulang karena terlalu banyak lokasi?"**
   - Subjudul: `OBSERVASI · Mendeley Picking v1 (pf2w725pw3, CC BY 4.0) · 1 Sep – 19 Okt 2023 · 1 baris = 1 unit diambil`
   - Kanan (`x: 1020–1580`): 3 kontrol filter global:
     - **Rentang Tanggal:** `wave_date` (default: `2023-09-01` s.d. `2023-10-19`)
     - **Filter Kategori 1 (Drop-down):** `operator_name`
     - **Filter Kategori 2 (Drop-down):** `location_mapped` (`Mapped` / `Unmapped`) atau `abc_code` (`A`, `B`, `C`)

2. **Baris KPI Scorecard (`y: 96–196 px`, 5 kartu sejajar, tinggi `100 px`)**
   - **KPI 1:** `Total Unit` (`36.465`) — Navy `#172F46`
   - **KPI 2:** `Total Gelombang` (`1.568`) — Navy `#172F46`
   - **KPI 3:** `Rata-rata Lokasi/Gelombang` (`12,03`) — Teal `#096C69`
   - **KPI 4:** `Gelombang >=18 Lokasi` (`386` / `24,62%`) — Koral `#B94E46`
   - **KPI 5:** `Unit Tanpa Koordinat` (`1.818` / `4,99%`) — Koral `#B94E46`

3. **Baris Chart Tengah (`y: 212–580 px`, 2 kolom: kiri `770 px`, kanan `770 px`)**
   - **Chart 1 (Kiri — Combo Line/Bar Tren Mingguan):** *"Tren mingguan: porsi gelombang ≥18 lokasi naik ke 35%"*
     - Dimensi: `week_start` (urut naik `ASC`)
     - Metrik batang (sumbu kiri, mulai dari **0**): `Total Gelombang` (`#172F46`)
     - Metrik garis (sumbu kanan, mulai dari **0%**): `Porsi Gelombang >=18 Lokasi` (`#B94E46`)
   - **Chart 2 (Kanan — Horizontal Bar Perbandingan Pita Lokasi):** *"Distribusi kunjungan wave-lokasi menurut pita lokasi"*
     - Dimensi: `location_band` (urut: `1 lokasi`, `2-5 lokasi`, `6-10 lokasi`, `11-17 lokasi`, `18-19 lokasi`, `>=20 lokasi`)
     - Metrik: `Pasangan Wave-Lokasi` (warna `#B94E46` untuk `18-19 lokasi` & `>=20 lokasi`, `#172F46` untuk lainnya; sumbu X mulai dari **0**)
     - Label data: aktif, plus tooltip `Intensitas Picking`

4. **Baris Chart Bawah (`y: 596–976 px`, 2 kolom: kiri `770 px`, kanan `770 px`)**
   - **Chart 3 (Kiri — Horizontal Bar Beban Operator):** *"Porsi gelombang ≥18 lokasi per operator"*
     - Dimensi: `operator_name`
     - Metrik 1 (batang): `Porsi Gelombang >=18 Lokasi` (`#B94E46`, sumbu mulai dari **0%**)
     - Metrik 2 (tooltip/label): `Total Gelombang`, `Intensitas Picking`
     - Sort: `Porsi Gelombang >=18 Lokasi` `DESC`
   - **Chart 4 (Kanan — Tabel Pengecualian Gelombang Prioritas):** *"Daftar gelombang prioritas untuk ditata ulang (urut lokasi terbanyak)"*
     - Dimensi: `wave_number`, `wave_date`, `operator_name`
     - Metrik: `Pasangan Wave-Lokasi` (label: `Lokasi Unik`), `Total Unit`, `Intensitas Picking`, `Unit Tanpa Koordinat`
     - Sort utama: `Pasangan Wave-Lokasi` `DESC`, sekunder `Intensitas Picking` `ASC`
     - Conditional formatting: sorot koral muda `#F8E0DE` bila `Lokasi Unik >= 18` atau `Unit Tanpa Koordinat > 0`
     - Catatan kaki tipis di bawah tabel: `Lokasi tanpa koordinat: RC-01 menyumbang 1.690 dari 1.818 unit (92,96%).`

## 5. Tabel Nilai yang Diharapkan untuk Rekonsiliasi (SQL vs Looker)

Sumber: `06-analytics/analysis/looker_scenarios.csv` (hasil langsung `05-sql/analytical_queries.sql` pada schema `p06`).

| Skenario Filter | Total Unit | Total Gelombang | Pasangan Wave-Lokasi | Intensitas Picking | Rata-rata Lokasi/Gelombang | Gelombang >=18 Lokasi | Unit Tanpa Koordinat |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Default (Sep–Okt 2023)** | 36.465 | 1.568 | 18.865 | 1,93 | 12,03 | 386 | 1.818 |
| **Filter 1: Oktober 2023 (`2023-10-01` s.d. `2023-10-19`)** | 16.158 | 699 | 9.541 | 1,69 | 13,65 | 206 | 291 |
| **Filter 2: `operator_name = Operator_5`** | 2.817 | 125 | 1.649 | 1,71 | 13,19 | 40 | 68 |

> Kriteria lulus rekonsiliasi (Gerbang F): selisih antara Looker Studio dan tabel di atas harus **0** pada seluruh metrik untuk ketiga skenario.
