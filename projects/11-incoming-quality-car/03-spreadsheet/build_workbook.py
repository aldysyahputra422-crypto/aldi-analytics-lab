"""Build the Project 11 workbook from the transcribed raw file and PostgreSQL exports.

Formulas use relative references and named ranges only (no $, no sheet!refs)."""
from datetime import date
from pathlib import Path
import re

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.workbook.defined_name import DefinedName

root = Path(__file__).resolve().parents[1]
analysis = root / "06-analytics/analysis"
NAVY, TEAL, GRID = "172F46", "096C69", "C9CED6"
HEAD = Font(name="Arial", size=10, bold=True, color="FFFFFF")
BODY = Font(name="Arial", size=10, color="222222")
BOLD = Font(name="Arial", size=10, bold=True, color=NAVY)
TITLE = Font(name="Arial", size=14, bold=True, color=NAVY)
NOTE = Font(name="Arial", size=9, italic=True, color="5B6573")
FILL = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, PCT, DAY = "#,##0", "0.00%", "yyyy-mm-dd"
YELLOW, ORANGE, BLUE, GREY, RED = (
    PatternFill("solid", fgColor=c) for c in ("FFF2CC", "F8CBAD", "BDD7EE", "E7E6E6", "F4CCCC")
)

wb = Workbook()
names = {}


def name(label, sheet, ref):
    names[label] = f"'{sheet.title}'!" + re.sub(r"([A-Z]+)(\d+)", r"$\1$\2", ref)


def header(ws, row, c0, labels):
    for i, label in enumerate(labels):
        cell = ws.cell(row, c0 + i, label)
        cell.font, cell.fill, cell.border = HEAD, FILL, BOX
        cell.alignment = Alignment(vertical="center", wrap_text=True)


def body(ws, r0, r1, c0, c1):
    for row in ws.iter_rows(min_row=r0, max_row=r1, min_col=c0, max_col=c1):
        for cell in row:
            cell.font, cell.border = BODY, BOX
            cell.alignment = WRAP


def widths(ws, spec):
    for letter, w in spec.items():
        ws.column_dimensions[letter].width = w


def mark(ws, ref, formula, fill):
    ws.conditional_formatting.add(ref, FormulaRule(formula=[formula], fill=fill, stopIfTrue=False))


def rows_table(ws, r, c, title, labels, rows, note=None):
    ws.cell(r, c, title).font = BOLD
    if note:
        r += 1
        ws.cell(r, c, note).font = NOTE
    header(ws, r + 1, c, labels)
    for i, values in enumerate(rows, start=r + 2):
        for j, v in enumerate(values):
            ws.cell(i, c + j, v)
    body(ws, r + 2, r + 1 + len(rows), c, c + len(labels) - 1)
    return r + 2, r + 1 + len(rows)


raw = pd.read_csv(root / "02-data/recheck_raw_transcribed.csv", dtype=str, keep_default_na=False)
clean = pd.read_csv(root / "02-data/recheck_clean.csv")
log = pd.read_csv(root / "02-data/cleaning_log.csv", keep_default_na=False)
events = pd.read_csv(root / "02-data/case_events.csv", keep_default_na=False)
N = len(clean)

# ------------------------------------------------------------------ 00_README
ws = wb.active
ws.title = "00_README"
ws["A1"] = "11 · Incoming quality Part X: dari recheck sampai CAR yang menggantung"
ws["A1"].font = TITLE
rows_table(ws, 3, 1, "Ringkasan", ["Item", "Isi"], [
    ["Pertanyaan", "Di langkah BPM mana kasus Part X macet, berapa besar masalah mutunya, dan kontrol apa yang mencegahnya berulang?"],
    ["Sumber", "Dokumen studi kasus dari Head of Operational Excellence (dibagikan dengan izin). Perusahaan, part dan supplier sudah dianonimkan di dokumen asli."],
    ["Kelas data", "Kasus nyata yang dianonimkan · Lampiran 1 ditranskripsi manual dari pindaian · tanpa data tambahan"],
    ["Cakupan", "Lot 20260902 dan 20260916 · recheck 100% 24–31 Okt 2026 · kronologi sampai 14 Des 2026"],
    ["Grain", "1 baris = 1 baris sub-kelompok di tabel recheck Lampiran 1 (13 baris; baris Total dipakai sebagai kontrol)"],
    ["Aturan NG", "NG bila nilai oleng > 0,5. Kolom 0,4 dan 0,5 = jumlah part dengan nilai oleng tepat 0,4 dan 0,5 (masih lolos)."],
    ["Batas klaim", "Lot per baris, nilai oleng di bawah 0,4, biaya, dan tanggal keluhan pertama tidak tercatat di sumber."],
])
widths(ws, {"A": 18, "B": 110})

# --------------------------------------------------------------- 01_RAW_DATA
ws = wb.create_sheet("01_RAW_DATA")
header(ws, 1, 1, list(raw.columns))
for i, r in enumerate(raw.itertuples(index=False), start=2):
    for j, v in enumerate(r):
        ws.cell(i, j + 1, int(v) if j == 0 else ("NULL" if v == "" else v))
nr = len(raw) + 1
body(ws, 2, nr, 1, 7)
mark(ws, f"B2:B{nr}", 'B2="NULL"', BLUE)
mark(ws, f"D2:G{nr}", 'D2="–"', YELLOW)
mark(ws, f"D2:G{nr}", 'ISNUMBER(SEARCH(".",D2))', ORANGE)
mark(ws, f"A2:G{nr}", 'ROW()=15', GREY)
rows_table(ws, 1, 9, "Legenda", ["Tanda", "Arti"], [
    ["NULL", "Sel tanggal kosong karena sel gabungan di pindaian → diisi tanggal baris di atasnya"],
    ["–", "Strip → dibaca 0 (jumlah kolom hanya cocok dengan baris Total bila strip = 0)"],
    ["1.060", "Titik pemisah ribuan format Indonesia → angka 1060"],
    ["Total", "Baris total → bukan data, dipakai sebagai kontrol di 09_QA_DICTIONARY"],
])
for r, fill in zip(range(3, 7), (BLUE, YELLOW, ORANGE, GREY)):
    ws.cell(r, 9).fill = fill
widths(ws, {"A": 11, "B": 16, "C": 18, "D": 10, "E": 10, "F": 13, "G": 13, "H": 3, "I": 10, "J": 70})

# -------------------------------------------------------------- 02_CLEAN_DATA
ws = wb.create_sheet("02_CLEAN_DATA")
cols = ["source_row", "recheck_date", "day_name", "surface", "ok_qty", "ng_qty", "oleng_04_qty",
        "oleng_05_qty", "checked_qty", "ng_pct", "borderline_pct"]
header(ws, 1, 1, cols)
for i, r in enumerate(clean.itertuples(index=False), start=2):
    vals = [r.source_row, date.fromisoformat(r.recheck_date), r.day_name, r.surface, r.ok_qty, r.ng_qty,
            r.oleng_04_qty, r.oleng_05_qty, f"=SUM(E{i}:H{i})", f"=F{i}/I{i}", f"=(G{i}+H{i})/I{i}"]
    for j, v in enumerate(vals):
        ws.cell(i, j + 1, v)
    ws.cell(i, 2).number_format = DAY
    for j in range(5, 10):
        ws.cell(i, j).number_format = INT
    ws.cell(i, 10).number_format = ws.cell(i, 11).number_format = PCT
nc = N + 1
body(ws, 2, nc, 1, 11)
ws.auto_filter.ref = f"A1:K{nc}"
mark(ws, f"J2:J{nc}", "J2>0.2", RED)
widths(ws, {"A": 11, "B": 13, "C": 10, "D": 17, "E": 9, "F": 9, "G": 12, "H": 12, "I": 12, "J": 9, "K": 13})
for label, letter in zip(["CleanDate", "CleanSurface", "CleanOK", "CleanNG", "Clean04", "Clean05", "CleanChecked"],
                         "BDEFGHI"):
    name(label, ws, f"{letter}2:{letter}{nc}")

# ----------------------------------------------------------- 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
rows_table(ws, 1, 1, "Before → after (perubahan nyata dari 01_RAW_DATA)",
           ["Aturan", "Kolom", "Baris", "Baris sumber", "Before", "After", "Tindakan"],
           log.values.tolist())
widths(ws, {"A": 8, "B": 16, "C": 7, "D": 22, "E": 22, "F": 22, "G": 70})

# ------------------------------------------------------------------- 04_1NF
nf1 = [[r.source_row, date.fromisoformat(r.recheck_date), r.day_name, "Part X", "Supplier A", r.surface,
        r.ok_qty, r.ng_qty, r.oleng_04_qty, r.oleng_05_qty] for r in clean.itertuples(index=False)]
ws = wb.create_sheet("04_1NF")
r0, r1 = rows_table(ws, 1, 1, "1NF: satu baris per sub-kelompok, satu nilai per sel",
                    ["source_row", "recheck_date", "day_name", "part", "supplier", "surface", "ok_qty", "ng_qty",
                     "oleng_04_qty", "oleng_05_qty"], nf1,
                    "Dari RAW: sel tanggal gabungan diisi, 'Sabtu, 24 Okt' dipecah jadi tanggal + hari, strip → 0, baris Total dikeluarkan.")
for i in range(r0, r1 + 1):
    ws.cell(i, 2).number_format = DAY
widths(ws, {"A": 11, "B": 13, "C": 10, "D": 9, "E": 11, "F": 17, "G": 9, "H": 9, "I": 12, "J": 12})

# ------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF: kunci alami (recheck_date, urutan) · day_name hanya bergantung pada recheck_date → dipisah"
ws["A1"].font = BOLD
days = clean[["recheck_date", "day_name"]].drop_duplicates().values.tolist()
r0, r1 = rows_table(ws, 3, 1, "recheck_day", ["recheck_date", "day_name"],
                    [[date.fromisoformat(d), n] for d, n in days])
for i in range(r0, r1 + 1):
    ws.cell(i, 1).number_format = DAY
seq = clean.groupby("recheck_date").cumcount() + 1
r0, r1 = rows_table(ws, 3, 4, "recheck_batch", ["recheck_date", "urutan", "source_row", "part", "supplier", "surface",
                                                 "ok_qty", "ng_qty", "oleng_04_qty", "oleng_05_qty"],
                    [[date.fromisoformat(r.recheck_date), int(s), r.source_row, "Part X", "Supplier A", r.surface,
                      r.ok_qty, r.ng_qty, r.oleng_04_qty, r.oleng_05_qty]
                     for r, s in zip(clean.itertuples(index=False), seq)])
for i in range(r0, r1 + 1):
    ws.cell(i, 4).number_format = DAY
widths(ws, {"A": 13, "B": 10, "C": 3, "D": 13, "E": 8, "F": 11, "G": 9, "H": 11, "I": 17, "J": 9, "K": 9, "L": 12, "M": 12})

# ------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF: supplier bergantung pada part (bukan pada kunci) → dipindah ke tabel referensi"
ws["A1"].font = BOLD
rows_table(ws, 3, 1, "supplier", ["supplier_id", "supplier_name"], [[1, "Supplier A"]])
rows_table(ws, 7, 1, "part", ["part_id", "part_name", "supplier_id"], [[1, "Part X", 1]])
rows_table(ws, 11, 1, "lot", ["lot_no", "part_id", "arrival_date", "incoming_result"],
           [["20260902", 1, date(2026, 9, 2), "OK"], ["20260916", 1, date(2026, 9, 16), "OK"]])
ws["C13"].number_format = ws["C14"].number_format = DAY
rows_table(ws, 16, 1, "surface_condition", ["surface_id", "surface_label"], [[1, "Sudah sandblast"], [2, "Belum sandblast"]])
sid = {"Sudah sandblast": 1, "Belum sandblast": 2}
r0, r1 = rows_table(ws, 3, 6, "recheck_batch", ["source_row", "part_id", "recheck_date", "surface_id", "ok_qty",
                                                 "ng_qty", "oleng_04_qty", "oleng_05_qty"],
                    [[r.source_row, 1, date.fromisoformat(r.recheck_date), sid[r.surface], r.ok_qty, r.ng_qty,
                      r.oleng_04_qty, r.oleng_05_qty] for r in clean.itertuples(index=False)],
                    "Lot per sub-kelompok tidak tercatat di Lampiran 1, jadi recheck_batch tidak punya FK ke lot.")
for i in range(r0, r1 + 1):
    ws.cell(i, 8).number_format = DAY
widths(ws, {"A": 13, "B": 17, "C": 13, "D": 15, "E": 3, "F": 11, "G": 8, "H": 13, "I": 10, "J": 9, "K": 9, "L": 12, "M": 12})

# ---------------------------------------------------------- 07_TIMELINE_BPM
ws = wb.create_sheet("07_TIMELINE_BPM")
ev = [[e.event_id, date.fromisoformat(e.event_date) if e.event_date else "NULL", e.actor, e.event, e.channel,
       int(e.bpm_step) if e.bpm_step else "", "Ya" if e.channel in ("IIR", "CAR", "Email") else "Tidak"]
      for e in events.itertuples(index=False)]
r0, r1 = rows_table(ws, 1, 1, "Kronologi", ["ID", "Tanggal", "Pelaku", "Kejadian", "Saluran", "Langkah BPM", "Tertulis"], ev)
for i in range(r0, r1 + 1):
    ws.cell(i, 2).number_format = DAY
mark(ws, f"B{r0}:B{r1}", f'B{r0}="NULL"', BLUE)
mark(ws, f"G{r0}:G{r1}", f'G{r0}="Tidak"', YELLOW)
row = {e[0]: r for e, r in zip(ev, range(r0, r1 + 1))}
gap = [
    ["Recheck dimulai → CAR terbit", f"=B{row['E07']}-B{row['E04']}", 1, "Langkah 3: CAR saat Reject. Hasil hari pertama (24 Okt) sudah 30,77% NG."],
    ["Recheck selesai → CAR terbit", f"=B{row['E07']}-B{row['E05']}", 1, "Selama itu temuan hanya disampaikan lisan ke Buyer."],
    ["CAR terbit → 14 Des tanpa disposisi", f"=B{row['E08']}-B{row['E07']}", 5, "Langkah 6 tidak punya SLA di BPM; Scrap/Close PO butuh approval Top Management."],
    ["Recheck dimulai → eskalasi ke Direktur", f"=B{row['E08']}-B{row['E04']}", 7, "Eskalasi lewat email, arahan tanpa pemilik dan tenggat."],
    ["Lot 20260916 datang → recheck dimulai", f"=B{row['E04']}-B{row['E02']}", "", "Tanggal keluhan pertama dari line PE tidak tercatat."],
]
g0, g1 = rows_table(ws, r1 + 3, 1, "Lead time vs batas usulan (hari kalender)",
                    ["Interval", "Hari", "Batas usulan", "Catatan"], gap,
                    "Batas usulan bukan isi BPM sekarang; BPM hanya menetapkan inspeksi maksimal 1 hari.")
for i in range(g0, g1 + 1):
    ws.cell(i, 2).number_format = INT
mark(ws, f"B{g0}:B{g1}", f'AND(ISNUMBER(C{g0}),B{g0}>C{g0})', RED)
widths(ws, {"A": 34, "B": 12, "C": 22, "D": 70, "E": 28, "F": 12, "G": 10})

# --------------------------------------------------------------- 08_ANALYSIS
ws = wb.create_sheet("08_ANALYSIS")
ws["A1"] = "Hasil recheck 100% · 24–31 Okt 2026"
ws["A1"].font = BOLD
header(ws, 3, 1, ["Tanggal", "Dicek", "NG (>0,5)", "0,4", "0,5", "NG %", "Batas (0,4–0,5) %"])
dates = sorted(clean["recheck_date"].unique())
for i, d in enumerate(dates, start=4):
    ws.cell(i, 1, date.fromisoformat(d)).number_format = DAY
    ws.cell(i, 2, f"=SUMIFS(CleanChecked,CleanDate,A{i})")
    ws.cell(i, 3, f"=SUMIFS(CleanNG,CleanDate,A{i})")
    ws.cell(i, 4, f"=SUMIFS(Clean04,CleanDate,A{i})")
    ws.cell(i, 5, f"=SUMIFS(Clean05,CleanDate,A{i})")
    ws.cell(i, 6, f"=C{i}/B{i}").number_format = PCT
    ws.cell(i, 7, f"=(D{i}+E{i})/B{i}").number_format = PCT
t = 4 + len(dates)
ws.cell(t, 1, "Total")
for j, letter in enumerate("BCDE", start=2):
    ws.cell(t, j, f"=SUM({letter}4:{letter}{t - 1})")
ws.cell(t, 6, f"=C{t}/B{t}").number_format = PCT
ws.cell(t, 7, f"=(D{t}+E{t})/B{t}").number_format = PCT
body(ws, 4, t, 1, 7)
for c in range(1, 8):
    ws.cell(t, c).font = BOLD
name("TotalChecked", ws, f"B{t}")
name("TotalNG", ws, f"C{t}")
s = t + 2
header(ws, s, 1, ["Kondisi permukaan", "Dicek", "NG", "NG %"])
for i, label in enumerate(["Sudah sandblast", "Belum sandblast"], start=s + 1):
    ws.cell(i, 1, label)
    ws.cell(i, 2, f"=SUMIFS(CleanChecked,CleanSurface,A{i})")
    ws.cell(i, 3, f"=SUMIFS(CleanNG,CleanSurface,A{i})")
    ws.cell(i, 4, f"=C{i}/B{i}").number_format = PCT
body(ws, s + 1, s + 2, 1, 4)
ws.cell(s + 3, 1, "Sudah sandblast hanya 1 kelompok (78 pcs): terlalu kecil untuk menilai efek rework.").font = NOTE
widths(ws, {"A": 20, "B": 10, "C": 11, "D": 9, "E": 9, "F": 9, "G": 17})

# ----------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol QA"
ws["A1"].font = BOLD
header(ws, 3, 1, ["#", "Kontrol", "Hitung", "Harapan", "Status"])
checks = [
    ("Baris data bersih", "=COUNT(CleanOK)", 13),
    ("Jumlah OK = baris Total Lampiran 1", "=SUM(CleanOK)", 3987),
    ("Jumlah NG = baris Total", "=SUM(CleanNG)", 1022),
    ("Jumlah oleng 0,4 = baris Total", "=SUM(Clean04)", 912),
    ("Jumlah oleng 0,5 = baris Total", "=SUM(Clean05)", 563),
    ("Total dicek = OK + NG + 0,4 + 0,5", "=SUM(CleanChecked)", 6484),
    ("Analisis harian = data bersih", "=TotalChecked", 6484),
    ("NG analisis harian = data bersih", "=TotalNG", 1022),
    ("Kuantitas negatif", '=COUNTIF(CleanOK,"<0")+COUNTIF(CleanNG,"<0")+COUNTIF(Clean04,"<0")+COUNTIF(Clean05,"<0")', 0),
    ("Kondisi permukaan di luar daftar", '=COUNTA(CleanSurface)-COUNTIF(CleanSurface,"Sudah sandblast")-COUNTIF(CleanSurface,"Belum sandblast")', 0),
]
for i, (label, formula, expected) in enumerate(checks, start=4):
    for j, v in enumerate([i - 3, label, formula, expected, f'=IF(C{i}=D{i},"OK","CEK")'], start=1):
        ws.cell(i, j, v)
body(ws, 4, 3 + len(checks), 1, 5)
mark(ws, f"E4:E{3 + len(checks)}", 'E4="CEK"', RED)
d0 = 6 + len(checks)
rows_table(ws, d0, 1, "Kamus data 02_CLEAN_DATA", ["Kolom", "Tipe", "Arti"], [
    ["source_row", "int", "Urutan baris di tabel Lampiran 1 (1–13)"],
    ["recheck_date", "date", "Tanggal recheck; tahun 2026 dari nomor lot"],
    ["day_name", "text", "Nama hari seperti tertulis di sumber, dicek cocok dengan tanggal"],
    ["surface", "text", "Keterangan sumber: Sudah sandblast / Belum sandblast"],
    ["ok_qty", "int", "Part OK (pcs)"],
    ["ng_qty", "int", "Part NG, nilai oleng > 0,5 (pcs)"],
    ["oleng_04_qty / oleng_05_qty", "int", "Part dengan nilai oleng tepat 0,4 / 0,5 (pcs), masih lolos"],
    ["checked_qty", "rumus", "OK + NG + 0,4 + 0,5"],
    ["ng_pct / borderline_pct", "rumus", "NG ÷ dicek / (0,4 + 0,5) ÷ dicek"],
])
widths(ws, {"A": 26, "B": 44, "C": 12, "D": 10, "E": 9})

# -------------------------------------------------------------- 10_RCA_ACTION
ws = wb.create_sheet("10_RCA_ACTION")
import json
plan = json.loads((root / "06-analytics/rca_action.json").read_text())
r0, r1 = rows_table(ws, 1, 1, "Celah terhadap BPM", ["ID", "Langkah BPM", "Yang terjadi", "Bukti"], plan["gaps"])
a0, a1 = rows_table(ws, r1 + 3, 1, "Akar masalah", ["ID", "Kategori", "Akar masalah", "Status bukti"], plan["causes"])
rows_table(ws, a1 + 3, 1, "Rencana aksi", ["ID", "Fase", "Aksi", "PIC", "Tenggat", "Ukuran selesai"], plan["actions"])
widths(ws, {"A": 6, "B": 22, "C": 62, "D": 42, "E": 12, "F": 40})

for label, ref in names.items():
    wb.defined_names[label] = DefinedName(label, attr_text=ref)
out = root / "03-spreadsheet/IQC-PartX-2026.xlsx"
wb.save(out)
print(out.name, wb.sheetnames)
