# Katalog KPI — Project 01

Semua KPI dihitung dari `p01.reporting_mart` (PostgreSQL 14) dan direkonsiliasi 100% terhadap workbook (`08_PIVOT_ANALYSIS`, `09_QA_DICTIONARY`) serta `07-looker-studio/LOOKER_SPEC.md`.

## 1. Definisi Baseline (Tanpa Kebocoran Data Evaluasi)
- **Lag-7 (`pred_lag7`)**: nilai `sale_amount` pada `dt - 7 hari` dari berkas `train.parquet`.
- **MA4 (`pred_ma4`)**: rata-rata `sale_amount` pada 4 hari sepekan yang sama (`dt - 7`, `dt - 14`, `dt - 21`, `dt - 28`) dari berkas `train.parquet`.
- Seluruh 18.536 baris evaluasi Kota 3 memiliki 4 observasi histori lengkap di `train` (`0` baris hilang).

## 2. Daftar KPI & Nilai Terverifikasi (Kota 3, 26 Jun–2 Jul 2024)

| KPI | Rumus Persis | Nilai Terverifikasi | Catatan |
| --- | --- | ---: | --- |
| **Baris evaluasi** | `COUNT(obs_id)` | **18.536** | 101 toko × 173 SKU × 7 hari |
| **Total indeks aktual** | `SUM(sale_amount)` | **12.809,9280** | Indeks terstandardisasi, bukan unit/rupiah |
| **WAPE Lag-7** | `SUM(\|pred_lag7 - sale_amount\|) / SUM(sale_amount)` | **60,77%** (`0,607692`) | Total galat absolut `7.784,4930` |
| **WAPE MA4** | `SUM(\|pred_ma4 - sale_amount\|) / SUM(sale_amount)` | **54,56%** (`0,545596`) | Total galat absolut `6.989,0488` (−6,21 pp vs Lag-7) |
| **MAE Lag-7** | `SUM(\|pred_lag7 - sale_amount\|) / COUNT(obs_id)` | **0,4200** (`0,419966`) | Dalam satuan indeks penjualan |
| **MAE MA4** | `SUM(\|pred_ma4 - sale_amount\|) / COUNT(obs_id)` | **0,3771** (`0,377053`) | Lebih rendah 10,2% dari Lag-7 |
| **Bias Lag-7** | `SUM(pred_lag7 - sale_amount) / SUM(sale_amount)` | **-0,03%** (`-0,000312`) | Positif = over-forecast, negatif = under-forecast |
| **Bias MA4** | `SUM(pred_ma4 - sale_amount) / SUM(sale_amount)` | **-1,66%** (`-0,016561`) | Menutupi bias berlawanan menurut status stockout |
| **Persentase hari kosong** | `SUM(stockout_day_flag) / COUNT(obs_id)` | **40,39%** (`0,403863`) | `7.486` dari `18.536` baris memiliki ≥1 jam kosong |
| **Persentase jam kosong** | `SUM(stockout_hours) / (COUNT(obs_id) * 16)` | **22,66%** (`0,226559`) | `67.192` dari `296.576` jam operasi (pukul 06–21) |
| **Hari kosong penuh (16 jam)** | `SUM(full_day_oos_flag)` | **1.976** (`10,66%`) | Kosong seluruh 16 jam siang |
| **Baris penjualan nol** | `SUM(zero_sale_flag)` | **2.096** (`11,31%`) | `1.742` di antaranya pada hari ada stockout |
| **Baris diskon nol** | `SUM(discount_zero_flag)` | **32** (`0,17%`) | Ditandai, tidak diimputasi |
