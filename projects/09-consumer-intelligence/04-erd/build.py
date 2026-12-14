from pathlib import Path
import sys
import xml.etree.ElementTree as ET

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parents[2] / "shared/templates"))
from diagram import Page

book = ET.Element("mxfile", host="app.diagrams.net")
for star in [False, True]:
    p = Page(book, "Star" if star else "Logical",
             "02   /   Bintang analitik     •     260 kombinasi teramati" if star else
             "01   /   Relasi logis     •     Pengaduan pembayaran",
             "Grain: satu bulan penerimaan × produk × isu. Agregat CFPB, AS 2024. Semua kolom wajib terisi.")
    for x, key in [(10, "product"), (850, "issue")]:
        p.box(key+"-title", ("DIM   /   " if star else "")+key, x, 215, 320, 48,
              "#096C69", "#FFFFFF")
        p.box(key, f"PK   {key}_id   ·   smallint\n\nUK   {key}   ·   text", x, 263, 320, 130)
    p.box("fact-title", ("FACT   /   " if star else "")+"complaint_month", 410, 155, 360, 48,
          "#172F46", "#FFFFFF")
    p.box("fact", "PK          month_start   ·   date\n\nPK, FK   product_id   ·   smallint\n\n"
          "PK, FK   issue_id   ·   smallint\n\n             complaints   ·   int\n\n"
          "             late   ·   int\n\n             monetary   ·   int", 410, 203, 360, 250)
    p.edge("product", "fact", True)
    p.edge("issue", "fact", True)
    p.box("note", "SUM pada ketiga ukuran. Persentase tepat waktu = 1 − SUM(late) / SUM(complaints). Tanggal = awal bulan." if star
          else "Satu produk atau isu dapat terkait dengan 0 hingga banyak fakta. Tiap fakta harus memiliki tepat satu produk dan satu isu.",
          10, 488, 1160, 58)

p = Page(book, "Lineage", "03   /   Alur data     •     Dari aduan ke keputusan",
         "CFPB 2024   /   Hanya agregat keluar dari proses lokal. Panah menunjukkan urutan transformasi, bukan akses langsung.")
steps = ["01   Sumber privat\n23.074 aduan", "02   Staging lokal\nProfil & validasi",
         "03   Pembersihan\nUTC, status, minimisasi", "04   1NF\n260 grup atomik",
         "05   2NF\nPisahkan label", "06   3NF\nUji dependensi",
         "07   PostgreSQL\nFakta + dua dimensi", "08   Mart SQL\nUji join dua arah",
         "09   Sheets\nPivot & validasi", "10   Looker Studio\nFilter bulan dan produk",
         "11   Insight\nPrioritas layanan", "12   Tinjauan\nUji tindak lanjut"]
for i, label in enumerate(steps):
    row, col = divmod(i, 4)
    if row % 2:
        col = 3 - col
    p.box(f"s{i}", label, 10 + col*305, 165 + row*135, 245, 95,
          "#096C69" if i in (0, 7, 10) else "#ECF4F6", "#FFFFFF" if i in (0, 7, 10) else "#172F46", 16)
    if i:
        p.edge(f"s{i-1}", f"s{i}")
ET.indent(book)
ET.ElementTree(book).write(folder / "model.drawio", encoding="utf-8")
