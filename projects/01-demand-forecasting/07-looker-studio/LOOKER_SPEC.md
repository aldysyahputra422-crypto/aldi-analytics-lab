# Spesifikasi Looker Studio — Project 01 (Peramalan Permintaan & Stockout)

## 1. Sumber Data

| Properti | Nilai |
| --- | --- |
| Jenis konektor | Google Sheets |
| Sumber | Tab `02_CLEAN_DATA` |
| Rentang tepat | `02_CLEAN_DATA!A1:AB18537` |
| Baris header | Baris 1 (28 kolom), 18.536 baris data |
| Grain | 1 baris = 1 toko × 1 SKU × 1 tanggal evaluasi (Kota 3, 26 Jun–2 Jul 2024) |
| Kelas data | **Observasi** (FreshRetailNet-50K, Hugging Face, CC BY 4.0; bukan data Indonesia) |

## 2. Daftar Field & Tipe di Looker Studio

| Kolom | Nama Field | Tipe | Agregasi Default | Catatan |
| --- | --- | --- | --- | --- |
| A | `obs_id` | Teks | Count Distinct | ID unik observasi harian |
| B | `dt` | Tanggal (YYYY-MM-DD) | — | Tanggal evaluasi (2024-06-26 s.d. 2024-07-02) |
| C | `day_name` | Teks | — | Nama hari bahasa Indonesia (Senin–Minggu) |
| D | `holiday_flag` | Angka | Sum | 0/1; 1 = akhir pekan/hari libur |
| E | `store_label` | Teks | — | Label toko (`Store <id>`) |
| F | `store_id` | Teks | Count Distinct | ID toko (101 toko unik di Kota 3) |
| G | `mgmt_group_label` | Teks | — | Label kelompok manajemen (`MG 0`–`MG 6`) |
| H | `management_group_id` | Teks | Count Distinct | ID kelompok manajemen (7 grup) |
| I | `first_cat_label` | Teks | — | Label kategori tingkat 1 (`Cat <id>`) |
| J | `first_category_id` | Teks | Count Distinct | ID kategori tingkat 1 (23 kategori) |
| K | `product_label` | Teks | — | Label produk (`SKU <id>`) |
| L | `product_id` | Teks | Count Distinct | ID produk (173 SKU unik di Kota 3) |
| M | `stockout_band` | Teks | — | `0 jam (tersedia)`, `1-4 jam`, `5-11 jam`, `12-16 jam (parah)` |
| N | `sale_amount` | Angka | Sum | Indeks penjualan terstandardisasi (bukan unit/rupiah) |
| O | `pred_lag7` | Angka | Sum | Proyeksi baseline Lag-7 dari data train (tanpa bocor eval) |
| P | `pred_ma4` | Angka | Sum | Proyeksi baseline MA4 (4 hari sepekan sama di train) |
| Q | `abs_err_lag7` | Angka | Sum | `|pred_lag7 - sale_amount|` |
| R | `abs_err_ma4` | Angka | Sum | `|pred_ma4 - sale_amount|` |
| S | `signed_err_lag7` | Angka | Sum | `pred_lag7 - sale_amount` |
| T | `signed_err_ma4` | Angka | Sum | `pred_ma4 - sale_amount` |
| U | `stockout_hours` | Angka | Sum | Jam kosong pukul 06–21 (0–16) |
| V | `stockout_day_flag` | Angka | Sum | 1 bila `stockout_hours > 0`, selainnya 0 |
| W | `full_day_oos_flag` | Angka | Sum | 1 bila `stockout_hours = 16`, selainnya 0 |
| X | `zero_sale_flag` | Angka | Sum | 1 bila `sale_amount = 0`, selainnya 0 |
| Y | `discount` | Angka | Average | Rasio harga setelah diskon (0–1; 32 baris bernilai 0) |
| Z | `discount_zero_flag` | Angka | Sum | 1 bila `discount = 0`, selainnya 0 |
| AA | `activity_flag` | Angka | Sum | 1 bila ada aktivitas promosi |
| AB | `train4w_oos_days` | Angka | Average | Jumlah hari kosong pada 4 hari sepekan sama di train (0–4) |

## 3. Calculated Fields (Rumus Persis)

Buat pada level sumber data (bukan level chart) agar konsisten di seluruh scorecard dan tabel:

| Nama Field | Rumus Looker Studio | Format |
| --- | --- | --- |
| `Baris Evaluasi` | `COUNT(obs_id)` | Angka (`#,##0`) |
| `WAPE MA4` | `SUM(abs_err_ma4) / SUM(sale_amount)` | Persen (`0.00%`) |
| `WAPE Lag-7` | `SUM(abs_err_lag7) / SUM(sale_amount)` | Persen (`0.00%`) |
| `MAE MA4` | `SUM(abs_err_ma4) / COUNT(obs_id)` | Desimal (`0.000`) |
| `Bias MA4` | `SUM(signed_err_ma4) / SUM(sale_amount)` | Persen (`+0.00%;-0.00%;0.00%`) |
| `Persentase Hari Kosong` | `SUM(stockout_day_flag) / COUNT(obs_id)` | Persen (`0.00%`) |
| `Persentase Jam Kosong` | `SUM(stockout_hours) / (COUNT(obs_id) * 16)` | Persen (`0.00%`) |

> Catatan: bila UI Looker Studio berbahasa Indonesia, pilih token field dari daftar otomatis alih-alih mengetik manual agar nama field multi-kata tidak dianggap teks biasa.

## 4. Tata Letak — Satu Halaman `1600 × 1000 px`

### Palet Warna (`DESIGN_STANDARD.md`)
- **Navy utama**: `#172F46` (header, aktual, batang utama)
- **Teal aksen**: `#096C69` (baseline MA4, perbandingan positif/normal)
- **Koral peringatan**: `#B94E46` (WAPE tinggi, stockout, bias berlebih)
- **Abu netral**: `#5B6573` (teks sekunder), `#C9CED6` (garis batas), `#F5F7FA` (latar kartu)
- **Tipografi**: Arial. Tanpa latar dekoratif atau bayangan berat.

### Struktur Grid

| Baris | Koordinat (x, y, w, h) | Komponen | Konfigurasi |
| --- | --- | --- | --- |
| **Header** | `(20, 16, 1020, 68)` | Judul & konteks | Judul: *"Toko dan produk mana yang perlu ditelaah sebelum pemesanan berikutnya?"* · Subjudul: *"Observasi · FreshRetailNet-50K · Kota 3 (101 toko, 173 SKU) · 26 Jun–2 Jul 2024 · Bukan data Indonesia"* |
| **Filter 1** | `(1060, 22, 170, 52)` | Rentang tanggal | Field: `dt` (default `2024-06-26` s.d. `2024-07-02`) |
| **Filter 2** | `(1242, 22, 160, 52)` | Drop-down | Field: `mgmt_group_label` (`MG 0`–`MG 6`) |
| **Filter 3** | `(1414, 22, 166, 52)` | Drop-down | Field: `stockout_band` |
| **KPI 1** | `(20, 96, 300, 92)` | Scorecard | Metrik: `Baris Evaluasi` (`18.536`) |
| **KPI 2** | `(335, 96, 300, 92)` | Scorecard | Metrik: `WAPE MA4` (`54,56%`, warna `#096C69`) |
| **KPI 3** | `(650, 96, 300, 92)` | Scorecard | Metrik: `WAPE Lag-7` (`60,77%`, warna `#5B6573`) |
| **KPI 4** | `(965, 96, 300, 92)` | Scorecard | Metrik: `Bias MA4` (`-1,66%`) |
| **KPI 5** | `(1280, 96, 300, 92)` | Scorecard | Metrik: `Persentase Hari Kosong` (`40,39%`, warna `#B94E46`) |
| **Chart 1** | `(20, 204, 770, 340)` | Combo chart (Tren harian) | Dimensi: `dt` (urut naik). Batang kiri: `SUM(sale_amount)` (`#172F46`) & `SUM(pred_ma4)` (`#096C69`), sumbu Y kiri mulai dari **0**. Garis kanan: `Persentase Hari Kosong` (`#B94E46`), sumbu Y kanan mulai dari **0%**. |
| **Chart 2** | `(810, 204, 770, 340)` | Bar chart horizontal (Status stockout) | Dimensi: `stockout_band` (urut menurut `stockout_band` 0→12–16 jam). Metrik: `WAPE MA4` (`#B94E46`) dan `Bias MA4` (`#172F46`). Sumbu mulai dari **0** untuk WAPE. Label data aktif. |
| **Chart 3** | `(20, 560, 480, 420)` | Bar chart horizontal (Kelompok manajemen) | Dimensi: `mgmt_group_label`. Metrik: `SUM(abs_err_ma4)` (`#172F46`) + tooltip `WAPE MA4` & `Persentase Hari Kosong`. Urut turun menurut `SUM(abs_err_ma4)`. |
| **Chart 4** | `(516, 560, 516, 420)` | Tabel pengecualian SKU | Dimensi: `product_label`, `mgmt_group_label`. Metrik: `SUM(abs_err_ma4)`, `WAPE MA4`, `Bias MA4`, `Persentase Hari Kosong`. Urut turun menurut `SUM(abs_err_ma4)`. 10 baris per halaman + pagination. |
| **Chart 5** | `(1048, 560, 532, 420)` | Tabel pengecualian Toko × SKU | Dimensi: `store_label`, `product_label`, `mgmt_group_label`. Metrik: `SUM(abs_err_ma4)`, `WAPE MA4`, `Bias MA4`, `SUM(stockout_day_flag)`. Urut turun menurut `SUM(abs_err_ma4)`. 10 baris per halaman. |

## 5. Tabel Nilai yang Diharapkan untuk Rekonsiliasi

Sumber kebenaran: `06-analytics/analysis/filter_scenarios.csv` (dihasilkan langsung dari PostgreSQL `p01.reporting_mart`). Dashboard lulus QA bila seluruh angka di bawah cocok hingga 2 desimal persen.

| Skenario | Pengaturan Filter | Baris | Total Indeks Aktual | WAPE MA4 | WAPE Lag-7 | Bias MA4 | Hari Kosong |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Default** | Semua Kota 3 (`2024-06-26` s.d. `2024-07-02`) | 18.536 | 12.809,93 | 54,56% | 60,77% | -1,66% | 40,39% |
| **Filter 1** | `mgmt_group_label = "MG 6"` | 9.863 | 7.105,83 | 61,21% | 68,62% | -7,51% | 41,86% |
| **Filter 2** | `dt` = `2024-06-29` s.d. `2024-06-30` DAN `stockout_band` ≠ `0 jam (tersedia)` | 2.311 | 1.524,15 | 78,16% | 85,48% | +23,64% | 100,00% |

### Rekonsiliasi Baris Teratas Tabel Pengecualian (Default)
- **SKU #1**: `SKU 92` (`MG 6`) — Galat Absolut MA4 `495,76`, WAPE MA4 `96,81%`, Bias `-13,86%`, Hari Kosong `64,29%`.
- **SKU #2**: `SKU 316` (`MG 6`) — Galat Absolut MA4 `382,21`, WAPE MA4 `62,46%`, Bias `-30,16%`, Hari Kosong `46,58%`.
- **Pasangan #1**: `Store 113` × `SKU 280` (`MG 6`) — Galat Absolut MA4 `19,45`, WAPE MA4 `57,37%`, Hari Kosong `4` dari 7 hari.
- **Pasangan #2**: `Store 429` × `SKU 92` (`MG 6`) — Galat Absolut MA4 `19,10`, WAPE MA4 `79,92%`, Hari Kosong `5` dari 7 hari.
