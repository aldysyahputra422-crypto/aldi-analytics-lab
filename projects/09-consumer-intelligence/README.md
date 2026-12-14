# 09 · Di mana respons aduan pembayaran paling sering terlambat?

Studi independen atas **23.074 aduan pembayaran di Amerika Serikat tahun 2024** dari CFPB (domain publik). Bukan data Indonesia, FMCG atau X.

**Temuan utama:** lonjakan keterlambatan kartu prabayar di triwulan IV (14,71%, dari 4,82% di Q3) hampir seluruhnya berasal dari satu perusahaan. Incomm Holdings menyumbang 228 dari 239 aduan terlambat; pada Desember semua 86 aduannya terlambat. [Temuan dan rekomendasi](docs/BUSINESS_INSIGHTS.md)

[Looker Studio](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81) · [Google Sheet](https://docs.google.com/spreadsheets/d/1KByIHCFh9oWrYOn750Us-OESjcRGbDhw7MJqr0-xzjc/edit) · [Folder Drive dan video](https://drive.google.com/drive/folders/19yVC-YR_vprjLM45443-3LZ1ZitARGTW) · [Ringkasan PDF](08-insights/09-Ringkasan.pdf)

![Ringkasan eksekutif Looker Studio](07-looker-studio/01-ringkasan.png)

## Alur

|Tahap|Artefak|
|---|---|
|Masalah|[BUSINESS_PROBLEM.md](docs/BUSINESS_PROBLEM.md) · [kontrak](01-research/CONTRACT.md)|
|Sumber|[DATA_SOURCES.md](docs/DATA_SOURCES.md)|
|Pembersihan|[DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md) · [log](02-data/cleaning_log.csv) · [profil](02-data/profile.csv)|
|Kamus|[DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)|
|Normalisasi dan ERD|[NORMALIZATION_NOTES.md](docs/NORMALIZATION_NOTES.md) · [logis](04-erd/logical.png) · [fisik](04-erd/physical.png) · [star](04-erd/star.png) · [lineage](04-erd/lineage.png) · [draw.io](04-erd/model.drawio)|
|PostgreSQL|[05-sql/](05-sql/): skema, 12 tabel 3NF, constraint, star schema, mart, kueri analitik, validasi dan uji negatif|
|Workbook|[CFPB-2024.xlsx](03-spreadsheet/CFPB-2024.xlsx), 10 tab: `00_README`, `01_RAW_DATA`, `02_CLEAN_DATA`, `03_CLEANING_LOG`, `04_1NF`, `05_2NF`, `06_3NF`, `07_FACT_COMPLAINT`, `08_PIVOT_ANALYSIS`, `09_QA_DICTIONARY`|
|Dashboard|[Rekonsiliasi Looker](07-looker-studio/RECONCILIATION.md), 4 halaman|
|KPI|[KPI_CATALOG.md](docs/KPI_CATALOG.md)|
|Temuan|[BUSINESS_INSIGHTS.md](docs/BUSINESS_INSIGHTS.md)|
|Batas|[LIMITATIONS.md](docs/LIMITATIONS.md)|
|Audit versi lama|[AUDIT.md](docs/AUDIT.md)|
|Publikasi|[publication.md](docs/publication.md)|

## Reproduksi

Python 3.10, PostgreSQL 14 lokal lewat socket Linux, database uji milik sendiri. Jangan gunakan database produksi.

```sh
../../.venv/bin/pip install -r ../../requirements.txt
createdb analytics_lab                 # sekali saja
../../.venv/bin/python run.py           # muat CSV bersih, bangun model, validasi, ekspor, rollback
../../.venv/bin/python run.py --persist # opsional: buat skema p09 permanen (gagal bila sudah ada)
../../.venv/bin/python run.py --acquire # opsional: unduh ulang ekstrak CFPB, cek hash, bersihkan ulang
../../.venv/bin/python 03-spreadsheet/build_workbook.py
../../.venv/bin/python 03-spreadsheet/verify_sheet.py <ekspor-xlsx-dari-google>
DRAWIO=/path/to/drawio bash 04-erd/export.sh   # butuh Graphviz, draw.io CLI dan skema p09 dari --persist
```

Tanpa `--persist`, DDL dijalankan di skema uji acak dan di-rollback setelah ekspor. Validasi gagal menghentikan proses.
