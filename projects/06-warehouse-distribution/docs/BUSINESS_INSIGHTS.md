# Temuan Bisnis & Rekomendasi — Project 06

Seluruh angka keluar langsung dari kueri PostgreSQL `05-sql/analytical_queries.sql` (`06-analytics/analysis/*.csv`).

## 1. Temuan Utama

### Temuan 1 — Seperempat gelombang menyedot 40,82% kunjungan lokasi, dan trennya memburuk di Oktober
- Dari **1.568 gelombang**, sebanyak **386 gelombang (24,62%)** mengunjungi **≥18 lokasi unik** per gelombang.
- Kelompok ini menyerap **7.700 dari 18.865 pasangan wave-lokasi (40,82%)** — terdiri dari pita `18-19 lokasi` (184 gelombang; 3.403 kunjungan; intensitas 1,30) dan `>=20 lokasi` (202 gelombang; 4.297 kunjungan; intensitas 1,13).
- Sebagai perbandingan, pita `2-5 lokasi` mencapai intensitas **6,67 unit/lokasi** dan pita `1 lokasi` mencapai **21,33 unit/lokasi**.
- Proporsi gelombang ≥18 lokasi melonjak dari **20,71%** di September (180/869 gelombang; rata-rata 10,73 lokasi/gelombang; intensitas 2,18) menjadi **29,47%** di Oktober (206/699 gelombang; rata-rata 13,65 lokasi/gelombang; intensitas turun ke 1,69).
- Pada level mingguan, porsi gelombang ≥18 lokasi naik konsisten dari **8,51%** (minggu 28 Agu) dan **14,48%** (minggu 4 Sep) ke **34,48%** (minggu 9 Okt) dan **35,00%** (minggu 16 Okt).
- **Pengecualian ekstrem:** 9 gelombang mengunjungi **24 lokasi unik untuk 24 unit** (intensitas tepat **1,00 unit/lokasi**, melintasi 6–9 lorong), dipimpin gelombang `42467` (24 lokasi, 9 lorong, 2 operator).

### Temuan 2 — 92,96% unit dari lokasi tanpa koordinat berasal dari satu lokasi (`RC-01`)
- Sebanyak **1.818 unit (4,99%)** diambil dari **6 lokasi** yang tidak terdaftar pada `Storage_Location.csv`.
- Satu lokasi, **`RC-01`**, menyumbang **1.690 unit (92,96%)** yang tersebar di **266 gelombang** dan **61 produk**. Bersama `RC-05` (89 unit) dan `RC-04` (35 unit), awalan zona `RC` mencakup **99,78%** (1.814 unit) dari seluruh unit tanpa koordinat.
- Produk kelas **C** memiliki porsi lokasi tak terpetakan tertinggi (**8,52%**, 850 dari 9.975 unit), dibanding kelas B (4,58%) dan kelas A (2,86%).

### Temuan 3 — Ketidakseimbangan penugasan gelombang berat antar operator & selisih pesanan
- Tiga operator bervolume terbesar (`Operator_1` 320 gelombang, `Operator_3` 309, `Operator_8` 278) mencatat porsi gelombang ≥18 lokasi di kisaran **23,38%–25,89%**.
- Sebaliknya, operator bervolume lebih kecil menanggung porsi gelombang berat jauh lebih tinggi: **`Operator_5` 32,00%** (40/125 gelombang; rata-rata 13,19 lokasi), `Operator_9` 37,50% (9/24), `Operator_10` 38,89% (7/18), dan `Operator_11` 42,86% (6/14).
- Pada rekonsiliasi `Customer_Order` di grain gelombang, **1.360 gelombang (86,73%)** cocok persis (`picked = ordered`), sementara **208 gelombang (13,27%)** mencatat `picked < ordered` dengan selisih bersih **-1.306 unit** (4.392 diambil vs 5.698 dipesan).

## 2. Rekomendasi Operasional

| # | Pemilik | Tindakan Konkret | Target Terukur | Tenggat |
|---|---|---|---|---|
| 1 | **Supervisor picking** | Terapkan batas lunak **≤17 lokasi unik per gelombang** dengan mengelompokkan pesanan berdasarkan kedekatan lorong (`aisle_code`) sebelum rilis gelombang, dimulai dari pola gelombang 23–24 lokasi. | Porsi gelombang ≥18 lokasi turun dari **29,47%** (Okt) menjadi **≤15%**; intensitas naik dari **1,69** ke **≥2,10 unit/lokasi**. | 30 hari |
| 2 | **Admin WMS & data master** | Daftarkan koordinat (`x, y, z`) untuk 6 lokasi tak terpetakan ke tabel master lokasi, prioritas **`RC-01`** (1.690 unit), `RC-05` (89), dan `RC-04` (35), serta aktifkan validasi spasi pada input kode lokasi. | Unit tanpa koordinat turun dari **1.818 (4,99%)** menjadi **0 (0%)**. | 14 hari |
| 3 | **Perencana shift** | Ratakan alokasi gelombang ≥18 lokasi antar operator pada penjadwalan harian dan lakukan audit stok/pembatalan atas 208 gelombang dengan `picked < ordered` (-1.306 unit). | Selisih porsi gelombang berat antar operator ≤5 poin persentase dari rata-rata; 100% dari 208 gelombang berselisih memiliki kode alasan. | 30 hari |
