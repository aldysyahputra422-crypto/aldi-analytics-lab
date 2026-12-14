# Project 08 · E-Commerce Fulfillment & Delivery SLA (Olist Brasil 2017)

**Keputusan bisnis:** Periode dan wilayah mana perlu tinjauan kiriman terlambat?  
**Kelas data:** Observasi (Olist Brazilian E-Commerce Public Dataset v2, Kaggle, CC BY-NC-SA 4.0).  
**Lingkup:** Tahun kalender penuh 2017 · **45.101 pesanan** · **27 negara bagian Brasil** · grain 1 baris = 1 pesanan.

## Temuan utama (terverifikasi PostgreSQL `p08.reporting_mart`)

- **Ketepatan estimasi 2017:** **94,35%** tepat waktu (40.973 dari 43.426 pesanan `delivered` bertanggal); **2.453 terlambat (5,65%)**; lead time rata-rata **12,98 hari** (median 11,0); pembatalan **0,59%** (265 pesanan).
- **Lonjakan puncak Q4:** Keterlambatan stabil di **3,37–3,92%** pada Q1–Q3, lalu melonjak ke **8,69%** di Q4 (puncak November **12,40%**, Desember **7,46%**). Dua bulan **Nov–Des** menyumbang **53,61% (1.315/2.453)** keterlambatan setahun.
- **Konsentrasi Rio de Janeiro (RJ):** RJ melonjak dari **4,32%** (Jan–Okt) ke **25,99%** di November dan **23,99%** di Desember (Nov–Des: **25,14% · 442/1.758**). Tanpa RJ, Desember nasional turun dari 7,46% ke **4,87%**.
- **Keterlambatan struktural Nordeste:** Tertinggi di antara 5 makro-wilayah IBGE sebesar **10,95%** (476/4.346, lead time **20,45 hari**), dipimpin AL (20,71%), MA (15,26%), SE (14,52%), PB (12,15%), dan BA (10,02%).

## Struktur artefak

- `run.py` — Pipeline ujung-ke-ujung (unduh Kaggle API → cek SHA-256 → profil → bersihkan → muat PostgreSQL `p08` → validasi → ekspor CSV).
- `02-data/` — `orders_clean.csv`, `cleaning_log.csv`, `profile.csv`, `reference/brazil_state.csv` (`raw/` di `.gitignore`).
- `03-spreadsheet/` — `build_workbook.py` & `Olist-2017.xlsx` (10 tab, 1,85 juta sel, 13,70 MB, lulus `shared/quality-checks/workbook.py`).
- `04-erd/` — `build.py`, `export.sh`, `model.drawio` (4 halaman: Logical ERD, Physical ERD, Star schema, Data lineage) + PNG/SVG.
- `05-sql/` — `schema.sql`, `create_tables.sql`, `constraints.sql`, `transformations.sql`, `star_schema.sql`, `reporting_mart.sql`, `analytical_queries.sql`, `validation_queries.sql` (+ 8 uji constraint negatif).
- `06-analytics/` — Ekspor CSV model (`model/`) dan hasil kueri analisis (`analysis/`).
- `07-looker-studio/LOOKER_SPEC.md` — Spesifikasi dasbor 1 halaman (`1600×1000`) + tabel rekonsiliasi default & 3 skenario filter.
- `08-insights/` — `ringkasan.html` & `08-Ringkasan.pdf` (1 halaman A4).
- `docs/` — Dokumentasi bisnis, sumber, kamus data, kualitas data, normalisasi, KPI, temuan, batas, dan publikasi.
- `video/script.json` — Naskah demo video 17 segmen (English VO + subtitle Bahasa Indonesia).

## Reproduksi dari nol

```bash
KAGGLE_API_TOKEN=<token> .venv/bin/python projects/08-ecommerce-fulfillment/run.py --acquire --persist
.venv/bin/python projects/08-ecommerce-fulfillment/03-spreadsheet/build_workbook.py
.venv/bin/python shared/quality-checks/workbook.py projects/08-ecommerce-fulfillment/03-spreadsheet/Olist-2017.xlsx
bash projects/08-ecommerce-fulfillment/04-erd/export.sh
```
