# Temuan & Rekomendasi Bisnis · Project 03 (SIMULASI)

> **Catatan kelas data:** seluruh angka berasal dari simulasi deterministik `run.py` (`seed = 202603`, 1.680 SKU-hari). Pembanding hari setara tanpa promo bersifat deskriptif, bukan uplift kausal.

## Ringkasan eksekutif
- Selama 12 minggu (5 Jan–29 Mar 2026), portofolio 20 SKU menghasilkan pendapatan bersih **Rp1.959.452.600** dan margin kotor **Rp486.801.300** (**24,84%**), dengan total nilai diskon **Rp119.285.400** (diskon efektif **5,74%**).
- Dari **504 SKU-hari promo**, hanya **100 hari (19,84%)** yang mencapai impas margin kotor, sedangkan **404 hari (80,16%)** mengikis margin dibanding hari setara tanpa promo. Total selisih margin promo mencapai **−Rp46.944.233**.

## Temuan terukur

### 1. Deep Cut 20% menyumbang 89,0% pengikisan margin promo
| Mekanik | SKU-hari | Unit | Margin kotor | Margin % | Selisih vs setara | Hari margin negatif | Capai impas |
|---|---:|---:|---:|---:|---:|---:|---:|
| Regular (0%) | 1.176 | 41.320 | Rp343.370.900 | 28,28% | Rp0 | 0 | — |
| TPR 10% | 252 | 12.362 | Rp116.517.500 | 32,02% | −Rp5.167.914 | 0 | 34,13% (86/252) |
| Deep Cut 20% | 252 | 16.393 | Rp26.912.900 | 7,05% | **−Rp41.776.319** | **105** | 5,56% (14/252) |

Pada Deep Cut 20%, volume unit memang naik **+78,5%** dibanding baseline (16.393 vs 9.181 unit), namun **94,44%** hari promo tetap mengalami pengikisan margin.

### 2. Lima SKU margin rendah (<20%) rugi di setiap unit saat diskon 20%
Lima SKU dengan margin dasar 15%–18% (`SKU-19`, `SKU-14`, `SKU-12`, `SKU-07`, `SKU-02`) memiliki harga bersih di bawah biaya pokok (`net_price < cost`) pada diskon 20%:
- Mencetak **105 SKU-hari margin unit negatif** (`−Rp400` s.d. `−Rp1.600` per unit).
- Total margin kotor negatif **−Rp5.272.600** (rugi langsung) dan selisih margin vs hari setara **−Rp24.691.500**, atau **52,6% dari seluruh pengikisan margin promo**.
- Secara matematis, tidak ada volume penjualan berapa pun yang dapat mencapai impas saat margin unit negatif.

### 3. SKU margin sedang (20–32%) butuh lonjakan volume 3,21×–7,50× pada diskon 20%
Tujuh SKU margin sedang (margin dasar 24%–30%) membutuhkan kelipatan volume impas **3,21× hingga 7,50×** saat diskon 20%. Dalam simulasi, tidak satu pun dari **91 SKU-hari** segmen ini yang mencapai impas (0,0%), mengikis margin sebesar **−Rp14.559.619**.

### 4. Satu-satunya segmen positif: TPR 10% pada SKU margin tinggi (≥32%)
Pada 8 SKU margin tinggi (margin dasar 35%–45%), diskon 10% hanya membutuhkan kelipatan impas **1,29×–1,40×**. Segmen ini (`140` SKU-hari) mencetak selisih margin positif **+Rp433.213** dengan tingkat impas **50,71%** (`71/140`).

### 5. Volume nol terjadi pada 42 SKU-hari (14 di antaranya saat promo aktif)
Terdapat **42 SKU-hari** dengan `units = 0` (`2,50%` dari 1.680 baris): 28 hari reguler, 8 hari TPR 10%, dan 6 hari Deep Cut 20% — yang menyumbang selisih margin −Rp5.039.217 pada hari promo tanpa penjualan.

## Rekomendasi prioritas

| # | Pemilik | Tindakan konkret | Ukuran keberhasilan | Tenggat |
|---|---|---|---|---|
| 1 | **Manajer Trade Marketing** | Blokir mekanik diskon ≥20% untuk seluruh SKU dengan margin dasar <20% (`SKU-02, 07, 12, 14, 19`). | `0` SKU-hari margin negatif (dari `105`); memangkas **52,6%** (−Rp24,69 jt) kebocoran margin promo. | Siklus promo berikutnya (W13) |
| 2 | **Analis Harga & Promo** | Wajibkan gerbang kelipatan impas pra-promo ≤2,0× pada formulir persetujuan kampanye (otomatis menolak Deep Cut 20% pada SKU margin sedang 20–32%). | Tingkat kikis margin promo turun dari **80,16%** ke **≤40%**. | 1 kuartal (12 minggu) |
| 3 | **Tim Aktivasi Kategori & Rantai Pasok** | Fokuskan anggaran promo ke **TPR 10% pada SKU margin tinggi (≥32%)** dan pasang pemeriksaan ketersediaan stok H-2 sebelum kampanye untuk menekan hari volume nol saat promo (`14` hari). | Tingkat impas portofolio naik dari **19,84%** ke **≥45%**; hari volume nol saat promo turun ke **≤3** per kuartal. | 12 minggu |
