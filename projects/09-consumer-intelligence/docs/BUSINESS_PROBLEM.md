# Masalah bisnis

**Pengguna:** analis pengawasan di regulator pembayaran yang memantau ratusan penyedia jasa sekaligus.

**Keputusan:** perusahaan, produk dan isu mana yang perlu diaudit lebih dulu agar respons aduan tidak terlambat?

**Mengapa volume saja menyesatkan:** antrean biasanya diurutkan dari jumlah aduan terbanyak. Pada data ini, kategori transfer uang memiliki aduan terbanyak (16.751) tetapi proporsi terlambatnya 2,30%. Kartu prabayar hanya 6.323 aduan, tetapi proporsi terlambatnya 6,91% dan menyumbang 437 dari 823 keterlambatan.

## Pertanyaan analitik

1. Berapa proporsi aduan yang direspons terlambat, dan bagaimana trennya per bulan?
2. Produk, sub-produk dan isu mana yang menyumbang keterlambatan terbanyak, dihitung dengan penyebutnya?
3. Apakah keterlambatan tersebar merata antarperusahaan, atau terkonsentrasi?
4. Seberapa sering aduan berakhir dengan ganti rugi, dan bagaimana kaitannya dengan isu?
5. Apakah kanal pengajuan atau wilayah berhubungan dengan keterlambatan?
6. Apakah pola kategori tetap bertahan bila perusahaan pencilan dikeluarkan?

## Kriteria keberhasilan

- Setiap angka dapat ditelusuri dari dashboard ke Sheet, PostgreSQL, lalu CSV sumber.
- Rekomendasi menyebut siapa yang bertindak, apa yang diaudit dan cara mengukurnya.
- Tidak ada klaim penyebab yang tidak didukung data.
