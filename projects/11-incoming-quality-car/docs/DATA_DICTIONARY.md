# Kamus data

## recheck_clean.csv / `02_CLEAN_DATA` (13 baris)

| Kolom | Tipe | Arti |
|---|---|---|
| source_row | int | Urutan baris di tabel Lampiran 1 (1–13) |
| recheck_date | date | Tanggal recheck; tahun dari nomor lot |
| day_name | text | Nama hari seperti di sumber |
| surface | text | Sudah sandblast / Belum sandblast |
| ok_qty | int | Part OK (pcs) |
| ng_qty | int | Part NG, nilai oleng > 0,5 (pcs) |
| oleng_04_qty | int | Part dengan nilai oleng 0,4 (pcs) |
| oleng_05_qty | int | Part dengan nilai oleng 0,5 (pcs) |
| checked_qty | rumus | OK + NG + 0,4 + 0,5 |
| ng_pct | rumus | NG ÷ dicek |
| borderline_pct | rumus | (0,4 + 0,5) ÷ dicek |

## case_events.csv / `case_event` (8 baris)

| Kolom | Tipe | Arti |
|---|---|---|
| event_id | text | E01–E08 |
| event_date | date, boleh kosong | Kosong bila sumber tidak mencatat tanggal |
| actor | text | Fungsi pelaku |
| event | text | Kejadian sesuai kronologi |
| channel | text | IIR, Telepon (tanpa laporan tertulis), Internal, Lisan, CAR, Email |
| written | boolean | Ada bukti tertulis (IIR, CAR, Email) |
| bpm_step / step_no | int, boleh kosong | Langkah BPM yang sesuai |
| source | text | Paragraf atau lampiran sumber |

## bpm_step (7 baris)

Langkah BPM dari dokumen. `sla_days` hanya terisi untuk langkah 2 (inspeksi maksimal 1 hari); langkah lain tidak punya batas waktu di BPM.
