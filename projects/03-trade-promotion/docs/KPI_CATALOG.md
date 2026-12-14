# Katalog KPI · Project 03 (SIMULASI)

Semua KPI mengikuti definisi pada `01-research/CONTRACT.md` dan `orchestration/KPI_STANDARD.md`. Setiap angka dihitung ulang secara deterministik di PostgreSQL (`05-sql/analytical_queries.sql`) dan workbook (`08_PIVOT_ANALYSIS`, `09_QA_DICTIONARY`).

| KPI | Definisi & Rumus | Nilai snapshot (SIMULASI) | Satuan / format | Sumber SQL |
|---|---|---|---|---|
| **Total SKU-Hari** | `COUNT(*)` | `1.680` (Reguler `1.176`, Promo `504`) | Baris | `kpi.csv` |
| **Total Unit Terjual** | `SUM(units)` | `70.075` | Unit | `kpi.csv` |
| **Pendapatan Kotor** | `SUM(units * list_price)` | `Rp2.078.738.000` | IDR | `kpi.csv` |
| **Nilai Diskon** | `SUM(gross_revenue - net_revenue)` | `Rp119.285.400` | IDR | `kpi.csv` |
| **Diskon Efektif** | `SUM(discount_value) / SUM(gross_revenue)` | `5,74%` | Persen | `kpi.csv` |
| **Pendapatan Bersih** | `SUM(units * net_price)` | `Rp1.959.452.600` | IDR | `kpi.csv` |
| **Biaya Pokok (COGS)** | `SUM(units * cost)` | `Rp1.472.651.300` | IDR | `kpi.csv` |
| **Margin Kotor (Rp)** | `SUM(net_revenue - cogs)` | `Rp486.801.300` | IDR | `kpi.csv` |
| **Margin Kotor (%)** | `SUM(gross_margin) / SUM(net_revenue)` | `24,84%` | Persen | `kpi.csv` |
| **Selisih Margin Promo vs Hari Setara** | `SUM(margin_gap_vs_baseline) FILTER (WHERE promo_flag = 1)` | `−Rp46.944.233` | IDR | `kpi.csv` |
| **Kelipatan Volume Impas** | `base_unit_margin / promo_unit_margin` (bila `promo_unit_margin > 0`) | `1,29×–3,00×` (TPR 10%); `1,80×–7,50×` atau tak tercapai (Deep Cut 20%) | Kelipatan | `breakeven_reference.csv` |
| **Tingkat Capai Impas Promo** | `SUM(breakeven_met_flag) / SUM(promo_flag)` | `19,84%` (`100 / 504`) | Persen | `kpi.csv` |
| **Tingkat Kikis Margin Promo** | `SUM(margin_erosion_flag) / SUM(promo_flag)` | `80,16%` (`404 / 504`) | Persen | `kpi.csv` |
| **SKU-Hari Margin Negatif** | `SUM(negative_margin_flag)` | `105` (100% di Deep Cut 20%) | Baris | `negative_margin_cases.csv` |
| **SKU-Hari Volume Nol** | `SUM(zero_volume_flag)` | `42` (Reguler `28`, Promo `14`) | Baris | `zero_volume_cases.csv` |
