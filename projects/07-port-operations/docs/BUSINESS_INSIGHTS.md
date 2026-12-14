# Temuan Bisnis & Rekomendasi — Project 07 (Operasi Pelabuhan)

Seluruh angka di bawah keluar langsung dari kueri SQL `05-sql/analytical_queries.sql` dan tersimpan di `06-analytics/analysis/*.csv`. Data ini bersifat **observasi** sehingga menunjukkan *di mana* tekanan waktu sandar terkonsentrasi, bukan membuktikan penyebab teknis operasionalnya.

## 1. Temuan Utama

### A. Tekanan waktu sandar Indonesia terkonsentrasi di curah kering dan curah cair
- Pada **2023-S2**, median waktu di pelabuhan Indonesia untuk `All ships` adalah **1,27 hari (30,38 jam)** — menempati peringkat **ke-5 terlama dari 22 negara** (setelah Australia 1,55 hari, AS 1,51 hari, Rusia 1,48 hari, dan Kroasia 1,33 hari). Angka ini **1,28×** median dunia (**0,99 hari**) dan **1,75×** Singapura (**0,73 hari**).
- **Curah cair (`Liquid bulk carriers`)** mencatat tekanan gabungan volume dan waktu paling tajam: kunjungan Indonesia melonjak **+88,7%** dari **7.124** (2018-S1) menjadi **13.444** (2023-S2; +3,22% YoY), sementara median waktunya bertahan di **1,34 hari (32,05 jam)** — **peringkat #2 terlama dari 22 negara** (hanya di bawah AS 1,73 hari), **1,36×** dunia (0,98 hari) dan **2,13×** Singapura (0,63 hari).
- **Curah kering (`Dry bulk carriers`)** adalah segmen dengan durasi terlama di Indonesia: **2,58 hari (62,00 jam)** untuk **6.339** kunjungan pada 2023-S2 (+29,3% vs 2018-S1; +7,17% YoY). Meskipun membaik dari puncak **3,92 hari** (2019-S1), durasinya masih **1,24×** dunia (2,08 hari) dan **2,58×** Singapura (1,00 hari), serta masuk **10 besar terlama** dari seluruh kombinasi negara × jenis kapal di 22 negara (posisi #10; #1 adalah Filipina Dry bulk 4,78 hari).

### B. Kontainer membaik, tetapi masih lebih lama dari pembanding meski kapalnya jauh lebih kecil
- Kunjungan `Container ships` Indonesia tumbuh **+27,4%** dari **6.608** (2018-S1) menjadi **8.419** (2023-S2), sementara median waktunya turun dari **1,06 hari** ke **0,96 hari (22,98 jam)** — titik terendah sepanjang 12 semester.
- Namun, rata-rata kapasitas kapal kontainer Indonesia pada 2023-S2 hanya **1.278 TEU** (maks **9.365 TEU**), jauh lebih kecil dibandingkan Singapura (**5.382 TEU**, maks **24.116 TEU**) dan Tiongkok (**4.648 TEU**, maks **24.116 TEU**). Dengan kapal lebih kecil, waktu sandar kontainer Indonesia tetap **1,34×** dunia (0,71 hari), **1,57×** Tiongkok (0,61 hari), dan **1,12×** Singapura (0,86 hari).

### C. Pertumbuhan volume tertinggi di segmen energi dan curah umum
- Sepanjang 2018-S1 s.d. 2023-S2, kunjungan `All ships` Indonesia naik **+38,5%** (**73.549 → 101.886**; total kumulatif **1.070.979**). Selain `Liquid bulk` (+88,7%), lonjakan terjadi pada `LNG carriers` (**+125,3%**, 87 → 196 kunjungan; median **1,42 hari** / 34,11 jam; ukuran rata-rata 94.351 GT), `LPG carriers` (**+59,2%**, 1.339 → 2.131; median **1,08 hari**, setara Singapura 1,07 hari), dan `Dry breakbulk` (**+49,8%**, 6.925 → 10.373; +8,49% YoY; median **1,14 hari**).

## 2. Rekomendasi Operasional (Pemilik + Ukuran + Tenggat)

1. **Kepala Operasi Terminal Curah Cair (`Liquid bulk`):**
   - **Tindakan:** Audit utilisasi tambatan, antrean kapal, dan laju pemompaan pada terminal curah cair utama yang menangani **13.444** kunjungan/semester (tumbuh **+88,7%** sejak 2018-S1) menggunakan log pelabuhan internal per dermaga.
   - **Ukuran keberhasilan:** Menurunkan median waktu sandar `Liquid bulk` dari **1,34 hari** menuju **≤1,10 hari** (setara benchmark Tiongkok 2023-S2).
   - **Tenggat:** Audit selesai dalam **90 hari**; target penurunan terukur dalam **2 semester**.

2. **Kepala Operasi Terminal Curah Kering (`Dry bulk`):**
   - **Tindakan:** Tinjau jendela sandar, ketersediaan alat bongkar muat, dan waktu tunggu tambatan pada segmen `Dry bulk` (**6.339** kunjungan, **2,58 hari** / 62 jam).
   - **Ukuran keberhasilan:** Mempertahankan tren perbaikan dari puncak 3,92 hari (2019-S1) menuju **≤2,08 hari** (median dunia 2023-S2).
   - **Tenggat:** Evaluasi kuartalan selama **12 bulan**.

3. **Tim Perencanaan Jaringan Pelabuhan (Seluruh Segmen):**
   - **Tindakan:** Pasang peringatan dini semesteran berbasis rasio `median_days / world_median_days > 1,25×` pada segmen dengan volume ≥150 kunjungan/semester. Pada 2023-S2, aturan ini langsung menandai 3 segmen Indonesia: `Liquid bulk` (**1,36×**), `Container` (**1,34×**), dan `LNG` (**1,27×**), dengan `Dry bulk` di ambang batas (**1,24×**).
   - **Ukuran keberhasilan:** Seluruh segmen bervolume tinggi terpantau dalam satu dasbor dan ditindaklanjuti ke pelabuhan spesifik pada setiap rilis UNCTADstat.
   - **Tenggat:** Aktif sebelum rilis semesteran berikutnya (**≤30 hari**).
