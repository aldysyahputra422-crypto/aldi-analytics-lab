# Sumber Data · Project 03 (SIMULASI)

## Kelas data: SIMULASI
Seluruh data transaksi pada proyek ini adalah **SIMULASI** yang dibangkitkan secara deterministik oleh `run.py` dengan `seed = 202603`. Tidak ada data perusahaan nyata atau transaksi ritel asli di dalam tabel maupun angka laporan.

## Alasan penggunaan simulasi
Sesuai `01-research/CONTRACT.md` dan `research/DATASET_FEASIBILITY.json`, kandidat dataset observasi `D03-01` (Dunnhumby Complete Journey) tidak digunakan karena:
1. Tidak memiliki kolom biaya pokok (COGS) maupun harga reguler konsisten untuk menghitung margin kotor unit secara langsung.
2. Lisensi Kaggle `CC BY-NC 3.0` membatasi penggunaan non-komersial.

## Spesifikasi generator (`run.py`, seed `202603`)
- **Periode:** 84 hari (12 minggu), `2026-01-05` (Senin) s.d. `2026-03-29` (Minggu).
- **Katalog:** 20 SKU across 8 merek dan 4 kategori (`Minuman`, `Makanan Ringan`, `Perawatan Diri`, `Kebutuhan Rumah`).
- **Harga & biaya:** harga reguler (`list_price`) Rp10.000–Rp72.000; rasio COGS terhadap harga 55%–85% sehingga mencakup tiga tier margin dasar:
  - Rendah (`<20%`): 5 SKU (`SKU-02, 07, 12, 14, 19`, margin dasar 15%–18%).
  - Sedang (`20–32%`): 7 SKU (`SKU-01, 04, 06, 09, 13, 16, 20`, margin dasar 24%–30%).
  - Tinggi (`≥32%`): 8 SKU (`SKU-03, 05, 08, 10, 11, 15, 17, 18`, margin dasar 35%–45%).
- **Kampanye (6 kampanye, 7 hari masing-masing):**
  - TPR 10%: `PRM-01` (W3), `PRM-03` (W6), `PRM-05` (W10) — total 252 SKU-hari promo.
  - Deep Cut 20%: `PRM-02` (W4), `PRM-04` (W8), `PRM-06` (W12) — total 252 SKU-hari promo.
  - Reguler (0%): 1.176 SKU-hari tanpa promo.
- **Model volume:** Poisson berbasis permintaan harian per SKU, faktor akhir pekan (+18%), pengali diskon realistis (+22% pada TPR 10%, +65% pada Deep Cut 20% — sengaja tidak cukup menutupi impas pada SKU margin rendah/sedang), tag eksekusi (`Endcap`, `Flyer`, `POSM`), serta 2,5% peluang stok habis (menghasilkan tepat **42 baris volume nol**).
- **Anomali ekspor mentah (untuk uji pipeline pembersihan):** nilai teks literal `"None"` pada kolom promo kosong (`1.176` baris), format diskon campuran `"10%"` / `"20%"` (`504` baris), spasi & huruf kecil pada kode SKU (`18` baris), stempel waktu ISO UTC (`1.680` baris), dan tag multi-nilai bertanda pipa `"|"` (`447` baris).

## Integritas berkas
Verifikasi determinisme dijamin oleh SHA-256 yang disimpan pada `02-data/simulation_meta.json`:
- `02-data/raw/trade_promo_raw.csv`: `34fcd907413b4b5f5c63fb98b55d9548d25d8670705a21d06d0779eb4152a5c3` (1.680 baris × 16 kolom).

## Konteks referensi (bukan data input)
Bukti latar Indonesia (`E03` di `research/RESEARCH_SOURCES.md`): laporan tahunan 2024 Unilever Indonesia, Mayora Indah, dan Indofood CBP hanya digunakan sebagai konteks industri FMCG.
