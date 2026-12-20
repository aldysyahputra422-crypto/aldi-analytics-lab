# Masalah bisnis

**Pengguna:** kepala dan tim quality control (QC) manufaktur yang memantau hasil uji lini produksi setiap minggu.

**Keputusan:** kapan proporsi uji gagal meningkat dengan basis sampel yang memadai (`n >= 30`), sehingga tim perlu memicu pemeriksaan ulang proses?

**Mengapa persentase mentah tanpa basis menyesatkan:** pada data UCI SECOM, minggu pertama (`2008-W29`) mencatat tingkat gagal tertinggi **23,08%**, tetapi hanya dari **13 uji** pada 2 hari parsial (19–20 Juli). Memicu pemeriksaan proses dari basis sekecil itu menimbulkan alarm palsu dan menghentikan lini secara tidak perlu. Sebaliknya, pada minggu penuh dengan basis memadai, puncak sebenarnya terjadi di **2008-W31 (20,83%, 10 dari 48 uji)** yang melampaui batas kendali 3-sigma p-chart (**17,42%**), diikuti tiga minggu tinggi berturut-turut hingga **W34**.

**Latar Indonesia (pembanding konteks saja):** rata-rata utilisasi industri pengolahan nonmigas nasional berada di kisaran 61,4%–62% pada 2024–2025, dan produsen FMCG besar menekankan pengurangan waktu henti dan limbah produksi ([E05-01 s.d. E05-04](../../../research/RESEARCH_SOURCES.md)). Proyek ini memakai dataset publik semikonduktor (UCI SECOM) dan **tidak menyimpulkan kondisi pabrik Indonesia maupun menghitung OEE**.

## Pertanyaan analitik

1. Berapa total uji, jumlah gagal, tingkat gagal, dan tingkat lolos sepanjang periode observasi?
2. Minggu mana yang mengalami lonjakan kegagalan pada basis sampel memadai (`n >= 30`) dan minggu penuh?
3. Apakah setelah periode stabil muncul gelombang kegagalan kedua yang terlewat bila batas kendali memakai rata-rata historis saja?
4. Apakah kegagalan terkonsentrasi pada shift 8 jam atau hari tertentu dalam seminggu?
5. Tanggal mana saja yang mencatat kegagalan harian tertinggi untuk diprioritaskan dalam audit catatan proses?

## Kriteria keberhasilan

- Setiap angka dapat ditelusuri dari spesifikasi Looker ke workbook 10 tab, PostgreSQL (`p05`), dan `secom_labels.data` ber-hash SHA-256.
- Minggu parsial (`W29`, `W42`) dan minggu basis `< 30` (`W29`, `W30`) ditandai eksplisit di seluruh lapisan.
- Tidak ada klaim penyebab kegagalan atau estimasi OEE/downtime yang tidak didukung data.
