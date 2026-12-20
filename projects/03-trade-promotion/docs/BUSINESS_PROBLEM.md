# Masalah Bisnis · Project 03 (SIMULASI)

## Keputusan yang didukung
Manajer Trade Marketing perlu menentukan **berapa tambahan unit penjualan yang wajib dicapai agar potongan harga (10% atau 20%) mempertahankan margin kotor**, serta SKU mana yang tidak layak diberi diskon dalam karena margin unit langsung jatuh ke negatif.

## Mengapa keputusan ini penting
Promosi harga hampir selalu menaikkan volume unit, tetapi setiap rupiah diskon memotong langsung margin unit sementara biaya pokok (COGS) per unit tetap. Tanpa uji impas pra-promo, kampanye yang terlihat sukses di angka unit justru mengikis laba kotor portofolio.

Konteks latar belakang Indonesia (bukti E03 dari `research/RESEARCH_SOURCES.md`, bukan input data): laporan tahunan 2024 Unilever Indonesia, Mayora Indah, dan Indofood CBP menunjukkan tekanan biaya bahan baku dan belanja promosi dagang pada FMCG Indonesia. Studi ini tidak menyimpulkan kinerja perusahaan-perusahaan tersebut.

## Pertanyaan analitik
1. Berapa kelipatan volume impas (\( \frac{\text{margin unit dasar}}{\text{margin unit promo}} \)) untuk tiap SKU pada mekanik TPR 10% dan Deep Cut 20%?
2. Mekanik dan segmen tier margin mana yang paling besar mengikis margin kotor dibanding hari setara tanpa promo?
3. SKU mana yang mencetak margin unit negatif (rugi di setiap unit terjual) saat didiskon?
4. Bagaimana aturan gerbang (guardrail) pra-promo dapat memangkas pengikisan margin pada siklus promosi berikutnya?

## Cakupan dan batasan data
- **Kelas data:** SIMULASI deterministik (`seed = 202603`), 20 SKU × 84 hari = 1.680 SKU-hari (5 Januari–29 Maret 2026).
- **Pembanding:** rata-rata hari tanpa promo untuk SKU dan hari-minggu ISO yang sama (matched weekday baseline) — bersifat **deskriptif**, bukan uplift kausal.
- **Di luar cakupan:** kanibalisasi antar-SKU, penimbunan stok (pantry loading), dan biaya tetap aktivasi display/flyer.
