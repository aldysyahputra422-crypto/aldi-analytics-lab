# 03 · Diskon mengikis margin — Uji impas promosi dagang (SIMULASI)

Studi **SIMULASI** deterministik (seed `202603`) atas **1.680 SKU-hari** (20 SKU × 84 hari, 5 Januari–29 Maret 2026) untuk menjawab berapa tambahan unit yang dibutuhkan agar diskon 10% atau 20% mempertahankan margin kotor. Bukan data perusahaan nyata; pembanding hari setara bersifat deskriptif, bukan uplift kausal.

**Temuan utama:** dari total selisih margin promo **−Rp46.944.233** dibanding hari setara tanpa promo, **89,0% (−Rp41.776.319) berasal dari Deep Cut 20%**. Lima SKU bermargin dasar <20% mencetak **105 SKU-hari bermargin unit negatif** (rugi kotor −Rp5.272.600; 52,6% dari seluruh kebocoran margin). Satu-satunya segmen berselisih positif adalah **TPR 10% pada SKU margin tinggi (≥32%)** sebesar **+Rp433.213** (50,71% mencapai impas). [Temuan dan rekomendasi](docs/BUSINESS_INSIGHTS.md)

[Looker Studio](LOOKER_URL) · [Google Sheet](SHEET_URL) · [Ringkasan PDF](08-insights/03-Ringkasan.pdf)

## Alur

|Tahap|Artefak|
|---|---|
|Masalah|[BUSINESS_PROBLEM.md](docs/BUSINESS_PROBLEM.md) · [kontrak](01-research/CONTRACT.md)|
|Sumber|[DATA_SOURCES.md](docs/DATA_SOURCES.md) · [metadata simulasi](02-data/simulation_meta.json)|
|Pembersihan|[DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md) · [log](02-data/cleaning_log.csv) · [profil](02-data/profile.csv)|
|Kamus|[DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)|
|Normalisasi dan ERD|[NORMALIZATION_NOTES.md](docs/NORMALIZATION_NOTES.md) · [logis](04-erd/logical.png) · [fisik](04-erd/physical.png) · [star](04-erd/star.png) · [lineage](04-erd/lineage.png) · [draw.io](04-erd/model.drawio)|
|PostgreSQL|[05-sql/](05-sql/): skema `p03`, 8 tabel 3NF, constraint, star schema, mart, 12 kueri analitik, validasi round-trip & 8 uji negatif|
|Workbook|[Trade-Promo-Simulasi.xlsx](03-spreadsheet/Trade-Promo-Simulasi.xlsx), 10 tab: `00_README`, `01_RAW_DATA`, `02_CLEAN_DATA`, `03_CLEANING_LOG`, `04_1NF`, `05_2NF`, `06_3NF`, `07_FACT_DAILY_SALE`, `08_PIVOT_ANALYSIS`, `09_QA_DICTIONARY`|
|Dashboard|[Spesifikasi Looker Studio](07-looker-studio/LOOKER_SPEC.md), 1 halaman 1600×1000 + tabel rekonsiliasi|
|KPI|[KPI_CATALOG.md](docs/KPI_CATALOG.md)|
|Temuan|[BUSINESS_INSIGHTS.md](docs/BUSINESS_INSIGHTS.md)|
|Batas|[LIMITATIONS.md](docs/LIMITATIONS.md)|
|Naskah video|[video/script.json](video/script.json), 16 segmen|
|Publikasi|[publication.md](docs/publication.md)|

## Reproduksi

Python 3.12, PostgreSQL 14 lokal lewat socket Linux, database uji `analytics_lab`.

```sh
../../.venv/bin/pip install -r ../../requirements.txt
createdb analytics_lab                        # sekali saja
../../.venv/bin/python run.py --generate      # bangkitkan raw (seed 202603), cek hash, muat, validasi, ekspor, rollback
../../.venv/bin/python run.py --persist       # simpan skema p03 permanen untuk render ERD
../../.venv/bin/python 03-spreadsheet/build_workbook.py
../../.venv/bin/python ../../shared/quality-checks/workbook.py 03-spreadsheet/Trade-Promo-Simulasi.xlsx
bash 04-erd/export.sh                         # butuh draw.io CLI + xvfb-run + skema p03
```
