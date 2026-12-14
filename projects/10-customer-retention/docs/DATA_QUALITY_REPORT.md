# Laporan Kualitas Data

## Profil dataset mentah (`Online Retail.xlsx`)
- **Total baris mentah**: 541.909 baris item × 8 kolom (`25.900` nomor invoice unik).
- **Baris duplikat penuh (identik 8 kolom)**: 5.268 baris.
- **Invoice pembatalan (`InvoiceNo` awalan `C`)**: 9.288 baris (3.836 invoice).
- **Invoice penyesuaian utang (`InvoiceNo` awalan `A`)**: 3 baris (`A563185`, `A563186`, `A563187`).
- **`CustomerID` kosong**: 135.080 baris (3.710 invoice).
- **`Quantity <= 0` mentah**: 10.624 baris (seluruhnya sudah tersaring melalui aturan pembatalan dan `CustomerID` kosong).
- **`UnitPrice <= 0` mentah**: 2.517 baris (40 baris tersisa setelah filter sebelumnya).
- **`Description` kosong mentah**: 1.454 baris (0 baris tersisa pada data bersih).

## Ringkasan pembersihan berurutan (`02-data/cleaning_log.csv`)

| Tahap | Aturan | Baris terpengaruh | Contoh ID asli (Before → After) |
|---|---|---:|---|
| C1 | Keluarkan invoice pembatalan (`InvoiceNo` awalan `C`) | 9.288 | `C536379` (Qty `-1`, £27,50) → dikeluarkan |
| C2 | Keluarkan penyesuaian pembukuan (`InvoiceNo` awalan `A`) | 3 | `A563185` ("Adjust bad debt", £11.062,06) → dikeluarkan |
| C3 | Keluarkan transaksi tanpa `CustomerID` | 135.080 | `536414` (`CustomerID = NULL`) → dikeluarkan |
| C4 | Keluarkan `Quantity <= 0` yang tersisa | 0 | — (sudah tersaring pada C1–C3) |
| C5 | Keluarkan `UnitPrice <= 0` yang tersisa | 40 | `537197` (`UnitPrice = 0,00`, `CustomerID = 12647`) → dikeluarkan |
| C6 | Rapikan spasi tepi/ganda `Description`, huruf besar `StockCode`, `CustomerID` ke integer | 112.164 | `536367` (`"BOX OF 6 ASSORTED COLOUR TEASPOONS "` → `"BOX OF 6 ASSORTED COLOUR TEASPOONS"`) |
| C7 | Pertahankan baris item identik dalam invoice yang sama & beri `line_id` unik | 5.192 | `536409` (`StockCode 21866` muncul 2×) → dipertahankan dengan `line_id` unik |

**Hasil akhir bersih**: **397.884 baris item**, **18.532 invoice positif**, **4.338 pelanggan**, **£8.911.407,90**.

## Keputusan khusus & transparansi
- **Duplikat baris item (C7)**: 5.192 baris identik pada invoice yang sama tidak dihapus otomatis karena sistem POS dapat mencatat pemindaian terpisah untuk SKU yang sama pada satu invoice. Pengaruhnya terhadap jumlah pelanggan (4.338) dan retensi M+1 (23,65%) adalah **0**, sedangkan terhadap pendapatan adalah £21.452,07 (0,24% dari total).
- **Kode non-produk**: 1.547 baris (`POST`, `M`, `C2`, `DOT`, `BANK CHARGES`, `PADS`) bernilai £150.341,25 (1,69% pendapatan) dipertahankan namun ditandai `product.is_non_product = true` agar dapat diisolasi.
- **Validasi PostgreSQL (`validation_queries.sql`)**: lulus 100% — `EXCEPT ALL` round-trip 3NF = 0 selisih, rekonsiliasi pendapatan `invoice_line → fact_invoice → reporting_mart` = £0,00 selisih, dan 7 uji constraint negatif ditolak sesuai harapan.
