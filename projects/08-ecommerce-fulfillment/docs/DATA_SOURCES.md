# Sumber Data · Project 08

## 1. Sumber utama (Observasi)

|Atribut|Detail|
|---|---|
|Nama dataset|Brazilian E-Commerce Public Dataset by Olist (v2)|
|Penerbit|Olist (melalui Kaggle)|
|URL|https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce|
|Kelas data|**Observasi** (transaksi nyata yang dianonimkan oleh Olist)|
|Lisensi|**CC BY-NC-SA 4.0** (Atribusi, Nonkomersial, BerbagiSerupa)|
|Cara perolehan|Unduh terautentikasi via Kaggle API (`run.py --acquire`) menggunakan `KAGGLE_API_TOKEN`|
|Tanggal ambil|14 Desember 2026|
|Kebijakan Git|Berkas mentah (`02-data/raw/*.csv`, `*.zip`) dikecualikan lewat `.gitignore` karena pembatasan distribusi ulang nonkomersial dan ukuran berkas; dapat direproduksi ulang dari nol via `run.py --acquire`|

### Verifikasi hash SHA-256

|Berkas|SHA-256|
|---|---|
|`olist.zip`|`967e41e04fc306fe604e2a693f488995a8b41e5047418f8a5c8e4abd6deca784`|
|`olist_orders_dataset.csv`|`8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf`|
|`olist_customers_dataset.csv`|`983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2`|

Setiap kali `run.py` dijalankan, hash SHA-256 diverifikasi otomatis terhadap konstanta di `run.py` sebelum pembersihan dan pemuatan PostgreSQL.

## 2. Tabel referensi

|Berkas|Sumber|Cakupan|
|---|---|---|
|`02-data/reference/brazil_state.csv`|Kode UF dan makro-wilayah resmi IBGE (Instituto Brasileiro de Geografia e Estatística)|27 negara bagian Brasil (`state_code`, `state_name`, `ibge_region`)|

## 3. Atribusi

Olist & André Sionek, *Brazilian E-Commerce Public Dataset by Olist*, Kaggle, dilisensikan di bawah Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0). Penggunaan dalam proyek ini bersifat portofolio nonkomersial.
