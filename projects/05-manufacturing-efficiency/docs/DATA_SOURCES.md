# Sumber data

| Atribut | Nilai |
|---|---|
| Penerbit | UCI Machine Learning Repository (McCann & Johnston, 2008) |
| Dataset | [SECOM (id 179)](https://archive.ics.uci.edu/dataset/179/secom) · DOI `10.24432/C54305` |
| Kelas data | **Observasi** |
| Lisensi | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (wajib atribusi dan menyebut transformasi) |
| URL unduhan | `https://archive.ics.uci.edu/static/public/179/secom.zip` |
| SHA-256 `secom.zip` | `eea568baf3c2229096d7d294cf0b096b5502bd96d92c0b80a65b84714059be8e` |
| SHA-256 `secom_labels.data` | `126884cf453705c9e61a903fe906f0665a3b45ce3639e621edc5c93c89627e03` |
| SHA-256 `secom.data` | `20f0e7ee434f7dcbae0eea9ffff009a2b57f42d6b0dc9a5bd4f00782c0a3374c` |
| Tanggal verifikasi | 14 Desember 2026 (cocok byte per byte dengan [D05-01](../../../research/DATASET_FEASIBILITY.json)) |
| Cakupan waktu | `2008-07-19 11:55:00` s.d. `2008-10-17 06:07:00` (91 hari kalender, 86 hari produksi aktif, 14 minggu ISO W29–W42) |
| Volume | 1.567 hasil uji (`1.463` lolos, `104` gagal) |

**Atribusi dan transformasi:** Data bersumber dari UCI SECOM (CC BY 4.0). Transformasi yang dilakukan: penambahan kunci urutan berkas `source_row` (`1..1567`), penghapusan tanda kutip ganda dan penyeragaman cap waktu `DD/MM/YYYY HH:MM:SS` menjadi ISO `YYYY-MM-DD HH:MM:SS`, pemetaan kode `-1`/`1` menjadi `Lolos`/`Gagal`, ekstraksi atribut kalender dan jendela shift 8 jam, serta pengecualian 590 kolom sinyal sensor tanpa nama (`secom.data`) sesuai [CONTRACT.md](../01-research/CONTRACT.md).

**Bukan:** data pabrik Indonesia, FMCG, OEE, downtime, atau scrap.

## Lapisan data

| Lapisan | Berkas | Isi |
|---|---|---|
| Raw privat | `02-data/raw/secom.zip`, `secom_labels.data`, `secom.data` (diabaikan Git) | Arsip asli UCI, diverifikasi SHA-256 sebelum diproses. |
| Raw publik | [secom_labels_raw_public.csv](../02-data/secom_labels_raw_public.csv) | 1.567 baris × 3 kolom (`source_row`, `raw_label`, `raw_timestamp`), tanpa sinyal anonim. |
| Clean | [secom_clean.csv](../02-data/secom_clean.csv) | 1.567 baris × 7 kolom bertipe ISO dan label `Lolos`/`Gagal`. |
| Model 3NF | [06-analytics/model/](../06-analytics/model/) | Ekspor 5 tabel 3NF dan `fact_test_result` dari PostgreSQL 14 (`p05`). |
| Mart | [reporting_mart.csv](../06-analytics/reporting_mart.csv) | 1.567 baris × 17 kolom dari star schema; identik dengan tab `02_CLEAN_DATA`. |
| Agregat | [06-analytics/analysis/](../06-analytics/analysis/) | 10 CSV hasil kueri analitik (`kpi`, `weekly`, `monthly`, `daily`, `daily_exceptions`, `phases`, `shift`, `weekday`, `duplicate_timestamps`, `filter_scenarios`). |
