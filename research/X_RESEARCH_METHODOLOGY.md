# X_RESEARCH_METHODOLOGY.md

Status: pengumpulan X DIBLOKIR. Nol posting, nol akun, nol identifier X dikumpulkan. Pemeriksaan 2026-12-14.

## Mengapa diblokir
- Tidak ada kredensial X API di lingkungan kerja.
- X Terms of Service (berlaku 2026-10-09) melarang crawling/scraping tanpa izin tertulis.
- Pengguna menyetujui sumber lain ("data bs ambil dr kaggle atau lainnya ga harus X").

## Kebijakan resmi X yang berlaku (dibaca, tidak diuji)
- Model harga: bayar per pemakaian berbasis kredit, tanpa langganan. Posts: Read USD 0,005/resource; User: Read USD 0,010/resource; batas 3 juta Post reads per siklus bulanan.
- Recent search (GET /2/tweets/search/recent): 7 hari terakhir, 450 permintaan/15 menit per app, maks 100 hasil, kueri 512 karakter.
- Full-archive search (GET /2/tweets/search/all): pay-per-use dan Enterprise, 300/15 menit, 1/detik, maks 500 hasil.
- Developer Agreement (diperbarui 2026-04-27): larangan redistribusi, larangan menurunkan informasi non-publik pengguna, larangan melatih foundation model, kewajiban hapus saat berakhir.
- Developer Policy: redistribusi hanya ID (maks 1,5 juta Post ID/entitas/30 hari); pencocokan identitas off-X dibatasi.
- Perkiraan biaya bila kelak diizinkan (hitungan sendiri dari tarif di atas): membaca 5.000 posting + 200 profil sekitar USD 27. Tarif dapat berubah.

## Metode pengganti
- Sumber: CFPB Consumer Complaint Database (resmi, CC0), hanya kolom terstruktur.
- Filter reproduksibel: Date received 2024-01-01..2024-12-31; Product = Money transfer, virtual currency, or money service + Prepaid card; format CSV.
- Unit analisis: satu pengaduan. Bukan akun unik; target 200 pengguna X tidak berlaku dan tidak diklaim.
- Privasi: tanpa narasi; ZIP code dibuang; Complaint ID diganti kunci surogat; publikasi hanya agregat.
- Data ini TIDAK boleh diberi label data X.
