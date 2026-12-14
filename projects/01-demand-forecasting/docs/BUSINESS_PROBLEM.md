# Masalah Bisnis — Project 01 (Peramalan Permintaan & Kekosongan Stok)

## Keputusan yang Didukung
**Toko dan produk mana yang perlu ditelaah sebelum pemesanan berikutnya?**

## Pembaca Utama
Demand planner kategori dan tim replenishment toko ritel bahan segar.

## Risiko Bisnis
Pengisian ulang salah sasaran (*misallocated replenishment*):
- **Pesan terlalu sedikit (under-ordering)** pada seri yang mengalami kekosongan stok kronis di histori, karena penjualan mentah yang tersensor terlihat seolah-olah permintaan rendah.
- **Pesan terlalu banyak (over-ordering)** bila baseline tidak memisahkan perilaku hari tersedia dari hari stockout parah, yang berujung pada kelebihan stok produk segar.

## Lingkup Analisis
- **Sumber**: FreshRetailNet-50K (Dingdong-Inc, Hugging Face, CC BY 4.0; data observasi, bukan data Indonesia).
- **Lingkup baris**: **Kota 3** (`city_id = 3`) pada jendela evaluasi penuh 7 hari (`2024-06-26` s.d. `2024-07-02`), menghasilkan **18.536 baris** (101 toko × 173 SKU × 7 hari; 2.648 seri).
- **Alasan lingkup**: Dataset evaluasi penuh berisi 350.000 baris, melebihi batas kerja per baris Google Sheets (≤ 60.000 baris, ≤ 2 juta sel). Memilih satu kota penuh mempertahankan seluruh relasi toko × produk × tanggal per baris tanpa agregasi dangkal dan dapat diulang dari nol.
- **Baseline tanpa kebocoran**: Lag-7 (7 hari sebelumnya di `train`) dan MA4 (rata-rata 4 hari sepekan yang sama pada 28 hari terakhir `train`), dihitung sepenuhnya tanpa melihat `eval`.

## Kriteria Keberhasilan
1. Perbandingan terukur antara baseline Lag-7 dan MA4 pada seluruh baris evaluasi Kota 3.
2. Pemisahan galat dan bias antara hari tanpa stockout (0 jam) dan hari ada stockout (≥1 jam) serta pita durasi stockout.
3. Daftar antrean prioritas kelompok manajemen, SKU, toko, dan pasangan toko × SKU yang siap ditindaklanjuti sebelum siklus pemesanan berikutnya.
