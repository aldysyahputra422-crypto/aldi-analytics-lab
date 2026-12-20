# Temuan Bisnis

Semua angka berasal dari [06-analytics/analysis/](../06-analytics/analysis/) dan [reporting_mart.csv](../06-analytics/reporting_mart.csv); kueri sumber ada di [analytical_queries.sql](../05-sql/analytical_queries.sql) (nama kueri ditulis dalam kurung). Spesifikasi dashboard: [LOOKER_SPEC.md](../07-looker-studio/LOOKER_SPEC.md).

**Pembaca:** UKPBJ, Inspektorat/APIP, dan analis pemantauan pengadaan yang meninjau risiko konsentrasi pasokan di ratusan instansi pembeli.

## 1. Konsentrasi nasional rendah, tetapi 7 pembeli material berada di pita HHI tinggi

Pada 19.590 penetapan layak konsentrasi (99,98% dari 19.594 penetapan senilai Rp71,60 T), konsentrasi agregat nasional rendah: **HHI 91,4**, pangsa Top-5 **16,91%**, dan pangsa Top-10 **25,41%** (`kpi`).

Namun pada tingkat pembeli dengan volume material (`≥ 20` penetapan dan nilai layak `≥ Rp100 miliar`, total 42 pembeli; `hhi_band_summary` & `high_concentration_buyers`):
- **7 pembeli berada di pita HHI Tinggi (`≥ 2.500`)** dengan total nilai **Rp2,44 triliun**.
- **1 pembeli berada di pita HHI Sedang (`1.500–2.499`)**: Kementerian Pendidikan dan Kebudayaan (**HHI 2.090,9**, Rp946,7 M, Top-1 44,61%).
- **34 pembeli berada di pita HHI Rendah (`< 1.500`)**.

## 2. Uji sensitivitas tanpa 1 paket terbesar memisahkan dua pola berbeda

Mengeluarkan tepat satu penetapan bernilai terbesar dari tiap pembeli (`sensitivity_ex_max_award`) mengubah urutan prioritas tinjauan secara drastis:

|Pembeli (`≥20` penetapan, `≥Rp100 M`)|Nilai Layak|Top-1 (%)|HHI Penuh|HHI Ex-Max|Penurunan HHI|Pola|
|---|---:|---:|---:|---:|---:|---|
|**BUN (Kementerian Keuangan)**|Rp201,8 M|77,21%|6.272,3|**3.967,1**|−2.305,2|Struktural (tetap ≥2.500)|
|**Pemprov Sumatera Utara**|Rp398,0 M|53,22%|3.542,1|**3.241,6**|−300,5|Struktural (tetap ≥2.500)|
|**Pemprov Kalimantan Selatan**|Rp236,4 M|52,85%|3.472,4|**3.053,7**|−418,7|Struktural (tetap ≥2.500)|
|Pemkot Surabaya|Rp511,6 M|96,68%|9.347,8|1.045,6|−8.302,2|Didorong 1 paket (Rp494,6 M)|
|Pemkot Makassar|Rp218,4 M|86,10%|7.439,1|1.378,1|−6.061,0|Didorong 1 paket (Rp188,0 M)|
|Pemprov Bali|Rp138,9 M|82,84%|6.880,7|609,1|−6.271,6|Didorong 1 paket (Rp115,1 M)|
|Kementerian Sekretariat Negara|Rp736,8 M|55,65%|3.202,7|540,1|−2.662,6|Didorong 1 paket (Rp410,0 M)|
|Kementerian Pendidikan & Kebudayaan|Rp946,7 M|44,61%|2.090,9|328,0|−1.762,9|Didorong 1 paket (Rp422,3 M)|

- **Tiga pembeli struktural (BUN, Sumatera Utara, Kalimantan Selatan)** tetap ber-HHI di atas 3.000 dan Top-5 di kisaran 64%–93% bahkan setelah paket terbesarnya dihapus. Tinjauan perlu menyasar keragaman daftar pemasok lintas paket.
- **Empat pembeli HHI tinggi lainnya (Surabaya, Makassar, Bali, Setneg) plus Kemendikbud** jatuh jauh di bawah 1.500 saat 1 paket terbesarnya dikeluarkan. Risikonya bukan basis pemasok sempit secara menyeluruh, melainkan ketergantungan pada satu kontrak besar.

## 3. Volume besar tidak identik dengan konsentrasi tinggi

Sepuluh pembeli terbesar menyumbang **80,26%** nilai penetapan (32,30% jumlah penetapan), namun korelasi antara volume dan HHI pada 186 pembeli (`≥ 20` penetapan) negatif lemah: `r = −0,149` untuk jumlah penetapan dan `r = −0,058` untuk nilai (`volume_vs_concentration`).
- **Kepolisian Negara RI** (pembeli terbesar: Rp24,77 T, 2.000 penetapan, 1.124 pemasok) memiliki HHI **130,6** dan Top-5 **17,55%**.
- **Kementerian PUPR** (Rp17,10 T, 1.425 penetapan, 452 pemasok) berada di pita HHI Rendah (**994,2**; ex-max **1.103,4**), namun pangsa Top-5 mencapai **66,97%** sehingga tetap layak masuk pemantauan sekunder.

## 4. Komposisi jenis instansi, kategori, dan rasio harga

- **Jenis instansi (`buyer_type`):** Kementerian (44,24% nilai; 29 pembeli) dan Lembaga (43,87%; 39 pembeli) menyumbang **88,11%** nilai, sedangkan Pemerintah Daerah (469 pembeli) menyumbang 55,05% jumlah penetapan (10.787) dengan 11,19% nilai (Rp8,01 T).
- **Kategori (`category`):** Jasa 54,12% nilai (15.967 penetapan: Jasa Konsultansi 35,87%, Jasa Lainnya 18,25%) dan Barang 45,88% (3.627 penetapan, median nilai Rp1,00 M).
- **Rasio nilai terhadap HPS:** median **0,9757** (Barang 0,9906; Jasa Konsultansi 0,9669; Jasa Lainnya 0,9852). Median jeda publikasi ke penetapan **31,0 hari** (tanpa 48 baris placeholder 1970).

## Rekomendasi

|#|Pemilik|Tindakan|Ukuran dan tenggat|
|---|---|---|---|
|1|UKPBJ BUN (Kemenkeu), Pemprov Sumatera Utara, dan Pemprov Kalimantan Selatan|Tinjau basis pemasok terkualifikasi lintas paket dan evaluasi syarat spesifikasi tender yang berpotensi mempersempit peserta.|HHI ex-max masing-masing instansi turun ke `< 2.500` dan pangsa Top-5 ex-max turun di bawah 65% pada siklus anggaran berikutnya.|
|2|Inspektorat/APIP Kota Surabaya, Kota Makassar, Prov. Bali, Setneg, dan Kemendikbud|Audit paket tunggal dominan (`> 44%` nilai tahunan instansi); terapkan pemecahan paket (*lotting*) atau syaratkan rencana cadangan pasokan sebelum kontrak.|100% paket tunggal barang/jasa bernilai `> Rp100 miliar` memiliki rencana kontinuitas pasokan tertulis sebelum penandatanganan kontrak.|
|3|Tim pemantauan pengadaan (LKPP / APIP)|Gunakan dua ambang peringatan triwulanan untuk pembeli `≥ 20` paket & `≥ Rp100 M`: (a) HHI penuh `≥ 2.500`, (b) HHI ex-max `≥ 2.500`, serta pantau Top-5 `> 60%` pada pembeli besar seperti PUPR.|Dasbor pemantauan triwulanan aktif mulai Q1 siklus berikutnya dengan daftar pengecualian terklasifikasi (struktural vs paket tunggal).|

**Bukan klaim:** data tidak membuktikan kegagalan pemasok, keterlambatan kirim, kolusi, atau penyebab konsentrasi. Angka ini memetakan di mana paparan gangguan pasokan terkonsentrasi agar audit dan mitigasi tepat sasaran. Batas lengkap di [LIMITATIONS.md](LIMITATIONS.md).
