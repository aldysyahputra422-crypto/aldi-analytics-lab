# 05 · Efisiensi & Kendali Mutu Manufaktur (UCI SECOM)

**Keputusan bisnis:** Kapan proporsi uji gagal meningkat dengan basis sampel yang memadai (`n >= 30`), sehingga tim quality control perlu memicu pemeriksaan ulang proses?

**Kelas data:** Observasi — [UCI SECOM (id 179)](https://archive.ics.uci.edu/dataset/179/secom), lisensi CC BY 4.0, 1.567 hasil uji (`2008-07-19` s.d. `2008-10-17`, 86 hari aktif, 14 minggu ISO). Bukan data reject pabrik Indonesia dan bukan OEE.

## Temuan utama

- **Total observasi:** 1.567 uji — **104 gagal (6,64%)**, **1.463 lolos (93,36%)**; 11 dari 14 minggu merupakan minggu penuh dengan basis `n >= 30`.
- **Lonjakan I (W31–W34):** menyumbang **53 dari 104 kegagalan (50,96%)** hanya dari 26,48% volume uji (tingkat gagal fase **12,77%**). Puncak valid terjadi di **2008-W31 sebesar 20,83%** (10/48), menembus batas kendali 3-sigma p-chart keseluruhan (**17,42%**).
- **Basis kecil tidak memicu alarm:** `2008-W29` mencatat 23,08% tetapi hanya dari 13 uji (parsial 2 hari) dan `2008-W30` hanya 21 uji; keduanya ditandai `low_base_flag = 1`.
- **Lonjakan II (W40):** setelah 5 minggu stabil di **3,07%** (`W35–W39`, 22/717), `2008-W40` naik **2,9×** menjadi **8,88%** (15/169), melewati batas 3-sigma baseline stabil (**7,05%**).
- **Shift vs hari:** jendela shift 8 jam nyaris datar (`6,26%`–`6,94%`); hari **Minggu** tertinggi (**10,55%**, 21/199) vs **Selasa** terendah (**4,35%**, 11/253).

## Artefak utama

| Lapisan | Berkas | Ringkasan |
|---|---|---|
| Pipeline | [run.py](run.py) | Unduh UCI SECOM, cek SHA-256, profil, bersihkan, muat PostgreSQL 14 (`p05`), validasi, ekspor CSV. |
| Data | [02-data/](02-data/) | `secom_labels_raw_public.csv`, `secom_clean.csv`, `profile.csv`, `cleaning_log.csv`. |
| Workbook | [SECOM-2008.xlsx](03-spreadsheet/SECOM-2008.xlsx) · [build_workbook.py](03-spreadsheet/build_workbook.py) | 10 tab persis (`00_README` s.d. `09_QA_DICTIONARY`), 32 named ranges, 12 kontrol QA, lulus `workbook.py`. |
| ERD | [model.drawio](04-erd/model.drawio) · [build.py](04-erd/build.py) | 4 halaman: [logical](04-erd/logical.png), [physical](04-erd/physical.png), [star](04-erd/star.png), [lineage](04-erd/lineage.png). |
| SQL | [05-sql/](05-sql/) | 5 tabel 3NF, star schema (3 dim + 1 fact), `reporting_mart`, 10 kueri analitik, 10 uji negatif constraint. |
| Looker | [LOOKER_SPEC.md](07-looker-studio/LOOKER_SPEC.md) | 1 halaman 1600×1000 dari `02_CLEAN_DATA!A1:Q1568`, rumus persis, 3 skenario rekonsiliasi. |
| Ringkasan PDF | [05-Ringkasan.pdf](08-insights/05-Ringkasan.pdf) | 1 halaman A4 ([ringkasan.html](08-insights/ringkasan.html)). |
| Dokumentasi | [docs/](docs/) | Masalah bisnis, sumber & hash, kamus data, kualitas data, normalisasi, KPI, temuan, batasan, publikasi. |
| Video | [video/script.json](video/script.json) | 17 segmen VO Inggris + subtitel Indonesia (±110 detik). |

## Reproduksi dari nol

```bash
python projects/05-manufacturing-efficiency/run.py --acquire --persist
python projects/05-manufacturing-efficiency/03-spreadsheet/build_workbook.py
python shared/quality-checks/workbook.py projects/05-manufacturing-efficiency/03-spreadsheet/SECOM-2008.xlsx
python projects/05-manufacturing-efficiency/04-erd/build.py
bash projects/05-manufacturing-efficiency/04-erd/export.sh
```
