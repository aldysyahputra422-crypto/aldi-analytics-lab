# Sumber Data

## Identitas dataset
- **Nama**: Online Retail (UCI Machine Learning Repository, dataset id 352)
- **Tautan halaman**: `https://archive.ics.uci.edu/dataset/352/online+retail`
- **Tautan arsip mentah**: `https://archive.ics.uci.edu/static/public/352/online+retail.zip`
- **Pencipta / Atribusi**: Chen, Daqing (2015). *Online Retail*. UCI Machine Learning Repository. `https://doi.org/10.24432/C5BW33`
- **Lisensi**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Kelas data**: **Observasi** (transaksi nyata historis ritel online berbasis Inggris, bukan simulasi)

## Integritas & verifikasi hash (SHA-256)
Skrip `run.py --acquire` mengunduh arsip resmi UCI, mengekstrak `Online Retail.xlsx` ke `02-data/raw/` (diabaikan oleh `.gitignore`), dan memverifikasi kedua hash berikut sebelum pemrosesan:
- `online_retail.zip`: `f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b`
- `Online Retail.xlsx`: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`

## Cakupan & grain
- **Rentang waktu mentah**: `2010-12-01 08:26` s.d. `2011-12-09 12:50` (Desember 2011 parsial 9 hari).
- **Baris mentah**: 541.909 baris item × 8 kolom (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`).
- **Baris bersih (PostgreSQL 3NF & `02-data/transactions_clean.csv`)**: 397.884 baris item positif dari 18.532 invoice, 4.338 pelanggan teridentifikasi, 3.665 kode produk, 37 negara.
- **Lingkup workbook (`03-spreadsheet/Online-Retail-2010-2011.xlsx`)**:
  - `01_RAW_DATA`: 25.900 invoice mentah publik (`02-data/invoices_raw_public.csv`, grain invoice agar setiap status pengecualian terlihat tanpa melebihi batas sel Sheets).
  - `02_CLEAN_DATA`: 18.532 invoice positif bersih (`02_CLEAN_DATA!A1:W18533`), sumber Looker Studio; total workbook 1.236.236 sel (di bawah batas 2 juta sel) dan 4,75 MB (di bawah batas 25 MB).
  - Data baris item penuh (397.884 baris) tetap dimuat lengkap di PostgreSQL 14 schema `p10` (`p10.invoice_line`).
