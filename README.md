# Aldy Analytics Lab

Studi kasus analitik bisnis independen. Data publik dan simulasi dipisahkan. Perusahaan dalam sumber riset bukan klien proyek.

## Pilot · Pengaduan pembayaran

**Produk dengan aduan terbanyak ternyata bukan produk dengan respons terlambat terbanyak.** Dari 23.074 aduan pembayaran AS tahun 2024 (CFPB), kartu prabayar mewakili 27,4% aduan tetapi 53,1% keterlambatan. Lonjakan triwulan IV hampir seluruhnya dari satu perusahaan.

[Baca rekomendasi](projects/09-consumer-intelligence/docs/BUSINESS_INSIGHTS.md) · [Looker Studio](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81) · [Google Sheet](https://docs.google.com/spreadsheets/d/1KByIHCFh9oWrYOn750Us-OESjcRGbDhw7MJqr0-xzjc/edit) · [Uji ulang analisis](projects/09-consumer-intelligence/) · [Workbook XLSX](projects/09-consumer-intelligence/03-spreadsheet/CFPB-2024.xlsx) · [Model data](projects/09-consumer-intelligence/04-erd/logical.png)

## Dari riset ke studi kasus

- [Lowongan](research/JOB_REQUIREMENTS_MATRIX.xlsx): 27 deskripsi yang dibaca penuh dan 6 pembacaan parsial di tab terpisah.
- [Matriks prioritas](research/INDUSTRY_PAIN_POINT_MATRIX.xlsx) dan [catatan sumber](research/RESEARCH_SOURCES.md): sinyal industri dan keterbatasan masing-masing.
- [Keputusan untuk sepuluh topik](research/PROJECT_SELECTION_DECISION.md) dan [kelayakan sumber](research/DATASET_FEASIBILITY.json): cakupan yang bisa dibuktikan.
- [Status penerimaan](orchestration/QA_MASTER_REPORT.md): membedakan spesifikasi dari implementasi dan tautan terverifikasi.

## Pemeriksaan lokal

Python 3.10, PostgreSQL 14. Jalankan dari root di Linux.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s shared/quality-checks
.venv/bin/python shared/quality-checks/workbook.py research/*.xlsx projects/09*/03-spreadsheet/*.xlsx
```

Petunjuk SQL dan cara mengulang pengolahan tersedia di halaman pilot.
