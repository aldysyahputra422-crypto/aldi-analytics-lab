# Katalog KPI

Semua ukuran dihitung ulang terhadap baris yang lolos filter, tidak dirata-ratakan dari persentase kelompok.

|KPI|Rumus Looker Studio|Nilai 2024|Arti|
|---|---|---:|---|
|Aduan|`COUNT(complaint_id)`|23.074|Jumlah aduan terbit. Bukan jumlah nasabah unik.|
|Terlambat|`SUM(late_flag)`|823|Aduan dengan `Timely response? = No`.|
|Tepat waktu|`COUNT(complaint_id) - SUM(late_flag)`|22.251|Aduan dengan `Yes`.|
|Tingkat terlambat|`SUM(late_flag) / COUNT(complaint_id)`|3,57%|Penyebut: semua aduan dalam filter.|
|Tingkat tepat waktu|`1 - SUM(late_flag) / COUNT(complaint_id)`|96,43%|Komplemen tingkat terlambat.|
|Aduan ganti rugi uang|`SUM(monetary_relief_flag)`|3.103|Jumlah aduan berstatus `Closed with monetary relief`. **Bukan nilai uang; tidak memakai simbol mata uang.**|
|Tingkat ganti rugi uang|`SUM(monetary_relief_flag) / COUNT(complaint_id)`|13,45%||
|Aduan ganti rugi apa pun|`SUM(any_relief_flag)`|4.152|Ganti rugi uang atau non-uang.|
|Perusahaan teradu|`COUNT_DISTINCT(company)`|436||
|Jumlah produk|`COUNT_DISTINCT(product)`|2||
|Jumlah sub-produk|`COUNT_DISTINCT(sub_product)`|12||

## Definisi terlambat

CFPB menandai `Timely response?` berdasarkan apakah perusahaan merespons dalam batas waktu CFPB. Data tidak memuat jam atau hari keterlambatan. Status akhir `Untimely response` (59 aduan) bukan padanan semua aduan bertanda `No` (823); 764 aduan terlambat tetap ditutup dengan penjelasan atau ganti rugi.

## Yang tidak boleh dihitung

- **Waktu respons rata-rata.** Tidak tersedia. `days_to_company` hanya jeda penerusan oleh CFPB, median 0 hari baik untuk aduan tepat waktu maupun terlambat.
- **Nilai ganti rugi.** Tidak tersedia.
- **Tingkat aduan per nasabah atau per transaksi.** Penyebutnya tidak ada di data.
