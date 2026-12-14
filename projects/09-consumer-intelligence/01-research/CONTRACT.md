# 09 · Keterlambatan respons aduan

**Penanggung jawab analitik:** P09 · Kepala layanan. Direktori `projects/09-consumer-intelligence`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Di produk dan isu mana keterlambatan perlu ditinjau lebih dulu? Risiko: pelayanan pengaduan tertunda. Latar Indonesia: [bukti E09](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

CFPB. CC0, volume dan penanda respons eksplisit; dua produk AS, tanpa data individu di keluaran. CC0; hanya agregat aman

Sumber: [CFPB Consumer Complaint Database - subset 2024: Money transfer/virtual currency/money service + Prepaid card (kolom terstruktur tanpa narasi)](https://www.consumerfinance.gov/data-research/consumer-complaints/). Lihat [D09-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** Date received (UTC), Product, Issue (kategori), Timely response? (Yes/No), Company response to consumer (kategori). Complaint ID unik hanya untuk QA privat.

**Normalisasi:** Agregasikan ke bulan × produk × isu. Kode produk dan isu menentukan label masing-masing, bukan satu sama lain. Ukuran bergantung pada kunci penuh.

**Katalog KPI:** Jumlah aduan; terlambat = count(No); tepat waktu = count(Yes) / total; porsi isu = aduan isu / total terfilter; respons dengan kompensasi uang = count(Closed with monetary relief). Jangan samakan status akhir dan ketepatan.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk kepala layanan, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
