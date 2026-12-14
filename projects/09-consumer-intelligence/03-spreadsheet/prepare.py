"""Generate tab payloads from allowlisted aggregate files only."""
import csv
from pathlib import Path
from datetime import date
import json

project = Path(__file__).resolve().parents[1]


def rows(path):
    with (project / path).open() as source:
        data = list(csv.reader(source))
    for row in data[1:]:
        for i, val in enumerate(row):
            if val.isdigit():
                row[i] = int(val)
            elif val.startswith("2024-"):
                row[i] = (date.fromisoformat(val) - date(1899, 12, 30)).days
    return data


tabs = {}


def tab(name, widths, values, **config):
    assert all(len(r) == len(widths) for r in values)
    tabs[name] = dict(widths=widths, values=values, **config)


tab("00_README", [205, 700], [
    ["Pengaduan pembayaran", "Di mana respons paling sering terlambat?"],
    ["Cakupan", "Amerika Serikat • Januari–Desember 2024 • Penerimaan dalam UTC • Snapshot 14 Desember 2026."],
    ["Prioritas", "Kartu prabayar: 437 dari 823 respons terlambat, walau hanya 27,4% aduan. Tinjau kendala pemakaian kartu lebih dulu."],
    ["Sumber", "https://www.consumerfinance.gov/data-research/consumer-complaints/"],
    ["Hak dan privasi", "CC0 • CFPB. Data publik diringkas sebelum diunggah. Tidak ada narasi, nama perusahaan, nomor aduan, kode pos atau informasi individu."],
    ["Cara baca", "01–03: input agregat, profil dan aturan. 04–06: dependensi dan tabel relasional. 07–08: kamus dan relasi. 09: pivot. 10: sumber Looker. 11: kontrol."],
    ["Pertanyaan pivot", "Apakah produk dengan aduan terbanyak juga memiliki respons terlambat terbanyak? Tidak. Bandingkan jumlah aduan dan keterlambatan di 09."],
    ["Batas", "Volume aduan bukan jumlah konsumen atau tingkat kejadian per transaksi. Dua produk saja; bukan data X atau Indonesia."],
    ["Perhitungan", "Jumlahkan hitungan. Untuk persentase tepat waktu, bagi total tepat waktu dengan total aduan setelah filter. Jangan rata-ratakan persentase."]
])
tab("01_INPUT_AGREGAT", [135, 380, 445, 135, 95, 125], rows("02-data/aggregates.csv"), dates=True)
tab("02_PROFIL_RAW", [285, 120, 120], [["Kolom sumber", "Kosong", "Nilai unik"]] + rows("02-data/profile.csv")[1:])
tab("03_LOG", [195, 355, 330, 125], [
    ["Bidang", "Sebelum / masalah", "Aturan dan hasil", "Basis baris"],
    ["Complaint ID", "Penanda individual; 0 duplikat.", "Periksa unik lokal lalu buang. Tidak ada baris ditolak.", 23074],
    ["Date received", "Waktu UTC, misalnya Januari 2024.", "Kelompokkan per awal bulan: 2024-01-01. Semua tanggal valid.", 23074],
    ["Timely response?", "Yes / No, tanpa null.", "No → terlambat. 823 No dan 22.251 Yes.", 23074],
    ["Company response", "Empat hasil akhir. Bukan penanda ketepatan.", "Hitung Closed with monetary relief: 3.103 aduan.", 23074],
    ["Kolom lain", "Atribut opsional dan identitas tidak dibutuhkan.", "Tidak diimputasi atau dibagikan. Gunakan lima kolom analitik.", 23074],
    ["Agregasi", "Satu aduan per baris.", "260 kombinasi teramati, total tetap. Empat kombinasi tak teramati tidak ditambahkan.", 23074]
])
tab("04_NORMALISASI", [160, 410, 420], [
    ["Tahap", "Dependensi dan keputusan", "Bukti dan hasil"],
    ["1NF", "01: bulan, produk dan isu atomik. Tidak ada grup berulang.", "260 kunci unik (bulan, produk, isu). Ukuran tergantung pada kombinasi lengkap."],
    ["2NF", "Input sudah 2NF. Saat menambahkan kode, jangan simpan label di fakta: kode produk → produk dan kode isu → isu.", "05: dua tabel referensi, masing-masing berkunci tunggal. 06: hanya ukuran dan kunci."],
    ["3NF", "Tidak ada atribut deskriptif yang menentukan atribut nonkunci lain. Produk tidak menentukan isu, begitu pula sebaliknya.", "Unexpected or other fees ada pada dua produk. Gabung ulang melalui FK: 0 selisih EXCEPT ALL dua arah."],
    ["Mart", "Nama dikembalikan untuk laporan. Tepat waktu diturunkan saat pembacaan.", "10: jumlah aduan dikurangi terlambat. Tidak ada tanggal transaksi individu."]
])
tab("05_PRODUCT", [130, 460], rows("06-analytics/product.csv"))
tab("05_ISSUE", [130, 510], rows("06-analytics/issue.csv"))
tab("06_FACT", [145, 130, 125, 135, 100, 115], rows("06-analytics/complaint_month.csv"), dates=True)
tab("07_KAMUS", [240, 200, 560], [
    ["Kolom mart", "Tipe dan unit", "Sumber / arti"],
    ["Bulan", "Tanggal", "Awal bulan penerimaan UTC, bukan bulan respons."],
    ["Produk", "Teks", "Product. Kartu prabayar atau transfer, mata uang virtual dan layanan uang."],
    ["Isu", "Teks", "Issue. Kategori resmi, bukan klasifikasi sentimen."],
    ["Aduan", "Bilangan bulat", "Jumlah pengaduan dalam kelompok."],
    ["Terlambat", "Bilangan bulat", "Timely response? = No."],
    ["Kompensasi", "Bilangan bulat", "Jumlah aduan berstatus Closed with monetary relief, bukan besaran dana."],
    ["Tepat waktu", "Bilangan bulat", "Aduan dikurangi terlambat. Kompensasi bisa beririsan dengan kedua status."]
])
tab("08_RELASI", [205, 270, 480], [
    ["Dimensi", "Fakta / kunci asing", "Kardinalitas dan validasi"],
    ["product.product_id", "complaint_month.product_id", "1 ke 0..n, wajib di fakta, 2 label unik, 0 yatim."],
    ["issue.issue_id", "complaint_month.issue_id", "1 ke 0..n, wajib di fakta, 21 label unik, 0 yatim."],
    ["Produk × isu", "complaint_month", "Banyak ke banyak melalui fakta, satu kombinasi per bulan. PK gabungan: month_start, product_id, issue_id."]
])
tab("09_PIVOT", [420, 145, 150, 150, 150], [], pivot=True, source="10_REPORTING_MART",
    group=1, metrics=[[3,"Total aduan"],[4,"Respons lambat"],[5,"Kompensasi"],[6,"Tepat waktu"]])
mart = rows("06-analytics/reporting_mart.csv")
mart[0] = ["Bulan", "Produk", "Isu", "Aduan", "Terlambat", "Kompensasi", "Tepat waktu"]
tab("10_REPORTING_MART", [125, 385, 425, 100, 120, 135, 130], mart, dates=True,
    named={"N_Aduan":3, "N_Late":4, "N_Money":5, "N_Timely":6})
tab("11_VALIDASI", [235, 125, 165, 135, 180], [
    ["Kontrol", "SQL", "Hitung ulang", "Selisih", "Status"],
    *[[name, expected, f"=SUM({field})", f"=C{i}-B{i}", f'=IF(D{i}=0,"OK","CEK")']
      for i, (name, expected, field) in enumerate([
          ("Aduan", 23074, "N_Aduan"), ("Terlambat", 823, "N_Late"),
          ("Kompensasi", 3103, "N_Money"), ("Tepat waktu", 22251, "N_Timely")], 2)],
    ["Rekonsiliasi status", 23074, "=C3+C5", "=C6-B6", '=IF(D6=0,"OK","CEK")'],
    ["Tepat waktu (%)", 96.43, "=ROUND(100*C5/C2,2)", "=C7-B7", '=IF(D7=0,"OK","CEK")']
])
print(json.dumps(tabs, ensure_ascii=False))
