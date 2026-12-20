# Batas dan Keterbatasan

1. **Data berhenti di penetapan pemenang (`award`):** arsip ICW/OCP OCDS 2023 tidak memuat data pelaksanaan kontrak — tidak ada tanggal kirim aktual, OTIF, tingkat cacat, pemenuhan kuantitas, addendum nilai, maupun realisasi pembayaran. Proyek ini mengukur **konsentrasi nilai penetapan** sebagai indikator paparan gangguan pasokan, bukan kinerja pengiriman pemasok.
2. **Tidak ada klaim kausal atau tuduhan penyimpangan:** HHI tinggi dapat terjadi secara sah karena pasar oligopoli, spesifikasi teknis khusus, atau satu paket besar yang tidak dapat dipecah. Penyebabnya hanya dapat dipastikan melalui dokumen tender dan audit internal.
3. **Lingkup barang dan jasa (`goods` & `services`):** 56.025 penetapan konstruksi (`works`) dan proses perencanaan tanpa pemenang dikeluarkan dari analisis ini. Temuan tidak berlaku untuk sektor konstruksi.
4. **Pemasok dianonimkan dan disatukan menurut nama normalisasi:** penggabungan 7.121 ID mentah menjadi 6.654 kode kanonik `SUP-xxxxx` berbasis kesamaan nama setelah normalisasi spasi/kapitalisasi. Perubahan nama badan hukum atau afiliasi kepemilikan (grup perusahaan) tidak terlihat di sumber, sehingga konsentrasi efektif pada tingkat grup usaha bisa lebih tinggi.
5. **Pengecualian 4 baris dari penyebut konsentrasi (0,02%):** 1 penetapan multi-pemasok (Rp10,84 M, tanpa pemecahan nilai per pemasok) dan 3 penetapan tanpa `buyer_id` (Rp1,93 M) dipisahkan agar tidak mendistorsi HHI.
6. **Tanggal publikasi placeholder:** 48 baris memiliki `tender_datePublished` bertahun `1970` dan dikeluarkan dari perhitungan jeda publikasi ke penetapan (`days_pub_to_award`).
7. **Potongan satu tahun (2023):** tren multi-tahun belum tercakup; pembeli yang tampak tinggi di 2023 karena satu proyek besar bisa kembali rendah pada 2024.
