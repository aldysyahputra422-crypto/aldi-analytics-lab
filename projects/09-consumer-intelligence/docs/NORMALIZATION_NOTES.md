# Catatan normalisasi

Diagram: [logis](../04-erd/logical.png), [fisik](../04-erd/physical.png), [star schema](../04-erd/star.png), [lineage](../04-erd/lineage.png), [draw.io yang bisa disunting](../04-erd/model.drawio). DDL: [create_tables.sql](../05-sql/create_tables.sql), [constraints.sql](../05-sql/constraints.sql).

## Dependensi fungsional yang diuji

|Dependensi|Bukti|
|---|---|
|complaint_id → semua atribut aduan|Complaint ID unik di 23.074 baris|
|sub_product → product|Tiap sub-produk muncul di satu produk saja (`assert` di run.py)|
|sub_issue → issue|Tiap sub-isu muncul di satu isu saja|
|state_code → state_name, census_region|Referensi negara bagian|
|company_response → is_monetary_relief, is_any_relief|Ditentukan dari teks status|

Yang **tidak** berlaku dan tidak dipaksakan: issue ↛ product (`Unexpected or other fees` ada di kedua produk), company ↛ product, company ↛ state.

## 1NF

`Tags` berisi beberapa nilai dalam satu sel (misalnya `Older American, Servicemember`). Kolom ini dipecah menjadi tabel penghubung `complaint_tag (complaint_id, tag_id)`. Hasilnya 4.311 tautan dari 3.873 aduan bertag; 438 aduan memiliki kedua tag.

## 2NF

Semua tabel memakai kunci tunggal, kecuali `complaint_tag` yang tidak punya atribut non-kunci. Tidak ada dependensi parsial.

## 3NF

Atribut yang bergantung pada atribut non-kunci dipindah ke tabelnya sendiri:

- Nama produk bergantung pada sub-produk → `sub_product.product_id → product`.
- Nama wilayah bergantung pada kode negara bagian → `state`.
- Flag ganti rugi bergantung pada status respons → `company_response`.
- Sub-isu dikunci gabungan `(sub_issue_id, issue_id)`, sehingga FK gabungan di `complaint` menolak sub-isu dari isu lain.

**Pengecualian yang disengaja:** `complaint` menyimpan `issue_id` dan `sub_issue_id` sekaligus. Pada 5.703 aduan bersub-isu ada dependensi transitif `sub_issue_id → issue_id`, tetapi 17.371 aduan tidak punya sub-isu, sehingga `issue_id` tetap harus ada di `complaint`. Konsistensinya dijaga FK gabungan. Keunikan nama sub-isu dibatasi per isu, `UNIQUE (issue_id, sub_issue_name)`, mengikuti taksonomi CFPB yang bisa memakai nama sub-isu sama di isu berbeda.

## Hasil: 12 tabel

`product`, `sub_product`, `issue`, `sub_issue`, `company`, `state`, `channel`, `company_response`, `public_response`, `tag`, `complaint`, `complaint_tag`.

## Star schema untuk pelaporan

Fakta `fact_complaint`, grain satu aduan terbit, dengan dimensi `dim_date`, `dim_product` (sub-produk + produk), `dim_issue` (isu + sub-isu), `dim_company`, `dim_geography`, `dim_channel`, `dim_response`. Ukuran: `complaint_count` (selalu 1), lima flag 0/1 dan `days_to_company`. View `reporting_mart` meratakan star untuk Sheets dan Looker Studio.

**Batas:** kunci dimensi dibangun ulang penuh pada setiap snapshot, bukan inkremental. Model tidak menyimpan riwayat perubahan nama perusahaan.
