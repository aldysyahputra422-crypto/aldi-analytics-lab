# Temuan dan rekomendasi

## Temuan

1. **Masalah mutunya besar dan tidak tertangkap sampling.** Dari 6.484 pcs yang dicek ulang, 1.022 pcs NG (15,76%) dan 1.475 pcs lagi tepat di 0,4–0,5 (22,75%). Hanya 61,49% yang jelas OK. Padahal kedua lot dinyatakan OK saat inspeksi sampling.
2. **Sinyal sudah jelas di hari pertama.** Recheck 24 Okt menemukan 24 NG dari 78 pcs (30,77%). CAR baru terbit 9 hari kemudian (2 Nov). Selama itu temuan hanya disampaikan lisan ke Buyer.
3. **Kasus macet di langkah disposisi.** 42 hari setelah CAR (14 Des) belum ada keputusan Return, Scrap, atau Close PO. BPM tidak memberi batas waktu untuk langkah ini, dan Scrap/Close PO butuh approval Top Management.
4. **Separuh jejak kasus tidak tertulis.** 4 dari 8 kejadian terjadi lewat telepon, lisan, atau tindakan internal tanpa catatan, termasuk keluhan pertama dari line PE yang tanggalnya tidak diketahui.
5. **Peran bercampur.** Buyer (Procurement) mencoba rework di pabrik, padahal itu keputusan teknis mutu. Satu-satunya kelompok yang sudah di-sandblast (78 pcs) masih 30,77% NG, tetapi kelompok sekecil itu belum cukup untuk menilai efek rework.
6. **Langkah 7 belum disentuh.** Tidak ada catatan apakah part NG sudah terpasang di produk yang dikirim ke customer otomotif.

## Rekomendasi

Tabel lengkap 12 aksi dengan PIC, tenggat, dan ukuran selesai ada di tab `10_RCA_ACTION` dan [rca_action.json](../06-analytics/rca_action.json). Tiga yang paling mendesak:

| Aksi | PIC | Tenggat |
|---|---|---|
| Hold dan beri label semua stok Part X dua lot, satukan di Quarantine Area | Warehouse + IQC | D+1 |
| Telusuri produk terkirim yang memakai Part X kedua lot | QA Manager + PPIC + Marketing | D+2 |
| Rapat disposisi lintas fungsi untuk 1.022 pcs NG dan 1.475 pcs di batas | Direktur Operasional | D+3 |

Perubahan sistemik: formulir NCR tertulis dari line, containment 24 jam, batas waktu per langkah dengan eskalasi otomatis hari ke-3 dan ke-5, Material Review Board dengan QA sebagai pemutus, pelacak NCR/CAR bersama, dan CAR ditutup setelah 5 lot berturut-turut diterima pada inspeksi diperketat (aturan SNI ISO 2859-1). Pemetaan ke standar ada di [STANDARDS_REFERENCE.md](STANDARDS_REFERENCE.md). Semua batas waktu adalah usulan, bukan isi BPM sekarang.
