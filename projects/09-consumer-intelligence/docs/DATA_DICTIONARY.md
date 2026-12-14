# Kamus data

Kolom **Asal**: `Sumber` = nilai CFPB tanpa perubahan arti; `Turunan` = dihitung dalam pipeline. Semua kolom turunan dapat dihitung ulang dari kolom sumber.

## Mart pelaporan (`reporting_mart`, tab `02_CLEAN_DATA`)

|Kolom|Tipe|Asal|Arti dan aturan|
|---|---|---|---|
|complaint_id|bigint|Sumber|`Complaint ID`. Kunci grain, unik. Diterbitkan CFPB.|
|date_received|date|Sumber|`Date received`, timestamp UTC dipotong ke tanggal.|
|month_start|date|Turunan|Tanggal pertama bulan dari `date_received`.|
|product|text|Sumber|`Product`, 2 nilai.|
|sub_product|text|Sumber|`Sub-product`, 12 nilai. Tiap sub-produk milik tepat satu produk.|
|issue|text|Sumber|`Issue`, 21 nilai.|
|sub_issue|text, boleh NULL|Sumber|`Sub-issue`, 19 nilai. NULL pada 17.371 aduan; tidak diisi.|
|company|text|Sumber|`Company`, 436 nama badan seperti diterbitkan CFPB.|
|state|char(2), boleh NULL|Sumber|`State`. NULL pada 965 aduan. 5 nilai nama penuh diganti kode USPS `UM`.|
|state_name|text|Turunan|Dari [referensi negara bagian](../02-data/reference/state.csv). `Not provided` bila state NULL.|
|census_region|text|Turunan|Wilayah Biro Sensus AS, ditambah `Territory`, `Military mail`, `Not provided`.|
|submitted_via|text|Sumber|`Submitted via`, 4 kanal.|
|company_response|text|Sumber|`Company response to consumer`, 4 status akhir.|
|timely_response|text|Sumber|`Timely response?`, `Yes` atau `No`.|
|late_flag|0/1|Turunan|1 bila `timely_response = No`.|
|monetary_relief_flag|0/1|Turunan|1 bila status `Closed with monetary relief`. **Hitungan aduan, bukan nilai uang.**|
|any_relief_flag|0/1|Turunan|1 bila ganti rugi uang atau non-uang.|
|older_american_flag|0/1|Turunan|1 bila `Tags` memuat `Older American`.|
|servicemember_flag|0/1|Turunan|1 bila `Tags` memuat `Servicemember`.|
|days_to_company|smallint ≥ 0|Turunan|`Date sent to company − Date received`, dalam hari kalender. Jeda penerusan oleh CFPB, **bukan waktu respons perusahaan**.|

## Kolom sumber yang tidak masuk mart

|Kolom|Perlakuan|
|---|---|
|ZIP code|Dihapus dari semua lapisan publik.|
|Company public response|Disimpan di tabel `public_response` (9 nilai), tidak dipakai di dashboard.|
|Tags|Dipecah ke `complaint_tag` (4.311 tautan) dan dua flag.|
|Date sent to company|Disimpan di `complaint`; mart memakai `days_to_company`.|
|Consumer complaint narrative|Tidak diambil dalam ekstrak.|

## Field Looker Studio

Nama field diterjemahkan (misalnya `issue` → `Isu`, `company` → `Perusahaan`, `census_region` → `Wilayah`). Rumus ukuran ada di [katalog KPI](KPI_CATALOG.md).
