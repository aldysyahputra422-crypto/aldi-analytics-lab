# Temuan & Rekomendasi Bisnis

Seluruh angka di bawah ini berasal langsung dari `06-analytics/analysis/*.csv` yang dibangkitkan oleh `run.py` dari PostgreSQL 14 schema `p10`. Tidak ada klaim kausal; semua temuan bersifat observasional.

## Temuan terukur

1. **Kohort Maret 2011 adalah titik lemah retensi M+1 terbesar**
   - Dari 11 kohort matang (`2010-12` s.d. `2011-10`, 3.974 pelanggan), rata-rata retensi M+1 adalah **23,65%** (940 pelanggan).
   - **Maret 2011 (`2011-03`)** mencatat retensi M+1 terendah: **15,04%** (68 dari 452 pelanggan), padahal merupakan kohort terbesar ketiga dari sisi jumlah pelanggan baru (setelah `2010-12` dan `2011-01`).
   - Dua kohort terlemah berikutnya adalah `2011-06` (**17,36%**, 42/242) dan `2011-07` (**18,09%**, 34/188).
   - Menariknya, `2011-03` tetap mencapai tingkat repeat kumulatif **72,12%** pada bulan-bulan selanjutnya (`M+2` naik ke 114 pelanggan aktif), yang menunjukkan banyak pelanggan tidak kembali pada jendela 30 hari pertama namun kembali lebih lambat.

2. **Sensor kiri Desember 2010 mengangkat angka rata-rata keseluruhan sebesar +3,71 poin persentase**
   - Kohort `2010-12` (885 pelanggan) memiliki retensi M+1 **36,61%** (324/885) dan frekuensi **9,40** invoice/pelanggan karena bulan pembukaan dataset mencampur pelanggan lama yang sudah menjadi pelanggan tetap.
   - Ketika `2010-12` dipisahkan, rata-rata retensi M+1 untuk 10 kohort matang 2011 (`2011-01` s.d. `2011-10`, 3.089 pelanggan) adalah **19,94%** (616/3.089).

3. **Retensi M+1 pembeli order pertama `<£300` tertinggal 7,75 poin persentase dari `≥£300`**
   - Gabungan `<£150` (796 pelanggan; **20,23%**) dan `£150–£300` (1.140 pelanggan; **19,30%**) menghasilkan **19,68%** retensi M+1 pada **1.936 pelanggan** (48,7% basis kohort matang).
   - Gabungan `£300–£600` (1.391 pelanggan; **27,03%**) dan `≥£600` (647 pelanggan; **28,28%**) menghasilkan **27,43%** retensi M+1 pada **2.038 pelanggan**.
   - Sebaliknya, selisih antar wilayah relatif kecil: `United Kingdom` **23,43%** (841/3.589) vs `International` **25,71%** (99/385; AOV £849,96). Nilai order pertama membedakan risiko retensi M+1 jauh lebih tajam daripada wilayah.

4. **Pendapatan terkonsentrasi di Champion; 285 pelanggan repeat masuk kategori At Risk**
   - Segmen **Champion** (802 pelanggan; 18,49% basis) menyumbang **60,60%** pendapatan bersih (**£5.400.582,67**; rata-rata 12,47 invoice).
   - Segmen **At Risk** terdiri dari **285 pelanggan** yang sudah terbukti repeat (rata-rata **4,24** invoice, retensi M+1 historis **36,49%**, pendapatan historis **£463.106,16**), namun tidak bertransaksi rata-rata **156,6 hari**.

## Rekomendasi operasional

| # | Pemilik | Aksi konkret | Ukuran & target | Tenggat |
|---|---|---|---|---|
| 1 | **Manajer CRM** | Terapkan alur onboarding 30 hari (pengingat hari ke-14 dan ke-28 pasca-order pertama, mis. kurasi ulang produk relevan atau paket bundel) khusus pelanggan baru dengan order pertama `<£300` (48,7% kohort matang). | Retensi M+1 kelompok `<£300` naik dari **19,68%** menjadi **≥23,0%** (diukur per kohort matang baru). | 2 siklus kohort (60 hari) |
| 2 | **Tim Lifecycle / Reaktivasi** | Jalankan kampanye *win-back* terpisah untuk **285 pelanggan At Risk** (pernah repeat ≥3×, pasif rata-rata 156,6 hari, nilai historis £463 ribu) dengan penawaran berbasis riwayat SKU terakhir mereka. | **≥15%** pelanggan At Risk (≥43 pelanggan) kembali bertransaksi positif. | 45 hari sejak peluncuran |
| 3 | **Analis Retensi & Akuisisi** | Pasang pemantauan bulanan retensi M+1 per kohort dengan ambang peringatan **<18%** (pada data 2011 akan menandai `2011-03` dan `2011-06` sejak bulan ke-2) dan wajibkan pemisahan kohort baru vs pelanggan tersensor kiri pada laporan manajemen. | Laporan kohort bulanan terbit konsisten beserta daftar pengecualian `<18%`. | Setiap hari kerja ke-5 mulai bulan depan |
