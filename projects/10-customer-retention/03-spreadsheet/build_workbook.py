"""Build the 10-tab Project 10 workbook from clean/raw CSVs and PostgreSQL exports.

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
data = root / "02-data"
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
INT, DEC, GBP, PCT, DAY = "#,##0", "0.00", "£#,##0.00", "0.0%", "yyyy-mm-dd"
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
    ws.column_dimensions[col(c)].width = 16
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


iso = date.fromisoformat

# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(data / "invoices_raw_public.csv", dtype={"InvoiceNo": str, "CustomerID": str, "Country": str},
                  keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for r in raw.itertuples(index=False):
    ws_raw.append([
        r.InvoiceNo,
        int(r.CustomerID) if r.CustomerID else None,
        r.Country,
        r.FirstInvoiceDate,
        int(r.LineCount),
        int(r.DistinctSKU),
        int(r.MinQuantity),
        float(r.MinUnitPrice),
        float(r.GrossRevenue),
        int(r.TimestampCount),
    ])
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:J{nr}"
widths(ws_raw, {"A": 12, "B": 12, "C": 22, "D": 20, "E": 11, "F": 12, "G": 12, "H": 13, "I": 14, "J": 15})
mark(ws_raw, f"B2:B{nr}", 'B2=""', YELLOW)
mark(ws_raw, f"A2:A{nr}", 'OR(LEFT(A2,1)="C",LEFT(A2,1)="A")', ORANGE)
mark(ws_raw, f"G2:H{nr}", "G2<=0", ORANGE)
mark(ws_raw, f"E2:E{nr}", "E2>F2", BLUE)
mark(ws_raw, f"J2:J{nr}", "J2>1", BLUE)
legend(ws_raw, 1, 12, [
    (YELLOW, "(kosong)", "CustomerID NULL (3.710 invoice) → dikeluarkan di C3"),
    (ORANGE, "C536379 / <=0", "Pembatalan C*, penyesuaian A*, atau qty/harga <=0 → C1/C2/C5"),
    (BLUE, "Line > SKU / >1 ts", "SKU berulang (2.864) atau >1 cap waktu (43) → kunci line_id di 1NF"),
])
for label, letter in {
    "RawInvoiceNo": "A", "RawCustomerId": "B", "RawLineCount": "E",
    "RawDistinctSku": "F", "RawMinQty": "G", "RawMinPrice": "H", "RawTimestampCnt": "J",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
mart = pd.read_csv(root / "06-analytics/reporting_mart.csv", dtype={"invoice_no": str})
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "invoice_no", "invoice_date", "order_month", "customer_id", "cohort_month",
    "cohort_label", "cohort_status", "country", "region_group", "first_order_tier",
    "rfm_segment", "invoice_seq", "month_offset", "line_item_count", "distinct_sku_count",
    "total_quantity", "revenue_gbp", "is_first_invoice_flag", "mature_cohort_customer_flag",
    "m1_retained_customer_flag", "repeat_customer_flag", "is_m1_invoice_flag", "is_partial_month_flag",
]
ws.append(cols)
for i, r in enumerate(mart.itertuples(index=False), start=2):
    ws.append([
        r.invoice_no,
        iso(r.invoice_date),
        f"=DATE(YEAR(B{i}),MONTH(B{i}),1)",
        int(r.customer_id),
        iso(r.cohort_month),
        f"=VLOOKUP(E{i},CohortLookup,2,FALSE)",
        f"=VLOOKUP(E{i},CohortLookup,3,FALSE)",
        r.country,
        f"=VLOOKUP(H{i},CountryLookup,2,FALSE)",
        r.first_order_tier,
        r.rfm_segment,
        int(r.invoice_seq),
        int(r.month_offset),
        int(r.line_item_count),
        int(r.distinct_sku_count),
        int(r.total_quantity),
        float(r.revenue_gbp),
        int(r.is_first_invoice_flag),
        int(r.mature_cohort_customer_flag),
        int(r.m1_retained_customer_flag),
        int(r.repeat_customer_flag),
        int(r.is_m1_invoice_flag),
        int(r.is_partial_month_flag),
    ])
n = len(mart) + 1
header(ws, 1, 1, cols)
for idx_c in (2, 3, 5):
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=idx_c, max_col=idx_c):
        cell.number_format = DAY
for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=17, max_col=17):
    cell.number_format = GBP
ws.auto_filter.ref = f"A1:W{n}"
mark(ws, f"G2:G{n}", 'G2="Tersensor"', YELLOW)
mark(ws, f"W2:W{n}", "W2=1", ORANGE)
legend(ws, 1, 25, [
    (YELLOW, "Tersensor", "Kohort 2011-11 & 2011-12: dikecualikan dari penyebut M+1 matang"),
    (ORANGE, "1", "Bulan parsial Des 2011 (1–9 Des, 9 hari)"),
])
widths(ws, {col(i + 1): w for i, w in enumerate([
    12, 12, 12, 12, 13, 12, 13, 20, 15, 14, 22, 11, 12, 14, 15, 13, 14, 14, 14, 14, 14, 14, 14
])})
for label, letter in {
    "CleanInvoiceNo": "A", "CleanOrderMonth": "C", "CleanCustomerId": "D",
    "CleanCohortMonth": "E", "CleanCohortLabel": "F", "CleanCohortStatus": "G",
    "CleanCountry": "H", "CleanRegion": "I", "CleanTier": "J", "CleanRfm": "K",
    "CleanMonthOffset": "M", "CleanRevenue": "Q", "CleanFirstInv": "R",
    "CleanMatureCust": "S", "CleanM1Retained": "T", "CleanRepeatCust": "U",
    "CleanM1Inv": "V", "CleanPartialMonth": "W",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after (541.909 baris mentah → 397.884 baris bersih; 25.900 → 18.532 invoice)"
ws["A1"].font = TITLE
clog = pd.read_csv(data / "cleaning_log.csv", keep_default_na=False)
formulas_inv = [
    '=COUNTIF(RawInvoiceNo,"C*")',
    '=COUNTIF(RawInvoiceNo,"A*")',
    '=COUNTIFS(RawInvoiceNo,"<>C*",RawInvoiceNo,"<>A*",RawCustomerId,"")',
    '=COUNTIFS(RawInvoiceNo,"<>C*",RawInvoiceNo,"<>A*",RawCustomerId,"<>",RawMinQty,"<=0")',
    None,
    None,
    "=COUNTA(CleanInvoiceNo)",
]
header(ws, 3, 1, [
    "Aturan", "Kolom", "Before", "After", "Contoh InvoiceNo",
    "Baris item (SQL)", "Invoice (hitung di RAW)", "Invoice (log)", "Status", "Tindakan",
])
for idx, (row, formula) in enumerate(zip(clog.itertuples(index=False), formulas_inv), start=4):
    ws.cell(idx, 1, row.rule)
    ws.cell(idx, 2, row.column)
    ws.cell(idx, 3, row.before_sample)
    ws.cell(idx, 4, row.after_sample)
    ws.cell(idx, 5, row.example_invoice)
    ws.cell(idx, 6, int(row.rows_affected)).number_format = INT
    ws.cell(idx, 7, formula).number_format = INT
    ws.cell(idx, 8, int(row.invoices_affected)).number_format = INT
    ws.cell(idx, 9, f'=IF(G{idx}="","-",IF(G{idx}=H{idx},"OK","CEK"))')
    ws.cell(idx, 10, row.action).alignment = WRAP
    if row.rule in ("C1", "C2", "C5"):
        ws.cell(idx, 3).fill = ORANGE
    elif row.rule == "C3":
        ws.cell(idx, 3).fill = YELLOW
    elif row.rule == "C6":
        ws.cell(idx, 4).fill = GREEN
last = 3 + len(clog)
body(ws, 4, last, 1, 10)
body(ws, 4, last, 6, 9, OUT)
ws.cell(last + 2, 1, "Rekonsiliasi baris item (PostgreSQL): 541.909 mentah = 397.884 bersih + 144.025 ditolak (9.288 + 3 + 134.694 + 0 + 40). Imputasi: 0.").font = NOTE
ws.cell(last + 3, 1, "Rekonsiliasi invoice (Sheets): 25.900 mentah = 18.532 bersih + 7.368 ditolak (3.836 C* + 3 A* + 3.525 NULL CustomerID + 4 seluruh baris harga 0).").font = NOTE
widths(ws, {"A": 8, "B": 28, "C": 28, "D": 28, "E": 16, "F": 16, "G": 22, "H": 14, "I": 9, "J": 48})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · nilai atomik dan kunci unik baris (line_id)"
ws["A1"].font = TITLE
ws["A2"] = "Tidak ada kolom multi-nilai di UCI Online Retail (tidak perlu pemecahan sel seperti Tags di P09). Namun (InvoiceNo, StockCode) berulang pada 10.043 baris (5.192 duplikat penuh), sehingga 1NF ditegakkan dengan kunci urutan sumber line_id dan pemangkasan spasi tepi Description (84.509 baris)."
ws["A2"].font = NOTE
s1nf = pd.read_csv(data / "sample_1nf_raw.csv", dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str})
ws["A4"] = "Before (sampel nyata InvoiceNo 536381: tanpa PK, spasi tepi di Description)"
ws["A4"].font = BOLD
header(ws, 5, 1, ["InvoiceNo", "StockCode", "Description (mentah)", "Quantity", "UnitPrice", "CustomerID"])
for i, r in enumerate(s1nf.itertuples(index=False), start=6):
    ws.cell(i, 1, r.InvoiceNo)
    ws.cell(i, 2, r.StockCode)
    c_desc = ws.cell(i, 3, repr(r.Description))
    if str(r.Description) != str(r.Description).strip():
        c_desc.fill = YELLOW
    ws.cell(i, 4, int(r.Quantity)).number_format = INT
    ws.cell(i, 5, float(r.UnitPrice)).number_format = GBP
    ws.cell(i, 6, int(r.CustomerID))
body(ws, 6, 5 + len(s1nf), 1, 6)

r_after = 7 + len(s1nf)
ws.cell(r_after, 1, "After 1NF (PK line_id dari urutan baris sumber, Description dirapikan)").font = BOLD
header(ws, r_after + 1, 1, ["line_id (PK)", "invoice_no", "stock_code", "line_description", "quantity", "unit_price", "customer_id"])
for i, r in enumerate(s1nf.itertuples(index=False), start=r_after + 2):
    ws.cell(i, 1, int(r.line_id)).number_format = INT
    ws.cell(i, 2, r.InvoiceNo)
    ws.cell(i, 3, r.StockCode)
    c_desc = ws.cell(i, 4, str(r.Description).strip())
    if str(r.Description) != str(r.Description).strip():
        c_desc.fill = GREEN
    ws.cell(i, 5, int(r.Quantity)).number_format = INT
    ws.cell(i, 6, float(r.UnitPrice)).number_format = GBP
    ws.cell(i, 7, int(r.CustomerID))
body(ws, r_after + 2, r_after + 1 + len(s1nf), 1, 7)
widths(ws, {"A": 14, "B": 14, "C": 38, "D": 36, "E": 12, "F": 12, "G": 12})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · evaluasi dependensi parsial"
ws["A1"].font = TITLE
ws["A2"] = "Tahap pemecahan khusus 2NF tidak diperlukan karena kunci utama 1NF adalah kunci tunggal (line_id), sehingga tidak mungkin ada dependensi parsial terhadap sebagian kunci."
ws["A2"].font = NOTE
header(ws, 4, 1, ["Kandidat kunci", "Uji keunikan di data bersih", "Status 2NF", "Keterangan"])
rows_2nf = [
    ("line_id (urutan sumber)", "Unik di 397.884 baris", "Memenuhi 2NF otomatis",
     "Kunci tunggal; tidak ada dependensi parsial. Dependensi invoice_no → ... dan customer_id → ... bersifat transitif (diselesaikan di 3NF)."),
    ("(invoice_no, stock_code)", "GAGAL: 10.043 pasangan berulang", "Bukan kunci kandidat",
     "Satu invoice dapat memuat StockCode sama pada beberapa baris (termasuk 5.192 baris duplikat penuh)."),
    ("(invoice_no, stock_code, unit_price)", "GAGAL: masih ada duplikat", "Bukan kunci kandidat",
     "Baris identik dalam invoice yang sama dapat mencerminkan pemindaian kasir terpisah; tidak dihapus otomatis."),
]
for i, vals in enumerate(rows_2nf, start=5):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 5, 7, 1, 4)
widths(ws, {"A": 32, "B": 30, "C": 24, "D": 62})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · tanpa dependensi transitif (5 tabel operasional di PostgreSQL + referensi Sheets)"
ws["A1"].font = TITLE
deps3 = [
    ("line_id → invoice_no → customer_id, invoice_date, country_id", "Max nunique = 1 pada 18.532 invoice", "invoice"),
    ("invoice_no → customer_id → cohort_month, first_invoice_date", "4.338 pelanggan unik", "customer"),
    ("invoice_no → country → region_group", "37 negara (UK vs International)", "country"),
    ("line_id → stock_code → canonical_description, is_non_product", "3.665 StockCode (210 punya >1 deskripsi historis → line_description tetap di invoice_line)", "product"),
    ("customer_id ↛ country", "8 pelanggan bertransaksi di 2 negara berbeda", "country_id tetap di invoice, bukan customer"),
    ("stock_code ↛ unit_price", "Hingga 105 harga per StockCode", "unit_price tetap di invoice_line"),
]
header(ws, 3, 1, ["Dependensi diuji", "Bukti dari data bersih", "Keputusan 3NF"])
for i, vals in enumerate(deps3, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 44, "B": 46, "C": 32, "D": 3})

# Reference tables on 06_3NF
def load_m(t):
    return pd.read_csv(model / f"{t}.csv", keep_default_na=False)


country_df = load_m("country")[["country_id", "country_name", "region_group"]]
r0, r1 = table(ws, 3, 5, "country", country_df, "PK country_id · UK country_name")
header(ws, r0 - 1, 8, ["invoices"])
for r in range(r0, r1 + 1):
    ws.cell(r, 8, f"=COUNTIF(CleanCountry,F{r})").number_format = INT
body(ws, r0, r1, 8, 8, OUT)
name("CountryLookup", ws, f"F{r0}:G{r1}")
name("CountryName", ws, f"F{r0}:F{r1}")
name("CountryInvoices", ws, f"H{r0}:H{r1}")

cohort_df = load_m("dim_cohort")[["cohort_month", "cohort_label", "is_mature_m1", "cohort_size"]].copy()
cohort_df["cohort_month"] = cohort_df["cohort_month"].map(iso)
cohort_df["cohort_status"] = cohort_df["is_mature_m1"].map({True: "Matang", False: "Tersensor", "True": "Matang", "False": "Tersensor"})
cohort_df = cohort_df[["cohort_month", "cohort_label", "cohort_status", "cohort_size"]]
rc0, rc1 = table(ws, 3, 10, "dim_cohort (referensi kohort)", cohort_df, "PK cohort_month")
for r in range(rc0, rc1 + 1):
    ws.cell(r, 10).number_format = DAY
    ws.cell(r, 13).number_format = INT
name("CohortLookup", ws, f"J{rc0}:L{rc1}")
name("CohortMonths", ws, f"J{rc0}:J{rc1}")

cust_df = load_m("dim_customer")[["customer_key", "cohort_month", "first_region_group", "first_order_tier", "rfm_segment"]].copy()
cust_df["cohort_month"] = cust_df["cohort_month"].map(iso)
ru0, ru1 = table(ws, 3, 15, "customer (3NF + atribut analitik)", cust_df, "PK customer_id · 4.338 pelanggan")
for r in range(ru0, ru1 + 1):
    ws.cell(r, 16).number_format = DAY
name("CustomerKeys", ws, f"O{ru0}:O{ru1}")

widths(ws, {
    "E": 11, "F": 22, "G": 15, "H": 11, "I": 3,
    "J": 13, "K": 12, "L": 12, "M": 12, "N": 3,
    "O": 13, "P": 13, "Q": 16, "R": 13, "S": 22,
})

# ------------------------------------------------------------ 07_FACT_INVOICE
ws = wb.create_sheet("07_FACT_INVOICE")
fact = load_m("fact_invoice")
ws.append(list(fact.columns))
for r in fact.itertuples(index=False):
    ws.append([
        str(r.invoice_no), int(r.date_key), int(r.cohort_key), int(r.customer_key), int(r.country_key),
        int(r.invoice_count), int(r.invoice_seq), int(r.line_item_count), int(r.distinct_sku_count),
        int(r.total_quantity), float(r.revenue_gbp), int(r.month_offset),
        int(r.is_first_invoice_flag), int(r.mature_cohort_customer_flag), int(r.m1_retained_customer_flag),
        int(r.repeat_customer_flag), int(r.is_m1_invoice_flag), int(r.is_partial_month_flag),
    ])
header(ws, 1, 1, list(fact.columns))
nf = len(fact) + 1
for (cell,) in ws.iter_rows(min_row=2, max_row=nf, min_col=11, max_col=11):
    cell.number_format = GBP
ws.auto_filter.ref = f"A1:R{nf}"
widths(ws, {col(i + 1): 14 for i in range(18)})
name("FactInvoiceNo", ws, f"A2:A{nf}")
name("FactRevenue", ws, f"K2:K{nf}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis retensi kohort & pembelian ulang · UCI Online Retail (Des 2010–Des 2011)"
ws["A1"].font = TITLE

# A. KPI Utama
r = 3
ws.cell(r, 1, "A. Angka utama").font = BOLD
header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total invoice bersih", "=COUNTA(CleanInvoiceNo)", INT, "Invoice positif dengan CustomerID (13 bulan)"),
    ("Total pelanggan unik", "=SUM(CleanFirstInv)", INT, "Pelanggan dengan >=1 invoice positif"),
    ("Pelanggan pembelian ulang (>=2 invoice)", "=SUM(CleanRepeatCust)", INT, "Pelanggan dengan >=2 invoice bersih"),
    ("Repeat Purchase Rate", f"=B{r+4}/B{r+3}", PCT, "Pelanggan >=2 invoice / total pelanggan"),
    ("Frekuensi pembelian", f"=B{r+2}/B{r+3}", DEC, "Invoice unik / total pelanggan"),
    ("Ukuran kohort matang M+1 (2010-12..2011-10)", "=SUM(CleanMatureCust)", INT, "11 kohort dengan bulan M+1 kalender penuh"),
    ("Pelanggan kohort matang aktif di M+1", "=SUM(CleanM1Retained)", INT, "Pelanggan kohort matang bertransaksi di bulan+1"),
    ("Retensi M+1 (kohort matang)", f"=B{r+8}/B{r+7}", PCT, "Aktif M+1 / ukuran kohort matang"),
    ("Total pendapatan (GBP)", "=SUM(CleanRevenue)", GBP, "Jumlah Quantity * UnitPrice pada invoice bersih"),
    ("Average Order Value (GBP)", f"=B{r+10}/B{r+2}", GBP, "Total pendapatan / total invoice"),
    ("Negara tercakup", "=COUNTA(CountryName)", INT, "Jumlah negara unik di tabel country"),
]
for i, (lbl, fml, fmt, desc) in enumerate(kpi_rows, start=r + 2):
    ws.cell(i, 1, lbl)
    ws.cell(i, 2, fml).number_format = fmt
    ws.cell(i, 3, desc)
body(ws, r + 2, r + 1 + len(kpi_rows), 1, 3)
body(ws, r + 2, r + 1 + len(kpi_rows), 2, 2, OUT)
name("TotalInvoices", ws, f"B{r+2}")
name("TotalCustomers", ws, f"B{r+3}")
name("TotalMature", ws, f"B{r+7}")
name("TotalRevenue", ws, f"B{r+10}")
r = r + 3 + len(kpi_rows)

# B. Retensi M+1 per kohort
coh = pd.read_csv(analysis / "cohort_m1.csv")
ws.cell(r, 1, "B. Retensi M+1 dan pembelian ulang per kohort bulanan").font = BOLD
ws.cell(r + 1, 1, "Kohort 2011-11 & 2011-12 berstatus Tersensor karena Desember 2011 parsial (1–9 Des).").font = NOTE
header(ws, r + 2, 1, [
    "Kohort", "Status", "Ukuran kohort", "Aktif M+1 (matang)", "Retensi M+1",
    "Pelanggan repeat", "Repeat Rate", "Total invoice", "Frekuensi", "Pendapatan (GBP)",
])
for k, row in enumerate(coh.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.cohort_label)
    ws.cell(i, 2, row.cohort_status)
    ws.cell(i, 3, f"=SUMIFS(CleanFirstInv,CleanCohortLabel,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanM1Retained,CleanCohortLabel,A{i})").number_format = INT
    ws.cell(i, 5, f'=IF(B{i}="Tersensor","-",D{i}/C{i})').number_format = PCT
    ws.cell(i, 6, f"=SUMIFS(CleanRepeatCust,CleanCohortLabel,A{i})").number_format = INT
    ws.cell(i, 7, f"=F{i}/C{i}").number_format = PCT
    ws.cell(i, 8, f"=COUNTIFS(CleanCohortLabel,A{i})").number_format = INT
    ws.cell(i, 9, f"=H{i}/C{i}").number_format = DEC
    ws.cell(i, 10, f"=SUMIFS(CleanRevenue,CleanCohortLabel,A{i})").number_format = GBP
last = r + 2 + len(coh)
body(ws, r + 3, last, 1, 10)
body(ws, r + 3, last, 3, 10, OUT)
r = last + 2

# C. Tren bulanan
mth = pd.read_csv(analysis / "monthly_trend.csv")
ws.cell(r, 1, "C. Tren bulanan invoice dan pendapatan").font = BOLD
header(ws, r + 2, 1, ["Bulan", "Invoice", "Pelanggan baru", "Pendapatan (GBP)", "AOV (GBP)", "Parsial"])
for k, row in enumerate(mth.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, iso(row.order_month)).number_format = "mmm yyyy"
    ws.cell(i, 2, f"=COUNTIFS(CleanOrderMonth,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanFirstInv,CleanOrderMonth,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanRevenue,CleanOrderMonth,A{i})").number_format = GBP
    ws.cell(i, 5, f"=D{i}/B{i}").number_format = GBP
    ws.cell(i, 6, "Ya (1–9 Des)" if int(row.is_partial_month) == 1 else "Penuh")
last = r + 2 + len(mth)
body(ws, r + 3, last, 1, 6)
body(ws, r + 3, last, 2, 5, OUT)
r = last + 2

# D. UK vs International (kohort matang)
ws.cell(r, 1, "D. Retensi M+1: United Kingdom vs Internasional (kohort matang)").font = BOLD
header(ws, r + 2, 1, ["Wilayah", "Pelanggan matang", "Porsi", "Aktif M+1", "Retensi M+1", "Pendapatan matang (GBP)"])
for k, lbl in enumerate(["United Kingdom", "International"]):
    i = r + 3 + k
    ws.cell(i, 1, lbl)
    ws.cell(i, 2, f"=SUMIFS(CleanMatureCust,CleanRegion,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalMature").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanM1Retained,CleanRegion,A{i})").number_format = INT
    ws.cell(i, 5, f"=D{i}/B{i}").number_format = PCT
    ws.cell(i, 6, f'=SUMIFS(CleanRevenue,CleanRegion,A{i},CleanCohortStatus,"Matang")').number_format = GBP
body(ws, r + 3, r + 4, 1, 6)
body(ws, r + 3, r + 4, 2, 6, OUT)
r += 6

# E. Top 10 negara (kohort matang)
ctry = pd.read_csv(analysis / "country_m1.csv").head(10)
ws.cell(r, 1, "E. 10 negara teratas berdasarkan jumlah pelanggan kohort matang").font = BOLD
header(ws, r + 2, 1, ["Negara", "Pelanggan matang", "Aktif M+1", "Retensi M+1", "Pendapatan matang (GBP)"])
for k, row in enumerate(ctry.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.country)
    ws.cell(i, 2, f"=SUMIFS(CleanMatureCust,CleanCountry,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanM1Retained,CleanCountry,A{i})").number_format = INT
    ws.cell(i, 4, f"=IF(B{i}=0,\"\",C{i}/B{i})").number_format = PCT
    ws.cell(i, 5, f'=SUMIFS(CleanRevenue,CleanCountry,A{i},CleanCohortStatus,"Matang")').number_format = GBP
last = r + 2 + len(ctry)
body(ws, r + 3, last, 1, 5)
body(ws, r + 3, last, 2, 5, OUT)
r = last + 2

# F. First-order value tier
tier = pd.read_csv(analysis / "first_order_tier_m1.csv")
ws.cell(r, 1, "F. Retensi M+1 menurut tingkat nilai pesanan pertama (kohort matang)").font = BOLD
header(ws, r + 2, 1, ["Tingkat pesanan pertama", "Pelanggan matang", "Aktif M+1", "Retensi M+1", "Pendapatan matang (GBP)"])
for k, row in enumerate(tier.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.first_order_tier)
    ws.cell(i, 2, f"=SUMIFS(CleanMatureCust,CleanTier,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanM1Retained,CleanTier,A{i})").number_format = INT
    ws.cell(i, 4, f"=C{i}/B{i}").number_format = PCT
    ws.cell(i, 5, f'=SUMIFS(CleanRevenue,CleanTier,A{i},CleanCohortStatus,"Matang")').number_format = GBP
last = r + 2 + len(tier)
body(ws, r + 3, last, 1, 5)
body(ws, r + 3, last, 2, 5, OUT)
r = last + 2

# G. RFM Segments
rfm = pd.read_csv(analysis / "rfm_segments.csv")
ws.cell(r, 1, "G. Segmen RFM pelanggan (batas observasi 9 Desember 2011)").font = BOLD
header(ws, r + 2, 1, ["Segmen RFM", "Pelanggan", "Porsi pelanggan", "Invoice", "Pendapatan (GBP)", "Porsi pendapatan", "Retensi M+1 (matang)"])
for k, row in enumerate(rfm.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.rfm_segment)
    ws.cell(i, 2, f"=SUMIFS(CleanFirstInv,CleanRfm,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalCustomers").number_format = PCT
    ws.cell(i, 4, f"=COUNTIFS(CleanRfm,A{i})").number_format = INT
    ws.cell(i, 5, f"=SUMIFS(CleanRevenue,CleanRfm,A{i})").number_format = GBP
    ws.cell(i, 6, f"=E{i}/TotalRevenue").number_format = PCT
    ws.cell(i, 7, f"=SUMIFS(CleanM1Retained,CleanRfm,A{i})/SUMIFS(CleanMatureCust,CleanRfm,A{i})").number_format = PCT
last = r + 2 + len(rfm)
body(ws, r + 3, last, 1, 7)
body(ws, r + 3, last, 2, 7, OUT)
r = last + 2

# H. Uji sensitivitas sensor kiri 2010-12
ws.cell(r, 1, "H. Uji sensitivitas: kohort matang dengan vs tanpa 2010-12 (sensor kiri)").font = BOLD
header(ws, r + 2, 1, ["Irisan", "Pelanggan matang", "Aktif M+1", "Retensi M+1"])
sens = [
    ("Semua kohort matang (2010-12 s.d. 2011-10)", "=SUM(CleanMatureCust)", "=SUM(CleanM1Retained)"),
    ("Kohort 2010-12 saja", '=SUMIFS(CleanMatureCust,CleanCohortLabel,"2010-12")', '=SUMIFS(CleanM1Retained,CleanCohortLabel,"2010-12")'),
    ("Kohort matang 2011 saja (2011-01 s.d. 2011-10)", '=SUMIFS(CleanMatureCust,CleanCohortLabel,"<>2010-12")', '=SUMIFS(CleanM1Retained,CleanCohortLabel,"<>2010-12")'),
]
for k, (lbl, f_c, f_m) in enumerate(sens):
    i = r + 3 + k
    ws.cell(i, 1, lbl)
    ws.cell(i, 2, f_c).number_format = INT
    ws.cell(i, 3, f_m).number_format = INT
    ws.cell(i, 4, f"=C{i}/B{i}").number_format = PCT
body(ws, r + 3, r + 5, 1, 4)
body(ws, r + 3, r + 5, 2, 4, OUT)
widths(ws, {"A": 44, "B": 16, "C": 16, "D": 16, "E": 16, "F": 18, "G": 16, "H": 14, "I": 12, "J": 18})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Invoice bersih (02_CLEAN_DATA) = SQL", int(kpi.invoices), "=COUNTA(CleanInvoiceNo)", INT),
    ("Invoice fakta (07_FACT_INVOICE) = SQL", int(kpi.invoices), "=COUNTA(FactInvoiceNo)", INT),
    ("Pelanggan unik (SUM first_invoice_flag) = SQL", int(kpi.customers), "=SUM(CleanFirstInv)", INT),
    ("Pelanggan di 06_3NF customer = SQL", int(kpi.customers), "=COUNTA(CustomerKeys)", INT),
    ("Pelanggan repeat (>=2 invoice) = SQL", int(kpi.repeat_customers), "=SUM(CleanRepeatCust)", INT),
    ("Ukuran kohort matang M+1 (11 kohort) = SQL", int(kpi.mature_customers), "=SUM(CleanMatureCust)", INT),
    ("Pelanggan matang aktif M+1 = SQL", int(kpi.m1_retained_customers), "=SUM(CleanM1Retained)", INT),
    ("Total pendapatan 02_CLEAN_DATA (GBP) = SQL", float(kpi.total_revenue_gbp), "=ROUND(SUM(CleanRevenue),2)", GBP),
    ("Total pendapatan 07_FACT_INVOICE (GBP) = SQL", float(kpi.total_revenue_gbp), "=ROUND(SUM(FactRevenue),2)", GBP),
    ("Jumlah negara di 06_3NF = SQL", int(kpi.countries), "=COUNTA(CountryName)", INT),
    ("Jumlah invoice per negara = total invoice", int(kpi.invoices), "=SUM(CountryInvoices)", INT),
    ("Negara tanpa invoice (yatim)", 0, "=COUNTIF(CountryInvoices,0)", INT),
    ("Invoice di bulan parsial Des 2011", 778, "=SUM(CleanPartialMonth)", INT),
    ("Pelanggan kohort 2011-03 (terlemah matang)", 452, '=SUMIFS(CleanMatureCust,CleanCohortLabel,"2011-03")', INT),
    ("Aktif M+1 kohort 2011-03", 68, '=SUMIFS(CleanM1Retained,CleanCohortLabel,"2011-03")', INT),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL ↔ spreadsheet"
ws["A3"].font = BOLD
header(ws, 4, 1, ["Kontrol", "Nilai SQL", "Hitung ulang di Sheets", "Selisih", "Status"])
for i, (lbl, exp, fml, fmt) in enumerate(checks, start=5):
    ws.cell(i, 1, lbl)
    ws.cell(i, 2, exp).number_format = fmt
    ws.cell(i, 3, fml).number_format = fmt
    ws.cell(i, 4, f"=ROUND(C{i}-B{i},2)").number_format = fmt
    ws.cell(i, 5, f'=IF(D{i}=0,"OK","CEK")')
last = 4 + len(checks)
body(ws, 5, last, 1, 5)
body(ws, 5, last, 3, 5, OUT)
r = last + 2

dictionary = [
    ("invoice_no", "text", "InvoiceNo", "Nomor invoice 6 digit unik (pembatalan C* dan penyesuaian A* dikeluarkan)", "0"),
    ("invoice_date", "date", "InvoiceDate", "Tanggal kalender transaksi (ISO YYYY-MM-DD)", "0"),
    ("order_month", "date", "turunan", "Awal bulan invoice_date", "0"),
    ("customer_id", "integer", "CustomerID", "Kode pseudonim 5 digit pelanggan (baris NULL dikeluarkan)", "0"),
    ("cohort_month / cohort_label", "date / text", "turunan", "Bulan kalender pertama pelanggan bertransaksi (YYYY-MM)", "0"),
    ("cohort_status", "text", "turunan", "Matang (2010-12..2011-10) atau Tersensor (2011-11..2011-12)", "0"),
    ("country / region_group", "text", "Country / turunan", "Negara pada invoice (37 negara); United Kingdom vs International", "0"),
    ("first_order_tier", "text", "turunan", "Tingkat nilai pesanan pertama pelanggan (<£150, £150–£300, £300–£600, ≥£600)", "0"),
    ("rfm_segment", "text", "turunan", "Segmen RFM per 9 Des 2011 (Champion, Loyal, Recent / New, At Risk, One-Time / Hibernating)", "0"),
    ("invoice_seq", "integer", "turunan", "Urutan kronologis invoice pelanggan (1 = pesanan pertama)", "0"),
    ("month_offset", "integer", "turunan", "Selisih bulan antara order_month dan cohort_month (0, 1, 2, ...)", "0"),
    ("line_item_count / distinct_sku_count", "integer", "turunan", "Jumlah baris item dan SKU unik pada invoice", "0"),
    ("total_quantity", "integer", "SUM(Quantity)", "Total unit terjual pada invoice", "0"),
    ("revenue_gbp", "numeric(14,2)", "SUM(Qty*UnitPrice)", "Total pendapatan invoice dalam GBP (£)", "0"),
    ("is_first_invoice_flag", "0/1", "turunan", "1 pada invoice pertama pelanggan (SUM = pelanggan unik tanpa hitung ganda)", "0"),
    ("mature_cohort_customer_flag", "0/1", "turunan", "1 jika invoice pertama dan kohort matang (2010-12..2011-10)", "0"),
    ("m1_retained_customer_flag", "0/1", "turunan", "1 jika kohort matang dan pelanggan aktif di bulan M+1", "0"),
    ("repeat_customer_flag", "0/1", "turunan", "1 pada invoice pertama pelanggan yang memiliki >=2 invoice", "0"),
    ("is_m1_invoice_flag", "0/1", "turunan", "1 jika invoice terjadi pada month_offset = 1", "0"),
    ("is_partial_month_flag", "0/1", "turunan", "1 jika order_month = 2011-12-01 (parsial 1–9 Des)", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber UCI", "Definisi", "Null"])
for i, vals in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 38, "B": 15, "C": 22, "D": 60, "E": 10})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "10 · Retensi Kohort & Pembelian Ulang Pelanggan | UCI Online Retail (2010–2011)"
ws["A1"].font = TITLE
readme = [
    ("Keputusan bisnis", "Kohort pelanggan mana yang memiliki retensi bulan berikutnya (M+1) rendah sehingga perlu prioritas program retensi CRM?"),
    ("Kelas data", "Observasi · UCI Online Retail (id 352) · CC BY 4.0 · Chen, D. (2015), DOI 10.24432/C5BW33"),
    ("Cakupan", "1 Des 2010–9 Des 2011 · 37 negara (90,3% pelanggan matang di UK) · Desember 2011 parsial (9 hari) dikecualikan dari evaluasi M+1"),
    ("Grain workbook", "02_CLEAN_DATA: 1 baris = 1 invoice bersih positif (18.532 baris, 4.338 pelanggan). PostgreSQL (p10) memuat penuh 397.884 baris item."),
    ("Alasan lingkup", "541.909 baris item mentah melampaui batas 2 juta sel workbook; grain invoice menjaga 100% pelanggan, 100% invoice, dan 100% pendapatan (£8.911.407,90) tanpa agregasi ringkasan."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)
r = 5 + len(readme)
ws.cell(r, 1, "Navigasi").font = BOLD
tabs = [
    ("01_RAW_DATA", "25.900 invoice mentah (agregasi dari 541.909 baris) dengan tanda warna masalah", len(raw)),
    ("02_CLEAN_DATA", "18.532 invoice bersih + flag aditif 0/1 (sumber Looker Studio A1:W18533)", len(mart)),
    ("03_CLEANING_LOG", "Log before → after C1–C7 dengan contoh InvoiceNo nyata dan rumus COUNTIF", len(clog)),
    ("04_1NF", "Bukti 1NF: kunci urutan sumber line_id + pemangkasan spasi Description", len(s1nf)),
    ("05_2NF", "Penjelasan mengapa tahap pemecahan 2NF tidak diperlukan (kunci tunggal)", 3),
    ("06_3NF", "Dependensi transitif + tabel referensi country, dim_cohort, customer", len(country_df) + len(cohort_df) + len(cust_df)),
    ("07_FACT_INVOICE", "Tabel fakta star schema (fact_invoice) dengan FK ke 4 dimensi", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan COUNTIFS/SUMIFS: KPI, kohort M+1, tren, wilayah, negara, tier, RFM, sensitivitas", None),
    ("09_QA_DICTIONARY", "15 kontrol rekonsiliasi PostgreSQL ↔ Sheets dan kamus data", None),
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

out = root / "03-spreadsheet/Online-Retail-2010-2011.xlsx"
wb.save(out)
total_cells = sum(s.max_row * s.max_column for s in wb)
print(f"{out} | tabs={len(wb.sheetnames)} | names={len(names)} | total_cells={total_cells:,} | size_mb={out.stat().st_size / 1e6:.2f}")
