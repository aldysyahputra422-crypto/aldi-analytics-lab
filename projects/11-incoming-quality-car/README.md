# 11 · Part X: masalah mutu terlihat di hari pertama, keputusan menggantung 42 hari

Studi kasus incoming quality dari seorang Head of Operational Excellence, dibagikan dengan izin publikasi. Kasus nyata yang dianonimkan (Part X, Supplier A), bukan data terbuka atau simulasi.

**Temuan utama:** recheck 100% atas 6.484 pcs menemukan 15,76% NG (oleng >0,5) dan 22,75% lagi tepat di batas 0,4–0,5, padahal kedua lot lolos inspeksi sampling. Hari pertama recheck sudah 30,77% NG, tetapi CAR baru terbit 9 hari kemudian, dan 42 hari setelah CAR belum ada keputusan Return / Scrap / Close PO. [Temuan dan rekomendasi](docs/BUSINESS_INSIGHTS.md)

[Video demo](https://drive.google.com/file/d/1slYWDympCGXTHRjELL0TcJho-kncQXA5/view) · [Dashboard Looker](https://lookerstudio.google.com/reporting/a653f6e6-2ff6-422d-8797-045038069f2e) · [Google Sheet](https://docs.google.com/spreadsheets/d/1_TJ6VDxQLvLbSV0njTazCQN7HGpWNeZw5mmtnfcECY4/edit) · [Folder Drive](https://drive.google.com/drive/folders/1KuzLgo8Lutd3Ch7To5dH6tFm9Mgc4r_H) · [Ringkasan PDF](08-insights/11-Ringkasan.pdf) · [Workbook](03-spreadsheet/IQC-PartX-2026.xlsx) · [Diagram draw.io](04-erd/model.drawio)

![As-is: BPM vs kasus](04-erd/as-is.png)

## Alur

|Tahap|Artefak|
|---|---|
|Masalah|[BUSINESS_PROBLEM.md](docs/BUSINESS_PROBLEM.md)|
|Sumber|[DATA_SOURCES.md](docs/DATA_SOURCES.md) · [pindaian](01-research/source/)|
|Transkripsi|[recheck_raw_transcribed.csv](02-data/recheck_raw_transcribed.csv) · [case_events.csv](02-data/case_events.csv)|
|Pembersihan|[DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md) · [log](02-data/cleaning_log.csv) · [profil](02-data/profile.csv)|
|Kamus|[DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)|
|Normalisasi|[NORMALIZATION_NOTES.md](docs/NORMALIZATION_NOTES.md) · [ERD 3NF](04-erd/erd-3nf.png) · [lineage](04-erd/lineage.png)|
|PostgreSQL|[05-sql/](05-sql/): 8 tabel 3NF, constraint, star schema, mart, kueri lead time dan kepatuhan BPM, validasi dan 10 uji negatif|
|Workbook|[IQC-PartX-2026.xlsx](03-spreadsheet/IQC-PartX-2026.xlsx), 11 tab: `00_README`, `01_RAW_DATA`, `02_CLEAN_DATA`, `03_CLEANING_LOG`, `04_1NF`, `05_2NF`, `06_3NF`, `07_TIMELINE_BPM`, `08_ANALYSIS`, `09_QA_DICTIONARY`, `10_RCA_ACTION`|
|Proses|[as-is](04-erd/as-is.png) · [to-be](04-erd/to-be.png) · [fishbone](04-erd/fishbone.png)|
|KPI|[KPI_CATALOG.md](docs/KPI_CATALOG.md)|
|Dashboard|[LOOKER_SPEC.md](07-looker-studio/LOOKER_SPEC.md): halaman OBSERVASI dari data kasus, halaman SIMULASI dari [simulate_tracker.py](06-analytics/simulate_tracker.py) → [sim_iqc_tracker.csv](02-data/sim_iqc_tracker.csv)|
|Temuan dan aksi|[BUSINESS_INSIGHTS.md](docs/BUSINESS_INSIGHTS.md) · [rca_action.json](06-analytics/rca_action.json)|
|Acuan standar|[STANDARDS_REFERENCE.md](docs/STANDARDS_REFERENCE.md)|
|Batas|[LIMITATIONS.md](docs/LIMITATIONS.md)|
|Video|[script.json](video/script.json) · [subtitle.id.srt](video/subtitle.id.srt)|
|Publikasi|[publication.md](docs/publication.md)|

## Reproduksi

Python 3.10, PostgreSQL 14 lokal lewat socket Linux, database uji milik sendiri.

```sh
../../.venv/bin/python run.py            # bersihkan, muat ke skema uji, validasi, ekspor, rollback
../../.venv/bin/python run.py --persist  # opsional: skema p11 permanen
../../.venv/bin/python 03-spreadsheet/build_workbook.py
../../.venv/bin/python ../../shared/quality-checks/workbook.py 03-spreadsheet/IQC-PartX-2026.xlsx
DRAWIO=/path/to/drawio bash 04-erd/export.sh
../../.venv/bin/python 08-insights/build_summary.py   # butuh google-chrome
```

Validasi gagal menghentikan proses: jumlah kolom harus sama dengan baris Total Lampiran 1, nama hari harus cocok dengan tanggal, dan staging harus sama dengan mart.
