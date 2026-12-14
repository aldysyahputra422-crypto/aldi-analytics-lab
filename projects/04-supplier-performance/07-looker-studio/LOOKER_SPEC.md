# Spesifikasi Looker Studio · Proyek 04 (Konsentrasi Pemasok Pengadaan)

## 1. Sumber Data

- **Konektor:** Google Sheets
- **Spreadsheet:** `ICW-OCDS-2023` (placeholder tautan: `SHEET_URL`)
- **Tab dan rentang persis:** `02_CLEAN_DATA!A1:V19595` (1 baris header + 19.594 baris penetapan barang & jasa 2023; 1 baris = 1 proses pengadaan dengan penetapan / `ocid`).
- **Kelas data:** Observasi — Indonesia Corruption Watch (ICW) melalui Open Contracting Partnership (OCP Publication 101, ODbL 1.0). Nama pemasok dianonimkan secara deterministik menjadi `SUP-00001`..`SUP-06654` (`MULTI` untuk 1 penetapan multi-pemasok).

## 2. Tipe Field Sumber (`02_CLEAN_DATA`)

|Kolom|Field|Tipe Looker Studio|Agregasi default|Catatan|
|---|---|---|---|---|
|A|`ocid`|Text|Count Distinct|Kunci unik proses pengadaan|
|B|`award_id`|Text|Count Distinct|Kunci unik penetapan|
|C|`award_date`|Date (`YYYY-MM-DD`)|None|Tanggal penetapan (dimensi tanggal utama)|
|D|`month_start`|Date (`YYYY-MM-DD`)|None|Awal bulan penetapan|
|E|`quarter_label`|Text|None|`2023-Q1` .. `2023-Q4`|
|F|`buyer_id`|Text|None|Kosong pada 3 baris|
|G|`buyer_name`|Text|None|Nama pembeli (`Tidak tercatat` untuk 3 baris)|
|H|`buyer_type`|Text|None|Jenis instansi dari prefiks `buyer_id`|
|I|`procuring_entity_name`|Text|None|Nama LPSE penyelenggara|
|J|`category`|Text|None|`Barang` / `Jasa`|
|K|`subcategory`|Text|None|`Barang` / `Jasa Konsultansi` / `Jasa Lainnya`|
|L|`supplier_code`|Text|Count Distinct|Kode pemasok anonim (`SUP-xxxxx` atau `MULTI`)|
|M|`award_value_idr`|Currency (IDR)|Sum|Nilai penetapan (Rp)|
|N|`tender_min_value_idr`|Currency (IDR)|Sum|Nilai HPS/pagu sumber (Rp)|
|O|`award_to_min_ratio`|Number|Average|Rasio nilai penetapan terhadap HPS|
|P|`supplier_count`|Number|Sum|Jumlah pemasok pada penetapan|
|Q|`eligible_concentration_flag`|Number|Sum|1 = layak hitung konsentrasi (19.590 baris), 0 = dikecualikan (4 baris)|
|R|`multi_supplier_flag`|Number|Sum|1 = multi-pemasok (1 baris)|
|S|`placeholder_pub_date_flag`|Number|Sum|1 = tanggal publikasi `1970-01-01` (48 baris)|
|T|`days_pub_to_award`|Number|Average|Selisih hari publikasi ke penetapan (NULL untuk 48 placeholder)|
|U|`eligible_value_idr`|Currency (IDR)|Sum|Nilai penetapan layak konsentrasi (`award_value_idr` jika flag=1, else 0)|
|V|`in_buyer_top5_flag`|Number|Sum|1 = pemasok termasuk 5 besar tahunan 2023 pembeli berdasarkan nilai layak (dihitung penuh setahun di `reporting_mart`)|

## 3. Calculated Fields (Rumus Persis Looker Studio)

|Nama Field|Tipe|Rumus Persis|
|---|---|---|
|`Jumlah Penetapan`|Number|`COUNT_DISTINCT(ocid)`|
|`Penetapan Layak Konsentrasi`|Number|`SUM(eligible_concentration_flag)`|
|`Cakupan Konsentrasi (%)`|Percent|`SUM(eligible_concentration_flag) / COUNT_DISTINCT(ocid)`|
|`Total Nilai Layak (Rp)`|Currency (IDR)|`SUM(eligible_value_idr)`|
|`Jumlah Pembeli Aktif`|Number|`COUNT_DISTINCT(buyer_id)`|
|`Jumlah Pemasok Layak`|Number|`COUNT_DISTINCT(CASE WHEN eligible_concentration_flag = 1 THEN supplier_code ELSE NULL END)`|
|`Nilai Top-5 Tahunan Pembeli (Rp)`|Currency (IDR)|`SUM(CASE WHEN eligible_concentration_flag = 1 AND in_buyer_top5_flag = 1 THEN eligible_value_idr ELSE 0 END)`|
|`Pangsa Top-5 Tahunan Pembeli (%)`|Percent|`SUM(CASE WHEN eligible_concentration_flag = 1 AND in_buyer_top5_flag = 1 THEN eligible_value_idr ELSE 0 END) / SUM(eligible_value_idr)`|
|`Rata-rata Rasio Nilai/HPS`|Number|`AVG(award_to_min_ratio)`|
|`Rata-rata Jeda Publikasi (Hari)`|Number|`AVG(days_pub_to_award)`|
|`Penetapan Dikecualikan`|Number|`SUM(CASE WHEN eligible_concentration_flag = 0 THEN 1 ELSE 0 END)`|

> Catatan penting perilaku filter: Looker Studio pada konektor Google Sheets tidak mendukung *window function* per pembeli (`RANK() OVER (PARTITION BY buyer_id)`). Karena `in_buyer_top5_flag` dihitung pada lingkup penuh 2023, saat filter tanggal atau kategori aktif, `Pangsa Top-5 Tahunan Pembeli (%)` mengukur **porsi belanja terfilter yang dimenangkan oleh 5 pemasok terbesar tahunan 2023 pembeli tersebut** (bukan peringkat Top-5 yang dihitung ulang khusus sub-periode/kategori). Contoh: pada Q4, pembeli yang 5 pemasok tahunannya tidak menang di Q4 akan menunjukkan 0% pada irisan Q4. Untuk pemeringkatan prioritas pembeli dan HHI eksak (termasuk uji sensitivitas tanpa 1 paket terbesar), gunakan tampilan default 2023 penuh atau jalankan ulang `05-sql/analytical_queries.sql` di PostgreSQL.

## 4. Tata Letak: Satu Halaman `1600 × 1000 px`

### Palet Warna (`DESIGN_STANDARD.md`)
- Primer (header, judul, batang utama): Navy `#172F46`
- Sekunder (nilai layak, perbandingan): Teal `#096C69`
- Peringatan / pengecualian (konsentrasi tinggi): Koral `#B94E46`
- Netral (sumbu, grid, label): Abu `#5B6573` / `#C9CED6`
- Latar kanvas: `#FFFFFF`, font: `Arial`

### Baris 1 — Header & Filter (`y: 0..100`)
- **Judul keputusan (`x: 20, y: 12, w: 900`):** `Konsentrasi nilai penetapan pengadaan barang & jasa 2023`
- **Subjudul (`x: 20, y: 46, w: 900`):** `Keputusan: pembeli mana yang konsentrasi penetapannya perlu ditinjau? · Periode: Jan–Des 2023 · Data observasi (ICW/OCP, ODbL)`
- **Kontrol filter kanan (`x: 940..1580, y: 16..76`):**
  1. Rentang tanggal (`award_date`, default `2023-01-01` s.d. `2023-12-31`)
  2. Drop-down `category` (`Barang`, `Jasa`)
  3. Drop-down `buyer_type` (`Kementerian`, `Lembaga`, `Pemerintah Daerah`, dll.)

### Baris 2 — 5 KPI Scorecard (`y: 112..212`)
1. **Total Nilai Layak (Rp)** — `Total Nilai Layak (Rp)` (Navy `#172F46`)
2. **Penetapan Layak** — `Penetapan Layak Konsentrasi` + label cakupan `Cakupan Konsentrasi (%)`
3. **Pembeli Aktif** — `Jumlah Pembeli Aktif`
4. **Pemasok Kanonik Layak** — `Jumlah Pemasok Layak`
5. **Pangsa Top-5 Tertimbang (%)** — `Pangsa Top-5 Tahunan Pembeli (%)` (Koral `#B94E46`)

### Baris 3 — Tren & Perbandingan (`y: 228..560`)
1. **Chart 1 (kiri, `x: 20..790`): Tren Nilai & Jumlah Penetapan Bulanan** (Combo bar + line)
   - Dimensi: `month_start` (format `MMM YYYY`), urut naik `month_start`
   - Metrik batang (Navy `#172F46`): `Total Nilai Layak (Rp)`, sumbu kiri mulai dari `0`
   - Metrik garis (Teal `#096C69`): `Penetapan Layak Konsentrasi`, sumbu kanan mulai dari `0`
2. **Chart 2 (tengah-kanan, `x: 810..1190`): Nilai Penetapan per Jenis Instansi** (Horizontal bar)
   - Dimensi: `buyer_type`
   - Metrik: `Total Nilai Layak (Rp)` (Teal `#096C69`), urut turun `Total Nilai Layak (Rp)`, sumbu mulai dari `0`
3. **Chart 3 (kanan, `x: 1210..1580`): Nilai & Rasio per Subkategori** (Horizontal bar)
   - Dimensi: `subcategory`
   - Metrik: `Total Nilai Layak (Rp)` (Navy `#172F46`) dan `Rata-rata Rasio Nilai/HPS` (tooltip), urut turun nilai, sumbu mulai dari `0`

### Baris 4 — Tabel Pengecualian & Distribusi Pembeli (`y: 576..980`)
4. **Chart 4 (kiri-tengah, `x: 20..1020`): Tabel Pengecualian Pembeli (Prioritas Tinjau)**
   - Dimensi: `buyer_name`, `buyer_type`
   - Metrik: `Penetapan Layak Konsentrasi`, `Jumlah Pemasok Layak`, `Total Nilai Layak (Rp)`, `Pangsa Top-5 Tahunan Pembeli (%)`
   - Filter chart: `Penetapan Layak Konsentrasi >= 20` DAN `Total Nilai Layak (Rp) >= 100000000000` (Rp100 miliar)
   - Urutan: turun menurut `Pangsa Top-5 Tahunan Pembeli (%)` (warna kondisional koral `#B94E46` untuk `>= 70%`)
5. **Chart 5 (kanan, `x: 1040..1580`): 10 Pembeli Terbesar menurut Nilai Layak** (Horizontal bar)
   - Dimensi: `buyer_name`
   - Metrik: `Total Nilai Layak (Rp)` (Navy `#172F46`)
   - Urutan: turun menurut `Total Nilai Layak (Rp)`, batas 10 baris, sumbu mulai dari `0`

## 5. Tabel Nilai Harapan untuk Rekonsiliasi

Sumber kebenaran: kueri `looker_scenarios` di [05-sql/analytical_queries.sql](../05-sql/analytical_queries.sql) dan [06-analytics/analysis/looker_scenarios.csv](../06-analytics/analysis/looker_scenarios.csv).

|Skenario|Jumlah Penetapan|Penetapan Layak|Total Nilai Layak (Rp)|Pembeli Aktif|Pemasok Layak|Pangsa Top-5 Tertimbang (%)|Rata-rata Rasio Nilai/HPS|
|---|---:|---:|---:|---:|---:|---:|---:|
|**Default:** Semua 2023|19.594|19.590|71.590.775.978.833,50|553|6.652|41,16%|0,9438|
|**Filter 1:** `category = Barang`|3.627|3.626|32.849.850.939.081,20|323|2.207|26,36%|0,9522|
|**Filter 2:** `buyer_type = Kementerian` & `award_date` Okt–Des 2023|526|526|2.889.963.528.005,34|24|424|50,10%|0,9311|

> Catatan jumlah pemasok: total pemasok kanonik di tabel `supplier` adalah 6.654; 2 pemasok hanya muncul pada baris yang dikecualikan dari populasi konsentrasi (1 penetapan multi-pemasok dan 3 baris tanpa `buyer_id`), sehingga `Jumlah Pemasok Layak` pada `02_CLEAN_DATA` tepat **6.652**.
