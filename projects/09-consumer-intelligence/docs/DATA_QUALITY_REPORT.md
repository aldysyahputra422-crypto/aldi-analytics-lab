# Laporan kualitas data

Profil lengkap per kolom: [profile.csv](../02-data/profile.csv). Log aturan pembersihan: [cleaning_log.csv](../02-data/cleaning_log.csv). Pemeriksaan profil (bentuk ekstrak, duplikat, sub-isu → isu, spasi di tepi teks) dijalankan sebagai `assert` di [run.py](../run.py) saat pembersihan, yaitu dengan `--acquire` atau bila `complaints_clean.csv` belum ada. Pemeriksaan model berjalan setiap `python run.py` sebagai constraint dan `RAISE EXCEPTION` di [validation_queries.sql](../05-sql/validation_queries.sql). Kegagalan apa pun menghentikan pipeline.

## Pemeriksaan

|Pemeriksaan|Hasil|
|---|---|
|Bentuk ekstrak|23.074 baris × 15 kolom|
|Complaint ID unik dan tidak NULL|23.074 unik|
|Duplikat penuh, dengan atau tanpa ID|0|
|Tahun `Date received`|Semua 2024|
|`Date sent to company` ≥ `Date received`|Semua baris; jeda 0–283 hari, median 0|
|Domain `Timely response?`|Hanya `Yes`, `No`|
|Sub-produk → satu produk; sub-isu → satu isu|Terpenuhi|
|Kode negara bagian ada di referensi|Terpenuhi setelah aturan C2|
|Spasi di tepi teks|0 kasus|

## Aturan pembersihan

|Aturan|Kolom|Baris|Tindakan|
|---|---|---:|---|
|C1|sub_issue|17.371|Teks `None` menjadi NULL, tidak diisi|
|C1|company_public_response|17.780|Sama|
|C1|state|965|Sama|
|C1|tags|19.201|Sama|
|C2|state|5|`UNITED STATES MINOR OUTLYING ISLANDS` menjadi kode `UM`|
|C3|date_received, date_sent_to_company|23.074|Timestamp UTC dipotong ke tanggal|
|C4|semua teks|0|Dicek, tidak ada perubahan|

Tidak ada baris yang dihapus, diduplikasi atau disintesis. Tidak ada imputasi.

## Rekonsiliasi

|Dari → ke|Hasil|
|---|---|
|Staging → 3NF → star → mart → kembali ke staging|Selisih dua arah (`EXCEPT ALL`) kosong|
|Total mart|23.074 aduan, 823 terlambat, 3.103 ganti rugi uang, 4.152 ganti rugi apa pun, 2.354 Older American, 1.957 Servicemember|
|Kardinalitas entitas|2 produk, 12 sub-produk, 21 isu, 19 sub-isu, 436 perusahaan, 57 kode negara bagian/wilayah (50 negara bagian, DC, 4 teritori, 2 pos militer), 4 kanal, 4 respons, 9 pernyataan publik, 2 tag, 4.311 tautan tag|
|Google Sheet `02_CLEAN_DATA` → mart PostgreSQL|23.074 baris, 0 sel berbeda ([verify_sheet.py](../03-spreadsheet/verify_sheet.py) pada ekspor XLSX dari Google)|
|Looker Studio → SQL|Lihat [rekonsiliasi Looker](../07-looker-studio/RECONCILIATION.md)|

## Uji negatif PostgreSQL

Setiap sisipan berikut harus ditolak constraint yang dideklarasikan; bila diterima, validasi gagal.

|Sisipan tidak sah|Ditolak oleh|
|---|---|
|Tanggal kirim sebelum tanggal terima|CHECK `complaint_sent_after_received`|
|Perusahaan yang tidak ada|FK `company`|
|Sub-isu milik isu lain|FK gabungan `(sub_issue_id, issue_id)`|
|Complaint ID ganda|PK `complaint`|
|Tautan tag ganda|PK `complaint_tag`|
|`late_flag = 2`|CHECK `late_flag IN (0, 1)`|
|Ganti rugi uang tanpa ganti rugi apa pun di `fact_complaint`|CHECK `monetary_relief_flag <= any_relief_flag`|
|Nama kanal hanya spasi|CHECK `length(trim(channel_name)) > 0`|
