# 07 · Perubahan beban pelabuhan

**Penanggung jawab analitik:** P07 · Perencana jaringan. Direktori `projects/07-port-operations`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Bagaimana kunjungan dan waktu di pelabuhan berubah menurut jenis kapal? Risiko: kapasitas penanganan kapal. Latar Indonesia: [bukti E07](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

UNCTADstat. Benchmark negara; jangan jumlahkan kategori semua kapal bersama rinciannya atau merata-ratakan median. Tanpa raw atau pengenal dalam publikasi. Atribusi dan sebut transformasi.

Sumber: [UNCTADstat - Port calls dan time in port (US.PortCalls_S, US.PortCallsArrivals_S, US.PortCalls)](https://unctadstat.unctad.org/datacentre/reportInfo/US.PortCalls_S). Lihat [D07-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** periode (semester), economy, market (kode), calls (jumlah), median_days (hari).

**Normalisasi:** Kunci periode-ekonomi-pasar; kode → label; gabungkan dua seri satu-ke-satu setelah validasi, jangan mengisi median kosong.

**Katalog KPI:** Kunjungan per sel; pertumbuhan = calls / calls semester sama tahun lalu − 1. Jam median = 24 × median_days hanya pada grain sumber.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk perencana jaringan, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
