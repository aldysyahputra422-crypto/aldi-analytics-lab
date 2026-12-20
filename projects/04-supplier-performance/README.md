# 04 · Pada pembeli mana konsentrasi nilai penetapan pengadaan perlu ditinjau?

Studi observasi atas **19.594 penetapan pengadaan barang dan jasa Indonesia tahun 2023** (senilai **Rp71,60 triliun**) dari Indonesia Corruption Watch (ICW) / Open Contracting Partnership (Publication 101, ODbL 1.0). Nama pemasok dianonimkan secara deterministik (`SUP-00001`..`SUP-06654`).

**Temuan utama:** konsentrasi agregat nasional rendah (HHI **91,4**; Top-5 **16,91%**), namun di antara 42 pembeli material (`≥20` penetapan, `≥Rp100 miliar`) terdapat **7 pembeli ber-HHI tinggi (`≥2.500`)** senilai Rp2,44 triliun. Uji sensitivitas tanpa 1 paket terbesar memisahkan dua pola: 4 pembeli (Surabaya, Makassar, Bali, Setneg) turun di bawah 1.500 karena didorong satu paket raksasa, sedangkan **3 pembeli tetap ber-HHI tinggi secara struktural** — BUN Kementerian Keuangan (3.967,1), Pemprov Sumatera Utara (3.241,6), dan Pemprov Kalimantan Selatan (3.053,7). [Temuan dan rekomendasi](docs/BUSINESS_INSIGHTS.md)

[Looker Studio (spesifikasi)](07-looker-studio/LOOKER_SPEC.md) · [Workbook 10 tab](03-spreadsheet/ICW-OCDS-2023.xlsx) · [Ringkasan PDF](08-insights/04-Ringkasan.pdf) · [Manifes publikasi](docs/publication.md)

## Alur

|Tahap|Artefak|
|---|---|
|Masalah|[BUSINESS_PROBLEM.md](docs/BUSINESS_PROBLEM.md) · [kontrak](01-research/CONTRACT.md)|
|Sumber|[DATA_SOURCES.md](docs/DATA_SOURCES.md)|
|Pembersihan|[DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md) · [log](02-data/cleaning_log.csv) · [profil](02-data/profile.csv)|
|Kamus|[DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)|
|Normalisasi dan ERD|[NORMALIZATION_NOTES.md](docs/NORMALIZATION_NOTES.md) · [logis](04-erd/logical.png) · [fisik](04-erd/physical.png) · [star](04-erd/star.png) · [lineage](04-erd/lineage.png) · [draw.io](04-erd/model.drawio)|
|PostgreSQL|[05-sql/](05-sql/): skema `p04`, 10 tabel 3NF, constraint, star schema, mart, kueri analitik, validasi & uji negatif|
|Workbook|[ICW-OCDS-2023.xlsx](03-spreadsheet/ICW-OCDS-2023.xlsx), 10 tab: `00_README`, `01_RAW_DATA`, `02_CLEAN_DATA`, `03_CLEANING_LOG`, `04_1NF`, `05_2NF`, `06_3NF`, `07_FACT_AWARD`, `08_PIVOT_ANALYSIS`, `09_QA_DICTIONARY`|
|Dashboard|[LOOKER_SPEC.md](07-looker-studio/LOOKER_SPEC.md), 1 halaman `1600×1000`, 3 skenario rekonsiliasi|
|KPI|[KPI_CATALOG.md](docs/KPI_CATALOG.md)|
|Temuan|[BUSINESS_INSIGHTS.md](docs/BUSINESS_INSIGHTS.md) · [Ringkasan PDF](08-insights/04-Ringkasan.pdf)|
|Batas|[LIMITATIONS.md](docs/LIMITATIONS.md)|
|Video|[video/script.json](video/script.json) (17 segmen, ±110 detik)|
|Publikasi|[publication.md](docs/publication.md)|

## Reproduksi

Python 3.10+, PostgreSQL 14 lokal lewat socket Linux, database uji `analytics_lab`.

```sh
../../.venv/bin/pip install -r ../../requirements.txt
createdb analytics_lab                       # sekali saja
../../.venv/bin/python run.py                # muat CSV bersih, bangun model, validasi, ekspor, rollback
../../.venv/bin/python run.py --persist      # buat skema p04 permanen (gagal bila sudah ada)
../../.venv/bin/python run.py --acquire      # unduh arsip OCDS 2023, cek SHA-256, ekstrak, bersihkan ulang
../../.venv/bin/python 03-spreadsheet/build_workbook.py
../../.venv/bin/python ../../shared/quality-checks/workbook.py 03-spreadsheet/ICW-OCDS-2023.xlsx
DRAWIO=/usr/bin/drawio bash 04-erd/export.sh # butuh Graphviz, draw.io CLI + xvfb-run, dan skema p04
```

Tanpa `--persist`, DDL dijalankan pada skema uji sementara lalu di-rollback setelah ekspor. Validasi yang gagal menghentikan proses.
