# Manifes publikasi 09

**Status per 14 Desember 2026: terbuka tanpa login.**

|Aset|Tautan|Akses|
|---|---|---|
|Google Sheet, 10 tab|[Buka](https://docs.google.com/spreadsheets/d/1KByIHCFh9oWrYOn750Us-OESjcRGbDhw7MJqr0-xzjc/edit)|Siapa saja dengan link · hanya lihat|
|Looker Studio, 4 halaman|[Buka](https://lookerstudio.google.com/reporting/32cfe97b-1c37-4873-a54a-7952d6554b81)|Publik · lihat saja|
|Folder Drive|[Buka](https://drive.google.com/drive/folders/19yVC-YR_vprjLM45443-3LZ1ZitARGTW)|Siapa saja dengan link · pelihat|

Isi folder Drive, diunduh ulang dari browser tanpa login pada 14 Desember 2026. Setiap berkas identik byte demi byte dengan versi lokal:

|Berkas|Isi|
|---|---|
|[09-CFPB.mp4](https://drive.google.com/file/d/15_scmcUfAUnuBtkwvi4faxvpFmTtGim2/view)|Video demo 2 menit 10 detik, 1920×1080, VO bahasa Inggris (TTS gratis) dan subtitle Indonesia tertanam: masalah, solusi, demo di layar MacBook berbingkai dengan desktop penuh (Google Sheets → draw.io → Looker), aturan peringatan, uji mundur, batas|
|[09-Ringkasan.pdf](https://drive.google.com/file/d/1Afi8BHDSK-onaDZpENOr4cJvXjVZaNij/view)|Ringkasan satu halaman|
|[logical.png](https://drive.google.com/file/d/1GONCpnu0axel8xhsXq7E6OYiaSASRlxu/view), [physical.png](https://drive.google.com/file/d/1r7TvN6dLcs8EnRhpVaSvo9elOgc93IyM/view), [star.png](https://drive.google.com/file/d/1feRpgrwXovSH4L32_wF-7t1mePJJ6m-R/view), [lineage.png](https://drive.google.com/file/d/16OM8SZBjHoScALLvSi6k-vqLD7eoSCUL/view)|Empat ERD|
|[model.drawio](https://drive.google.com/file/d/1OeLMw0ifL0fcBob-P6k-I6_4RGcjSkt0/view)|Model yang bisa diedit di draw.io|

Video tidak disimpan di Git. Isi jendela Sheets, draw.io dan Looker di video adalah tangkapan asli. Grafik "dengan vs tanpa Incomm" dan grafik uji mundur adalah animasi dari hasil kueri PostgreSQL, dan sumbernya tertulis di layar.

**Jangan unggah:** ekstrak raw privat, ZIP code, narasi, atau berkas sementara.

**Sebelum memperbarui:** jalankan `python run.py`, ekspor Sheet ke XLSX, jalankan `verify_sheet.py`, lalu ulangi skenario di [rekonsiliasi Looker](../07-looker-studio/RECONCILIATION.md) dari browser tanpa login.
