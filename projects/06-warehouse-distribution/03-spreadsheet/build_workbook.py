"""Build the 10-tab Project 06 workbook from the clean CSV and PostgreSQL exports.

Formulas use relative references and named ranges only (no $, no sheet!refs)."""
from datetime import date
import re
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.workbook.defined_name import DefinedName

root = Path(__file__).resolve().parents[1]
model = root / "06-analytics/model"
analysis = root / "06-analytics/analysis"
NAVY, TEAL, AMBER, GRID, PALE = "172F46", "096C69", "945307", "C9CED6", "F2F4F7"
HEAD = Font(name="Arial", size=10, bold=True, color="FFFFFF")
BODY = Font(name="Arial", size=10, color="222222")
BOLD = Font(name="Arial", size=10, bold=True, color=NAVY)
TITLE = Font(name="Arial", size=14, bold=True, color=NAVY)
NOTE = Font(name="Arial", size=9, italic=True, color="5B6573")
OUT = Font(name="Arial", size=10, color=TEAL)
FILL = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, DEC, PCT, DAY = "#,##0", "0.00", "0.0%", "yyyy-mm-dd"
YELLOW, ORANGE, BLUE, GREY, GREEN = (
    PatternFill("solid", fgColor=c) for c in ("FFF2CC", "F8CBAD", "BDD7EE", "E7E6E6", "C6EFCE")
)

wb = Workbook()
names = {}


def name(label, sheet, ref):
    absolute = re.sub(r"([A-Z]+)(\d+)", r"$\1$\2", ref)
    names[label] = f"'{sheet.title}'!{absolute}"


def header(ws, row, c0, labels):
    for i, label in enumerate(labels):
        cell = ws.cell(row, c0 + i, label)
        cell.font, cell.fill, cell.border = HEAD, FILL, BOX
        cell.alignment = Alignment(vertical="center", wrap_text=True)


def body(ws, r0, r1, c0, c1, font=BODY):
    for row in ws.iter_rows(min_row=r0, max_row=r1, min_col=c0, max_col=c1):
        for cell in row:
            cell.font, cell.border = font, BOX


def widths(ws, spec):
    for letter, w in spec.items():
        ws.column_dimensions[letter].width = w


def mark(ws, ref, formula, fill):
    ws.conditional_formatting.add(ref, FormulaRule(formula=[formula], fill=fill, stopIfTrue=False))


def legend(ws, r, c, rows):
    header(ws, r, c, ["Tanda", "Arti"])
    for i, (fill, sample, text) in enumerate(rows, start=r + 1):
        cell = ws.cell(i, c, sample)
        cell.fill, cell.font, cell.border = fill, BODY, BOX
        note = ws.cell(i, c + 1, text)
        note.font, note.border = BODY, BOX
    ws.column_dimensions[col(c)].width = 18
    ws.column_dimensions[col(c + 1)].width = 48


def table(ws, r, c, title, frame, note=None):
    ws.cell(r, c, title).font = BOLD
    if note:
        ws.cell(r + 1, c, note).font = NOTE
        r += 1
    header(ws, r + 1, c, list(frame.columns))
    for i, values in enumerate(frame.itertuples(index=False), start=r + 2):
        for j, v in enumerate(values):
            ws.cell(i, c + j, None if pd.isna(v) else v)
    last = r + 1 + len(frame)
    body(ws, r + 2, last, c, c + len(frame.columns) - 1)
    return r + 2, last


def load(t):
    return pd.read_csv(model / f"{t}.csv", keep_default_na=False)


iso = date.fromisoformat

# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(root / "02-data/picks_raw_public.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:F{nr}"
widths(ws_raw, {"A": 13, "B": 12, "C": 11, "D": 22, "E": 16, "F": 14})
mark(ws_raw, f"E2:E{nr}", 'RIGHT(E2,1)=" "', YELLOW)
mark(ws_raw, f"C2:C{nr}", "VALUE(C2)>20", ORANGE)
mark(ws_raw, f"E2:E{nr}", 'OR(LEFT(E2,2)="RC",LEFT(E2,2)="ZN",LEFT(E2,2)="C-")', BLUE)
legend(ws_raw, 1, 8, [
    (YELLOW, "H-06-13     ", "Spasi di akhir kode lokasi → dipangkas di 02_CLEAN_DATA"),
    (ORANGE, "265.0", "Size (US) > 20 (nilai tidak standar) → ditandai, tidak diimputasi"),
    (BLUE, "RC-01", "Kode lokasi non-rak tanpa koordinat di Storage_Location.csv"),
])
for label, letter in {"RawWave": "A", "RawRef": "B", "RawSize": "C", "RawLocation": "E", "RawOperator": "F"}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
mart = pd.read_csv(root / "06-analytics/reporting_mart.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "pick_id", "wave_number", "wave_date", "month_start", "week_start",
    "reference", "abc_code", "size_us", "location_code", "aisle_code",
    "location_mapped", "operator_name", "wave_location_key", "location_band",
    "quantity_to_pick", "first_wave_flag", "first_wave_loc_flag",
    "unmatched_loc_flag", "high_loc_wave_first_flag",
]
ws.append(cols)
for i, r in enumerate(mart.itertuples(index=False), start=2):
    ws.append([
        int(r.pick_id),
        int(r.wave_number),
        iso(r.wave_date),
        f"=DATE(YEAR(C{i}),MONTH(C{i}),1)",
        f"=C{i}-WEEKDAY(C{i},2)+1",
        r.reference,
        f"=VLOOKUP(F{i},ProductLookup,2,FALSE)",
        float(r.size_us),
        r.location_code,
        f"=VLOOKUP(I{i},LocationLookup,2,FALSE)",
        f'=IF(VLOOKUP(I{i},LocationLookup,3,FALSE)=1,"Mapped","Unmapped")',
        r.operator_name,
        f'=B{i}&"|"&I{i}',
        f"=VLOOKUP(B{i},WaveLookup,3,FALSE)",
        int(r.quantity_to_pick),
        int(r.first_wave_flag),
        int(r.first_wave_loc_flag),
        f'=IF(K{i}="Unmapped",1,0)',
        f"=IF(AND(P{i}=1,VLOOKUP(B{i},WaveLookup,2,FALSE)>=18),1,0)",
    ])
n = len(mart) + 1
header(ws, 1, 1, cols)
for letter in "CDE":
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=ord(letter) - 64, max_col=ord(letter) - 64):
        cell.number_format = DAY
ws.auto_filter.ref = f"A1:S{n}"
mark(ws, f"K2:K{n}", 'K2="Unmapped"', BLUE)
mark(ws, f"H2:H{n}", "H2>20", ORANGE)
legend(ws, 1, 21, [
    (BLUE, "Unmapped", "Lokasi tanpa koordinat di Storage_Location.csv (1.818 unit)"),
    (ORANGE, "265.0", "Size (US) > 20 (dipertahankan apa adanya, tanpa imputasi)"),
])
widths(ws, {
    col(i + 1): w for i, w in enumerate(
        [10, 13, 12, 12, 12, 11, 10, 9, 14, 11, 15, 14, 18, 14, 15, 14, 16, 16, 20]
    )
})
for label, letter in {
    "CleanPickId": "A", "CleanWave": "B", "CleanDate": "C", "CleanMonth": "D", "CleanWeek": "E",
    "CleanRef": "F", "CleanABC": "G", "CleanSize": "H", "CleanLoc": "I", "CleanAisle": "J",
    "CleanMapped": "K", "CleanOp": "L", "CleanBand": "N", "CleanQty": "O",
    "CleanFirstWave": "P", "CleanFirstWaveLoc": "Q", "CleanUnmatched": "R", "CleanHighLocWave": "S",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after"
ws["A1"].font = TITLE
clog = pd.read_csv(root / "02-data/cleaning_log.csv", keep_default_na=False)
formulas = {
    "C1": '=COUNTIF(RawLocation,"* ")',
    "C2": "=COUNTA(RawLocation)",
    "C3": '=COUNTIF(CleanSize,">20")',
    "C4": None,
    "C5": '=COUNTIF(CleanMapped,"Unmapped")',
    "C6": "=COUNTA(CleanDate)",
    "C7": None,
}
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh pick_id", "Baris (hitung)", "Baris (log)", "Status"])
for i, r in enumerate(clog.itertuples(index=False), start=4):
    ex = int(r.example_pick_id) if str(r.example_pick_id).isdigit() else None
    for j, v in enumerate([r.rule, r.column, r.before_sample, r.after_sample, ex], start=1):
        ws.cell(i, j, v)
    if r.rule == "C1":
        ws.cell(i, 3).fill, ws.cell(i, 4).fill = YELLOW, GREEN
    elif r.rule == "C3":
        ws.cell(i, 3).fill = ORANGE
    elif r.rule == "C5":
        ws.cell(i, 3).fill, ws.cell(i, 4).fill = BLUE, BLUE
    f = formulas.get(r.rule)
    ws.cell(i, 6, f).number_format = INT
    ws.cell(i, 7, int(r.rows_affected)).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(clog)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Lingkup: Sep–Okt 2023 (36.465 baris dari 215.192 total Jan–Okt 2023) · imputasi: 0 · baris ditolak dalam lingkup: 0").font = NOTE
widths(ws, {"A": 9, "B": 28, "C": 28, "D": 28, "E": 15, "F": 16, "G": 13, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · kunci baris unik & nilai atomik"
ws["A1"].font = TITLE
ws["A3"] = "A. Picking_Wave tanpa PK (baris identik) → tambah pick_id"
ws["A3"].font = BOLD
ws["A4"] = "Grain sumber = 1 unit/baris; di Sep–Okt 2023 terdapat 17.242 baris identik bila tanpa nomor urut sumber."
ws["A4"].font = NOTE
header(ws, 5, 1, ["Before: waveNumber", "reference", "locations", "After: pick_id", "wave_number", "location_code"])
dup_sample = mart[mart.duplicated(subset=["wave_number", "reference", "location_code"], keep=False)].head(5)
for i, r in enumerate(dup_sample.itertuples(index=False), start=6):
    ws.cell(i, 1, int(r.wave_number))
    ws.cell(i, 2, r.reference)
    ws.cell(i, 3, r.location_code)
    ws.cell(i, 4, int(r.pick_id))
    ws.cell(i, 5, int(r.wave_number))
    ws.cell(i, 6, r.location_code)
body(ws, 6, 5 + len(dup_sample), 1, 6)

ws["A13"] = "B. Storage_Location.position (multi-nilai) → atomik (coord_x, coord_y, coord_z)"
ws["A13"].font = BOLD
ws["A14"] = "Kolom position pada Storage_Location.csv menggabungkan 3 koordinat dalam 1 sel ('x, y, z')."
ws["A14"].font = NOTE
sl_ref = pd.read_csv(root / "02-data/reference/storage_location.csv").head(8)
header(ws, 15, 1, ["Before: originalLocation", "position (multi-nilai)", "After: location_code", "aisle_code", "coord_x", "coord_y", "coord_z"])
for i, r in enumerate(sl_ref.itertuples(index=False), start=16):
    ws.cell(i, 1, r.location_code)
    c_pos = ws.cell(i, 2, f"{r.coord_x}, {r.coord_y}, {r.coord_z}")
    c_pos.fill = BLUE
    ws.cell(i, 3, r.location_code)
    ws.cell(i, 4, r.aisle_code)
    ws.cell(i, 5, int(r.coord_x))
    ws.cell(i, 6, int(r.coord_y))
    ws.cell(i, 7, int(r.coord_z))
body(ws, 16, 15 + len(sl_ref), 1, 7)
widths(ws, {"A": 24, "B": 22, "C": 20, "D": 15, "E": 14, "F": 15, "G": 10})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · hilangkan dependensi parsial pada kunci gabungan"
ws["A1"].font = TITLE
header(ws, 3, 1, ["Tabel / Kunci", "Dependensi yang diuji", "Jenis", "Keputusan 2NF"])
deps2 = [
    ("pick_event (PK: pick_id)", "Kunci tunggal → tidak mungkin ada dependensi parsial", "Sudah 2NF", "Pertahankan pick_id"),
    ("wave_operator (PK: wave_number, operator_id)", "wave_number → wave_date, order_count, ordered_units",
     "Parsial (hanya sebagian kunci)", "Pisah ke tabel wave"),
    ("wave_operator (PK: wave_number, operator_id)", "operator_id → operator_name",
     "Parsial (hanya sebagian kunci)", "Pisah ke tabel operator"),
    ("wave_operator (PK: wave_number, operator_id)", "23 wave di Sep–Okt 2023 dikerjakan 2 operator (M:N)",
     "Kunci penuh tanpa atribut lain", "Pertahankan jembatan wave_operator"),
]
for i, vals in enumerate(deps2, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 7, 1, 4)

wo = load("wave_operator")
op_map = load("operator").set_index("operator_id").operator_name.to_dict()
multi_waves = wo.groupby("wave_number").filter(lambda g: len(g) > 1).copy()
multi_waves["operator_name"] = multi_waves["operator_id"].map(op_map)
table(ws, 9, 1, f"Bukti M:N · 23 wave multi-operator ({len(multi_waves)} baris pasangan)", multi_waves,
      "PK (wave_number, operator_id) · membuktikan wave_number ↛ operator")

ws["F3"] = "wave_operator (seluruh 1.591 pasangan)"
ws["F3"].font = BOLD
ws["F4"] = "PK (wave_number, operator_id) · FK ke wave dan operator"
ws["F4"].font = NOTE
header(ws, 5, 6, ["wave_number", "operator_id"])
for i, (wn, oid) in enumerate(zip(wo.wave_number, wo.operator_id), start=6):
    ws.cell(i, 6, int(wn))
    ws.cell(i, 7, int(oid))
body(ws, 6, 5 + len(wo), 6, 7)
name("WaveOpLink", ws, f"G6:G{5 + len(wo)}")
widths(ws, {"A": 38, "B": 44, "C": 28, "D": 30, "E": 3, "F": 14, "G": 12})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · pisahkan dependensi transitif"
ws["A1"].font = TITLE
deps3 = [
    ("reference → abc_code, sector", "171 produk aktif, tiap reference tepat 1 kelas ABC dan 1 sektor", "product + abc_class"),
    ("location_code → aisle_code, coord_x/y/z, is_mapped", "1.081 lokasi unik (1.075 terpetakan, 6 tanpa koordinat)", "storage_location + aisle"),
    ("wave_number → wave_date, order_count, ordered_units", "1.568 wave, tiap wave tepat 1 tanggal pembuatan", "wave"),
    ("operator_name (teks berulang)", "10 operator aktif di Sep–Okt 2023", "operator"),
    ("wave_number ↛ operator", "23 wave punya 2 operator", "tidak digabung (pakai wave_operator)"),
    ("(coord_x, coord_y, coord_z) ↛ location_code", "Beberapa lokasi berbagi koordinat rak", "location_code tetap kunci unik"),
]
header(ws, 3, 1, ["Dependensi di tabel datar", "Bukti dari data", "Hasil 3NF"])
for i, vals in enumerate(deps3, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 38, "B": 44, "C": 28, "D": 3})

# Reference tables laid out horizontally starting at column E (col 5).
c = 5
model_counts = {}

# 1) abc_class
f_abc = load("abc_class")
r0, r1 = table(ws, 3, c, "abc_class", f_abc, "PK abc_code")
hc = c + len(f_abc.columns)
header(ws, r0 - 1, hc, ["picks"])
for r in range(r0, r1 + 1):
    ws.cell(r, hc, f"=COUNTIF(CleanABC,{col(c)}{r})").number_format = INT
body(ws, r0, r1, hc, hc, OUT)
name("AbcPicks", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
model_counts["abc_class"] = len(f_abc)
widths(ws, {col(c): 10, col(c + 1): 24, col(hc): 11, col(hc + 1): 3})
c = hc + 2

# 2) aisle
f_aisle = load("aisle")
r0, r1 = table(ws, 3, c, "aisle", f_aisle, "PK aisle_code")
hc = c + len(f_aisle.columns)
header(ws, r0 - 1, hc, ["picks"])
for r in range(r0, r1 + 1):
    ws.cell(r, hc, f"=COUNTIF(CleanAisle,{col(c)}{r})").number_format = INT
body(ws, r0, r1, hc, hc, OUT)
name("AislePicks", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
model_counts["aisle"] = len(f_aisle)
widths(ws, {col(c): 11, col(c + 1): 20, col(hc): 11, col(hc + 1): 3})
c = hc + 2

# 3) operator
f_op = load("operator")
r0, r1 = table(ws, 3, c, "operator", f_op, "PK operator_id")
hc = c + len(f_op.columns)
header(ws, r0 - 1, hc, ["picks"])
for r in range(r0, r1 + 1):
    ws.cell(r, hc, f"=COUNTIF(CleanOp,{col(c + 1)}{r})").number_format = INT
body(ws, r0, r1, hc, hc, OUT)
name("OperatorName", ws, f"{col(c + 1)}{r0}:{col(c + 1)}{r1}")
name("OperatorPicks", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
model_counts["operator"] = len(f_op)
widths(ws, {col(c): 11, col(c + 1): 14, col(hc): 11, col(hc + 1): 3})
c = hc + 2

# 4) product (reference first for VLOOKUP ProductLookup: reference -> abc_code, sector)
f_prod = load("product")[["reference", "abc_code", "sector", "product_id"]]
r0, r1 = table(ws, 3, c, "product", f_prod, "PK product_id · UK reference · FK abc_code")
hc = c + len(f_prod.columns)
header(ws, r0 - 1, hc, ["picks"])
for r in range(r0, r1 + 1):
    ws.cell(r, hc, f"=COUNTIF(CleanRef,{col(c)}{r})").number_format = INT
body(ws, r0, r1, hc, hc, OUT)
name("ProductLookup", ws, f"{col(c)}{r0}:{col(c + 2)}{r1}")
name("ProductRef", ws, f"{col(c)}{r0}:{col(c)}{r1}")
name("ProductPicks", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
model_counts["product"] = len(f_prod)
widths(ws, {col(c): 12, col(c + 1): 10, col(c + 2): 9, col(c + 3): 11, col(hc): 11, col(hc + 1): 3})
c = hc + 2

# 5) storage_location (location_code first for LocationLookup: location_code -> aisle_code, is_mapped, x, y, z)
f_loc = load("storage_location").copy()
f_loc["is_mapped"] = f_loc["is_mapped"].map({"t": 1, "f": 0, True: 1, False: 0, "True": 1, "False": 0})
f_loc = f_loc[["location_code", "aisle_code", "is_mapped", "coord_x", "coord_y", "coord_z", "location_id"]]
r0, r1 = table(ws, 3, c, "storage_location", f_loc, "PK location_id · UK location_code · FK aisle_code")
name("LocationLookup", ws, f"{col(c)}{r0}:{col(c + 2)}{r1}")
name("LocationCode", ws, f"{col(c)}{r0}:{col(c)}{r1}")
model_counts["storage_location"] = len(f_loc)
for j, w in enumerate([14, 11, 10, 9, 9, 9, 11]):
    ws.column_dimensions[col(c + j)].width = w
ws.column_dimensions[col(c + 7)].width = 3
c += 8

# 6) wave (wave_number first for WaveLookup: wave_number -> unique_locations, location_band, order_count, ordered_units)
f_dw = load("dim_wave")[["wave_number", "unique_locations", "location_band", "order_count", "ordered_units", "wave_date"]]
r0, r1 = table(ws, 3, c, "wave", f_dw, "PK wave_number · agregat pesanan per wave")
name("WaveLookup", ws, f"{col(c)}{r0}:{col(c + 2)}{r1}")
name("WaveNum", ws, f"{col(c)}{r0}:{col(c)}{r1}")
model_counts["wave"] = len(f_dw)
for j, w in enumerate([13, 15, 14, 12, 13, 12]):
    ws.column_dimensions[col(c + j)].width = w

# ------------------------------------------------------------- 07_FACT_PICK
ws = wb.create_sheet("07_FACT_PICK")
fact = load("pick_event")
ws.append(list(fact.columns))
for vals in fact.itertuples(index=False):
    ws.append([
        int(vals[0]), int(vals[1]), int(vals[2]), int(vals[3]), int(vals[4]),
        float(vals[5]), 1 if str(vals[6]) in ("t", "True", "1") else 0, int(vals[7]),
    ])
header(ws, 1, 1, list(fact.columns))
ws.auto_filter.ref = f"A1:H{len(fact) + 1}"
widths(ws, {"A": 10, "B": 13, "C": 11, "D": 12, "E": 12, "F": 10, "G": 20, "H": 16})
name("FactPickId", ws, f"A2:A{len(fact) + 1}")

# --------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis beban gelombang picking · Mendeley Sep–Okt 2023"
ws["A1"].font = TITLE

r = 3
ws.cell(r, 1, "A. Angka utama").font = BOLD
header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total unit di-pick", "=SUM(CleanQty)", INT, "Jumlah baris pick (quantity_to_pick = 1)"),
    ("Total gelombang (wave)", "=SUM(CleanFirstWave)", INT, "Wave unik pada Sep–Okt 2023"),
    ("Total pasangan wave–lokasi", "=SUM(CleanFirstWaveLoc)", INT, "Kunjungan lokasi unik per wave"),
    ("Intensitas picking (unit/lokasi)", f"=B{r+2}/B{r+4}", DEC, "Total unit / pasangan wave–lokasi"),
    ("Rata-rata lokasi unik per wave", f"=B{r+4}/B{r+3}", DEC, "Pasangan wave–lokasi / total wave"),
    ("Wave beban tinggi (>=18 lokasi)", "=SUM(CleanHighLocWave)", INT, "Wave dengan >=18 lokasi unik"),
    ("Porsi wave beban tinggi", f"=B{r+7}/B{r+3}", PCT, "Wave >=18 lokasi / total wave"),
    ("Unit dari lokasi tanpa koordinat", "=SUM(CleanUnmatched)", INT, "Pick dari 6 kode lokasi di luar Storage_Location.csv"),
    ("Porsi unit tanpa koordinat", f"=B{r+9}/B{r+2}", PCT, "Unit tanpa koordinat / total unit"),
    ("Operator / Produk / Lokasi aktif", '=COUNTA(OperatorName)&" / "&COUNTA(ProductRef)&" / "&COUNTA(LocationCode)', None, "Entitas aktif di lingkup Sep–Okt 2023"),
]
for i, (label, f, fmt, d) in enumerate(kpi_rows, start=r + 2):
    ws.cell(i, 1, label)
    ws.cell(i, 2, f).number_format = fmt or "General"
    ws.cell(i, 3, d)
body(ws, r + 2, r + 1 + len(kpi_rows), 1, 3)
body(ws, r + 2, r + 1 + len(kpi_rows), 2, 2, OUT)
name("TotalUnits", ws, f"B{r+2}")
name("TotalWaves", ws, f"B{r+3}")
name("TotalPairs", ws, f"B{r+4}")
r += len(kpi_rows) + 4


def group_block(r, title, note, labels, crit_range, col_label, is_date=False, date_fmt="mmm yyyy"):
    ws.cell(r, 1, title).font = BOLD
    if note:
        ws.cell(r + 1, 1, note).font = NOTE
        r += 1
    heads = [col_label, "Wave", "Unit", "Pasangan wave–lokasi", "Rata-rata lokasi/wave",
             "Intensitas", "Wave >=18 lokasi", "Porsi >=18 lokasi", "Unit tanpa koordinat"]
    header(ws, r + 1, 1, heads)
    for k, lab in enumerate(labels):
        i = r + 2 + k
        c1 = ws.cell(i, 1, iso(lab) if is_date else lab)
        if is_date:
            c1.number_format = date_fmt
        ws.cell(i, 2, f"=SUMIFS(CleanFirstWave,{crit_range},A{i})").number_format = INT
        ws.cell(i, 3, f"=SUMIFS(CleanQty,{crit_range},A{i})").number_format = INT
        ws.cell(i, 4, f"=SUMIFS(CleanFirstWaveLoc,{crit_range},A{i})").number_format = INT
        ws.cell(i, 5, f'=IF(B{i}=0,"",D{i}/B{i})').number_format = DEC
        ws.cell(i, 6, f'=IF(D{i}=0,"",C{i}/D{i})').number_format = DEC
        ws.cell(i, 7, f"=SUMIFS(CleanHighLocWave,{crit_range},A{i})").number_format = INT
        ws.cell(i, 8, f'=IF(B{i}=0,"",G{i}/B{i})').number_format = PCT
        ws.cell(i, 9, f"=SUMIFS(CleanUnmatched,{crit_range},A{i})").number_format = INT
    last = r + 1 + len(labels)
    body(ws, r + 2, last, 1, 9)
    body(ws, r + 2, last, 2, 9, OUT)
    return last + 2


months = pd.read_csv(analysis / "monthly.csv").month_start.tolist()
r = group_block(r, "B. Perbandingan bulanan", "Oktober berakhir 19 Okt 2023 (parsial); bandingkan rasio per wave.",
                months, "CleanMonth", "Bulan", is_date=True, date_fmt="mmm yyyy")

weeks = pd.read_csv(analysis / "weekly.csv").week_start.tolist()
r = group_block(r, "C. Tren mingguan", "Minggu ISO (Senin); beban lokasi meningkat dari 8,76 ke 14,18 lokasi/wave.",
                weeks, "CleanWeek", "Awal minggu", is_date=True, date_fmt="yyyy-mm-dd")

bands = pd.read_csv(analysis / "location_band.csv").location_band.tolist()
ws.cell(r, 1, "D. Distribusi band jumlah lokasi per wave").font = BOLD
header(ws, r + 1, 1, ["Band lokasi", "Wave", "Porsi wave", "Unit", "Porsi unit",
                      "Pasangan wave–lokasi", "Porsi kunjungan", "Intensitas"])
for k, b in enumerate(bands):
    i = r + 2 + k
    ws.cell(i, 1, b)
    ws.cell(i, 2, f"=SUMIFS(CleanFirstWave,CleanBand,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalWaves").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanQty,CleanBand,A{i})").number_format = INT
    ws.cell(i, 5, f"=D{i}/TotalUnits").number_format = PCT
    ws.cell(i, 6, f"=SUMIFS(CleanFirstWaveLoc,CleanBand,A{i})").number_format = INT
    ws.cell(i, 7, f"=F{i}/TotalPairs").number_format = PCT
    ws.cell(i, 8, f'=IF(F{i}=0,"",D{i}/F{i})').number_format = DEC
last = r + 1 + len(bands)
body(ws, r + 2, last, 1, 8)
body(ws, r + 2, last, 2, 8, OUT)
r = last + 2

ops = pd.read_csv(analysis / "operator.csv").operator_name.tolist()
r = group_block(r, "E. Beban per operator (berdasarkan baris pick)",
                "23 wave dikerjakan 2 operator; angka SQL per operator menggunakan COUNT DISTINCT wave_number.",
                ops, "CleanOp", "Operator")

ws.cell(r, 1, "F. Kelas ABC").font = BOLD
header(ws, r + 1, 1, ["Kelas ABC", "Unit", "Porsi unit", "Unit tanpa koordinat", "Porsi tanpa koordinat"])
for k, code in enumerate(["A", "B", "C"]):
    i = r + 2 + k
    ws.cell(i, 1, code)
    ws.cell(i, 2, f"=SUMIFS(CleanQty,CleanABC,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalUnits").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanUnmatched,CleanABC,A{i})").number_format = INT
    ws.cell(i, 5, f'=IF(B{i}=0,"",D{i}/B{i})').number_format = PCT
last = r + 4
body(ws, r + 2, last, 1, 5)
body(ws, r + 2, last, 2, 5, OUT)
r = last + 2

aisles = pd.read_csv(analysis / "aisle.csv").aisle_code.tolist()
ws.cell(r, 1, "G. Volume dan intensitas per lorong (aisle)").font = BOLD
header(ws, r + 1, 1, ["Lorong", "Unit", "Porsi unit", "Pasangan wave–lokasi", "Intensitas", "Unit tanpa koordinat"])
for k, a in enumerate(aisles):
    i = r + 2 + k
    ws.cell(i, 1, a)
    ws.cell(i, 2, f"=SUMIFS(CleanQty,CleanAisle,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalUnits").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanFirstWaveLoc,CleanAisle,A{i})").number_format = INT
    ws.cell(i, 5, f'=IF(D{i}=0,"",B{i}/D{i})').number_format = DEC
    ws.cell(i, 6, f"=SUMIFS(CleanUnmatched,CleanAisle,A{i})").number_format = INT
last = r + 1 + len(aisles)
body(ws, r + 2, last, 1, 6)
body(ws, r + 2, last, 2, 6, OUT)
r = last + 2

exc = pd.read_csv(analysis / "wave_exceptions.csv").head(15)
r0, r1 = table(ws, r, 1, "H. 15 gelombang prioritas penataan ulang (dari SQL wave_exceptions)", exc,
               "Diurutkan menurut lokasi unik terbanyak, jumlah lorong, dan unit.")
widths(ws, {"A": 34, "B": 13, "C": 14, "D": 20, "E": 20, "F": 14, "G": 16, "H": 16, "I": 19, "J": 15})

# --------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris pick bersih = SQL", int(kpi.total_units), "=COUNTA(CleanPickId)"),
    ("Baris fakta pick_event = SQL", int(kpi.total_units), "=COUNTA(FactPickId)"),
    ("Total unit di-pick", int(kpi.total_units), "=SUM(CleanQty)"),
    ("Total wave unik", int(kpi.total_waves), "=SUM(CleanFirstWave)"),
    ("Total pasangan wave–lokasi", int(kpi.wave_location_pairs), "=SUM(CleanFirstWaveLoc)"),
    ("Wave beban tinggi (>=18 lokasi)", int(kpi.high_loc_waves), "=SUM(CleanHighLocWave)"),
    ("Unit dari lokasi tanpa koordinat", int(kpi.unmatched_units), "=SUM(CleanUnmatched)"),
    ("Baris Size (US) > 20 (ditandai)", 1909, '=COUNTIF(CleanSize,">20")'),
    ("Operator aktif", int(kpi.operators), "=COUNTA(OperatorName)"),
    ("Produk aktif", int(kpi.products), "=COUNTA(ProductRef)"),
    ("Lokasi unik aktif", int(kpi.locations), "=COUNTA(LocationCode)"),
    ("Pasangan wave_operator", 1591, "=COUNTA(WaveOpLink)"),
    ("Jumlah pick per kelas ABC = total", int(kpi.total_units), "=SUM(AbcPicks)"),
    ("Jumlah pick per operator = total", int(kpi.total_units), "=SUM(OperatorPicks)"),
    ("Produk tanpa pick (yatim)", 0, "=COUNTIF(ProductPicks,0)"),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL ↔ spreadsheet"
ws["A3"].font = BOLD
header(ws, 4, 1, ["Kontrol", "Nilai SQL", "Hitung ulang di Sheets", "Selisih", "Status"])
for i, (label, expected, formula) in enumerate(checks, start=5):
    ws.cell(i, 1, label)
    ws.cell(i, 2, expected).number_format = INT
    ws.cell(i, 3, formula).number_format = INT
    ws.cell(i, 4, f"=C{i}-B{i}").number_format = INT
    ws.cell(i, 5, f'=IF(D{i}=0,"OK","CEK")')
last = 4 + len(checks)
body(ws, 5, last, 1, 5)
body(ws, 5, last, 3, 5, OUT)
r = last + 2

dictionary = [
    ("pick_id", "integer", "Nomor urut Picking_Wave.csv", "Pengenal unik baris pick (1 baris = 1 unit)", "0"),
    ("wave_number", "integer", "waveNumber", "Nomor gelombang picking", "0"),
    ("wave_date", "date", "Customer_Order.creationDate", "Tanggal pembuatan wave (1 tanggal per wave)", "0"),
    ("month_start / week_start", "date", "turunan", "Awal bulan dan awal minggu ISO (Senin)", "0"),
    ("reference", "text", "reference", "Kode SKU alas kaki (anonim)", "0"),
    ("abc_code", "char(1)", "Product.ABCCOD", "Kelas pergerakan produk: A, B, atau C", "0"),
    ("size_us", "numeric", "Size (US)", "Ukuran alas kaki; nilai >20 (1.909 baris) ditandai non-standar", "0"),
    ("location_code", "text", "locations (trimmed)", "Kode lokasi simpan tanpa spasi akhir", "0"),
    ("aisle_code", "text", "turunan", "Awalan kode lokasi sebelum tanda hubung pertama", "0"),
    ("location_mapped", "text", "Storage_Location.csv", "Mapped (1.075 lokasi) atau Unmapped (6 lokasi tanpa koordinat)", "0"),
    ("operator_name", "text", "operator", "Kode anonim operator picking (10 operator aktif)", "0"),
    ("wave_location_key", "text", "turunan", "wave_number|location_code untuk COUNT_DISTINCT di Looker", "0"),
    ("location_band", "text", "turunan dim_wave", "Kelompok jumlah lokasi unik wave (1, 2-5, 6-10, 11-17, 18-19, >=20)", "0"),
    ("quantity_to_pick", "smallint", "quantityToPick (units)", "Selalu 1 unit per baris pick", "0"),
    ("first_wave_flag", "0/1", "turunan", "1 pada baris pertama setiap wave (SUM = 1.568 wave)", "0"),
    ("first_wave_loc_flag", "0/1", "turunan", "1 pada baris pertama tiap pasangan wave–lokasi (SUM = 18.865)", "0"),
    ("unmatched_loc_flag", "0/1", "turunan", "1 bila lokasi tidak ada di Storage_Location.csv (SUM = 1.818)", "0"),
    ("high_loc_wave_first_flag", "0/1", "turunan", "1 pada baris pertama wave dengan >=18 lokasi unik (SUM = 386)", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber Mendeley", "Definisi", "Null"])
for i, vals in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 34, "B": 14, "C": 28, "D": 56, "E": 10})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "06 · Beban gelombang picking | Mendeley Picking (Sep–Okt 2023)"
ws["A1"].font = TITLE
readme = [
    ("Keputusan", "Gelombang mana perlu ditata ulang karena terlalu banyak lokasi?"),
    ("Kelas data", "Observasi (disamarkan oleh penerbit) · CC BY 4.0"),
    ("Sumber", "Mendeley Data pf2w725pw3 v1 · https://data.mendeley.com/datasets/pf2w725pw3/1"),
    ("Lingkup", "1 September – 19 Oktober 2023 (2 bulan terakhir dari 10 bulan penuh Jan–Okt 2023)"),
    ("Grain", "1 baris = 1 unit pick (pick_id) · 36.465 baris · 1.568 wave · 18.865 pasangan wave–lokasi"),
    ("Batas", "Tanpa cap waktu selesai pick, kecepatan pekerja, atau status gagal pesanan; bukan data Indonesia."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)
r = 5 + len(readme)
ws.cell(r, 1, "Navigasi").font = BOLD
tabs = [
    ("01_RAW_DATA", "Nilai asli Picking_Wave.csv (lingkup Sep–Okt 2023), ditandai warna", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar bersih + flag 0/1 (sumber Looker Studio)", len(mart)),
    ("03_CLEANING_LOG", "Log before → after per aturan pembersihan", len(clog)),
    ("04_1NF", "Kunci pick_id dan pemecahan Storage_Location.position", None),
    ("05_2NF", "Pemisahan wave, operator, dan jembatan M:N wave_operator", len(wo)),
    ("06_3NF", "Tabel referensi tanpa dependensi transitif", sum(model_counts.values())),
    ("07_FACT_PICK", "Tabel fakta pick_event dengan FK", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan KPI, tren, band lokasi, operator, ABC, lorong, pengecualian", None),
    ("09_QA_DICTIONARY", "Rekonsiliasi PostgreSQL ↔ Sheets dan kamus data", None),
]
header(ws, r + 1, 1, ["Tab", "Isi", "Baris data"])
for i, (t, d, nrows) in enumerate(tabs, start=r + 2):
    ws.cell(i, 1, t)
    ws.cell(i, 2, d).alignment = WRAP
    if nrows is not None:
        ws.cell(i, 3, nrows).number_format = INT
body(ws, r + 2, r + 1 + len(tabs), 1, 3)
widths(ws, {"A": 24, "B": 88, "C": 12})

for sheet in wb:
    sheet.sheet_view.showGridLines = False
for label, ref in names.items():
    wb.defined_names[label] = DefinedName(label, attr_text=ref)

out = root / "03-spreadsheet/Mendeley-Picking-2023.xlsx"
wb.save(out)
total_cells = sum(s.max_row * s.max_column for s in wb)
print(f"{out} tabs={len(wb.sheetnames)} named_ranges={len(names)} cells={total_cells:,} size_mb={out.stat().st_size/1e6:.2f}")
