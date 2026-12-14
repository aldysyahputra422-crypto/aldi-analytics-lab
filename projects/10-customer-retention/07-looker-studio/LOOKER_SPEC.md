# Spesifikasi Looker Studio · Project 10 (Retensi Pelanggan)

## Sumber data
- **Google Sheet**: tab `02_CLEAN_DATA`, rentang **`02_CLEAN_DATA!A1:W18533`** (18.532 baris invoice positif bersih, 23 kolom; header di baris 1).
- **Kelas data**: Observasi (UCI Online Retail, id 352, CC BY 4.0, 2010-12-01 s.d. 2011-12-09). Bukan data Indonesia; bukan simulasi.
- **Grain**: satu baris = satu invoice positif bersih (`invoice_no`). Flag 0/1 tingkat pelanggan hanya bernilai `1` pada invoice pertama tiap pelanggan (`is_first_invoice_flag = 1`) sehingga agregasi `SUM(...)` di Looker Studio tidak menghitung ganda pelanggan.

## Tipe tiap field (23 kolom sumber)

| Kolom | Nama field | Tipe Looker Studio | Agregasi default | Keterangan |
|---|---|---|---|---|
| A | `invoice_no` | Text | Count Distinct | Kunci unik invoice bersih (PK) |
| B | `invoice_date` | Date (`YYYY-MM-DD`) | None | Tanggal invoice |
| C | `order_month` | Date (`YYYY-MM-DD`) | None | Awal bulan order |
| D | `order_month_label` | Text | None | Label `YYYY-MM` |
| E | `customer_id` | Text | Count Distinct | ID pelanggan (diperlakukan sebagai kategori/teks) |
| F | `cohort_month` | Date (`YYYY-MM-DD`) | None | Awal bulan invoice pertama |
| G | `cohort_label` | Text | None | Label kohort `YYYY-MM` |
| H | `cohort_status` | Text | None | `Matang` (2010-12 s.d. 2011-10) atau `Tersensor` (2011-11, 2011-12) |
| I | `country_name` | Text | None | Negara invoice (37 negara) |
| J | `region_group` | Text | None | `United Kingdom` atau `International` |
| K | `first_order_tier` | Text | None | `<£150`, `£150–£300`, `£300–£600`, `≥£600` |
| L | `rfm_segment` | Text | None | `Champion`, `Loyal`, `At Risk`, `Recent / New`, `One-Time / Hibernating` |
| M | `invoice_seq` | Number | Average | Urutan invoice pelanggan (1, 2, …) |
| N | `month_offset` | Number | Average | Selisih bulan dari bulan kohort (0..12) |
| O | `line_item_count` | Number | Sum | Jumlah baris item pada invoice |
| P | `total_quantity` | Number | Sum | Total kuantitas item pada invoice |
| Q | `revenue_gbp` | Currency (GBP) | Sum | Total nilai invoice bersih (£) |
| R | `is_first_invoice_flag` | Number | Sum | `1` pada invoice pertama pelanggan, `0` lainnya |
| S | `mature_cohort_customer_flag` | Number | Sum | `1` pada invoice pertama pelanggan kohort matang |
| T | `m1_retained_customer_flag` | Number | Sum | `1` pada invoice pertama pelanggan matang yang aktif di M+1 |
| U | `repeat_customer_flag` | Number | Sum | `1` pada invoice pertama pelanggan dengan ≥2 invoice |
| V | `is_m1_invoice_flag` | Number | Sum | `1` bila invoice jatuh pada `month_offset = 1` |
| W | `is_partial_month_flag` | Number | Sum | `1` untuk Desember 2011 (1–9 Des parsial) |

## Calculated fields (rumus persis di Looker Studio)

| Nama field | Tipe | Rumus Looker Studio |
|---|---|---|
| `Pelanggan Unik` | Number | `SUM(is_first_invoice_flag)` |
| `Pelanggan Kohort Matang` | Number | `SUM(mature_cohort_customer_flag)` |
| `Pelanggan Retensi M+1` | Number | `SUM(m1_retained_customer_flag)` |
| `Retensi M+1 Matang` | Percent | `SUM(m1_retained_customer_flag) / NULLIF(SUM(mature_cohort_customer_flag), 0)` |
| `Tingkat Repeat` | Percent | `SUM(repeat_customer_flag) / NULLIF(SUM(is_first_invoice_flag), 0)` |
| `Frekuensi Belanja` | Number (2 dec) | `COUNT(invoice_no) / NULLIF(SUM(is_first_invoice_flag), 0)` |
| `AOV (£)` | Currency (GBP) | `SUM(revenue_gbp) / NULLIF(COUNT(invoice_no), 0)` |

## Tata letak SATU halaman (1600 × 1000 px)

### Palet warna (DESIGN_STANDARD)
- **Navy** `#172F46`: judul, header tabel, batang utama.
- **Teal** `#096C69`: aksen pembanding, garis sekunder, badge status.
- **Koral** `#B94E46`: sorotan kohort retensi M+1 terendah (`2011-03`, 15,04%) dan tier `<£300`.
- **Abu** `#5B6573` / `#C9CED6`: teks sekunder, garis grid, border kartu.

### Baris atas (y: 0–96 px)
- **Judul keputusan**: `Prioritas Retensi CRM: Kohort 2011-03 & Pembeli Awal <£300` (Navy `#172F46`, Arial Bold 22 pt).
- **Subjudul**: `Periode 2010-12 s.d. 2011-12 (Des 2011 parsial 1–9 Des; 2010-12 tersensor kiri) · Data Observasi (UCI Online Retail, CC BY 4.0)`.
- **Kontrol filter (kanan atas, 3 kontrol)**:
  1. Date range control: `invoice_date` (default: 2010-12-01 s.d. 2011-12-09).
  2. Drop-down list: `region_group` (`United Kingdom`, `International`).
  3. Drop-down list: `cohort_label` (`2010-12` s.d. `2011-12`).

### Baris KPI Scorecard (y: 108–208 px, 5 kartu sejajar)
1. **Retensi M+1 Matang** → `Retensi M+1 Matang` (target rekonsiliasi: **23,65%**; catatan kecil: 19,94% tanpa Des 2010).
2. **Tingkat Repeat** → `Tingkat Repeat` (**65,58%**; 2.845 dari 4.338 pelanggan).
3. **Frekuensi Belanja** → `Frekuensi Belanja` (**4,27** invoice/pelanggan).
4. **Invoice Bersih** → `COUNT(invoice_no)` (**18.532**).
5. **Pendapatan Bersih** → `SUM(revenue_gbp)` (**£8.911.407,90**; AOV £480,87).

### Baris tengah — 2 visualisasi utama (y: 224–584 px)
1. **Chart 1 (kiri, 820×350 px) — Tren Retensi M+1 per Kohort Matang (Column chart)**
   - Filter chart: `cohort_status = "Matang"`.
   - Dimensi: `cohort_label` (urut menaik `2010-12` → `2011-10`).
   - Metrik: `Retensi M+1 Matang`.
   - Sumbu Y: **mulai dari 0%** hingga 45% (wajib mulai dari 0).
   - Warna kondisional: `#B94E46` untuk `Retensi M+1 Matang < 0.16` (`2011-03` = 15,04%), `#096C69` untuk `2010-12` (tersensor kiri, 36,61%), `#172F46` untuk kohort lain.
2. **Chart 2 (kanan, 740×350 px) — Tren Invoice & Pendapatan Bulanan (Combo chart)**
   - Dimensi: `order_month_label` (urut menaik `2010-12` → `2011-12`).
   - Metrik batang (sumbu kiri, mulai dari 0): `SUM(revenue_gbp)` (Navy `#172F46`).
   - Metrik garis (sumbu kanan, mulai dari 0): `COUNT(invoice_no)` (Teal `#096C69`).
   - Anotasi statis di sudut kanan: `2011-12 parsial (1–9 Des)`.

### Baris bawah — 3 visualisasi perbandingan & pengecualian (y: 600–980 px)
3. **Chart 3 (kiri, 490×370 px) — Retensi M+1 menurut Tier Order Pertama (Horizontal bar chart)**
   - Filter chart: `cohort_status = "Matang"`.
   - Dimensi: `first_order_tier`.
   - Metrik: `Retensi M+1 Matang` (sumbu X mulai dari 0%).
   - Urutan: `<£150`, `£150–£300`, `£300–£600`, `≥£600`.
   - Warna: `#B94E46` untuk `<£150` (20,23%) dan `£150–£300` (19,30%); `#096C69` untuk `≥£300` (27,03% dan 28,28%).
4. **Chart 4 (tengah, 490×370 px) — Komposisi Segmen RFM (Bar chart)**
   - Dimensi: `rfm_segment`.
   - Metrik 1: `SUM(revenue_gbp)` (Navy `#172F46`); Metrik 2: `Pelanggan Unik` (Teal `#096C69`).
   - Urutan: `SUM(revenue_gbp)` menurun (`Champion` £5,40 juta / 60,60% di paling atas).
5. **Chart 5 (kanan, 560×370 px) — Tabel Pengecualian Kohort Matang (Table, diurutkan menurut metrik masalah)**
   - Filter chart: `cohort_status = "Matang"`.
   - Dimensi: `cohort_label`.
   - Metrik: `Pelanggan Kohort Matang`, `Pelanggan Retensi M+1`, `Retensi M+1 Matang`, `Tingkat Repeat`, `SUM(revenue_gbp)`.
   - **Urutan default**: `Retensi M+1 Matang` **menaik** (kohort terlemah `2011-03` = 15,04% muncul di baris pertama, diikuti `2011-06` = 17,36% dan `2011-07` = 18,09%).
   - Conditional formatting: sorot koral `#B94E46` bila `Retensi M+1 Matang < 0.19`.

## Tabel rekonsiliasi (nilai yang diharapkan di Looker Studio vs PostgreSQL `p10.reporting_mart`)

| Skenario filter | Invoice | Pelanggan | Repeat (%) | Frekuensi | Kohort matang | Retensi M+1 (n) | Retensi M+1 (%) | Pendapatan (£) | AOV (£) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Default (Semua data)** | 18.532 | 4.338 | 65,58% | 4,27 | 3.974 | 940 | **23,65%** | 8.911.407,90 | 480,87 |
| **Filter 1**: `region_group = International` | 1.886 | 418 | 65,79% | 4,51 | 385 | 99 | **25,71%** | 1.603.016,35 | 849,96 |
| **Filter 2**: `cohort_label = 2011-03` | 1.611 | 452 | 72,12% | 3,56 | 452 | 68 | **15,04%** | 643.758,94 | 399,60 |

*Semua angka di atas diverifikasi langsung terhadap `p10.reporting_mart` di PostgreSQL 14. Toleransi rekonsiliasi: 0 selisih untuk hitungan bulat, ≤0,01 poin persentase untuk pembulatan.*
