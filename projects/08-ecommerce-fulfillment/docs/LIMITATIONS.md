# Batas Analisis · Project 08

1. **Tidak ada data penyebab operasional.** Dataset publik Olist tidak menyediakan nama kurir, nomor resi, jumlah percobaan antar, lokasi hub transit, atau alasan pembatalan. Analisis ini mengidentifikasi *kapan* dan *di mana* keterlambatan menumpuk, bukan membuktikan penyebab kausalnya.
2. **Tanggal estimasi bukan SLA kontrak.** `order_estimated_delivery_date` adalah janji estimasi yang ditampilkan ke pelanggan saat checkout, bukan kontrak formal kurir.
3. **Bukan konteks Indonesia.** Seluruh data berasal dari transaksi e-commerce Brasil tahun 2017; temuan geografis tidak dapat digeneralisasi ke jaringan logistik Indonesia tanpa data lokal.
4. **Anomali urutan timestamp sumber.** Terdapat 19 pesanan dengan `delivered < carrier` dan 84 pesanan dengan `carrier < approved` pada timestamp asli; semua dipertahankan dengan flag anomali (`carrier_after_delivered`, `approved_after_carrier`) tanpa imputasi.
5. **Pesanan `delivered` tanpa tanggal terima.** Dua pesanan berstatus `delivered` tidak memiliki `delivered_date` (`2d1e2d5bf4dc7227b3bfebb81328c15f`, `f5dd62b788049ad9fc0526e3ad11a097`) sehingga dikecualikan dari penyebut SLA (`delivered_eval_flag = 0`).
6. **Lingkup 2017.** Tahun 2016 (329 baris) dan 2018 (54.011 baris, berakhir Oktober) tidak dimasukkan agar perbandingan kuartal Q1–Q4 adil dalam satu tahun kalender penuh.
