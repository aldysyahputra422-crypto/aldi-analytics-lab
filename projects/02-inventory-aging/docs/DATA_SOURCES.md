# Sumber data · SIMULASI

| Atribut | Nilai |
|---|---|
| Kelas data | **SIMULASI** deterministik mandiri (bukan data observasi perusahaan atau rumah sakit nyata) |
| Generator | [run.py](../run.py) · Python `random.Random(202602)` |
| Lisensi | Simulasi mandiri dalam repositori ini |
| Hash SHA-256 raw | `c7d960dad203736d9ebce569151839fc9e73fc8c69dcae9ee63719978ba33517` ([raw_sha256.txt](../02-data/raw_sha256.txt)) |
| Cakupan waktu | 12 potret mingguan: `2026-04-14` s.d. `2026-06-30` (`received_on` 0–180 hari sebelum `2026-06-30`) |
| Volume | 40 SKU · 4 lot/SKU (160 lot) · 1.409 baris saldo `(lot_id, as_of)` · 13 kolom raw |

## Mengapa simulasi dipilih (kesenjangan sumber publik)

Pembanding publik [D02-01](../../../research/DATASET_FEASIBILITY.json) (*Ketersediaan obat dan perbekalan kesehatan RSUD Eka Candrarini — Satu Data Surabaya*, `3300-12185-169`) **ditolak untuk implementasi** karena:
- Lisensi tidak dinyatakan pada metadata CKAN (`isopen=false`, tanpa `license_id`/`url`).
- Tidak memuat nomor lot, harga per unit, pemakaian/pengeluaran, maupun saldo stok per tanggal potret (hanya penerimaan paket belanja).
- 339 baris memuat hingga 28 tanggal kedaluwarsa dalam satu sel tanpa kuantitas per lot.

## Asumsi generator deterministik (`seed = 202602`)

1. **Katalog:** 40 SKU simulasi terbagi merata ke 4 kategori (`Produk Susu & Olahan`, `Minuman Siap Saji`, `Makanan Ringan`, `Bumbu & Saus`) dan 3 zona (`Zona Chiller` 2–8 C, `Zona Kering A` 18–25 C, `Zona Kering B` 15–22 C), dipasok oleh 5 pemasok simulasi.
2. **Parameter lot:** 4 lot/SKU (160 lot), `received_on` 0–180 hari sebelum `2026-06-30`, masa simpan `expires_on − received_on` dalam rentang 60–365 hari (`Produk Susu & Olahan` 60–115 hari; `Bumbu & Saus` 210–365 hari), biaya `Rp1.000–Rp50.000/unit`, saldo `0–100 unit`.
3. **Kasus batas eksplisit pada `2026-06-30`:** `LOT-001-A` (`−1` hari), `LOT-001-B` (`0` hari), `LOT-002-A` (`30` hari), `LOT-002-B` (`31` hari), serta 34 lot bersaldo nol (`qty = 0`).
4. **Mekanisme pengeluaran mingguan:** `Zona Kering A` dan `Zona Kering B` memakai FEFO ketat; `Zona Chiller` disimulasikan mengalami penyimpangan urutan pengambilan (42% peluang mengambil lot lebih baru) untuk menguji deteksi penumpukan aging. Lot yang sudah kedaluwarsa tidak dikeluarkan.
5. **Anomali ekspor WMS mentah:** generator menyisipkan pola ekspor mentah yang tercatat penuh di [cleaning_log.csv](../02-data/cleaning_log.csv): teks literal `None` pada `handling_flags` (671 baris), kode zona tidak baku `CHILLER-01` (15) dan `kering_a` (7), timestamp ISO UTC (1.409), dan spasi tepi pada `sku_name` (11).

## Lapisan data

| Lapisan | Berkas | Isi |
|---|---|---|
| Raw simulasi | [inventory_raw_sim.csv](../02-data/inventory_raw_sim.csv) | Ekspor mentah WMS simulasi ber-hash SHA-256 |
| Clean simulasi | [inventory_clean_sim.csv](../02-data/inventory_clean_sim.csv) | Tabel bersih snake_case, NULL murni, tanggal ISO |
| Referensi | [zone_reference.csv](../02-data/reference/zone_reference.csv), [supplier_reference.csv](../02-data/reference/supplier_reference.csv) | Suhu zona dan lead time pemasok simulasi |
| Model 3NF | [06-analytics/model/](../06-analytics/model/) | Ekspor 8 tabel 3NF dari PostgreSQL `p02` |
| Mart | [reporting_mart.csv](../06-analytics/reporting_mart.csv) | 1.409 baris dari star schema; sumber `02_CLEAN_DATA` dan Looker |
| Analisis | [06-analytics/analysis/](../06-analytics/analysis/) | 10 CSV hasil kueri analitik |
