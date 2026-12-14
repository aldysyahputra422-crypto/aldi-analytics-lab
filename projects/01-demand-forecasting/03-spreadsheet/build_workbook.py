"""Build the 10-tab Project 01 workbook from City 3 clean CSV and PostgreSQL exports.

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
FILL = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color=GRID)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INT, DEC2, DEC4, PCT, DAY = "#,##0", "#,##0.00", "0.0000", "0.0%", "yyyy-mm-dd"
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


def load_model(t):
    return pd.read_csv(model / f"{t}.csv")


iso = date.fromisoformat

# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(root / "02-data/forecast_raw_public.csv")
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:{col(raw.shape[1])}{nr}"
widths(ws_raw, {
    "A": 8, "B": 10, "C": 12, "D": 12, "E": 12, "F": 12, "G": 11, "H": 12,
    "I": 12, "J": 28, "K": 14, "L": 28, "M": 10, "N": 10, "O": 10,
    "P": 10, "Q": 12, "R": 12, "S": 12,
})
# Corporate conditional formatting: Blue = multi-value 24-hour vectors; Orange = non-standard discount=0;
# Yellow = censored zero sale on stockout day / full 16h daytime stockout.
mark(ws_raw, f"J2:J{nr}", 'ISNUMBER(SEARCH(",",J2))', BLUE)
mark(ws_raw, f"L2:L{nr}", 'ISNUMBER(SEARCH(",",L2))', BLUE)
mark(ws_raw, f"M2:M{nr}", "M2=0", ORANGE)
mark(ws_raw, f"K2:K{nr}", "K2=16", YELLOW)
mark(ws_raw, f"I2:I{nr}", "AND(I2=0,K2>0)", YELLOW)
legend(ws_raw, 1, 21, [
    (BLUE, "0,0.1,0.2,...", "Multi-nilai (24 jam dalam satu sel) → dipecah ke 04_1NF"),
    (ORANGE, "0", "discount = 0 (tidak standar; 1 = harga penuh) → ditandai tanpa imputasi"),
    (YELLOW, "0 / 16 jam", "Penjualan 0 saat stockout atau kosong penuh 16 jam (tersensor)"),
])
for label, letter in {
    "RawStore": "B", "RawProduct": "G", "RawSale": "I", "RawHoursSale": "J",
    "RawOosCnt": "K", "RawHoursOos": "L", "RawDiscount": "M", "RawActivity": "O",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
mart = pd.read_csv(root / "06-analytics/reporting_mart.csv")
ws = wb.create_sheet("02_CLEAN_DATA")
clean_cols = [
    "obs_id", "dt", "day_name", "holiday_flag", "store_label", "store_id",
    "mgmt_group_label", "management_group_id", "first_cat_label", "first_category_id",
    "product_label", "product_id", "stockout_band",
    "sale_amount", "pred_lag7", "pred_ma4",
    "abs_err_lag7", "abs_err_ma4", "signed_err_lag7", "signed_err_ma4",
    "stockout_hours", "stockout_day_flag", "full_day_oos_flag", "zero_sale_flag",
    "discount", "discount_zero_flag", "activity_flag", "train4w_oos_days",
]
ws.append(clean_cols)
for i, r in enumerate(mart.itertuples(index=False), start=2):
    ws.append([
        int(r.obs_id), iso(r.dt), r.day_name, int(r.holiday_flag),
        r.store_label, int(r.store_id),
        r.mgmt_group_label, int(r.management_group_id),
        r.first_cat_label, int(r.first_category_id),
        r.product_label, int(r.product_id),
        r.stockout_band,
        float(r.sale_amount), float(r.pred_lag7), float(r.pred_ma4),
        f"=ABS(O{i}-N{i})", f"=ABS(P{i}-N{i})", f"=O{i}-N{i}", f"=P{i}-N{i}",
        int(r.stockout_hours), f"=IF(U{i}>0,1,0)", f"=IF(U{i}=16,1,0)", f"=IF(N{i}=0,1,0)",
        float(r.discount), f"=IF(Y{i}=0,1,0)", int(r.activity_flag), int(r.train4w_oos_days),
    ])
n = len(mart) + 1
header(ws, 1, 1, clean_cols)
for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=2, max_col=2):
    cell.number_format = DAY
for c_idx in (14, 15, 16, 17, 18, 19, 20, 25):
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=c_idx, max_col=c_idx):
        cell.number_format = DEC4
ws.auto_filter.ref = f"A1:AB{n}"
mark(ws, f"Y2:Y{n}", "Y2=0", ORANGE)
mark(ws, f"U2:U{n}", "U2=16", YELLOW)
legend(ws, 1, 30, [
    (ORANGE, "0.0000", "discount = 0 ditandai discount_zero_flag = 1 (tidak diimputasi)"),
    (YELLOW, "16", "Kosong penuh 16 jam (06–21); ditandai full_day_oos_flag = 1"),
])
widths(ws, {
    "A": 9, "B": 12, "C": 9, "D": 11, "E": 11, "F": 9, "G": 14, "H": 12,
    "I": 12, "J": 12, "K": 11, "L": 10, "M": 18, "N": 12, "O": 11, "P": 11,
    "Q": 12, "R": 12, "S": 13, "T": 13, "U": 13, "V": 14, "W": 14, "X": 12,
    "Y": 10, "Z": 14, "AA": 12, "AB": 14,
})
for label, letter in {
    "CleanObsId": "A", "CleanDt": "B", "CleanHoliday": "D", "CleanStoreLabel": "E",
    "CleanStoreId": "F", "CleanMgmtLabel": "G", "CleanMgmtId": "H",
    "CleanCatLabel": "I", "CleanCatId": "J", "CleanProductLabel": "K",
    "CleanProductId": "L", "CleanBand": "M", "CleanSale": "N",
    "CleanPredLag7": "O", "CleanPredMa4": "P", "CleanAbsLag7": "Q",
    "CleanAbsMa4": "R", "CleanSignedLag7": "S", "CleanSignedMa4": "T",
    "CleanOosHours": "U", "CleanOosDay": "V", "CleanFullOos": "W",
    "CleanZeroSale": "X", "CleanDiscount": "Y", "CleanDiscZero": "Z",
    "CleanActivity": "AA", "CleanTrainOos": "AB",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after (Kota 3, FreshRetailNet-50K)"
ws["A1"].font = TITLE


def first_key(mask):
    row = raw.loc[mask].iloc[0]
    return f"store={int(row['store_id'])}, sku={int(row['product_id'])}, dt={row['dt']}"


m_disc0 = raw["discount"] == 0
m_act_nd = (raw["activity_flag"] == 1) & (raw["discount"] == 1.0)
m_full_oos = raw["stock_hour6_22_cnt"] == 16
m_zero_oos = (raw["sale_amount"] == 0) & (raw["stock_hour6_22_cnt"] > 0)

changes = [
    ("C1", "city_id, dt", "350.000 baris (18 kota)", "18.536 baris (Kota 3, 7 hari)",
     first_key(raw["city_id"] == 3), "=COUNTA(RawStore)", len(raw)),
    ("C2", "hours_sale, hours_stock_status", "24 angka/sel (koma)", "444.864 baris atomik (1NF)",
     first_key(raw["hours_sale"].str.contains(",")), '=COUNTIF(RawHoursSale,"*,*")', len(raw)),
    ("C3", "discount", "0.0 (harga 0%)", "Tetap 0.0 + discount_zero_flag=1",
     first_key(m_disc0), "=COUNTIF(RawDiscount,0)", int(m_disc0.sum())),
    ("C4", "activity_flag, discount", "activity=1 & discount=1.0", "Dipertahankan (promo non-harga)",
     first_key(m_act_nd), "=COUNTIFS(RawActivity,1,RawDiscount,1)", int(m_act_nd.sum())),
    ("C5", "stock_hour6_22_cnt", "16 (kosong 06–21)", "Ditandai full_day_oos_flag=1",
     first_key(m_full_oos), "=COUNTIF(RawOosCnt,16)", int(m_full_oos.sum())),
    ("C6", "sale_amount, stock_hour6_22_cnt", "sale=0 saat stockout>=1", "Dipertahankan + zero_sale_flag=1",
     first_key(m_zero_oos), '=COUNTIFS(RawSale,0,RawOosCnt,">0")', int(m_zero_oos.sum())),
    ("C7", "pred_lag7, pred_ma4", "Hanya di train.parquet", "Digabung dari train 28 hari (0 bocor)",
     first_key(raw["city_id"] == 3), "=COUNTA(CleanObsId)", len(raw)),
]
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh kunci asli",
                  "Baris (hitung di RAW)", "Baris (log)", "Status"])
for i, (rule, column, before, after, example, formula, rows_cnt) in enumerate(changes, start=4):
    for j, v in enumerate([rule, column, before, after, example], start=1):
        ws.cell(i, j, v)
    if rule == "C2":
        ws.cell(i, 3).fill = BLUE
    elif rule == "C3":
        ws.cell(i, 3).fill = ORANGE
    elif rule in ("C5", "C6"):
        ws.cell(i, 3).fill = YELLOW
    ws.cell(i, 6, formula).number_format = INT
    ws.cell(i, 7, rows_cnt).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}=G{i},"OK","CEK")')
last = 3 + len(changes)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Baris Kota 3 dihapus: 0 · imputasi nilai: 0 · nilai null di sumber: 0").font = NOTE
widths(ws, {"A": 8, "B": 28, "C": 28, "D": 32, "E": 32, "F": 20, "G": 12, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · satu sel satu nilai (ekspansi vektor 24 jam)"
ws["A1"].font = TITLE
ws["A2"] = ("Di PostgreSQL (p01.hourly_observation), 18.536 baris harian dipecah menjadi 444.864 baris atomik "
            "(obs_id, hour_of_day). Nilai harian disimpan sekali di daily_observation agar total harian tidak berganda.")
ws["A2"].font = NOTE

# Sample before -> after (2 real observations with stockouts)
sample_rows = raw[raw["stock_hour6_22_cnt"].between(4, 10)].head(2)
ws["A4"] = "Before (1 sel berisi 24 nilai)"
ws["A4"].font = BOLD
header(ws, 5, 1, ["store_id", "product_id", "dt", "sale_amount", "stock_hour6_22_cnt", "hours_stock_status (24 jam)"])
for i, r in enumerate(sample_rows.itertuples(index=False), start=6):
    vals = [int(r.store_id), int(r.product_id), r.dt, float(r.sale_amount), int(r.stock_hour6_22_cnt), r.hours_stock_status]
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v)
    ws.cell(i, 6).fill = BLUE
body(ws, 6, 5 + len(sample_rows), 1, 6)

ws["A10"] = "After (1 baris = 1 toko x produk x tanggal x jam; contoh 24 jam baris pertama)"
ws["A10"].font = BOLD
header(ws, 11, 1, ["store_id", "product_id", "dt", "hour_of_day", "hour_sale", "is_stockout", "jam_siang_06_21"])
first_r = sample_rows.iloc[0]
hs_vals = [float(x) for x in first_r["hours_sale"].split(",")]
ho_vals = [int(x) for x in first_r["hours_stock_status"].split(",")]
for h in range(24):
    row_i = 12 + h
    ws.cell(row_i, 1, int(first_r["store_id"]))
    ws.cell(row_i, 2, int(first_r["product_id"]))
    ws.cell(row_i, 3, first_r["dt"])
    ws.cell(row_i, 4, h)
    ws.cell(row_i, 5, hs_vals[h]).number_format = DEC2
    ws.cell(row_i, 6, ho_vals[h])
    ws.cell(row_i, 7, 1 if 6 <= h <= 21 else 0)
body(ws, 12, 35, 1, 7)
ws.cell(36, 1, "Rekonsiliasi contoh 24 jam:").font = BOLD
ws.cell(36, 5, "=SUM(E12:E35)").number_format = DEC2
ws.cell(36, 6, "=SUMIFS(F12:F35,G12:G35,1)").number_format = INT
ws.cell(36, 7, '=IF(AND(ABS(E36-D6)<0.001,F36=E6),"OK","CEK")')
body(ws, 36, 36, 5, 7, OUT)

# Full 24-hour stockout profile from PostgreSQL hourly_observation (444,864 rows)
hp = pd.read_csv(analysis / "hourly_profile.csv")
r0, r1 = table(ws, 4, 9, "Profil 24 jam dari 444.864 baris hourly_observation (SQL)", hp,
               "Tingkat stockout siang naik monoton dari 10,9% (jam 07) ke 38,6% (jam 21)")
for r_i in range(r0, r1 + 1):
    ws.cell(r_i, 10).number_format = INT
    ws.cell(r_i, 11).number_format = DEC2
    ws.cell(r_i, 12).number_format = DEC4
    ws.cell(r_i, 13).number_format = INT
    ws.cell(r_i, 14).number_format = PCT
name("HourlyObsTotal", ws, f"J{r0}:J{r1}")
widths(ws, {"A": 12, "B": 12, "C": 12, "D": 13, "E": 16, "F": 38, "G": 16, "H": 3,
            "I": 12, "J": 12, "K": 15, "L": 14, "M": 13, "N": 14})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · memisahkan atribut yang bergantung parsial pada kunci gabungan (store_id, product_id, dt)"
ws["A1"].font = TITLE
header(ws, 3, 1, ["Determinan", "Atribut non-kunci", "Jenis dependensi", "Tabel hasil"])
deps2 = [
    ("dt", "holiday_flag, iso_weekday", "Parsial (hanya bagian tanggal dari kunci gabungan)", "calendar_date"),
    ("(store_id, dt)", "precpt, avg_temperature, avg_humidity, avg_wind_level",
     "Parsial (verified max nunique = 1 per toko x tanggal)", "store_day_weather"),
    ("store_id", "city_id", "Parsial (hanya bagian toko)", "store"),
    ("product_id", "third_category_id..management_group_id", "Parsial (hanya bagian produk)", "product"),
    ("(store_id, product_id, dt)", "sale_amount, stock_hour6_22_cnt, discount, activity_flag, pred_lag7, pred_ma4",
     "Penuh pada seluruh kunci", "daily_observation"),
]
for i, values in enumerate(deps2, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 8, 1, 4)

cal = load_model("calendar_date")
r0, r1 = table(ws, 10, 1, "calendar_date (7 hari eval)", cal, "PK dt")
name("CalDate", ws, f"A{r0}:A{r1}")

weather = load_model("store_day_weather")
r0, r1 = table(ws, 3, 6, f"store_day_weather ({len(weather)} baris = 101 toko x 7 hari)", weather,
               "PK (store_id, dt) · FK ke store dan calendar_date")
name("WeatherStoreId", ws, f"F{r0}:F{r1}")
widths(ws, {"A": 24, "B": 42, "C": 38, "D": 18, "E": 3, "F": 11, "G": 12, "H": 10, "I": 15, "J": 14, "K": 14})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · tanpa dependensi transitif (hierarki produk & toko)"
ws["A1"].font = TITLE
deps3 = [
    ("store_id → city_id", "101 toko, masing-masing tepat 1 kota (Kota 3)", "city, store"),
    ("product_id → third_category_id", "173 produk, max nunique = 1", "product"),
    ("third_category_id → second_category_id", "96 kategori-3, max nunique = 1", "third_category"),
    ("second_category_id → first_category_id", "43 kategori-2, max nunique = 1", "second_category"),
    ("first_category_id → management_group_id", "23 kategori-1 → 7 grup manajemen", "first_category, management_group"),
    ("store_id ↛ management_group_id", "1 toko menjual hingga 7 grup manajemen", "tidak dibuat relasi"),
]
header(ws, 3, 1, ["Dependensi transitif", "Bukti dari data (4,85 juta baris & Kota 3)", "Tabel 3NF"])
for i, values in enumerate(deps3, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 34, "B": 42, "C": 28, "D": 3})

blocks = [
    ("management_group", "PK management_group_id", ["management_group_id"], "CleanMgmtId", 1, "MgmtGroupId"),
    ("first_category", "PK first_category_id · FK management_group_id", ["first_category_id", "management_group_id"],
     "CleanCatId", 1, "FirstCatId"),
    ("second_category", "PK second_category_id · FK first_category_id", ["second_category_id", "first_category_id"],
     None, 1, "SecondCatId"),
    ("third_category", "PK third_category_id · FK second_category_id", ["third_category_id", "second_category_id"],
     None, 1, "ThirdCatId"),
    ("product", "PK product_id · FK third_category_id", ["product_id", "third_category_id"],
     "CleanProductId", 1, "ProductId"),
    ("store", "PK store_id · FK city_id", ["store_id", "city_id"],
     "CleanStoreId", 1, "StoreId"),
]
c = 5
model_counts = {"city": 1, "calendar_date": len(cal), "store_day_weather": len(weather)}
for t, note, fields, clean_range, key_offset, range_name in blocks:
    frame = load_model(t)[fields].copy()
    r0, r1 = table(ws, 3, c, t, frame, note)
    if clean_range:
        hc = c + len(fields)
        header(ws, r0 - 1, hc, ["obs_rows"])
        key = col(c + key_offset - 1)
        for r_i in range(r0, r1 + 1):
            ws.cell(r_i, hc, f"=COUNTIF({clean_range},{key}{r_i})").number_format = INT
        body(ws, r0, r1, hc, hc, OUT)
        name(f"{t.title().replace('_', '')}Rows", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
        extra_w = 1
    else:
        extra_w = 0
    if range_name:
        name(range_name, ws, f"{col(c + key_offset - 1)}{r0}:{col(c + key_offset - 1)}{r1}")
    model_counts[t] = len(frame)
    for j in range(len(fields) + extra_w):
        ws.column_dimensions[col(c + j)].width = 16
    c += len(fields) + extra_w + 1
    ws.column_dimensions[col(c - 1)].width = 3

# ------------------------------------------------------- 07_FACT_FORECAST_EVAL
ws = wb.create_sheet("07_FACT_FORECAST_EVAL")
fact = load_model("daily_observation")
ws.append(list(fact.columns))
for r in fact.itertuples(index=False):
    ws.append([
        int(r.obs_id), int(r.store_id), int(r.product_id), iso(r.dt),
        float(r.sale_amount), int(r.stock_hour6_22_cnt), float(r.discount),
        "TRUE" if str(r.activity_flag).lower() in ("true", "t", "1") else "FALSE",
        float(r.pred_lag7), float(r.pred_ma4), int(r.train4w_oos_days),
    ])
header(ws, 1, 1, list(fact.columns))
for (cell,) in ws.iter_rows(min_row=2, max_row=len(fact) + 1, min_col=4, max_col=4):
    cell.number_format = DAY
ws.auto_filter.ref = f"A1:K{len(fact) + 1}"
widths(ws, {col(i + 1): w for i, w in enumerate([10, 10, 11, 12, 12, 16, 10, 12, 11, 11, 15])})
name("FactObsId", ws, f"A2:A{len(fact) + 1}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis akurasi ramalan & stockout · Kota 3 (2024-06-26 s.d. 2024-07-02)"
ws["A1"].font = TITLE

# A. KPI block
ws["A3"] = "A. Angka utama (Kota 3, 7 hari evaluasi)"
ws["A3"].font = BOLD
header(ws, 4, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total baris evaluasi", "=COUNTA(CleanObsId)", INT, "Toko x produk x tanggal (2.648 deret x 7 hari)"),
    ("Total penjualan aktual (indeks)", "=SUM(CleanSale)", DEC2, "sale_amount ternormalisasi (bukan unit/rupiah)"),
    ("Total prediksi MA4 (4 mgg hari sama)", "=SUM(CleanPredMa4)", DEC2, "Rata-rata 4 hari sepekan sama di train"),
    ("WAPE MA4", "=SUM(CleanAbsMa4)/SUM(CleanSale)", PCT, "SUM(|pred_ma4 - aktual|) / SUM(aktual)"),
    ("WAPE Lag-7 (baseline naif)", "=SUM(CleanAbsLag7)/SUM(CleanSale)", PCT, "SUM(|pred_lag7 - aktual|) / SUM(aktual)"),
    ("MAE MA4", "=AVERAGE(CleanAbsMa4)", DEC4, "Rata-rata |pred_ma4 - aktual| per baris"),
    ("MAE Lag-7", "=AVERAGE(CleanAbsLag7)", DEC4, "Rata-rata |pred_lag7 - aktual| per baris"),
    ("Bias MA4", "=SUM(CleanSignedMa4)/SUM(CleanSale)", PCT, "SUM(pred_ma4 - aktual) / SUM(aktual)"),
    ("Hari dengan stockout (>=1 jam)", "=SUM(CleanOosDay)", INT, "Baris dengan stock_hour6_22_cnt > 0"),
    ("Persentase hari stockout", "=B13/B5", PCT, "Hari stockout / total baris evaluasi"),
    ("Persentase jam stockout (06–21)", "=SUM(CleanOosHours)/(B5*16)", PCT, "Total jam kosong / (baris x 16 jam)"),
    ("Baris kosong penuh (16/16 jam)", "=SUM(CleanFullOos)", INT, "stock_hour6_22_cnt = 16"),
]
for i, (label, f, fmt, d) in enumerate(kpi_rows, start=5):
    ws.cell(i, 1, label)
    ws.cell(i, 2, f).number_format = fmt
    ws.cell(i, 3, d)
body(ws, 5, 4 + len(kpi_rows), 1, 3)
body(ws, 5, 4 + len(kpi_rows), 2, 2, OUT)
name("TotalAbsErrMa4", ws, "B8")


def grouped_forecast(r, title, question, labels, crit_range, label_header="Segmen", is_date=False):
    ws.cell(r, 1, title).font = BOLD
    if question:
        ws.cell(r + 1, 1, question).font = NOTE
    heads = [label_header, "Baris", "Aktual", "Abs Err MA4", "WAPE Lag-7", "WAPE MA4", "Bias MA4", "Hari OOS", "% Hari OOS"]
    header(ws, r + 2, 1, heads)
    for k, lab in enumerate(labels):
        i = r + 3 + k
        cell = ws.cell(i, 1, iso(lab) if is_date else lab)
        if is_date:
            cell.number_format = DAY
        ws.cell(i, 2, f"=COUNTIFS({crit_range},A{i})").number_format = INT
        ws.cell(i, 3, f"=SUMIFS(CleanSale,{crit_range},A{i})").number_format = DEC2
        ws.cell(i, 4, f"=SUMIFS(CleanAbsMa4,{crit_range},A{i})").number_format = DEC2
        ws.cell(i, 5, f'=IF(C{i}=0,"",SUMIFS(CleanAbsLag7,{crit_range},A{i})/C{i})').number_format = PCT
        ws.cell(i, 6, f'=IF(C{i}=0,"",D{i}/C{i})').number_format = PCT
        ws.cell(i, 7, f'=IF(C{i}=0,"",SUMIFS(CleanSignedMa4,{crit_range},A{i})/C{i})').number_format = PCT
        ws.cell(i, 8, f"=SUMIFS(CleanOosDay,{crit_range},A{i})").number_format = INT
        ws.cell(i, 9, f'=IF(B{i}=0,"",H{i}/B{i})').number_format = PCT
    last_r = r + 2 + len(labels)
    body(ws, r + 3, last_r, 1, 9)
    body(ws, r + 3, last_r, 2, 9, OUT)
    return last_r + 2


r = 19
# B. Stockout split (0 vs >=1h)
ws.cell(r, 1, "B. Perbandingan akurasi: hari tersedia vs hari stockout").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: mengapa bias keseluruhan (-1,7%) terlihat kecil?").font = NOTE
header(ws, r + 2, 1, ["Status stok (flag)", "Baris", "Aktual", "Abs Err MA4", "WAPE Lag-7", "WAPE MA4", "Bias MA4", "Penjualan = 0"])
for k, flag in enumerate([0, 1]):
    i = r + 3 + k
    ws.cell(i, 1, flag)
    ws.cell(i, 2, f"=COUNTIFS(CleanOosDay,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanSale,CleanOosDay,A{i})").number_format = DEC2
    ws.cell(i, 4, f"=SUMIFS(CleanAbsMa4,CleanOosDay,A{i})").number_format = DEC2
    ws.cell(i, 5, f"=SUMIFS(CleanAbsLag7,CleanOosDay,A{i})/C{i}").number_format = PCT
    ws.cell(i, 6, f"=D{i}/C{i}").number_format = PCT
    ws.cell(i, 7, f"=SUMIFS(CleanSignedMa4,CleanOosDay,A{i})/C{i}").number_format = PCT
    ws.cell(i, 8, f"=SUMIFS(CleanZeroSale,CleanOosDay,A{i})").number_format = INT
body(ws, r + 3, r + 4, 1, 8)
body(ws, r + 3, r + 4, 2, 8, OUT)
r += 7

# C. Stockout band
bands = pd.read_csv(analysis / "stockout_band.csv")["stockout_band"].tolist()
r = grouped_forecast(r, "C. Akurasi menurut tingkat keparahan stockout",
                     "Pertanyaan: pada pita jam kosong mana WAPE dan bias melonjak?",
                     bands, "CleanBand", "Pita stockout")

# D. Daily trend
dates = pd.read_csv(analysis / "daily.csv")["dt"].tolist()
r = grouped_forecast(r, "D. Tren harian evaluasi (7 hari)",
                     "Sabtu–Minggu (29–30 Jun) berstatus libur/akhir pekan: penjualan dan stockout memuncak.",
                     dates, "CleanDt", "Tanggal", is_date=True)

# E. Management group
mgs = pd.read_csv(analysis / "mgmt_group.csv")["mgmt_group_label"].tolist()
r = grouped_forecast(r, "E. Grup manajemen (diurutkan menurut total error absolut MA4)",
                     "MG 6 menyumbang 62,2% total error absolut; MG 2 satu-satunya grup di mana Lag-7 mengungguli MA4.",
                     mgs, "CleanMgmtLabel", "Grup manajemen")

# F. Top 12 stores by abs_err_ma4
top_stores = pd.read_csv(analysis / "store.csv")["store_label"].head(12).tolist()
r = grouped_forecast(r, "F. 12 toko dengan error absolut MA4 terbesar",
                     "Antrean penelaahan per toko sebelum pemesanan berikutnya.",
                     top_stores, "CleanStoreLabel", "Toko")

# G. Top 12 products by abs_err_ma4
top_prods = pd.read_csv(analysis / "product.csv")["product_label"].head(12).tolist()
r = grouped_forecast(r, "G. 12 produk dengan error absolut MA4 terbesar",
                     "SKU 92, 316, 188, 44, 280 (MG 6) punya stockout tinggi; SKU 834 (MG 0) tinggi error tanpa stockout.",
                     top_prods, "CleanProductLabel", "Produk")

widths(ws, {"A": 34, "B": 11, "C": 12, "D": 13, "E": 12, "F": 12, "G": 12, "H": 12, "I": 12})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu (SQL ↔ Sheets) dan kamus data"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris 02_CLEAN_DATA = SQL", int(kpi.rows), "=COUNTA(CleanObsId)", INT),
    ("Baris 07_FACT_FORECAST_EVAL = SQL", int(kpi.rows), "=COUNTA(FactObsId)", INT),
    ("Total penjualan aktual (sale_amount)", round(float(kpi.total_actual), 4), "=SUM(CleanSale)", DEC4),
    ("Total prediksi Lag-7", round(float(kpi.total_pred_lag7), 4), "=SUM(CleanPredLag7)", DEC4),
    ("Total prediksi MA4", round(float(kpi.total_pred_ma4), 4), "=SUM(CleanPredMa4)", DEC4),
    ("Total error absolut Lag-7", round(float(kpi.total_abs_err_lag7), 4), "=SUM(CleanAbsLag7)", DEC4),
    ("Total error absolut MA4", round(float(kpi.total_abs_err_ma4), 4), "=SUM(CleanAbsMa4)", DEC4),
    ("Hari stockout (>=1 jam)", int(kpi.stockout_days), "=SUM(CleanOosDay)", INT),
    ("Total jam stockout (06–21)", int(kpi.stockout_hours), "=SUM(CleanOosHours)", INT),
    ("Baris kosong penuh (16 jam)", int(kpi.full_day_oos_rows), "=SUM(CleanFullOos)", INT),
    ("Baris penjualan nol", int(kpi.zero_sale_rows), "=SUM(CleanZeroSale)", INT),
    ("Baris discount = 0", int(kpi.discount_zero_rows), "=SUM(CleanDiscZero)", INT),
    ("Jumlah toko unik (3NF)", int(kpi.stores), "=COUNTA(StoreId)", INT),
    ("Jumlah produk unik (3NF)", int(kpi.products), "=COUNTA(ProductId)", INT),
    ("Toko tanpa observasi (yatim)", 0, "=COUNTIF(StoreRows,0)", INT),
    ("Produk tanpa observasi (yatim)", 0, "=COUNTIF(ProductRows,0)", INT),
    ("Jumlah baris per grup manajemen = total", int(kpi.rows), "=SUM(ManagementGroupRows)", INT),
    ("Baris hourly_observation (1NF, 24x18.536)", 444864, "=SUM(HourlyObsTotal)", INT),
]
ws["A3"] = "A. Rekonsiliasi PostgreSQL (p01) ↔ spreadsheet"
ws["A3"].font = BOLD
header(ws, 4, 1, ["Kontrol", "Nilai SQL", "Hitung ulang di Sheets", "Selisih", "Status"])
for i, (label, expected, formula, fmt) in enumerate(checks, start=5):
    ws.cell(i, 1, label)
    ws.cell(i, 2, expected).number_format = fmt
    ws.cell(i, 3, formula).number_format = fmt
    ws.cell(i, 4, f"=C{i}-B{i}").number_format = fmt
    ws.cell(i, 5, f'=IF(ABS(D{i})<0.005,"OK","CEK")')
last = 4 + len(checks)
body(ws, 5, last, 1, 5)
body(ws, 5, last, 3, 5, OUT)

r = last + 2
dictionary = [
    ("obs_id", "integer", "turunan", "Kunci pengganti unik 1..18.536 untuk (store_id, product_id, dt)", "0"),
    ("dt", "date", "dt", "Tanggal evaluasi (2024-06-26 s.d. 2024-07-02)", "0"),
    ("day_name / holiday_flag", "text / 0-1", "turunan / holiday_flag", "Nama hari (Senin–Minggu) dan penanda hari libur/akhir pekan", "0"),
    ("store_label / store_id", "text / int", "store_id", "Pengenal toko anonim di Kota 3 (101 toko)", "0"),
    ("mgmt_group_label / management_group_id", "text / int", "management_group_id", "Grup manajemen teratas (7 grup)", "0"),
    ("first_cat_label / first_category_id", "text / int", "first_category_id", "Kategori produk tingkat 1 (23 kategori)", "0"),
    ("product_label / product_id", "text / int", "product_id", "Pengenal produk/SKU anonim (173 produk)", "0"),
    ("stockout_band", "text", "turunan", "Pita jam kosong siang: 0 jam, 1-4 jam, 5-11 jam, 12-16 jam (parah)", "0"),
    ("sale_amount", "numeric", "sale_amount", "Indeks penjualan harian ternormalisasi (bukan unit fisik/rupiah)", "0"),
    ("pred_lag7", "numeric", "train.parquet", "Ramalan baseline lag 7 hari dari train (tanpa melihat eval)", "0"),
    ("pred_ma4", "numeric", "train.parquet", "Rata-rata 4 hari sepekan sama dari train 2024-05-29..06-25", "0"),
    ("abs_err_lag7 / abs_err_ma4", "numeric", "turunan", "|prediksi - sale_amount| untuk WAPE dan MAE", "0"),
    ("signed_err_lag7 / signed_err_ma4", "numeric", "turunan", "prediksi - sale_amount (+ = over-forecast, - = under-forecast)", "0"),
    ("stockout_hours", "integer", "stock_hour6_22_cnt", "Jumlah jam kosong pada jendela 06:00–21:00 (0..16 jam)", "0"),
    ("stockout_day_flag", "0/1", "turunan", "1 jika stockout_hours >= 1", "0"),
    ("full_day_oos_flag", "0/1", "turunan", "1 jika stockout_hours = 16 (kosong sepanjang jam operasi)", "0"),
    ("zero_sale_flag", "0/1", "turunan", "1 jika sale_amount = 0", "0"),
    ("discount / discount_zero_flag", "numeric / 0-1", "discount", "Pengali harga (1,0 = tanpa diskon); flag 1 jika discount = 0", "0"),
    ("activity_flag", "0/1", "activity_flag", "Penanda kegiatan promosi dari sumber", "0"),
    ("train4w_oos_days", "integer", "train.parquet", "Jumlah hari stockout (0..4) pada 4 hari sepekan sama di train", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber", "Definisi", "Null"])
for i, values in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 38, "B": 14, "C": 22, "D": 56, "E": 10})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "01 · Akurasi ramalan permintaan saat stok kosong | FreshRetailNet-50K (Kota 3)"
ws["A1"].font = TITLE
readme = [
    ("Kelas data", "OBSERVASI (FreshRetailNet-50K, Dingdong-Inc, Hugging Face, CC BY 4.0). Bukan data Indonesia."),
    ("Keputusan", "Toko dan produk mana yang perlu ditelaah sebelum pemesanan berikutnya?"),
    ("Cakupan", "Kota 3 (city_id = 3), jendela evaluasi 7 hari (2024-06-26 s.d. 2024-07-02); baseline dari train 2024-05-29..06-25."),
    ("Alasan lingkup", "Penuh = 350.000 baris eval (melampaui batas Sheets). Kota 3 dipilih karena tingkat jam stockout tertinggi (22,66%) dan mencakup semua 7 grup manajemen pada grain baris penuh."),
    ("Grain", "1 baris = 1 toko x produk x tanggal (18.536 baris = 2.648 deret x 7 hari)."),
    ("Satuan", "sale_amount adalah indeks penjualan ternormalisasi (bukan unit fisik atau rupiah)."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)

r = 5 + len(readme)
ws.cell(r, 1, "Navigasi 10 tab").font = BOLD
tabs = [
    ("01_RAW_DATA", "Ekstrak asli Kota 3 (termasuk vektor 24 jam) + penandaan warna masalah", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar bersih + baseline train + flag 0/1 (sumber Looker Studio)", len(mart)),
    ("03_CLEANING_LOG", "Catatan before → after per aturan dengan cek silang rumus ke RAW", None),
    ("04_1NF", "Ekspansi vektor 24 jam (before → after) + profil 24 jam dari 444.864 baris SQL", 444864),
    ("05_2NF", "Pemisahan dependensi parsial: calendar_date dan store_day_weather", len(weather)),
    ("06_3NF", "Hierarki produk (7→23→43→96→173) dan toko (101) tanpa dependensi transitif", sum(model_counts.values())),
    ("07_FACT_FORECAST_EVAL", "Tabel daily_observation dengan kunci FK bersih", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan KPI, split stockout, pita jam kosong, tren harian, MG, toko & produk", None),
    ("09_QA_DICTIONARY", "18 kontrol rekonsiliasi SQL ↔ Sheets (status OK) dan kamus data", None),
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

out = root / "03-spreadsheet/FreshRetailNet-City3-Eval.xlsx"
out.parent.mkdir(parents=True, exist_ok=True)
wb.save(out)
total_cells = sum(s.max_row * s.max_column for s in wb)
print(out, [s.title for s in wb], len(names), "named ranges,", f"{total_cells:,} cells,", f"{out.stat().st_size / 1e6:.2f} MB")
