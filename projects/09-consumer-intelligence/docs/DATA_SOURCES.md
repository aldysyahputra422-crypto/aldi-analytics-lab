# Sumber data

|Atribut|Nilai|
|---|---|
|Penerbit|Consumer Financial Protection Bureau (CFPB), Amerika Serikat|
|Dataset|[Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)|
|Lisensi|CC0 (domain publik) menurut metadata API|
|Kamus resmi|[Field reference](https://cfpb.github.io/api/ccdb/fields.html)|
|Ekstrak|CSV dari API CFPB, diambil 14 Desember 2026. URL, hash SHA-256 dan ukuran tercatat di [D09-01](../../../research/DATASET_FEASIBILITY.json).|
|Cakupan waktu|`Date received` 1 Januari–31 Desember 2024 (UTC)|
|Cakupan produk|`Money transfer, virtual currency, or money service` dan `Prepaid card`|
|Volume|23.074 baris, 23.074 Complaint ID unik, 15 kolom|

**Bukan:** data Indonesia, FMCG, ritel, media sosial X, survei pelanggan, atau seluruh transaksi. CFPB hanya menerbitkan aduan yang memenuhi kriteria publikasinya, sehingga data ini bukan sampel acak.

## Lapisan data

|Lapisan|Berkas|Isi|
|---|---|---|
|Raw privat|`02-data/raw/cfpb.csv` (diabaikan Git)|Ekstrak asli, diverifikasi dengan hash sebelum diproses.|
|Raw publik|[complaints_raw_public.csv](../02-data/complaints_raw_public.csv)|Nama kolom dan nilai asli CFPB, tanpa ZIP code. Tidak diubah.|
|Clean|[complaints_clean.csv](../02-data/complaints_clean.csv)|Nama kolom snake_case, `None` menjadi NULL, tanggal ISO. Lihat [laporan kualitas](DATA_QUALITY_REPORT.md).|
|Model|[06-analytics/model/](../06-analytics/model/)|Ekspor 12 tabel 3NF dari PostgreSQL.|
|Mart|[reporting_mart.csv](../06-analytics/reporting_mart.csv)|Satu baris per aduan dari star schema. Sumber tab `02_CLEAN_DATA` dan Looker Studio.|
|Agregat|[06-analytics/analysis/](../06-analytics/analysis/)|Hasil kueri analitik untuk laporan.|
|Referensi|[reference/state.csv](../02-data/reference/state.csv)|57 kode USPS negara bagian, DC, teritori dan pos militer, dengan wilayah sensus US Census Bureau. Domain publik pemerintah federal AS.|

## Tautan publik (diuji tanpa login, 14 Desember 2026)

- [Google Sheet](https://docs.google.com/spreadsheets/d/1KByIHCFh9oWrYOn750Us-OESjcRGbDhw7MJqr0-xzjc/edit), hanya lihat
- [Looker Studio](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81), 4 halaman
- [Folder Drive](https://drive.google.com/drive/folders/19yVC-YR_vprjLM45443-3LZ1ZitARGTW): workbook, diagram, ringkasan PDF dan video
