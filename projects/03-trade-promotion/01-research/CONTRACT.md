# 03 · Diskon mengikis margin

**Penanggung jawab analitik:** P03 · Trade marketing. Direktori `projects/03-trade-promotion`. Spesifikasi simulasi; penerimaan data menunggu uji.

**Keputusan:** Berapa tambahan unit untuk mempertahankan margin kotor? Risiko: margin unit turun meski volume naik. Latar Indonesia: [bukti E03](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

Simulasi harga dan biaya. Data pasta tanpa harga dan biaya. Bandingkan skenario sintetis mandiri, jangan salin data berlisensi NC. Pembanding ditolak untuk implementasi. Simulasi harus lulus uji sebelum diterima.

Pembanding yang tidak dipakai: [Hierarchical sales data of an Italian grocery store (Mendeley Data, pasta, 118 SKU) [KANDIDAT NYATA BERLISENSI TERBUKA]](https://data.mendeley.com/datasets/s8dgbs3rng/1). Lihat [D03-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** sku, promo_id (teks), day (tanggal), units (unit), list_price, cost (Rp/unit), discount (proporsi).

**Normalisasi:** sku → harga dan biaya tetap skenario; promo_id → diskon. Satu baris per SKU-hari dengan maksimal satu promo.

**Katalog KPI:** Margin = unit × (harga neto−biaya). Unit impas = pembulatan ke atas margin dasar / margin promo per unit bila positif. Seed 202603, 20 SKU × 84 hari, biaya 55–85% harga Rp10–90 ribu, diskon 0/10/20%, 0–150 unit. Pasangkan hari setara tanpa promo; uji margin negatif dan volume nol. Bukan uplift kausal.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk trade marketing, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
