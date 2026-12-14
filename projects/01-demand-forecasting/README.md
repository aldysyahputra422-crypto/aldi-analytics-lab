# Project 01 — Peramalan Permintaan & Kekosongan Stok (FreshRetailNet-50K)

**Keputusan bisnis**: *Toko dan produk mana yang perlu ditelaah sebelum pemesanan berikutnya?*
**Risiko**: Pengisian ulang salah sasaran (*under-ordering* karena penjualan tersensor stockout atau *over-ordering* karena baseline tidak memisahkan hari kosong).
**Kelas data**: Observasi · FreshRetailNet-50K (Dingdong-Inc, Hugging Face, CC BY 4.0, revisi `c374e85975c82816c495acfa904cc55ab14a47d3`). **Bukan data Indonesia**; `sale_amount` adalah indeks penjualan terstandardisasi, bukan unit atau rupiah.

## Ringkasan KPI (Kota 3 · 26 Jun–2 Jul 2024 · 18.536 baris)

| Metrik | Nilai |
| --- | ---: |
| Lingkup baris | 18.536 (101 toko × 173 SKU × 7 hari) |
| WAPE MA4 vs Lag-7 | **54,56%** vs **60,77%** (−6,21 pp) |
| MAE MA4 vs Lag-7 | **0,377** vs **0,420** |
| Bias MA4 agregat | **-1,66%** (tanpa stockout **-10,67%**; ada stockout **+16,66%**) |
| Persentase hari kosong (≥1 jam) | **40,39%** (7.486 baris; jam kosong 22,66%) |
| Konsentrasi galat MG 6 | **62,24%** total galat absolut MA4 (`4.349,67 / 6.989,05`) |

## Struktur Direktori

- `run.py` — pipeline ulang-dari-nol: unduh → cek SHA-256 → profil → baseline tanpa bocor → muat PostgreSQL 14 (`p01`) → ekspor CSV.
- `02-data/` — `forecast_raw_public.csv`, `forecast_clean.csv`, `cleaning_log.csv`, `profile.csv` (`02-data/raw/` diabaikan git karena > 50 MB).
- `03-spreadsheet/` — `build_workbook.py` dan `FreshRetailNet-City3-Eval.xlsx` (10 tab, 50 named range, 1.200.134 sel, 5,00 MB; lulus `shared/quality-checks/workbook.py`).
- `04-erd/` — `build.py`, `export.sh`, `model.drawio` (4 halaman: Logical ERD, Physical ERD, Star schema, Data lineage) + PNG/SVG.
- `05-sql/` — `schema.sql`, `create_tables.sql`, `constraints.sql`, `transformations.sql`, `star_schema.sql`, `reporting_mart.sql`, `analytical_queries.sql`, `validation_queries.sql` (termasuk 8 uji negatif constraint).
- `06-analytics/` — `reporting_mart.csv` dan `analysis/*.csv` (semua keluaran SQL).
- `07-looker-studio/LOOKER_SPEC.md` — spesifikasi dashboard 1 halaman `1600×1000` dengan 3 skenario rekonsiliasi.
- `08-insights/` — `ringkasan.html` dan `01-Ringkasan.pdf` (1 halaman A4).
- `docs/` — dokumentasi lengkap (masalah bisnis, sumber & hash, kamus data, kualitas data, normalisasi 1NF→2NF→3NF, katalog KPI, temuan & rekomendasi, batasan, publikasi).
- `video/script.json` — naskah 17 segmen untuk video ringkas (±110 detik).

## Menjalankan Ulang dari Nol

```bash
# 1. Pipeline data + PostgreSQL schema p01 + ekspor CSV
.venv/bin/python projects/01-demand-forecasting/run.py --acquire --persist

# 2. Validasi SQL (lossless, kardinalitas, dan 8 uji negatif constraint)
psql -d analytics_lab -v ON_ERROR_STOP=1 -f projects/01-demand-forecasting/05-sql/validation_queries.sql

# 3. Bangun workbook 10 tab & uji kualitas struktur
.venv/bin/python projects/01-demand-forecasting/03-spreadsheet/build_workbook.py
.venv/bin/python shared/quality-checks/workbook.py projects/01-demand-forecasting/03-spreadsheet/FreshRetailNet-City3-Eval.xlsx

# 4. Bangun ERD dari skema PostgreSQL hidup & ekspor PNG/SVG
bash projects/01-demand-forecasting/04-erd/export.sh
```
