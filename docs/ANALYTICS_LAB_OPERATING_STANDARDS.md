# Aldy Analytics Lab | Pedoman kerja

Audit 14 Desember 2026. Spesifikasi pemilik mengikat; panduan di bawah ini metode, bukan otorisasi baru.

* [Superpowers 7.1.0](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills): rumuskan keputusan dan alternatif sebelum desain, rencanakan satu perubahan teruji per langkah. Pemilik tunggal tiap proyek, tinjau kecocokan spesifikasi sebelum mutu kode. Uji kasus batas gagal dahulu, implementasi minimum, rapikan, jalankan kembali. Jika gagal, reproduksi dan telusuri titik pertama yang berbeda sebelum perbaikan. Minta pemeriksaan mandiri dan catat perintah, hasil serta batas verifikasi terbaru sebelum menyatakan lulus.
* [Karpathy](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/CLAUDE.md): nyatakan asumsi, pilih solusi paling sederhana, ubah hanya bagian terkait dan ukur keberhasilan. Jika keputusan berdampak pada privasi, biaya atau makna data belum ditentukan, jangan menebak.
* [ECC](https://github.com/affaan-m/ECC/tree/4adeee6732a12d1540f49a4d50a38ce8c97f9a53/skills): deep-research dan market-research untuk memisahkan pertanyaan, sumber primer, triangulasi dan keterbatasan. Agentic engineering: kriteria penerimaan dahulu. Data-scraper-agent: ambil hanya prinsip provenance, struktur dan deduplikasi; akses data via unduhan atau API resmi yang diizinkan. X API opsional, tanpa pengumpulan apabila tidak ada otorisasi. Dokumentasi resmi terbaru mengalahkan contoh plugin. PostgreSQL: kunci dan constraint eksplisit, tipe sesuai unit, indeks berdasar pola akses, perubahan bertahap dan uji pemulihan di DB terisolasi. Verification-loop: build, tipe, lint, tes, tinjau keamanan publikasi dan diff. Tidak memasang infrastruktur contoh.

## Batas lingkungan dan akses

Metode di atas diadopsi lokal, bukan instalasi global. CLI dan plugin Superpowers tidak dimuat di sesi audit. CLAUDE.md eksternal tidak dimuat otomatis. Gunakan sesi Devin terpisah. Jangan gunakan database proyek lain. Kaggle diperbolehkan dengan lisensi yang sesuai; Colab opsional.

Sebelum publikasi, periksa seluruh tab, ekspor dan metadata termasuk kolom tersembunyi. Pisahkan raw terbatas dari dokumen penonton. Hanya lapisan yang aman boleh memakai kredensial pemilik laporan. Periksa hak Viewer dan buka tautan tanpa login. Jaga privasi repo portofolio; integrasi Astro melalui cabang dan PR, tanpa merge/deploy sebelum otorisasi. Video besar di luar Git.
