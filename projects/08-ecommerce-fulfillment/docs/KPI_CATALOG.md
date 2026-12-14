# Katalog KPI · Project 08

Seluruh KPI dihitung dari `p08.reporting_mart` (grain: 1 baris = 1 pesanan 2017, sumbu waktu: `purchase_date`).

|KPI|Rumus (SQL)|Penyebut|Nilai 2017|Pembanding & sumber kueri|
|---|---|---|---:|---|
|**Total Pesanan**|`COUNT(*)`|Semua pesanan 2017|**45.101**|`05-sql/analytical_queries.sql` (`kpi`)|
|**Pesanan Delivered (evaluasi SLA)**|`SUM(delivered_eval_flag)`|Pesanan berstatus `delivered` dengan `delivered_date IS NOT NULL`|**43.426**|96,29% dari total; 2 `delivered` tanpa tanggal dikecualikan|
|**Tepat Estimasi (%)**|`100.0 * SUM(on_time_flag) / SUM(delivered_eval_flag)`|`delivered_eval_flag = 1` (43.426)|**94,35%**|40.973 pesanan tepat/lebih cepat dari `estimated_date`|
|**Tingkat Terlambat (%)**|`100.0 * SUM(late_flag) / SUM(delivered_eval_flag)`|`delivered_eval_flag = 1` (43.426)|**5,65%**|2.453 pesanan (`delivered_date > estimated_date`); Q1–Q3: 3,37–3,92%, Q4: 8,69%|
|**Lead Time Rata-rata (hari)**|`AVG(lead_time_days)`|`delivered_eval_flag = 1` (43.426)|**12,98 hari**|Median: **11,0 hari**; Sudeste 11,10 hr vs Nordeste 20,45 hr|
|**Hari Terlambat Rata-rata**|`AVG(days_vs_estimate) FILTER (WHERE late_flag = 1)`|`late_flag = 1` (2.453)|**11,75 hari**|Median: **7,0 hari**|
|**Tingkat Batal (%)**|`100.0 * SUM(canceled_flag) / COUNT(*)`|Semua pesanan 2017 (45.101)|**0,59%**|265 pesanan batal; tambahan 457 pesanan `unavailable` (1,01%)|

## Catatan definisi

- **Perbandingan berbasis tanggal kalender:** `delivered_date <= estimated_date` dipakai karena `order_estimated_delivery_date` pada sumber Olist selalu dicatat pada pukul `00:00:00`.
- **Anti-duplikasi pembilang/penyebut:** `on_time_flag + late_flag = delivered_eval_flag` ditegakkan melalui `CHECK` constraint di `p08.fact_order` (`fact_order_sla_consistency_chk`).
