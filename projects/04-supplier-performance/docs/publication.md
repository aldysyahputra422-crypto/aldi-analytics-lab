# Manifes Publikasi 04

**Status:** artefak lokal siap terbit; penerbitan ke Google Sheets, Google Drive, dan Looker Studio dilakukan oleh sesi induk.

|Aset|Tautan|Akses|
|---|---|---|
|Google Sheet, 10 tab (`ICW-OCDS-2023.xlsx`)|`SHEET_URL`|Siapa saja dengan link · hanya lihat|
|Looker Studio, 1 halaman (`1600×1000`)|`LOOKER_URL`|Publik · lihat saja|
|Folder Drive|`DRIVE_URL`|Siapa saja dengan link · pelihat|

## Daftar berkas siap unggah
|Berkas lokal|Isi|
|---|---|
|`03-spreadsheet/ICW-OCDS-2023.xlsx`|Workbook 10 tab (`02_CLEAN_DATA!A1:V19595`, 46 named ranges, QA OK, 6,46 MB)|
|`08-insights/04-Ringkasan.pdf`|Ringkasan eksekutif satu halaman A4 (sumber: `08-insights/ringkasan.html`)|
|`04-erd/logical.png`, `physical.png`, `star.png`, `lineage.png`|Empat diagram ERD hitam-putih hasil ekspor draw.io|
|`04-erd/model.drawio`|Model ERD 4 halaman yang dapat diedit di draw.io|
|`video/script.json`|Naskah 17 segmen untuk perekaman video demo (video tidak disimpan di Git)|

**Jangan unggah:** arsip mentah `02-data/raw/2023.csv.tar.gz`, hasil ekstraksi mentah dengan nama badan usaha asli, atau berkas sementara.

**Sebelum menerbitkan atau memperbarui:** jalankan `python run.py --persist`, bangun ulang workbook dengan `03-spreadsheet/build_workbook.py`, luluskan `shared/quality-checks/workbook.py`, lalu rekonsiliasikan angka Looker Studio terhadap 3 skenario di [07-looker-studio/LOOKER_SPEC.md](../07-looker-studio/LOOKER_SPEC.md).
