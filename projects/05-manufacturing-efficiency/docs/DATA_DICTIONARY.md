# Kamus data

Kolom **Asal**: `Sumber` = berasal langsung dari `secom_labels.data`; `Turunan` = dihitung ulang secara deterministik di `run.py` / PostgreSQL (`p05`) / rumus Sheets.

## Mart pelaporan (`reporting_mart`, tab `02_CLEAN_DATA`)

| Kolom | Tipe | Asal | Arti dan aturan |
|---|---|---|---|
| `source_row` | integer | Turunan (urutan berkas) | Kunci primer `1..1567`. Satu baris = satu hasil uji. Tidak ada NULL. |
| `test_timestamp` | timestamp | Sumber | Cap waktu uji diseragamkan dari `"DD/MM/YYYY HH:MM:SS"` ke ISO `YYYY-MM-DD HH:MM:SS`. Tidak unik (32 cap waktu berulang pada 65 baris). |
| `test_date` | date | Turunan | Tanggal kalender dari `test_timestamp` (`2008-07-19` s.d. `2008-10-17`). |
| `month_start` | date | Turunan | Tanggal 1 bulan kalender `test_date`. |
| `week_start` | date | Turunan | Hari Senin minggu ISO dari `test_date`. |
| `week_label` | text | Turunan | Label minggu ISO (`2008-W29` s.d. `2008-W42`). |
| `day_name` | text | Turunan | Nama hari (`Senin` s.d. `Minggu`). |
| `hour_of_day` | smallint | Turunan | Jam `0..23` dari `test_timestamp`. |
| `shift_name` | text | Turunan | Jendela 8 jam operasional: `Malam (00-07)`, `Pagi (08-15)`, `Sore (16-23)`. |
| `raw_label` | smallint | Sumber | Kode asli SECOM: `-1` (lolos), `1` (gagal). |
| `outcome_label` | text | Turunan | Label deskriptif: `Lolos` atau `Gagal`. |
| `test_count` | smallint | Turunan | Selalu `1`; penyebut aditif untuk Looker Studio dan Sheets. |
| `fail_flag` | smallint (0/1) | Turunan | `1` bila `raw_label = 1`, `0` lainnya. |
| `pass_flag` | smallint (0/1) | Turunan | `1` bila `raw_label = -1`, `0` lainnya. |
| `partial_week_flag` | smallint (0/1) | Turunan | `1` untuk minggu yang terpotong batas cakupan (`2008-W29` mulai Sabtu 19 Jul; `2008-W42` berakhir Jumat 17 Okt). |
| `low_base_flag` | smallint (0/1) | Turunan | `1` bila total uji pada minggu tersebut `< 30` (`2008-W29` n=13, `2008-W30` n=21). |
| `duplicate_ts_flag` | smallint (0/1) | Turunan | `1` bila `test_timestamp` muncul pada lebih dari satu hasil uji (65 baris). |

## Kolom sumber yang dikecualikan

| Sumber | Perlakuan |
|---|---|
| `secom.data` (590 sinyal sensor) | Dikecualikan sesuai [CONTRACT.md](../01-research/CONTRACT.md) karena seluruh kolom tidak memiliki nama, satuan, atau identitas mesin/proses. |
