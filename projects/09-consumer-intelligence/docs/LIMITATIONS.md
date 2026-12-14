# Batas dan pilihan privasi

## Batas data

- **Bukan sampel acak.** CFPB hanya menerbitkan aduan yang memenuhi kriterianya. Hasil tidak menggambarkan semua nasabah atau transaksi.
- **Aduan, bukan nasabah.** Satu nasabah bisa mengirim beberapa aduan. Tidak ada penyebut jumlah pengguna atau transaksi, jadi tidak ada "tingkat aduan".
- **Terlambat adalah status biner.** Tidak ada durasi keterlambatan. `days_to_company` bukan waktu respons.
- **Ganti rugi uang adalah hitungan aduan**, bukan nilai uang.
- **Dua kategori produk saja**, tahun 2024 saja. Tidak mewakili kartu kredit, rekening bank, atau tahun lain.
- **Snapshot.** CFPB dapat memperbarui data setelah tanggal pengambilan; hash di D09-01 menandai versi yang dipakai.
- **Kelompok kecil.** Kanal pos (140), wilayah Territory (39) dan Military mail (13) terlalu kecil untuk kesimpulan.
- **Tidak berlaku untuk Indonesia.** Regulasi, batas waktu dan perilaku pengaduan berbeda.
- **Tidak ada inferensi sebab.** Analisis menunjukkan di mana keterlambatan terkonsentrasi, bukan mengapa.

## Pilihan privasi

|Data|Keputusan|Alasan|
|---|---|---|
|ZIP code|Dihapus dari semua lapisan publik|Mempersempit lokasi pengadu|
|Narasi aduan|Tidak diambil|Teks bebas berisiko memuat data pribadi|
|Complaint ID|Dipertahankan|Kunci grain dan rekonsiliasi. Sudah diterbitkan CFPB dan dapat dicari di situsnya, tetapi tidak memuat identitas pengadu. Rekomendasi awal riset (D09-01) untuk menggantinya dengan kunci surogat dibatalkan agar rekonsiliasi lintas lapisan tetap bisa ditelusuri ke CFPB.|
|Nama perusahaan|Dipertahankan|Diterbitkan CFPB; badan usaha, bukan orang.|
|Negara bagian|Dipertahankan|Tingkat agregasi kasar.|

## Batas teknis

- Looker Studio membaca Google Sheet dengan kredensial pemilik. Perubahan pada Sheet langsung terlihat di dashboard.
- Ekspor XLSX lokal dibangun dengan rumus tanpa nilai cache; verifikasi baris dilakukan pada ekspor dari Google Sheets.
- Pilihan filter terbawa saat pindah halaman (diuji: filter produk di halaman 1 tetap aktif di halaman 4). Tekan Reset untuk kembali ke seluruh data.
