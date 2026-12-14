# Batasan

1. **Bukan penyebab kegagalan.** UCI SECOM hanya mencatat waktu uji dan hasil lolos/gagal (`-1`/`1`). Tidak ada nama mesin, lini, operator, nomor batch, jenis cacat, atau catatan kalibrasi. Analisis menjawab *kapan* kegagalan naik, bukan *mengapa*.
2. **590 sinyal sensor dikecualikan.** Berkas `secom.data` berisi 590 kolom numerik tanpa nama, satuan, atau pemetaan proses. Memakainya untuk analisis akar masalah akan menuntut penamaan atau asumsi yang tidak ada di sumber.
3. **Bukan data pabrik Indonesia dan bukan OEE.** Dataset berasal dari lini manufaktur semikonduktor tahun 2008. Proyek ini tidak menghitung OEE, availability, performance, downtime, atau biaya scrap, dan tidak mencerminkan kinerja industri Indonesia.
4. **Cakupan singkat dan 2 minggu parsial.** Data hanya mencakup 91 hari kalender (86 hari aktif, 14 minggu ISO). `2008-W29` hanya 2 hari (`n=13`) dan `2008-W42` hanya 5 hari (`n=94`), sehingga kedua ujung tidak dapat dibandingkan langsung dengan minggu penuh.
5. **Cap waktu berulang tanpa ID unit.** Sebanyak 32 cap waktu muncul lebih dari sekali (65 baris), termasuk 3 cap waktu dengan label campuran (`-1` dan `1`). Karena tidak ada pengenal wafer/lot, urutan baris berkas (`source_row`) dipakai sebagai kunci pengganti dan baris berulang tetap dipertahankan dengan penanda `duplicate_ts_flag = 1`.
6. **Jendela shift 8 jam adalah klasifikasi waktu operasional.** Dataset tidak menyediakan jadwal shift pabrik asli; pembagian `Malam (00-07)`, `Pagi (08-15)`, `Sore (16-23)` merupakan pengelompokan jam lokal pada cap waktu sumber.
7. **Periode historis 2008.** Pola stabilitas dan ambang 3-sigma baseline (`3,07%`) berlaku untuk periode rekaman ini dan harus dikalibrasi ulang saat diterapkan ke lini aktif.
