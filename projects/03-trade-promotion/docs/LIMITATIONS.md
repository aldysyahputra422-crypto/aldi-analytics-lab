# Batasan Analisis · Project 03 (SIMULASI)

1. **Data simulasi, bukan observasi ritel nyata.** Seluruh 1.680 baris transaksi dibangkitkan secara deterministik oleh `run.py` (`seed = 202603`). Angka tidak mewakili perusahaan FMCG mana pun; hasil hanya valid untuk menguji logika impas margin dan pipeline analitik.
2. **Pembanding hari setara bukan uji kausal.** Baseline dihitung dari rata-rata hari tanpa promo untuk `(sku_code, iso_weekday)` yang sama. Metode ini deskriptif dan tidak memisahkan efek tren musiman, cuaca, atau promo kompetitor.
3. **Tanpa efek lintas-SKU dan lintas-waktu.** Model belum memasukkan kanibalisasi (pembeli berpindah dari SKU reguler ke SKU promo), *pantry loading* (penurunan penjualan pasca-promo karena konsumen menimbun), maupun *halo effect* pada kategori lain.
4. **Hanya margin kotor unit.** Biaya tetap promosi (sewa Endcap, cetak Flyer, POSM, rabat dagang *off-invoice*) tidak dimasukkan ke dalam margin kotor harian; bila dimasukkan, ambang volume impas nyata akan lebih tinggi.
5. **Satu harga & satu biaya per SKU.** Dalam 12 minggu simulasi, `list_price` dan `cost` dianggap konstan per SKU tanpa perubahan HPP bahan baku atau variasi harga antar-kanal (minimarket vs hipermarket).
