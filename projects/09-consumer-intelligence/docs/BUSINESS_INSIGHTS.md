# Temuan bisnis

Semua angka dari [06-analytics/analysis/](../06-analytics/analysis/) dan [reporting_mart.csv](../06-analytics/reporting_mart.csv); kueri ada di [analytical_queries.sql](../05-sql/analytical_queries.sql) (nama kueri ditulis dalam kurung). Tampilan interaktif: [Looker Studio](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81).

**Pembaca:** analis pengawasan di regulator pembayaran yang memantau ratusan penyedia jasa sekaligus.

## 1. Lonjakan triwulan IV kartu prabayar berasal dari satu perusahaan

Tingkat terlambat kartu prabayar naik dari 3,71% (Q1), 4,30% (Q2), 4,82% (Q3) menjadi **14,71% (Q4)** (`quarter_product`). Dari 239 aduan kartu prabayar yang terlambat di Q4, **228 berasal dari Incomm Holdings Inc.**

Tingkat terlambat bulanan Incomm (`incomm_monthly`):

|Bulan|Aduan|Terlambat|Tingkat|
|---|---:|---:|---:|
|Januari–September|722|96|13,3% (bulanan 1,8–26,0%)|
|Oktober|80|63|78,8%|
|November|82|79|96,3%|
|Desember|86|86|100,0%|

Sepanjang 2024, Incomm menerima 970 aduan dengan 324 terlambat (33,40%). Isu Q4 terbanyak: `Trouble using the card` (157 terlambat dari 171) dan `Problem with a purchase or transfer` (33 dari 35). Tidak satu pun aduan Incomm berakhir dengan ganti rugi uang.

## 2. Tanpa Incomm, kartu prabayar tidak lebih buruk dari transfer

Uji sensitivitas dengan mengeluarkan Incomm (`excluding_incomm`):

|Irisan|Semua perusahaan|Tanpa Incomm|
|---|---:|---:|
|Kartu prabayar, setahun|6,91%|2,11%|
|Kartu prabayar, Q4|14,71%|0,80%|
|Transfer uang, setahun|2,30%|2,30%|
|`Trouble using the card`|8,23%|1,62%|
|`General-purpose prepaid card`|8,83%|2,06%|
|`Gift card`|8,40%|2,09%|

Jadi produk, isu dan sub-produk yang tampak "rawan" bukan tiga temuan terpisah. Ketiganya mencerminkan satu perusahaan. Antrean audit sebaiknya disusun per perusahaan, bukan per kategori produk atau isu.

Keterlambatan dan ganti rugi juga datang dari kelompok perusahaan yang berbeda. Pada `Trouble using the card`, Incomm menyumbang 229 dari 273 keterlambatan dengan 0% ganti rugi uang (0 dari 606). Perusahaan lain hanya 1,62% terlambat, tetapi 46,11% berakhir dengan ganti rugi uang (1.251 dari 2.713).

## 3. Perusahaan lain yang perlu dipantau

Di luar Incomm, keterlambatan terbanyak ada di Sigue Corp. (95 dari 215 aduan, 44,19%; 84,8% pada Maret dan 77,6% pada April), Robinhood Markets (57), Netspend (47), Google Compare Credit Cards (39) dan Conduent (29) (`company`). Sigue juga tidak pernah memberi ganti rugi uang.

## 4. Volume bukan ukuran kinerja

Sepuluh perusahaan dengan aduan terbanyak menyumbang 62,01% aduan tetapi 40,83% keterlambatan. PayPal (3.152 aduan) hanya 1 terlambat; American Express (2.015) nol. Di antara 34 perusahaan dengan ≥100 aduan, korelasi volume dengan tingkat terlambat −0,18 (`company_concentration`).

## 5. Kanal dan wilayah: sinyal lemah

Pos 7,86% terlambat, tetapi hanya 140 aduan. Antarwilayah sensus utama, selisihnya kecil (3,33–3,81%). Wilayah `Territory` (5,13%) hanya 39 aduan, sehingga tidak layak dijadikan prioritas.

## Rekomendasi

|#|Pemilik|Tindakan|Ukuran dan tenggat|
|---|---|---|---|
|1|Analis pengawasan yang memegang Incomm|Minta data penugasan kasus, waktu respons pertama dan kapasitas tim Oktober–Desember 2024. Bandingkan dengan Juli (1,8%).|Tingkat terlambat bulanan Incomm turun dari 91,9% (Q4) ke ≤5% dalam 90 hari sejak permintaan data.|
|2|Tim pemantauan data pengaduan|Pasang peringatan per perusahaan: tingkat terlambat bulanan >20% pada ≥30 aduan.|Uji mundur 2024 (`company_month_alerts`, per bulan status terlambat sudah bisa diketahui = tanggal diteruskan + 15 hari): aduan yang diterima sepanjang 2024 memicu 10 peringatan di 4 perusahaan (Incomm 6, Sigue 2, Netspend 1, Robinhood 1); satu peringatan Incomm baru terlihat Januari 2025 karena berasal dari aduan Desember. Incomm sudah tertandai pada Maret dan April 2024, tujuh bulan sebelum lonjakan Oktober.|
|3|Kepala supervisi|Urutkan antrean pemeriksaan menurut jumlah dan tingkat terlambat per perusahaan, bukan volume aduan. Mulai dari Incomm, lalu Sigue.|Kartu prabayar kembali ke kisaran triwulanan Q1–Q3 (≤5%) pada triwulan berikutnya, tanpa kenaikan keterlambatan di kategori transfer.|

**Bukan klaim:** data tidak menunjukkan penyebab keterlambatan. Dugaan seperti kekurangan staf, perubahan sistem atau perubahan kebijakan perlu dibuktikan dengan data internal. Batas lain di [LIMITATIONS.md](LIMITATIONS.md).
