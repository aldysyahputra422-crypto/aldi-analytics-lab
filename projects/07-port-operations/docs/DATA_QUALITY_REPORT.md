# Laporan Kualitas Data — Project 07 (Operasi Pelabuhan)

## 1. Profil Awal Sumber Mentah
- **Performa (`US_PortCalls_S.csv`):** `2.388` baris × `30` kolom. Tidak ada duplikat pada kunci `(Period, Economy, CommercialMarket)`.
- **Kunjungan (`US_PortCallsArrivals_S.csv`):** `9.300` baris × `9` kolom. Seluruh `2.388` baris performa cocok tepat **1:1** dengan berkas kunjungan (`0` baris yatim).
- **Integritas agregat `All ships (00)`:** Pada setiap kombinasi `(period_code, economy_code)` dengan `calls` terisi, nilai `All ships` tepat sama dengan jumlah 8 jenis kapal spesifik (`0` selisih dari seluruh 258 sel negara×semester, termasuk Indonesia `1.070.979 = 1.070.979` dan 22 negara `20.944.805 = 20.944.805`).

## 2. Daftar Masalah yang Ditemukan & Tindakan Pembersihan (Before → After)

Seluruh perubahan tercatat di `02-data/cleaning_log.csv` dan tab `03_CLEANING_LOG`:

| # | Masalah Nyata di Data Mentah | Jumlah Baris | Contoh ID Asli (Before → After) | Tindakan |
|---|---|---|---|---|
| 1 | Kolom *Footnote* kosong (13 kolom tanpa nilai) | 2.388 | `2018S01\|360\|00` (`*_Footnote = ""`) | Dibuang saat tahap clean |
| 2 | Spasi tidak standar pada label Ro-Ro | 266 | `2018S01\|360\|06`: `Roll-on/ roll-off ships` → `Roll-on/roll-off ships` | Dibakukan; kode `06` tetap |
| 3 | Kode periode gabungan tanpa kolom tanggal | 2.388 | `2018S01` → `year_num=2018`, `semester_num=1`, `period_start=2018-01-01` | Dipecah menjadi 4 atribut terketik |
| 4 | Nilai `calls` kosong (status `Not publishable`) | 72 | `2018S01\|702\|00` (Singapura 2018–2021) | **Dipertahankan NULL** + `calls_status='Not publishable'` + `has_calls_flag=0` |
| 5 | Nilai `median_days` kosong (status resmi UNCTAD) | 596 | `2018S01\|360\|01` (`Passenger ships`, 540 baris `Not available...`) & `2018S01\|702\|00` (56 baris `Not publishable`) | **Dipertahankan NULL** + `median_days_status` + `has_median_days_flag=0` |
| 6 | Baris agregat bercampur di tabel sumber | 365 | `2023S02\|0000\|00` (`World`, 108 baris) & `2023S02\|360\|00` (`All ships`, 276 baris; 12 irisan) | Ditandai eksplisit dengan `is_world_flag` dan `is_all_ships_flag` (0/1) |

## 3. Hasil Validasi PostgreSQL & Workbook
- **Round-trip lossless (`EXCEPT ALL`):** `0` baris berbeda antara staging (`stage`) dan `p07.reporting_mart`.
- **Uji negatif constraint (`validation_queries.sql`):** 8/8 skenario pelanggaran (duplikat PK, FK tidak valid, `calls < 0`, `median_days < 0`, NULL tanpa status hilang, nilai terisi tetapi status hilang terisi, `max_size_gt < avg_size_gt`, semester di luar `{1,2}`) berhasil ditolak oleh PostgreSQL.
- **Audit workbook (`shared/quality-checks/workbook.py`):** `10 tabs PASS (structure)` — ukuran `781 KB`, 43 *named ranges*, 0 `$`/`!`, 0 freeze/merge, 15/15 kontrol rekonsiliasi Sheet vs PostgreSQL berstatus `OK`.
