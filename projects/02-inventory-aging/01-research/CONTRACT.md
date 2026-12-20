# 02 · Lot mendekati kedaluwarsa

**Penanggung jawab analitik:** P02 · Kepala gudang. Direktori `projects/02-inventory-aging`. Spesifikasi simulasi; penerimaan data menunggu uji.

**Keputusan:** Lot mana harus diprioritaskan pada tanggal potret? Risiko: potensi penghapusan stok. Latar Indonesia: [bukti E02](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

Simulasi lot FEFO. Lisensi Surabaya tidak jelas; tidak ada saldo lot. Simulasi murni, bukan estimasi kerugian RS. Pembanding ditolak untuk implementasi. Simulasi harus lulus uji sebelum diterima.

Pembanding yang tidak dipakai: [[Proyek 02] Ketersediaan obat dan perbekalan kesehatan RSUD Eka Candrarini - Satu Data Surabaya (3300-12185-169)](https://ckan.surabaya.go.id/sk/dataset/3300-12185-169). Lihat [D02-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** sku (teks), lot_id (teks), received_on, expires_on, as_of (tanggal), qty (unit), cost (Rp/unit).

**Normalisasi:** Satu baris per lot dan tanggal saldo. lot_id → sku, tanggal, biaya; sku → nama. Saldo tidak dijumlah lintas tanggal.

**Katalog KPI:** Umur = as_of−received_on. Nilai berisiko = Σqty×cost bila 0–30 hari tersisa; pisahkan kedaluwarsa. Porsi = nilai berisiko / nilai stok. Seed 202602, 40 SKU, 4 lot/SKU, masuk 0–180 hari lalu, masa simpan 60–365 hari, 0–100 unit, Rp1.000–50.000/unit. Uji kasus batas −1/0/30/31 hari, saldo nol dan FK.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk kepala gudang, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
