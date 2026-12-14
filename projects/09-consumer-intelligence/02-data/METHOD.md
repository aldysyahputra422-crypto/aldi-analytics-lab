# Cakupan dan audit

[Consumer Financial Protection Bureau, Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) · CC0 menurut metadata API · [kamus sumber](https://cfpb.github.io/api/ccdb/fields.html) · [D09-01: URL ekstraksi dan hash](../../../research/DATASET_FEASIBILITY.json).

CSV diambil 14 Desember 2026. Batas inklusif UTC 1 Januari–31 Desember 2024 pada `Date received`, kategori `Prepaid card` dan `Money transfer, virtual currency, or money service`. Hanya aduan terpublikasi dalam ekstrak. Berkas raw 6.270.647 byte tetap privat dan tidak ikut Git. Hasil tidak mencakup teks narasi. [Profil](profile.csv) mencatat nilai unik non-null dan kosong per kolom.

|Kolom|Tipe / arti|Pemeriksaan dan keputusan|
|---|---|---|
|Complaint ID|Teks pengenal|23.074 unik, tidak ada null. Dihapus sebelum publikasi.|
|Date received|Timestamp UTC penerimaan|23.058 waktu berbeda. Bukan kunci. Gunakan tanggal awal bulan.|
|Date sent to company|Timestamp UTC penerusan|Jeda kalender 0–283 hari, median 0. Tidak dipotong dan tidak digunakan untuk menilai kecepatan respons.|
|Product, Sub-product|Kategori produk dan subproduk|2 produk, 12 subproduk. Hanya tingkat produk digunakan.|
|Issue, Sub-issue|Kategori masalah dan rincian|21 isu lengkap; 17.371 rincian kosong. Jangan isi rincian dari perkiraan.|
|Company, Company public response|Nama badan dan pernyataan publik|Dikecualikan dari analisis, bukan ukuran ketepatan.|
|State, ZIP code, Tags|Kode wilayah dan penanda|Tidak dipakai atau dipublikasikan. Kode pos diperlakukan sebagai teks.|
|Submitted via|Kanal|4 nilai, di luar pertanyaan.|
|Timely response?|Status biner CFPB|Yes → tepat waktu, No → terlambat. Tidak menyimpulkan menit atau jam keterlambatan.|
|Company response to consumer|Kategori hasil akhir|4 nilai; hitung Closed with monetary relief. Bukan jumlah uang. Status akhir Untimely response bukan padanan seluruh respons bertanda No.|

## Log dan rekonsiliasi

Tidak ada duplikat penuh dengan atau tanpa ID, tidak ada tanggal tidak valid, dan lima kolom analitik lengkap. Semua 23.074 baris dipertahankan. Label isu dicek terhadap spasi tepi, bukan diterjemahkan atau diubah. Validasi dua produk, respons biner, dan empat hasil akhir dilakukan sebelum agregasi. Tidak ada penggabungan mata uang atau konversi nilai moneter.

Setiap aduan menambah satu ke `complaints`, nol atau satu ke `late` dan `monetary`. Contoh: `No` menjadi 1 pada `late`; `Yes` menjadi 0. Dua ukuran terakhir dapat beririsan. Pengelompokan lima atribut analitik membentuk 260 grup bulan × produk × isu. Dari 22 pasangan produk–isu yang pernah muncul, empat kombinasi bulan dengan pasangan tersebut tidak teramati; tidak diisi. Jumlah aduan setelah transformasi tetap 23.074.

**1NF.** Setiap nilai agregat atomik, satu baris per kunci natural. **2NF.** Ukuran bergantung pada seluruh kunci. Kode dan label tidak disimpan bersama dalam fakta; dua pemetaan satu-ke-satu kode ke label menjadi tabel referensi terpisah. **3NF.** Tidak ada ketergantungan transitif nonkunci yang disyaratkan proses. `Unexpected or other fees` muncul di kedua produk, sehingga isu tidak menentukan produk. Kedua FK wajib, tiap dimensi dapat memiliki nol sampai banyak fakta. Hubungan banyak-ke-banyak antarproduk dan isu ditangani fakta bulanan. `timely` hanya dihitung di view. Hasil join sama persis dengan input aman.
