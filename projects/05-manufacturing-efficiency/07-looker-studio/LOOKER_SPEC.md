# Spesifikasi Looker Studio · Project 05 (UCI SECOM)

## 1. Sumber data dan rentang

- **Konektor:** Google Sheets (kredensial pemilik, akses publik hanya lihat)
- **Tab sumber:** `02_CLEAN_DATA`
- **Rentang persis:** `02_CLEAN_DATA!A1:Q1568` (1 baris header + 1.567 baris hasil uji)
- **Kelas data:** Observasi (UCI SECOM, id 179, CC BY 4.0)

### Tipe field

| Field sumber | Label tampilan | Tipe Looker Studio | Agregasi bawaan |
|---|---|---|---|
| `source_row` | `ID Uji` | Number (Whole) | Count Distinct |
| `test_timestamp` | `Cap Waktu` | Date & Time (`YYYY-MM-DD HH:MM:SS`) | None |
| `test_date` | `Tanggal Uji` | Date (`YYYY-MM-DD`) | None |
| `month_start` | `Bulan` | Date (`YYYY-MM`) | None |
| `week_start` | `Awal Minggu` | Date (`YYYY-MM-DD`) | None |
| `week_label` | `Minggu ISO` | Text | None |
| `day_name` | `Hari` | Text | None |
| `hour_of_day` | `Jam` | Number (Whole) | None |
| `shift_name` | `Shift` | Text | None |
| `raw_label` | `Kode Label` | Number (Whole) | None |
| `outcome_label` | `Hasil Uji` | Text | None |
| `test_count` | `Jumlah Uji` | Number (Whole) | Sum |
| `fail_flag` | `Uji Gagal` | Number (Whole) | Sum |
| `pass_flag` | `Uji Lolos` | Number (Whole) | Sum |
| `partial_week_flag` | `Minggu Parsial` | Number (Whole) | Sum |
| `low_base_flag` | `Basis <30` | Number (Whole) | Sum |
| `duplicate_ts_flag` | `Cap Waktu Berulang` | Number (Whole) | Sum |

### Calculated fields (rumus persis)

Catatan editor Looker Studio berbahasa Indonesia: pilih nama field dari daftar field (token) saat menyusun rumus, jangan mengetik nama multi-kata sebagai teks biasa.

| Nama field | Rumus persis | Format |
|---|---|---|
| `Tingkat Gagal` | `SUM(fail_flag) / SUM(test_count)` | Percent (`0,00%`) |
| `Tingkat Lolos` | `SUM(pass_flag) / SUM(test_count)` | Percent (`0,00%`) |
| `Status Basis Minggu` | `CASE WHEN low_base_flag = 1 THEN "Basis <30" WHEN partial_week_flag = 1 THEN "Parsial (n>=30)" ELSE "Penuh (n>=30)" END` | Text |
| `Status Basis Terfilter` | `CASE WHEN SUM(test_count) < 30 THEN "Basis terfilter <30" ELSE "Basis terfilter memadai (n>=30)" END` | Text |
| `UCL 3-Sigma Mingguan` | `CASE WHEN SUM(test_count) >= 30 THEN 0.066369 + 3 * SQRT(0.066369 * (1 - 0.066369) / SUM(test_count)) ELSE NULL END` | Percent (`0,00%`) |

Catatan filter lintas dimensi: `Status Basis Minggu` adalah atribut minggu penuh tanpa filter shift (`low_base_flag` dihitung pada seluruh shift). Saat pengguna memilih satu `Shift` (mis. `Sore (16-23)`), jumlah uji terfilter pada suatu minggu bisa turun di bawah 30 (mis. W33 hanya 12 uji). Karena itu, `UCL 3-Sigma Mingguan` mengembalikan `NULL` bila `SUM(test_count) < 30` dan `Status Basis Terfilter` wajib ditampilkan sebagai kolom/tooltip agar irisan di bawah 30 uji tidak pernah dianggap pemicu audit.

## 2. Tata letak halaman tunggal (`1600 × 1000 px`)

### Palet warna (DESIGN_STANDARD)

- **Navy (judul, header, seri utama):** `#172F46`
- **Teal (metrik lolos / baseline stabil):** `#096C69`
- **Koral (metrik gagal / pengecualian di atas batas):** `#B94E46`
- **Abu-abu (pembanding, label minggu parsial / basis <30, grid):** `#5B6573` dan `#C9CED6`
- **Latar halaman:** `#FFFFFF` · Font: `Arial`

### Baris atas (`y = 0..90`)

- **Judul keputusan:** `Kapan proporsi uji gagal produksi meningkat dengan basis memadai?` (`#172F46`, 20 pt, tebal)
- **Subjudul:** `UCI SECOM (semikonduktor, 19 Jul–17 Okt 2008) · Kelas: OBSERVASI · 1.567 hasil uji · Bukan data pabrik Indonesia atau OEE` (`#5B6573`, 10 pt)
- **Kontrol filter (kanan atas, sejajar):**
  1. Rentang tanggal: `test_date` (default: `19 Jul 2008 – 17 Okt 2008`)
  2. Drop-down: `Status Basis Minggu` (default: semua; satu klik ke `Penuh (n>=30)` menyaring W31–W41)
  3. Drop-down: `Shift` (`Malam (00-07)`, `Pagi (08-15)`, `Sore (16-23)`)
  4. Tombol `Reset` bawaan Looker Studio

### Baris KPI scorecard (`y = 100..210`, 5 kartu sejajar)

| # | Judul | Metrik | Nilai default | Warna aksen |
|---|---|---|---|---|
| 1 | `Total Uji` | `SUM(test_count)` | `1.567` | `#172F46` |
| 2 | `Uji Gagal` | `SUM(fail_flag)` | `104` | `#B94E46` |
| 3 | `Tingkat Gagal` | `Tingkat Gagal` | `6,64%` | `#B94E46` |
| 4 | `Tingkat Lolos` | `Tingkat Lolos` | `93,36%` | `#096C69` |
| 5 | `Hari Aktif / Rentang` | `COUNT_DISTINCT(test_date)` | `86` (dari 91 hari) | `#172F46` |

### Baris visual utama (`y = 225..610`, 2 kolom)

1. **Kiri (`x = 20..1020`): Tren Mingguan Tingkat Gagal & Batas Kendali p-Chart**
   - Jenis: Combo chart (Batang = `SUM(test_count)` sumbu kanan abu `#C9CED6`; Garis 1 = `Tingkat Gagal` sumbu kiri koral `#B94E46`; Garis 2 = `UCL 3-Sigma Mingguan` putus-putus `#172F46`)
   - Dimensi: `week_label` (urut kronologis `week_start` ASC: `2008-W29` s.d. `2008-W42`)
   - Sumbu Y kiri dimulai dari `0%`, garis referensi konstan `p-bar = 6,64%`
   - Catatan di bawah judul chart: `W29 (n=13, parsial) & W30 (n=21) berbasis <30; puncak valid: W31 20,83% (> UCL 17,42%).`

2. **Kanan (`x = 1040..1580`): Perbandingan Tingkat Gagal per Bulan**
   - Jenis: Vertical bar chart (sumbu Y mulai dari `0%`)
   - Dimensi: `month_start` (`YYYY-MM`, urut ASC)
   - Metrik: `Tingkat Gagal` (`#172F46`), label data aktif
   - Catatan: `Jul (n=63) & Okt (n=359) parsial.`

### Baris visual bawah (`y = 625..985`, 3 kolom)

3. **Kiri (`x = 20..500`): Tingkat Gagal per Hari dalam Minggu**
   - Jenis: Horizontal bar chart (sumbu X mulai dari `0%`)
   - Dimensi: `day_name`
   - Metrik: `Tingkat Gagal` (sort DESC; `Minggu` teratas `10,55%`, warna `#B94E46` untuk >8%, `#172F46` lainnya)

4. **Tengah (`x = 520..920`): Tingkat Gagal per Shift 8 Jam**
   - Jenis: Vertical bar chart (sumbu Y mulai dari `0%`, maks `12%` agar perbedaan kecil tidak dibesar-besarkan)
   - Dimensi: `shift_name` (`Malam (00-07)`, `Pagi (08-15)`, `Sore (16-23)`)
   - Metrik: `Tingkat Gagal` (`#096C69`) — menunjukkan distribusi datar (`6,26%–6,94%`).

5. **Kanan (`x = 940..1580`): Tabel Pengecualian Mingguan**
   - Jenis: Table dengan heatmap pada kolom `Tingkat Gagal`
   - Dimensi: `week_label`, `Status Basis Minggu`
   - Metrik: `SUM(test_count)` (`Uji`), `SUM(fail_flag)` (`Gagal`), `Tingkat Gagal`, `UCL 3-Sigma Mingguan`
   - Sort default: `Tingkat Gagal` DESC (atau `Gagal` DESC; untuk audit pengecualian utama urutkan `Gagal` DESC lalu `Tingkat Gagal` DESC sehingga `W34 (22)`, `W40 (15)`, `W32 (14)`, `W31 (10)` muncul teratas).

## 3. Tabel nilai rekonsiliasi (PostgreSQL ↔ Looker Studio)

Setiap angka diverifikasi dari `06-analytics/analysis/filter_scenarios.csv` dan `06-analytics/analysis/weekly.csv`.

| Skenario filter | Total Uji | Uji Gagal | Uji Lolos | Tingkat Gagal | Tingkat Lolos |
|---|---:|---:|---:|---:|---:|
| **Default (semua data, 19 Jul–17 Okt 2008)** | 1.567 | 104 | 1.463 | 6,64% | 93,36% |
| **Filter 1: `Status Basis Minggu = Penuh (n>=30)` (W31–W41)** | 1.439 | 98 | 1.341 | 6,81% | 93,19% |
| **Filter 2: `test_date = 1–31 Agu 2008` + `Shift = Pagi (08-15)`** | 191 | 16 | 175 | 8,38% | 91,62% |

### Daftar periksa QA saat publikasi (sesi induk)

- [ ] Semua 3 skenario di atas cocok 0 selisih dengan tabel ini (toleransi pembulatan setengah digit terakhir = 0,005 pp).
- [ ] Uji tombol `Reset` mengembalikan KPI ke `1.567 / 104 / 6,64%`.
- [ ] Uji rentang tanggal tanpa data (mis. `24 Jul 2008` saja) menampilkan `Tidak ada data` tanpa galat rumus.
- [ ] Uji akses di jendela incognito tanpa login Google.
