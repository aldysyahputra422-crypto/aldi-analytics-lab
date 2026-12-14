# Laporan kualitas data · SIMULASI

Profil lengkap tersedia di [profile.csv](../02-data/profile.csv) dan log perubahan di [cleaning_log.csv](../02-data/cleaning_log.csv).

## Ringkasan ekspor mentah simulasi

- **1.409 baris** pada grain `(lot_id, as_of)`, **0 duplikat kunci**, **0 baris dihapus**, **0 nilai diimputasi**.
- **160 lot** lintas **40 SKU** pada **12 tanggal potret mingguan** (`2026-04-14` s.d. `2026-06-30`).
- Seluruh kolom kunci (`lot_id`, `as_of`, `sku`, `received_on`, `expires_on`, `qty`, `unit_cost_idr`) terisi 100% dan memenuhi rentang kontrak (`qty` 0–100, `unit_cost_idr` Rp1.000–Rp50.000, masa simpan 60–365 hari).

## Perubahan pembersihan yang benar-benar terjadi (`before → after`)

| Kode | Kolom | Baris terdampak | Contoh ID asli (`lot_id\|as_of`) | Sebelum | Sesudah |
|---|---|---:|---|---|---|
| C1 | `handling_flags` | 671 | `LOT-015-A\|2026-04-14` | `"None"` (teks literal) | `NULL` (kosong murni) |
| C2 | `storage_zone` | 15 | `LOT-001-C\|2026-04-14` | `CHILLER-01` | `Zona Chiller` |
| C2 | `storage_zone` | 7 | `LOT-011-B\|2026-05-05` | `kering_a` | `Zona Kering A` |
| C3 | `as_of`, `received_on`, `expires_on` | 1.409 | `LOT-001-A\|2026-04-14` | `2026-04-14T00:00:00Z` | `2026-04-14` |
| C4 | `sku_name` | 11 | `LOT-001-B\|2026-04-14` | `"Susu UHT Full Cream 1L (Sim) "` | `"Susu UHT Full Cream 1L (Sim)"` |

## Verifikasi otomatis (`validation_queries.sql`)

- **Round-trip tanpa kehilangan:** 1.409 baris, total `qty = 83.249` dan total nilai lintas potret identik 100% antara `stage`, `lot_balance` (3NF), `fact_lot_balance`, dan `reporting_mart`.
- **Uji kasus batas (`2026-06-30`):** `LOT-001-A` (`−1` hari → Kedaluwarsa), `LOT-001-B` (`0` hari → Berisiko), `LOT-002-A` (`30` hari → Berisiko), `LOT-002-B` (`31` hari → Pantau), serta 34 lot saldo nol (`qty = 0` → `active_lot_flag = 0`).
- **Uji negatif constraint (9 kasus):** masa simpan <60 hari, masa simpan >365 hari, `unit_cost_idr` <1.000 dan >50.000, FK yatim pada `lot` dan `lot_balance`, `qty > 100`, duplikat PK `(lot_id, as_of)`, flag `expired_flag=1` dan `at_risk_flag=1` bersamaan, serta nama kategori kosong — semuanya ditolak PostgreSQL.
