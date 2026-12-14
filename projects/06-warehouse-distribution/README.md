# Project 06 — Warehouse & Distribution: Penataan Ulang Gelombang Picking

**Keputusan bisnis:** Gelombang picking mana yang perlu ditata ulang karena mengunjungi terlalu banyak lokasi rak?  
**Kelas data:** Observasi — Mendeley Data Picking Dataset v1 (`pf2w725pw3`, CC BY 4.0)  
**Lingkup:** 1 September – 19 Oktober 2023 · **36.465 unit** · **1.568 gelombang** · **18.865 pasangan wave-lokasi** (grain: 1 baris = 1 unit diambil)

## Ringkasan Temuan
- **386 gelombang (24,62%)** mengunjungi **≥18 lokasi unik** dan menyerap **40,82% kunjungan wave-lokasi** (7.700 dari 18.865) dengan intensitas hanya **1,13–1,30 unit/lokasi**.
- Porsi gelombang ≥18 lokasi melonjak dari **20,71%** di September menjadi **29,47%** di Oktober (mencapai **35,00%** pada minggu 16 Oktober), dengan 9 gelombang ekstrem mengunjungi 24 lokasi untuk 24 unit (intensitas 1,00).
- **1.818 unit (4,99%)** diambil dari 6 lokasi tanpa koordinat di master; **`RC-01`** sendiri menyumbang **1.690 unit (92,96%)** di 266 gelombang.

## Struktur Proyek
```text
projects/06-warehouse-distribution/
├── run.py                          # Pipeline end-to-end: verifikasi hash -> profil -> clean -> PostgreSQL p06 -> ekspor
├── 01-research/CONTRACT.md         # Kontrak keputusan, KPI, dan kriteria penerimaan
├── 02-data/                        # CSV lingkup publik, clean, reference, profile, cleaning_log (raw di-ignore)
├── 03-spreadsheet/
│   ├── build_workbook.py           # Generator workbook openpyxl 10 tab
│   └── Mendeley-Picking-2023.xlsx  # 10 tab, 15 QA control, lulus workbook.py
├── 04-erd/
│   ├── build.py & export.sh        # Generator draw.io dari metadata live PostgreSQL p06
│   ├── model.drawio                # 4 halaman: Logical, Physical, Star, Lineage
│   └── {logical,physical,star,lineage}.{png,svg}
├── 05-sql/                         # schema, create_tables, constraints, transformations, star_schema, reporting_mart, analytical_queries, validation_queries
├── 06-analytics/                   # reporting_mart.csv, model/*.csv, analysis/*.csv
├── 07-looker-studio/LOOKER_SPEC.md # Spesifikasi 1 halaman + 3 skenario rekonsiliasi
├── 08-insights/                    # ringkasan.html & 06-Ringkasan.pdf (1 halaman A4)
├── docs/                           # BUSINESS_PROBLEM, DATA_SOURCES, DATA_DICTIONARY, DATA_QUALITY_REPORT, NORMALIZATION_NOTES, KPI_CATALOG, BUSINESS_INSIGHTS, LIMITATIONS, publication
└── video/script.json               # Naskah video 18 segmen (EN VO + ID subtitle)
```

## Cara Menjalankan Ulang dari Nol
```bash
# 1. Pipeline data + PostgreSQL 14 (schema p06) + validasi + ekspor analytics
.venv/bin/python projects/06-warehouse-distribution/run.py --persist

# 2. Bangun workbook 10 tab & jalankan quality check
.venv/bin/python projects/06-warehouse-distribution/03-spreadsheet/build_workbook.py
.venv/bin/python shared/quality-checks/workbook.py projects/06-warehouse-distribution/03-spreadsheet/Mendeley-Picking-2023.xlsx

# 3. Bangun & ekspor ERD draw.io 4 halaman (PNG & SVG)
bash projects/06-warehouse-distribution/04-erd/export.sh
```
