# Katalog KPI

Seluruh rumus direkonsiliasi langsung dari [05-sql/analytical_queries.sql](../05-sql/analytical_queries.sql) dan [06-analytics/analysis/kpi.csv](../06-analytics/analysis/kpi.csv).

|KPI|Definisi & Rumus|Pembilang|Penyebut|Nilai 2023 (Terverifikasi)|Aturan Agregasi & Catatan|
|---|---|---|---|---|---|
|Total Nilai Penetapan|Jumlah nilai seluruh penetapan barang & jasa selesai|`SUM(award_value_idr)`|—|**Rp71.603.554.198.483,67** (Rp71,60 T)|Aditif penuh di semua dimensi|
|Cakupan Populasi Konsentrasi|Persentase penetapan yang layak masuk perhitungan HHI & Top-N|`SUM(eligible_concentration_flag)`|`COUNT(*)`|**99,98%** (19.590 / 19.594)|Mengeluarkan 1 multi-pemasok + 3 tanpa `buyer_id`|
|Total Nilai Layak Konsentrasi|Jumlah nilai penetapan pada populasi layak konsentrasi|`SUM(eligible_value_idr)`|—|**Rp71.590.775.978.833,50** (Rp71,59 T)|Aditif; menjadi penyebut HHI dan pangsa Top-N|
|HHI Agregat Nasional|Herfindahl-Hirschman Index pada skala 0–10.000|`SUM((100 * val_s / total_elig)^2)`|—|**91,4** (Rendah `<1.500`)|Non-aditif; dihitung ulang pada setiap level agregasi|
|HHI Pembeli|HHI per `buyer_id` pada populasi layak|`SUM((100 * val_{b,s} / total_b)^2)`|—|7 pembeli material ≥2.500|Ambang standar: Rendah `<1.500`, Sedang `1.500–2.499`, Tinggi `≥2.500`|
|HHI Ex-Max (Uji Sensitivitas)|HHI pembeli setelah 1 penetapan tunggal terbesar dikeluarkan|`SUM((100 * val_{b,s,ex} / total_{b,ex})^2)`|—|3 dari 7 pembeli tetap ≥2.500|Membedakan konsentrasi akibat 1 paket raksasa vs struktural lintas paket|
|Pangsa Top-5 / Top-10 Nasional|Porsi nilai 5 dan 10 pemasok terbesar secara nasional|`SUM(top_k_supplier_value)`|`SUM(eligible_value_idr)`|**16,91%** (Top-5) · **25,41%** (Top-10)|Non-aditif; dihitung per irisan|
|Pangsa Top-5 Tertimbang Pembeli|Porsi nilai penetapan yang dimenangkan Top-5 pemasok di masing-masing pembeli|`SUM(eligible_value_idr WHERE in_buyer_top5_flag=1)`|`SUM(eligible_value_idr)`|**41,16%**|Dapat dihitung langsung di Looker Studio dari `02_CLEAN_DATA`|
|Rasio Nilai Penetapan / HPS|Perbandingan harga penetapan terhadap pagu/HPS sumber|`award_value_idr`|`tender_min_value_idr`|Median **0,9757** · Rata-rata **0,9438**|Non-aditif; laporkan median/rata-rata, bukan jumlah|
|Jeda Publikasi ke Penetapan|Selisih hari kalender publikasi tender ke tanggal penetapan|`award_date - tender_date_published`|19.546 baris valid|Median **31,0 hari**|Mengeluarkan 48 baris tanggal publikasi placeholder `1970-01-01`|
