# Katalog KPI

Seluruh rasio dihitung ulang dengan menjumlahkan pembilang dan penyebut pada baris yang lolos filter (`SUM(fail_flag) / SUM(test_count)`), **tidak pernah merata-ratakan persentase mingguan/harian**. Penyebut nol → tidak tersedia.

| KPI | Rumus Looker Studio | Nilai penuh (Jul–Okt 2008) | Arah baik | Arti dan batas |
|---|---|---:|---|---|
| Total Uji | `SUM(test_count)` | 1.567 | Kontekstual | Jumlah hasil uji in-house SECOM (`source_row`). |
| Uji Gagal | `SUM(fail_flag)` | 104 | Lebih rendah | Jumlah uji dengan `raw_label = 1`. |
| Uji Lolos | `SUM(pass_flag)` | 1.463 | Lebih tinggi | Jumlah uji dengan `raw_label = -1`. |
| Tingkat Gagal | `SUM(fail_flag) / SUM(test_count)` | 6,64% | Lebih rendah | Proporsi uji gagal; penyebut seluruh uji dalam filter. |
| Tingkat Lolos (Yield) | `SUM(pass_flag) / SUM(test_count)` | 93,36% | Lebih tinggi | Komplemen tingkat gagal (`1 - Tingkat Gagal`). |
| UCL 3-Sigma p-Chart | `0.066369 + 3*SQRT(0.066369*(1-0.066369)/SUM(test_count))` | Variatif per `n` (W31: 17,42%) | Ambang batas | Batas kendali atas p-chart berbasis `p-bar` keseluruhan. |
| UCL 3-Sigma Baseline Stabil | `0.030683 + 3*SQRT(0.030683*(1-0.030683)/SUM(test_count))` | Variatif per `n` (W40: 7,05%) | Ambang batas | Batas kendali atas berbasis periode stabil W35–W39 (`p0 = 3,07%`). |
| Baris Minggu Parsial | `SUM(partial_week_flag)` | 107 | Penanda mutu | Baris di `W29` (2 hari) dan `W42` (5 hari). Tidak setara minggu penuh. |
| Baris Basis `< 30` | `SUM(low_base_flag)` | 34 | Penanda mutu | Baris di `W29` (`n=13`) dan `W30` (`n=21`). Jangan pemicu audit. |

## Yang tidak boleh dihitung dari dataset ini

- **OEE (Overall Equipment Effectiveness):** tidak ada data ketersediaan mesin (`availability`), waktu siklus terencana (`performance`), atau waktu henti (`downtime`).
- **Biaya scrap / rework:** tidak ada harga unit, biaya material, atau bobot limbah.
- **Tingkat cacat per mesin / operator / lini:** tidak ada pengenal mesin, operator, atau produk.
