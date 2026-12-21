# Laporan kualitas data

13 baris data + 1 baris Total, 7 kolom. Semua aturan tercatat di [cleaning_log.csv](../02-data/cleaning_log.csv) dan tab `03_CLEANING_LOG`.

| Aturan | Temuan di RAW | Tindakan | Bukti |
|---|---|---|---|
| C1 | Baris 14 berisi Total | Dikeluarkan dari data, dipakai sebagai kontrol | Jumlah kolom = Total |
| C2 | 6 sel tanggal kosong (baris 3, 5, 7, 9, 10, 11) karena sel gabungan di tabel asli | Diisi tanggal baris di atasnya | Garis tabel di pindaian menggabungkan sel tanggal |
| C3 | Tanggal berupa teks "Sabtu, 24 Okt" | Dipecah jadi tanggal ISO + nama hari | Nama hari dicek cocok dengan tanggal 2026 (gagal = proses berhenti) |
| C4 | `1.060` memakai titik ribuan | Jadi 1060 | — |
| C5 | Strip `–` di 4 sel (baris 10: NG, 0,4, 0,5; baris 11: OK) | Dibaca 0 | Jumlah kolom hanya sama dengan Total bila strip = 0 |
| C6 | Keterangan "Sudah/Belum sandblast" | Jadi kolom kondisi permukaan (2 nilai) | — |
| C7 | Arti kolom 0,4 dan 0,5 | Diperlakukan saling lepas dari OK dan NG | Baris 11: OK 0 tetapi 98 + 17 part di 0,4/0,5 |

**Arti kolom yang dipakai.** NG = nilai oleng > 0,5. Kolom 0,4 dan 0,5 = jumlah part yang nilai olengnya tepat 0,4 dan 0,5, jadi masih lolos tetapi dekat batas. Total dicek = OK + NG + 0,4 + 0,5 = 6.484 pcs. Pembacaan ini konsisten dengan judul kolom "NG (>0,5)" dan dengan aturan C7.

**Yang tidak bisa dibersihkan:** lot per baris, operator, alat ukur, dan nilai oleng di bawah 0,4 tidak tercatat. Baris 10 (118 pcs, semua OK) dan baris 11 (0 OK) tampak seperti hasil pemilahan sebelumnya, jadi tingkat NG per baris tidak setara antar baris. Analisis memakai total harian dan total keseluruhan.
