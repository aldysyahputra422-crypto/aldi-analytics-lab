# Sumber Data

## Identitas sumber
- **Nama:** Indonesia Corruption Watch (ICW) — Open Contracting Data Standard (OCDS) 2023, dipublikasikan melalui Open Contracting Partnership (OCP Data Registry, Publication 101).
- **Kelas data:** Observasi (bukan simulasi).
- **Tautan publikasi:** `https://data.open-contracting.org/en/publication/101`
- **Tautan unduh arsip:** `https://data.open-contracting.org/en/publication/101/download?name=2023.csv.tar.gz`
- **Lisensi:** Open Database License (ODbL) 1.0 — memerlukan atribusi sumber dan ketentuan share-alike; berkas mentah tidak di-commit ke Git (`02-data/raw/` masuk `.gitignore`).
- **Verifikasi integritas (SHA-256 `2023.csv.tar.gz`):**
  `75132f048eb2f5a44e759ccdea0152f44cf865c66a5d0e18a1de3526c5540d32`

## Tabel sumber yang dipakai
|Berkas dalam arsip|Baris penuh 2023|Peran|
|---|---|---|
|`2023/main.csv`|133.846|Header proses pengadaan (`ocid`, pembeli, LPSE, kategori, pagu/HPS, tanggal publikasi)|
|`2023/awards.csv`|75.619|Penetapan pemenang (`id`, `date`, `value_amount`, `value_currency`)|
|`2023/awards_suppliers.csv`|75.620|Hubungan penetapan ke pemasok (`id`, `name`)|

## Lingkup dan anonimisasi publik
- **Filter lingkup (`run.py`):** `tender_status = 'complete'` dan `tender_mainProcurementCategory IN ('goods', 'services')`, digabung dengan `awards.csv` pada `ocid = main_ocid` → tepat **19.594 penetapan** dan **19.595 baris pasangan penetapan–pemasok**.
- **Anonimisasi pemasok:** untuk menghindari publikasi nama badan usaha swasta di artefak publik, seluruh nama pemasok dinormalisasi (`strip`, huruf besar, spasi tunggal) dan dipetakan secara deterministik berdasarkan urutan abjad menjadi kode `SUP-00001` s.d. `SUP-06654`. Peta nama asli tidak disimpan di repositori.
- **Atribusi wajib:** Data pengadaan publik bersumber dari Indonesia Corruption Watch (ICW) melalui Open Contracting Partnership (Publication 101), dilisensikan di bawah ODbL 1.0.
