# Katalog KPI

| KPI | Rumus | Nilai kasus | Sumber |
|---|---|---|---|
| Total dicek | OK + NG + 0,4 + 0,5 | 6.484 pcs | `kpi.csv` |
| Tingkat NG | NG ÷ dicek | 15,76% (1.022 pcs) | `kpi.csv` |
| Dekat batas | (0,4 + 0,5) ÷ dicek | 22,75% (1.475 pcs) | `kpi.csv` |
| Tepat di batas 0,5 | 0,5 ÷ dicek | 8,68% (563 pcs) | `kpi.csv` |
| OK | OK ÷ dicek | 61,49% | `kpi.csv` |
| Recheck mulai → CAR | tanggal CAR − tanggal mulai recheck | 9 hari | `lead_times.csv` |
| CAR → tanpa disposisi | 14 Des − tanggal CAR | 42 hari | `lead_times.csv` |
| Kejadian tanpa bukti tertulis | kejadian lisan/telepon/internal ÷ semua kejadian | 4 dari 8 | `event_channels.csv` |

**Usulan KPI untuk pelacak CAR (belum ada datanya):** lead time reject → CAR, lead time CAR → disposisi, jumlah CAR melewati batas waktu, jumlah CAR berulang per part/supplier, tingkat NG incoming per lot.
