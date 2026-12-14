# Dahulukan kendala penggunaan kartu prabayar

**Ringkasan.** Dari dua kategori yang dibandingkan, kartu prabayar menyumbang 27,4% pengaduan tetapi 53,1% respons terlambat. Satu isu, kendala penggunaan kartu, menyumbang 273 dari 823 keterlambatan.

**Masalah bisnis.** Bila tim hanya mengurutkan volume aduan, mereka akan memeriksa kategori transfer lebih dahulu. Untuk memperbaiki ketepatan respons, urutan itu perlu diuji.

**Pertanyaan.** Produk dan isu mana menyumbang keterlambatan terbanyak? Apakah proporsi terlambat juga naik saat volume berubah?

**Metode.** [CFPB, AS](https://www.consumerfinance.gov/data-research/consumer-complaints/), 23.074 aduan diterima sepanjang 2024. Status `No` dari `Timely response?` dibagi semua aduan di kelompok yang sama. [Definisi dan batas](../02-data/METHOD.md).

## Temuan dan bukti

|Produk|Aduan|Terlambat|Proporsi terlambat|
|---|---:|---:|---:|
|Transfer, mata uang virtual dan layanan uang|16.751|386|2,30%|
|Kartu prabayar|6.323|437|6,91%|
|Total|23.074|823|3,57%|

Di kartu prabayar, keterlambatan meningkat dari 62/1.285 (4,82%) pada triwulan III menjadi 239/1.625 (14,71%) pada triwulan IV. Pada periode yang sama, kategori transfer turun dari 77/4.201 (1,83%) menjadi 65/4.597 (1,41%).

Khusus kendala penggunaan kartu, jumlah terlambat naik dari 28 menjadi 161. Kenaikan 133 ini setara dengan 75,1% dari kenaikan bersih 177 keterlambatan kartu. Perhitungan dari [mart bulanan](../06-analytics/reporting_mart.csv) dan [total acuan](../06-analytics/benchmarks.csv).

<details>
<summary>Ulangi perbandingan triwulan setelah menjalankan pipeline dengan --persist</summary>

```sql
SELECT product, extract(quarter FROM month_start) AS quarter,
       sum(complaints) AS complaints, sum(late) AS late,
       round(100.0 * sum(late) / sum(complaints), 2) AS late_pct,
       sum(late) FILTER (WHERE issue = 'Trouble using the card') AS card_use_late
FROM p09.reporting_mart
WHERE month_start >= DATE '2024-07-01'
GROUP BY 1, 2 ORDER BY 1, 2;
```

Nilai kosong berarti tidak ada baris dengan isu tersebut dalam kelompok, bukan nol keterlambatan yang teramati.
</details>

**Risiko.** Angka keseluruhan 96,43% tepat waktu menyamarkan konsentrasi masalah pada satu kategori. Volume semata juga tidak cukup untuk menilai risiko bagi pelanggan.

**Dugaan penyebab.** Perubahan campuran perusahaan, kebijakan penanganan, atau penumpukan kasus bisa menghasilkan pola serupa. Data agregat tidak mengukur antrean, jam kerja, maupun perpindahan kasus antartim.

## Tindakan dan prioritas

1. **Kepala layanan:** audit alur kendala penggunaan kartu di triwulan IV. Minta waktu masuk, penugasan, dan respons pertama dari sistem internal yang berwenang. Bandingkan dengan triwulan III pada jenis kasus dan penyedia yang sama.
2. **Tim operasi:** bila audit menemukan hambatan penugasan, uji rute khusus selama empat minggu pada satu antrean dan pertahankan antrean pembanding. Ukur proporsi terlambat dan jumlah kasus terbuka setiap minggu. Arah yang diharapkan: proporsi turun tanpa menaikkan kasus terbuka di kelompok lain.

**Batas.** Ini pengaduan, bukan pelanggan unik atau seluruh transaksi. Data bukan sampel acak, tidak menunjukkan tingkat masalah per pengguna atau penyebabnya, dan tidak dapat digeneralisasi ke Indonesia. Tidak ada estimasi penghematan atau nilai kompensasi.
