# Masalah Bisnis — Project 07 (Operasi Pelabuhan)

## 1. Keputusan Bisnis
**Pertanyaan inti:** *Bagaimana kunjungan dan waktu di pelabuhan berubah menurut jenis kapal? Risiko: kapasitas penanganan kapal.*

Pemangku kepentingan utama adalah **perencana jaringan pelabuhan** dan **kepala operasi terminal** yang perlu memetakan segmen kapal mana yang menghadapi tekanan waktu sandar paling tinggi, membandingkan posisi Indonesia terhadap benchmark global (`World`) serta negara pembanding kawasan (`Singapore`, `Philippines`, `China`, `Japan`, `Korea, Republic of`), dan memprioritaskan audit kapasitas dermaga tanpa mencampur data observasi dengan perkiraan.

## 2. Konteks & Risiko Operasional
- Indonesia mencatat **1.070.979** kunjungan kapal komersial (`All ships`) sepanjang 12 semester (**2018-S1 s.d. 2023-S2**), tumbuh **+38,5%** dari **73.549** (2018-S1) menjadi **101.886** (2023-S2).
- Pada 2023-S2, median waktu sandar Indonesia (**1,27 hari** / **30,38 jam**) menempati peringkat **ke-5 terlama** dari 22 negara, **1,28×** median dunia (**0,99 hari**) dan **1,75×** Singapura (**0,73 hari**).
- Risiko kapasitas tidak merata antar jenis kapal: pertumbuhan volume tercepat terjadi pada *Liquid bulk carriers* (**+88,7%** sejak 2018-S1 menjadi **13.444** kunjungan pada 2023-S2) dengan median **1,34 hari** (#2 terlama dari 22 negara), sementara *Dry bulk carriers* bertahan sebagai segmen terlama di Indonesia (**2,58 hari** / **62,00 jam** untuk **6.339** kunjungan).

## 3. Ruang Lingkup & Kriteria Penerimaan
- **Kelas data:** Observasi penuh (UNCTADstat *Port calls and time in port*, CC BY 3.0 IGO). Tidak ada imputasi nilai hilang atau data simulasi.
- **Grain data:** Satu baris per **semester × ekonomi × jenis kapal komersial** (`2.388` baris = 12 semester × 23 ekonomi termasuk `World` × 9 pasar komersial termasuk `All ships`, sesuai ketersediaan rilis UNCTADstat).
- **Keluaran utama:** Pipeline Python deterministik (`run.py`), model 3NF + star schema PostgreSQL 14 (`p07`), workbook 10 tab terverifikasi (`UNCTAD-PortCalls-2018-2023.xlsx`), ERD 4 halaman (`model.drawio`), spesifikasi Looker Studio 1 halaman (`LOOKER_SPEC.md`), ringkasan eksekutif A4 (`07-Ringkasan.pdf`), dan naskah video demo (`video/script.json`).
