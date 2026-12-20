# Kamus data · SIMULASI

Kolom **Asal**: `Simulasi` = dibangkitkan langsung oleh [run.py](../run.py) (`seed = 202602`); `Referensi` = dari berkas referensi zona/pemasok; `Turunan` = dihitung ulang di SQL dan rumus Sheets.

## Mart pelaporan (`p02.reporting_mart`, tab `02_CLEAN_DATA`)

| Kolom | Tipe | Asal | Arti dan aturan |
|---|---|---|---|
| `lot_id` | text | Simulasi | Pengenal lot (`LOT-001-A` s.d. `LOT-040-D`), bagian 1 kunci grain |
| `as_of` | date | Simulasi | Tanggal potret saldo mingguan (12 tanggal, `2026-04-14`–`2026-06-30`), bagian 2 kunci grain |
| `is_latest_snapshot` | 0/1 | Turunan | `1` jika `as_of = 2026-06-30`; menjaga agar saldo tidak dijumlah lintas tanggal |
| `sku` | text | Simulasi | Kode SKU (`SKU-001` s.d. `SKU-040`) |
| `sku_name` | text | Simulasi | Nama produk simulasi bertanda `(Sim)` |
| `category` | text | Simulasi | 4 kategori produk simulasi |
| `storage_zone` | text | Simulasi | 3 zona gudang baku (`Zona Chiller`, `Zona Kering A`, `Zona Kering B`) |
| `temp_range_c` | text | Referensi | Rentang suhu zona (`2-8 C`, `18-25 C`, `15-22 C`) |
| `supplier` | text | Simulasi | 5 pemasok simulasi |
| `uom` | text | Simulasi | Satuan penyimpanan (`karton`, `dus`, `pak`) |
| `received_on` | date | Simulasi | Tanggal masuk lot (0–180 hari sebelum `2026-06-30`) |
| `expires_on` | date | Simulasi | Tanggal kedaluwarsa (`received_on + 60..365` hari) |
| `handling_flags` | text, NULL | Simulasi | Flag penanganan di `02_CLEAN_DATA`; dipecah ke `lot_handling_flag` di 3NF |
| `qty` | integer | Simulasi | Saldo unit lot pada `as_of` (`0..100`); semi-aditif |
| `unit_cost_idr` | integer | Simulasi | Biaya per unit (`Rp1.000..Rp50.000`) |
| `stock_value_idr` | bigint | Turunan | `qty × unit_cost_idr` (Rp); semi-aditif |
| `age_days` | smallint ≥ 0 | Turunan | `as_of − received_on` (hari kalender) |
| `days_to_expiry` | smallint | Turunan | `expires_on − as_of` (negatif bila sudah kedaluwarsa) |
| `expiry_bucket` | text | Turunan | `<0 hari (Kedaluwarsa)`, `0-30 hari (Berisiko)`, `31-60 hari (Pantau)`, `>60 hari (Aman)` |
| `expired_flag` | 0/1 | Turunan | `1` bila `days_to_expiry < 0`; saling lepas dengan `at_risk_flag` |
| `at_risk_flag` | 0/1 | Turunan | `1` bila `0 ≤ days_to_expiry ≤ 30` |
| `active_lot_flag` | 0/1 | Turunan | `1` bila `qty > 0`, `0` bila saldo nol |
| `expired_value_idr` | bigint | Turunan | `stock_value_idr` bila `expired_flag = 1`, selain itu `0` |
| `at_risk_value_idr` | bigint | Turunan | `stock_value_idr` bila `at_risk_flag = 1`, selain itu `0` |
| `cold_chain_flag` | 0/1 | Turunan | `1` bila lot memiliki flag `Rantai Dingin` |
| `fefo_priority_flag` | 0/1 | Turunan | `1` bila lot memiliki flag `Prioritas FEFO` |
