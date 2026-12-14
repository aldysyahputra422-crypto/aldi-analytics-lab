# Temuan Bisnis & Rekomendasi · Project 08

Seluruh angka di bawah berasal dari kueri SQL yang dapat dijalankan ulang (`05-sql/analytical_queries.sql` dan `06-analytics/analysis/*.csv`).

## 1. Temuan utama

### A. Lonjakan musiman Q4 menyumbang lebih dari separuh keterlambatan setahun
- Pada **Q1–Q3 2017**, tingkat keterlambatan stabil rendah di **3,37%–3,92%** (Q1 3,78%, Q2 3,92%, Q3 3,37%).
- Pada **Q4 2017**, tingkat terlambat melonjak ke **8,69%** (1.502 dari 17.279 pesanan `delivered`).
- Puncaknya terjadi di **November 2017 (12,40% · 904 dari 7.288)** dan **Desember 2017 (7,46% · 411 dari 5.513)**.
- Dua bulan **November–Desember 2017** menyumbang **53,61% (1.315 dari 2.453)** seluruh keterlambatan sepanjang tahun.

### B. Rio de Janeiro (RJ) adalah penggerak utama lonjakan Nov–Des
- Sepanjang **Januari–Oktober 2017**, keterlambatan RJ berada di **4,32%** (182 dari 4.210 kiriman), hampir sama dengan rata-rata nasional.
- Pada **November 2017**, keterlambatan RJ melonjak ke **25,99%** (263 dari 1.012), lalu bertahan tinggi di **Desember 2017 sebesar 23,99%** (179 dari 746). Total Nov–Des RJ: **25,14% (442 dari 1.758)**.
- Uji sensitivitas tanpa RJ (`excluding_rj.csv`):
  - Desember nasional turun dari **7,46%** ke **4,87%**.
  - Wilayah Sudeste setahun penuh turun dari **5,09%** ke **3,71%**.
  - Q4 nasional turun dari **8,69%** ke **6,83%**.

### C. Nordeste mengalami keterlambatan struktural sepanjang tahun
- **Nordeste** mencatat tingkat terlambat tertinggi dari 5 makro-wilayah IBGE sebesar **10,95%** (476 dari 4.346 kiriman; 19,40% pangsa terlambat nasional dari 10,01% pangsa kiriman), dengan rata-rata lead time **20,45 hari** (dibanding Sudeste **11,10 hari**).
- Negara bagian dengan tingkat terlambat tertinggi pada volume `≥ 100` kiriman (`state.csv`):
  - **Alagoas (AL):** **20,71%** (41/198, lead time 25,37 hari)
  - **Maranhão (MA):** **15,26%** (56/367, lead time 21,63 hari)
  - **Sergipe (SE):** **14,52%** (27/186, lead time 23,93 hari)
  - **Paraíba (PB):** **12,15%** (30/247, lead time 21,98 hari)
  - **Piauí (PI):** **10,60%** (23/217, lead time 19,57 hari)
  - **Rio de Janeiro (RJ):** **10,46%** (624/5.968, lead time 14,74 hari)
  - **Rio Grande do Norte (RN):** **10,04%** (23/229, lead time 20,16 hari)
  - **Bahia (BA):** **10,02%** (153/1.527, lead time 19,50 hari)
- Sebaliknya, **São Paulo (SP)** menyumbang volume terlambat terbesar (**650 pesanan**, 26,50% pangsa nasional) karena skalanya (17.070 kiriman), tetapi tingkat terlambatnya rendah (**3,81%**, lead time 9,30 hari).

### D. Pembatalan relatif rendah
- Total pesanan batal: **265 pesanan (0,59%)**, plus **457 pesanan `unavailable` (1,01%)**. Masalah operasional utama pada data 2017 adalah keterlambatan kiriman, bukan pembatalan.

## 2. Rekomendasi operasional

|#|Pemilik|Aksi konkret|Ukuran keberhasilan & tenggat|
|---|---|---|---|
|1|**Kepala operasi logistik (koridor RJ)**|Audit kapasitas serah penjual dan transit rute RJ menjelang musim puncak Q4; terapkan penyangga tanggal estimasi khusus Nov–Des.|Tingkat terlambat RJ Q4 turun dari **20,19%** ke **≤ 8%** pada siklus puncak Q4 berikutnya.|
|2|**Tim pemantauan pemenuhan**|Pasang aturan peringatan bulanan otomatis per negara bagian bila tingkat terlambat **> 10%** pada **≥ 100** kiriman (`state_month_alerts.csv`). Uji mundur 2017 memicu 15 peringatan di 9 UF dan menandai **Bahia (BA)** sejak **September (16,77%)** dan **Oktober (10,13%)** — dua bulan sebelum puncak November.|Aturan aktif sebelum Q3; waktu respons tinjauan koridor ≤ 5 hari kerja sejak peringatan bulanan muncul.|
|3|**Manajer SLA wilayah Nordeste**|Kalibrasi ulang parameter `estimated_date` pada koridor **AL, MA, SE, PB, PI, RN, BA** yang membutuhkan rata-rata **19,50–25,37 hari** agar janji ke pelanggan realistis.|Tingkat terlambat Nordeste turun dari **10,95%** ke **≤ 6%** dalam satu kuartal setelah kalibrasi.|
