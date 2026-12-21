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
p = Page("to-be", "To-be: alur dengan batas waktu, pemilik, dan pelacak CAR",
         "Usulan, belum diterapkan · angka hari = batas usulan · A1–A12 merujuk rencana aksi")
lanes = [("Produksi / Line", 110), ("IQC", 250), ("Warehouse", 390), ("Forum disposisi", 530), ("Supplier A", 670)]
for name, y in lanes:
    p.lane(name, X, y, W, 130)
t0 = p.box(step(0, "Formulir NCR tertulis", "≤1 hari kerja · A8"), 220, 130, 180, 70)
t1 = p.box(step(2, "Hold lot + recheck; inspeksi diperketat", "A6, A7"), 440, 270, 200, 70)
t2 = p.box(step(3, "CAR + 8D ke supplier", "≤1 hari setelah reject · A5, A9"), 680, 270, 200, 70)
t3 = p.box(step(4, "Karantina berlabel, satu lokasi", "≤1 hari · A1"), 680, 410, 200, 70)
t4 = p.box(step(6, "Return / Scrap / Close PO + cek produk terkirim", "≤5 hari · A2, A4, A10"), 940, 550, 240, 70)
t5 = p.box(step(5, "Pengganti + laporan 8D", "A3, A5"), 940, 690, 240, 70)
t6 = p.box(step("", "Verifikasi 3 lot → CAR ditutup", "A12"), 1240, 270, 200, 70)
p.edge(t0, t1)
p.edge(t1, t2)
p.edge(t2, t3)
p.edge(t3, t4)
p.edge(t4, t5)
p.edge(t5, t6, points=[(1340, 725)])
p.box("<b>Eskalasi otomatis</b> · hari ke-3 ke QA Manager · hari ke-7 ke Direktur Operasional (A9)",
      1240, 130, 300, 70, fill=PALE)
p.box("<b>Pelacak CAR bersama</b> (A11): status, umur kasus, lokasi karantina, PIC, tenggat · ditinjau mingguan",
      190, 820, 1370, 44, fill="#FFFFFF", stroke=TEAL, color=NAVY)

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
