# Sumber Data & Atribusi — Project 01

## Identitas Sumber

| Properti | Nilai |
| --- | --- |
| Nama dataset | FreshRetailNet-50K |
| Pembuat / Penerbit | Dingdong-Inc |
| Repositori | `https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K` |
| Revisi tetap (pinned) | `c374e85975c82816c495acfa904cc55ab14a47d3` |
| Lisensi | CC BY 4.0 |
| Kelas data | **Observasi** (bukan simulasi, bukan data Indonesia) |
| Tanggal pengambilan | 14 Desember 2026 |

## Verifikasi Integritas (SHA-256)

Diperiksa otomatis oleh `run.py` setiap kali berkas diunduh atau dibaca ulang:

| Berkas | Baris Sumber | Rentang Tanggal | SHA-256 |
| --- | ---: | --- | --- |
| `train.parquet` | 4.500.000 | 2024-03-28 s.d. 2024-06-25 | `6706832db892bbae4969c19d87e07975d2543d2ba7d7d4756360654785de5a3d` |
| `eval.parquet` | 350.000 | 2024-06-26 s.d. 2024-07-02 | `1b118840664280c6b88bffc84c80ee1f54c05d911e354b7599e5da10995e960e` |

## Lingkup yang Diproses
- `02-data/raw/` menyimpan berkas parquet penuh secara lokal (diabaikan oleh `.gitignore` karena ukuran > 50 MB).
- `02-data/forecast_raw_public.csv` menyimpan seluruh **18.536 baris** evaluasi Kota 3 (`city_id = 3`) dengan vektor 24 jam (`hours_sale`, `hours_stock_status`) tetap utuh dalam bentuk teks dipisah koma, sesuai lisensi CC BY 4.0.
- `train.parquet` untuk Kota 3 (28 hari terakhir: `2024-05-29` s.d. `2024-06-25`) digunakan hanya untuk membentuk fitur baseline (`pred_lag7`, `pred_ma4`, `train4w_oos_days`) tanpa kebocoran data evaluasi.

## Catatan Satuan & Atribusi
- `sale_amount` adalah **indeks penjualan terstandardisasi** dari penerbit, bukan jumlah unit fisik dan bukan nilai mata uang.
- `stock_hour6_22_cnt` adalah jumlah jam kosong pada jendela 16 jam operasi siang (pukul 06:00–21:00 inklusif, indeks vektor `6..21`).
- Atribusi: Dingdong-Inc, *FreshRetailNet-50K: A Stockout-Augmented Censored Demand Dataset for Fresh Retail*, Hugging Face Datasets, lisensi CC BY 4.0.
