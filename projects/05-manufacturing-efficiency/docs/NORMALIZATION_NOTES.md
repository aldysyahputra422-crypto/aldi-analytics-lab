# Catatan normalisasi

Diagram: [logis](../04-erd/logical.png), [fisik](../04-erd/physical.png), [star schema](../04-erd/star.png), [lineage](../04-erd/lineage.png), [draw.io](../04-erd/model.drawio). DDL: [create_tables.sql](../05-sql/create_tables.sql), [constraints.sql](../05-sql/constraints.sql).

## Dependensi fungsional yang diuji

| Dependensi | Bukti dari data |
|---|---|
| `source_row → test_timestamp, test_date, hour_of_day, raw_label` | 1.567 nilai unik pada 1.567 baris |
| `raw_label → outcome_label, fail_flag, pass_flag` | 2 nilai tepat (`-1` Lolos, `1` Gagal) |
| `test_date → week_start, month_start, iso_weekday, day_name, is_weekend` | 91 hari kalender berurutan (`2008-07-19` s.d. `2008-10-17`) |
| `week_start → iso_year, iso_week, week_label, is_partial_week` | 14 minggu ISO (`2008-W29` s.d. `2008-W42`) |
| `hour_of_day → shift_name, shift_order` | 24 jam (`0..23`) ke 3 jendela shift 8 jam |

Yang **tidak** berlaku: `test_timestamp ↛ raw_label` dan `test_timestamp` bukan kunci kandidat karena 32 cap waktu berulang pada 65 baris, termasuk 3 cap waktu (`2008-08-05 07:12:00`, `2008-08-31 10:59:00`, `2008-10-05 00:33:00`) yang masing-masing memiliki hasil `-1` dan `1` pada menit yang sama.

## 1NF

Berkas mentah `secom_labels.data` tidak memiliki header dan menyimpan label + cap waktu teks berkutip non-ISO. Parsing memisahkan `source_row`, `test_timestamp`, `test_date`, `hour_of_day`, dan `raw_label` menjadi nilai atomik. **Tidak ada grup berulang atau multi-nilai dalam satu sel**, sehingga tidak memerlukan tabel jembatan 1:n.

## 2NF

**Tahap 2NF tidak memecah tabel.** Kunci primer `test_result` adalah kunci tunggal (`source_row`), bukan kunci gabungan. Tanpa kunci gabungan, dependensi parsial secara matematis tidak mungkin terjadi, sehingga relasi 1NF otomatis memenuhi 2NF.

## 3NF

Atribut non-kunci yang bergantung secara transitif pada atribut non-kunci lain dipisahkan ke tabel referensi:

1. `test_outcome` (2 baris): menghilangkan dependensi `raw_label → outcome_label, fail_flag, pass_flag`.
2. `production_week` (14 baris): menghilangkan dependensi `week_start → iso_year, iso_week, week_label, is_partial_week`.
3. `production_date` (91 baris, FK `week_start`): menyimpan kalender penuh termasuk 5 tanggal tanpa uji agar celah jadwal produksi tetap terlihat.
4. `hour_shift` (24 baris): menghilangkan dependensi `hour_of_day → shift_name, shift_order`.
5. `test_result` (1.567 baris): menyimpan kejadian uji dengan FK ke `production_date`, `hour_shift`, dan `test_outcome`.

Pembuktian lossless join: kueri `EXCEPT ALL` dua arah antara `reporting_mart` (yang dibangun kembali dari 3NF → star) dan `stage` menghasilkan **0 baris selisih** di [validation_queries.sql](../05-sql/validation_queries.sql).

## Star schema untuk pelaporan

`fact_test_result` (1.567 baris; grain: 1 hasil uji `source_row`) berelasi dengan `dim_date` (91 baris), `dim_shift` (24 baris), dan `dim_outcome` (2 baris). Ukuran aditif: `test_count` (`=1`), `fail_flag`, `pass_flag`, `duplicate_ts_flag`. View `reporting_mart` meratakan star schema + menambahkan `low_base_flag` mingguan untuk Google Sheets (`02_CLEAN_DATA`) dan Looker Studio.
