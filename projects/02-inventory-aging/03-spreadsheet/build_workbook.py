"""Build the 10-tab Project 02 workbook (SIMULASI) from clean CSV and PostgreSQL exports.

Formulas use relative references and named ranges only (no $, no sheet!refs, no nested IF)."""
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
model = root / "06-analytics/model"
analysis = root / "06-analytics/analysis"

NAVY, TEAL, AMBER, GRID, PALE = "172F46", "096C69", "945307", "C9CED6", "F2F4F7"
HEAD = Font(name="Arial", size=10, bold=True, color="FFFFFF")
BODY = Font(name="Arial", size=10, color="222222")
BOLD = Font(name="Arial", size=10, bold=True, color=NAVY)
TITLE = Font(name="Arial", size=14, bold=True, color=NAVY)
NOTE = Font(name="Arial", size=9, italic=True, color="5B6573")
OUT = Font(name="Arial", size=10, color=TEAL)
WARN = Font(name="Arial", size=10, bold=True, color=AMBER)
FILL = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, PCT, DAY, IDR = "#,##0", "0.00%", "yyyy-mm-dd", '"Rp"#,##0'
YELLOW, ORANGE, BLUE, GREY, GREEN = (
    PatternFill("solid", fgColor=c) for c in ("FFF2CC", "F8CBAD", "BDD7EE", "E7E6E6", "C6EFCE")
)

wb = Workbook()
names = {}
iso = date.fromisoformat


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


def legend(ws, r, c, rows, sim_badge=True):
    if sim_badge:
        b = ws.cell(r, c, "SIMULASI (seed 202602)")
        b.font, b.fill, b.border = WARN, YELLOW, BOX
        b2 = ws.cell(r, c + 1, "Data simulasi FEFO deterministik; bukan data perusahaan nyata.")
        b2.font, b2.border = NOTE, BOX
        r += 2
    header(ws, r, c, ["Tanda", "Arti"])
    for i, (fill, sample, text) in enumerate(rows, start=r + 1):
        cell = ws.cell(i, c, sample)
        cell.fill, cell.font, cell.border = fill, BODY, BOX
        note = ws.cell(i, c + 1, text)
        note.font, note.border = BODY, BOX
    ws.column_dimensions[col(c)].width = 20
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


# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(root / "02-data/inventory_raw_sim.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:{col(raw.shape[1])}{nr}"
widths(ws_raw, {col(i + 1): w for i, w in enumerate(
    [13, 22, 10, 34, 22, 15, 22, 9, 22, 22, 7, 14, 28])})
mark(ws_raw, f"M2:M{nr}", 'M2="None"', YELLOW)
mark(ws_raw, f"F2:F{nr}", 'OR(F2="CHILLER-01",F2="kering_a")', ORANGE)
mark(ws_raw, f"D2:D{nr}", 'LEN(D2)<>LEN(TRIM(D2))', ORANGE)
mark(ws_raw, f"M2:M{nr}", 'ISNUMBER(SEARCH(",",M2))', BLUE)
legend(ws_raw, 1, 15, [
    (YELLOW, "None", "Kosong di sumber → NULL di 02_CLEAN_DATA"),
    (ORANGE, "CHILLER-01 / spasi", "Kode zona tidak standar atau spasi tepi → dibakukan"),
    (BLUE, "A, B", "Dua flag dalam satu sel → dipecah di 04_1NF"),
])
for label, letter in {
    "RawLotId": "A", "RawAsOf": "B", "RawSkuName": "D", "RawZone": "F",
    "RawReceived": "I", "RawExpires": "J", "RawFlags": "M",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
clean = pd.read_csv(root / "02-data/inventory_clean_sim.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "lot_id", "as_of", "is_latest_snapshot", "sku", "sku_name", "category",
    "storage_zone", "temp_range_c", "supplier", "uom", "received_on", "expires_on",
    "handling_flags", "qty", "unit_cost_idr", "stock_value_idr", "age_days",
    "days_to_expiry", "expiry_bucket", "expired_flag", "at_risk_flag",
    "active_lot_flag", "expired_value_idr", "at_risk_value_idr",
    "cold_chain_flag", "fefo_priority_flag",
]
ws.append(cols)
for i, r in enumerate(clean.itertuples(index=False), start=2):
    ws.append([
        r.lot_id,
        iso(r.as_of),
        f"=IF(B{i}=DATE(2026,6,30),1,0)",
        r.sku,
        r.sku_name,
        r.category,
        r.storage_zone,
        f"=VLOOKUP(G{i},ZoneLookup,2,FALSE)",
        r.supplier,
        r.uom,
        iso(r.received_on),
        iso(r.expires_on),
        r.handling_flags or None,
        int(r.qty),
        int(r.unit_cost_idr),
        f"=N{i}*O{i}",
        f"=B{i}-K{i}",
        f"=L{i}-B{i}",
        f"=VLOOKUP(R{i},BucketLookup,2,TRUE)",
        f"=IF(R{i}<0,1,0)",
        f"=IF(AND(R{i}>=0,R{i}<=30),1,0)",
        f"=IF(N{i}>0,1,0)",
        f"=T{i}*P{i}",
        f"=U{i}*P{i}",
        f'=IF(ISNUMBER(SEARCH("Rantai Dingin",M{i})),1,0)',
        f'=IF(ISNUMBER(SEARCH("Prioritas FEFO",M{i})),1,0)',
    ])
n = len(clean) + 1
header(ws, 1, 1, cols)
for letter in "BKL":
    cidx = ord(letter) - 64
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=cidx, max_col=cidx):
        cell.number_format = DAY
for letter in "OPWX":
    cidx = ord(letter) - 64
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=cidx, max_col=cidx):
        cell.number_format = IDR
ws.auto_filter.ref = f"A1:Z{n}"
mark(ws, f"M2:M{n}", 'M2=""', GREY)
bad_zone_keys = set(zip(
    raw.loc[raw["Storage Zone"].isin(["CHILLER-01", "kering_a"]), "Lot ID"],
    raw.loc[raw["Storage Zone"].isin(["CHILLER-01", "kering_a"]), "As Of"].str[:10],
))
for i, r in enumerate(clean.itertuples(index=False), start=2):
    if (r.lot_id, r.as_of) in bad_zone_keys:
        ws.cell(i, 7).fill = GREEN
legend(ws, 1, 28, [
    (GREY, "", "NULL (sumber berisi None); tidak diisi"),
    (GREEN, "Zona ...", "Diseragamkan dari kode zona tidak standar"),
])
widths(ws, {col(i + 1): w for i, w in enumerate([
    13, 12, 10, 10, 32, 22, 15, 11, 22, 8, 12, 12, 28,
    7, 13, 15, 9, 11, 22, 9, 9, 9, 15, 15, 10, 10,
])})
for label, letter in {
    "CleanLotId": "A", "CleanAsOf": "B", "CleanLatest": "C", "CleanSku": "D",
    "CleanCategory": "F", "CleanZone": "G", "CleanSupplier": "I",
    "CleanQty": "N", "CleanCost": "O", "CleanStockVal": "P", "CleanAge": "Q",
    "CleanDaysExp": "R", "CleanBucket": "S", "CleanExpired": "T",
    "CleanAtRisk": "U", "CleanActive": "V", "CleanExpiredVal": "W",
    "CleanAtRiskVal": "X", "CleanColdChain": "Y", "CleanFefo": "Z",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after · SIMULASI (seed 202602)"
ws["A1"].font = TITLE


def first_key(mask):
    row = raw.loc[mask].iloc[0]
    return f"{row['Lot ID']} @ {row['As Of'][:10]}"


m_none = raw["Handling Flags"] == "None"
m_c1 = raw["Storage Zone"] == "CHILLER-01"
m_ka = raw["Storage Zone"] == "kering_a"
m_ws = raw["SKU Name"].str.strip() != raw["SKU Name"]
changes = [
    ("C1", "Handling Flags", "None", "NULL", first_key(m_none),
     '=COUNTIF(RawFlags,"None")', int(m_none.sum())),
    ("C2", "Storage Zone", "CHILLER-01", "Zona Chiller", first_key(m_c1),
     '=COUNTIF(RawZone,"CHILLER-01")', int(m_c1.sum())),
    ("C2", "Storage Zone", "kering_a", "Zona Kering A", first_key(m_ka),
     '=COUNTIF(RawZone,"kering_a")', int(m_ka.sum())),
    ("C3", "As Of", raw["As Of"].iloc[0], raw["As Of"].iloc[0][:10], first_key(raw.index == 0),
     '=COUNTIF(RawAsOf,"*T*")', len(raw)),
    ("C3", "Received On", raw["Received On"].iloc[0], raw["Received On"].iloc[0][:10], first_key(raw.index == 0),
     '=COUNTIF(RawReceived,"*T*")', len(raw)),
    ("C3", "Expires On", raw["Expires On"].iloc[0], raw["Expires On"].iloc[0][:10], first_key(raw.index == 0),
     '=COUNTIF(RawExpires,"*T*")', len(raw)),
    ("C4", "SKU Name", raw.loc[m_ws, "SKU Name"].iloc[0] + " (spasi)", raw.loc[m_ws, "SKU Name"].iloc[0].strip(),
     first_key(m_ws), '=COUNTIF(RawSkuName,"* ")', int(m_ws.sum())),
    ("C5", "Nama kolom", "Lot ID / Unit Cost IDR", "lot_id / unit_cost_idr", None, None, 13),
]
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh Lot @ Tanggal",
                  "Baris (hitung di RAW)", "Baris (log)", "Status"])
for i, (rule, column, before, after, example, formula, rows) in enumerate(changes, start=4):
    for j, v in enumerate([rule, column, before, after, example], start=1):
        ws.cell(i, j, v)
    ws.cell(i, 3).fill = YELLOW if before == "None" else ORANGE if rule in ("C2", "C4") else PatternFill()
    ws.cell(i, 4).fill = GREY if after == "NULL" else GREEN if rule in ("C2", "C4") else PatternFill()
    ws.cell(i, 6, formula).number_format = INT
    ws.cell(i, 7, rows).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(changes)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Baris dihapus: 0 · baris ditambah: 0 · imputasi: 0 · Kelas data: SIMULASI (seed 202602)").font = NOTE
widths(ws, {"A": 8, "B": 18, "C": 36, "D": 32, "E": 24, "F": 22, "G": 12, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · satu sel satu nilai · SIMULASI (seed 202602)"
ws["A1"].font = TITLE
flag_names = load("handling_flag").set_index("flag_id").flag_name
links = load("lot_handling_flag")
links["flag_name"] = links.flag_id.map(flag_names)

lot_flags_clean = clean.drop_duplicates("lot_id").set_index("lot_id")["handling_flags"]
multi = lot_flags_clean[lot_flags_clean.str.contains(",")].head(3).index.tolist()
single = lot_flags_clean[(lot_flags_clean != "") & ~lot_flags_clean.str.contains(",")].head(1).index.tolist()
empty = lot_flags_clean[lot_flags_clean == ""].head(1).index.tolist()
sample = lot_flags_clean.loc[multi + single + empty]

ws["A3"] = "Before (nilai ganda di satu sel)"
ws["A3"].font = BOLD
header(ws, 4, 1, ["lot_id", "handling_flags"])
for i, (lid, f) in enumerate(sample.items(), start=5):
    ws.cell(i, 1, lid)
    ws.cell(i, 2, f or None).fill = BLUE if "," in f else GREY if not f else PatternFill()
body(ws, 5, 4 + len(sample), 1, 2)

ws["D3"] = "After (atomik 1NF)"
ws["D3"].font = BOLD
header(ws, 4, 4, ["lot_id", "handling_flag"])
i = 5
for lid, f in sample.items():
    for part in (f.split(", ") if f else []):
        ws.cell(i, 4, lid)
        ws.cell(i, 5, part)
        i += 1
body(ws, 5, i - 1, 4, 5)
ws.cell(i + 1, 1, "Kunci 1NF tabel flag: (lot_id, handling_flag). Lot tanpa flag tidak membentuk baris flag.").font = NOTE

ws["H3"] = f"Semua pasangan lot–flag ({len(links)} baris)"
ws["H3"].font = BOLD
header(ws, 4, 8, ["lot_id", "handling_flag"])
for i, (lid, fn) in enumerate(zip(links.lot_id, links.flag_name), start=5):
    ws.cell(i, 8, lid)
    ws.cell(i, 9, fn)
body(ws, 5, 4 + len(links), 8, 9)
name("FlagPairName", ws, f"I5:I{4 + len(links)}")
widths(ws, {"A": 14, "B": 32, "C": 3, "D": 14, "E": 20, "F": 3, "G": 3, "H": 14, "I": 20})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · atribut bergantung penuh pada kunci · SIMULASI (seed 202602)"
ws["A1"].font = TITLE
header(ws, 3, 1, ["Determinan", "Atribut", "Jenis dependensi", "Tabel 2NF"])
deps2 = [
    ("lot_id", "sku, supplier, received_on, expires_on, unit_cost_idr",
     "Parsial terhadap kunci gabungan (lot_id, as_of)", "lot"),
    ("(lot_id, as_of)", "qty",
     "Penuh terhadap seluruh kunci gabungan", "lot_balance"),
    ("flag_id", "flag_name",
     "Parsial terhadap kunci gabungan (lot_id, flag_id)", "handling_flag"),
    ("(lot_id, flag_id)", "-",
     "Kunci penuh, tanpa atribut non-kunci", "lot_handling_flag"),
]
for i, values in enumerate(deps2, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps2), 1, 4)

header(ws, 10, 1, ["Tabel 2NF", "Kunci utama", "Baris"])
for i, (t, k, f) in enumerate([
    ("lot", "lot_id", "=COUNTA(LotIdList)"),
    ("lot_balance", "(lot_id, as_of)", "=COUNTA(CleanLotId)"),
    ("handling_flag", "flag_id", "=COUNTA(FlagNameList)"),
    ("lot_handling_flag", "(lot_id, flag_id)", "=COUNTA(FlagLinkId)"),
], start=11):
    ws.cell(i, 1, t)
    ws.cell(i, 2, k)
    ws.cell(i, 3, f).number_format = INT
body(ws, 11, 14, 1, 3)
body(ws, 11, 14, 3, 3, OUT)

hf_frame = load("handling_flag")
r0, r1 = table(ws, 16, 1, "handling_flag", hf_frame, "PK flag_id")
name("FlagNameList", ws, f"B{r0}:B{r1}")

ws["F3"] = "lot_handling_flag"
ws["F3"].font = BOLD
ws["F4"] = "PK (lot_id, flag_id) · FK ke lot dan handling_flag"
ws["F4"].font = NOTE
header(ws, 5, 6, ["lot_id", "flag_id"])
for i, (lid, fid) in enumerate(zip(links.lot_id, links.flag_id), start=6):
    ws.cell(i, 6, lid)
    ws.cell(i, 7, int(fid))
body(ws, 6, 5 + len(links), 6, 7)
name("FlagLinkId", ws, f"G6:G{5 + len(links)}")
widths(ws, {"A": 22, "B": 42, "C": 38, "D": 18, "E": 3, "F": 14, "G": 10})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · tanpa dependensi transitif · SIMULASI (seed 202602)"
ws["A1"].font = TITLE
deps3 = [
    ("sku → sku_name, category_id, zone_id, uom", "40 SKU; tiap SKU tepat 1 kategori & 1 zona", "sku"),
    ("category_id → category_name", "4 kategori produk simulasi", "category"),
    ("zone_id → zone_name, temp_range_c", "3 zona gudang dengan rentang suhu", "storage_zone"),
    ("supplier_id → supplier_name, lead_time_days", "5 pemasok simulasi dengan lead time", "supplier"),
    ("lot_id → sku_code, supplier_id, tanggal, biaya", "160 lot (4 lot/SKU), atribut tetap lintas tanggal", "lot"),
    ("sku ↛ supplier", "Satu SKU dapat dipasok oleh beberapa pemasok", "tidak dibuat relasi"),
]
header(ws, 3, 1, ["Dependensi transitif", "Bukti dari data simulasi", "Tabel 3NF"])
for i, values in enumerate(deps3, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)

# BucketLookup table for non-nested VLOOKUP in 02_CLEAN_DATA
bucket_df = pd.DataFrame([
    (-9999, "<0 hari (Kedaluwarsa)"),
    (0,     "0-30 hari (Berisiko)"),
    (31,    "31-60 hari (Pantau)"),
    (61,    ">60 hari (Aman)"),
], columns=["min_days", "bucket_label"])
br0, br1 = table(ws, 12, 1, "dim_expiry_bucket (lookup)", bucket_df, "Batas bawah days_to_expiry untuk VLOOKUP(...,TRUE)")
name("BucketLookup", ws, f"A{br0}:B{br1}")
widths(ws, {"A": 36, "B": 40, "C": 18, "D": 3})

blocks = [
    ("category", "PK category_id", ["category_id", "category_name"], "CleanCategory", 2, "CategoryName"),
    ("storage_zone", "PK zone_id", ["zone_id", "zone_name", "temp_range_c"], "CleanZone", 2, "ZoneName"),
    ("supplier", "PK supplier_id", ["supplier_id", "supplier_name", "lead_time_days"], "CleanSupplier", 2, "SupplierName"),
    ("sku", "PK sku_code · FK category_id, zone_id",
     ["sku_code", "sku_name", "category_id", "zone_id", "uom"], "CleanSku", 1, "SkuCodeList"),
    ("lot", "PK lot_id · FK sku_code, supplier_id",
     ["lot_id", "sku_code", "supplier_id", "received_on", "expires_on", "unit_cost_idr"], "CleanLotId", 1, "LotIdList"),
]
c = 5
model_counts = {}
for t, note, fields, clean_range, key_offset, range_name in blocks:
    frame = load(t)[fields].copy()
    r0, r1 = table(ws, 3, c, t, frame, note)
    hc = c + len(fields)
    header(ws, r0 - 1, hc, ["snapshot_rows"])
    key = col(c + key_offset - 1)
    for r in range(r0, r1 + 1):
        ws.cell(r, hc, f"=COUNTIF({clean_range},{key}{r})").number_format = INT
    body(ws, r0, r1, hc, hc, OUT)
    name(f"{t.title().replace('_', '')}Rows", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
    if range_name:
        name(range_name, ws, f"{col(c + key_offset - 1)}{r0}:{col(c + key_offset - 1)}{r1}")
    if t == "storage_zone":
        name("ZoneLookup", ws, f"{col(c + 1)}{r0}:{col(c + 2)}{r1}")
    model_counts[t] = len(frame)
    for j, f in enumerate(fields + ["snapshot_rows"]):
        long_col = f.endswith("_name")
        ws.column_dimensions[col(c + j)].width = 30 if long_col else 13
    c += len(fields) + 2
    ws.column_dimensions[col(c - 1)].width = 3

# -------------------------------------------------------- 07_FACT_LOT_BALANCE
ws = wb.create_sheet("07_FACT_LOT_BALANCE")
fact = load("lot_balance")
ws.append(list(fact.columns))
for values in fact.itertuples(index=False):
    ws.append([values[0], iso(values[1]), int(values[2])])
header(ws, 1, 1, list(fact.columns))
for (b,) in ws.iter_rows(min_row=2, max_row=len(fact) + 1, min_col=2, max_col=2):
    b.number_format = DAY
for (q,) in ws.iter_rows(min_row=2, max_row=len(fact) + 1, min_col=3, max_col=3):
    q.number_format = INT
ws.auto_filter.ref = f"A1:C{len(fact) + 1}"
legend(ws, 1, 5, [(GREY, "qty = 0", "Lot habis; dipertahankan di ledger untuk uji saldo nol")])
widths(ws, {"A": 14, "B": 13, "C": 10})
name("FactBalanceLot", ws, f"A2:A{len(fact) + 1}")
name("FactBalanceQty", ws, f"C2:C{len(fact) + 1}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis aging stok FEFO · SIMULASI (seed 202602) · Potret 2026-06-30"
ws["A1"].font = TITLE
ws["A2"] = "Saldo bersifat semi-aditif: KPI dan perbandingan disaring ke potret terbaru (is_latest_snapshot = 1), tidak pernah dijumlah lintas tanggal."
ws["A2"].font = NOTE

# A. KPI block (latest snapshot = 2026-06-30)
r = 4
ws.cell(r, 1, "A. Angka utama (potret 2026-06-30 · SIMULASI)").font = BOLD
header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total lot pada potret", '=COUNTIFS(CleanLatest,1)', INT, "Jumlah lot pada as_of = 2026-06-30"),
    ("Lot aktif (qty > 0)", '=SUMIFS(CleanActive,CleanLatest,1)', INT, "Lot dengan saldo positif"),
    ("Lot saldo nol (qty = 0)", f"=B{r+2}-B{r+3}", INT, "Lot habis pada tanggal potret"),
    ("Total unit stok", '=SUMIFS(CleanQty,CleanLatest,1)', INT, "Jumlah unit pada 2026-06-30"),
    ("Total nilai stok", '=SUMIFS(CleanStockVal,CleanLatest,1)', IDR, "Σ(qty × unit_cost_idr) pada 2026-06-30"),
    ("Nilai berisiko (0-30 hari)", '=SUMIFS(CleanAtRiskVal,CleanLatest,1)', IDR, "Σ(qty × cost) saat 0 ≤ days_to_expiry ≤ 30"),
    ("Porsi nilai berisiko", f"=B{r+7}/B{r+6}", PCT, "Nilai berisiko / total nilai stok"),
    ("Nilai kedaluwarsa (<0 hari)", '=SUMIFS(CleanExpiredVal,CleanLatest,1)', IDR, "Dipisahkan dari berisiko (days_to_expiry < 0)"),
    ("Porsi nilai kedaluwarsa", f"=B{r+9}/B{r+6}", PCT, "Nilai kedaluwarsa / total nilai stok"),
    ("Lot aktif berisiko (0-30 hari)", '=COUNTIFS(CleanLatest,1,CleanAtRisk,1,CleanActive,1)', INT, "Lot aktif prioritas FEFO"),
    ("Lot aktif kedaluwarsa (<0 hari)", '=COUNTIFS(CleanLatest,1,CleanExpired,1,CleanActive,1)', INT, "Lot aktif perlu karantina/penghapusan"),
]
for i, (label, f, fmt, d) in enumerate(kpi_rows, start=r + 2):
    ws.cell(i, 1, label)
    ws.cell(i, 2, f).number_format = fmt
    ws.cell(i, 3, d)
body(ws, r + 2, r + 1 + len(kpi_rows), 1, 3)
body(ws, r + 2, r + 1 + len(kpi_rows), 2, 2, OUT)
name("LatestStockVal", ws, f"B{r+6}")
name("LatestAtRiskVal", ws, f"B{r+7}")
name("LatestExpiredVal", ws, f"B{r+9}")
r = r + 2 + len(kpi_rows) + 2

# B. Weekly snapshot trend (12 snapshots, never summed across dates)
trend = pd.read_csv(analysis / "weekly_trend.csv")
ws.cell(r, 1, "B. Tren 12 potret mingguan (saldo per tanggal, tidak dijumlah lintas tanggal)").font = BOLD
header(ws, r + 2, 1, [
    "Tanggal potret", "Lot aktif", "Total unit", "Nilai stok",
    "Nilai berisiko (0-30h)", "Porsi berisiko", "Nilai kedaluwarsa (<0h)", "Porsi kedaluwarsa",
])
for i, d_str in enumerate(trend.as_of, start=r + 3):
    ws.cell(i, 1, iso(d_str)).number_format = DAY
    ws.cell(i, 2, f"=SUMIFS(CleanActive,CleanAsOf,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanQty,CleanAsOf,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanStockVal,CleanAsOf,A{i})").number_format = IDR
    ws.cell(i, 5, f"=SUMIFS(CleanAtRiskVal,CleanAsOf,A{i})").number_format = IDR
    ws.cell(i, 6, f"=IF(D{i}=0,0,E{i}/D{i})").number_format = PCT
    ws.cell(i, 7, f"=SUMIFS(CleanExpiredVal,CleanAsOf,A{i})").number_format = IDR
    ws.cell(i, 8, f"=IF(D{i}=0,0,G{i}/D{i})").number_format = PCT
last_t = r + 2 + len(trend)
body(ws, r + 3, last_t, 1, 8)
body(ws, r + 3, last_t, 2, 8, OUT)
r = last_t + 2


def grouped_latest(r_start, title, labels, crit_range, label_header):
    ws.cell(r_start, 1, title).font = BOLD
    header(ws, r_start + 2, 1, [
        label_header, "Lot aktif", "Nilai stok", "Nilai berisiko (0-30h)",
        "Porsi berisiko", "Porsi dari total berisiko", "Nilai kedaluwarsa (<0h)", "Porsi kedaluwarsa",
    ])
    for i, lbl in enumerate(labels, start=r_start + 3):
        ws.cell(i, 1, lbl)
        ws.cell(i, 2, f"=SUMIFS(CleanActive,CleanLatest,1,{crit_range},A{i})").number_format = INT
        ws.cell(i, 3, f"=SUMIFS(CleanStockVal,CleanLatest,1,{crit_range},A{i})").number_format = IDR
        ws.cell(i, 4, f"=SUMIFS(CleanAtRiskVal,CleanLatest,1,{crit_range},A{i})").number_format = IDR
        ws.cell(i, 5, f"=IF(C{i}=0,0,D{i}/C{i})").number_format = PCT
        ws.cell(i, 6, f"=IF(LatestAtRiskVal=0,0,D{i}/LatestAtRiskVal)").number_format = PCT
        ws.cell(i, 7, f"=SUMIFS(CleanExpiredVal,CleanLatest,1,{crit_range},A{i})").number_format = IDR
        ws.cell(i, 8, f"=IF(C{i}=0,0,G{i}/C{i})").number_format = PCT
    end_r = r_start + 2 + len(labels)
    body(ws, r_start + 3, end_r, 1, 8)
    body(ws, r_start + 3, end_r, 2, 8, OUT)
    return end_r + 2


zones = pd.read_csv(analysis / "by_zone_latest.csv").storage_zone.tolist()
r = grouped_latest(r, "C. Perbandingan per zona gudang (2026-06-30)", zones, "CleanZone", "Zona gudang")

cats = pd.read_csv(analysis / "by_category_latest.csv").category.tolist()
r = grouped_latest(r, "D. Perbandingan per kategori produk (2026-06-30)", cats, "CleanCategory", "Kategori")

sups = pd.read_csv(analysis / "by_supplier_latest.csv").supplier.tolist()
r = grouped_latest(r, "E. Perbandingan per pemasok simulasi (2026-06-30)", sups, "CleanSupplier", "Pemasok")

# F. Bucket distribution
buckets = pd.read_csv(analysis / "by_bucket_latest.csv").expiry_bucket.tolist()
ws.cell(r, 1, "F. Distribusi kelompok sisa umur simpan (2026-06-30)").font = BOLD
header(ws, r + 2, 1, ["Kelompok kedaluwarsa", "Total lot", "Lot aktif", "Total unit", "Nilai stok", "Porsi nilai"])
for i, b_lbl in enumerate(buckets, start=r + 3):
    ws.cell(i, 1, b_lbl)
    ws.cell(i, 2, f"=COUNTIFS(CleanLatest,1,CleanBucket,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanActive,CleanLatest,1,CleanBucket,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanQty,CleanLatest,1,CleanBucket,A{i})").number_format = INT
    ws.cell(i, 5, f"=SUMIFS(CleanStockVal,CleanLatest,1,CleanBucket,A{i})").number_format = IDR
    ws.cell(i, 6, f"=E{i}/LatestStockVal").number_format = PCT
end_b = r + 2 + len(buckets)
body(ws, r + 3, end_b, 1, 6)
body(ws, r + 3, end_b, 2, 6, OUT)
r = end_b + 2

# G. Sensitivity: with vs without Zona Chiller
ws.cell(r, 1, "G. Uji sensitivitas: semua zona vs tanpa Zona Chiller (2026-06-30)").font = BOLD
header(ws, r + 2, 1, ["Cakupan", "Nilai stok", "Nilai berisiko", "Porsi berisiko", "Nilai kedaluwarsa", "Porsi kedaluwarsa"])
ws.cell(r + 3, 1, "Semua zona")
ws.cell(r + 3, 2, "=LatestStockVal").number_format = IDR
ws.cell(r + 3, 3, "=LatestAtRiskVal").number_format = IDR
ws.cell(r + 3, 4, f"=C{r+3}/B{r+3}").number_format = PCT
ws.cell(r + 3, 5, "=LatestExpiredVal").number_format = IDR
ws.cell(r + 3, 6, f"=E{r+3}/B{r+3}").number_format = PCT

ws.cell(r + 4, 1, "Tanpa Zona Chiller")
ws.cell(r + 4, 2, '=SUMIFS(CleanStockVal,CleanLatest,1,CleanZone,"<>Zona Chiller")').number_format = IDR
ws.cell(r + 4, 3, '=SUMIFS(CleanAtRiskVal,CleanLatest,1,CleanZone,"<>Zona Chiller")').number_format = IDR
ws.cell(r + 4, 4, f"=C{r+4}/B{r+4}").number_format = PCT
ws.cell(r + 4, 5, '=SUMIFS(CleanExpiredVal,CleanLatest,1,CleanZone,"<>Zona Chiller")').number_format = IDR
ws.cell(r + 4, 6, f"=E{r+4}/B{r+4}").number_format = PCT
body(ws, r + 3, r + 4, 1, 6)
body(ws, r + 3, r + 4, 2, 6, OUT)
r += 6

# H. Priority exception queue (top active at-risk 0-30d lots on latest snapshot)
top_risk = pd.read_csv(analysis / "top10_at_risk_concentration.csv")
ws.cell(r, 1, "H. Antrean prioritas FEFO: seluruh lot aktif berisiko 0-30 hari (2026-06-30)").font = BOLD
header(ws, r + 2, 1, [
    "Lot ID", "SKU", "Kategori", "Zona", "Sisa hari", "Unit", "Nilai berisiko", "Kumulatif berisiko",
])
for k, row_t in enumerate(top_risk.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row_t.lot_id)
    ws.cell(i, 2, row_t.sku)
    ws.cell(i, 3, row_t.category)
    ws.cell(i, 4, row_t.storage_zone)
    ws.cell(i, 5, f"=SUMIFS(CleanDaysExp,CleanLatest,1,CleanLotId,A{i})").number_format = INT
    ws.cell(i, 6, f"=SUMIFS(CleanQty,CleanLatest,1,CleanLotId,A{i})").number_format = INT
    ws.cell(i, 7, f"=SUMIFS(CleanAtRiskVal,CleanLatest,1,CleanLotId,A{i})").number_format = IDR
    ws.cell(i, 8, f"=G{i}/LatestAtRiskVal" if k == 0 else f"=H{i-1}+G{i}/LatestAtRiskVal").number_format = PCT
end_e = r + 2 + len(top_risk)
body(ws, r + 3, end_e, 1, 8)
body(ws, r + 3, end_e, 5, 8, OUT)
widths(ws, {"A": 30, "B": 14, "C": 18, "D": 18, "E": 16, "F": 18, "G": 18, "H": 16})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data · SIMULASI (seed 202602)"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi_latest.csv").iloc[0]
checks = [
    ("Total baris saldo bersih = SQL", len(clean), "=COUNTA(CleanLotId)", INT),
    ("Total baris fakta lot_balance = SQL", len(fact), "=COUNTA(FactBalanceLot)", INT),
    ("Jumlah SKU unik = 40", 40, "=COUNTA(SkuCodeList)", INT),
    ("Jumlah lot unik = 160", 160, "=COUNTA(LotIdList)", INT),
    ("Lot pada potret terbaru (2026-06-30)", int(kpi.total_lots), "=COUNTIFS(CleanLatest,1)", INT),
    ("Lot aktif (qty > 0) pada 2026-06-30", int(kpi.active_lots), "=SUMIFS(CleanActive,CleanLatest,1)", INT),
    ("Lot saldo nol (qty = 0) pada 2026-06-30", int(kpi.zero_qty_lots), "=COUNTIFS(CleanLatest,1,CleanQty,0)", INT),
    ("Total unit pada 2026-06-30", int(kpi.total_units), "=SUMIFS(CleanQty,CleanLatest,1)", INT),
    ("Total nilai stok pada 2026-06-30 (Rp)", int(kpi.total_stock_value_idr), "=SUMIFS(CleanStockVal,CleanLatest,1)", IDR),
    ("Nilai berisiko 0-30 hari pada 2026-06-30 (Rp)", int(kpi.at_risk_value_idr), "=SUMIFS(CleanAtRiskVal,CleanLatest,1)", IDR),
    ("Nilai kedaluwarsa <0 hari pada 2026-06-30 (Rp)", int(kpi.expired_value_idr), "=SUMIFS(CleanExpiredVal,CleanLatest,1)", IDR),
    ("Lot aktif berisiko (0-30 hari)", int(kpi.at_risk_active_lots), "=COUNTIFS(CleanLatest,1,CleanAtRisk,1,CleanActive,1)", INT),
    ("Lot aktif kedaluwarsa (<0 hari)", int(kpi.expired_active_lots), "=COUNTIFS(CleanLatest,1,CleanExpired,1,CleanActive,1)", INT),
    ("Uji batas -1 hari ada pada 2026-06-30 (≥1)", 2, "=COUNTIFS(CleanLatest,1,CleanDaysExp,-1,CleanActive,1)", INT),
    ("Uji batas 0 hari ada pada 2026-06-30", 1, "=COUNTIFS(CleanLatest,1,CleanDaysExp,0,CleanActive,1)", INT),
    ("Uji batas 30 hari aktif pada 2026-06-30", 2, "=COUNTIFS(CleanLatest,1,CleanDaysExp,30,CleanActive,1)", INT),
    ("Uji batas 31 hari aktif pada 2026-06-30", 2, "=COUNTIFS(CleanLatest,1,CleanDaysExp,31,CleanActive,1)", INT),
    ("Umur stok negatif (harus 0)", 0, '=COUNTIF(CleanAge,"<0")', INT),
    ("Baris lot_handling_flag = SQL", len(links), "=COUNTA(FlagLinkId)", INT),
    ("SKU tanpa baris saldo (yatim, harus 0)", 0, "=COUNTIF(SkuRows,0)", INT),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL (schema p02) ↔ spreadsheet"
ws["A3"].font = BOLD
header(ws, 4, 1, ["Kontrol", "Nilai SQL", "Hitung ulang di Sheets", "Selisih", "Status"])
for i, (label, expected, formula, fmt) in enumerate(checks, start=5):
    ws.cell(i, 1, label)
    ws.cell(i, 2, expected).number_format = fmt
    ws.cell(i, 3, formula).number_format = fmt
    ws.cell(i, 4, f"=C{i}-B{i}").number_format = INT
    ws.cell(i, 5, f'=IF(D{i}=0,"OK","CEK")')
last = 4 + len(checks)
body(ws, 5, last, 1, 5)
body(ws, 5, last, 3, 5, OUT)
r = last + 2

dictionary = [
    ("lot_id", "text", "Simulasi (PK bagian 1)", "Pengenal lot unik (LOT-001-A s.d. LOT-040-D)", "0"),
    ("as_of", "date", "Simulasi (PK bagian 2)", "Tanggal potret saldo mingguan (12 tanggal, 2026-04-14 s.d. 2026-06-30)", "0"),
    ("is_latest_snapshot", "0/1", "turunan", "1 jika as_of = 2026-06-30; dipakai agar saldo tidak dijumlah lintas tanggal", "0"),
    ("sku / sku_name", "text", "Simulasi", "Kode dan nama 40 SKU simulasi", "0"),
    ("category", "text", "Simulasi", "4 kategori produk simulasi", "0"),
    ("storage_zone / temp_range_c", "text", "Simulasi + referensi", "3 zona gudang (Zona Chiller, Zona Kering A/B) dan rentang suhunya", "0"),
    ("supplier", "text", "Simulasi", "5 pemasok simulasi", "0"),
    ("uom", "text", "Simulasi", "Satuan unit (karton, dus, pak)", "0"),
    ("received_on / expires_on", "date", "Simulasi", "Tanggal terima (0-180h lalu) dan kedaluwarsa (masa simpan 60-365h)", "0"),
    ("handling_flags", "text", "Simulasi", "Flag penanganan (dipisah ke 04_1NF); NULL jika kosong", "671"),
    ("qty", "integer", "Simulasi", "Saldo unit lot pada tanggal as_of (0-100 unit)", "0"),
    ("unit_cost_idr", "integer", "Simulasi", "Biaya per unit (Rp1.000-Rp50.000)", "0"),
    ("stock_value_idr", "bigint", "turunan", "qty × unit_cost_idr (Rp)", "0"),
    ("age_days", "smallint", "turunan", "as_of − received_on (hari kalender)", "0"),
    ("days_to_expiry", "smallint", "turunan", "expires_on − as_of (negatif jika sudah kedaluwarsa)", "0"),
    ("expiry_bucket", "text", "turunan", "<0 hari (Kedaluwarsa), 0-30 hari (Berisiko), 31-60 hari (Pantau), >60 hari (Aman)", "0"),
    ("expired_flag / at_risk_flag", "0/1", "turunan", "Saling lepas: expired (<0h) dipisahkan dari at_risk (0-30h)", "0"),
    ("active_lot_flag", "0/1", "turunan", "1 jika qty > 0; 0 jika saldo nol", "0"),
    ("expired_value_idr / at_risk_value_idr", "bigint", "turunan", "Nilai stok (Rp) untuk masing-masing status kedaluwarsa dan berisiko", "0"),
    ("cold_chain_flag / fefo_priority_flag", "0/1", "turunan", "Flag 0/1 dari hasil pemecahan handling_flags", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA (SIMULASI)").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Asal", "Definisi", "Null"])
for i, values in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 38, "B": 16, "C": 22, "D": 56, "E": 10})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "02 · Lot mendekati kedaluwarsa (FEFO) · SIMULASI (seed 202602)"
ws["A1"].font = TITLE
readme = [
    ("Kelas data", "SIMULASI deterministik (Python seed 202602). BUKAN data perusahaan atau rumah sakit nyata."),
    ("Keputusan", "Lot mana harus diprioritaskan keluar (FEFO) pada tanggal potret untuk menekan risiko penghapusan stok?"),
    ("Alasan simulasi", "Pembanding publik RSUD Surabaya (D02-01) tidak memiliki lisensi jelas, nomor lot, harga, maupun saldo stok."),
    ("Cakupan simulasi", "40 SKU · 4 lot/SKU (160 lot) · 12 potret mingguan (2026-04-14 s.d. 2026-06-30) · 1.409 baris saldo."),
    ("Grain", "1 baris = 1 lot pada 1 tanggal potret (lot_id, as_of). Saldo TIDAK boleh dijumlah lintas tanggal."),
    ("Definisi KPI utama", "Nilai berisiko = Σ(qty × cost) untuk 0–30 hari tersisa; kedaluwarsa (<0 hari) dipisahkan."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
ws.cell(4, 2).fill = YELLOW
ws.cell(4, 2).font = WARN
body(ws, 4, 3 + len(readme), 1, 2)
ws.cell(4, 2).font = WARN

r = 5 + len(readme)
ws.cell(r, 1, "Navigasi 10 tab").font = BOLD
tabs = [
    ("01_RAW_DATA", "Ekspor mentah WMS simulasi dengan penanda warna anomali", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar bersih + kolom rumus/flag (sumber Looker Studio)", len(clean)),
    ("03_CLEANING_LOG", "Catatan before → after per aturan pembersihan", None),
    ("04_1NF", "Pemecahan handling_flags multi-nilai menjadi pasangan atomik", len(links)),
    ("05_2NF", "Penghapusan dependensi parsial dari kunci gabungan (lot_id, as_of)", None),
    ("06_3NF", "Tabel referensi 3NF tanpa dependensi transitif + lookup bucket", sum(model_counts.values())),
    ("07_FACT_LOT_BALANCE", "Tabel saldo lot 3NF (lot_id, as_of, qty)", len(fact)),
    ("08_PIVOT_ANALYSIS", "KPI, tren 12 minggu, perbandingan zona/kategori/pemasok, antrean prioritas", None),
    ("09_QA_DICTIONARY", "20 kontrol rekonsiliasi SQL ↔ Sheets dan kamus data", None),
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

out = root / "03-spreadsheet/Inventory-Aging-FEFO-Sim.xlsx"
wb.save(out)
print(out, [s.title for s in wb], len(names), "named ranges")
