# Kamus Data

Kamus ini mendokumentasikan 22 kolom pada `p04.reporting_mart` dan tab `02_CLEAN_DATA` (`02_CLEAN_DATA!A1:V19595`), yang menjadi sumber tunggal untuk Looker Studio dan rekonsiliasi workbook.

**Grain:** 1 baris = 1 proses pengadaan barang/jasa berstatus selesai yang memiliki penetapan pemenang (`ocid`, unik, 19.594 baris).

|Kolom|Nama Field|Tipe|Nullable|Definisi|
|---|---|---|---|---|
|A|`ocid`|text|Tidak|Open Contracting ID unik per proses pengadaan|
|B|`award_id`|text|Tidak|ID penetapan pemenang (1:1 dengan `ocid` dalam lingkup ini)|
|C|`award_date`|date|Tidak|Tanggal kalender penetapan (`YYYY-MM-DD`, seluruhnya tahun 2023)|
|D|`month_start`|date|Tidak|Tanggal hari pertama bulan penetapan (`YYYY-MM-01`)|
|E|`quarter_label`|text|Tidak|Label triwulan (`2023-Q1` .. `2023-Q4`)|
|F|`buyer_id`|text|Ya|Kode instansi pembeli; NULL pada 3 baris tanpa `buyer_id` di sumber|
|G|`buyer_name`|text|Tidak|Nama instansi pembeli (`Tidak tercatat` untuk 3 baris NULL)|
|H|`buyer_type`|text|Tidak|Jenis instansi dari prefiks `buyer_id` (`Kementerian`, `Lembaga`, `Pemerintah Daerah`, `Instansi Khusus`, `BUMD`, `Perguruan Tinggi Negeri`, `Pemda (Kode N)`, `Tidak tercatat`)|
|I|`procuring_entity_name`|text|Tidak|Nama LPSE penyelenggara setelah pembakuan ejaan PE 25|
|J|`category`|text|Tidak|Kategori utama: `Barang` atau `Jasa`|
|K|`subcategory`|text|Tidak|Subkategori: `Barang`, `Jasa Konsultansi`, atau `Jasa Lainnya`|
|L|`supplier_code`|text|Tidak|Kode pemasok kanonik anonim (`SUP-00001`..`SUP-06654`), atau `MULTI` untuk 1 penetapan multi-pemasok|
|M|`award_value_idr`|numeric(18,2)|Tidak|Nilai penetapan pemenang dalam Rupiah (IDR), `> 0`|
|N|`tender_min_value_idr`|numeric(18,2)|Tidak|Nilai HPS/pagu sumber dalam Rupiah (IDR), `> 0`|
|O|`award_to_min_ratio`|numeric(10,4)|Tidak|Rasio `award_value_idr / tender_min_value_idr`|
|P|`supplier_count`|smallint|Tidak|Jumlah pemasok pemenang pada penetapan (`1` pada 19.593 baris, `2` pada 1 baris)|
|Q|`eligible_concentration_flag`|smallint|Tidak|`1` jika `supplier_count = 1` dan `buyer_id IS NOT NULL` (19.590 baris); `0` untuk 4 baris lainnya|
|R|`multi_supplier_flag`|smallint|Tidak|`1` jika `supplier_count > 1` (1 baris); `0` lainnya|
|S|`placeholder_pub_date_flag`|smallint|Tidak|`1` jika `tender_datePublished` sumber bertahun `1970` (48 baris); `0` lainnya|
|T|`days_pub_to_award`|integer|Ya|Selisih hari `award_date - tender_date_published`; NULL untuk 48 baris placeholder `1970`|
|U|`eligible_value_idr`|numeric(18,2)|Tidak|`award_value_idr` bila `eligible_concentration_flag = 1`, selain itu `0`|
|V|`in_buyer_top5_flag`|smallint|Tidak|`1` jika pemasok termasuk 5 pemasok terbesar (berdasarkan nilai layak) pada pembelinya; `0` lainnya|
