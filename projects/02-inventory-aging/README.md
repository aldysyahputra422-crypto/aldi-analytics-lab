# Project 02 · Prioritas Pengeluaran Lot FEFO & Aging Stok (SIMULASI)

**Keputusan bisnis:** lot mana yang harus diprioritaskan keluar pada tanggal potret untuk menekan risiko kedaluwarsa dan penghapusan stok?

**Kelas data:** **SIMULASI deterministik** (`seed = 202602`, 40 SKU, 160 lot, 12 potret mingguan `2026-04-14`–`2026-06-30`, 1.409 baris). Bukan data perusahaan atau rumah sakit nyata. Sumber publik RSUD Surabaya (`D02-01`) ditolak karena lisensi tidak jelas dan tanpa saldo lot.

## Ringkasan KPI (potret `2026-06-30`)

| Metrik | Nilai |
|---|---:|
| Total nilai stok (126 lot aktif / 160 lot) | Rp173.257.000 (6.586 unit) |
| Nilai berisiko (0–30 hari) | Rp9.527.000 (5,50%; 7 lot aktif) |
| Nilai kedaluwarsa (`<0` hari, dipisahkan) | Rp28.944.500 (16,71%; 19 lot aktif) |
| Rata-rata umur stok aktif | 64,5 hari |
| Konsentrasi Zona Chiller | 89,29% nilai berisiko · 99,12% nilai kedaluwarsa |
| Sensitivitas tanpa Zona Chiller | Berisiko turun ke 1,09% · Kedaluwarsa turun ke 0,27% |

## Menjalankan ulang dari nol

```bash
cd projects/02-inventory-aging
../../.venv/bin/python run.py --regenerate --persist
../../.venv/bin/python 03-spreadsheet/build_workbook.py
../../.venv/bin/python ../../shared/quality-checks/workbook.py 03-spreadsheet/Inventory-Aging-FEFO-Sim.xlsx
bash 04-erd/export.sh
```

## Struktur artefak

- `run.py` — generator deterministik, verifikasi SHA-256, profil, pembersihan, muat PostgreSQL 14 (`p02`), validasi, ekspor CSV.
- `02-data/` — `inventory_raw_sim.csv`, `inventory_clean_sim.csv`, `raw_sha256.txt`, `profile.csv`, `cleaning_log.csv`, referensi zona & pemasok.
- `03-spreadsheet/` — `build_workbook.py` + `Inventory-Aging-FEFO-Sim.xlsx` (10 tab, 47 named ranges, lolos `shared/quality-checks/workbook.py`).
- `04-erd/` — `build.py`, `model.drawio` (4 halaman: Logical, Physical, Star, Lineage) + ekspor PNG/SVG.
- `05-sql/` — 8 skrip SQL (`schema`, `create_tables`, `constraints`, `transformations`, `star_schema`, `reporting_mart`, `analytical_queries`, `validation_queries` termasuk uji batas & 9 uji negatif).
- `06-analytics/` — ekspor 8 tabel 3NF, `reporting_mart.csv`, dan 10 CSV hasil analisis.
- `07-looker-studio/LOOKER_SPEC.md` — spesifikasi 1 halaman `1600×1000` + 3 skenario rekonsiliasi.
- `08-insights/` — `ringkasan.html` + `02-Ringkasan.pdf` (1 halaman A4).
- `docs/` — dokumentasi lengkap (masalah, sumber, kamus, kualitas, normalisasi, KPI, temuan, batas, publikasi).
- `video/script.json` — 17 segmen naskah demo (±110 detik).
