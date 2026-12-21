# Acuan standar untuk alur to-be

Alur to-be ([to-be.png](../04-erd/to-be.png)) memetakan tiap langkah ke standar yang umum dipakai pabrik pemasok komponen. Teks resmi ISO dan IATF berbayar; ringkasan di bawah diambil dari pratinjau resmi dan panduan publik yang ditautkan, bukan dari salinan lengkap standar. Cocokkan dengan dokumen standar milik perusahaan sebelum dipakai.

| Langkah to-be | Acuan | Isi yang dipakai |
|---|---|---|
| 1 · Sampling incoming | SNI ISO 2859-1 (adopsi ISO 2859-1) | Mulai dari inspeksi normal. Pindah ke diperketat bila 2 dari 5 lot berturut-turut (atau kurang) tidak diterima. Kembali ke normal setelah 5 lot berturut-turut diterima. Bila jumlah lot tidak diterima selama diperketat mencapai 5, inspeksi sampling dihentikan sampai supplier memperbaiki. |
| 2 · Containment | ISO 9001:2015 8.7.1 | Output tidak sesuai diidentifikasi dan dikendalikan supaya tidak terpakai; berlaku juga untuk yang ditemukan setelah pengiriman. Pilihan: koreksi, segregasi/containment/return, memberi tahu customer, konsesi. |
| 2 · Supplier sortir ≤24 jam | Format 8D, langkah D3 | Containment sementara dalam 24 jam adalah batas umum di manual mutu supplier, misalnya [Oshkosh](https://osn.oshkoshcorp.com/-/media/OSN/supplier-resources/Training/SQ-Core-Tools/8D-Corrective-Action/8D-Corrective-Action-Procedure.pdf) dan [BIRN Group](https://birn.com/hubfs/BIRN%20Group_Supplier%20Quality%20Manual.pdf). Ini praktik industri, bukan klausul ISO. |
| 3 · MRB, QA memutus | ISO 9001:2015 8.7.2 | Simpan catatan: uraian ketidaksesuaian, tindakan, konsesi, dan pihak berwenang yang memutuskan. |
| 3 · Rework dengan inspeksi ulang | ISO 9001:2015 8.7.1 | Kesesuaian diverifikasi ulang setelah output dikoreksi. |
| 3 · Pakai apa adanya | IATF 16949 8.7.1.1 | Untuk customer otomotif: izin customer sebelum proses lanjut untuk *use as is* dan repair, dengan batas qty atau tanggal. Berlaku bila perusahaan bersertifikat IATF atau diminta customer. |
| 4 · CAR + 8D | ISO 9001:2015 10.2; IATF 16949 10.2.3 | Tanggapi ketidaksesuaian, cari penyebab, ambil tindakan, tinjau efektivitasnya. IATF menambahkan proses pemecahan masalah terdokumentasi. |
| 4 · 8D D4–D7 ≤14 hari kerja | Manual mutu supplier ([BIRN Group](https://birn.com/hubfs/BIRN%20Group_Supplier%20Quality%20Manual.pdf)) | Batas umum untuk akar masalah dan tindakan permanen; bisa disesuaikan dengan kontrak supplier. |
| 5 · CAR ditutup setelah 5 lot | SNI ISO 2859-1 (kembali ke normal) | Kriteria efektivitas memakai aturan perpindahan yang sama, jadi penutupan CAR punya ukuran yang bisa dicek. |
| 5 · Penilaian supplier | ISO 9001:2015 8.4.1 | Kriteria evaluasi, seleksi, dan pemantauan kinerja penyedia eksternal. |

Sumber ringkasan: [ISO 9001:2015 preview](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+9001-2015.pdf), [aturan perpindahan ISO 2859-1](https://www.sqconline.com/switching-rules-iso-2859-1), [halaman ISO 2859-1](https://www.iso.org/standard/2859-1). ISO menerbitkan ISO 2859-1 edisi ketiga (2026). Aturan di atas mengikuti edisi 1999 yang diadopsi sebagai SNI; cek edisi yang dipakai perusahaan.

Semua batas waktu di to-be adalah usulan untuk dibahas, bukan hasil yang sudah diterapkan.
