# Temuan dan rekomendasi

Semua angka berasal dari [analytical_queries.sql](../05-sql/analytical_queries.sql) dan [06-analytics/analysis/](../06-analytics/analysis/).

## Temuan

1. **Separuh kegagalan terkonsentrasi di empat minggu awal yang valid (W31–W34).** Dari 104 kegagalan total sepanjang 14 minggu, **53 gagal (50,96%)** terjadi pada `2008-W31` hingga `2008-W34` hanya dari **415 uji (26,48%)**, dengan tingkat gagal fase **12,77%**. Puncak valid tertinggi adalah **2008-W31 sebesar 20,83%** (10 dari 48 uji), satu-satunya minggu penuh yang menembus batas kendali 3-sigma p-chart keseluruhan (**17,42%**).
2. **Dua minggu awal tidak boleh memicu audit proses.** `2008-W29` mencatat tingkat gagal mentah tertinggi (**23,08%**, 3 dari 13 uji, parsial 2 hari) dan `2008-W30` mencatat **9,52%** (2 dari 21 uji). Keduanya di bawah ambang basis `n >= 30` sehingga dikecualikan dari pemicu eskalasi.
3. **Gelombang kenaikan kedua muncul di W40 setelah lima minggu stabil.** Pada `2008-W35` s.d. `2008-W39`, lini berjalan stabil pada **3,07%** gagal (22 dari 717 uji, rentang 1,47%–4,22%). Pada `2008-W40`, tingkat gagal melonjak **2,9×** menjadi **8,88%** (15 dari 169 uji) dan menembus batas 3-sigma baseline stabil (**7,05%**), meski tetap di bawah batas kendali keseluruhan (**12,38%**) yang terdistorsi oleh lonjakan W31–W34.
4. **Kegagalan harian terkonsentrasi pada sedikit tanggal kunci.** Tanggal terburuk dengan basis `n >= 10` adalah **2008-08-20** (**21,43%**, 6/28) dan **2008-10-05** (**18,75%**, 6/32), diikuti **2008-08-19** (**15,00%**, 3/20) dan **2008-08-05** (**14,81%**, 4/27).
5. **Jendela shift 8 jam nyaris datar; hari Minggu tertinggi.** Selisih antarshift kurang dari 0,7 poin persentase: `Pagi (08-15)` **6,94%** (37/533), `Sore (16-23)` **6,69%** (35/523), `Malam (00-07)` **6,26%** (32/511). Menurut hari, **Minggu** tertinggi (**10,55%**, 21/199) dibandingkan **Selasa** terendah (**4,35%**, 11/253). Data tidak memuat identitas operator atau jadwal perawatan akhir pekan sehingga penyebab selisih hari tidak dapat disimpulkan.

| Fase produksi (ISO 2008) | Uji | Gagal | Tingkat gagal | Porsi gagal |
|---|---:|---:|---:|---:|
| W29–W30 (basis `< 30`) | 34 | 5 | 14,71% | 4,81% |
| W31–W34 (Lonjakan I) | 415 | 53 | 12,77% | 50,96% |
| W35–W39 (Stabil) | 717 | 22 | 3,07% | 21,15% |
| W40–W41 (Lonjakan II) | 307 | 23 | 7,49% | 22,12% |
| W42 (parsial 5 hari) | 94 | 1 | 1,06% | 0,96% |
| **Total** | **1.567** | **104** | **6,64%** | **100,00%** |

## Rekomendasi

1. **Kunci aturan pemicu pemeriksaan proses pada minggu penuh dengan `n >= 30` dan tingkat gagal melampaui UCL 3-sigma baseline stabil.**
   - *Pemilik:* Kepala Quality Control.
   - *Tenggat:* Mulai rapat tinjauan mutu mingguan berikutnya (Minggu ke-1 implementasi).
   - *Ukuran keberhasilan:* Uji mundur pada data historis ini menangkap seluruh 4 minggu Lonjakan I (`W31–W34`) serta kenaikan kedua (`W40`) — 5 peringatan tepat sasaran dengan **0 alarm palsu** di `W29–W30` maupun `W35–W39`.
2. **Audit catatan perubahan resep, kalibrasi alat, dan pergantian bahan pada dua jendela lonjakan.**
   - *Pemilik:* Insinyur proses lini (Process Engineering).
   - *Cakupan prioritas:* `2008-07-28` s.d. `2008-08-24` (`W31–W34`) dan `2008-09-29` s.d. `2008-10-05` (`W40`), dimulai dari hari pengecualian `2008-08-20` (6/28) dan `2008-10-05` (6/32).
   - *Tenggat & ukuran:* Laporan temuan dalam 10 hari kerja; target menahan tingkat gagal mingguan `<= 4%` selama 4 minggu penuh berturut-turut setelah tindakan korektif.
3. **Jangan merombak jadwal shift 8 jam; fokuskan cek serah-terima dan verifikasi awal pekan pada hari Minggu.**
   - *Pemilik:* Supervisor shift & QA lapangan.
   - *Alasan:* Perbedaan antarshift `< 0,7 pp`, sedangkan hari Minggu mencatat **10,55%** gagal (21/199) vs Selasa **4,35%** (11/253).
   - *Tenggat & evaluasi:* Terapkan daftar periksa serah-terima akhir pekan selama 8 minggu penuh dan bandingkan ulang tingkat gagal hari Minggu terhadap hari kerja.
