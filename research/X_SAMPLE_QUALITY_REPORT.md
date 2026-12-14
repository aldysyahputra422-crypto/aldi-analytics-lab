# X_SAMPLE_QUALITY_REPORT.md

## Sampel X
- Akun unik terkumpul: 0 dari target 200. Posting: 0. Alasan: tanpa akses API resmi.

## Dataset pengganti (CFPB, diunduh 2026-12-14)
- Berkas mentah: cfpb_raw.csv, 6.270.647 byte, sha256 a0f3451931335cd0a876bd33f1fa11a007fcfcd0b4200ea047493c5234ef0175 (stabil pada dua unduhan).
- 23.074 baris, 15 kolom; cocok dengan agregasi API.
- Rentang Date received: 2024-01-01 s.d. 2024-12-31.
- Duplikat: 0 baris penuh, 0 Complaint ID.
- Kosong: Sub-issue 75,3%; Company public response 77,1%; Tags 83,2%; State 4,2%; kolom lain 0.
- Kardinalitas: 2 product, 12 sub-product, 21 issue, 19 sub-issue, 436 perusahaan, 57 state.

## Keterbatasan kualitas
- Bukan sampel statistik; swapilih; bias ukuran perusahaan.
- Amerika Serikat, jasa keuangan saja.
- Basis data diperbarui harian; hash dapat berubah pada unduhan mendatang.
- Tidak ada teks, jadi tidak ada sentimen dan tidak ada pengodean ganda yang perlu dilaporkan.
