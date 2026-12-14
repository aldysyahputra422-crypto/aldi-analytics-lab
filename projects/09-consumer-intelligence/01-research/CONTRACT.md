# 09 · Keterlambatan respons aduan

**Penanggung jawab analitik:** P09 · Kepala layanan. Direktori `projects/09-consumer-intelligence`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Di produk dan isu mana keterlambatan perlu ditinjau lebih dulu? Risiko: pelayanan pengaduan tertunda. Latar Indonesia: [bukti E09](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

CFPB, CC0. Dua produk pembayaran AS, satu baris per aduan terbit. ZIP code dan narasi tidak dipublikasikan.

Sumber: [CFPB Consumer Complaint Database - subset 2024: Money transfer/virtual currency/money service + Prepaid card (kolom terstruktur tanpa narasi)](https://www.consumerfinance.gov/data-research/consumer-complaints/). Lihat [D09-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** Date received (UTC), Product, Issue (kategori), Timely response? (Yes/No), Company response to consumer (kategori). Complaint ID unik, dipakai sebagai kunci grain dan rekonsiliasi.

**Normalisasi:** Pertahankan grain per aduan. 12 tabel 3NF dari dependensi yang terbukti di data, lalu star schema untuk pelaporan. Rincian di [catatan normalisasi](../docs/NORMALIZATION_NOTES.md).

**Katalog KPI:** Jumlah aduan; terlambat = count(No); tepat waktu = count(Yes) / total; porsi isu = aduan isu / total terfilter; aduan ganti rugi uang = count(Closed with monetary relief), hitungan aduan dan bukan nilai uang. Rincian di [katalog KPI](../docs/KPI_CATALOG.md). Jangan samakan status akhir dan ketepatan.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk kepala layanan, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
