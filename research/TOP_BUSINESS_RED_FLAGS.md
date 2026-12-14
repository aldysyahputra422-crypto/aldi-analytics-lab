# Prioritas studi · bukan peringkat risiko nasional

**Tujuan:** Urutan kelayakan studi, bukan prevalensi masalah di Indonesia. Frekuensi memakai basis berbeda dan tidak dibandingkan lintas sumber.

**Urutan:** Urut leksikografis: data, kelayakan, keyakinan, keparahan, jumlah JD inti, lalu ID. Tanpa bobot. Konsekuensi dijelaskan terpisah; keunikan sumber syarat masuk.

**Data:** 3 terbuka dan sesuai, 2 bersyarat atau benchmark parsial, 1 perlu simulasi.

**Kelayakan:** 3 KPI langsung, 2 perlu pembatasan grain, 1 generator belum diuji.

**Keyakinan:** 3 bukti primer/profil memadai untuk lingkup sempit; 2 proksi tidak langsung; 1 dugaan.

**Keparahan:** Penilaian analis: 3 risiko nilai, layanan atau kapasitas langsung; 2 risiko alokasi/proses; 1 informatif. Bukan ukuran kerugian.

**Relevansi:** Jumlah dari 27 JD inti menurut pemetaan analis, satu JD dapat mendukung beberapa proyek.

**Rujukan:** E dan D diikuti nomor proyek; lihat RESEARCH_SOURCES.md dan DATASET_FEASIBILITY.json.

## 1. Akurasi ramalan saat stok kosong (01)

44,27% hari-toko-SKU punya jam kosong (train). Risiko: pengisian salah sasaran. Validasi 7 hari terakhir; penjualan ternormalisasi, bukan permintaan laten. Lihat profil D01-01.

## 2. Keterlambatan respons aduan (09)

823 dari 23.074 aduan bertanda No. Risiko: pelayanan pengaduan tertunda. CC0, volume dan penanda respons eksplisit; dua produk AS, tanpa data individu di keluaran. Lihat profil D09-01.

## 3. Kegagalan uji produksi (05)

104 dari 1.567 hasil uji gagal. Risiko: pemeriksaan ulang proses. Label SECOM, bukan reject perusahaan Indonesia atau OEE. Lihat profil D05-01.

## 4. Pembelian ulang lemah (10)

65,6% pelanggan teridentifikasi membeli ulang dalam jendela positif. Risiko: salah prioritas retensi. Transaksi positif UK dan internasional, tanpa churn permanen; kecualikan bulan akhir parsial dari evaluasi. Lihat profil D10-01.

## 5. Beban gelombang picking (06)

77 wave pesanan tidak ada di picking. Risiko: ketidakseimbangan beban gudang. Gudang alas kaki, data disamarkan. Tanpa kecepatan pekerja atau klaim pesanan gagal. Lihat profil D06-01.

## 6. Pengiriman melewati estimasi (08)

6,77% jika dibandingkan per tanggal (Olist). Risiko: eskalasi layanan kiriman. Olist untuk studi nonkomersial saja; bagikan agregat beratribusi BY-NC-SA. Bukan SLA kontrak. Lihat profil D08-01.

## 7. Perubahan beban pelabuhan (07)

12 semester Indonesia; tidak mengukur frekuensi antrean. Risiko: kapasitas penanganan kapal. Benchmark negara; jangan jumlahkan kategori semua kapal bersama rinciannya atau merata-ratakan median. Lihat profil D07-01.

## 8. Ketergantungan pemasok (04)

10 nama teratas: 22,2% nilai pada profil awal; bukan tingkat gagal. Risiko: paparan gangguan pengadaan. OCDS 2023. Kecualikan award multi-pemasok dari konsentrasi, laporkan cakupan. Tanpa SLA vendor. Lihat profil D04-01.

## 9. Diskon mengikis margin (03)

37,6% sel SKU-hari promo di pembanding; frekuensi kebocoran tidak tersedia. Risiko: margin unit turun meski volume naik. Data pasta tanpa harga dan biaya. Bandingkan skenario sintetis mandiri, jangan salin data berlisensi NC. Lihat profil D03-01.

## 10. Lot mendekati kedaluwarsa (02)

Tidak terukur: data pengadaan bukan sisa stok. Risiko: potensi penghapusan stok. Lisensi Surabaya tidak jelas; tidak ada saldo lot. Simulasi murni, bukan estimasi kerugian RS. Lihat profil D02-01.
