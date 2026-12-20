# Masalah Bisnis

## Keputusan yang didukung
Menentukan **kohort pelanggan dan kelompok nilai order pertama** mana yang paling mendesak diprioritaskan dalam program retensi CRM 30 hari pertama dan kampanye win-back.

## Pembaca utama
Manajer CRM dan tim retensi pelanggan pada bisnis ritel online multi-transaksi.

## Mengapa penting
Dari **4.338 pelanggan teridentifikasi** pada dataset UCI Online Retail (2010-12 s.d. 2011-12), rata-rata retensi bulan berikutnya (M+1) pada **3.974 pelanggan kohort matang** hanya **23,65%** (940 pelanggan kembali di M+1). Bila kohort Desember 2010 yang tersensor kiri dikeluarkan, rata-rata retensi M+1 kohort 2011 turun menjadi **19,94%** (616 dari 3.089 pelanggan). Menjalankan insentif retensi secara merata ke seluruh basis pelanggan memboroskan anggaran pada kelompok yang sudah tinggi retensinya sekaligus melewatkan kelompok berisiko tinggi.

## Pertanyaan analitik
1. Kohort bulan akuisisi mana yang memiliki retensi M+1 terendah di antara kohort matang (2010-12 s.d. 2011-10)?
2. Apakah tingkat retensi M+1 berbeda nyata antar kelompok nilai order pertama (`<£150`, `£150–£300`, `£300–£600`, `≥£600`) dan antar wilayah (`United Kingdom` vs `International`)?
3. Segmen RFM mana yang menyumbang porsi pendapatan terbesar, dan berapa banyak pelanggan repeat yang kini pasif (*At Risk*)?
4. Seberapa besar pengaruh sensor kiri pada Desember 2010 dan bulan parsial Desember 2011 terhadap angka retensi utama?

## Ruang lingkup & batas keputusan
- Kelas data: **observasi** (UCI Online Retail, CC BY 4.0, ritel online Inggris 2010–2011). Bukan data Indonesia; bukan simulasi.
- Analisis mengukur konsentrasi retensi rendah per kohort, tier order pertama, wilayah, dan segmen RFM. Data tidak berisi kanal akuisisi, promo, atau alasan berhenti, sehingga tidak digunakan untuk klaim kausal.
