# Katalog KPI · SIMULASI

Semua nilai di bawah berasal dari potret terbaru **`as_of = 2026-06-30`** pada `p02.reporting_mart` (konsisten 0 selisih dengan tab `08_PIVOT_ANALYSIS` dan `09_QA_DICTIONARY`).

> **Aturan saldo semi-aditif:** `qty`, `stock_value_idr`, `at_risk_value_idr`, dan `expired_value_idr` adalah saldo titik waktu (*point-in-time*). **Jangan pernah menjumlahkan lintas tanggal `as_of`**.

| KPI | Rumus baku | Penanganan pembagi 0 / catatan | Nilai (`2026-06-30`) |
|---|---|---|---:|
| Total nilai stok | `SUM(qty * unit_cost_idr)` | Hanya pada 1 tanggal `as_of` | Rp173.257.000 |
| Total unit stok | `SUM(qty)` | Hanya pada 1 tanggal `as_of` | 6.586 unit |
| Lot aktif / total lot | `SUM(active_lot_flag)` / `COUNT(lot_id)` | Lot `qty = 0` dihitung di total (34), tidak di aktif (126) | 126 / 160 lot |
| Nilai berisiko (0–30 hari) | `SUM(stock_value_idr)` saat `0 ≤ days_to_expiry ≤ 30` | Termasuk batas `0` dan `30` hari; tidak termasuk `<0` | Rp9.527.000 |
| Porsi nilai berisiko (%) | `100 * SUM(at_risk_value_idr) / NULLIF(SUM(stock_value_idr), 0)` | Kembalikan `NULL` (SQL) / `0` (Sheets) bila stok = 0 | 5,50% |
| Lot aktif berisiko | `SUM(at_risk_flag * active_lot_flag)` | Lot 0–30 hari dengan `qty > 0` | 7 lot |
| Nilai kedaluwarsa (`<0` hari) | `SUM(stock_value_idr)` saat `days_to_expiry < 0` | **Dipisahkan** dari nilai berisiko agar aksi karantina tidak bercampur dengan FEFO | Rp28.944.500 |
| Porsi nilai kedaluwarsa (%) | `100 * SUM(expired_value_idr) / NULLIF(SUM(stock_value_idr), 0)` | Kembalikan `NULL` bila stok = 0 | 16,71% |
| Lot aktif kedaluwarsa | `SUM(expired_flag * active_lot_flag)` | Lot `<0` hari dengan `qty > 0` | 19 lot |
| Rata-rata umur stok aktif | `AVG(age_days)` saat `qty > 0` | Tidak memasukkan lot saldo nol (`qty = 0`) | 64,5 hari |
| Konsentrasi Zona Chiller | `100 * SUM(at_risk_value_idr WHERE Zona Chiller) / SUM(at_risk_value_idr)` | Uji sensitivitas wajib | 89,29% berisiko · 99,12% kedaluwarsa |
