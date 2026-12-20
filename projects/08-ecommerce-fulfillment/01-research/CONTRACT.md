# 08 · Pengiriman melewati estimasi

**Penanggung jawab analitik:** P08 · Operasi marketplace. Direktori `projects/08-ecommerce-fulfillment`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Periode dan wilayah mana perlu tinjauan kiriman terlambat? Risiko: eskalasi layanan kiriman. Latar Indonesia: [bukti E08](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

Olist via Kaggle. Olist untuk studi nonkomersial saja; bagikan agregat beratribusi BY-NC-SA. Bukan SLA kontrak. BY-NC-SA; terbatas untuk studi nonkomersial, tanpa raw

Sumber: [Brazilian E-Commerce Public Dataset by Olist (versi 2)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Lihat [D08-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** order_id, customer_id, status (kode), purchase, delivered, estimated (waktu lokal), customer_state.

**Normalisasi:** Order → customer_id → state. Pisahkan pembeli dari pesanan, satu baris per order, tanpa ulasan maupun lokasi rinci.

**Katalog KPI:** Tepat estimasi = delivered dengan tanggal terima ≤ estimasi / delivered dengan kedua tanggal. Lead time = terima−beli dalam hari. Batal / semua order per bulan pembelian.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk operasi marketplace, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
