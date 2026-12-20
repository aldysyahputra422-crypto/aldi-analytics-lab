# Katalog KPI — Project 06 (Warehouse & Distribution)

Seluruh KPI dihitung dari schema PostgreSQL `p06` (`05-sql/analytical_queries.sql`), direplikasi dengan named range pada tab `08_PIVOT_ANALYSIS`, dan didefinisikan ulang di `07-looker-studio/LOOKER_SPEC.md`.

| KPI | Definisi Bisnis | Grain | Rumus SQL / Looker | Nilai Terverifikasi (Sep–Okt 2023) |
|---|---|---|---|---:|
| **Total Unit Diambil** | Jumlah unit fisik yang diambil di seluruh gelombang. | Pick (`pick_id`) | `SUM(quantity_to_pick)` | **36.465** |
| **Total Gelombang** | Jumlah gelombang picking unik yang dieksekusi. | Wave (`wave_number`) | `COUNT(DISTINCT wave_number)` atau `SUM(first_wave_flag)` | **1.568** |
| **Pasangan Wave-Lokasi** | Jumlah kunjungan lokasi rak unik di dalam setiap gelombang (proksi beban perjalanan). | Wave × Lokasi | `COUNT(DISTINCT wave_location_key)` atau `SUM(first_wave_loc_flag)` | **18.865** |
| **Rata-rata Lokasi/Gelombang** | Rata-rata jumlah lokasi rak unik yang harus dikunjungi dalam satu gelombang. | Wave | `Pasangan Wave-Lokasi / Total Gelombang` | **12,03** |
| **Intensitas Picking** | Rata-rata unit yang diambil per satu kunjungan lokasi rak dalam gelombang. Semakin tinggi semakin efisien. | Wave × Lokasi | `Total Unit / Pasangan Wave-Lokasi` | **1,93 unit/lokasi** |
| **Gelombang ≥18 Lokasi** | Jumlah dan persentase gelombang berbeban lokasi tinggi (ambang kuartil atas operasional). | Wave | `SUM(high_loc_wave_first_flag)` dan `/ Total Gelombang` | **386 (24,62%)** |
| **Unit Lokasi Tanpa Koordinat** | Jumlah dan persentase unit yang diambil dari kode lokasi tanpa koordinat di `Storage_Location.csv`. | Pick | `SUM(unmatched_loc_flag)` dan `/ Total Unit` | **1.818 (4,99%)** |

## Metrik yang Sengaja Tidak Diklaim
Sesuai `research/DATASET_FEASIBILITY.json` dan `01-research/CONTRACT.md`, dataset ini **tidak** memuat stempel waktu mulai/selesai pick, akurasi pengambilan, biaya pengiriman, atau status pengiriman tepat waktu (OTIF). Karena itu metrik waktu siklus, akurasi, dan OTIF tidak dihitung maupun diklaim.
