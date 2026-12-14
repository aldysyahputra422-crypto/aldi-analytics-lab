# 04 · Ketergantungan pemasok

**Penanggung jawab analitik:** P04 · Manajer pengadaan. Direktori `projects/04-supplier-performance`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Pada pembeli mana konsentrasi nilai penetapan perlu ditinjau? Risiko: paparan gangguan pengadaan. Latar Indonesia: [bukti E04](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

ICW via OCP. OCDS 2023. Kecualikan award multi-pemasok dari konsentrasi, laporkan cakupan. Tanpa SLA vendor. ODbL: atribusi dan berbagi serupa; hanya agregat, tanpa nama

Sumber: [[Proyek 04] Indonesia Corruption Watch (opentender.net) - data pengadaan pemerintah OCDS, arsip tahun 2023](https://data.open-contracting.org/en/publication/101). Lihat [D04-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** ocid (proses), buyer_id, awards.id, supplier id/name (teks privat), value_amount (desimal), currency, date.

**Normalisasi:** Proses → pembeli; kunci penetapan (proses, award); pemasok melalui tabel penghubung. Uji stabilitas ID sebelum agregasi; label anonim saja.

**Katalog KPI:** Top-5 = nilai 5 pemasok teratas / total eligible IDR per pembeli. HHI = Σ(100×pangsa)². Pisahkan tanggal placeholder dan nilai hilang; bukan pembayaran.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk manajer pengadaan, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
