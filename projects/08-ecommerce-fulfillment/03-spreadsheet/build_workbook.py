"""Build the 10-tab Project 08 workbook from Olist 2017 raw/clean CSVs and PostgreSQL exports.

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
FILL = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, PCT, DEC, DAY = "#,##0", "0.0%", "0.00", "yyyy-mm-dd"
YELLOW, ORANGE, BLUE, GREY = (PatternFill("solid", fgColor=c) for c in
                              ("FFF2CC", "F8CBAD", "BDD7EE", "E7E6E6"))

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


def load_model(t):
    return pd.read_csv(model / f"{t}.csv", keep_default_na=False)


iso = date.fromisoformat

# ---------------------------------------------------------------- 01_RAW_DATA
orders_raw = pd.read_csv(data / "raw/olist_orders_dataset.csv", dtype=str, keep_default_na=False)
cust_raw = pd.read_csv(data / "raw/olist_customers_dataset.csv", dtype=str, keep_default_na=False)
raw = orders_raw.merge(cust_raw[["customer_id", "customer_state"]], on="customer_id", how="inner")
raw = raw[raw["order_purchase_timestamp"].str.startswith("2017-")].sort_values(
    ["order_purchase_timestamp", "order_id"]
).reset_index(drop=True)
raw_cols = [
    "order_id", "customer_id", "order_status", "order_purchase_timestamp",
    "order_approved_at", "order_delivered_carrier_date",
    "order_delivered_customer_date", "order_estimated_delivery_date", "customer_state",
]
raw = raw[raw_cols]

ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(raw_cols)
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, raw_cols)
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:I{nr}"
widths(ws_raw, {"A": 34, "B": 34, "C": 13, "D": 21, "E": 21, "F": 21, "G": 21, "H": 21, "I": 14})
# Conditional formatting: yellow = empty timestamp, orange = delivered without date or timestamp inversion, blue = midnight estimate timestamp
mark(ws_raw, f"E2:G{nr}", 'E2=""', YELLOW)
mark(ws_raw, f"G2:G{nr}", 'AND(C2="delivered",G2="")', ORANGE)
mark(ws_raw, f"G2:G{nr}", 'AND(F2<>"",G2<>"",G2<F2)', ORANGE)
mark(ws_raw, f"F2:F{nr}", 'AND(E2<>"",F2<>"",F2<E2)', ORANGE)
mark(ws_raw, f"H2:H{nr}", 'ISNUMBER(SEARCH("00:00:00",H2))', BLUE)
legend(ws_raw, 1, 10, [
    (YELLOW, "(kosong)", "String kosong di sumber -> NULL di 02_CLEAN_DATA (tidak diimputasi)"),
    (ORANGE, "Anomali waktu", "Delivered tanpa tanggal (2), delivered < carrier (19), atau carrier < approved (84)"),
    (BLUE, "YYYY-MM-DD 00:00:00", "Cap waktu penuh -> tanggal kalender ISO di 02_CLEAN_DATA"),
])
for label, letter in {
    "RawOrderId": "A", "RawStatus": "C", "RawPurchase": "D", "RawApproved": "E",
    "RawCarrier": "F", "RawDelivered": "G", "RawEstimated": "H", "RawState": "I",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
clean = pd.read_csv(data / "orders_clean.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
clean_cols = [
    "order_id", "customer_id", "order_status", "status_group",
    "purchase_date", "month_start", "approved_date", "carrier_date",
    "delivered_date", "estimated_date", "customer_state", "state_name",
    "ibge_region", "delivered_eval_flag", "on_time_flag", "late_flag",
    "canceled_flag", "lead_time_days", "days_vs_estimate",
]
ws.append(clean_cols)
for i, r in enumerate(clean.itertuples(index=False), start=2):
    ws.append([
        r.order_id,
        r.customer_id,
        r.order_status,
        f"=VLOOKUP(C{i},StatusLookup,2,FALSE)",
        iso(r.purchase_date),
        f"=DATE(YEAR(E{i}),MONTH(E{i}),1)",
        iso(r.approved_date) if r.approved_date else None,
        iso(r.carrier_date) if r.carrier_date else None,
        iso(r.delivered_date) if r.delivered_date else None,
        iso(r.estimated_date),
        r.customer_state,
        f"=VLOOKUP(K{i},StateLookup,2,FALSE)",
        f"=VLOOKUP(K{i},StateLookup,3,FALSE)",
        f'=IF(AND(C{i}="delivered",I{i}<>""),1,0)',
        f"=IF(AND(N{i}=1,I{i}<=J{i}),1,0)",
        f"=IF(AND(N{i}=1,I{i}>J{i}),1,0)",
        f'=IF(C{i}="canceled",1,0)',
        f'=IF(N{i}=1,I{i}-E{i},"")',
        f'=IF(N{i}=1,I{i}-J{i},"")',
    ])
n = len(clean) + 1
header(ws, 1, 1, clean_cols)
for letter in ("E", "F", "G", "H", "I", "J"):
    cidx = ord(letter) - 64
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=cidx, max_col=cidx):
        cell.number_format = DAY
ws.auto_filter.ref = f"A1:S{n}"
for letter in ("G", "H", "I"):
    mark(ws, f"{letter}2:{letter}{n}", f'{letter}2=""', GREY)
widths(ws, {
    "A": 34, "B": 34, "C": 13, "D": 13, "E": 12, "F": 12, "G": 12, "H": 12, "I": 12, "J": 12,
    "K": 10, "L": 20, "M": 13, "N": 11, "O": 10, "P": 9, "Q": 10, "R": 12, "S": 13,
})
for label, letter in {
    "CleanOrderId": "A", "CleanStatus": "C", "CleanStatusGroup": "D", "CleanPurchase": "E",
    "CleanMonth": "F", "CleanState": "K", "CleanRegion": "M", "CleanEval": "N",
    "CleanOnTime": "O", "CleanLate": "P", "CleanCanceled": "Q", "CleanLeadTime": "R",
    "CleanDaysVsEst": "S",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before -> after (Olist 2017)"
ws["A1"].font = TITLE


def first_oid(mask):
    return raw.loc[mask, "order_id"].iloc[0]


blank_app = raw["order_approved_at"] == ""
blank_car = raw["order_delivered_carrier_date"] == ""
blank_del = raw["order_delivered_customer_date"] == ""
del_no_dt = (raw["order_status"] == "delivered") & blank_del
car_gt_del = (raw["order_delivered_carrier_date"] != "") & (raw["order_delivered_customer_date"] != "") & (
    raw["order_delivered_customer_date"] < raw["order_delivered_carrier_date"]
)
app_gt_car = (raw["order_approved_at"] != "") & (raw["order_delivered_carrier_date"] != "") & (
    raw["order_delivered_carrier_date"] < raw["order_approved_at"]
)
sample_ts = raw["order_purchase_timestamp"].iloc[0]
sample_est = raw["order_estimated_delivery_date"].iloc[0]

changes = [
    ("C1", "order_purchase_timestamp", "2016-09..2018-10 (99.441)", "2017-01..2017-12 (45.101)",
     "2e7a8482f6fb09756ca50c10d7bfc047", None, 54340),
    ("C2", "order_approved_at", '"" (kosong)', "NULL (tidak diimputasi)",
     first_oid(blank_app), '=COUNTBLANK(RawApproved)', int(blank_app.sum())),
    ("C2", "order_delivered_carrier_date", '"" (kosong)', "NULL (tidak diimputasi)",
     first_oid(blank_car), '=COUNTBLANK(RawCarrier)', int(blank_car.sum())),
    ("C2", "order_delivered_customer_date", '"" (kosong)', "NULL (tidak diimputasi)",
     first_oid(blank_del), '=COUNTBLANK(RawDelivered)', int(blank_del.sum())),
    ("C3", "order_purchase_timestamp", sample_ts, sample_ts[:10],
     raw["order_id"].iloc[0], '=COUNTIF(RawPurchase,"*:*")', len(raw)),
    ("C3", "order_estimated_delivery_date", sample_est, sample_est[:10],
     raw["order_id"].iloc[0], '=COUNTIF(RawEstimated,"*00:00:00*")', len(raw)),
    ("C4", "order_delivered_customer_date", "delivered < carrier (timestamp)", "Flag carrier_after_delivered=TRUE",
     first_oid(car_gt_del), None, int(car_gt_del.sum())),
    ("C5", "order_delivered_carrier_date", "carrier < approved (timestamp)", "Flag approved_after_carrier=TRUE",
     first_oid(app_gt_car), None, int(app_gt_car.sum())),
    ("C6", "order_delivered_customer_date", 'delivered + "" (kosong)', "delivered_eval_flag=0 (bukan penyebut SLA)",
     first_oid(del_no_dt), '=COUNTIFS(RawStatus,"delivered",RawDelivered,"")', int(del_no_dt.sum())),
    ("C7", "all text", "spasi tepi", "tidak ditemukan", None, None, 0),
]
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh order_id", "Baris (hitung di RAW)",
                  "Baris (log)", "Status"])
for i, (rule, column, before, after, example, formula, rows_aff) in enumerate(changes, start=4):
    for j, v in enumerate([rule, column, before, after, example], start=1):
        ws.cell(i, j, v)
    if rule == "C2":
        ws.cell(i, 3).fill = YELLOW
        ws.cell(i, 4).fill = GREY
    elif rule in ("C4", "C5", "C6"):
        ws.cell(i, 3).fill = ORANGE
    elif rule == "C3":
        ws.cell(i, 3).fill = BLUE
    ws.cell(i, 6, formula).number_format = INT
    ws.cell(i, 7, rows_aff).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(changes)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Lingkup 2017: 45.101 baris dipertahankan (0 dihapus di dalam 2017, 0 imputasi, 0 duplikat).").font = NOTE
widths(ws, {"A": 8, "B": 30, "C": 32, "D": 38, "E": 34, "F": 20, "G": 12, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · verifikasi atomisitas (tidak perlu pemecahan tabel)"
ws["A1"].font = TITLE
ws["A3"] = "Pemeriksaan syarat 1NF pada 02_CLEAN_DATA (45.101 pesanan)"
ws["A3"].font = BOLD
nf1_checks = [
    ("Nilai atomik di setiap sel", "Tidak ada kolom multi-nilai atau pemisah daftar (koma/titik koma).", "LULUS · tanpa pemecahan"),
    ("Tidak ada grup kolom berulang", "Setiap tahap (purchase, approved, carrier, delivered, estimated) adalah satu atribut tanggal berbeda.", "LULUS · tanpa unpivot"),
    ("Kunci primer terdefinisi dan unik", "order_id unik pada seluruh 45.101 baris; 0 baris duplikat.", "LULUS · PK order_id"),
    ("Alasan tanpa tabel baru di 1NF", "Berbeda dengan data bertag multi-nilai, tabel pesanan Olist sudah memenuhi 1NF secara langsung.", "Lanjut ke uji 2NF"),
]
header(ws, 4, 1, ["Kriteria 1NF", "Temuan pada data Olist 2017", "Keputusan"])
for i, vals in enumerate(nf1_checks, start=5):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 5, 8, 1, 3)

ws["A10"] = "Sampel 5 baris atomik (1 baris = 1 pesanan, 1 sel = 1 nilai)"
ws["A10"].font = BOLD
sample_1nf = clean[["order_id", "customer_id", "order_status", "purchase_date", "delivered_date", "estimated_date", "customer_state"]].head(5)
header(ws, 11, 1, list(sample_1nf.columns))
for i, vals in enumerate(sample_1nf.itertuples(index=False), start=12):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v or None)
body(ws, 12, 16, 1, 7)
widths(ws, {"A": 34, "B": 56, "C": 26, "D": 15, "E": 15, "F": 15, "G": 15})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · verifikasi dependensi penuh (otomatis terpenuhi)"
ws["A1"].font = TITLE
ws["A3"] = "Analisis kunci kandidat dan dependensi parsial"
ws["A3"].font = BOLD
deps2 = [
    ("order_id", "customer_id, order_status, 5 tanggal, customer_state", "Kunci tunggal (non-komposit) -> tidak mungkin ada dependensi parsial", "2NF terpenuhi"),
    ("customer_id", "order_id, customer_unique_id, customer_state", "Kunci kandidat tunggal 1:1 dengan order_id di Olist", "2NF terpenuhi"),
    ("Keputusan tahap 2NF", "Karena tidak ada kunci komposit setelah 1NF, tidak ada pemecahan tabel pada tahap 2NF.", "Pemecahan dilakukan di 06_3NF untuk menghilangkan dependensi transitif.", "Lanjut ke 06_3NF"),
]
header(ws, 4, 1, ["Determinan", "Atribut bergantung", "Bukti dari data", "Status"])
for i, vals in enumerate(deps2, start=5):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 5, 7, 1, 4)

header(ws, 9, 1, ["Kontrol kunci 2NF", "Rumus", "Hasil"])
ws.cell(10, 1, "Jumlah baris pesanan (order_id unik)")
ws.cell(10, 2, "COUNTA(CleanOrderId)")
ws.cell(10, 3, "=COUNTA(CleanOrderId)").number_format = INT
ws.cell(11, 1, "Jumlah kolom kunci primer")
ws.cell(11, 2, "order_id (tunggal)")
ws.cell(11, 3, 1).number_format = INT
body(ws, 10, 11, 1, 3)
body(ws, 10, 11, 3, 3, OUT)
widths(ws, {"A": 32, "B": 48, "C": 52, "D": 18})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · pisahkan pembeli, status, dan referensi wilayah IBGE"
ws["A1"].font = TITLE
deps3 = [
    ("order_id -> customer_id -> customer_state", "45.101 pesanan, setiap pesanan merujuk 1 customer_id", "customer"),
    ("customer_id -> customer_unique_id", "43.713 akun pembeli unik di balik 45.101 customer_id", "customer_account"),
    ("state_code -> state_name, ibge_region", "27 kode UF Brasil -> nama resmi + 5 makro-wilayah IBGE", "brazil_state"),
    ("order_status -> status_group, is_delivered, is_canceled", "8 kode status Olist dengan klasifikasi tetap", "order_status"),
    ("customer_unique_id -/-> state_code", "12 akun memesan ke 2-3 negara bagian berbeda (bukan FD)", "state_code tetap di customer"),
]
header(ws, 3, 1, ["Dependensi transitif", "Bukti dari data 2017", "Tabel 3NF"])
for i, vals in enumerate(deps3, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 42, "B": 44, "C": 22, "D": 3})

# brazil_state (full 27 rows)
st_frame = load_model("brazil_state")[["state_code", "state_name", "ibge_region"]]
r0, r1 = table(ws, 3, 5, "brazil_state", st_frame, "PK state_code · 27 UF Brasil")
header(ws, r0 - 1, 8, ["orders"])
for r in range(r0, r1 + 1):
    ws.cell(r, 8, f"=COUNTIF(CleanState,E{r})").number_format = INT
body(ws, r0, r1, 8, 8, OUT)
name("StateCode", ws, f"E{r0}:E{r1}")
name("StateLookup", ws, f"E{r0}:G{r1}")
name("StateOrders", ws, f"H{r0}:H{r1}")
widths(ws, {"E": 11, "F": 20, "G": 14, "H": 10, "I": 3})

# order_status (full 8 rows)
os_frame = load_model("order_status")[["status_id", "status_code", "status_group", "is_delivered", "is_canceled"]].copy()
for f in ("is_delivered", "is_canceled"):
    os_frame[f] = os_frame[f].map({"t": 1, "f": 0, True: 1, False: 0, "True": 1, "False": 0})
r0, r1 = table(ws, 3, 10, "order_status", os_frame, "PK status_id · UK status_code")
header(ws, r0 - 1, 15, ["orders"])
for r in range(r0, r1 + 1):
    ws.cell(r, 15, f"=COUNTIF(CleanStatus,K{r})").number_format = INT
body(ws, r0, r1, 15, 15, OUT)
name("StatusCode", ws, f"K{r0}:K{r1}")
name("StatusLookup", ws, f"K{r0}:N{r1}")
name("StatusOrders", ws, f"O{r0}:O{r1}")
widths(ws, {"J": 10, "K": 14, "L": 13, "M": 12, "N": 12, "O": 10})

# customer sample (15 rows) + cardinality note (full 45,101 rows in PostgreSQL p08.customer & 06-analytics/model/customer.csv)
cust_sample = load_model("customer").head(15)
table(ws, 15, 10, "customer (sampel 15 dari 45.101 baris)", cust_sample,
      "PK customer_id · FK account_id, state_code · tabel penuh di p08.customer & 06-analytics/model/customer.csv")

# ---------------------------------------------------------- 07_FACT_ORDER
ws = wb.create_sheet("07_FACT_ORDER")
fact = load_model("fact_order")[
    ["order_id", "date_key", "geography_key", "status_key", "order_count",
     "delivered_eval_flag", "on_time_flag", "late_flag", "canceled_flag",
     "lead_time_days", "days_vs_estimate"]
]
ws.append(list(fact.columns))
for values in fact.itertuples(index=False):
    ws.append([values[0]] + [
        None if v == "" else int(v) for v in values[1:]
    ])
header(ws, 1, 1, list(fact.columns))
ws.auto_filter.ref = f"A1:K{len(fact) + 1}"
widths(ws, {"A": 34, "B": 11, "C": 14, "D": 11, "E": 12, "F": 16, "G": 13, "H": 10, "I": 13, "J": 14, "K": 15})
name("FactOrderId", ws, f"A2:A{len(fact) + 1}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis ketepatan pengiriman e-commerce · Olist 2017 (Brasil)"
ws["A1"].font = TITLE


def kpi_block(r):
    ws.cell(r, 1, "A. Angka utama (2017)").font = BOLD
    header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
    rows = [
        ("Total pesanan", "=COUNTA(CleanOrderId)", INT, "Semua pesanan dengan purchase_date tahun 2017"),
        ("Pesanan delivered bertanggal", "=SUM(CleanEval)", INT, "order_status = delivered dan delivered_date tidak NULL"),
        ("Tepat estimasi", "=SUM(CleanOnTime)", INT, "delivered_date <= estimated_date"),
        ("Terlambat", "=SUM(CleanLate)", INT, "delivered_date > estimated_date"),
        ("Tingkat tepat estimasi", f"=B{r+4}/B{r+3}", PCT, "Tepat estimasi / delivered bertanggal"),
        ("Tingkat terlambat", f"=B{r+5}/B{r+3}", PCT, "Terlambat / delivered bertanggal"),
        ("Pesanan batal", "=SUM(CleanCanceled)", INT, "order_status = canceled"),
        ("Tingkat batal", f"=B{r+8}/B{r+2}", PCT, "Batal / total pesanan"),
        ("Rata-rata lead time (hari)", "=AVERAGEIF(CleanEval,1,CleanLeadTime)", DEC, "delivered_date - purchase_date (hari kalender)"),
        ("Negara bagian (UF)", "=COUNTA(StateCode)", INT, "Entitas di brazil_state"),
    ]
    for i, (label, f, fmt, d) in enumerate(rows, start=r + 2):
        ws.cell(i, 1, label)
        ws.cell(i, 2, f).number_format = fmt
        ws.cell(i, 3, d)
    body(ws, r + 2, r + 1 + len(rows), 1, 3)
    body(ws, r + 2, r + 1 + len(rows), 2, 2, OUT)
    name("TotalOrders", ws, f"B{r+2}")
    name("TotalDeliveredEval", ws, f"B{r+3}")
    name("TotalLate", ws, f"B{r+5}")
    return r + 2 + len(rows) + 1


def grouped(r, title, question, labels, crit_range, label_header="Kategori"):
    ws.cell(r, 1, title).font = BOLD
    if question:
        ws.cell(r + 1, 1, question).font = NOTE
    heads = [label_header, "Pesanan", "Delivered", "Terlambat", "Tingkat terlambat",
             "Porsi terlambat", "Batal", "Tingkat batal", "Lead time (hari)"]
    header(ws, r + 2, 1, heads)
    for i, label in enumerate(labels, start=r + 3):
        ws.cell(i, 1, label)
        ws.cell(i, 2, f"=COUNTIFS({crit_range},A{i})").number_format = INT
        ws.cell(i, 3, f"=SUMIFS(CleanEval,{crit_range},A{i})").number_format = INT
        ws.cell(i, 4, f"=SUMIFS(CleanLate,{crit_range},A{i})").number_format = INT
        ws.cell(i, 5, f'=IF(C{i}=0,"",D{i}/C{i})').number_format = PCT
        ws.cell(i, 6, f"=D{i}/TotalLate").number_format = PCT
        ws.cell(i, 7, f"=SUMIFS(CleanCanceled,{crit_range},A{i})").number_format = INT
        ws.cell(i, 8, f'=IF(B{i}=0,"",G{i}/B{i})').number_format = PCT
        ws.cell(i, 9, f'=IF(C{i}=0,"",AVERAGEIFS(CleanLeadTime,{crit_range},A{i},CleanEval,1))').number_format = DEC
    last = r + 2 + len(labels)
    body(ws, r + 3, last, 1, 9)
    body(ws, r + 3, last, 2, 9, OUT)
    return last + 2


r = kpi_block(3)

# B. Monthly trend
months = pd.read_csv(analysis / "monthly.csv").month_start
ws.cell(r, 1, "B. Tren bulanan (2017)").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: Bulan mana tingkat keterlambatan melonjak?").font = NOTE
header(ws, r + 2, 1, ["Bulan", "Pesanan", "Delivered", "Terlambat", "Tingkat terlambat",
                      "Porsi terlambat", "Batal", "Tingkat batal", "Lead time (hari)"])
for i, m in enumerate(months, start=r + 3):
    ws.cell(i, 1, iso(m)).number_format = "mmm yyyy"
    ws.cell(i, 2, f"=COUNTIFS(CleanMonth,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanEval,CleanMonth,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanLate,CleanMonth,A{i})").number_format = INT
    ws.cell(i, 5, f'=IF(C{i}=0,"",D{i}/C{i})').number_format = PCT
    ws.cell(i, 6, f"=D{i}/TotalLate").number_format = PCT
    ws.cell(i, 7, f"=SUMIFS(CleanCanceled,CleanMonth,A{i})").number_format = INT
    ws.cell(i, 8, f'=IF(B{i}=0,"",G{i}/B{i})').number_format = PCT
    ws.cell(i, 9, f"=AVERAGEIFS(CleanLeadTime,CleanMonth,A{i},CleanEval,1)").number_format = DEC
body(ws, r + 3, r + 14, 1, 9)
body(ws, r + 3, r + 14, 2, 9, OUT)
r += 16

# C. Quarterly + RJ sensitivity
ws.cell(r, 1, "C. Tingkat terlambat per kuartal: Semua negara bagian vs Tanpa RJ vs RJ").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: Seberapa besar kontribusi Rio de Janeiro pada lonjakan Q4?").font = NOTE
header(ws, r + 2, 1, ["Irisan", "Q1", "Q2", "Q3", "Q4"])
quarters = [(1, 3), (4, 6), (7, 9), (10, 12)]
q_specs = [
    ("Semua negara bagian", None),
    ("Tanpa Rio de Janeiro (RJ)", 'CleanState,"<>RJ"'),
    ("Rio de Janeiro (RJ)", 'CleanState,"RJ"'),
    ("Wilayah Nordeste", 'CleanRegion,"Nordeste"'),
]
for k, (label, extra) in enumerate(q_specs):
    i = r + 3 + k
    ws.cell(i, 1, label)
    for q, (m0, m1) in enumerate(quarters):
        window = f'CleanMonth,">="&DATE(2017,{m0},1),CleanMonth,"<="&DATE(2017,{m1},1)'
        crit = f"{extra},{window}" if extra else window
        ws.cell(i, 2 + q, f"=SUMIFS(CleanLate,{crit})/SUMIFS(CleanEval,{crit})").number_format = PCT
body(ws, r + 3, r + 6, 1, 5)
body(ws, r + 3, r + 6, 2, 5, OUT)
r += 9

# D. IBGE Region
regions = pd.read_csv(analysis / "region.csv").ibge_region
r = grouped(r, "D. Makro-wilayah IBGE", "Pertanyaan: Wilayah mana mengalami keterlambatan tertinggi?",
            list(regions), "CleanRegion", label_header="Wilayah IBGE")

# E. Top 15 states by late count
states_df = pd.read_csv(analysis / "state.csv")
r = grouped(r, "E. 15 negara bagian dengan jumlah keterlambatan terbanyak",
            "Diurutkan berdasarkan jumlah pesanan terlambat (tertinggi ke terendah).",
            list(states_df.customer_state.head(15)), "CleanState", label_header="UF")

# F. Status pesanan
statuses = pd.read_csv(analysis / "status.csv").order_status
ws.cell(r, 1, "F. Distribusi status pesanan").font = BOLD
header(ws, r + 2, 1, ["Status", "Pesanan", "Porsi pesanan"])
for i, st in enumerate(statuses, start=r + 3):
    ws.cell(i, 1, st)
    ws.cell(i, 2, f"=COUNTIFS(CleanStatus,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalOrders").number_format = PCT
last = r + 2 + len(statuses)
body(ws, r + 3, last, 1, 3)
body(ws, r + 3, last, 2, 3, OUT)

widths(ws, {"A": 34, "B": 12, "C": 12, "D": 12, "E": 16, "F": 15, "G": 10, "H": 13, "I": 15})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris 02_CLEAN_DATA = SQL", int(kpi.orders), "=COUNTA(CleanOrderId)"),
    ("Baris 07_FACT_ORDER = SQL", int(kpi.orders), "=COUNTA(FactOrderId)"),
    ("Pesanan delivered bertanggal", int(kpi.delivered_eval), "=SUM(CleanEval)"),
    ("Pesanan tepat estimasi", int(kpi.on_time), "=SUM(CleanOnTime)"),
    ("Pesanan terlambat", int(kpi.late), "=SUM(CleanLate)"),
    ("on_time + late = delivered_eval", int(kpi.delivered_eval), "=SUM(CleanOnTime)+SUM(CleanLate)"),
    ("Pesanan batal (canceled)", int(kpi.canceled), "=SUM(CleanCanceled)"),
    ("Pesanan unavailable", int(kpi.unavailable), '=COUNTIF(CleanStatus,"unavailable")'),
    ("Negara bagian (UF)", int(kpi.states), "=COUNTA(StateCode)"),
    ("Negara bagian tanpa pesanan (yatim)", 0, "=COUNTIF(StateOrders,0)"),
    ("Status tanpa pesanan (yatim)", 0, "=COUNTIF(StatusOrders,0)"),
    ("Jumlah pesanan per negara bagian = total", int(kpi.orders), "=SUM(StateOrders)"),
    ("Jumlah pesanan per status = total", int(kpi.orders), "=SUM(StatusOrders)"),
    ("Lead time negatif", 0, '=COUNTIF(CleanLeadTime,"<0")'),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL <-> spreadsheet"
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
    ("order_id", "char(32)", "olist_orders_dataset", "Pengenal unik pesanan (hash anonim 32 karakter)", "0"),
    ("customer_id", "char(32)", "olist_orders/customers", "Pengenal pembeli per pesanan (1:1 dengan order_id)", "0"),
    ("order_status", "text", "olist_orders_dataset", "Kode status pesanan Olist (8 nilai)", "0"),
    ("status_group", "text", "turunan (VLOOKUP)", "Kelompok status: delivered, canceled, unavailable, in_progress", "0"),
    ("purchase_date", "date", "order_purchase_timestamp", "Tanggal pembelian (waktu lokal Brasil, ISO YYYY-MM-DD)", "0"),
    ("month_start", "date", "turunan", "Awal bulan purchase_date", "0"),
    ("approved_date", "date", "order_approved_at", "Tanggal persetujuan pembayaran", "72"),
    ("carrier_date", "date", "order_delivered_carrier_date", "Tanggal serah ke kurir", "1.144"),
    ("delivered_date", "date", "order_delivered_customer_date", "Tanggal diterima pelanggan", "1.675"),
    ("estimated_date", "date", "order_estimated_delivery_date", "Tanggal estimasi tiba ke pelanggan (bukan SLA kontrak kurir)", "0"),
    ("customer_state", "char(2)", "olist_customers_dataset", "Kode negara bagian pelanggan (27 UF Brasil)", "0"),
    ("state_name", "text", "referensi IBGE", "Nama resmi negara bagian dari 02-data/reference/brazil_state.csv", "0"),
    ("ibge_region", "text", "referensi IBGE", "Makro-wilayah IBGE (Norte, Nordeste, Centro-Oeste, Sudeste, Sul)", "0"),
    ("delivered_eval_flag", "0/1", "turunan", "1 jika order_status=delivered dan delivered_date ada (penyebut SLA)", "0"),
    ("on_time_flag", "0/1", "turunan", "1 jika delivered_eval_flag=1 dan delivered_date <= estimated_date", "0"),
    ("late_flag", "0/1", "turunan", "1 jika delivered_eval_flag=1 dan delivered_date > estimated_date", "0"),
    ("canceled_flag", "0/1", "turunan", "1 jika order_status = canceled", "0"),
    ("lead_time_days", "integer", "turunan", "delivered_date - purchase_date dalam hari kalender (kosong jika eval=0)", "1.675"),
    ("days_vs_estimate", "integer", "turunan", "delivered_date - estimated_date (>0 berarti terlambat sekian hari)", "1.675"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber Olist", "Definisi", "Null"])
for i, values in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 34, "B": 14, "C": 28, "D": 56, "E": 12})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "08 · Pengiriman melewati estimasi | Olist Brasil 2017"
ws["A1"].font = TITLE
readme = [
    ("Pertanyaan", "Periode dan wilayah mana perlu tinjauan kiriman terlambat?"),
    ("Sumber", "Olist Brazilian E-Commerce Public Dataset (Kaggle, v2) · CC BY-NC-SA 4.0 · studi nonkomersial, tanpa publikasi raw mentah"),
    ("Kelas data", "Observasi (bukan simulasi). Estimasi adalah janji ke pelanggan, bukan SLA kontrak kurir."),
    ("Cakupan", "Brasil (27 negara bagian) · 1 Jan–31 Des 2017 (satu-satunya tahun kalender 12 bulan penuh di Olist; 2016 hanya 329 baris, 2018 terpotong Agustus)"),
    ("Grain", "1 baris = 1 pesanan (order_id) · 45.101 baris"),
    ("Definisi SLA", "Tepat estimasi = delivered dengan delivered_date <= estimated_date / delivered bertanggal (43.426 pesanan; 2 pesanan delivered tanpa tanggal dikecualikan)"),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)
r = 5 + len(readme)
ws.cell(r, 1, "Navigasi").font = BOLD
tabs = [
    ("01_RAW_DATA", "Irisan 2017 nilai asli Olist (orders + customer_state), ditandai warna anomali", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar bersih + flag 0/1 + VLOOKUP IBGE (sumber Looker Studio, A1:S45102)", len(clean)),
    ("03_CLEANING_LOG", "Log before -> after dengan contoh order_id asli dan verifikasi rumus ke RAW", None),
    ("04_1NF", "Audit atomisitas 1NF (tidak diperlukan pemecahan tabel)", None),
    ("05_2NF", "Audit kunci tunggal 2NF (otomatis terpenuhi)", None),
    ("06_3NF", "Dependensi transitif + tabel referensi brazil_state (27), order_status (8), sampel customer", 35),
    ("07_FACT_ORDER", "Tabel fakta pesanan dari star schema PostgreSQL (p08.fact_order)", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan COUNTIFS/SUMIFS/AVERAGEIFS per bulan, kuartal, wilayah, UF, dan status", None),
    ("09_QA_DICTIONARY", "14 kontrol rekonsiliasi PostgreSQL <-> Sheets + kamus data 19 kolom", None),
]
header(ws, r + 1, 1, ["Tab", "Isi", "Baris data"])
for i, (t, d, nrows) in enumerate(tabs, start=r + 2):
    ws.cell(i, 1, t)
    ws.cell(i, 2, d).alignment = WRAP
    if nrows is not None:
        ws.cell(i, 3, nrows).number_format = INT
body(ws, r + 2, r + 1 + len(tabs), 1, 3)
widths(ws, {"A": 22, "B": 92, "C": 12})

for sheet in wb:
    sheet.sheet_view.showGridLines = False
for label, ref in names.items():
    wb.defined_names[label] = DefinedName(label, attr_text=ref)

out = root / "03-spreadsheet/Olist-2017.xlsx"
wb.save(out)
total_cells = sum(s.max_row * s.max_column for s in wb)
size_mb = out.stat().st_size / (1024 * 1024)
print(f"{out} | tabs={len(wb.sheetnames)} | cells={total_cells:,} | size={size_mb:.2f} MB | names={len(names)}")
