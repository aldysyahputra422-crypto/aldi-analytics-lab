# 06 · Beban gelombang picking

**Penanggung jawab analitik:** P06 · Supervisor picking. Direktori `projects/06-warehouse-distribution`. Lingkup dikunci berdasarkan profil sumber.

**Keputusan:** Gelombang mana perlu ditata ulang karena terlalu banyak lokasi? Risiko: ketidakseimbangan beban gudang. Latar Indonesia: [bukti E06](../../../research/RESEARCH_SOURCES.md). Tidak menyimpulkan kondisi perusahaan dari pembanding.

## Data dan batas

Mendeley Picking. Gudang alas kaki, data disamarkan. Tanpa kecepatan pekerja atau klaim pesanan gagal. Tanpa raw atau pengenal dalam publikasi. Atribusi dan sebut transformasi.

Sumber: [[Proyek 06] Order Picking Dataset from a Warehouse of a Footwear Manufacturing Company (Mendeley Data, V1)](https://data.mendeley.com/datasets/pf2w725pw3/1). Lihat [D06-01](../../../research/DATASET_FEASIBILITY.json) untuk cara unduh, lisensi, jejak hash, cakupan dan profil pada 14 Desember 2026.

**Kamus kerja:** waveNumber, reference, Size, locations (kode), quantityToPick (unit), ABCCOD (kelas).

**Normalisasi:** Reference → kelas; lokasi → koordinat bila unik. Satu baris pick per nomor urut sumber. Bandingkan pesanan setelah agregasi ke wave, bukan join item mentah.

**Katalog KPI:** Total unit = Σqty; lokasi unik/wave; intensitas = Σunit / jumlah pasangan wave-lokasi. Tandai lokasi tanpa pasangan.

## Penerimaan

Hasil: tabel pengecualian dan tren untuk supervisor picking, disertai rekomendasi dan risiko. Ikuti [standar data](../../../orchestration/DATA_MODEL_STANDARD.md), [metrik](../../../orchestration/KPI_STANDARD.md) dan [desain](../../../orchestration/DESIGN_STANDARD.md). Buktikan kunci dan cakupan; join tidak boleh mengubah total; hitungan SQL, pivot dan Looker identik. Sertakan workbook, model draw.io, skrip SQL, laporan, demo dan manifes akses sesuai [gerbang A–I](../../../orchestration/QA_MASTER_REPORT.md).
