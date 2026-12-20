# Project 10 · Retensi Pelanggan & Analisis Kohort (UCI Online Retail)

**Kelas data**: Observasi (UCI Online Retail, id 352, CC BY 4.0, 2010-12-01 s.d. 2011-12-09). Bukan data Indonesia; bukan simulasi.

## Keputusan bisnis
Mengidentifikasi kohort pelanggan dan kelompok nilai order pertama dengan retensi bulan berikutnya (M+1) terendah agar tim CRM dapat memprioritaskan onboarding 30 hari pertama dan kampanye *win-back* tanpa membuat klaim kausal yang tidak didukung data.

## Ringkasan hasil terverifikasi

| Metrik | Nilai | Catatan |
|---|---:|---|
| Baris mentah → item bersih | 541.909 → **397.884** | 7 tahap pembersihan tercatat dengan ID asli |
| Invoice bersih / Pelanggan | **18.532** / **4.338** | 3.665 SKU, 37 negara |
| Pendapatan bersih / AOV | **£8.911.407,90** / **£480,87** | Pembatalan (`C`), penyesuaian (`A`), anonim, & `UnitPrice <= 0` dikeluarkan |
| **Retensi M+1 matang** | **23,65%** (940 / 3.974) | Kohort `2010-12` s.d. `2011-10`; tanpa `2010-12` tersensor kiri = **19,94%** |
| **Kohort terlemah** | **2011-03: 15,04%** (68 / 452) | Diikuti `2011-06` (17,36%) dan `2011-07` (18,09%) |
| **Gap tier order pertama** | **<£300: 19,68%** vs **≥£300: 27,43%** | Selisih +7,75 poin persentase (1.936 vs 2.038 pelanggan matang) |
| Tingkat repeat / Frekuensi | **65,58%** / **4,27** | 2.845 pelanggan repeat; 285 pelanggan *At Risk* (pasif 156,6 hari) |

## Reproduksi dari nol

```bash
# 1. Unduh (SHA-256 terverifikasi), bersihkan, muat PostgreSQL 14 (schema p10), validasi & ekspor CSV
.venv/bin/python projects/10-customer-retention/run.py --acquire --persist

# 2. Bangun workbook 10 tab & luluskan pemeriksaan struktural
.venv/bin/python projects/10-customer-retention/03-spreadsheet/build_workbook.py
.venv/bin/python shared/quality-checks/workbook.py projects/10-customer-retention/03-spreadsheet/Online-Retail-2010-2011.xlsx

# 3. Bangun model.drawio dari metadata PostgreSQL & ekspor PNG/SVG 4 halaman
DISPLAY="" bash projects/10-customer-retention/04-erd/export.sh

# 4. Cetak PDF ringkasan 1 halaman A4
google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=projects/10-customer-retention/08-insights/10-Ringkasan.pdf \
  projects/10-customer-retention/08-insights/ringkasan.html
```

## Struktur direktori

- `run.py` — pipeline end-to-end (unduh, SHA-256, profil, bersih, PostgreSQL 14 `p10`, validasi, ekspor).
- `01-research/CONTRACT.md` — kontrak keputusan bisnis, data, KPI, dan kriteria penerimaan.
- `02-data/` — CSV raw publik (grain invoice, 25.900 baris), bersih (397.884 baris), `cleaning_log.csv`, `profile.csv`, `sample_1nf_raw.csv`. (`02-data/raw/` diabaikan `.gitignore`).
- `03-spreadsheet/` — `build_workbook.py` + `Online-Retail-2010-2011.xlsx` (10 tab, 1.236.236 sel, 4,75 MB, `PASS (structure)`).
- `04-erd/` — `build.py`, `export.sh`, `model.drawio`, serta `logical`, `physical`, `star`, `lineage` (PNG + SVG).
- `05-sql/` — `schema`, `create_tables`, `constraints`, `transformations`, `star_schema`, `reporting_mart`, `analytical_queries`, `validation_queries` (termasuk uji `EXCEPT ALL` & 7 uji negatif constraint).
- `06-analytics/` — CSV hasil analisis & tabel model + `reporting_mart.csv`.
- `07-looker-studio/LOOKER_SPEC.md` — spesifikasi Looker Studio 1 halaman (1600×1000) + tabel rekonsiliasi 3 skenario.
- `08-insights/` — `ringkasan.html` & `10-Ringkasan.pdf` (1 halaman A4).
- `docs/` — `BUSINESS_PROBLEM`, `DATA_SOURCES`, `DATA_DICTIONARY`, `DATA_QUALITY_REPORT`, `NORMALIZATION_NOTES`, `KPI_CATALOG`, `BUSINESS_INSIGHTS`, `LIMITATIONS`, `publication`.
- `video/script.json` — 17 segmen naskah video demo (~110 detik VO Inggris + takarir Indonesia).
