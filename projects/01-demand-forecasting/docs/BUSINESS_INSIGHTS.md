# Temuan & Rekomendasi Bisnis — Project 01

Seluruh angka di bawah keluar langsung dari kueri SQL `05-sql/analytical_queries.sql` dan tersimpan di `06-analytics/analysis/*.csv`.

## 1. Temuan Utama

### 1.1 MA4 mengungguli Lag-7, tetapi bias agregat menutupi dua kesalahan berlawanan
- Secara agregat di Kota 3 (18.536 baris), **MA4** menghasilkan WAPE **54,56%** vs Lag-7 **60,77%** (−6,21 pp) dan MAE **0,377** vs **0,420**.
- Bias agregat MA4 terlihat sangat kecil (**-1,66%**), namun pecah tajam saat dipisahkan menurut status kekosongan stok:

| Status Stok | Baris | Porsi | WAPE Lag-7 | WAPE MA4 | Bias MA4 | Penjualan Nol |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tanpa stockout (0 jam) | 11.050 | 59,61% | 51,69% | 46,50% | **-10,67%** | 354 |
| Ada stockout (≥1 jam) | 7.486 | 40,39% | 79,22% | **70,93%** | **+16,66%** | 1.742 |

- Pada **2.774 baris stockout parah (12–16 jam)**, WAPE MA4 mencapai **359,01%**, bias **+326,51%**, dan menyumbang **1.715 baris penjualan nol** (81,8% dari seluruh 2.096 baris penjualan nol).

### 1.2 Kekosongan stok berulang menekan proyeksi baseline
- Seri yang memiliki **3–4 hari kosong** pada 4 minggu histori `train` (3.841 baris) mengalami **52,85% hari kosong** pada jendela evaluasi (bandingkan dengan **26,49%** pada seri 0 hari kosong) serta mencatat bias MA4 **-16,71%**.
- Pola ini konsisten dengan penjualan tersensor di histori yang menarik proyeksi baseline turun.

### 1.3 Galat terkonsentrasi kuat pada MG 6, 2 kategori, dan segelintir SKU/toko
- **MG 6** (87 SKU, 9.863 baris) menyumbang **62,24%** seluruh galat absolut MA4 (`4.349,67` dari `6.989,05`; WAPE `61,21%`, hari kosong `41,86%`).
- Dua kategori di dalam MG 6 — **Cat 20** (`1.733,39`, WAPE `61,77%`) dan **Cat 4** (`1.503,43`, WAPE `58,37%`) — menyumbang **46,31%** seluruh galat Kota 3.
- **SKU prioritas teratas** menurut galat absolut MA4:
  - **SKU 92** (MG 6 · Cat 20): galat `495,76` (7,09% total), WAPE **96,81%**, bias `-13,86%`, hari kosong **64,29%**.
  - **SKU 316** (MG 6 · Cat 20): galat `382,21` (5,47%), WAPE `62,46%`, bias **-30,16%**, hari kosong `46,58%`.
  - **SKU 834** (MG 0 · Cat 28): galat `358,58` (5,13%), WAPE `47,36%`, bias **+29,07%**, hari kosong hanya `0,57%` (kasus over-forecast murni tanpa stockout).
  - **SKU 280** (MG 6 · Cat 4): galat `255,78` (3,66%), WAPE `63,98%`, MAE tertinggi `1,462`, hari kosong **68,00%**.
- **Toko prioritas**: **Store 113** (`191,29` galat absolut, WAPE `53,61%`) dan **Store 429** (`186,52`, WAPE `54,50%`). Pasangan teratas: **Store 113 × SKU 280** (`19,45`), **Store 429 × SKU 92** (`19,10`), **Store 800 × SKU 92** (`17,43`).

### 1.4 Lonjakan akhir pekan dan konsentrasi jam siang
- Indeks penjualan aktual naik dari `1.595–1.759` (hari kerja) menjadi **`2.208,73` (Sabtu)** dan **`2.248,97` (Minggu)**, bersamaan dengan naiknya hari kosong ke **`43,47%`–`43,81%`**.
- Pada filter akhir pekan dengan stockout (`2.311` baris), WAPE MA4 mencapai **`78,16%`** dengan bias **`+23,64%`**.
- Dari ekspansi 1NF per jam (`444.864` baris), puncak indeks penjualan terjadi pukul **09:00–10:00** (`1.315,7` & `1.286,1`), sementara tingkat kekosongan naik terus dari `10,9%` (pukul 07:00) sepanjang siang.

## 2. Rekomendasi Operasional

| # | Pemilik | Tindakan Konkret | Ukuran Target | Tenggat |
| --- | --- | --- | --- | --- |
| 1 | **Demand Planner Kategori MG 6** | Pisahkan telaah pesanan hari tersedia vs hari stockout; prioritaskan revisi pesanan pada **SKU 92, SKU 316, dan SKU 280** (Cat 20 & Cat 4) serta turunkan proyeksi **SKU 834** (Cat 28, bias `+29,07%` tanpa stockout). | WAPE MA4 MG 6 turun dari `61,21%` ke `≤ 50%` | 4 minggu (4 siklus pesan) |
| 2 | **Tim Replenishment Store 113 & Store 429** | Tambah alokasi pra-akhir pekan untuk pasangan galat tertinggi (**Store 113 × SKU 280**, **Store 429 × SKU 92**, **Store 800 × SKU 92**) sebelum Sabtu pagi (puncak 09:00–10:00). | Persentase hari kosong akhir pekan turun dari `43,5%–43,8%` ke `≤ 30%` | 2 siklus pesan akhir pekan |
| 3 | **Tim Data Peramalan** | Aktifkan penanda otomatis untuk seri dengan `train4w_oos_days ≥ 3` (`3.841` baris; `52,85%` kosong ulang, bias `-16,71%`) agar planner melihat peringatan permintaan tersensor sebelum mengunci pesanan. | 100% seri kronis bertanda pada antrean pra-pesan | 30 hari |
