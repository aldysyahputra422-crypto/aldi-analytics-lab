# Masalah Bisnis · Project 08

## 1. Keputusan yang dilayani

**Periode dan wilayah mana perlu tinjauan kiriman terlambat?**

Tim operasi pemenuhan marketplace perlu menentukan koridor wilayah dan periode mana yang paling mendesak ditinjau dari sisi ketepatan estimasi kirim, agar kapasitas serah penjual, rute transit, dan parameter janji estimasi ke pelanggan dapat ditargetkan pada titik dengan konsentrasi keterlambatan tertinggi.

## 2. Pembaca

Kepala operasi logistik, manajer SLA wilayah, dan tim pemantauan pemenuhan marketplace.

## 3. Lingkup

- **Dataset:** Olist Brazilian E-Commerce Public Dataset v2 (Kaggle, kelas data: **observasi**).
- **Periode:** Tahun kalender penuh **2017** (`2017-01-01` s.d. `2017-12-31`), mencakup **45.101 pesanan** di **27 negara bagian (UF) Brasil** dan **5 makro-wilayah IBGE**.
- **Alasan pemilihan lingkup 2017:** Sumber penuh memuat 99.441 pesanan (Sep 2016–Okt 2018), di mana 2016 hanya parsial (329 pesanan) dan 2018 berhenti sebelum kuartal puncak Nov–Des (54.011 pesanan). Memilih tahun kalender penuh 2017 menjaga perbandingan kuartal Q1–Q4 yang adil sekaligus memastikan workbook Google Sheets tetap berada di bawah batas 60.000 baris (`02_CLEAN_DATA`: 45.101 baris) dan ≤ 2 juta sel.
- **Grain:** Satu baris = satu pesanan (`order_id`).

## 4. Batasan keputusan

- **Bukan data Indonesia.** Analisis ini melayani keputusan operasi pemenuhan Brasil pada dataset Olist 2017.
- **Estimasi ≠ SLA kontrak.** `order_estimated_delivery_date` adalah tanggal janji ke pelanggan pada saat pembelian, bukan kontrak tertulis dengan kurir.
- **Bukan klaim kausal.** Dataset tidak memuat identitas kurir, rute transit, jumlah percobaan antar, atau alasan pembatalan; analisis memetakan konsentrasi periode dan wilayah sebagai daftar prioritas tinjauan lapangan.
