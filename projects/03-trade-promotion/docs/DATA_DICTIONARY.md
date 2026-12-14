# Kamus Data · Project 03 (SIMULASI)

Grain tabel utama (`02_CLEAN_DATA` dan `p03.fact_daily_sale`): **1 baris = 1 SKU × 1 tanggal** (`1.680` baris; unik pada `(sku_code, sale_date)`). Seluruh nilai rupiah dalam IDR bulat.

## Kolom `02_CLEAN_DATA` (`A1:AJ1681`, 36 kolom)

| Kol | Nama kolom | Tipe | Sumber / Rumus | Keterangan |
|---|---|---|---|---|
| A | `sale_id` | Integer | PK | ID baris transaksi harian (1–1.680) |
| B | `sale_date` | Date | Bersih dari ISO UTC | Tanggal penjualan (`2026-01-05` s.d. `2026-03-29`) |
| C | `week_start` | Date | `dim_date` | Hari Senin awal minggu |
| D | `week_number` | Integer | `dim_date` | Nomor minggu (1–12) |
| E | `month_start` | Date | `dim_date` | Tanggal 1 awal bulan |
| F | `iso_weekday` | Integer | `dim_date` | Hari-minggu ISO (1=Senin … 7=Minggu) |
| G | `weekday_name` | Text | `dim_date` | Nama hari (Senin–Minggu) |
| H | `sku_code` | Text | FK `sku` | Kode SKU bersih (`SKU-01` s.d. `SKU-20`) |
| I | `sku_name` | Text | `dim_sku` | Nama produk simulasi |
| J | `brand_name` | Text | `dim_sku` | Nama merek (8 merek) |
| K | `category_name` | Text | `dim_sku` | Kategori (4 kategori) |
| L | `margin_tier` | Text | `dim_sku` | Tier margin dasar: `Rendah (<20%)`, `Sedang (20-32%)`, `Tinggi (>=32%)` |
| M | `promo_id` | Text | FK `promo_campaign` | Kode kampanye (`PRM-01`–`PRM-06`) atau kosong (reguler) |
| N | `units` | Integer | Transaksi | Jumlah unit terjual (`>= 0`; 42 baris bernilai 0) |
| O | `list_price` | Integer | `dim_sku` | Harga reguler per unit (IDR) |
| P | `cost` | Integer | `dim_sku` | Biaya pokok (COGS) per unit (IDR) |
| Q | `discount_rate` | Numeric | `dim_promo` | Tingkat diskon (`0.00`, `0.10`, `0.20`) |
| R | `net_price` | Integer | `ROUND(list_price*(1-discount_rate))` | Harga jual bersih per unit (IDR) |
| S | `unit_margin` | Integer | `net_price - cost` | Margin kotor per unit (IDR; negatif jika `net_price < cost`) |
| T | `gross_revenue` | Integer | `units * list_price` | Pendapatan kotor sebelum diskon (IDR) |
| U | `discount_value` | Integer | `gross_revenue - net_revenue` | Nilai potongan harga (IDR) |
| V | `net_revenue` | Integer | `units * net_price` | Pendapatan bersih (IDR) |
| W | `cogs` | Integer | `units * cost` | Total biaya pokok (IDR) |
| X | `gross_margin` | Integer | `net_revenue - cogs` | Total margin kotor harian (IDR) |
| Y | `baseline_units` | Numeric | Rata-rata hari non-promo | Unit rata-rata hari tanpa promo untuk `(sku_code, iso_weekday)` sama |
| Z | `baseline_margin` | Integer | `ROUND(baseline_units*(list_price-cost))` | Margin kotor baseline hari setara (IDR) |
| AA | `margin_gap_vs_baseline` | Integer | `gross_margin - baseline_margin` | Selisih margin aktual vs hari setara (IDR) |
| AB | `breakeven_units` | Integer/NULL | `CEIL(baseline_margin / unit_margin)` | Unit impas untuk pertahankan margin baseline (kosong bila `unit_margin <= 0` atau reguler) |
| AC | `promo_flag` | 0/1 | `1` jika `promo_id` terisi | Penanda hari promo (`504` baris = 1) |
| AD | `negative_margin_flag` | 0/1 | `1` jika `unit_margin < 0` | Penanda margin unit negatif (`105` baris = 1) |
| AE | `zero_volume_flag` | 0/1 | `1` jika `units = 0` | Penanda volume nol (`42` baris = 1) |
| AF | `breakeven_met_flag` | 0/1 | `1` jika promo, `unit_margin > 0`, `gross_margin >= baseline_margin` | Penanda promo mencapai impas (`100` baris = 1) |
| AG | `margin_erosion_flag` | 0/1 | `1` jika promo dan `breakeven_met_flag = 0` | Penanda promo mengikis margin (`404` baris = 1) |
| AH | `endcap_flag` | 0/1 | Dari `sale_tag` | Penanda eksekusi display Endcap |
| AI | `flyer_flag` | 0/1 | Dari `sale_tag` | Penanda eksekusi Flyer |
| AJ | `posm_flag` | 0/1 | Dari `sale_tag` | Penanda eksekusi POSM |
| — | `promo_name`, `mechanic_name` | Text | `dim_promo` | Tersedia di `p03.reporting_mart` dan `02_CLEAN_DATA` (cek `dim_promo`) |

*(Catatan: di `02_CLEAN_DATA`, kolom `mechanic_name` diturunkan via `promo_id` / `discount_rate` di tab `07_FACT_DAILY_SALE` dan tersedia langsung pada `p03.reporting_mart`.)*
