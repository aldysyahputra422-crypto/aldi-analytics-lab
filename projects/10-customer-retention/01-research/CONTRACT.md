# 10 · Pembelian ulang lemah

**Penanggung jawab analitik:** P10 · CRM. Direktori `projects/10-customer-retention`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Kohort mana memiliki retensi bulan berikutnya rendah? Risiko: salah prioritas retensi. Latar Indonesia: [bukti E10](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

UCI Online Retail. Transaksi positif UK dan internasional, tanpa churn permanen; kecualikan bulan akhir parsial dari evaluasi. Tanpa raw atau pengenal dalam publikasi. Atribusi dan sebut transformasi.

Sumber: [Online Retail (UCI Machine Learning Repository, id 352)](https://archive.ics.uci.edu/dataset/352/online+retail). Lihat [D10-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** InvoiceNo, StockCode, CustomerID (kode privat), InvoiceDate, Quantity (unit), UnitPrice (GBP/unit).

**Normalisasi:** Baris berkunci urutan sumber. Invoice → pelanggan, tanggal bila terbukti; pelanggan → bulan pertama teramati. Produk bukan penentu harga transaksi.

**Katalog KPI:** M+1 = pelanggan kohort aktif bulan berikutnya / ukuran kohort matang. Repeat = pelanggan ≥2 invoice / pelanggan. Frekuensi = invoice unik / pelanggan. Hilangkan pembatalan, pelanggan kosong, qty atau harga nonpositif dengan log.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk crm, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
