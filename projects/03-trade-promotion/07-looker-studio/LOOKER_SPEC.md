# Spesifikasi Looker Studio · Project 03 (SIMULASI)

**Kelas data:** SIMULASI (generator deterministik, seed `202603`, 20 SKU × 84 hari = 1.680 baris). Bukan data perusahaan nyata.

## 1. Sumber data

| Atribut | Nilai |
|---|---|
| Konektor | Google Sheets |
| Tab & rentang | `02_CLEAN_DATA!A1:AJ1681` |
| Header | Baris 1 (`sale_id` s.d. `posm_flag`) |
| Jumlah baris data | 1.680 |
| Kredensial | Pemilik (Owner's credentials), akses publik hanya lihat |

## 2. Tipe field utama

| Field | Tipe Looker Studio | Format | Peran |
|---|---|---|---|
| `sale_date` | Date (`YYYYMMDD`) | ISO `YYYY-MM-DD` | Dimensi tanggal & filter waktu |
| `week_start` | Date (`YYYYMMDD`) | `DD MMM` | Sumbu tren mingguan |
| `week_number` | Number | Integer | Urutan minggu (1–12) |
| `sku_code` | Text | — | Dimensi pengecualian |
| `sku_name` | Text | — | Label SKU |
| `brand_name` | Text | — | Dimensi merek |
| `category_name` | Text | — | Filter kategori |
| `margin_tier` | Text | — | Dimensi tier margin dasar |
| `promo_id` | Text | — | Dimensi kampanye |
| `mechanic_name` | Text | — | Filter & perbandingan mekanik |
| `units` | Number | `#,##0` | Metrik volume |
| `discount_value` | Currency (IDR) | `Rp#,##0` | Metrik nilai diskon |
| `gross_revenue` | Currency (IDR) | `Rp#,##0` | Pembilang/penyebut diskon efektif |
| `net_revenue` | Currency (IDR) | `Rp#,##0` | Metrik pendapatan bersih |
| `gross_margin` | Currency (IDR) | `Rp#,##0` | Metrik margin kotor |
| `baseline_margin` | Currency (IDR) | `Rp#,##0` | Margin hari setara tanpa promo |
| `margin_gap_vs_baseline` | Currency (IDR) | `Rp#,##0` | Selisih margin vs hari setara |
| `promo_flag` | Number (0/1) | `#,##0` | Penyebut metrik promo |
| `negative_margin_flag` | Number (0/1) | `#,##0` | Hitungan hari margin negatif |
| `zero_volume_flag` | Number (0/1) | `#,##0` | Hitungan hari volume nol |
| `breakeven_met_flag` | Number (0/1) | `#,##0` | Hitungan hari promo capai impas |
| `margin_erosion_flag` | Number (0/1) | `#,##0` | Hitungan hari promo kikis margin |

## 3. Calculated fields (rumus persis)

> Catatan editor Looker Studio: pilih field dari daftar field sebagai token agar tidak gagal validasi.

| Nama field | Rumus persis | Format |
|---|---|---|
| `Persentase Margin Kotor` | `SUM(gross_margin) / SUM(net_revenue)` | Persen (`0,00%`) |
| `Diskon Efektif` | `SUM(discount_value) / SUM(gross_revenue)` | Persen (`0,00%`) |
| `Selisih Margin Promo` | `SUM(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END)` | IDR (`Rp#,##0`) |
| `Tingkat Capai Impas` | `SUM(breakeven_met_flag) / SUM(promo_flag)` | Persen (`0,00%`) |
| `Tingkat Kikis Margin` | `SUM(margin_erosion_flag) / SUM(promo_flag)` | Persen (`0,00%`) |

## 4. Tata letak halaman tunggal (`1600 × 1000 px`)

**Palet warna:** Latar `#FFFFFF`, header & seri primer navy `#172F46`, metrik sehat teal `#096C69`, masalah/erosi koral `#B94E46`, pembanding abu `#8C96A5`. Font: Arial.

### Baris atas (`y: 0–90`)
- **Judul keputusan:** `Diskon Mengikis Margin — Uji Impas Promosi Dagang (SIMULASI)`
- **Subjudul:** `Periode 5 Jan–29 Mar 2026 (12 minggu, 20 SKU) · SIMULASI seed 202603 · Pembanding hari setara (bukan kausal)`
- **Kontrol filter (kanan atas):**
  1. Rentang tanggal (`sale_date`, default `2026-01-05` s.d. `2026-03-29`)
  2. Dropdown `mechanic_name` (multi-pilih: `Regular (0%)`, `TPR 10%`, `Deep Cut 20%`)
  3. Dropdown `category_name` (multi-pilih: 4 kategori)

### Baris KPI scorecard (`y: 100–205`, 5 kartu sejajar)
1. **Margin Kotor (Rp):** `SUM(gross_margin)` · warna `#172F46`
2. **Margin Kotor (%):** `Persentase Margin Kotor` · warna `#096C69`
3. **Selisih Margin Promo vs Hari Setara (Rp):** `Selisih Margin Promo` · warna `#B94E46`
4. **SKU-Hari Margin Negatif:** `SUM(negative_margin_flag)` · warna `#B94E46`
5. **Tingkat Capai Impas Promo:** `Tingkat Capai Impas` · warna `#096C69`

### Baris visual tengah (`y: 220–560`, 2 kolom)
1. **Chart 1 (kiri, `w: 820`) — Tren mingguan margin kotor vs pendapatan bersih (Combo chart)**
   - Dimensi: `week_start` (urut naik)
   - Metrik batang: `SUM(gross_margin)` (teal `#096C69`, sumbu Y kiri mulai dari **0**)
   - Metrik garis: `SUM(units)` (navy `#172F46`, sumbu Y kanan mulai dari **0**)
   - Tujuan: memperlihatkan lonjakan unit pada minggu Deep Cut 20% (W4, W8, W12) yang justru menjatuhkan margin kotor.
2. **Chart 2 (kanan, `w: 720`) — Perbandingan mekanik diskon (Clustered bar chart)**
   - Dimensi: `mechanic_name` (urut menurut `discount_rate` naik)
   - Metrik: `SUM(gross_margin)` (navy `#172F46`) dan `SUM(baseline_margin)` (abu `#8C96A5`), sumbu mulai dari **0**
   - Tujuan: membandingkan margin aktual vs baseline hari setara pada 0%, 10%, dan 20%.

### Baris visual bawah (`y: 575–980`, 2 kolom)
3. **Chart 3 (kiri, `w: 620`) — Matriks tier margin × mekanik (Pivot / Grouped bar, filter `promo_flag = 1`)**
   - Dimensi: `margin_tier`, Breakdown: `mechanic_name`
   - Metrik: `Selisih Margin Promo` (koral `#B94E46` untuk negatif, teal `#096C69` untuk positif)
   - Urutan: `Selisih Margin Promo` naik (terburuk di atas)
4. **Chart 4 (kanan, `w: 920`) — Tabel pengecualian SKU (Table, filter `promo_flag = 1`)**
   - Dimensi: `sku_code`, `sku_name`, `category_name`, `margin_tier`
   - Metrik: `SUM(units)`, `SUM(gross_margin)`, `Selisih Margin Promo`, `SUM(negative_margin_flag)`, `Tingkat Capai Impas`
   - Urutan: **`Selisih Margin Promo` ASC** (pengikisan margin terbesar di baris teratas: `SKU-19`, `SKU-14`, `SKU-12`, `SKU-20`, `SKU-07`, `SKU-02`).

## 5. Tabel nilai rekonsiliasi yang diharapkan (SQL `filter_reconciliation.csv`)

Semua angka wajib identik dengan kueri PostgreSQL (`06-analytics/analysis/filter_reconciliation.csv`):

| Skenario filter | Baris | Unit | Pendapatan bersih | Margin kotor | Margin % | Hari margin negatif | Hari kikis margin | Capai impas | Selisih margin promo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Default (semua data)** | 1.680 | 70.075 | Rp1.959.452.600 | Rp486.801.300 | 24,84% | 105 | 404 | 100 | −Rp46.944.233 |
| **Filter 1:** `mechanic_name = Deep Cut 20%` | 252 | 16.393 | Rp381.580.800 | Rp26.912.900 | 7,05% | 105 | 238 | 14 | −Rp41.776.319 |
| **Filter 2:** `mechanic_name = TPR 10%` & `category_name = Perawatan Diri` | 49 | 1.567 | Rp86.945.400 | Rp24.312.200 | 27,96% | 0 | 31 | 18 | −Rp1.452.760 |

Uji tambahan: filter kosong (mis. `mechanic_name = Deep Cut 20%` pada minggu non-promo W1 `2026-01-05`–`2026-01-11`) harus menampilkan pesan "Tidak ada data" tanpa error rumus, lalu tombol Reset mengembalikan nilai Default.
