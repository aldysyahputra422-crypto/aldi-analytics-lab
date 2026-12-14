# Temuan bisnis

Semua angka dari [06-analytics/analysis/](../06-analytics/analysis/) dan [reporting_mart.csv](../06-analytics/reporting_mart.csv); kueri ada di [analytical_queries.sql](../05-sql/analytical_queries.sql). Tampilan interaktif: [Looker Studio](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81).

## 1. Satu perusahaan menjelaskan hampir semua lonjakan keterlambatan triwulan IV

Tingkat terlambat kartu prabayar naik dari 3,71% (Q1), 4,30% (Q2), 4,82% (Q3) menjadi **14,71% (Q4)**. Kategori transfer justru turun menjadi 1,41%.

Dari 239 aduan kartu prabayar yang terlambat di Q4, **228 berasal dari Incomm Holdings Inc.** Proporsi terlambat Incomm per bulan:

|Bulan|Aduan|Terlambat|Tingkat|
|---|---:|---:|---:|
|September|62|13|21,0%|
|Oktober|80|63|78,8%|
|November|82|79|96,3%|
|Desember|86|86|100,0%|

Sepanjang 2024, Incomm menerima 970 aduan dengan 324 terlambat (33,40%). Isu Q4 terbanyak: `Trouble using the card` (157 terlambat dari 171) dan `Problem with a purchase or transfer` (33 dari 35). Tidak satu pun aduan Incomm berakhir dengan ganti rugi uang.

## 2. Volume bukan ukuran kinerja

Sepuluh perusahaan dengan aduan terbanyak menyumbang 62,01% aduan tetapi 40,83% keterlambatan. PayPal (3.152 aduan) hanya 1 terlambat; American Express (2.015) nol. Di antara 34 perusahaan dengan ≥100 aduan, korelasi volume dengan tingkat terlambat −0,18.

## 3. Isu dengan risiko tertinggi tidak sama dengan isu terbanyak

`Fraud or scam` paling banyak (6.173 aduan) tetapi tingkat terlambat 1,51%. `Trouble using the card` di posisi kedua (3.319) dengan tingkat terlambat 8,23%, menyumbang 273 dari 823 keterlambatan, dan 37,69% berakhir dengan ganti rugi uang.

## 4. Sub-produk kartu umum dan kartu hadiah paling rawan

`General-purpose prepaid card` 8,83% terlambat (322 dari 3.646) dan `Gift card` 8,40%. Sebaliknya `Government benefit card` 2,21% dan `Payroll card` 2,17%.

## 5. Kanal dan wilayah: sinyal lemah

Pos 7,86% terlambat, tetapi hanya 140 aduan. Antarwilayah sensus utama, selisihnya kecil (3,33–3,81%). Wilayah `Territory` (5,13%) hanya 39 aduan, sehingga tidak layak dijadikan prioritas.

## Rekomendasi

1. **Kepala layanan/regulator:** audit Incomm untuk Oktober–Desember 2024. Minta data penugasan, waktu respons pertama dan kapasitas tim dari sistem internal. Bandingkan dengan Juli–Agustus saat tingkat terlambatnya 1,8–8,6%.
2. **Tim pemantauan:** pasang peringatan per perusahaan dengan ambang tingkat terlambat bulanan, misalnya >20% pada ≥30 aduan. Dengan aturan ini Incomm sudah tertandai pada Februari (25,3%), April (26,0%) dan September (21,0%), sebelum lonjakan Oktober–Desember.
3. **Prioritas antrean:** urutkan audit berdasarkan jumlah terlambat dan tingkatnya, bukan volume aduan. Mulai dari `Trouble using the card` pada kartu prabayar umum.

**Ukuran keberhasilan:** tingkat terlambat bulanan Incomm dan kartu prabayar kembali ke kisaran Q1–Q3 (≤5%) tanpa menaikkan keterlambatan di kategori lain.

**Bukan klaim:** data tidak menunjukkan penyebab keterlambatan. Dugaan seperti kekurangan staf, perubahan sistem atau perubahan kebijakan perlu dibuktikan dengan data internal. Batas lain di [LIMITATIONS.md](LIMITATIONS.md).
