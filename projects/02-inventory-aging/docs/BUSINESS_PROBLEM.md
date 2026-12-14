# Masalah bisnis · SIMULASI

**Pengguna:** kepala gudang yang mengelola pengeluaran stok berbasis FEFO (*First Expired, First Out*) lintas zona suhu.

**Keputusan:** lot mana yang harus diprioritaskan keluar pada tanggal potret agar nilai stok mendekati kedaluwarsa (0–30 hari) tidak berubah menjadi penghapusan stok?

**Latar Indonesia (konteks saja, bukan data proyek):** laporan keuangan auditan PT Unilever Indonesia Tbk 2024 (Catatan 5, [bukti E02-01](../../../research/RESEARCH_SOURCES.md)) mencatat saldo provisi persediaan usang dan tidak laris Rp72.302 juta dengan penghapusbukuan 2024 sebesar Rp197.613 juta; pemberitaan BPK Jatim ([bukti E02-02](../../../research/RESEARCH_SOURCES.md)) mengutip akumulasi obat/BMHP kedaluwarsa Rp6,2 miliar di Jember (2016–2021). Proyek ini **tidak** menyimpulkan kondisi perusahaan atau instansi tersebut.

**Mengapa rata-rata stok saja menyesatkan:** pada potret simulasi 30 Juni 2026, porsi nilai berisiko seluruh gudang tampak moderat (5,50%), tetapi 89,29% nilai berisiko dan 99,12% nilai kedaluwarsa terkonsentrasi di satu zona (`Zona Chiller`). Tanpa pemisahan per zona dan per lot, prioritas pengiriman tidak tepat sasaran.

## Pertanyaan analitik

1. Berapa total nilai stok, nilai berisiko (0–30 hari), dan nilai kedaluwarsa (<0 hari, dipisahkan) pada tanggal potret terbaru?
2. Bagaimana tren mingguan nilai berisiko dan kedaluwarsa selama 12 potret tanpa menjumlahkan saldo lintas tanggal?
3. Di zona gudang, kategori produk, dan pemasok mana risiko kedaluwarsa paling terkonsentrasi?
4. Lot aktif mana yang harus masuk antrean prioritas FEFO dan mana yang harus segera dikarantina?
5. Bagaimana profil risiko gudang bila `Zona Chiller` dikeluarkan dari perhitungan?

## Kriteria keberhasilan

- Semua angka berasal dari simulasi deterministik (`seed = 202602`) yang dapat diulang dari nol dan terrekonsiliasi 0 selisih antara PostgreSQL, workbook, dan spesifikasi Looker.
- Kasus batas sisa umur simpan `−1`, `0`, `30`, `31` hari, lot bersaldo nol (`qty = 0`), dan uji negatif FK/CHECK lulus otomatis.
- Label **SIMULASI** tertulis jelas di setiap artefak.
