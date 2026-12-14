# Batas analisis · SIMULASI

1. **Data simulasi, bukan observasi nyata:** seluruh 1.409 baris dibangkitkan oleh generator Python deterministik (`seed = 202602`). Angka tidak merepresentasikan perusahaan, distributor, atau rumah sakit mana pun di Indonesia.
2. **Tidak ada klaim kausal operasional:** tingginya penumpukan di `Zona Chiller` adalah konsekuensi mekanisme generator (masa simpan lebih pendek + simulasi penyimpangan urutan picking), bukan temuan audit lapangan.
3. **Biaya tidak lengkap:** model hanya memakai `unit_cost_idr` sebagai nilai persediaan; belum mencakup biaya pemusnahan (*disposal fee*), diskon cuci gudang (*markdown*), biaya penyimpanan dingin, atau margin penjualan.
4. **Sifat semi-aditif:** saldo stok tidak boleh dijumlah lintas tanggal `as_of`. Pengguna Looker Studio atau pivot wajib memfilter satu tanggal potret saat membaca total unit atau total rupiah.
5. **Tidak ada proyeksi permintaan:** model memotret saldo mingguan dan sisa umur simpan, bukan meramalkan kecepatan jual (*sell-through*) per SKU untuk 30 hari ke depan.
