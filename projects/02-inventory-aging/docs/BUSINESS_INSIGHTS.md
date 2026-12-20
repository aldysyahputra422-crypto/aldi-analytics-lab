# Temuan dan rekomendasi · SIMULASI

Semua angka dari kueri PostgreSQL (`06-analytics/analysis/*.csv`, potret terbaru `2026-06-30`, simulasi `seed = 202602`).

## Temuan utama

1. **Konsentrasi ekstrem di Zona Chiller:** dari total nilai stok Rp173.257.000 (126 lot aktif, 6.586 unit), nilai berisiko 0–30 hari sebesar **Rp9.527.000 (5,50%; 7 lot)** dan nilai kedaluwarsa `<0` hari sebesar **Rp28.944.500 (16,71%; 19 lot)**. **Zona Chiller** menampung **Rp8.507.000 (89,29%)** nilai berisiko dan **Rp28.691.000 (99,12%)** nilai kedaluwarsa.
2. **Uji sensitivitas tanpa Zona Chiller:** bila `Zona Chiller` dikeluarkan (`excluding_chiller_sensitivity.csv`), porsi nilai berisiko turun dari **5,50% → 1,09%** (Rp1.020.000 dari Rp93.191.000) dan porsi kedaluwarsa turun dari **16,71% → 0,27%** (Rp253.500).
3. **Empat lot Produk Susu mendominasi antrean FEFO:** `LOT-003-B` (Yogurt Stroberi, sisa 7 hari, Rp2.457.000), `LOT-008-C` (Susu Pasteurisasi, 22 hari, Rp2.025.000), `LOT-001-C` (Susu UHT Full Cream, 23 hari, Rp1.664.000), dan `LOT-004-B` (Yogurt Plain, 4 hari, Rp1.020.000) menyumbang **Rp7.166.000 (75,22%)** dari seluruh nilai berisiko.
4. **Akumulasi kedaluwarsa 12 minggu:** sepanjang 12 potret (`2026-04-14` s.d. `2026-06-30`), nilai kedaluwarsa naik terus dari **Rp1.762.500** menjadi **Rp28.944.500** karena lot yang melewati 0 hari tertahan di gudang. Puncak nilai berisiko 0–30 hari terjadi pada `2026-05-12` (Rp18.902.500; 10,87% dari total stok minggu itu).
5. **Konsentrasi pemasok:** `Pemasok Alpha (Sim)` dan `Pemasok Beta (Sim)` bersama-sama memegang **Rp8.867.000 (93,07%)** nilai berisiko dan **Rp25.252.000 (87,24%)** nilai kedaluwarsa pada `2026-06-30`.

## Rekomendasi terukur (untuk penerapan operasional)

| # | Pemilik | Aksi konkret | Ukuran keberhasilan | Tenggat |
|---|---|---|---|---|
| 1 | Kepala gudang Zona Chiller | Kunci urutan pengeluaran FEFO pada 7 lot aktif 0–30 hari (mulai `LOT-001-B` sisa 0 hari, `LOT-004-B` 4 hari, `LOT-003-B` 7 hari) | 0 lot dari kelompok 0–30 hari jatuh ke `<0` hari | 30 hari |
| 2 | Tim QA & kontrol inventori | Pindahkan 19 lot kedaluwarsa (Rp28.944.500; 827 unit) ke lokasi karantina fisik terpisah dari stok jual | 100% lot `<0` hari terkarantina dan terrekonsiliasi | 7 hari |
| 3 | Perencana pengadaan Produk Susu | Wajibkan pemindaian lot FEFO saat picking Chiller dan evaluasi ukuran pesanan `Pemasok Alpha` & `Pemasok Beta` | Porsi berisiko Zona Chiller turun dari 10,62% ke ≤3,0% | 60 hari |
