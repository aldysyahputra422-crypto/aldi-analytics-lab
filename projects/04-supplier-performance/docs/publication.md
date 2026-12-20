# Manifes Publikasi 04

Status: Google Sheet, berkas Drive, dan video sudah terbit. Status akses per aset ada di tabel paling bawah.

|Aset|Tautan|Akses|
|---|---|---|
|Google Sheet, 10 tab (`ICW-OCDS-2023.xlsx`)|[Google Sheet](https://docs.google.com/spreadsheets/d/1cjJMQst2tphgOzTR35JxUx5gPIVzhaNr7_HvbkcsVnc/edit)|Bisa dibuka tanpa login (diuji 2026-12-20)|
|Looker Studio, 1 halaman (`1600×1000`)|[Looker Studio](https://lookerstudio.google.com/reporting/dfbb9c68-8dcf-4fd1-aa96-945b1a90c4d7)|Belum bisa dibuka tanpa login (diuji 2026-12-20)|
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

## Video demo dan status akses

| Aset | Tautan | Status |
| --- | --- | --- |
| Video demo | [04-Video-demo.mp4](https://drive.google.com/file/d/16_8VQK2aAfPnmTwpbSYMRYTLLAluqk2G/view) | 3 menit 13 detik, 1920×1080, VO bahasa Inggris (TTS gratis), subtitle Indonesia tertanam |
| Subtitle | [04-Subtitle-ID.srt](https://drive.google.com/file/d/18gQZDudFVMj6ajHn5oMKlgTy7pKkeCVt/view) | SRT bahasa Indonesia |
| Folder Drive | [Folder project](https://drive.google.com/drive/folders/1qBEUB3Hb8hqIhIz9NuSNxoLcRB1kd_Oa) | Video dan subtitle terunduh tanpa login, identik dengan hasil render |
| Google Sheet | [Google Sheet](https://docs.google.com/spreadsheets/d/1cjJMQst2tphgOzTR35JxUx5gPIVzhaNr7_HvbkcsVnc/edit) | Bisa dibuka tanpa login (diuji 2026-12-20) |
| Looker Studio | [Looker Studio](https://lookerstudio.google.com/reporting/dfbb9c68-8dcf-4fd1-aa96-945b1a90c4d7) | belum bisa dibuka tanpa login (diuji 2026-12-20); izin lihat perlu diatur pemilik |

Isi jendela Sheets, draw.io, dan Looker di video adalah tangkapan layar asli dari aset di atas.

