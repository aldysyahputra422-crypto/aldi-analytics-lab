# Masalah Bisnis — Project 06 (Warehouse & Distribution)

## 1. Keputusan yang Didukung
**Gelombang picking mana yang perlu ditata ulang karena mengunjungi terlalu banyak lokasi rak?**

- **Pengambil keputusan:** Supervisor gudang (*picking supervisor*) dan perencana shift (*shift planner*).
- **Risiko bisnis:** Gelombang yang menyebar ke banyak lokasi rak dan banyak lorong menurunkan intensitas pengambilan (unit per kunjungan lokasi), meningkatkan beban jalan operator, dan menciptakan ketidakseimbangan beban antar operator. Selain itu, lokasi pengambilan yang tidak terdaftar di master koordinat gudang menghambat perencanaan rute dan optimasi slotting.

## 2. Pertanyaan Analitis
1. Seberapa besar konsentrasi kunjungan wave-lokasi pada gelombang berlokasi tinggi (≥18 lokasi unik)?
2. Bagaimana tren mingguan dan bulanan kepadatan lokasi per gelombang sepanjang September–Oktober 2023?
3. Gelombang mana yang paling ekstrem (banyak lokasi unik, intensitas mendekati 1,00 unit/lokasi) sehingga menjadi prioritas penataan ulang?
4. Seberapa merata penugasan gelombang berat antar 10 operator picking?
5. Lokasi mana saja yang digunakan dalam aktivitas picking tetapi tidak memiliki koordinat pada master `Storage_Location.csv`?

## 3. Lingkup Analisis
- **Sumber:** Dataset observasi Mendeley Picking v1 (`pf2w725pw3`, CC BY 4.0).
- **Periode:** 1 September 2023 – 19 Oktober 2023 (28 hari operasi, 8 minggu ISO).
- **Volume:** 36.465 baris pengambilan (1 baris = 1 unit diambil), 1.568 gelombang, 18.865 pasangan wave-lokasi, 10 operator, 171 produk, 1.081 lokasi unik di 14 lorong.
- **Alasan pemilihan lingkup 2 bulan:** Dataset penuh memuat 215.192 baris (Jan–Okt 2023) yang melampaui batas Google Sheets (`≤ 60.000` baris pada `02_CLEAN_DATA` dan `< 2 juta` sel workbook). Memilih jendela 2 bulan terakhir mempertahankan grain per-baris (bukan agregat dangkal) sekaligus memotret kondisi operasional terbaru.
