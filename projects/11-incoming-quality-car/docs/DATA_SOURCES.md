# Sumber data

| Sumber | Isi | Bentuk | Lokasi |
|---|---|---|---|
| Dokumen studi kasus "Prosedur IQC & CAR" | BPM 7 langkah, kronologi kasus Part X | Pindaian halaman 1 | [kasus-hal1.png](../01-research/source/kasus-hal1.png) |
| Lampiran 1 dokumen yang sama | Tabel hasil recheck 100% per hari | Pindaian halaman 2 | [kasus-hal2-lampiran1.png](../01-research/source/kasus-hal2-lampiran1.png) |

**Asal dan izin.** Dokumen dibagikan oleh seorang Head of Operational Excellence kepada Aldi sebagai studi kasus. Nama perusahaan, part, dan supplier sudah dianonimkan di dokumen asli (Part X, Supplier A). Izin publikasi dikonfirmasi oleh pemilik dokumen melalui Aldi pada 21 Des 2026.

**Kelas data:** kasus nyata yang dianonimkan. Bukan data terbuka berlisensi, dan bukan simulasi. Tidak ada data tambahan dari luar dokumen.

**Transkripsi.** Lampiran 1 disalin manual sel per sel ke [recheck_raw_transcribed.csv](../02-data/recheck_raw_transcribed.csv) tanpa mengubah isi (sel kosong tetap kosong, strip tetap `–`, titik ribuan tetap). Kronologi disalin ke [case_events.csv](../02-data/case_events.csv) dengan rujukan paragraf sumber per kejadian. Kontrol transkripsi: jumlah tiap kolom sama dengan baris Total yang tercetak (3.987 / 1.022 / 912 / 563).

**Tahun.** Dokumen hanya menulis tanggal dan bulan. Tahun 2026 diambil dari nomor lot (20260902, 20260916), dan nama hari di Lampiran 1 (Sabtu 24 Okt, Senin 26 Okt, ...) cocok dengan kalender 2026.
