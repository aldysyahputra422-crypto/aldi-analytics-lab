"""Write model.drawio for Project 11: as-is vs actual, to-be, fishbone, 3NF ERD, lineage."""
from html import escape
from pathlib import Path
import json
import xml.etree.ElementTree as ET

here = Path(__file__).resolve().parent
plan = json.loads((here.parent / "06-analytics/rca_action.json").read_text())
NAVY, TEAL, INK, MUTE, LINE, PALE, RUST = "#172F46", "#096C69", "#222222", "#5B6573", "#9AA3AE", "#F2F4F7", "#9C4A2F"
FONT = "fontFamily=Helvetica;"
book = ET.Element("mxfile", host="drawio")


class Page:
    def __init__(self, label, title, subtitle, w=1600, h=900):
        g = ET.SubElement(ET.SubElement(book, "diagram", name=label, id=label), "mxGraphModel",
                          grid="0", page="1", pageWidth=str(w), pageHeight=str(h), background="#FFFFFF")
        self.root = ET.SubElement(g, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.n = 0
        self.text(title, 40, 24, w - 80, 36, 24, NAVY, bold=True)
        self.text(subtitle, 40, 62, w - 80, 24, 14, MUTE)

    def cell(self, value, style, x, y, w, h, key=None):
        self.n += 1
        key = key or f"c{self.n}"
        c = ET.SubElement(self.root, "mxCell", id=key, parent="1", vertex="1", value=value, style=style)
        ET.SubElement(c, "mxGeometry", {"as": "geometry", "x": str(x), "y": str(y), "width": str(w), "height": str(h)})
        return key

    def text(self, value, x, y, w, h, size=13, color=INK, bold=False, align="left"):
        style = (f"text;html=1;whiteSpace=wrap;{FONT}fontSize={size};fontColor={color};align={align};"
                 f"verticalAlign=middle;fontStyle={1 if bold else 0};strokeColor=none;fillColor=none;")
        return self.cell(value, style, x, y, w, h)

    def box(self, value, x, y, w, h, key=None, fill="#FFFFFF", stroke=NAVY, dashed=False, size=13, color=INK):
        style = (f"rounded=1;arcSize=6;html=1;whiteSpace=wrap;{FONT}fontSize={size};fontColor={color};"
                 f"fillColor={fill};strokeColor={stroke};strokeWidth=1.5;dashed={1 if dashed else 0};"
                 "verticalAlign=middle;spacing=8;")
        return self.cell(value, style, x, y, w, h, key)

    def lane(self, value, x, y, w, h, dashed=False):
        self.cell("", f"rounded=0;html=1;fillColor={PALE if not dashed else '#FFFFFF'};strokeColor={LINE};"
                      f"dashed={1 if dashed else 0};", x, y, w, h)
        self.cell(value, f"text;html=1;whiteSpace=wrap;{FONT}fontSize=13;fontStyle=1;fontColor={NAVY};"
                         f"fillColor=#FFFFFF;strokeColor={LINE};dashed={1 if dashed else 0};align=center;"
                         "verticalAlign=middle;spacing=6;", x, y, 150, h)

    def flag(self, value, x, y, w, h):
        style = (f"rounded=0;html=1;whiteSpace=wrap;{FONT}fontSize=12;fontColor={RUST};fillColor=#FFFFFF;"
                 f"strokeColor={RUST};strokeWidth=1;align=left;verticalAlign=middle;spacing=6;")
        return self.cell(value, style, x, y, w, h)

    def edge(self, a, b, label="", color=NAVY, dashed=False, erd=False, points=(), exit=None, entry=None):
        self.n += 1
        arrows = "startArrow=ERmandOne;endArrow=ERzeroToMany;startFill=0;endFill=0;" if erd else "endArrow=block;endFill=1;"
        style = (f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;{arrows}strokeColor={color};strokeWidth=1.5;"
                 f"dashed={1 if dashed else 0};{FONT}fontSize=11;fontColor={MUTE};labelBackgroundColor=#FFFFFF;")
        if exit:
            style += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            style += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        c = ET.SubElement(self.root, "mxCell", id=f"e{self.n}", parent="1", edge="1", source=a, target=b,
                          value=label, style=style)
        g = ET.SubElement(c, "mxGeometry", {"relative": "1", "as": "geometry"})
        if points:
            arr = ET.SubElement(g, "Array", {"as": "points"})
            for x, y in points:
                ET.SubElement(arr, "mxPoint", x=str(x), y=str(y))

    def line(self, x1, y1, x2, y2, color=NAVY, width=2):
        self.n += 1
        c = ET.SubElement(self.root, "mxCell", id=f"l{self.n}", parent="1", edge="1", value="",
                          style=f"endArrow=none;html=1;strokeColor={color};strokeWidth={width};")
        g = ET.SubElement(c, "mxGeometry", {"relative": "1", "as": "geometry"})
        ET.SubElement(g, "mxPoint", {"x": str(x1), "y": str(y1), "as": "sourcePoint"})
        ET.SubElement(g, "mxPoint", {"x": str(x2), "y": str(y2), "as": "targetPoint"})


def step(n, text, when=""):
    head = f"<b>{n}</b> · " if n else ""
    sub = f"<br><font color='{MUTE}' style='font-size:11px'>{when}</font>" if when else ""
    return f"{head}{text}{sub}"


# ------------------------------------------------------------- 1 As-is
p = Page("as-is", "As-is: BPM IQC vs yang terjadi pada kasus Part X",
         "Kotak = langkah yang tercatat · garis putus = saluran lisan/telepon · kotak merah = celah terhadap BPM (G1–G8)")
X, W = 40, 1520
lanes = [("Warehouse", 110), ("IQC", 250), ("Line PE (di luar BPM)", 390), ("Procurement (Buyer)", 530),
         ("Direktur Operasional", 670)]
for name, y in lanes:
    p.lane(name, X, y, W, 130, dashed=name.startswith("Line"))
w1 = p.box(step(1, "Terima barang, IIR ke IQC", "2 Sep dan 16 Sep"), 220, 130, 180, 70)
i2 = p.box(step(2, "Inspeksi sampling → OK, kirim ke line", "SLA BPM 1 hari"), 440, 270, 200, 70)
l0 = p.box(step("", "Part oleng ditemukan, Leader PE menelepon IQC", "tanggal tidak tercatat"), 680, 410, 220, 70, dashed=True)
ir = p.box(step("", "Recheck 100% (6.484 pcs), lembur", "24–31 Okt"), 940, 270, 200, 70)
i3 = p.box(step(3, "CAR ke Supplier A", "2 Nov"), 1180, 270, 160, 70)
b5 = p.box(step(5, "Rework di pabrik", "selama recheck, tanggal tidak tercatat"), 940, 550, 200, 70, dashed=True)
b6 = p.box(step(6, "Disposisi Return / Scrap / Close PO", "belum ada per 14 Des"), 1180, 550, 200, 70, stroke=RUST)
w4 = p.box(step(4, "Karantina barang NG", "status tidak jelas"), 1180, 130, 200, 70, stroke=RUST, dashed=True)
d8 = p.box(step("", "Email kronologi dan data recheck", "14 Des"), 1400, 690, 150, 70)
p.edge(w1, i2)
p.edge(i2, l0, "Part dipakai di line")
p.edge(l0, ir, "telepon", dashed=True, exit=(1, 0.5), entry=(0, 0.5))
p.edge(ir, b5, "lisan", dashed=True)
p.edge(ir, i3, "+2 hari")
p.edge(i3, b6)
p.edge(i3, w4, dashed=True)
p.edge(b6, d8, "+42 hari")
p.flag("G1 · Sampling OK, recheck 100% menemukan 15,76% NG", 220, 330, 200, 50)
p.flag("G2 · Tidak ada laporan tertulis, tanggal keluhan tidak diketahui", 680, 490, 220, 34)
p.flag("G3 · CAR 9 hari setelah recheck mulai; hari pertama sudah 30,77% NG", 1355, 270, 195, 70)
p.flag("G4 · Status NG di gudang dan line tidak jelas", 1395, 140, 155, 50)
p.flag("G5 · Buyer melakukan rework; hasil tidak tercatat", 720, 560, 200, 50)
p.flag("G6 · Belum ada keputusan 42 hari setelah CAR", 1180, 628, 200, 34)
p.flag("G7 · Tidak ada pengecekan produk yang sudah terkirim", 220, 690, 220, 50)
p.flag("G8 · Arahan tanpa pemilik dan tenggat; kasus berulang", 1180, 700, 200, 50)
p.text("Sumber: dokumen studi kasus (BPM dan kronologi) dan Lampiran 1 · lead time dihitung dari tanggal tercatat",
       40, 850, 1520, 24, 12, MUTE)

# ------------------------------------------------------------- 2 To-be
p = Page("to-be", "To-be: satu alur dari temuan sampai CAR ditutup",
         "Usulan · tiap langkah punya PIC dan batas waktu · A1–A12 merujuk rencana aksi · acuan standar di bawah",
         w=1700, h=840)
GREEN, RED = "#E6F2F1", "#F7ECE8"
cols = ["0 · Deteksi", "1 · Terima & inspeksi", "2 · Containment", "3 · Disposisi (MRB)",
        "4 · Tindakan korektif", "5 · Verifikasi & tutup"]
CX = [40 + k * 270 for k in range(6)]
for k, name in enumerate(cols):
    p.box(f"<b>{name}</b>", CX[k], 100, 262, 40, fill=NAVY, stroke=NAVY, color="#FFFFFF", size=14)
    p.cell("", f"rounded=1;arcSize=2;html=1;fillColor={PALE};strokeColor=none;", CX[k], 146, 262, 530)


def card(k, y, h, title, who, ref="", fill="#FFFFFF", stroke=NAVY, align="center"):
    sub = f"<br><font color='{MUTE}' style='font-size:11px'>{who}</font>"
    tag = f"<br><font color='{TEAL}' style='font-size:11px'>{ref}</font>" if ref else ""
    key = p.box(f"<b>{title}</b>{sub}{tag}", CX[k] + 12, y, 238, h, fill=fill, stroke=stroke)
    if align != "center":
        p.root[-1].set("style", p.root[-1].get("style") + "align=left;")
    return key


def decide(k, y, text, w=170, h=104):
    return p.cell(f"<b>{text}</b>", f"rhombus;html=1;whiteSpace=wrap;{FONT}fontSize=12;fontColor={INK};"
                  f"fillColor=#FFFFFF;strokeColor={NAVY};strokeWidth=1.5;", CX[k] + 131 - w / 2, y, w, h)


n1 = card(0, 170, 92, "Temuan di line, FQA, atau customer", "Leader → IQC lewat formulir NCR · ≤4 jam", "A8")
n2 = card(0, 290, 92, "Satu nomor NCR", "tanggal, jam, qty, foto, lot · langsung masuk pelacak", "A11")
r1 = card(1, 170, 70, "Terima + IIR", "Warehouse · hari datang")
r2 = card(1, 266, 92, "Sampling SNI ISO 2859-1", "IQC · ≤1 hari · normal atau diperketat sesuai riwayat supplier", "A6")
r3 = decide(1, 384, "Lot diterima?")
r4 = card(1, 520, 70, "Release ke gudang", "IQC · status OK di sistem", fill=GREEN, stroke=TEAL)
c1 = card(2, 170, 92, "Label NG + hold di semua lokasi", "Warehouse + IQC · ≤24 jam · gudang, line, WIP, transit", "A1", fill=RED, stroke=RUST)
c2 = card(2, 290, 92, "Telusuri produk jadi", "QA Manager + PPIC · ≤48 jam · putuskan info ke customer", "A2")
m1 = card(3, 170, 92, "Material Review Board", "QA memutus · Produksi, PPIC, Procurement · ≤3 hari kerja, sebelum need date", "A4, A10")
m2 = p.box("<b>Pilihan disposisi</b><br>• Return / pengganti dari supplier<br>• Sortir / rework: instruksi kerja QA + inspeksi ulang"
           "<br>• Pakai apa adanya: hanya dengan konsesi tertulis dan izin customer<br>• Scrap: approval Top Management",
           CX[3] + 12, 290, 238, 170, size=12)
p.root[-1].set("style", p.root[-1].get("style") + "align=left;")
m3 = card(3, 486, 80, "Procurement eksekusi", "debit note, PO pengganti, Close PO")
k1 = card(4, 170, 80, "CAR + permintaan 8D", "IQC · ≤1 hari setelah reject, bersamaan dengan containment", "A5, A9")
k2 = card(4, 272, 80, "Supplier sortir di lokasinya", "Supplier A · ≤24 jam setelah CAR · kiriman bertanda sortir", "A3")
k3 = card(4, 374, 86, "8D dari supplier", "D3 containment 24 jam · D4–D7 akar masalah dan tindakan ≤14 hari kerja", "A5")
k4 = card(4, 482, 86, "Inspeksi Part X diperketat", "IQC · sortir 100% selama containment, lalu sampling diperketat", "A6, A7")
v1 = decide(5, 158, "Lot berikut diterima?", w=200, h=96)
v1b = decide(5, 280, "Sudah 5 lot berturut-turut?", w=200, h=96)
v2 = card(5, 402, 104, "CAR ditutup", "IQC · kembali ke inspeksi normal · PPM dan CAR berulang masuk penilaian supplier", "A12", fill=GREEN, stroke=TEAL)
v3 = card(5, 530, 104, "Lot ditolak", "hitungan mulai dari 0 · 5 lot ditolak selama diperketat → penerimaan dihentikan sampai supplier memperbaiki", fill=RED, stroke=RUST)
p.edge(n1, n2)
p.edge(n1, c1, "masuk containment", dashed=True, exit=(0.5, 0), entry=(0.3, 0), points=[(171, 156), (663, 156)])
p.edge(r1, r2)
p.edge(r2, r3)
p.edge(r3, r4, "Ya")
p.edge(r3, c1, "Tidak", exit=(1, 0.5), entry=(0, 0.5), points=[(576, 436), (576, 216)])
p.edge(c1, c2)
p.edge(c1, m1)
p.edge(m1, m2)
p.edge(m2, m3)
p.edge(c1, k1, "bersamaan", exit=(0.8, 0), entry=(0.5, 0), points=[(782, 154), (1251, 154)])
p.edge(k1, k2)
p.edge(k2, k3)
p.edge(k3, k4)
p.edge(k4, v1, exit=(1, 0.5), entry=(0, 0.5), points=[(1386, 525), (1386, 206)])
p.edge(v1, v1b, "Ya")
p.edge(v1b, v2, "Ya")
p.edge(v1b, v1, "Belum", exit=(0, 0.5), entry=(0.25, 0.75), points=[(1402, 328), (1402, 230), (1471, 230)])
p.edge(v1, v3, "Tidak", exit=(1, 0.5), entry=(1, 0.5), points=[(1660, 206), (1660, 582)])
p.box("<b>Pelacak NCR / CAR bersama</b> (A11): umur kasus, lokasi karantina, PIC, tenggat · "
      "eskalasi otomatis ke QA Manager hari ke-3 dan Direktur Operasional hari ke-5 (A9) · ditinjau mingguan",
      40, 690, 1612, 50, stroke=TEAL, color=NAVY)
p.text("Acuan: ISO 9001:2015 klausul 8.4, 8.7, 10.2 · SNI ISO 2859-1 (aturan normal ↔ diperketat ↔ dihentikan) · "
       "IATF 16949 8.7.1.1 dan 10.2.3 bila diminta customer otomotif · format 8D. "
       "Hijau = lolos · merah = reject · belah ketupat = keputusan · garis putus = temuan dari luar inspeksi incoming.",
       40, 752, 1612, 40, 12, MUTE)

# ------------------------------------------------------------- 3 Fishbone
p = Page("fishbone", "Akar masalah: kenapa kasus Part X menggantung dan berulang",
         "Hitam = terlihat di kasus · abu miring = dugaan yang perlu dikonfirmasi")
p.line(120, 470, 1240, 470, NAVY, 3)
p.box("<b>Part X NG 15,76% dari 6.484 pcs</b><br>disposisi belum ada 42 hari setelah CAR", 1250, 420, 300, 100,
      fill=NAVY, stroke=NAVY, color="#FFFFFF", size=14)
groups = {}
for cid, cat, text, status in plan["causes"]:
    groups.setdefault(cat, []).append((cid, text, status))
slots = [(260, True), (620, True), (980, True), (440, False), (800, False)]
for (cat, items), (x, top) in zip(groups.items(), slots):
    y0 = 150 if top else 790
    p.line(x, y0, x + 180, 470, LINE, 2)
    p.text(cat, x - 120, y0 - 34 if top else y0 + 4, 240, 30, 15, NAVY, bold=True, align="center")
    for k, (cid, text, status) in enumerate(items):
        dugaan = status.startswith("Dugaan")
        y = (175 + k * 110) if top else (520 + k * 110)
        bottom = y + 92 if top else y
        reach = 180 * ((bottom - 150) if top else (790 - bottom)) / 320
        label = f"<b>{cid}</b> · {text}" + (f"<br><i>{status}</i>" if dugaan else "")
        p.text(label, x + reach + 14, y, 230, 92, 12, MUTE if dugaan else INK)

# ------------------------------------------------------------- 4 ERD 3NF
p = Page("erd-3nf", "Model data 3NF (PostgreSQL, skema p11)",
         "PK digarisbawahi · FK = kunci asing · notasi crow's foot · semua kolom NOT NULL kecuali (O)")
TABLES = {
    "supplier": [("PK", "supplier_id", "smallint"), ("UK", "supplier_name", "text")],
    "part": [("PK", "part_id", "smallint"), ("UK", "part_name", "text"), ("FK", "supplier_id", "smallint")],
    "lot": [("PK", "lot_no", "text"), ("FK", "part_id", "smallint"), ("", "arrival_date", "date"),
            ("", "incoming_result", "text")],
    "recheck_day": [("PK", "recheck_date", "date"), ("", "day_name", "text")],
    "surface_condition": [("PK", "surface_id", "smallint"), ("UK", "surface_label", "text")],
    "recheck_batch": [("PK", "source_row", "int"), ("FK", "part_id", "smallint"), ("FK", "recheck_date", "date"),
                      ("FK", "surface_id", "smallint"), ("", "ok_qty", "int"), ("", "ng_qty", "int"),
                      ("", "oleng_04_qty", "int"), ("", "oleng_05_qty", "int")],
    "bpm_step": [("PK", "step_no", "smallint"), ("", "pic", "text"), ("", "step", "text"), ("", "sla_days (O)", "smallint")],
    "case_event": [("PK", "event_id", "text"), ("", "event_date (O)", "date"), ("", "actor", "text"),
                   ("", "event", "text"), ("", "channel", "text"), ("", "written", "boolean"),
                   ("FK", "step_no (O)", "smallint"), ("", "source", "text")],
}
POS = {"supplier": (80, 160), "part": (420, 160), "lot": (420, 420), "recheck_batch": (800, 160),
       "recheck_day": (1200, 140), "surface_condition": (1200, 380), "bpm_step": (80, 560), "case_event": (420, 600)}


def table_html(name, cols):
    rows = "".join(
        f"<tr><td style='padding:2px 6px;color:{TEAL};font-weight:bold'>{k}</td>"
        f"<td style='padding:2px 6px'>{'<u>' + c + '</u>' if k == 'PK' else c}</td>"
        f"<td style='padding:2px 6px;color:{MUTE}'>{t}</td></tr>" for k, c, t in cols)
    return (f"<table style='width:100%;border-collapse:collapse;font-size:12px'><tr><td colspan='3' "
            f"style='background:{NAVY};color:#fff;font-weight:bold;padding:5px 6px'>{name}</td></tr>{rows}</table>")


ids = {}
for name, cols in TABLES.items():
    x, y = POS[name]
    ids[name] = p.cell(table_html(name, cols), f"html=1;whiteSpace=wrap;overflow=fill;{FONT}fillColor=#FFFFFF;"
                       f"strokeColor={NAVY};verticalAlign=top;align=left;spacing=0;", x, y, 270, 30 + 22 * len(cols),
                       key=f"t_{name}")
for a, b in [("supplier", "part"), ("part", "lot"), ("part", "recheck_batch"), ("recheck_day", "recheck_batch"),
             ("surface_condition", "recheck_batch"), ("bpm_step", "case_event")]:
    p.edge(ids[a], ids[b], erd=True, color=NAVY)
p.text("recheck_batch tidak punya FK ke lot: Lampiran 1 tidak mencatat lot per baris. Baris Total tidak dimuat; "
       "jumlah kolom diuji sama dengan baris Total.", 800, 480, 360, 70, 12, MUTE)

# ------------------------------------------------------------- 5 Lineage
p = Page("lineage", "Lineage: dari pindaian dokumen sampai ringkasan",
         "Setiap angka di workbook dan PDF bisa ditelusuri balik ke baris Lampiran 1")
nodes = [
    ("Pindaian dokumen<br>kasus + Lampiran 1", 40), ("Transkripsi manual<br>recheck_raw_transcribed.csv<br>case_events.csv", 300),
    ("run.py clean()<br>7 aturan C1–C7<br>cleaning_log.csv", 590), ("PostgreSQL p11<br>stage → 3NF → star → mart<br>10 uji negatif", 880),
    ("Ekspor analisis<br>kpi · daily · lead_times", 1170),
]
prev = None
for text, x in nodes:
    k = p.box(text, x, 250, 230, 100, size=13)
    if prev:
        p.edge(prev, k)
    prev = k
export_node = prev
wbk = p.box("Workbook 11 tab<br>(formula + QA)", 880, 520, 200, 80, fill=PALE)
pdf = p.box("Ringkasan PDF<br>1 halaman", 1140, 520, 200, 80, fill=PALE)
dia = p.box("Diagram draw.io<br>as-is · to-be · fishbone", 1380, 520, 200, 80, fill=PALE)
rca = p.box("rca_action.json<br>celah G1–G8 · akar R1–R6 · aksi A1–A12", 300, 520, 300, 80)
p.edge(export_node, wbk, exit=(0.2, 1), entry=(0.5, 0), points=[(1216, 450), (980, 450)])
p.edge(export_node, pdf, exit=(0.6, 1), entry=(0.5, 0))
p.edge(rca, wbk, exit=(1, 0.5), entry=(0, 0.5))
p.edge(rca, pdf, exit=(0.5, 1), entry=(0.5, 1), points=[(450, 680), (1240, 680)])
p.edge(rca, dia, exit=(0.5, 1), entry=(0.5, 1), points=[(450, 680), (1480, 680)])
p.text("Kontrol: jumlah OK/NG/0,4/0,5 = baris Total (3.987 / 1.022 / 912 / 563) · round trip stage ↔ mart · "
       "nama hari cocok dengan tanggal 2026", 40, 380, 900, 40, 13, MUTE)

ET.indent(book)
(here / "model.drawio").write_text(ET.tostring(book, encoding="unicode"))
print("pages", len(book))
