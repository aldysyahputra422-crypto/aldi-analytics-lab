"""Build the 10-tab Project 04 workbook from the clean CSV and PostgreSQL exports.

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
WARN = Font(name="Arial", size=10, bold=True, color=AMBER)
FILL = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, DEC, DEC4, PCT, IDR, DAY = "#,##0", "#,##0.0", "0.0000", "0.0%", '"Rp"#,##0', "yyyy-mm-dd"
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
raw = pd.read_csv(root / "02-data/awards_raw_public.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:{col(raw.shape[1])}{nr}"
widths(ws_raw, {col(i + 1): w for i, w in enumerate(
    [22, 14, 24, 9, 34, 10, 34, 14, 20, 24, 16, 16, 8, 16, 22])})

# Corporate issue highlights (conditional formatting)
mark(ws_raw, f"D2:E{nr}", 'D2=""', YELLOW)
mark(ws_raw, f"I2:I{nr}", 'I2=""', YELLOW)
mark(ws_raw, f"O2:O{nr}", 'O2="None | None"', YELLOW)
mark(ws_raw, f"G2:G{nr}", 'G2="LPSE Kementrian Pendidikan Nasional"', ORANGE)
mark(ws_raw, f"J2:J{nr}", 'LEFT(J2,4)="1970"', ORANGE)
mark(ws_raw, f"O2:O{nr}", 'O2=" | "', ORANGE)
mark(ws_raw, f"N2:N{nr}", 'ISNUMBER(SEARCH(",",N2))', BLUE)
legend(ws_raw, 1, 17, [
    (YELLOW, "kosong / None | None", "Kosong di sumber → dipulihkan via buyer_id atau NULL di 02_CLEAN_DATA"),
    (ORANGE, "1970… / Kementrian / |", "Nilai tidak standar / placeholder → dibersihkan atau dipisah"),
    (BLUE, "SUP-A, SUP-B", "Multi-pemasok dalam 1 sel → dipecah di 04_1NF & dikecualikan dari HHI"),
])
for label, letter in {
    "RawOcid": "A", "RawAwardDate": "C", "RawBuyerId": "D", "RawBuyerName": "E",
    "RawPeName": "G", "RawAddCat": "I", "RawPubDate": "J", "RawSupplierCodes": "N",
    "RawStatusDetails": "O",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
mart = pd.read_csv(root / "06-analytics/reporting_mart.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "ocid", "award_id", "award_date", "month_start", "quarter_label",
    "buyer_id", "buyer_name", "buyer_type", "procuring_entity_name",
    "category", "subcategory", "supplier_code",
    "award_value_idr", "tender_min_value_idr", "award_to_min_ratio",
    "supplier_count", "eligible_concentration_flag", "multi_supplier_flag",
    "placeholder_pub_date_flag", "days_pub_to_award",
    "eligible_value_idr", "in_buyer_top5_flag",
]
ws.append(cols)
for i, r in enumerate(mart.itertuples(index=False), start=2):
    ws.append([
        r.ocid, r.award_id, iso(r.award_date),
        f"=DATE(YEAR(C{i}),MONTH(C{i}),1)",
        f'="Q"&INT((MONTH(C{i})-1)/3)+1',
        r.buyer_id or None,
        f'=IF(F{i}="","Tidak tercatat",VLOOKUP(F{i},BuyerLookup,2,FALSE))',
        f'=IF(F{i}="","Tidak tercatat",VLOOKUP(F{i},BuyerLookup,3,FALSE))',
        r.procuring_entity_name,
        r.category, r.subcategory, r.supplier_code,
        float(r.award_value_idr), float(r.tender_min_value_idr),
        f"=M{i}/N{i}",
        int(r.supplier_count),
        f'=IF(AND(P{i}=1,F{i}<>""),1,0)',
        f"=IF(P{i}>1,1,0)",
        int(r.placeholder_pub_date_flag),
        int(float(r.days_pub_to_award)) if r.days_pub_to_award != "" else None,
        f"=IF(Q{i}=1,M{i},0)",
        int(r.in_buyer_top5_flag),
    ])
n = len(mart) + 1
header(ws, 1, 1, cols)
for idx_c, fmt in [(3, DAY), (4, DAY), (13, IDR), (14, IDR), (15, DEC4), (21, IDR)]:
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=idx_c, max_col=idx_c):
        cell.number_format = fmt
ws.auto_filter.ref = f"A1:V{n}"
mark(ws, f"F2:F{n}", 'F2=""', GREY)
mark(ws, f"T2:T{n}", 'T2=""', GREY)
widths(ws, {col(i + 1): w for i, w in enumerate(
    [22, 14, 12, 12, 10, 9, 34, 18, 34, 10, 18, 14, 18, 18, 12, 10, 11, 10, 11, 11, 18, 11])})
for label, letter in {
    "CleanOcid": "A", "CleanMonth": "D", "CleanQuarter": "E",
    "CleanBuyerId": "F", "CleanBuyerName": "G", "CleanBuyerType": "H",
    "CleanPeName": "I", "CleanCategory": "J", "CleanSubcategory": "K",
    "CleanSupplier": "L", "CleanAwardVal": "M", "CleanMinVal": "N",
    "CleanRatio": "O", "CleanSupCount": "P", "CleanEligible": "Q",
    "CleanMultiSup": "R", "CleanPlaceholderPub": "S", "CleanDaysLag": "T",
    "CleanEligVal": "U", "CleanInTop5": "V",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after"
ws["A1"].font = TITLE


def first_ocid(mask):
    return raw.loc[mask, "ocid"].iloc[0]


c1_mask = (raw["buyer_id"] != "") & (raw["buyer_name"] == "")
c2_mask = raw["tender_procuringEntity_name"] == "LPSE Kementrian Pendidikan Nasional"
c3_mask = raw["tender_datePublished_raw"].str.startswith("1970")
c5_pipe = raw["tender_statusDetails"] == " | "
c5_none = raw["tender_statusDetails"] == "None | None"
sup_meta = pd.read_csv(root / "02-data/supplier_meta.csv")
merged_sup_ids = int(sup_meta["raw_id_count"].sum() - len(sup_meta))
c7_mask = raw["tender_additionalProcurementCategories"] == ""

changes = [
    ("C1", "buyer_name", '(kosong pada buyer_id valid)', "Nama pembeli via FD buyer_id → buyer_name",
     first_ocid(c1_mask), '=COUNTIFS(RawBuyerId,"<>",RawBuyerName,"")', int(c1_mask.sum())),
    ("C1b", "buyer_id", "(kosong)", "NULL (tidak diimputasi; dikecualikan dari HHI)",
     first_ocid(raw["buyer_id"] == ""), '=COUNTIF(RawBuyerId,"")', int((raw["buyer_id"] == "").sum())),
    ("C2", "tender_procuringEntity_name", "LPSE Kementrian Pendidikan Nasional",
     "LPSE Kementerian Pendidikan dan Kebudayaan",
     first_ocid(c2_mask), '=COUNTIF(RawPeName,"LPSE Kementrian Pendidikan Nasional")', int(c2_mask.sum())),
    ("C3", "tender_datePublished", "1970-01-01T00:00:00.000000Z", "NULL + placeholder_pub_date_flag=1",
     first_ocid(c3_mask), '=COUNTIF(RawPubDate,"1970*")', int(c3_mask.sum())),
    ("C4", "award_date", raw["award_date_raw"].iloc[0], raw["award_date_raw"].iloc[0][:10],
     raw["ocid"].iloc[0], '=COUNTIF(RawAwardDate,"*T*")', len(raw)),
    ("C5a", "tender_statusDetails", " | ", "NULL (has_status_note=false)",
     first_ocid(c5_pipe), '=COUNTIF(RawStatusDetails," | ")', int(c5_pipe.sum())),
    ("C5b", "tender_statusDetails", "None | None", "NULL (has_status_note=false)",
     first_ocid(c5_none), '=COUNTIF(RawStatusDetails,"None | None")', int(c5_none.sum())),
    ("C6", "supplier_id / name (privat)", "7.121 ID mentah + nama privat", "6.654 kode anonim SUP-00001..06654",
     None, None, merged_sup_ids),
    ("C7", "tender_additionalProcurementCategories", "(kosong)", "goods / other_services eksplisit",
     first_ocid(c7_mask), '=COUNTIF(RawAddCat,"")', int(c7_mask.sum())),
]
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh OCID", "Baris (hitung di RAW)", "Baris (log)", "Status"])
for i, (rule, column, before, after, example, formula, rows_aff) in enumerate(changes, start=4):
    for j, v in enumerate([rule, column, before, after, example], start=1):
        ws.cell(i, j, v).alignment = WRAP
    if rule in ("C1", "C1b", "C5b", "C7"):
        ws.cell(i, 3).fill = YELLOW
    elif rule in ("C2", "C3", "C5a"):
        ws.cell(i, 3).fill = ORANGE
    if rule in ("C1", "C2"):
        ws.cell(i, 4).fill = GREEN
    elif rule in ("C1b", "C3", "C5a", "C5b"):
        ws.cell(i, 4).fill = GREY
    ws.cell(i, 6, formula).number_format = INT
    ws.cell(i, 7, rows_aff).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(changes)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Lingkup: 19.594 penetapan barang & jasa 2023 · baris dihapus dalam lingkup: 0 · imputasi: 0 · nama pemasok privat dianonimkan.").font = NOTE
widths(ws, {"A": 9, "B": 32, "C": 36, "D": 38, "E": 24, "F": 20, "G": 13, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · satu sel satu nilai (pecah award multi-pemasok)"
ws["A1"].font = TITLE
sup_df = load("supplier").set_index("supplier_id").supplier_code
links = load("award_supplier")
links["supplier_code"] = links["supplier_id"].map(sup_df)

multi_rows = raw[raw["supplier_codes"].str.contains(",")].head(1)
single_rows = raw[~raw["supplier_codes"].str.contains(",")].head(3)
sample_1nf = pd.concat([multi_rows, single_rows])

ws["A3"] = "Before (satu sel memuat >1 pemasok)"
ws["A3"].font = BOLD
header(ws, 4, 1, ["ocid", "award_id", "supplier_codes"])
for i, r in enumerate(sample_1nf.itertuples(index=False), start=5):
    ws.cell(i, 1, r.ocid)
    ws.cell(i, 2, r.award_id)
    c_cell = ws.cell(i, 3, r.supplier_codes)
    if "," in r.supplier_codes:
        c_cell.fill = BLUE
body(ws, 5, 4 + len(sample_1nf), 1, 3)

ws["E3"] = "After (atomik: satu baris satu pemasok)"
ws["E3"].font = BOLD
header(ws, 4, 5, ["ocid", "award_id", "supplier_code"])
row_i = 5
for r in sample_1nf.itertuples(index=False):
    for part in r.supplier_codes.split(", "):
        ws.cell(row_i, 5, r.ocid)
        ws.cell(row_i, 6, r.award_id)
        ws.cell(row_i, 7, part)
        row_i += 1
body(ws, 5, row_i - 1, 5, 7)
ws.cell(row_i + 1, 1, "Kunci 1NF: (ocid, award_id, supplier_code). 19.594 penetapan menghasilkan 19.595 baris atomik (1 penetapan memiliki 2 pemasok).").font = NOTE

ws["I3"] = f"Ringkasan 1NF ({len(links):,} pasangan penetapan–pemasok)".replace(",", ".")
ws["I3"].font = BOLD
header(ws, 4, 9, ["Metrik 1NF", "Nilai"])
nf1_sum = [
    ("Total penetapan (02_CLEAN_DATA)", "=COUNTA(CleanOcid)"),
    ("Penetapan 1 pemasok", "=COUNTIF(CleanSupCount,1)"),
    ("Penetapan multi-pemasok (>1)", "=SUM(CleanMultiSup)"),
    ("Total pasangan (ocid, award_id, supplier_id) di 05_2NF", "=COUNTA(AwardSupLink)"),
]
for idx, (lbl, fml) in enumerate(nf1_sum, start=5):
    ws.cell(idx, 9, lbl)
    ws.cell(idx, 10, fml).number_format = INT
body(ws, 5, 8, 9, 10)
body(ws, 5, 8, 10, 10, OUT)
widths(ws, {"A": 22, "B": 14, "C": 28, "D": 3, "E": 22, "F": 14, "G": 16, "H": 3, "I": 44, "J": 14})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · hilangkan dependensi parsial dari kunci gabungan (ocid, award_id, supplier_id)"
ws["A1"].font = TITLE
header(ws, 3, 1, ["Determinan", "Atribut bergantung", "Jenis dependensi", "Tabel 2NF"])
deps2 = [
    ("ocid", "buyer_id, buyer_name, procuring_entity, kategori, tanggal publikasi, HPS",
     "Parsial: hanya bergantung pada ocid", "procurement_process"),
    ("(ocid, award_id)", "award_date, award_value_idr, currency_code",
     "Parsial: tidak bergantung pada supplier_id", "award"),
    ("supplier_id", "supplier_code, raw_id_count",
     "Parsial: hanya bergantung pada supplier_id", "supplier"),
    ("(ocid, award_id, supplier_id)", "(tidak ada atribut non-kunci)",
     "Kunci penuh (tabel penghubung M:N)", "award_supplier"),
]
for i, vals in enumerate(deps2, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 7, 1, 4)

header(ws, 9, 1, ["Tabel 2NF", "Kunci primer", "Jumlah baris"])
for i, (t, k, f) in enumerate([
    ("procurement_process", "ocid", "=COUNTA(CleanOcid)"),
    ("award", "(ocid, award_id)", "=COUNTA(FactAwardOcid)"),
    ("supplier", "supplier_id", "=COUNTA(SupplierCode)"),
    ("award_supplier", "(ocid, award_id, supplier_id)", "=COUNTA(AwardSupLink)"),
], start=10):
    ws.cell(i, 1, t)
    ws.cell(i, 2, k)
    ws.cell(i, 3, f).number_format = INT
body(ws, 10, 13, 1, 3)
body(ws, 10, 13, 3, 3, OUT)

ws["F3"] = "award_supplier (19.595 baris penuh)"
ws["F3"].font = BOLD
ws["F4"] = "PK (ocid, award_id, supplier_id) · FK ke award dan supplier"
ws["F4"].font = NOTE
header(ws, 5, 6, ["ocid", "award_id", "supplier_id"])
for i, r in enumerate(links.itertuples(index=False), start=6):
    ws.cell(i, 6, r.ocid)
    ws.cell(i, 7, r.award_id)
    ws.cell(i, 8, int(r.supplier_id))
body(ws, 6, 5 + len(links), 6, 8)
name("AwardSupLink", ws, f"H6:H{5 + len(links)}")
widths(ws, {"A": 26, "B": 42, "C": 34, "D": 22, "E": 3, "F": 22, "G": 14, "H": 12})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · hilangkan dependensi transitif"
ws["A1"].font = TITLE
deps3 = [
    ("buyer_id → buyer_name, buyer_type_code", "553 pembeli, 1 nama per ID (0 pelanggaran setelah C1)", "buyer"),
    ("buyer_type_code → buyer_type_name", "7 kode tipe pembeli (K, L, D, I, B, P, N)", "buyer_type"),
    ("procuring_entity_id → procuring_entity_name", "558 LPSE, 1:1 setelah C2 (PE 25)", "procuring_entity"),
    ("subcategory_code → category_code", "3 subkategori, masing-masing tepat 1 kategori utama", "procurement_subcategory"),
    ("category_code → category_label", "2 kategori (Barang, Jasa)", "procurement_category"),
    ("currency_code → currency_name", "1 mata uang (IDR)", "currency"),
    ("supplier_code → raw_id_count", "6.654 pemasok anonim kanonis", "supplier"),
    ("procuring_entity ↛ buyer", "1 LPSE dapat melayani beberapa buyer_id (mis. LPSE provinsi)", "tidak dibuat relasi"),
]
header(ws, 3, 1, ["Dependensi transitif diuji", "Bukti dari data", "Tabel 3NF"])
for i, vals in enumerate(deps3, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 36, "B": 42, "C": 24, "D": 3})

buyer_df = load("buyer").merge(load("buyer_type"), on="buyer_type_code")[
    ["buyer_id", "buyer_name", "buyer_type_name", "buyer_type_code"]
].sort_values("buyer_id")

blocks = [
    ("buyer_type", "PK buyer_type_code", load("buyer_type")[["buyer_type_code", "buyer_type_name"]], "CleanBuyerType", 2, "BuyerTypeName"),
    ("procurement_category", "PK category_id", load("procurement_category")[["category_id", "category_code", "category_label"]], "CleanCategory", 3, "CategoryLabel"),
    ("procurement_subcategory", "PK subcategory_id · FK category_id", load("procurement_subcategory")[["subcategory_id", "category_id", "subcategory_code", "subcategory_label"]], "CleanSubcategory", 4, "SubcategoryLabel"),
    ("currency", "PK currency_code", load("currency")[["currency_code", "currency_name"]], None, 1, None),
    ("buyer", "PK buyer_id · FK buyer_type_code", buyer_df, "CleanBuyerId", 1, "BuyerId"),
    ("procuring_entity", "PK procuring_entity_id", load("procuring_entity")[["procuring_entity_id", "procuring_entity_name"]], "CleanPeName", 2, "PeName"),
    ("supplier", "PK supplier_id · UK supplier_code (anonim)", load("supplier")[["supplier_id", "supplier_code", "raw_id_count"]], None, 2, "SupplierCode"),
]
c = 5
model_counts = {}
for t, note_txt, frame, clean_range, key_offset, range_name in blocks:
    r0, r1 = table(ws, 3, c, t, frame, note_txt)
    if clean_range:
        hc = c + len(frame.columns)
        header(ws, r0 - 1, hc, ["awards"])
        key_col = col(c + key_offset - 1)
        for r in range(r0, r1 + 1):
            ws.cell(r, hc, f"=COUNTIF({clean_range},{key_col}{r})").number_format = INT
        body(ws, r0, r1, hc, hc, OUT)
        name(f"{t.title().replace('_', '')}Awards", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
        extra_w = 1
    else:
        extra_w = 0
    if range_name:
        name(range_name, ws, f"{col(c + key_offset - 1)}{r0}:{col(c + key_offset - 1)}{r1}")
    if t == "buyer":
        name("BuyerLookup", ws, f"{col(c)}{r0}:{col(c + 2)}{r1}")
    model_counts[t] = len(frame)
    for j, f_name in enumerate(list(frame.columns) + (["awards"] if extra_w else [])):
        long = any(s in f_name for s in ("name", "label"))
        ws.column_dimensions[col(c + j)].width = 34 if long else 14
    c += len(frame.columns) + extra_w + 1
    ws.column_dimensions[col(c - 1)].width = 3

# ------------------------------------------------------------- 07_FACT_AWARD
ws = wb.create_sheet("07_FACT_AWARD")
award_m = load("award")
proc_m = load("procurement_process")
fact_df = award_m.merge(proc_m, on="ocid")[
    ["ocid", "award_id", "award_date", "buyer_id", "procuring_entity_id",
     "subcategory_id", "tender_date_published", "tender_min_value_idr",
     "award_value_idr", "currency_code", "placeholder_pub_date"]
].sort_values(["award_date", "ocid"])
ws.append(list(fact_df.columns))
for r in fact_df.itertuples(index=False):
    ws.append([
        r.ocid, r.award_id, iso(r.award_date),
        r.buyer_id or None, int(r.procuring_entity_id), int(r.subcategory_id),
        iso(r.tender_date_published) if r.tender_date_published else None,
        float(r.tender_min_value_idr), float(r.award_value_idr),
        r.currency_code, str(r.placeholder_pub_date).upper(),
    ])
nf = len(fact_df) + 1
header(ws, 1, 1, list(fact_df.columns))
for idx_c, fmt in [(3, DAY), (7, DAY), (8, IDR), (9, IDR)]:
    for (cell,) in ws.iter_rows(min_row=2, max_row=nf, min_col=idx_c, max_col=idx_c):
        cell.number_format = fmt
ws.auto_filter.ref = f"A1:K{nf}"
widths(ws, {col(i + 1): w for i, w in enumerate([22, 14, 12, 10, 14, 12, 14, 18, 18, 10, 14])})
name("FactAwardOcid", ws, f"A2:A{nf}")
name("FactAwardVal", ws, f"I2:I{nf}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis ketergantungan pemasok pengadaan barang & jasa, ICW/OCDS 2023"
ws["A1"].font = TITLE

kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]

# A. KPI block
r = 4
ws.cell(r, 1, "A. Angka utama (rekon otomatis dari 02_CLEAN_DATA)").font = BOLD
header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total penetapan (lingkup barang & jasa)", "=COUNTA(CleanOcid)", INT, "1 baris = 1 penetapan 2023"),
    ("Penetapan eligible konsentrasi", "=SUM(CleanEligible)", INT, "1 pemasok & buyer_id tercatat (eksklusi 1 multi-pemasok, 3 tanpa buyer_id)"),
    ("Cakupan eligible", f"=B{r+3}/B{r+2}", PCT, "Eligible / total penetapan"),
    ("Total nilai penetapan (IDR)", "=SUM(CleanAwardVal)", IDR, "Nilai penetapan (bukan pembayaran realisasi)"),
    ("Nilai penetapan eligible (IDR)", "=SUM(CleanEligVal)", IDR, "Penyebut konsentrasi pemasok"),
    ("Pembeli (buyer_id unik)", "=COUNTA(BuyerId)", INT, "Entitas di tabel buyer"),
    ("Pemasok kanonis (anonim)", "=COUNTA(SupplierCode)", INT, "Entitas di tabel supplier (dari 7.121 ID mentah)"),
    ("Rata-rata tertimbang Top-5 pembeli", '=SUMIFS(CleanEligVal,CleanInTop5,1)/B' + str(r + 6), PCT, "Nilai 5 pemasok teratas tiap pembeli / total nilai eligible"),
    ("Rata-rata rasio penetapan / HPS", "=AVERAGE(CleanRatio)", DEC4, "award_value_idr / tender_min_value_idr"),
    ("Tanggal publikasi placeholder (1970)", "=SUM(CleanPlaceholderPub)", INT, "Dipisah sebelum menghitung jeda publikasi → penetapan"),
]
for i, (lbl, fml, fmt, desc) in enumerate(kpi_rows, start=r + 2):
    ws.cell(i, 1, lbl)
    ws.cell(i, 2, fml).number_format = fmt
    ws.cell(i, 3, desc)
body(ws, r + 2, r + 1 + len(kpi_rows), 1, 3)
body(ws, r + 2, r + 1 + len(kpi_rows), 2, 2, OUT)
name("TotalAwards", ws, f"B{r+2}")
name("TotalEligVal", ws, f"B{r+6}")
r = r + 2 + len(kpi_rows) + 1

# B. Monthly trend
months = pd.read_csv(analysis / "monthly.csv").month_start
ws.cell(r, 1, "B. Tren bulanan 2023").font = BOLD
header(ws, r + 1, 1, ["Bulan", "Penetapan", "Porsi penetapan", "Nilai eligible (IDR)", "Porsi nilai", "Rata-rata rasio/HPS", "Placeholder 1970"])
for i, m_str in enumerate(months, start=r + 2):
    ws.cell(i, 1, iso(m_str)).number_format = "mmm yyyy"
    ws.cell(i, 2, f"=COUNTIFS(CleanMonth,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalAwards").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanEligVal,CleanMonth,A{i})").number_format = IDR
    ws.cell(i, 5, f"=D{i}/TotalEligVal").number_format = PCT
    ws.cell(i, 6, f"=AVERAGEIFS(CleanRatio,CleanMonth,A{i})").number_format = DEC4
    ws.cell(i, 7, f"=SUMIFS(CleanPlaceholderPub,CleanMonth,A{i})").number_format = INT
body(ws, r + 2, r + 13, 1, 7)
body(ws, r + 2, r + 13, 2, 7, OUT)
r += 15

# C. Category & Subcategory
def grouped_val(r_start, title, labels, crit_range, col_head):
    ws.cell(r_start, 1, title).font = BOLD
    header(ws, r_start + 1, 1, [col_head, "Penetapan", "Porsi penetapan", "Nilai eligible (IDR)", "Porsi nilai", "Nilai Top-5 pembeli (IDR)", "Pangsa Top-5"])
    for idx, lbl in enumerate(labels, start=r_start + 2):
        ws.cell(idx, 1, lbl)
        ws.cell(idx, 2, f"=COUNTIFS({crit_range},A{idx})").number_format = INT
        ws.cell(idx, 3, f"=B{idx}/TotalAwards").number_format = PCT
        ws.cell(idx, 4, f"=SUMIFS(CleanEligVal,{crit_range},A{idx})").number_format = IDR
        ws.cell(idx, 5, f"=D{idx}/TotalEligVal").number_format = PCT
        ws.cell(idx, 6, f"=SUMIFS(CleanEligVal,{crit_range},A{idx},CleanInTop5,1)").number_format = IDR
        ws.cell(idx, 7, f'=IF(D{idx}=0,"",F{idx}/D{idx})').number_format = PCT
    last_r = r_start + 1 + len(labels)
    body(ws, r_start + 2, last_r, 1, 7)
    body(ws, r_start + 2, last_r, 2, 7, OUT)
    return last_r + 2


r = grouped_val(r, "C. Kategori pengadaan", ["Barang", "Jasa"], "CleanCategory", "Kategori")
r = grouped_val(r, "D. Subkategori pengadaan", ["Barang", "Jasa Konsultansi", "Jasa Lainnya"], "CleanSubcategory", "Subkategori")
btypes = list(pd.read_csv(analysis / "buyer_type.csv")["buyer_type"])
r = grouped_val(r, "E. Tipe pembeli", btypes, "CleanBuyerType", "Tipe pembeli")

# F. Top 15 buyers by eligible value
bc = pd.read_csv(analysis / "buyer_concentration.csv")
ws.cell(r, 1, "F. 15 pembeli dengan nilai penetapan eligible terbesar (volume ≠ konsentrasi)").font = BOLD
header(ws, r + 1, 1, ["Pembeli", "Penetapan", "Nilai eligible (IDR)", "Porsi nilai", "Pangsa Top-5", "HHI (SQL)", "Kelas HHI"])
for idx, row_b in enumerate(bc.head(15).itertuples(index=False), start=r + 2):
    ws.cell(idx, 1, row_b.buyer_name)
    ws.cell(idx, 2, f"=COUNTIFS(CleanBuyerName,A{idx},CleanEligible,1)").number_format = INT
    ws.cell(idx, 3, f"=SUMIFS(CleanEligVal,CleanBuyerName,A{idx})").number_format = IDR
    ws.cell(idx, 4, f"=C{idx}/TotalEligVal").number_format = PCT
    ws.cell(idx, 5, f"=SUMIFS(CleanEligVal,CleanBuyerName,A{idx},CleanInTop5,1)/C{idx}").number_format = PCT
    ws.cell(idx, 6, float(row_b.hhi)).number_format = DEC
    ws.cell(idx, 7, row_b.hhi_band)
last_r = r + 16
body(ws, r + 2, last_r, 1, 7)
body(ws, r + 2, last_r, 2, 5, OUT)
r = last_r + 2

# G. Exception table: High-concentration buyers (>=20 awards & >=Rp 100B, HHI >= 1500)
hc = pd.read_csv(analysis / "high_concentration_buyers.csv")
hc_top = hc.head(12)
ws.cell(r, 1, "G. Tabel pengecualian: pembeli bernilai ≥Rp100M (≥20 penetapan) diurutkan menurut HHI").font = BOLD
header(ws, r + 1, 1, ["Pembeli", "Tipe", "Penetapan", "Nilai eligible (IDR)", "Pangsa Top-5", "HHI (SQL)", "Top-1 = 1 paket (%)"])
for idx, row_h in enumerate(hc_top.itertuples(index=False), start=r + 2):
    ws.cell(idx, 1, row_h.buyer_name)
    ws.cell(idx, 2, row_h.buyer_type)
    ws.cell(idx, 3, f"=COUNTIFS(CleanBuyerName,A{idx},CleanEligible,1)").number_format = INT
    ws.cell(idx, 4, f"=SUMIFS(CleanEligVal,CleanBuyerName,A{idx})").number_format = IDR
    ws.cell(idx, 5, f"=SUMIFS(CleanEligVal,CleanBuyerName,A{idx},CleanInTop5,1)/D{idx}").number_format = PCT
    c_hhi = ws.cell(idx, 6, float(row_h.hhi))
    c_hhi.number_format = DEC
    ws.cell(idx, 7, float(row_h.top1_single_award_pct) / 100.0).number_format = PCT
last_r = r + 1 + len(hc_top)
body(ws, r + 2, last_r, 1, 7)
body(ws, r + 2, last_r, 3, 5, OUT)
for idx in range(r + 2, r + 2 + int((hc_top["hhi"] >= 2500).sum())):
    ws.cell(idx, 6).font = WARN
r = last_r + 2

# H. Sensitivity check: with vs without largest single award
sens = pd.read_csv(analysis / "sensitivity_ex_max_award.csv")
ws.cell(r, 1, "H. Uji sensitivitas: HHI sebelum vs sesudah mengeluarkan 1 paket terbesar tiap pembeli (SQL)").font = BOLD
header(ws, r + 1, 1, ["Pembeli", "HHI penuh", "HHI tanpa paket terbesar", "Selisih HHI", "Top-5 penuh", "Top-5 tanpa paket terbesar", "Pola"])
for idx, s_row in enumerate(sens.itertuples(index=False), start=r + 2):
    ws.cell(idx, 1, s_row.buyer_name)
    ws.cell(idx, 2, float(s_row.hhi)).number_format = DEC
    ws.cell(idx, 3, float(s_row.ex_hhi)).number_format = DEC
    ws.cell(idx, 4, f"=C{idx}-B{idx}").number_format = DEC
    ws.cell(idx, 5, float(s_row.top5_pct) / 100.0).number_format = PCT
    ws.cell(idx, 6, float(s_row.ex_top5_pct) / 100.0).number_format = PCT
    if s_row.hhi >= 2500 and s_row.ex_hhi < 1500:
        pola = "Didorong 1 paket tunggal"
    elif s_row.ex_hhi >= 2500:
        pola = "Struktural (tetap tinggi)"
    elif s_row.buyer_id == "K18":
        pola = "Multi-paket bernilai besar"
    else:
        pola = "Tersebar / rendah"
    ws.cell(idx, 7, pola)
last_r = r + 1 + len(sens)
body(ws, r + 2, last_r, 1, 7)
body(ws, r + 2, last_r, 4, 4, OUT)

widths(ws, {"A": 48, "B": 18, "C": 22, "D": 22, "E": 15, "F": 20, "G": 26})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu (rekonsiliasi PostgreSQL ↔ Sheets) dan kamus data"
ws["A1"].font = TITLE

checks = [
    ("Baris penetapan bersih = SQL", int(kpi.total_awards), "=COUNTA(CleanOcid)", INT),
    ("Baris fakta award = SQL", int(kpi.total_awards), "=COUNTA(FactAwardOcid)", INT),
    ("Penetapan eligible konsentrasi = SQL", int(kpi.eligible_awards), "=SUM(CleanEligible)", INT),
    ("Penetapan multi-pemasok = SQL", int(kpi.multi_supplier_awards), "=SUM(CleanMultiSup)", INT),
    ("Penetapan tanpa buyer_id = SQL", int(kpi.missing_buyer_awards), '=COUNTIF(CleanBuyerId,"")', INT),
    ("Tanggal publikasi placeholder 1970 = SQL", int(kpi.placeholder_pub_dates), "=SUM(CleanPlaceholderPub)", INT),
    ("Total nilai penetapan (IDR) = SQL", float(kpi.total_value_idr), "=SUM(CleanAwardVal)", IDR),
    ("Total nilai eligible (IDR) = SQL", float(kpi.eligible_value_idr), "=SUM(CleanEligVal)", IDR),
    ("Total nilai di 07_FACT_AWARD = SQL", float(kpi.total_value_idr), "=SUM(FactAwardVal)", IDR),
    ("Jumlah pembeli unik = SQL", int(kpi.buyers), "=COUNTA(BuyerId)", INT),
    ("Pembeli tanpa penetapan (yatim)", 0, "=COUNTIF(BuyerAwards,0)", INT),
    ("Jumlah pemasok kanonis = SQL", int(kpi.canonical_suppliers), "=COUNTA(SupplierCode)", INT),
    ("Baris award_supplier (05_2NF) = SQL", 19595, "=COUNTA(AwardSupLink)", INT),
    ("Jumlah penetapan per kategori = total", int(kpi.total_awards), "=SUM(ProcurementCategoryAwards)", INT),
    ("Jeda publikasi → penetapan negatif", 0, '=COUNTIF(CleanDaysLag,"<0")', INT),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL (schema p04) ↔ Spreadsheet"
ws["A3"].font = BOLD
header(ws, 4, 1, ["Kontrol", "Nilai SQL", "Hitung ulang di Sheets", "Selisih", "Status"])
for i, (lbl, expected, fml, fmt) in enumerate(checks, start=5):
    ws.cell(i, 1, lbl)
    ws.cell(i, 2, expected).number_format = fmt
    ws.cell(i, 3, fml).number_format = fmt
    ws.cell(i, 4, f"=ROUND(C{i}-B{i},2)").number_format = fmt
    ws.cell(i, 5, f'=IF(ABS(D{i})<0.01,"OK","CEK")')
last_c = 4 + len(checks)
body(ws, 5, last_c, 1, 5)
body(ws, 5, last_c, 3, 5, OUT)

r = last_c + 2
dictionary = [
    ("ocid", "text", "main.ocid", "Pengenal unik proses pengadaan OCDS", "0"),
    ("award_id", "text", "awards.id", "Pengenal unik penetapan (1:1 dgn ocid di lingkup ini)", "0"),
    ("award_date", "date", "awards.date", "Tanggal penetapan pemenang (YYYY-MM-DD, 2023)", "0"),
    ("month_start / quarter_label", "date / text", "turunan", "Awal bulan dan kuartal (Q1–Q4) dari award_date", "0"),
    ("buyer_id", "text", "main.buyer_id", "Kode pembeli pemerintah (LPSE/ICW); NULL jika kosong", "3"),
    ("buyer_name", "text", "main.buyer_name", "Nama instansi pembeli; 343 baris kosong dipulihkan via buyer_id", "3 → Tidak tercatat"),
    ("buyer_type", "text", "turunan", "Tipe instansi dari prefiks buyer_id (K, L, D, I, B, P, N)", "3 → Tidak tercatat"),
    ("procuring_entity_name", "text", "main.tender_procuringEntity_name", "Unit LPSE pelaksana; typo PE 25 diseragamkan (172 baris)", "0"),
    ("category / subcategory", "text", "main.tender_main/additional*", "Barang, Jasa Konsultansi, Jasa Lainnya", "0"),
    ("supplier_code", "text", "anonimisasi", "Kode pemasok kanonis SUP-00001..06654 atau MULTI_SUPPLIER (tanpa nama privat)", "0"),
    ("award_value_idr", "numeric(18,2)", "awards.value_amount", "Nilai penetapan dalam Rupiah (bukan realisasi pembayaran)", "0"),
    ("tender_min_value_idr", "numeric(18,2)", "main.tender_minValue_amount", "Nilai pagu/HPS tender dalam Rupiah", "0"),
    ("award_to_min_ratio", "numeric", "turunan", "award_value_idr / tender_min_value_idr", "0"),
    ("supplier_count", "smallint", "turunan", "Jumlah pemasok kanonis pada penetapan (1 atau 2)", "0"),
    ("eligible_concentration_flag", "0/1", "turunan", "1 jika 1 pemasok dan buyer_id tersedia (19.590 baris = 99,98%)", "0"),
    ("multi_supplier_flag", "0/1", "turunan", "1 jika penetapan memiliki >1 pemasok (1 baris: KPK L30)", "0"),
    ("placeholder_pub_date_flag", "0/1", "turunan", "1 jika tender_datePublished tahun 1970 (48 baris)", "0"),
    ("days_pub_to_award", "integer", "turunan", "Selisih hari award_date − tender_date_published; NULL bila placeholder", "48"),
    ("eligible_value_idr", "numeric(18,2)", "turunan", "award_value_idr jika eligible_concentration_flag=1, selain itu 0", "0"),
    ("in_buyer_top5_flag", "0/1", "turunan (tahunan)", "1 jika pemasok termasuk 5 besar nilai eligible 2023 pada pembeli tsb", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber ICW/OCDS", "Definisi", "Null"])
for i, vals in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 38, "B": 22, "C": 28, "D": 56, "E": 18})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "04 · Ketergantungan Pemasok Pengadaan Barang & Jasa | ICW/OCDS 2023"
ws["A1"].font = TITLE
readme = [
    ("Pertanyaan bisnis", "Pada pembeli mana konsentrasi nilai penetapan pemasok perlu ditinjau?"),
    ("Kelas data", "Observasi (bukan simulasi). Sumber: Indonesia Corruption Watch (opentender.net) via Open Contracting Partnership Registry (publication/101), arsip 2023."),
    ("Lisensi & privasi", "ODbL 1.0 (atribusi & berbagi serupa). Seluruh nama pemasok privat dan judul paket dihapus/dianonimkan menjadi SUP-00001..SUP-06654."),
    ("Lingkup & alasan", "19.594 penetapan kategori Barang & Jasa Non-Konstruksi (2023, IDR, Rp71,60T). Konstruksi (works, 56.025 baris) dan tender planning tanpa award (58.227 baris) dikecualikan agar grain per-penetapan masuk batas Google Sheets (<=60.000 baris, <=2 juta sel) dan relevan dengan belanja barang/jasa berulang."),
    ("Cakupan konsentrasi", "19.590 dari 19.594 penetapan eligible (99,98%; Rp71,59T). Dikecualikan: 1 penetapan multi-pemasok (Rp10,84M) dan 3 tanpa buyer_id (Rp1,93M)."),
    ("Bukan pembayaran", "Nilai adalah nilai penetapan (award), bukan realisasi kontrak, pembayaran, atau kinerja pengiriman/SLA."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)

r = 5 + len(readme)
ws.cell(r, 1, "Navigasi 10 tab").font = BOLD
tabs = [
    ("01_RAW_DATA", "Nilai asli lingkup barang & jasa (pemasok anonim), ditandai warna masalah", len(raw)),
    ("02_CLEAN_DATA", "Satu tabel datar bersih + rumus/flag untuk sumber Looker Studio", len(mart)),
    ("03_CLEANING_LOG", "Log perubahan before → after per aturan (C1–C7) dengan contoh OCID asli", None),
    ("04_1NF", "Pecah sel multi-pemasok menjadi baris atomik (ocid, award_id, supplier_code)", len(links)),
    ("05_2NF", "Pisah dependensi parsial + tabel penghubung award_supplier", len(links)),
    ("06_3NF", "7 tabel referensi/entitas tanpa dependensi transitif", sum(model_counts.values())),
    ("07_FACT_AWARD", "Tabel fakta penetapan dengan FK ke entitas 3NF", len(fact_df)),
    ("08_PIVOT_ANALYSIS", "Ringkasan COUNTIFS/SUMIFS, tabel pengecualian HHI, uji sensitivitas", None),
    ("09_QA_DICTIONARY", "Rekonsiliasi PostgreSQL ↔ Sheets (status OK) dan kamus data", None),
]
header(ws, r + 1, 1, ["Tab", "Isi", "Baris data"])
for i, (t, d, nrows) in enumerate(tabs, start=r + 2):
    ws.cell(i, 1, t)
    ws.cell(i, 2, d).alignment = WRAP
    if nrows is not None:
        ws.cell(i, 3, nrows).number_format = INT
body(ws, r + 2, r + 1 + len(tabs), 1, 3)
widths(ws, {"A": 24, "B": 92, "C": 14})

for sheet in wb:
    sheet.sheet_view.showGridLines = False
for label, ref in names.items():
    wb.defined_names[label] = DefinedName(label, attr_text=ref)

out = root / "03-spreadsheet/ICW-OCDS-2023.xlsx"
wb.save(out)
print(out, [s.title for s in wb], len(names), "named ranges", f"{out.stat().st_size/1e6:.2f} MB")
