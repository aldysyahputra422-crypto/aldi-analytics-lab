# 09 · Di mana respons pengaduan paling sering terlambat?

Studi independen atas pengaduan AS tahun 2024, bukan survei pelanggan atau data X. [Pertanyaan dan kontrak](01-research/CONTRACT.md) · [Laporan manajemen](08-insights/REPORT.md)

[Ringkasan satu halaman](08-insights/09-Ringkasan.pdf) · [Bukti lima skenario Looker Studio](07-looker-studio/RECONCILIATION.md) · [Status distribusi](docs/publication.md)

![Tampilan tahunan laporan, saat login](07-looker-studio/all.png)

![Diagram logis](04-erd/logical.png)

[Model draw.io](04-erd/model.drawio) · [Bintang](04-erd/star.png) · [Aliran data](04-erd/lineage.png) · [Kamus dan kualitas](02-data/METHOD.md)

## Reproduksi

Pasang [dependensi](../../requirements.txt) di lingkungan Python aktif. Gunakan PostgreSQL lokal melalui socket Linux, dengan izin membuat skema di basis data uji milik sendiri. Jangan gunakan database produksi. Jalankan dari direktori ini, tanpa opsi `python -O` yang menonaktifkan asersi.

```sh
createdb analytics_lab  # sekali saja jika database belum ada
python run.py
python run.py --acquire   # opsional: ambil ekstrak privat, cek hash, ulangi profil
python run.py --persist   # opsional: buat skema p09 sekali, gagal bila sudah ada
python 03-spreadsheet/prepare.py | python 03-spreadsheet/snapshot.py
```

Tanpa `--acquire`, pipeline mulai dari [input agregat](02-data/aggregates.csv) tanpa meminta data individu. Tanpa `--persist`, DDL dijalankan dalam skema uji unik dan di-rollback setelah ekspor. Sumber dinamis: perubahan hash menghentikan pengolahan raw. Tinjau perubahan secara manual sebelum menerima versi baru.

1. [SQL](05-sql/) memuat 260 grup ke staging. Kode dimensi diurutkan menggunakan kolasi `C` untuk snapshot ini; bangun ulang seluruh dimensi bersama fakta, bukan secara inkremental.
2. [Uji](05-sql/validation_queries.sql) membandingkan multiset sebelum/sesudah join, memeriksa jumlah serta menolak FK yatim, PK ganda dan hitungan tidak sah.
3. [Mart](06-analytics/reporting_mart.csv) hanya berisi dimensi publik dan hitungan. [Pembanding](06-analytics/benchmarks.csv) mempunyai beberapa tingkat agregasi; kolom kosong berarti subtotal. **Jangan menjumlahkan baris subtotal atau menghubungkan tabel pembanding ke dashboard.**
4. [Workbook offline](03-spreadsheet/CFPB-2024.xlsx) menyimpan ringkasan pivot statis dan rumus kontrol. Google Sheets memiliki pivot aktif; ekspor langsung Google tidak menyertakan sel cache pivot yang terbaca di openpyxl. `prepare.py` menghasilkan definisi tab dan data, bukan akses Google.
5. `bash 04-erd/export.sh` membangun ulang tiga halaman dan ekspor dengan CLI draw.io Desktop 26.2.2. Diagram alur menunjukkan rancangan distribusi, bukan bukti bahwa laporan daring sudah terbit.
