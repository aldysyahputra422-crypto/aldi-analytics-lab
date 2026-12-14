# 05 · Kegagalan uji produksi

**Penanggung jawab analitik:** P05 · Quality control. Direktori `projects/05-manufacturing-efficiency`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Kapan proporsi uji gagal meningkat dengan basis sampel yang memadai? Risiko: pemeriksaan ulang proses. Latar Indonesia: [bukti E05](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

UCI SECOM. Label SECOM, bukan reject perusahaan Indonesia atau OEE. Tanpa raw atau pengenal dalam publikasi. Atribusi dan sebut transformasi.

Sumber: [UCI SECOM (id 179) - hasil uji lolos/gagal lini semikonduktor dengan cap waktu [KANDIDAT UTAMA]](https://archive.ics.uci.edu/dataset/179/secom). Lihat [D05-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** source_row (urutan berkas), timestamp (waktu uji), label (−1 lolos, 1 gagal); sinyal tanpa nama dikecualikan.

**Normalisasi:** Satu baris per hasil, bukan per waktu. Kunci tunggal source_row; label atomik tanpa atribut transitif. Tanggal untuk dimensi analitik.

**Katalog KPI:** Gagal = count(1) / jumlah uji; lolos = count(−1) / jumlah uji; jumlahkan pembilang dan basis lintas minggu. Tandai minggu parsial dan basis <30.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk quality control, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
