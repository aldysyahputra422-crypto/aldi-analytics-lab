# Rekonsiliasi Looker Studio · 14 Desember 2026

**Lulus untuk penonton yang sudah login. Akses publik belum lulus.** Tiap tautan di kolom pertama membuka tangkapan layar asli dari mode lihat, bukan laporan interaktif. Sumber menggunakan kredensial pemilik untuk agregat saja.

Sumber tunggal: tab `10_REPORTING_MART` dari Google Sheets. `Bulan` tanggal awal bulan, `Produk` dan `Isu` teks. Empat hitungan numerik memakai SUM. Persentase tepat waktu: `SUM(Tepat waktu) / SUM(Aduan)`; tampilkan kosong jika tidak ada baris. Persentase kelompok dihitung ulang terhadap populasi setelah filter, bukan persentase global dari tabel pembanding.

|Filter|Aduan|Terlambat|Tepat waktu|Kompensasi|% tepat waktu|
|---|---:|---:|---:|---:|---:|
|[Seluruh tahun](all.png)|23.074|823|22.251|3.103|96,43%|
|[Kartu prabayar](prepaid.png)|6.323|437|5.886|1.687|93,09%|
|[November](nov.png)|1.874|112|1.762|213|94,02%|
|[November dan kartu prabayar](prenov.png)|458|83|375|85|81,88%|
|[Trouble using the card](issue.png)|3.319|273|3.046|1.251|91,77%|

Semua sel cocok dengan [hasil SQL](../06-analytics/benchmarks.csv) pada presisi tampilan; hitungan tepat waktu diperoleh dari selisih aduan dan terlambat. Filter isu diuji dengan memilih baris pada tabel peringkat. Reset dan muat ulang mengembalikan total tahunan. Pencarian produk yang tidak ada menghasilkan daftar pilihan kosong. Setelah memilih isu penggunaan kartu, pilihan produk hanya memuat kartu prabayar. Ini bukan pengujian mart kosong atau perubahan data sumber.

**Uji distribusi:** browser baru tanpa akun diarahkan ke login untuk laporan dan spreadsheet; ekspor CSV tanpa akun memberi HTTP 401. Ulangi kelima skenario tanpa login sesudah izin Pelihat diberikan. Pastikan penonton tidak dapat mengedit.
