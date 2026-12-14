"""Build the 10-tab Project 03 (SIMULASI) workbook from clean CSV and PostgreSQL exports.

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
SUB = PatternFill("solid", fgColor=PALE)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")

INT, DEC2, PCT, DAY = "#,##0", "#,##0.00", "0.0%", "yyyy-mm-dd"
RP = '"Rp"#,##0;-"Rp"#,##0;"Rp"0'
YELLOW, ORANGE, BLUE, GREY, GREEN = (PatternFill("solid", fgColor=c) for c in
                                     ("FFF2CC", "F8CBAD", "BDD7EE", "E7E6E6", "C6EFCE"))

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


def legend(ws, r, c, rows, sim_note="SIMULASI · Seed 202603 · Bukan data nyata"):
    header(ws, r, c, ["Status data", "Keterangan"])
    c1 = ws.cell(r + 1, c, "SIMULASI")
    c1.fill, c1.font, c1.border = ORANGE, WARN, BOX
    c2 = ws.cell(r + 1, c + 1, sim_note)
    c2.font, c2.border = BODY, BOX
    if rows:
        header(ws, r + 3, c, ["Tanda", "Arti"])
        for i, (fill, sample, text) in enumerate(rows, start=r + 4):
            cell = ws.cell(i, c, sample)
            cell.fill, cell.font, cell.border = fill, BODY, BOX
            note = ws.cell(i, c + 1, text)
            note.font, note.border = BODY, BOX
    ws.column_dimensions[col(c)].width = 16
    ws.column_dimensions[col(c + 1)].width = 46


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
raw = pd.read_csv(root / "02-data/trade_promo_raw.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:{col(raw.shape[1])}{nr}"
widths(ws_raw, {col(i + 1): w for i, w in enumerate(
    [9, 22, 11, 28, 14, 17, 10, 26, 15, 13, 13, 18, 12, 10, 10, 8])})
mark(ws_raw, f"A2:P{nr}", 'A2="None"', YELLOW)
mark(ws_raw, f"O2:O{nr}", 'ISNUMBER(SEARCH("%",O2))', ORANGE)
mark(ws_raw, f"C2:C{nr}", 'C2<>UPPER(TRIM(C2))', ORANGE)
mark(ws_raw, f"L2:L{nr}", 'ISNUMBER(SEARCH(",",L2))', BLUE)
legend(ws_raw, 1, 18, [
    (YELLOW, "None", "Kosong di sumber simulasi → NULL di 02_CLEAN_DATA"),
    (ORANGE, "10% / sku-11", "Format tidak standar (persen/spasi/huruf kecil) → diseragamkan"),
    (BLUE, "Endcap, Flyer", "Multi-nilai dalam satu sel → dipecah ke 04_1NF"),
])
for label, letter in {
    "RawSaleId": "A", "RawDay": "B", "RawSku": "C", "RawPromoId": "G",
    "RawPromoName": "H", "RawPromoStart": "J", "RawPromoEnd": "K",
    "RawPromoTags": "L", "RawDiscount": "O",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
clean = pd.read_csv(root / "02-data/trade_promo_clean.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "sale_id", "sale_date", "week_start", "week_number", "iso_weekday",
    "sku_code", "sku_name", "brand_name", "category_name", "margin_tier",
    "promo_id", "mechanic_name", "promo_tags", "units", "list_price", "cost",
    "discount_rate", "net_price", "unit_margin", "gross_revenue", "discount_value",
    "net_revenue", "cogs", "gross_margin", "baseline_units", "baseline_margin",
    "margin_gap_vs_baseline", "breakeven_units", "promo_flag", "negative_margin_flag",
    "zero_volume_flag", "breakeven_met_flag", "margin_erosion_flag",
    "endcap_flag", "flyer_flag", "posm_flag",
]
ws.append(cols)
for i, r in enumerate(clean.itertuples(index=False), start=2):
    ws.append([
        int(r.sale_id),
        iso(r.sale_date),
        f"=B{i}-WEEKDAY(B{i},2)+1",
        f"=INT((B{i}-DATE(2026,1,5))/7)+1",
        f"=WEEKDAY(B{i},2)",
        r.sku_code,
        f"=VLOOKUP(F{i},SkuLookup,2,FALSE)",
        r.brand_name,
        r.category_name,
        f"=VLOOKUP(F{i},SkuLookup,5,FALSE)",
        r.promo_id or None,
        r.mechanic_name,
        r.promo_tags or None,
        int(r.units),
        int(r.list_price),
        int(r.cost),
        float(r.discount_rate),
        f"=ROUND(O{i}*(1-Q{i}),0)",
        f"=R{i}-P{i}",
        f"=N{i}*O{i}",
        f"=N{i}*(O{i}-R{i})",
        f"=N{i}*R{i}",
        f"=N{i}*P{i}",
        f"=N{i}*S{i}",
        f"=ROUND(AVERAGEIFS(CleanUnits,CleanSku,F{i},CleanWeekday,E{i},CleanPromoFlag,0),2)",
        f"=ROUND(Y{i}*(O{i}-P{i}),0)",
        f"=X{i}-Z{i}",
        f'=IF(AND(AC{i}=1,S{i}>0),ROUNDUP(Z{i}/S{i},0),"")',
        f'=IF(K{i}="",0,1)',
        f"=IF(S{i}<0,1,0)",
        f"=IF(N{i}=0,1,0)",
        f"=IF(AND(AC{i}=1,S{i}>0,N{i}*S{i}>=Z{i}),1,0)",
        f"=IF(AND(AC{i}=1,X{i}<Z{i}),1,0)",
        f'=IF(ISNUMBER(SEARCH("Endcap",M{i})),1,0)',
        f'=IF(ISNUMBER(SEARCH("Flyer",M{i})),1,0)',
        f'=IF(ISNUMBER(SEARCH("POSM",M{i})),1,0)',
    ])
n = len(clean) + 1
header(ws, 1, 1, cols)
for idx_c, fmt in [
    (2, DAY), (3, DAY), (4, INT), (5, INT), (14, INT),
    (15, RP), (16, RP), (17, PCT), (18, RP), (19, RP),
    (20, RP), (21, RP), (22, RP), (23, RP), (24, RP),
    (25, DEC2), (26, RP), (27, RP), (28, INT),
]:
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=idx_c, max_col=idx_c):
        cell.number_format = fmt
ws.auto_filter.ref = f"A1:{col(len(cols))}{n}"
for letter in ("K", "M"):
    mark(ws, f"{letter}2:{letter}{n}", f'{letter}2=""', GREY)
mark(ws, f"S2:S{n}", "S2<0", ORANGE)
legend(ws, 1, len(cols) + 2, [
    (GREY, "", "NULL (hari reguler tanpa promo/tag); tidak diisi"),
    (ORANGE, "-Rp500", "Margin per unit negatif (harga neto < biaya)"),
], sim_note="SIMULASI · Seed 202603 · Sumber Looker Studio (A1:AJ1681)")
widths(ws, {col(i + 1): w for i, w in enumerate([
    9, 12, 12, 10, 10, 9, 28, 13, 17, 23, 10, 15, 16, 8, 12, 12,
    10, 12, 12, 15, 14, 15, 15, 15, 12, 15, 16, 13, 9, 12, 11, 12, 12, 9, 9, 9,
])})
for label, letter in {
    "CleanSaleId": "A", "CleanDate": "B", "CleanWeekStart": "C", "CleanWeek": "D",
    "CleanWeekday": "E", "CleanSku": "F", "CleanCategory": "I", "CleanTier": "J",
    "CleanPromoId": "K", "CleanMechanic": "L", "CleanUnits": "N", "CleanGrossRev": "T",
    "CleanDiscVal": "U", "CleanNetRev": "V", "CleanCogs": "W", "CleanGrossMargin": "X",
    "CleanBaseUnits": "Y", "CleanBaseMargin": "Z", "CleanMarginGap": "AA",
    "CleanPromoFlag": "AC", "CleanNegMargin": "AD", "CleanZeroVol": "AE",
    "CleanBeMet": "AF", "CleanErosion": "AG", "CleanEndcap": "AH",
    "CleanFlyer": "AI", "CleanPosm": "AJ",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after (SIMULASI)"
ws["A1"].font = TITLE
clog = pd.read_csv(root / "02-data/cleaning_log.csv", dtype=str, keep_default_na=False)
formula_map = {
    ("C1", "promo_id"): '=COUNTIF(RawPromoId,"None")',
    ("C1", "promo_name"): '=COUNTIF(RawPromoName,"None")',
    ("C1", "promo_start"): '=COUNTIF(RawPromoStart,"None")',
    ("C1", "promo_end"): '=COUNTIF(RawPromoEnd,"None")',
    ("C1", "promo_tags"): '=COUNTIF(RawPromoTags,"None")',
    ("C2", "discount_rate"): '=COUNTIF(RawDiscount,"*%")',
    ("C2", "sku_code"): '=COUNTIF(RawSku," *")',
    ("C3", "sale_date"): '=COUNTIF(RawDay,"*T*")',
    ("C4", "all text"): None,
}
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh Sale ID",
                  "Baris (hitung di RAW)", "Baris (log)", "Status"])
for i, r in enumerate(clog.itertuples(index=False), start=4):
    ex = int(r.example_sale_id) if r.example_sale_id else None
    f = formula_map.get((r.rule, r.column))
    for j, v in enumerate([r.rule, r.column, r.before or "-", r.after or "-", ex], start=1):
        ws.cell(i, j, v)
    ws.cell(i, 3).fill = YELLOW if r.before == "None" else ORANGE if r.rule == "C2" else PatternFill()
    ws.cell(i, 4).fill = GREY if r.after == "NULL" else GREEN if r.rule == "C2" else PatternFill()
    ws.cell(i, 6, f).number_format = INT
    ws.cell(i, 7, int(r.rows_affected)).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(clog)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "SIMULASI (seed 202603) · Baris dihapus: 0 · baris ditambah: 0 · imputasi: 0").font = NOTE
widths(ws, {"A": 8, "B": 18, "C": 26, "D": 14, "E": 15, "F": 20, "G": 12, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · satu sel satu nilai (SIMULASI)"
ws["A1"].font = TITLE
tag_names = load("tag").set_index("tag_id").tag_name
links = load("sale_tag")
links["tag_name"] = links.tag_id.map(tag_names)
multi = clean[clean.promo_tags.str.contains(",")].sale_id.head(3).tolist()
single = clean[(clean.promo_tags != "") & ~clean.promo_tags.str.contains(",")].sale_id.head(1).tolist()
empty = clean[clean.promo_tags == ""].sale_id.head(1).tolist()
sample = clean.set_index("sale_id").loc[multi + single + empty, "promo_tags"]

ws["A3"] = "Before"
ws["A3"].font = BOLD
header(ws, 4, 1, ["sale_id", "promo_tags"])
for i, (sid, t) in enumerate(sample.items(), start=5):
    ws.cell(i, 1, int(sid))
    ws.cell(i, 2, t or None).fill = BLUE if "," in t else GREY if not t else PatternFill()
body(ws, 5, 4 + len(sample), 1, 2)

ws["D3"] = "After"
ws["D3"].font = BOLD
header(ws, 4, 4, ["sale_id", "tag"])
i = 5
for sid, t in sample.items():
    for part in (t.split(", ") if t else []):
        ws.cell(i, 4, int(sid))
        ws.cell(i, 5, part)
        i += 1
body(ws, 5, i - 1, 4, 5)
ws.cell(i + 1, 1, "Kunci 1NF: (sale_id, tag). Baris tanpa tag eksekusi tidak membentuk pasangan tag.").font = NOTE

ws["H3"] = f"Semua pasangan transaksi–tag ({len(links):,} baris)".replace(",", ".")
ws["H3"].font = BOLD
header(ws, 4, 8, ["sale_id", "tag"])
for i, (sid, t) in enumerate(zip(links.sale_id, links.tag_name), start=5):
    ws.cell(i, 8, int(sid))
    ws.cell(i, 9, t)
body(ws, 5, 4 + len(links), 8, 9)
name("SaleTagName", ws, f"I5:I{4 + len(links)}")
widths(ws, {"A": 12, "B": 22, "C": 3, "D": 12, "E": 14, "F": 3, "G": 3, "H": 12, "I": 14})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · atribut bergantung pada seluruh kunci (SIMULASI)"
ws["A1"].font = TITLE
header(ws, 3, 1, ["Determinan", "Atribut", "Jenis dependensi", "Hasil"])
deps2 = [
    ("sale_id", "sale_date, sku_code, promo_id, units, harga, biaya, diskon",
     "Parsial: hanya sebagian kunci (sale_id, tag)", "daily_sale"),
    ("tag", "tag_name", "Parsial: hanya sebagian kunci", "tag"),
    ("(sale_id, tag_id)", "-", "Kunci penuh, tanpa atribut non-kunci", "sale_tag"),
]
for i, values in enumerate(deps2, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 6, 1, 4)

header(ws, 8, 1, ["Tabel 2NF", "Kunci", "Baris"])
for i, (t, k, f) in enumerate([
    ("daily_sale", "sale_id (UK: sku_code, sale_date)", "=COUNTA(CleanSaleId)"),
    ("tag", "tag_id", "=COUNTA(TagName)"),
    ("sale_tag", "sale_id + tag_id", "=COUNTA(SaleTagLinkId)"),
], start=9):
    ws.cell(i, 1, t)
    ws.cell(i, 2, k)
    ws.cell(i, 3, f).number_format = INT
body(ws, 9, 11, 1, 3)
body(ws, 9, 11, 3, 3, OUT)

tag_frame = load("tag")
r0, r1 = table(ws, 13, 1, "tag", tag_frame, "PK tag_id")
name("TagName", ws, f"B{r0}:B{r1}")

ws["F3"] = "sale_tag"
ws["F3"].font = BOLD
ws["F4"] = "PK (sale_id, tag_id) · FK ke daily_sale dan tag"
ws["F4"].font = NOTE
header(ws, 5, 6, ["sale_id", "tag_id"])
for i, (sid, tid) in enumerate(zip(links.sale_id, links.tag_id), start=6):
    ws.cell(i, 6, int(sid))
    ws.cell(i, 7, int(tid))
body(ws, 6, 5 + len(links), 6, 7)
name("SaleTagLinkId", ws, f"G6:G{5 + len(links)}")
widths(ws, {"A": 22, "B": 40, "C": 34, "D": 14, "E": 3, "F": 12, "G": 10})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · tanpa dependensi transitif (SIMULASI)"
ws["A1"].font = TITLE
deps3 = [
    ("sku_code → sku_name, brand_id, list_price, cost", "20 SKU, harga & biaya tetap di seluruh 84 hari", "sku"),
    ("brand_id → brand_name, category_id", "8 merek, tiap merek tepat 1 kategori", "brand"),
    ("category_id → category_name", "4 kategori FMCG simulasi", "category"),
    ("promo_id → promo_name, mechanic_id, start_date, end_date", "6 kampanye promo, masing-masing 1 mekanik", "promo_campaign"),
    ("mechanic_id → mechanic_name, discount_rate", "3 mekanik (0%, 10%, 20%)", "promo_mechanic"),
]
header(ws, 3, 1, ["Dependensi transitif di daily_sale", "Bukti dari data", "Tabel baru"])
for i, values in enumerate(deps3, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 38, "B": 40, "C": 16, "D": 3})

# Build SKU reference with margin_tier for VLOOKUP in 02_CLEAN_DATA
sku_df = load("sku").copy()
sku_df["list_price"] = sku_df["list_price"].astype(int)
sku_df["cost"] = sku_df["cost"].astype(int)
sku_df["margin_tier"] = sku_df.apply(
    lambda r: "Margin rendah (<20%)" if (r.list_price - r.cost) / r.list_price < 0.20
    else ("Margin sedang (20-32%)" if (r.list_price - r.cost) / r.list_price < 0.32 else "Margin tinggi (>=32%)"),
    axis=1,
)

blocks = [
    ("category", "PK category_id", load("category")[["category_id", "category_name"]], "CleanCategory", 2, "CategoryName"),
    ("brand", "PK brand_id · FK category_id", load("brand")[["brand_id", "category_id", "brand_name"]], None, 3, "BrandName"),
    ("sku", "PK sku_code · FK brand_id", sku_df[["sku_code", "sku_name", "list_price", "cost", "margin_tier", "brand_id"]],
     "CleanSku", 1, "SkuCode"),
    ("promo_mechanic", "PK mechanic_id · UK discount_rate",
     load("promo_mechanic")[["mechanic_id", "mechanic_name", "discount_rate"]], "CleanMechanic", 2, "MechanicName"),
    ("promo_campaign", "PK promo_id · FK mechanic_id",
     load("promo_campaign")[["promo_id", "mechanic_id", "promo_name", "start_date", "end_date"]],
     "CleanPromoId", 1, "PromoCode"),
]
c = 5
model_counts = {}
for t, note_txt, frame, clean_range, key_offset, range_name in blocks:
    r0, r1 = table(ws, 3, c, t, frame, note_txt)
    if clean_range:
        hc = c + len(frame.columns)
        header(ws, r0 - 1, hc, ["sku_days"])
        key = col(c + key_offset - 1)
        for r in range(r0, r1 + 1):
            ws.cell(r, hc, f"=COUNTIF({clean_range},{key}{r})").number_format = INT
        body(ws, r0, r1, hc, hc, OUT)
        name(f"{t.title().replace('_', '')}Rows", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
        extra = 1
    else:
        extra = 0
    if range_name:
        name(range_name, ws, f"{col(c + key_offset - 1)}{r0}:{col(c + key_offset - 1)}{r1}")
    if t == "sku":
        name("SkuLookup", ws, f"{col(c)}{r0}:{col(c + 4)}{r1}")
    model_counts[t] = len(frame)
    for j, f in enumerate(list(frame.columns) + (["sku_days"] if extra else [])):
        long_c = f in ("sku_name", "promo_name", "margin_tier")
        ws.column_dimensions[col(c + j)].width = 28 if long_c else 14
    c += len(frame.columns) + extra + 1
    ws.column_dimensions[col(c - 1)].width = 3

# ---------------------------------------------------------- 07_FACT_DAILY_SALE
ws = wb.create_sheet("07_FACT_DAILY_SALE")
fact = load("daily_sale")
ws.append(list(fact.columns))
for values in fact.itertuples(index=False):
    ws.append([
        int(values[0]),
        iso(values[1]),
        values[2],
        values[3] or None,
        int(values[4]),
    ])
header(ws, 1, 1, list(fact.columns))
for (b,) in ws.iter_rows(min_row=2, max_row=len(fact) + 1, min_col=2, max_col=2):
    b.number_format = DAY
for (u,) in ws.iter_rows(min_row=2, max_row=len(fact) + 1, min_col=5, max_col=5):
    u.number_format = INT
ws.auto_filter.ref = f"A1:E{len(fact) + 1}"
widths(ws, {"A": 10, "B": 13, "C": 11, "D": 11, "E": 9})
legend(ws, 1, 7, [], sim_note="SIMULASI · Seed 202603 · Tabel fakta 3NF daily_sale (1.680 baris)")
name("FactSaleId", ws, f"A2:A{len(fact) + 1}")
name("FactUnits", ws, f"E2:E{len(fact) + 1}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis margin & impas promosi dagang (SIMULASI · Seed 202603)"
ws["A1"].font = TITLE


def kpi_block(r):
    ws.cell(r, 1, "A. Angka utama (SIMULASI)").font = BOLD
    header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
    rows = [
        ("Total baris SKU-hari", "=COUNTA(CleanSaleId)", INT, "20 SKU × 84 hari (5 Jan–29 Mar 2026)"),
        ("Baris hari promo", "=SUM(CleanPromoFlag)", INT, "SKU-hari dengan kampanye diskon 10% atau 20%"),
        ("Total unit terjual", "=SUM(CleanUnits)", INT, "Volume simulasi seluruh periode"),
        ("Pendapatan bersih (Net Revenue)", "=SUM(CleanNetRev)", RP, "SUM(unit × harga neto)"),
        ("Total nilai diskon", "=SUM(CleanDiscVal)", RP, "SUM(unit × harga daftar × diskon)"),
        ("Diskon efektif", f"=B{r+6}/SUM(CleanGrossRev)", PCT, "Total diskon / pendapatan kotor"),
        ("Margin kotor (Gross Margin)", "=SUM(CleanGrossMargin)", RP, "SUM(unit × (harga neto − biaya))"),
        ("Persentase margin kotor", f"=B{r+8}/B{r+5}", PCT, "Margin kotor / pendapatan bersih"),
        ("Selisih margin promo vs hari setara", "=SUMIFS(CleanMarginGap,CleanPromoFlag,1)", RP,
         "Margin aktual promo − margin hari setara tanpa promo (bukan uplift kausal)"),
        ("SKU-hari margin unit negatif", "=SUM(CleanNegMargin)", INT, "Harga neto < biaya; impas mustahil"),
        ("Rugi kotor di hari margin negatif", "=SUMIFS(CleanGrossMargin,CleanNegMargin,1)", RP,
         "Total margin kotor pada baris bermargin unit negatif"),
        ("SKU-hari volume nol", "=SUM(CleanZeroVol)", INT, "Uji kasus volume nol sesuai kontrak"),
        ("Promo capai unit impas", "=SUM(CleanBeMet)", INT, "Hari promo dengan unit ≥ unit impas"),
        ("Tingkat capai impas promo", f"=B{r+14}/B{r+3}", PCT, "Promo capai impas / total hari promo"),
        ("Promo mengikis margin", "=SUM(CleanErosion)", INT, "Hari promo dengan margin < hari setara"),
        ("Tingkat kikis margin promo", f"=B{r+16}/B{r+3}", PCT, "Promo kikis margin / total hari promo"),
    ]
    for i, (label, f, fmt, d) in enumerate(rows, start=r + 2):
        ws.cell(i, 1, label)
        ws.cell(i, 2, f).number_format = fmt
        ws.cell(i, 3, d)
    body(ws, r + 2, r + 1 + len(rows), 1, 3)
    body(ws, r + 2, r + 1 + len(rows), 2, 2, OUT)
    return r + 2 + len(rows) + 1


def grouped(r, title, question, labels, crit_range, label_header="Kategori", promo_only=False):
    ws.cell(r, 1, title).font = BOLD
    if question:
        ws.cell(r + 1, 1, question).font = NOTE
    heads = [label_header, "SKU-hari", "Unit", "Pendapatan bersih", "Nilai diskon",
             "Margin kotor", "Margin %", "Selisih vs hari setara", "Hari margin negatif", "Capai impas %"]
    header(ws, r + 2, 1, heads)
    for i, label in enumerate(labels, start=r + 3):
        ws.cell(i, 1, label)
        p_crit = f"{crit_range},A{i},CleanPromoFlag,1" if promo_only else f"{crit_range},A{i}"
        ws.cell(i, 2, f"=COUNTIFS({p_crit})").number_format = INT
        ws.cell(i, 3, f"=SUMIFS(CleanUnits,{p_crit})").number_format = INT
        ws.cell(i, 4, f"=SUMIFS(CleanNetRev,{p_crit})").number_format = RP
        ws.cell(i, 5, f"=SUMIFS(CleanDiscVal,{p_crit})").number_format = RP
        ws.cell(i, 6, f"=SUMIFS(CleanGrossMargin,{p_crit})").number_format = RP
        ws.cell(i, 7, f'=IF(D{i}=0,"",F{i}/D{i})').number_format = PCT
        ws.cell(i, 8, f"=SUMIFS(CleanMarginGap,{crit_range},A{i},CleanPromoFlag,1)").number_format = RP
        ws.cell(i, 9, f"=SUMIFS(CleanNegMargin,{p_crit})").number_format = INT
        ws.cell(i, 10, f'=IF(SUMIFS(CleanPromoFlag,{crit_range},A{i})=0,"",SUMIFS(CleanBeMet,{crit_range},A{i})/SUMIFS(CleanPromoFlag,{crit_range},A{i}))').number_format = PCT
    last = r + 2 + len(labels)
    body(ws, r + 3, last, 1, 10)
    body(ws, r + 3, last, 2, 10, OUT)
    return last + 2


r = kpi_block(3)
r = grouped(r, "B. Perbandingan mekanik diskon",
            "Pertanyaan: Apakah diskon 20% menaikkan margin kotor atau justru mengikisnya?",
            ["Regular (0%)", "TPR 10%", "Deep Cut 20%"], "CleanMechanic", "Mekanik")

# C. Matriks tier margin × mekanik promo
ws.cell(r, 1, "C. Matriks tier margin × mekanik promo (hari promo saja)").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: Kombinasi tier margin dan diskon mana yang masih mampu impas?").font = NOTE
header(ws, r + 2, 1, ["Tier margin", "Mekanik", "SKU-hari", "Unit", "Unit baseline",
                      "Margin kotor", "Margin baseline", "Selisih margin", "Margin negatif", "Capai impas %"])
tm = pd.read_csv(analysis / "tier_mechanic_matrix.csv")
for k, row_tm in enumerate(tm.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row_tm.margin_tier)
    ws.cell(i, 2, row_tm.mechanic_name)
    ws.cell(i, 3, f"=COUNTIFS(CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanUnits,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = INT
    ws.cell(i, 5, f"=SUMIFS(CleanBaseUnits,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = DEC2
    ws.cell(i, 6, f"=SUMIFS(CleanGrossMargin,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = RP
    ws.cell(i, 7, f"=SUMIFS(CleanBaseMargin,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = RP
    ws.cell(i, 8, f"=SUMIFS(CleanMarginGap,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = RP
    ws.cell(i, 9, f"=SUMIFS(CleanNegMargin,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)").number_format = INT
    ws.cell(i, 10, f'=IF(C{i}=0,"",SUMIFS(CleanBeMet,CleanTier,A{i},CleanMechanic,B{i},CleanPromoFlag,1)/C{i})').number_format = PCT
last = r + 2 + len(tm)
body(ws, r + 3, last, 1, 10)
body(ws, r + 3, last, 3, 10, OUT)
r = last + 2

# D. Tren mingguan
ws.cell(r, 1, "D. Tren mingguan (12 minggu)").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: Bagaimana margin kotor bergerak di minggu reguler vs TPR 10% vs Deep Cut 20%?").font = NOTE
header(ws, r + 2, 1, ["Minggu", "Awal minggu", "Hari promo", "Unit", "Pendapatan bersih",
                      "Nilai diskon", "Margin kotor", "Margin %", "Selisih promo vs setara", "Hari margin negatif"])
wk = pd.read_csv(analysis / "weekly_trend.csv")
for k, row_w in enumerate(wk.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, int(row_w.week_number)).number_format = INT
    ws.cell(i, 2, iso(row_w.week_start)).number_format = DAY
    ws.cell(i, 3, f"=SUMIFS(CleanPromoFlag,CleanWeek,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanUnits,CleanWeek,A{i})").number_format = INT
    ws.cell(i, 5, f"=SUMIFS(CleanNetRev,CleanWeek,A{i})").number_format = RP
    ws.cell(i, 6, f"=SUMIFS(CleanDiscVal,CleanWeek,A{i})").number_format = RP
    ws.cell(i, 7, f"=SUMIFS(CleanGrossMargin,CleanWeek,A{i})").number_format = RP
    ws.cell(i, 8, f'=IF(E{i}=0,"",G{i}/E{i})').number_format = PCT
    ws.cell(i, 9, f"=SUMIFS(CleanMarginGap,CleanWeek,A{i},CleanPromoFlag,1)").number_format = RP
    ws.cell(i, 10, f"=SUMIFS(CleanNegMargin,CleanWeek,A{i})").number_format = INT
last = r + 2 + len(wk)
body(ws, r + 3, last, 1, 10)
body(ws, r + 3, last, 3, 10, OUT)
r = last + 2

# E. Kampanye promo
camps = pd.read_csv(analysis / "campaign_summary.csv").promo_id.tolist()
r = grouped(r, "E. Perbandingan 6 kampanye promo",
            "Pertanyaan: Kampanye mana yang paling banyak mengikis margin?",
            camps, "CleanPromoId", "Promo ID", promo_only=True)

# F. Kategori
cats = pd.read_csv(analysis / "category_summary.csv").category_name.tolist()
r = grouped(r, "F. Ringkasan per kategori",
            "Pertanyaan: Kategori mana yang paling terdampak pengikisan margin?",
            cats, "CleanCategory", "Kategori")

# G. Tabel pengecualian SKU (diurutkan menurut selisih margin promo terburuk)
skus = pd.read_csv(analysis / "sku_exception.csv").sku_code.tolist()
r = grouped(r, "G. Tabel pengecualian 20 SKU (diurutkan menurut pengikisan margin terburuk)",
            "Pertanyaan: SKU mana yang wajib dikeluarkan dari promo diskon 20%?",
            skus, "CleanSku", "SKU", promo_only=True)

widths(ws, {"A": 26, "B": 16, "C": 12, "D": 18, "E": 16, "F": 18, "G": 16, "H": 19, "I": 17, "J": 14})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data (SIMULASI)"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris transaksi bersih = SQL", int(kpi.total_rows), "=COUNTA(CleanSaleId)", INT),
    ("Baris fakta daily_sale = SQL", int(kpi.total_rows), "=COUNTA(FactSaleId)", INT),
    ("Total unit bersih = SQL", int(kpi.total_units), "=SUM(CleanUnits)", INT),
    ("Total unit fakta 3NF = SQL", int(kpi.total_units), "=SUM(FactUnits)", INT),
    ("Pendapatan kotor (Rp) = SQL", int(kpi.gross_revenue), "=SUM(CleanGrossRev)", RP),
    ("Nilai diskon (Rp) = SQL", int(kpi.discount_value), "=SUM(CleanDiscVal)", RP),
    ("Pendapatan bersih (Rp) = SQL", int(kpi.net_revenue), "=SUM(CleanNetRev)", RP),
    ("HPP / COGS (Rp) = SQL", int(kpi.cogs), "=SUM(CleanCogs)", RP),
    ("Margin kotor (Rp) = SQL", int(kpi.gross_margin), "=SUM(CleanGrossMargin)", RP),
    ("Selisih margin promo vs hari setara (Rp) = SQL", int(kpi.promo_margin_gap),
     "=SUMIFS(CleanMarginGap,CleanPromoFlag,1)", RP),
    ("Baris hari promo = SQL", int(kpi.promo_rows), "=SUM(CleanPromoFlag)", INT),
    ("Baris margin unit negatif = SQL", int(kpi.negative_margin_rows), "=SUM(CleanNegMargin)", INT),
    ("Baris volume nol = SQL", int(kpi.zero_volume_rows), "=SUM(CleanZeroVol)", INT),
    ("Baris promo capai impas = SQL", int(kpi.breakeven_met_rows), "=SUM(CleanBeMet)", INT),
    ("Baris promo kikis margin = SQL", int(kpi.margin_erosion_rows), "=SUM(CleanErosion)", INT),
    ("Tautan sale_tag (1NF/2NF) = SQL", len(links), "=COUNTA(SaleTagLinkId)", INT),
    ("Jumlah SKU di 06_3NF = SQL", int(kpi.total_skus), "=COUNTA(SkuCode)", INT),
    ("SKU tanpa transaksi (yatim)", 0, "=COUNTIF(SkuRows,0)", INT),
    ("Jumlah baris per kategori = total", int(kpi.total_rows), "=SUM(CategoryRows)", INT),
    ("Jumlah baris per mekanik = total", int(kpi.total_rows), "=SUM(PromoMechanicRows)", INT),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL (p03) ↔ spreadsheet"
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
    ("sale_id", "integer", "Generator (seed 202603)", "Kunci unik baris SKU-hari (1..1.680)", "0"),
    ("sale_date", "date", "Day (ISO)", "Tanggal simulasi 2026-01-05 s.d. 2026-03-29 (84 hari)", "0"),
    ("week_start / week_number", "date / int", "Turunan", "Senin awal minggu & nomor minggu 1..12", "0"),
    ("iso_weekday", "int (1-7)", "Turunan", "Hari dalam minggu (1=Senin..7=Minggu) untuk pasangan baseline", "0"),
    ("sku_code / sku_name", "text", "SKU / SKU Name", "20 SKU FMCG simulasi; harga & biaya tetap per SKU", "0"),
    ("brand_name / category_name", "text", "Brand / Category", "8 merek, 4 kategori; tiap merek milik tepat 1 kategori", "0"),
    ("margin_tier", "text", "Turunan (SkuLookup)", "Rendah (<20%), Sedang (20–32%), Tinggi (≥32%)", "0"),
    ("promo_id / mechanic_name", "text", "Promo ID / Mechanic", "6 kampanye (PRM-01..06); NULL pada 1.176 hari reguler", "1.176 / 0"),
    ("promo_tags", "text", "Promo Tags", "Tag eksekusi (Endcap, Flyer, POSM); dipecah di 04_1NF", "1.212"),
    ("units", "integer", "Units", "Unit terjual simulasi (0–150); mencakup 42 kasus nol", "0"),
    ("list_price / cost", "Rp/unit", "List Price / Cost", "Harga Rp12–88 ribu; biaya 55–85% dari harga daftar", "0"),
    ("discount_rate", "proporsi", "Discount", "0,00 / 0,10 / 0,20 setelah standardisasi C2", "0"),
    ("net_price / unit_margin", "Rp/unit", "Turunan", "list_price×(1−diskon) dan net_price−cost (bisa negatif)", "0"),
    ("gross_revenue / discount_value", "Rp", "Turunan", "units×list_price dan units×(list_price−net_price)", "0"),
    ("net_revenue / cogs / gross_margin", "Rp", "Turunan", "units×net_price, units×cost, units×unit_margin", "0"),
    ("baseline_units / baseline_margin", "unit / Rp", "Turunan", "Rata-rata unit & margin hari setara (SKU + hari-minggu sama) tanpa promo", "0"),
    ("margin_gap_vs_baseline", "Rp", "Turunan", "gross_margin − baseline_margin (deskriptif, bukan kausal)", "0"),
    ("breakeven_units", "unit", "Turunan", "CEIL(baseline_margin / unit_margin) bila promo & unit_margin > 0; kosong jika negatif", "1.281"),
    ("promo_flag / negative_margin_flag", "0/1", "Turunan", "1 jika hari promo / jika unit_margin < 0", "0"),
    ("zero_volume_flag / breakeven_met_flag", "0/1", "Turunan", "1 jika units=0 / jika promo impas (units ≥ breakeven_units)", "0"),
    ("margin_erosion_flag", "0/1", "Turunan", "1 jika hari promo dan gross_margin < baseline_margin", "0"),
    ("endcap_flag / flyer_flag / posm_flag", "0/1", "Turunan", "1 jika promo_tags memuat tag eksekusi terkait", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA (SIMULASI)").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Asal", "Definisi", "Null"])
for i, values in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 40, "B": 18, "C": 26, "D": 56, "E": 12})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "03 · Diskon mengikis margin — Uji impas promosi dagang (SIMULASI)"
ws["A1"].font = TITLE
readme = [
    ("Kelas data", "SIMULASI — Generator deterministik (seed 202603, run.py). Bukan data perusahaan nyata."),
    ("Keputusan", "Berapa tambahan unit yang dibutuhkan agar diskon 10% atau 20% mempertahankan margin kotor?"),
    ("Cakupan", "20 SKU (4 kategori, 8 merek) × 84 hari (12 minggu, 5 Jan–29 Mar 2026) = 1.680 baris SKU-hari."),
    ("Parameter", "Harga daftar Rp12.000–Rp88.000; biaya 55–85% harga; diskon 0% / 10% / 20%; volume 0–150 unit."),
    ("Pembanding", "Hari setara tanpa promo (SKU & hari-dalam-minggu sama). Bersifat deskriptif, bukan uplift kausal."),
    ("Pembanding ditolak", "D03-01 Italian grocery pasta (Mendeley, CC BY-NC 3.0) tidak dipakai: tanpa harga/biaya & lisensi NC."),
    ("Sumber Looker", "Tab 02_CLEAN_DATA rentang A1:AJ1681."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)
ws.cell(4, 2).fill = ORANGE
ws.cell(4, 2).font = WARN

r = 5 + len(readme)
ws.cell(r, 1, "Navigasi (10 tab)").font = BOLD
tabs = [
    ("01_RAW_DATA", "Ekspor simulasi mentah dengan penanda warna masalah (kuning/oranye/biru)", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar bersih + rumus margin, baseline hari setara & unit impas (sumber Looker)", len(clean)),
    ("03_CLEANING_LOG", "Catatan before → after per aturan dengan verifikasi COUNTIF ke RAW", len(clog)),
    ("04_1NF", "Pemecahan promo_tags multi-nilai menjadi pasangan atomik (sale_id, tag)", len(links)),
    ("05_2NF", "Pemisahan dependensi parsial: daily_sale, tag, sale_tag", None),
    ("06_3NF", "Tabel referensi tanpa dependensi transitif (category, brand, sku, mechanic, campaign)", sum(model_counts.values())),
    ("07_FACT_DAILY_SALE", "Tabel fakta 3NF daily_sale dengan FK ke sku dan promo_campaign", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan KPI, mekanik, matriks tier×mekanik, tren mingguan, kampanye, kategori & pengecualian SKU", None),
    ("09_QA_DICTIONARY", "20 kontrol rekonsiliasi PostgreSQL ↔ Sheets + kamus data", None),
]
header(ws, r + 1, 1, ["Tab", "Isi", "Baris data"])
for i, (t, d, nrows) in enumerate(tabs, start=r + 2):
    ws.cell(i, 1, t)
    ws.cell(i, 2, d).alignment = WRAP
    if nrows is not None:
        ws.cell(i, 3, nrows).number_format = INT
body(ws, r + 2, r + 1 + len(tabs), 1, 3)
widths(ws, {"A": 24, "B": 92, "C": 12})

for sheet in wb:
    sheet.sheet_view.showGridLines = False
for label, ref in names.items():
    wb.defined_names[label] = DefinedName(label, attr_text=ref)

out = root / "03-spreadsheet/Trade-Promo-Simulasi.xlsx"
wb.save(out)
print(out, [s.title for s in wb], len(names), "named ranges", f"{out.stat().st_size:,} bytes")
