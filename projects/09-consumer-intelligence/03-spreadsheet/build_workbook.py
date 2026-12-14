"""Build the 7-tab Project 09 workbook from the clean CSV and PostgreSQL exports.

Formulas use relative references and named ranges only (no $, no sheet!refs)."""
from datetime import date
import re
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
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
SUB = PatternFill("solid", fgColor=PALE)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, PCT, DAY = "#,##0", "0.0%", "yyyy-mm-dd"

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


def table(ws, r, c, title, frame, note=None, formula_cols=None):
    """Write a titled table; returns (first_data_row, last_data_row)."""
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


# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(root / "02-data/complaints_raw_public.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
ws_raw.auto_filter.ref = f"A1:{col(raw.shape[1])}{len(raw) + 1}"
widths(ws_raw, {col(i + 1): w for i, w in enumerate([22, 26, 30, 30, 34, 30, 30, 9, 18, 12, 22, 30, 10, 12])})

# -------------------------------------------------------------- 02_CLEAN_DATA
clean = pd.read_csv(root / "02-data/complaints_clean.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = ["complaint_id", "date_received", "month_start", "product", "sub_product", "issue", "sub_issue",
        "company", "state", "state_name", "census_region", "submitted_via", "company_response",
        "timely_response", "tags", "date_sent_to_company", "late_flag", "monetary_relief_flag",
        "any_relief_flag", "older_american_flag", "servicemember_flag", "days_to_company"]
ws.append(cols)
iso = date.fromisoformat
for i, r in enumerate(clean.itertuples(index=False), start=2):
    ws.append([int(r.complaint_id), iso(r.date_received), f"=DATE(YEAR(B{i}),MONTH(B{i}),1)",
               r.product, r.sub_product, r.issue, r.sub_issue or None, r.company, r.state or None,
               f'=IF(I{i}="","Not provided",VLOOKUP(I{i},StateLookup,2,FALSE))',
               f'=IF(I{i}="","Not provided",VLOOKUP(I{i},StateLookup,3,FALSE))',
               r.submitted_via, r.company_response, r.timely_response, r.tags or None,
               iso(r.date_sent_to_company), f'=IF(N{i}="No",1,0)',
               f"=VLOOKUP(M{i},ResponseLookup,2,FALSE)", f"=VLOOKUP(M{i},ResponseLookup,3,FALSE)",
               f'=IF(ISNUMBER(SEARCH("Older American",O{i})),1,0)',
               f'=IF(ISNUMBER(SEARCH("Servicemember",O{i})),1,0)', f"=P{i}-B{i}"])
n = len(clean) + 1
header(ws, 1, 1, cols)
for letter in "BCP":
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=ord(letter) - 64, max_col=ord(letter) - 64):
        cell.number_format = DAY
ws.auto_filter.ref = f"A1:V{n}"
widths(ws, {col(i + 1): w for i, w in enumerate(
    [12, 12, 12, 30, 30, 34, 30, 30, 7, 20, 13, 12, 28, 10, 26, 12, 9, 11, 9, 11, 11, 9])})
for label, letter in {"CleanComplaintId": "A", "CleanMonth": "C", "CleanProduct": "D",
                      "CleanSubProduct": "E", "CleanIssue": "F", "CleanCompany": "H",
                      "CleanState": "I", "CleanRegion": "K", "CleanChannel": "L",
                      "CleanResponse": "M", "CleanTimely": "N", "CleanLate": "Q",
                      "CleanMonetary": "R", "CleanRelief": "S", "CleanOlder": "T",
                      "CleanService": "U", "CleanDays": "V"}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# --------------------------------------------------------------- 03_3NF_MODEL
ws = wb.create_sheet("03_3NF_MODEL")
ws["A1"] = "Entitas 3NF hasil dekomposisi 02_CLEAN_DATA (ekspor PostgreSQL skema p09)"
ws["A1"].font = TITLE
ws["A2"] = ("Kolom 'complaints' dihitung ulang dengan COUNTIF dari 02_CLEAN_DATA. Nilai 0 berarti "
            "baris referensi yatim. Kunci primer selalu kolom pertama.")
ws["A2"].font = NOTE


def load(t):
    return pd.read_csv(model / f"{t}.csv", keep_default_na=False)


blocks = [
    ("product", "PK product_id", ["product_id", "product_name"], "CleanProduct", 2, "ProductName"),
    ("sub_product", "PK sub_product_id · FK product_id", ["sub_product_id", "product_id", "sub_product_name"],
     "CleanSubProduct", 3, "SubProductName"),
    ("issue", "PK issue_id", ["issue_id", "issue_name"], "CleanIssue", 2, "IssueName"),
    ("sub_issue", "PK sub_issue_id · FK issue_id", ["sub_issue_id", "issue_id", "sub_issue_name"], None, 3, None),
    ("channel", "PK channel_id", ["channel_id", "channel_name"], "CleanChannel", 2, "ChannelName"),
    ("company_response", "PK response_id · UK response_name",
     ["response_id", "response_name", "is_monetary_relief", "is_any_relief"], "CleanResponse", 2, None),
    ("tag", "PK tag_id", ["tag_id", "tag_name"], None, 2, None),
    ("public_response", "PK public_response_id", ["public_response_id", "public_response_text"], None, 2, None),
    ("state", "PK state_code", ["state_code", "state_name", "census_region"], "CleanState", 1, None),
    ("company", "PK company_id", ["company_id", "company_name"], "CleanCompany", 2, "CompanyName"),
]
c = 1
model_counts = {}
for t, note, fields, clean_range, key_offset, range_name in blocks:
    frame = load(t)[fields].copy()
    for f in ("is_monetary_relief", "is_any_relief"):
        if f in frame:
            frame[f] = frame[f].map({"t": 1, "f": 0, True: 1, False: 0, "True": 1, "False": 0})
    r0, r1 = table(ws, 4, c, t, frame, note)
    if clean_range:
        hc = c + len(fields)
        header(ws, r0 - 1, hc, ["complaints"])
        key = col(c + key_offset - 1)
        for r in range(r0, r1 + 1):
            ws.cell(r, hc, f"=COUNTIF({clean_range},{key}{r})").number_format = INT
        body(ws, r0, r1, hc, hc, OUT)
        name(f"{t.title().replace('_', '')}Complaints", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
        width_extra = 1
    else:
        width_extra = 0
    if range_name:
        name(range_name, ws, f"{col(c + key_offset - 1)}{r0}:{col(c + key_offset - 1)}{r1}")
    if t == "state":
        name("StateLookup", ws, f"{col(c)}{r0}:{col(c + 2)}{r1}")
    if t == "company_response":
        name("ResponseLookup", ws, f"{col(c + 1)}{r0}:{col(c + 3)}{r1}")
    model_counts[t] = len(frame)
    for j, f in enumerate(fields + (["complaints"] if width_extra else [])):
        long = f.endswith(("_name", "_text")) or f == "response_name"
        ws.column_dimensions[col(c + j)].width = 34 if long else 11
    c += len(fields) + width_extra + 1
    ws.column_dimensions[col(c - 1)].width = 3

# ---------------------------------------------------------- 04_FACT_COMPLAINT
ws = wb.create_sheet("04_FACT_COMPLAINT")
fact = load("complaint")
fact["timely_response"] = fact["timely_response"].map({True: "TRUE", False: "FALSE"})
ws.append(list(fact.columns) + [None, "complaint_id", "tag_id"])
tags = load("complaint_tag")
for i, values in enumerate(fact.itertuples(index=False)):
    row = [int(values[0]), iso(values[1]), iso(values[2])] + [
        None if v == "" else int(v) if str(v).lstrip("-").isdigit() else v for v in values[3:]]
    if i < len(tags):
        row += [None, int(tags.complaint_id[i]), int(tags.tag_id[i])]
    ws.append(row)
header(ws, 1, 1, list(fact.columns))
header(ws, 1, 14, ["complaint_id", "tag_id"])
for (b, cc) in ws.iter_rows(min_row=2, max_row=len(fact) + 1, min_col=2, max_col=3):
    b.number_format = cc.number_format = DAY
ws.auto_filter.ref = f"A1:L{len(fact) + 1}"
widths(ws, {col(i + 1): w for i, w in enumerate([13, 13, 13, 11, 13, 9, 12, 9, 10, 11, 13, 11, 3, 13, 8])})
name("FactComplaintId", ws, f"A2:A{len(fact) + 1}")
name("TagLinkId", ws, f"O2:O{len(tags) + 1}")

# ---------------------------------------------------------- 05_PIVOT_ANALYSIS
ws = wb.create_sheet("05_PIVOT_ANALYSIS")
ws["A1"] = "Analisis respons aduan pembayaran AS, CFPB 2024"
ws["A1"].font = TITLE
ws["A2"] = ("Semua angka dihitung dengan COUNTIFS/SUMIFS dari 02_CLEAN_DATA. Tingkat = komponen dijumlah "
            "lalu dibagi, bukan rata-rata persentase. Bandingkan dengan 06-analytics/analysis/*.csv.")
ws["A2"].font = NOTE


def kpi_block(r):
    ws.cell(r, 1, "A. Angka utama").font = BOLD
    header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
    rows = [("Total aduan", "=COUNTA(CleanComplaintId)", INT, "Baris aduan terbit 2024"),
            ("Respons tepat waktu", '=COUNTIF(CleanTimely,"Yes")', INT, "Timely response? = Yes"),
            ("Respons terlambat", "=SUM(CleanLate)", INT, "Timely response? = No"),
            ("Tingkat tepat waktu", f"=B{r+3}/B{r+2}", PCT, "Tepat waktu / total aduan"),
            ("Tingkat terlambat", f"=B{r+4}/B{r+2}", PCT, "Terlambat / total aduan"),
            ("Aduan dengan ganti rugi uang", "=SUM(CleanMonetary)", INT,
             "Jumlah aduan berstatus Closed with monetary relief. Bukan nilai uang."),
            ("Tingkat ganti rugi uang", f"=B{r+7}/B{r+2}", PCT, "Aduan ganti rugi uang / total aduan"),
            ("Perusahaan teradu", "=COUNTA(CompanyName)", INT, "Entitas di tabel company"),
            ("Produk / sub-produk", '=COUNTA(ProductName)&" / "&COUNTA(SubProductName)', None, "Kategori CFPB")]
    for i, (label, f, fmt, d) in enumerate(rows, start=r + 2):
        ws.cell(i, 1, label)
        ws.cell(i, 2, f).number_format = fmt or "General"
        ws.cell(i, 3, d)
    body(ws, r + 2, r + 1 + len(rows), 1, 3)
    body(ws, r + 2, r + 1 + len(rows), 2, 2, OUT)
    name("TotalComplaints", ws, f"B{r+2}")
    name("TotalLate", ws, f"B{r+4}")
    return r + 2 + len(rows) + 1


def grouped(r, title, question, labels, crit_range, extra=None, label_header="Kategori"):
    """Rows of label → complaints, share, late, late rate, monetary relief, monetary rate."""
    ws.cell(r, 1, title).font = BOLD
    ws.cell(r + 1, 1, question).font = NOTE
    heads = [label_header, "Aduan", "Porsi aduan", "Terlambat", "Tingkat terlambat",
             "Aduan ganti rugi uang", "Tingkat ganti rugi uang"]
    header(ws, r + 2, 1, heads)
    for i, label in enumerate(labels, start=r + 3):
        ws.cell(i, 1, label)
        ws.cell(i, 2, f"=COUNTIFS({crit_range},A{i})").number_format = INT
        ws.cell(i, 3, f"=B{i}/TotalComplaints").number_format = PCT
        ws.cell(i, 4, f"=SUMIFS(CleanLate,{crit_range},A{i})").number_format = INT
        ws.cell(i, 5, f"=IF(B{i}=0,\"\",D{i}/B{i})").number_format = PCT
        ws.cell(i, 6, f"=SUMIFS(CleanMonetary,{crit_range},A{i})").number_format = INT
        ws.cell(i, 7, f"=IF(B{i}=0,\"\",F{i}/B{i})").number_format = PCT
    last = r + 2 + len(labels)
    body(ws, r + 3, last, 1, 7)
    body(ws, r + 3, last, 2, 7, OUT)
    return last + 2


r = kpi_block(4)
months = pd.read_csv(analysis / "monthly.csv").month_start
ws.cell(r, 1, "B. Tren bulanan").font = BOLD
ws.cell(r + 1, 1, "Apakah keterlambatan naik di bulan tertentu, terlepas dari volume aduan?").font = NOTE
header(ws, r + 2, 1, ["Bulan", "Aduan", "Porsi aduan", "Terlambat", "Tingkat terlambat",
                      "Aduan ganti rugi uang", "Tingkat ganti rugi uang"])
for i, m in enumerate(months, start=r + 3):
    ws.cell(i, 1, iso(m)).number_format = "mmm yyyy"
    ws.cell(i, 2, f"=COUNTIFS(CleanMonth,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalComplaints").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanLate,CleanMonth,A{i})").number_format = INT
    ws.cell(i, 5, f"=IF(B{i}=0,\"\",D{i}/B{i})").number_format = PCT
    ws.cell(i, 6, f"=SUMIFS(CleanMonetary,CleanMonth,A{i})").number_format = INT
    ws.cell(i, 7, f"=IF(B{i}=0,\"\",F{i}/B{i})").number_format = PCT
body(ws, r + 3, r + 14, 1, 7)
body(ws, r + 3, r + 14, 2, 7, OUT)
r += 16

prod = pd.read_csv(analysis / "product.csv", keep_default_na=False)
r = grouped(r, "C. Produk", "Produk mana yang paling sering terlambat dan paling sering berujung ganti rugi uang?",
            list(prod[prod.sub_product == ""]["product"]), "CleanProduct", label_header="Produk")
r = grouped(r, "D. Sub-produk", "Di dalam produk, sub-produk mana yang menyumbang keterlambatan?",
            list(prod[prod.sub_product != ""].sort_values("complaints", ascending=False).sub_product),
            "CleanSubProduct", label_header="Sub-produk")

pareto = pd.read_csv(analysis / "issue_pareto.csv")
ws.cell(r, 1, "E. Pareto isu").font = BOLD
ws.cell(r + 1, 1, "Berapa isu yang menjelaskan 80% aduan, dan apakah isu terbanyak juga paling sering terlambat?").font = NOTE
header(ws, r + 2, 1, ["Isu", "Aduan", "Porsi aduan", "Porsi kumulatif", "Terlambat", "Tingkat terlambat",
                      "Aduan ganti rugi uang", "Tingkat ganti rugi uang"])
for k, label in enumerate(pareto.issue):
    i = r + 3 + k
    ws.cell(i, 1, label)
    ws.cell(i, 2, f"=COUNTIFS(CleanIssue,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalComplaints").number_format = PCT
    ws.cell(i, 4, f"=C{i}" if k == 0 else f"=D{i-1}+C{i}").number_format = PCT
    ws.cell(i, 5, f"=SUMIFS(CleanLate,CleanIssue,A{i})").number_format = INT
    ws.cell(i, 6, f"=IF(B{i}=0,\"\",E{i}/B{i})").number_format = PCT
    ws.cell(i, 7, f"=SUMIFS(CleanMonetary,CleanIssue,A{i})").number_format = INT
    ws.cell(i, 8, f"=IF(B{i}=0,\"\",G{i}/B{i})").number_format = PCT
last = r + 2 + len(pareto)
body(ws, r + 3, last, 1, 8)
body(ws, r + 3, last, 2, 8, OUT)
r = last + 2

company = pd.read_csv(analysis / "company.csv")
r = grouped(r, "F. 15 perusahaan dengan aduan terbanyak",
            "Volume aduan bukan ukuran kinerja tanpa jumlah nasabah. Bandingkan tingkat, bukan jumlah.",
            list(company.company.head(15)), "CleanCompany", label_header="Perusahaan")

late_top = company.sort_values(["late", "complaints"], ascending=False).head(8)
ws.cell(r, 1, "G. Konsentrasi keterlambatan").font = BOLD
ws.cell(r + 1, 1, "Apakah keterlambatan tersebar merata atau terkumpul pada sedikit perusahaan?").font = NOTE
header(ws, r + 2, 1, ["Perusahaan", "Terlambat", "Porsi seluruh keterlambatan", "Porsi kumulatif",
                      "Aduan", "Tingkat terlambat"])
for k, label in enumerate(late_top.company):
    i = r + 3 + k
    ws.cell(i, 1, label)
    ws.cell(i, 2, f"=SUMIFS(CleanLate,CleanCompany,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalLate").number_format = PCT
    ws.cell(i, 4, f"=C{i}" if k == 0 else f"=D{i-1}+C{i}").number_format = PCT
    ws.cell(i, 5, f"=COUNTIFS(CleanCompany,A{i})").number_format = INT
    ws.cell(i, 6, f"=IF(E{i}=0,\"\",B{i}/E{i})").number_format = PCT
last = r + 2 + len(late_top)
body(ws, r + 3, last, 1, 6)
body(ws, r + 3, last, 2, 6, OUT)
r = last + 2

ws.cell(r, 1, "H. Tingkat terlambat per produk dan kuartal").font = BOLD
ws.cell(r + 1, 1, "Kapan lonjakan keterlambatan kartu prabayar terjadi, dan siapa penyumbangnya?").font = NOTE
header(ws, r + 2, 1, ["Produk / perusahaan", "Q1", "Q2", "Q3", "Q4"])
quarters = [(1, 3), (4, 6), (7, 9), (10, 12)]
row_specs = [("Money transfer, virtual currency, or money service", "CleanProduct", None),
             ("Prepaid card", "CleanProduct", None),
             ("Prepaid card tanpa Incomm Holdings Inc.", "CleanProduct", "Incomm Holdings Inc."),
             ("Incomm Holdings Inc.", "CleanCompany", None)]
for k, (label, rng, exclude) in enumerate(row_specs):
    i = r + 3 + k
    ws.cell(i, 1, label)
    for q, (m0, m1) in enumerate(quarters):
        window = f'CleanMonth,">="&DATE(2024,{m0},1),CleanMonth,"<="&DATE(2024,{m1},1)'
        crit = f'CleanProduct,"Prepaid card",CleanCompany,"<>{exclude}"' if exclude else f"{rng},A{i}"
        ws.cell(i, 2 + q, f"=SUMIFS(CleanLate,{crit},{window})/COUNTIFS({crit},{window})").number_format = PCT
body(ws, r + 3, r + 6, 1, 5)
body(ws, r + 3, r + 6, 2, 5, OUT)
r += 9

regions = pd.read_csv(analysis / "region.csv").census_region
r = grouped(r, "I. Wilayah sensus", "State diisi konsumen. 965 aduan tanpa state dicatat sebagai Not provided.",
            list(regions), "CleanRegion", label_header="Wilayah")
r = grouped(r, "J. Kanal pengajuan", "Kanal pengajuan aduan ke CFPB.",
            ["Web", "Phone", "Referral", "Postal mail"], "CleanChannel", label_header="Kanal")
r = grouped(r, "K. Respons perusahaan", "Untimely response hanya 59 aduan; 823 aduan bertanda terlambat.",
            ["Closed with explanation", "Closed with monetary relief", "Closed with non-monetary relief",
             "Untimely response"], "CleanResponse", label_header="Respons perusahaan")
widths(ws, {"A": 46, "B": 12, "C": 13, "D": 13, "E": 13, "F": 15, "G": 15, "H": 15})
pivot_col = 10  # native Google Sheets pivot (company × product) is added at J4 after import.

# ---------------------------------------------------------- 06_QA_DICTIONARY
ws = wb.create_sheet("06_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu, kamus data dan catatan normalisasi"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris aduan bersih = SQL", int(kpi.complaints), "=COUNTA(CleanComplaintId)"),
    ("Baris fakta complaint = SQL", int(kpi.complaints), "=COUNTA(FactComplaintId)"),
    ("Respons terlambat", int(kpi.late), "=SUM(CleanLate)"),
    ("Respons tepat waktu", int(kpi.timely), '=COUNTIF(CleanTimely,"Yes")'),
    ("Aduan dengan ganti rugi uang", int(kpi.monetary_relief), "=SUM(CleanMonetary)"),
    ("Aduan dengan ganti rugi apa pun", 4152, "=SUM(CleanRelief)"),
    ("Tag Older American", 2354, "=SUM(CleanOlder)"),
    ("Tag Servicemember", 1957, "=SUM(CleanService)"),
    ("Baris complaint_tag", 4311, "=COUNTA(TagLinkId)"),
    ("Perusahaan", int(kpi.companies), "=COUNTA(CompanyName)"),
    ("Perusahaan tanpa aduan (yatim)", 0, "=COUNTIF(CompanyComplaints,0)"),
    ("Sub-produk tanpa aduan (yatim)", 0, "=COUNTIF(SubProductComplaints,0)"),
    ("Jumlah aduan per produk = total", int(kpi.complaints), "=SUM(ProductComplaints)"),
    ("Jumlah aduan per kanal = total", int(kpi.complaints), "=SUM(ChannelComplaints)"),
    ("Hari ke perusahaan negatif", 0, '=COUNTIF(CleanDays,"<0")'),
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
    ("complaint_id", "bigint", "Complaint ID", "Pengenal unik aduan dari CFPB", "0"),
    ("date_received", "date", "Date received", "Tanggal CFPB menerima aduan (UTC)", "0"),
    ("month_start", "date", "turunan", "Awal bulan date_received", "0"),
    ("product / sub_product", "text", "Product / Sub-product", "Kategori produk CFPB; sub-produk menentukan produk", "0"),
    ("issue / sub_issue", "text", "Issue / Sub-issue", "Kategori masalah; sub-isu opsional", "0 / 17.371"),
    ("company", "text", "Company", "Nama perusahaan yang diadukan", "0"),
    ("state", "char(2)", "State", "Kode negara bagian dari konsumen; UM dinormalisasi", "965"),
    ("state_name / census_region", "text", "referensi", "Dari 02-data/reference/state.csv (US Census Bureau)", "965 → Not provided"),
    ("submitted_via", "text", "Submitted via", "Kanal pengajuan", "0"),
    ("company_response", "text", "Company response to consumer", "Status penutupan oleh perusahaan", "0"),
    ("company_public_response", "text", "Company public response", "Pernyataan publik opsional; di 3NF dan raw", "17.780"),
    ("timely_response", "text", "Timely response?", "Yes/No menurut CFPB", "0"),
    ("tags", "text", "Tags", "Older American dan/atau Servicemember", "19.201"),
    ("date_sent_to_company", "date", "Date sent to company", "Tanggal CFPB meneruskan aduan", "0"),
    ("late_flag", "0/1", "turunan", "1 jika timely_response = No", "0"),
    ("monetary_relief_flag", "0/1", "turunan", "1 jika Closed with monetary relief. Hitungan, bukan uang", "0"),
    ("any_relief_flag", "0/1", "turunan", "1 jika ganti rugi uang atau non-uang", "0"),
    ("older_american_flag / servicemember_flag", "0/1", "turunan", "1 jika tag memuat label tersebut", "0"),
    ("days_to_company", "integer", "turunan", "Hari kalender dari diterima ke diteruskan. Bukan lama respons", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber CFPB", "Definisi", "Null"])
for i, values in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
r += len(dictionary) + 3

normal = [
    ("1NF", "Tags berisi dua label dalam satu sel ('Older American, Servicemember', 438 aduan).",
     "Dipisah ke complaint_tag (complaint_id, tag_id): 4.311 baris. Semua kolom lain atomik."),
    ("2NF", "Kunci complaint_id tunggal, jadi tidak ada dependensi parsial pada complaint. "
     "complaint_tag hanya berisi kunci komposit.", "Tidak ada atribut non-kunci di complaint_tag."),
    ("3NF", "sub_product → product (12 → 2, 0 pelanggaran); sub_issue → issue (19 → 21, 0 pelanggaran); "
     "state → state_name, census_region; company_response → is_monetary_relief, is_any_relief.",
     "Atribut transitif dipindah ke sub_product, sub_issue, state dan company_response. "
     "complaint hanya menyimpan FK."),
    ("Bukan dependensi", "issue ↛ product: 'Unexpected or other fees' muncul di dua produk. "
     "company ↛ product, company ↛ state.", "Tidak dibuat relasi issue → product."),
    ("Nullable FK", "sub_issue_id (17.371 null), state_code (965), public_response_id (17.780).",
     "Opsionalitas 0..1 di ERD. Tidak diimputasi."),
    ("Lossless", "reporting_mart direkonstruksi ke staging dengan EXCEPT ALL dua arah.", "0 selisih (validation_queries.sql)."),
]
ws.cell(r, 1, "C. Normalisasi dan dependensi fungsional").font = BOLD
header(ws, r + 1, 1, ["Tahap", "Bukti dari data", "Keputusan"])
for i, values in enumerate(normal, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(normal), 1, 3)
r += len(normal) + 3

log = pd.read_csv(root / "02-data/cleaning_log.csv")
ws.cell(r, 1, "D. Log pembersihan").font = BOLD
header(ws, r + 1, 1, ["Aturan", "Kolom", "Baris terdampak", "Tindakan"])
for i, values in enumerate(log.itertuples(index=False), start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(log), 1, 4)
widths(ws, {"A": 34, "B": 52, "C": 52, "D": 46, "E": 14})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "09 · Respons aduan pembayaran AS | CFPB 2024"
ws["A1"].font = TITLE
readme = [
    ("Pertanyaan bisnis", "Di produk, isu dan perusahaan mana respons aduan pembayaran paling sering terlambat, "
     "dan seberapa sering aduan berakhir dengan ganti rugi uang?"),
    ("Sumber", "CFPB Consumer Complaint Database, ekstrak 14 Des 2026, lisensi CC0. "
     "https://www.consumerfinance.gov/data-research/consumer-complaints/"),
    ("Cakupan", "Amerika Serikat · Date received 1 Jan–31 Des 2024 · Product: Money transfer, virtual currency, "
     "or money service; Prepaid card"),
    ("Grain", "Satu baris = satu aduan terbit (Complaint ID). 23.074 baris, 23.074 ID unik."),
    ("Bukan", "Bukan jumlah nasabah atau tingkat kegagalan produk; tidak ada penyebut nasabah atau transaksi. "
     "Narasi aduan tidak dipakai. Kode ZIP tidak dipublikasikan."),
    ("Ganti rugi uang", "Jumlah aduan berstatus Closed with monetary relief. Bukan nilai uang."),
    ("Terlambat", "Timely response? = No menurut CFPB. Tidak ada informasi jam atau hari keterlambatan."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)
r = 5 + len(readme)
ws.cell(r, 1, "Navigasi").font = BOLD
tabs = [
    ("01_RAW_DATA", "Nilai asli CFPB tanpa ZIP code. Tidak diubah.", len(raw)),
    ("02_CLEAN_DATA", "Satu baris per aduan; 9 kolom rumus (bulan, wilayah, flag, hari).", len(clean)),
    ("03_3NF_MODEL", "10 tabel entitas dengan hitungan aduan berbasis COUNTIF.", sum(model_counts.values())),
    ("04_FACT_COMPLAINT", "Tabel complaint (FK) dan complaint_tag dari PostgreSQL.", len(fact)),
    ("05_PIVOT_ANALYSIS", "11 ringkasan COUNTIFS/SUMIFS + pivot perusahaan × produk.", None),
    ("06_QA_DICTIONARY", "Rekonsiliasi, kamus data, normalisasi, log pembersihan.", None),
]
header(ws, r + 1, 1, ["Tab", "Isi", "Baris data"])
for i, (t, d, nrows) in enumerate(tabs, start=r + 2):
    ws.cell(i, 1, t)
    ws.cell(i, 2, d).alignment = WRAP
    if nrows is not None:
        ws.cell(i, 3, nrows).number_format = INT
body(ws, r + 2, r + 1 + len(tabs), 1, 3)
ws.cell(r + 3 + len(tabs), 1, "Warna: navy = judul, teal = hasil rumus, amber = pengecualian.").font = NOTE
widths(ws, {"A": 22, "B": 100, "C": 12})

for sheet in wb:
    sheet.sheet_view.showGridLines = False
for label, ref in names.items():
    wb.defined_names[label] = DefinedName(label, attr_text=ref)
out = root / "03-spreadsheet/CFPB-2024.xlsx"
wb.save(out)
print(out, [s.title for s in wb], len(names), "named ranges")
