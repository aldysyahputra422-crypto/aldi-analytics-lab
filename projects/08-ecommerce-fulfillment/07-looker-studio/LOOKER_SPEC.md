# Spesifikasi Looker Studio · Project 08 (Olist 2017)

## 1. Sumber data

- **Konektor:** Google Sheets
- **Berkas:** Google Sheet hasil unggah `03-spreadsheet/Olist-2017.xlsx`
- **Tab & rentang:** `02_CLEAN_DATA!A1:S45102` (baris 1 = header, 45.101 baris pesanan tahun 2017)
- **Kelas data:** Observasi (Olist Brazilian E-Commerce Public Dataset, Kaggle, CC BY-NC-SA 4.0)

## 2. Tipe field sumber (`02_CLEAN_DATA`)

|Field|Tipe Looker Studio|Agregasi default|Catatan|
|---|---|---|---|
|`order_id`|Teks|Count Distinct|Kunci primer (1 baris = 1 pesanan)|
|`customer_id`|Teks|None|ID pembeli per pesanan|
|`order_status`|Teks|None|8 kode status Olist|
|`status_group`|Teks|None|`delivered`, `canceled`, `unavailable`, `in_progress`|
|`purchase_date`|Tanggal (`YYYY-MM-DD`)|None|Dimensi rentang tanggal utama|
|`month_start`|Tanggal (`YYYY-MM`)|None|Sumbu waktu bulanan|
|`approved_date`|Tanggal|None|Opsional (72 NULL)|
|`carrier_date`|Tanggal|None|Opsional (1.144 NULL)|
|`delivered_date`|Tanggal|None|Opsional (1.675 NULL)|
|`estimated_date`|Tanggal|None|Estimasi janji ke pelanggan|
|`customer_state`|Teks (Geo: Subdivision)|None|27 kode UF Brasil|
|`state_name`|Teks|None|Nama resmi IBGE|
|`ibge_region`|Teks|None|5 makro-wilayah IBGE|
|`delivered_eval_flag`|Angka|Sum|Penyebut SLA (`delivered` bertanggal)|
|`on_time_flag`|Angka|Sum|Pembilang tepat estimasi|
|`late_flag`|Angka|Sum|Pembilang terlambat|
|`canceled_flag`|Angka|Sum|Pembilang batal|
|`lead_time_days`|Angka|Average|Hari kalender `delivered_date - purchase_date` (NULL jika `delivered_eval_flag=0`)|
|`days_vs_estimate`|Angka|Average|Hari selisih `delivered_date - estimated_date`|

## 3. Calculated fields (rumus persis)

Catatan editor Looker Studio berbahasa Indonesia: pilih nama field dari daftar token bila memakai alias berspasi; atau gunakan langsung nama kolom sumber tanpa spasi berikut:

|Nama field|Tipe|Rumus persis|
|---|---|---|
|`Total Pesanan`|Angka|`COUNT(order_id)`|
|`Tepat Estimasi (%)`|Persen (2 desimal)|`SUM(on_time_flag) / SUM(delivered_eval_flag)`|
|`Tingkat Terlambat (%)`|Persen (2 desimal)|`SUM(late_flag) / SUM(delivered_eval_flag)`|
|`Tingkat Batal (%)`|Persen (2 desimal)|`SUM(canceled_flag) / COUNT(order_id)`|
|`Lead Time Rata-rata (hari)`|Angka (2 desimal)|`AVG(lead_time_days)`|

## 4. Tata letak satu halaman (`1600 × 1000 px`, latar terang `#FFFFFF`)

### Palet warna (DESIGN_STANDARD)
- **Navy (judul, header tabel, seri utama):** `#172F46`
- **Teal (metrik baik / tepat estimasi):** `#096C69`
- **Koral (metrik masalah / terlambat):** `#B94E46`
- **Abu (pembanding / garis bantu / teks sekunder):** `#5B6573` & `#C9CED6`

### Baris atas (`y: 0–90`)
- **Judul keputusan:** `Periode & wilayah mana perlu tinjauan kiriman terlambat?` (Arial Bold 20 pt, `#172F46`)
- **Subjudul:** `Observasi · Olist Brasil · 1 Jan–31 Des 2017 · 45.101 pesanan (1 baris = 1 pesanan) · Estimasi = janji ke pelanggan, bukan SLA kontrak`
- **Kontrol filter (kanan atas):**
  1. Rentang tanggal: `purchase_date` (default: 1 Jan 2017 – 31 Des 2017)
  2. Drop-down: `ibge_region` (5 wilayah IBGE)
  3. Drop-down: `customer_state` (27 kode UF)

### Baris KPI Scorecard (`y: 100–205`, 5 kartu sejajar)
1. **Total Pesanan:** `Total Pesanan` (`45.101`) — navy `#172F46`
2. **Tepat Estimasi:** `Tepat Estimasi (%)` (`94,35%`) — teal `#096C69`
3. **Kiriman Terlambat:** `SUM(late_flag)` (`2.453`) + pembanding `Tingkat Terlambat (%)` (`5,65%`) — koral `#B94E46`
4. **Lead Time Rata-rata:** `Lead Time Rata-rata (hari)` (`12,98 hari`) — navy `#172F46`
5. **Tingkat Batal:** `Tingkat Batal (%)` (`0,59%` · `265`) — abu `#5B6573`

### Baris visual tengah (`y: 220–585`, 2 kolom)
1. **Kiri (`x: 20–840`) — Tren Bulanan Tingkat Terlambat & Volume (Combo chart):**
   - Dimensi: `month_start` (urutan naik `Jan 2017` → `Des 2017`)
   - Metrik 1 (Batang, sumbu kiri dari 0, abu `#C9CED6`): `SUM(delivered_eval_flag)`
   - Metrik 2 (Garis, sumbu kanan dari 0%, koral `#B94E46`): `Tingkat Terlambat (%)`
   - Judul: `Lonjakan keterlambatan memuncak di November (12,40%) dan Desember (7,46%)`
2. **Kanan (`x: 860–1580`) — Perbandingan Makro-Wilayah IBGE (Horizontal bar chart):**
   - Dimensi: `ibge_region`
   - Metrik (sumbu dari 0%, koral `#B94E46` untuk Nordeste, navy `#172F46` lainnya): `Tingkat Terlambat (%)`
   - Urutan: `Tingkat Terlambat (%)` menurun
   - Judul: `Tingkat terlambat per makro-wilayah IBGE (%)`

### Baris visual bawah (`y: 600–975`, 3 kolom)
3. **Kiri (`x: 20–560`) — Lead Time vs Tingkat Terlambat per Negara Bagian (Scatter / Bar):**
   - Dimensi: `customer_state` (filter `delivered_eval_flag >= 100` pada chart atau tampilkan top 15)
   - Sumbu X (dari 0): `Lead Time Rata-rata (hari)`
   - Sumbu Y (dari 0%): `Tingkat Terlambat (%)`
   - Ukuran gelembung: `SUM(late_flag)`, warna: `ibge_region`
   - Judul: `Lead time vs tingkat terlambat per negara bagian`
4. **Tengah (`x: 580–1160`) — Tabel Pengecualian Negara Bagian (Table dengan heatmap koral pada `Tingkat Terlambat (%)`):**
   - Dimensi: `customer_state`, `state_name`, `ibge_region`
   - Metrik: `SUM(delivered_eval_flag)`, `SUM(late_flag)`, `Tingkat Terlambat (%)`, `Lead Time Rata-rata (hari)`
   - Urutan default: `SUM(late_flag)` menurun (RJ & SP teratas berdasarkan jumlah; dapat diurutkan menurut `Tingkat Terlambat (%)` untuk AL 20,71%, MA 15,26%, SE 14,52%)
   - Judul: `Tabel pengecualian negara bagian (urut jumlah terlambat)`
5. **Kanan (`x: 1180–1580`) — Distribusi Status Pesanan (Horizontal bar chart):**
   - Dimensi: `order_status`
   - Metrik (sumbu dari 0, navy `#172F46`): `Total Pesanan`
   - Urutan: `Total Pesanan` menurun
   - Judul: `Distribusi status pesanan (2017)`

## 5. Tabel nilai yang diharapkan untuk rekonsiliasi (dari `06-analytics/analysis/looker_scenarios.csv`)

Setiap angka di bawah berasal langsung dari PostgreSQL `p08.reporting_mart` dan wajib cocok dengan tampilan Looker Studio (selisih hitung = 0, pembulatan ≤ 0,01 poin persentase):

|Skenario filter|Total Pesanan|Delivered bertanggal|Tepat Estimasi|Terlambat|Tepat Estimasi (%)|Tingkat Terlambat (%)|Batal|Tingkat Batal (%)|Lead Time Rata-rata (hari)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|**Default:** Semua 2017 (1 Jan–31 Des 2017)|45.101|43.426|40.973|2.453|94,35%|5,65%|265|0,59%|12,98|
|**Filter 1:** Periode Nov–Des 2017 (`purchase_date` 2017-11-01 s.d. 2017-12-31)|13.217|12.801|11.486|1.315|89,73%|10,27%|48|0,36%|15,17|
|**Filter 2:** Wilayah `ibge_region = Nordeste` (setahun 2017)|4.531|4.346|3.870|476|89,05%|10,95%|20|0,44%|20,45|
|**Filter 3:** Negara bagian `customer_state = RJ` + Nov–Des 2017|1.831|1.758|1.316|442|74,86%|25,14%|10|0,55%|20,24|

## 6. Uji wajib sebelum publikasi

- Uji lintas-filter (klik `Nordeste` atau `RJ`) lalu tekan Reset.
- Uji filter kosong (mis. `ibge_region = Sul` + `customer_state = RJ`): kartu menampilkan `No data` tanpa error rumus.
- Uji akses publik tanpa login (mode penyamaran / incognito).
