# Spesifikasi Looker Studio · Project 11 (IQC/CAR Part X)

Laporan: [11 - Tracker NCR/CAR IQC | Kasus Part X + SIMULASI](https://lookerstudio.google.com/reporting/a653f6e6-2ff6-422d-8797-045038069f2e). Akses: siapa saja yang punya link, tanpa login (diuji di browser tanpa sesi, 2026-12-21).

Dua halaman, dua kelas data. Keduanya tidak pernah digabung dalam satu grafik.

| Halaman | Kelas data | Sumber | Grain |
|---|---|---|---|
| 1 · Kasus Part X · OBSERVASI | Observasi, dianonimkan, izin publikasi pemilik kasus | Google Sheet tab `02_CLEAN_DATA` = [recheck_clean.csv](../02-data/recheck_clean.csv) | 1 baris = 1 baris Lampiran 1 (tanggal × kondisi permukaan), 13 baris |
| 2 · Tracker NCR/CAR · SIMULASI | Simulasi, data buatan | Google Sheet tab `11_SIM_TRACKER`, rentang `A1:AJ1234` = [sim_iqc_tracker.csv](../02-data/sim_iqc_tracker.csv) | 1 baris = 1 lot masuk 2027, 1.233 baris |

Label pembeda: judul tiap halaman diawali `11 · OBSERVASI` atau `11 · SIMULASI`, setiap judul grafik diakhiri `· OBSERVASI` atau `· SIMULASI`, dan judul halaman simulasi memuat legenda: data buatan (seed 20270101), bukan kinerja perusahaan, SLA = usulan to-be.

## Halaman 1 · Observasi

| Metrik | Rumus Looker | Nilai | Cocok dengan |
|---|---|---|---|
| Dicek (pcs) | `SUM(checked_qty)` | 6.484 | baris Total Lampiran 1 |
| OK (pcs) | `SUM(ok_qty)` | 3.987 | baris Total |
| NG >0,5 (pcs) | `SUM(ng_qty)` | 1.022 | baris Total |
| Batas 0,4–0,5 (pcs) | `SUM(oleng_04_qty) + SUM(oleng_05_qty)` | 1.475 (912 + 563) | baris Total |
| NG (%) | `SUM(ng_qty) / NULLIF(SUM(checked_qty), 0)` | 15,76% | [KPI_CATALOG.md](../docs/KPI_CATALOG.md) |
| Batas 0,4–0,5 (%) | `(SUM(oleng_04_qty) + SUM(oleng_05_qty)) / NULLIF(SUM(checked_qty), 0)` | 22,75% | KPI_CATALOG.md |

Grafik: NG (%) per hari, pcs dicek dan NG per hari, NG dan batas 0,4–0,5 per kondisi permukaan, pcs dicek per permukaan, batas 0,4–0,5 (%) per hari, tabel per hari. Kontrol: Hari, Permukaan. 25 Okt 2026 (Minggu) tidak ada recheck; garis grafik waktu diputus di tanggal itu, bukan dibaca 0.

Timeline vs BPM tidak dibuat sebagai grafik Looker karena hanya 8 kejadian; tetap di [case_events.csv](../02-data/case_events.csv), tab `07_TIMELINE_BPM`, dan diagram [as-is](../04-erd/as-is.png).

## Halaman 2 · Simulasi

Dibuat oleh [simulate_tracker.py](../06-analytics/simulate_tracker.py) (`random.seed(20270101)`), menggambarkan tracker bersama di alur [to-be](../04-erd/to-be.png). 8 supplier × 3 part, lot masuk tiap 5–9 hari, tingkat cacat dasar per supplier ditetapkan di skrip. Setelah CAR terbit, lot berikutnya diperiksa dengan inspeksi diperketat, dan CAR baru ditutup setelah 5 lot berturut-turut diterima pada inspeksi diperketat (aksi A6, A12). Aturan peralihan normal → diperketat → dihentikan mengikuti gagasan SNI ISO 2859-1; nilai rencana sampling hanya pendekatan AQL 1,0 level II, bukan tabel resmi.

| Metrik | Definisi | Nilai simulasi |
|---|---|---|
| Lot masuk | jumlah lot | 1.233 |
| Lot diterima (%) | lot diterima / lot masuk | 98,86% (14 lot ditolak) |
| NCR | jumlah NCR | 32 (18 dari Line/FQA, 14 dari inspeksi incoming) |
| CAR terbit | jumlah CAR baru | 25 (24 ditutup, 1 terbuka) |
| Containment ≤24 jam (%) | NCR dengan containment ≤24 jam / NCR | 78,13% |
| Disposisi ≤3 hari (%) | NCR dengan disposisi ≤3 hari / NCR | 71,88% |

Grafik: NCR per bulan menurut sumber temuan, lot ditolak dan CAR terbit per bulan (bulan terima lot; dengan seed ini semua CAR terbit di bulan yang sama dengan lotnya, dan NCR yang CAR-nya baru terbit setelah 31 Des 2027 tidak dihitung sebagai CAR; umur CAR dihitung dari tanggal terbit CAR), NCR dan lot ditolak per supplier, disposisi MRB, level eskalasi, daftar CAR terurut umur. Kontrol: Supplier.

Angka halaman 2 bukan kinerja perusahaan mana pun dan tidak boleh dikutip sebagai hasil penerapan to-be.
