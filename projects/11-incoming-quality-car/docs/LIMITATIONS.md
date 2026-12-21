# Batasan

- Satu kasus, satu part, satu supplier. Temuan proses tidak bisa digeneralisasi ke seluruh pabrik tanpa data CAR lain.
- Lampiran 1 tidak mencatat lot per baris, operator, alat ukur, atau nilai oleng di bawah 0,4. Sebaran dan kemampuan proses supplier tidak bisa dihitung.
- Strip `–` dibaca 0 dan kolom 0,4/0,5 dibaca terpisah dari OK. Keduanya didukung rekonsiliasi dengan baris Total, tetapi belum dikonfirmasi ke penulis dokumen.
- Tanggal keluhan pertama dan tanggal rework tidak tercatat, jadi lead time dari keluhan sampai recheck tidak bisa dihitung.
- Tidak ada data biaya, nilai PO, atau dampak ke customer. Tidak ada angka penghematan yang diklaim.
- Akar masalah R5 dan R6 adalah dugaan dari kronologi dan perlu dicek ke riwayat CAR dan rencana sampling.
- Batas waktu di to-be dan rencana aksi adalah usulan yang perlu disepakati pemilik proses.
- Halaman tracker di dashboard memakai data simulasi (`simulate_tracker.py`, seed 20270101), bukan riwayat NCR/CAR perusahaan. Angkanya hanya menggambarkan cara kerja tracker to-be.
