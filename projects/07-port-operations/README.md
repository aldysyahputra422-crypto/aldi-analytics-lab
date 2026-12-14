# Project 07 — Analitik Operasi & Kapasitas Pelabuhan (UNCTADstat 2018–2023)

**Keputusan bisnis:** *Bagaimana kunjungan dan waktu di pelabuhan berubah menurut jenis kapal? Risiko: kapasitas penanganan kapal.*  
**Kelas data:** **Observasi** — UNCTADstat *Port calls and time in port* (`US.PortCalls_S` + `US.PortCallsArrivals_S`, lisensi CC BY 3.0 IGO, 2018-S1 s.d. 2023-S2).

## Ringkasan Temuan Terverifikasi (PostgreSQL `p07`)
- **Volume Indonesia:** **1.070.979** kunjungan kapal (`All ships`) selama 12 semester, tumbuh **+38,5%** dari **73.549** (2018-S1) menjadi **101.886** (2023-S2).
- **Posisi benchmark 2023-S2:** Median waktu di pelabuhan Indonesia **1,27 hari (30,38 jam)** berada di peringkat **ke-5 terlama dari 22 negara** (**1,28×** dunia 0,99 hari; **1,75×** Singapura 0,73 hari).
- **Titik tekanan utama:**
  - `Liquid bulk carriers`: kunjungan naik **+88,7%** (7.124 → **13.444**), median **1,34 hari (32,05 jam)** — **#2 terlama dari 22 negara** (**2,13×** Singapura).
  - `Dry bulk carriers`: **6.339** kunjungan (+29,3%), median **2,58 hari (62,00 jam)** — **terlama di Indonesia** (**2,58×** Singapura).
  - `Container ships`: **8.419** kunjungan (+27,4%), median membaik ke **0,96 hari (22,98 jam)**, tetapi masih **1,34×** dunia meski ukuran rata-rata kapal Indonesia (**1.278 TEU**) jauh di bawah Singapura (**5.382 TEU**).

## Reproduksi dari Nol
```bash
# 1. Unduh arsip UNCTADstat, verifikasi SHA-256, bersihkan, muat PostgreSQL 14 (schema p07), validasi, dan ekspor CSV
.venv/bin/python projects/07-port-operations/run.py

# 2. Bangun ulang workbook 10 tab & jalankan audit struktur
.venv/bin/python projects/07-port-operations/03-spreadsheet/build_workbook.py
.venv/bin/python shared/quality-checks/workbook.py projects/07-port-operations/03-spreadsheet/UNCTAD-PortCalls-2018-2023.xlsx

# 3. Bangun ulang ERD 4 halaman dari metadata PostgreSQL & ekspor PNG/SVG
bash projects/07-port-operations/04-erd/export.sh
```

## Struktur Direktori
- `01-research/CONTRACT.md` — kontrak keputusan bisnis, KPI, dan gerbang penerimaan
- `02-data/` — CSV bersih, `cleaning_log.csv`, `profile.json`, dan tabel referensi `reference/` (`raw/` diabaikan `.gitignore`)
- `03-spreadsheet/` — `build_workbook.py` + `UNCTAD-PortCalls-2018-2023.xlsx` (10 tab, 43 *named ranges*, 15 kontrol QA = `OK`)
- `04-erd/` — `build.py`, `export.sh`, `model.drawio` (4 halaman: Logical, Physical, Star, Lineage) + ekspor PNG/SVG
- `05-sql/` — `schema`, `create_tables`, `constraints`, `transformations`, `star_schema`, `reporting_mart`, `analytical_queries`, `validation_queries` (round-trip `EXCEPT ALL` + 8 uji negatif constraint)
- `06-analytics/` — `reporting_mart.csv`, `analysis/*.csv`, `model/*.csv`
- `07-looker-studio/LOOKER_SPEC.md` — spesifikasi dashboard 1 halaman `1600×1000` + 3 skenario rekonsiliasi
- `08-insights/` — `ringkasan.html` + `07-Ringkasan.pdf` (ringkasan eksekutif 1 halaman A4)
- `docs/` — dokumentasi lengkap (`BUSINESS_PROBLEM`, `DATA_SOURCES`, `DATA_DICTIONARY`, `DATA_QUALITY_REPORT`, `NORMALIZATION_NOTES`, `KPI_CATALOG`, `BUSINESS_INSIGHTS`, `LIMITATIONS`, `publication`)
- `video/script.json` — naskah demo 17 segmen (~110 detik, VO Inggris + subtitel Indonesia)
