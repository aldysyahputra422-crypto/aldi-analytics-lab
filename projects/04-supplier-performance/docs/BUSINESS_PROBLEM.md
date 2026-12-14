# Masalah Bisnis

## Keputusan yang didukung
**Pada pembeli mana konsentrasi nilai penetapan pengadaan barang dan jasa perlu ditinjau?**

Risiko operasional yang dipantau: **paparan gangguan pasokan pengadaan** (supply disruption exposure) ketika porsi besar belanja suatu instansi bertumpu pada satu atau sedikit pemasok.

## Pembaca
Tim pengadaan, UKPBJ, Inspektorat/APIP, dan analis pemantauan kepatuhan yang meninjau ratusan instansi pembeli sekaligus.

## Mengapa lingkup ini dipilih
Sumber lengkap ICW/OCP OCDS 2023 memuat 133.846 proses dan 75.619 penetapan (termasuk tender perencanaan tanpa pemenang dan pekerjaan konstruksi `works`). Proyek ini memfokuskan analisis pada **19.594 penetapan barang (`goods`) dan jasa (`services`) berstatus tender selesai (`complete`)** tahun 2023 senilai **Rp71,60 triliun** karena:
1. Konstruksi (`works`, 56.025 penetapan) memiliki pola proyek fisik multi-tahun dan struktur pasar lokal yang berbeda dari pengadaan rutin barang dan jasa.
2. Grain satu baris per proses (`ocid`) sebesar 19.594 baris menjaga workbook 10 tab tetap utuh tanpa agregasi (≤ 60.000 baris, 6,46 MB) dan siap menjadi sumber langsung Looker Studio.

## Pertanyaan analitik utama
1. Berapa konsentrasi nilai penetapan agregat nasional (HHI, Top-5, Top-10) dan cakupan populasi yang layak dihitung?
2. Pembeli material mana (`≥ 20` penetapan dan nilai layak `≥ Rp100 miliar`) yang melampaui ambang HHI Tinggi (`≥ 2.500`) atau Sedang (`1.500–2.499`)?
3. Pada pembeli ber-HHI tinggi, mana yang didorong oleh satu paket tunggal besar dan mana yang tetap terkonsentrasi secara struktural setelah paket terbesar dikeluarkan?
4. Apakah volume belanja besar selalu diikuti konsentrasi tinggi?

## Bukan ruang lingkup
Data OCDS berhenti di tahap penetapan pemenang (`award`). Proyek ini tidak mengukur OTIF, waktu kirim, tingkat cacat, kepatuhan kuantitas, pembayaran, atau membuktikan penyebab maupun penyimpangan pengadaan.
