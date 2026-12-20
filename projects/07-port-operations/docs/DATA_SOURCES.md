# Sumber Data & Lisensi — Project 07 (Operasi Pelabuhan)

## 1. Sumber Primer (Observasi)
Seluruh angka berasal dari dua berkas resmi UNCTADstat (*Port calls and time in port*, frekuensi semesteran):

| ID | Berkas Arsip | Sumber Resmi UNCTADstat | SHA-256 Terverifikasi | Bentuk Mentah |
|---|---|---|---|---|
| `D07-01a` | `US_PortCalls_S.7z` (`US_PortCalls_S.csv`) | `https://unctadstat.unctad.org/datacentre/reportInfo/US.PortCalls_S` | `9787f6f18b29f0ce92b1c7cfd71a4e1cea52efa4a2c108d7cc73793c0861d612` | 2.388 baris × 30 kolom |
| `D07-01b` | `US_PortCallsArrivals_S.7z` (`US_PortCallsArrivals_S.csv`) | `https://unctadstat.unctad.org/datacentre/reportInfo/US.PortCallsArrivals_S` | `8c54f54f522f1867c439973adb2ff6d56f67436237d26ebff83ca7569de79a67` | 9.300 baris × 9 kolom |

- **Penggabungan 1:1:** `US_PortCalls_S` (metrik waktu sandar, usia, ukuran GT/DWT/TEU) digabung tepat 1:1 dengan `US_PortCallsArrivals_S` (jumlah kunjungan kapal `calls` dan status keterpublikasiannya) pada kunci `(Period, Economy, CommercialMarket)`. Seluruh 2.388 baris performa menemukan pasangan tepat satu baris pada berkas kunjungan.
- **Cakupan temporal:** 12 semester berturut-turut, `2018S01` (`2018-S1`) s.d. `2023S02` (`2023-S2`).
- **Cakupan entitas:** 22 negara pelapor semesteran + 1 agregat global (`World`) = 23 ekonomi; 8 jenis kapal komersial + 1 agregat (`All ships`) = 9 pasar.

## 2. Tabel Referensi Internal
Dua berkas referensi kecil di `02-data/reference/` dipakai untuk klasifikasi pelaporan dan dijaga terpisah demi normalisasi 3NF:
- `economy_region.csv` (23 baris): memetakan `economy_code` ke `region_code`, `region_name`, `benchmark_group` (`ASEAN`, `Asia-Pasifik`, `Eropa`, `Amerika Utara`, `Benchmark Global`), dan `is_world`.
- `market_segment.csv` (9 baris): memetakan `market_code` ke `segment_code`, `segment_name` (5 segmen pelaporan), dan `is_all_ships`.

## 3. Lisensi, Atribusi, & Pemberitahuan Transformasi
- **Lisensi:** Creative Commons Attribution 3.0 IGO (**CC BY 3.0 IGO**).
- **Atribusi wajib:** *Data sourced from UNCTADstat (United Nations Conference on Trade and Development), "Port calls and time in port" (US.PortCalls_S and US.PortCallsArrivals_S), licensed under CC BY 3.0 IGO.*
- **Transformasi yang dilakukan:** penggabungan 1:1 performa & kunjungan pada `(Period, Economy, CommercialMarket)`, pemecahan kode periode `2018S01` menjadi `year_num`, `semester_num`, `period_start`, standardisasi ejaan `Roll-on/ roll-off ships` → `Roll-on/roll-off ships`, pembuangan kolom *Footnote* kosong, penambahan metrik turunan (`calls_prev_year`, `calls_yoy_pct`, `median_hours`) dan flag 0/1. **Tidak ada nilai hilang yang diimputasi.**
- **Kebijakan repositori:** Arsip mentah `02-data/raw/` tidak di-commit (diabaikan oleh `.gitignore`); `run.py` mengunduh ulang dari URL resmi UNCTADstat dan memverifikasi SHA-256 secara otomatis.
