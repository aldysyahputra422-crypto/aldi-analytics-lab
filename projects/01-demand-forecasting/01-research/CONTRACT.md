# 01 · Akurasi ramalan saat stok kosong

**Penanggung jawab analitik:** P01 · Planner. Direktori `projects/01-demand-forecasting`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Toko dan produk mana yang perlu ditelaah sebelum pemesanan berikutnya? Risiko: pengisian salah sasaran. Latar Indonesia: [bukti E01](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

FreshRetailNet-50K. Validasi 7 hari terakhir; penjualan ternormalisasi, bukan permintaan laten. Tanpa raw atau pengenal dalam publikasi. Atribusi dan sebut transformasi.

Sumber: [FreshRetailNet-50K (Dingdong-Inc) - penjualan harian/jam ritel segar dengan anotasi stockout [KANDIDAT UTAMA]](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K). Lihat [D01-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** store_id + product_id + dt → sale_amount (angka indeks), stock_hour6_22_cnt (jam). hours_stock_status: 24 status per hari.

**Normalisasi:** Pisahkan vektor per jam; kunci (toko, produk, tanggal, jam). Simpan nilai harian sekali. Jangan gabung total harian sesudah ekspansi.

**Katalog KPI:** Bandingkan lag 7 dengan rata-rata 4 hari sepekan yang sama dari train, tanpa melihat eval. WAPE = Σ|prediksi−aktual|/Σaktual; MAE = Σ|selisih|/n; bias = Σ(prediksi−aktual)/Σaktual. Persentase hari kosong = hari dengan hitungan positif / hari tersedia.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk planner, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
