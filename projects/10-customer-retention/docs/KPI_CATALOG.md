# Katalog KPI

Seluruh angka diverifikasi langsung dari `05-sql/analytical_queries.sql` (PostgreSQL 14 schema `p10`) dan direkonsiliasi 0 selisih dengan workbook `03-spreadsheet/Online-Retail-2010-2011.xlsx`.

| KPI | Rumus (SQL / Looker) | Penyebut & pengecualian | Nilai terverifikasi |
|---|---|---|---|
| **Retensi M+1 Matang** | `SUM(m1_retained_customer_flag) / SUM(mature_cohort_customer_flag)` | Hanya 3.974 pelanggan kohort matang (`2010-12` s.d. `2011-10`). Kohort `2011-11` dan `2011-12` dikecualikan karena Desember 2011 parsial (1–9 Des). | **23,65%** (940 / 3.974) |
| **Retensi M+1 Kohort 2011 (Sensitivitas)** | Sama seperti di atas dengan filter `cohort_month >= '2011-01-01'` | Mengecualikan kohort `2010-12` yang tersensor kiri (885 pelanggan, 36,61%). | **19,94%** (616 / 3.089) |
| **Tingkat Repeat** | `SUM(repeat_customer_flag) / SUM(is_first_invoice_flag)` | Seluruh 4.338 pelanggan teridentifikasi (`total_invoices >= 2`). | **65,58%** (2.845 / 4.338) |
| **Frekuensi Belanja** | `COUNT(invoice_no) / SUM(is_first_invoice_flag)` | 18.532 invoice positif bersih dibagi 4.338 pelanggan. | **4,27** invoice/pelanggan |
| **Nilai Rata-Rata Order (AOV)** | `SUM(revenue_gbp) / COUNT(invoice_no)` | £8.911.407,90 dibagi 18.532 invoice positif bersih. | **£480,87** |
| **Total Pendapatan Bersih** | `SUM(revenue_gbp)` | Seluruh invoice positif teridentifikasi; tidak termasuk pembatalan (`C`), penyesuaian (`A`), anonim, atau `UnitPrice <= 0`. | **£8.911.407,90** |

## Definisi segmen RFM (`dim_customer.rfm_segment`)
Dihitung terhadap tanggal acuan `2011-12-10` (satu hari setelah transaksi terakhir `2011-12-09`):
- **Champion**: `recency_days <= 30` dan `total_invoices >= 5` (802 pelanggan; 18,49% pelanggan; 60,60% pendapatan).
- **Loyal**: `recency_days <= 90` dan `total_invoices >= 3` di luar Champion (923 pelanggan; 21,28%; 18,98% pendapatan).
- **At Risk**: `recency_days > 90` dan `total_invoices >= 3` (285 pelanggan; 6,57%; 5,20% pendapatan).
- **Recent / New**: `recency_days <= 60` dan `total_invoices <= 2` (672 pelanggan; 15,49%; 5,66% pendapatan).
- **One-Time / Hibernating**: sisanya (`recency_days > 60` dan `total_invoices <= 2`; 1.656 pelanggan; 38,17%; 9,56% pendapatan).
