# Sumber Data & Atribusi — Project 06

## 1. Identitas Dataset
- **Nama:** Warehouse Order Picking Dataset (Mendeley Data v1)
- **ID / DOI:** `pf2w725pw3` — `https://data.mendeley.com/datasets/pf2w725pw3/1` (DOI: `10.17632/pf2w725pw3.1`)
- **Kelas data:** **OBSERVASI** (data operasional gudang yang dianonimkan; bukan simulasi)
- **Lisensi:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Atribusi:** Mendeley Data `pf2w725pw3` v1 (CC BY 4.0). Penggunaan ulang wajib mencantumkan sumber dan lisensi.

## 2. Verifikasi Berkas Mentah (SHA-256)
Seluruh berkas mentah disimpan di `02-data/raw/` (tidak di-commit ke Git; diverifikasi otomatis oleh `run.py` melalui `verify_raw()`).

| Berkas | Baris (Penuh) | Delimiter | SHA-256 Terverifikasi |
|---|---:|---|---|
| `Picking_Wave.csv` | 215.192 | `;` | `4065a8a94f68c402ef4543245373ac91f6835ecdf34a1e4674cb6981b394b88c` |
| `Customer_Order.csv` | 122.370 | `;` | `e28ae8ac9b368b9496b153fafb5af685bd94ba1530ffcb308dfcd5403601f325` |
| `Product.csv` | 208 | `;` | `416527e5260c17003177e1389fd48042d9790be9ef9cabe4c6c07e583e01eb2f` |
| `Storage_Location.csv` | 2.292 | `,` | `2895d9da16b4d63e85a17bfe050cc77b72d5654298072d6fa3b1732b1c1d6cc3` |

## 3. Catatan Pengunduhan & Lingkup Publik
- Endpoint unduh langsung Mendeley mengembalikan HTTP 403 untuk klien non-browser (proteksi Cloudflare); unduhan publik dilakukan melalui browser resmi dan dicocokkan dengan SHA-256 di atas.
- Berkas `02-data/picks_raw_public.csv` berisi potongan lingkup **1 September – 19 Oktober 2023** (36.465 baris, dianonimkan, izin CC BY 4.0) agar dapat diaudit ulang tanpa melebihi batas ukuran repositori dan Google Sheets.
