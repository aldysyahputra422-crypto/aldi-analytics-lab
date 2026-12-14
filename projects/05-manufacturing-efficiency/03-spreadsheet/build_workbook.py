"""Build the 10-tab Project 05 workbook from the clean CSV and PostgreSQL exports.

Formulas use relative references and named ranges only (no $, no sheet!refs)."""
from datetime import date, datetime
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
INT, PCT, DAY, TS = "#,##0", "0.00%", "yyyy-mm-dd", "yyyy-mm-dd hh:mm:ss"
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
    ws.column_dimensions[col(c)].width = 20
    ws.column_dimensions[col(c + 1)].width = 50


def table(ws, r, c, title, frame, note=None):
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


def load(t):
    return pd.read_csv(model / f"{t}.csv", keep_default_na=False)


iso_date = date.fromisoformat
iso_dt = datetime.fromisoformat

# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(root / "02-data/secom_labels_raw_public.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for r in raw.itertuples(index=False):
    ws_raw.append([int(r.source_row), int(r.raw_label), r.raw_timestamp])
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
body(ws_raw, 2, nr, 1, 3)
ws_raw.auto_filter.ref = f"A1:C{nr}"
widths(ws_raw, {"A": 13, "B": 12, "C": 24, "D": 3})

mark(ws_raw, f"B2:B{nr}", 'OR(B2=-1,B2=1)', YELLOW)
mark(ws_raw, f"C2:C{nr}", 'ISNUMBER(SEARCH("/",C2))', ORANGE)
mark(ws_raw, f"C2:C{nr}", 'COUNTIF(RawTimestamp,C2)>1', BLUE)
legend(
    ws_raw,
    1,
    5,
    [
        (YELLOW, "-1 / 1", "Kode numerik tidak deskriptif → dipetakan Lolos/Gagal di 02_CLEAN_DATA"),
        (ORANGE, "19/07/2008 ...", "Format cap waktu non-ISO (DD/MM/YYYY) → diseragamkan ISO"),
        (BLUE, "05/08/2008 07:12", "Cap waktu berulang (65 baris, 32 cap waktu) → bukti timestamp bukan PK"),
    ],
)
name("RawSourceRow", ws_raw, f"A2:A{nr}")
name("RawLabel", ws_raw, f"B2:B{nr}")
name("RawTimestamp", ws_raw, f"C2:C{nr}")

# -------------------------------------------------------------- 02_CLEAN_DATA
clean = pd.read_csv(root / "02-data/secom_clean.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "source_row", "test_timestamp", "test_date", "month_start", "week_start",
    "week_label", "day_name", "hour_of_day", "shift_name", "raw_label",
    "outcome_label", "test_count", "fail_flag", "pass_flag",
    "partial_week_flag", "low_base_flag", "duplicate_ts_flag",
]
ws.append(cols)
for i, r in enumerate(clean.itertuples(index=False), start=2):
    ws.append([
        int(r.source_row),
        iso_dt(r.test_timestamp),
        iso_date(r.test_date),
        f"=DATE(YEAR(C{i}),MONTH(C{i}),1)",
        f"=VLOOKUP(C{i},DateLookup,2,FALSE)",
        f"=VLOOKUP(E{i},WeekLookup,4,FALSE)",
        f"=VLOOKUP(C{i},DateLookup,5,FALSE)",
        int(r.hour_of_day),
        f"=VLOOKUP(H{i},ShiftLookup,2,FALSE)",
        int(r.raw_label),
        f"=VLOOKUP(J{i},OutcomeLookup,2,FALSE)",
        1,
        f"=VLOOKUP(J{i},OutcomeLookup,3,FALSE)",
        f"=VLOOKUP(J{i},OutcomeLookup,4,FALSE)",
        f"=VLOOKUP(E{i},WeekLookup,5,FALSE)",
        f"=IF(COUNTIF(CleanWeekStart,E{i})<30,1,0)",
        f"=IF(COUNTIF(CleanTimestamp,B{i})>1,1,0)",
    ])
n = len(clean) + 1
header(ws, 1, 1, cols)
body(ws, 2, n, 1, len(cols))
for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=2, max_col=2):
    cell.number_format = TS
for col_idx in (3, 4, 5):
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=col_idx, max_col=col_idx):
        cell.number_format = DAY
ws.auto_filter.ref = f"A1:Q{n}"
mark(ws, f"M2:M{n}", "M2=1", ORANGE)
mark(ws, f"P2:P{n}", "P2=1", YELLOW)
mark(ws, f"Q2:Q{n}", "Q2=1", BLUE)
legend(
    ws,
    1,
    19,
    [
        (ORANGE, "1", "fail_flag = 1 (uji gagal)"),
        (YELLOW, "1", "low_base_flag = 1 (minggu dengan n < 30)"),
        (BLUE, "1", "duplicate_ts_flag = 1 (cap waktu berbagi >1 baris)"),
    ],
)
widths(
    ws,
    {
        "A": 12, "B": 20, "C": 12, "D": 12, "E": 12, "F": 12, "G": 10, "H": 12,
        "I": 15, "J": 10, "K": 14, "L": 11, "M": 10, "N": 10, "O": 16, "P": 14, "Q": 17, "R": 3,
    },
)
for label, letter in {
    "CleanSourceRow": "A", "CleanTimestamp": "B", "CleanDate": "C", "CleanMonth": "D",
    "CleanWeekStart": "E", "CleanWeekLabel": "F", "CleanDayName": "G", "CleanHour": "H",
    "CleanShift": "I", "CleanRawLabel": "J", "CleanOutcome": "K", "CleanTestCount": "L",
    "CleanFail": "M", "CleanPass": "N", "CleanPartialWeek": "O", "CleanLowBase": "P",
    "CleanDupTs": "Q",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")

# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after"
ws["A1"].font = TITLE
changes = [
    ("C1", "raw_timestamp", '"19/07/2008 11:55:00"', "2008-07-19 11:55:00", 1,
     '=COUNTIF(RawTimestamp,"*/*")', len(raw)),
    ("C2", "source_row", "(tanpa ID unit)", "1..1567 (urutan berkas)", 115,
     "=COUNTA(RawSourceRow)", len(raw)),
    ("C3", "raw_label", "-1 / 1", "Lolos / Gagal", 3,
     '=COUNTIF(RawLabel,-1)+COUNTIF(RawLabel,1)', len(raw)),
    ("C4", "test_date, hour_of_day", "19/07/2008 11:55:00", "2008-07-19 · jam 11", 1,
     "=COUNTA(RawTimestamp)", len(raw)),
    ("C5", "secom.data (590 sinyal)", "590 kolom sinyal anonim", "dikecualikan (CONTRACT)", None,
     None, len(raw)),
]
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh source_row", "Baris (hitung di RAW)",
                  "Baris (log)", "Status"])
for i, (rule, column, before, after, example, formula, rows_aff) in enumerate(changes, start=4):
    for j, v in enumerate([rule, column, before, after, example], start=1):
        ws.cell(i, j, v)
    ws.cell(i, 3).fill = ORANGE if rule == "C1" else YELLOW if rule == "C3" else PatternFill()
    ws.cell(i, 4).fill = GREEN if rule in ("C1", "C3") else PatternFill()
    ws.cell(i, 6, formula).number_format = INT
    ws.cell(i, 7, rows_aff).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(changes)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Baris dihapus: 0 · baris ditambah: 0 · nilai kosong pada label/timestamp: 0 · imputasi: 0").font = NOTE
widths(ws, {"A": 9, "B": 26, "C": 28, "D": 28, "E": 18, "F": 20, "G": 13, "H": 9})

# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · nilai atomik tanpa grup berulang"
ws["A1"].font = TITLE
ws["A2"] = (
    "Berkas secom_labels.data tidak memiliki header dan menggabungkan label serta cap waktu teks non-ISO. "
    "Setiap baris mewakili tepat satu hasil uji (tidak ada multi-nilai dalam satu sel sehingga tidak butuh tabel jembatan)."
)
ws["A2"].font = NOTE

sample_ids = [1, 3, 115, 116, 1515, 1516, 1517]
raw_idx = raw.set_index(raw["source_row"].astype(int))
clean_idx = clean.set_index(clean["source_row"].astype(int))

ws["A4"] = "Before (baris mentah secom_labels.data)"
ws["A4"].font = BOLD
header(ws, 5, 1, ["source_row", "raw_label", "raw_timestamp"])
for i, sid in enumerate(sample_ids, start=6):
    r = raw_idx.loc[sid]
    ws.cell(i, 1, sid)
    ws.cell(i, 2, int(r.raw_label)).fill = YELLOW
    ws.cell(i, 3, r.raw_timestamp).fill = BLUE if sid >= 115 else ORANGE
body(ws, 6, 5 + len(sample_ids), 1, 3)

ws["E4"] = "After (1NF atomik: kunci tunggal source_row)"
ws["E4"].font = BOLD
header(ws, 5, 5, ["source_row", "test_timestamp", "test_date", "hour_of_day", "raw_label", "outcome_label"])
for i, sid in enumerate(sample_ids, start=6):
    r = clean_idx.loc[sid]
    ws.cell(i, 5, sid)
    ws.cell(i, 6, r.test_timestamp)
    ws.cell(i, 7, r.test_date)
    ws.cell(i, 8, int(r.hour_of_day))
    ws.cell(i, 9, int(r.raw_label))
    ws.cell(i, 10, r.outcome_label)
body(ws, 6, 5 + len(sample_ids), 5, 10)

ws.cell(14, 1, "Catatan 1NF: baris 115 & 116 memiliki cap waktu identik (05/08/2008 07:12:00) dengan label berbeda (-1 dan 1).").font = NOTE
ws.cell(15, 1, "Baris 1515–1517 berbagi satu cap waktu (15/10/2008 01:52:00). Kunci 1NF wajib source_row, bukan test_timestamp.").font = NOTE
widths(ws, {"A": 12, "B": 11, "C": 22, "D": 3, "E": 12, "F": 20, "G": 12, "H": 12, "I": 10, "J": 14})

# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · uji kunci kandidat dan dependensi parsial"
ws["A1"].font = TITLE
ws["A2"] = (
    "Tahap 2NF tidak memecah tabel karena kunci primer (source_row) adalah kunci tunggal, bukan kunci gabungan. "
    "Oleh sebab itu tidak ada dependensi parsial."
)
ws["A2"].font = NOTE

header(ws, 4, 1, ["Kandidat kunci", "Unik?", "Bukti dari data", "Keputusan"])
cand = [
    ("source_row", "Ya", "1.567 nilai unik pada 1.567 baris (urutan berkas)", "Kunci primer tunggal → langsung memenuhi 2NF"),
    ("test_timestamp", "Tidak", "32 cap waktu berulang (65 baris; 3 cap waktu beda label)", "Ditolak sebagai PK; tetap disimpan sebagai atribut kejadian"),
    ("(test_timestamp, raw_label)", "Tidak", "29 cap waktu berulang memiliki label sama", "Ditolak sebagai PK"),
]
for i, vals in enumerate(cand, start=5):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 5, 7, 1, 4)

dup_df = pd.read_csv(analysis / "duplicate_timestamps.csv")
r0, r1 = table(
    ws,
    9,
    1,
    "Bukti pelanggaran keunikan test_timestamp (32 cap waktu berulang = 65 baris)",
    dup_df,
    "mixed_label_flag = 1 berarti ada uji Lolos dan Gagal pada menit yang sama",
)
widths(ws, {"A": 26, "B": 14, "C": 44, "D": 44, "E": 18, "F": 16, "G": 16})

# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · pemisahan dependensi transitif (5 tabel operasional)"
ws["A1"].font = TITLE

deps3 = [
    ("raw_label → outcome_label, fail_flag, pass_flag", "2 nilai (-1 Lolos, 1 Gagal)", "test_outcome"),
    ("test_date → week_start, month_start, iso_weekday, day_name, is_weekend", "91 hari kalender (86 aktif + 5 tanpa uji)", "production_date"),
    ("week_start → iso_year, iso_week, week_label, is_partial_week", "14 minggu ISO (W29–W42)", "production_week"),
    ("hour_of_day → shift_name, shift_order", "24 jam (0..23) → 3 shift 8 jam", "hour_shift"),
    ("source_row → test_timestamp, test_date, hour_of_day, outcome_id", "1.567 hasil uji (tabel transaksi)", "test_result"),
]
header(ws, 3, 1, ["Dependensi fungsional", "Bukti dari data", "Tabel 3NF"])
for i, vals in enumerate(deps3, start=4):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 8, 1, 3)
widths(ws, {"A": 44, "B": 36, "C": 18, "D": 3})

# Reference tables laid out cleanly side-by-side starting at col E
outcome_df = load("test_outcome")
r0, r1 = table(ws, 3, 5, "test_outcome", outcome_df, "PK outcome_id · UK raw_label")
header(ws, r0 - 1, 10, ["tests"])
for r in range(r0, r1 + 1):
    ws.cell(r, 10, f"=COUNTIF(CleanRawLabel,F{r})").number_format = INT
body(ws, r0, r1, 10, 10, OUT)
name("OutcomeLookup", ws, f"F{r0}:I{r1}")
name("OutcomeTests", ws, f"J{r0}:J{r1}")

week_df = load("production_week").copy()
week_df["week_start"] = week_df["week_start"].map(iso_date)
week_df["is_partial_week"] = week_df["is_partial_week"].map({"True": 1, "False": 0, True: 1, False: 0})
r0, r1 = table(ws, 3, 12, "production_week", week_df, "PK week_start (Senin)")
for r in range(r0, r1 + 1):
    ws.cell(r, 12).number_format = DAY
header(ws, r0 - 1, 17, ["tests"])
for r in range(r0, r1 + 1):
    ws.cell(r, 17, f"=COUNTIF(CleanWeekStart,L{r})").number_format = INT
body(ws, r0, r1, 17, 17, OUT)
name("WeekLookup", ws, f"L{r0}:P{r1}")
name("WeekTests", ws, f"Q{r0}:Q{r1}")

shift_df = load("hour_shift")
r0, r1 = table(ws, 3, 19, "hour_shift", shift_df, "PK hour_of_day (0..23)")
header(ws, r0 - 1, 22, ["tests"])
for r in range(r0, r1 + 1):
    ws.cell(r, 22, f"=COUNTIF(CleanHour,S{r})").number_format = INT
body(ws, r0, r1, 22, 22, OUT)
name("ShiftLookup", ws, f"S{r0}:U{r1}")
name("ShiftTests", ws, f"V{r0}:V{r1}")

date_df = load("production_date").copy()
date_df["test_date"] = date_df["test_date"].map(iso_date)
date_df["week_start"] = date_df["week_start"].map(iso_date)
date_df["month_start"] = date_df["month_start"].map(iso_date)
date_df["is_weekend"] = date_df["is_weekend"].map({"True": 1, "False": 0, True: 1, False: 0})
r0, r1 = table(ws, 3, 24, "production_date", date_df, "PK test_date · FK week_start (91 hari)")
for r in range(r0, r1 + 1):
    for ci in (24, 25, 26):
        ws.cell(r, ci).number_format = DAY
header(ws, r0 - 1, 30, ["tests"])
for r in range(r0, r1 + 1):
    ws.cell(r, 30, f"=COUNTIF(CleanDate,X{r})").number_format = INT
body(ws, r0, r1, 30, 30, OUT)
name("DateLookup", ws, f"X{r0}:AC{r1}")
name("DateTests", ws, f"AD{r0}:AD{r1}")

for letter, w in {
    "E": 11, "F": 10, "G": 14, "H": 10, "I": 10, "J": 10, "K": 3,
    "L": 12, "M": 9, "N": 9, "O": 12, "P": 15, "Q": 10, "R": 3,
    "S": 12, "T": 15, "U": 11, "V": 10, "W": 3,
    "X": 12, "Y": 12, "Z": 12, "AA": 12, "AB": 11, "AC": 11, "AD": 10,
}.items():
    ws.column_dimensions[letter].width = w

# ------------------------------------------------------- 07_FACT_TEST_RESULT
ws = wb.create_sheet("07_FACT_TEST_RESULT")
fact = load("fact_test_result")
ws.append(list(fact.columns))
for r in fact.itertuples(index=False):
    ws.append([
        int(r.source_row), int(r.date_key), int(r.shift_key), int(r.outcome_key),
        iso_dt(r.test_timestamp), int(r.test_count), int(r.fail_flag),
        int(r.pass_flag), int(r.duplicate_ts_flag),
    ])
nf = len(fact) + 1
header(ws, 1, 1, list(fact.columns))
body(ws, 2, nf, 1, len(fact.columns))
for (cell,) in ws.iter_rows(min_row=2, max_row=nf, min_col=5, max_col=5):
    cell.number_format = TS
ws.auto_filter.ref = f"A1:I{nf}"
widths(ws, {"A": 12, "B": 11, "C": 10, "D": 12, "E": 20, "F": 11, "G": 10, "H": 10, "I": 17})
name("FactSourceRow", ws, f"A2:A{nf}")

# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis kegagalan uji produksi semikonduktor · UCI SECOM (2008)"
ws["A1"].font = TITLE

# A. KPI utama
r = 3
ws.cell(r, 1, "A. Angka utama").font = BOLD
header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total uji", "=COUNTA(CleanSourceRow)", INT, "Baris hasil uji SECOM (Jul–Okt 2008)"),
    ("Uji gagal", "=SUM(CleanFail)", INT, "Label sumber = 1"),
    ("Uji lolos", "=SUM(CleanPass)", INT, "Label sumber = -1"),
    ("Tingkat gagal", "=B6/B5", PCT, "Uji gagal / total uji (p-bar)"),
    ("Tingkat lolos (yield)", "=B7/B5", PCT, "Uji lolos / total uji"),
    ("Baris minggu parsial", "=SUM(CleanPartialWeek)", INT, "Baris di W29 (2 hari) dan W42 (5 hari)"),
    ("Baris minggu basis <30", "=SUM(CleanLowBase)", INT, "Baris di W29 (n=13) dan W30 (n=21)"),
    ("Baris cap waktu berulang", "=SUM(CleanDupTs)", INT, "65 baris pada 32 cap waktu yang sama"),
]
for i, (label, formula, fmt, desc) in enumerate(kpi_rows, start=r + 2):
    ws.cell(i, 1, label)
    ws.cell(i, 2, formula).number_format = fmt
    ws.cell(i, 3, desc)
body(ws, r + 2, r + 1 + len(kpi_rows), 1, 3)
body(ws, r + 2, r + 1 + len(kpi_rows), 2, 2, OUT)
name("TotalTests", ws, "B5")
name("TotalFails", ws, "B6")
name("OverallFailRate", ws, "B8")

# B. Tren mingguan + p-chart
r = r + 2 + len(kpi_rows) + 2
ws.cell(r, 1, "B. Tren mingguan dan batas kendali p-chart (3-sigma)").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: minggu mana tingkat gagal naik dengan basis sampel >=30?").font = NOTE
w_df = pd.read_csv(analysis / "weekly.csv")
header(
    ws,
    r + 2,
    1,
    ["Minggu", "Uji", "Gagal", "Lolos", "Tingkat gagal", "UCL 3-sigma", "Parsial?", "Basis <30?", "Status kendali"],
)
for k, row in enumerate(w_df.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.week_label)
    ws.cell(i, 2, f"=COUNTIFS(CleanWeekLabel,A{i})").number_format = INT
    ws.cell(i, 3, f"=SUMIFS(CleanFail,CleanWeekLabel,A{i})").number_format = INT
    ws.cell(i, 4, f"=SUMIFS(CleanPass,CleanWeekLabel,A{i})").number_format = INT
    ws.cell(i, 5, f"=C{i}/B{i}").number_format = PCT
    ws.cell(i, 6, f"=OverallFailRate+3*SQRT(OverallFailRate*(1-OverallFailRate)/B{i})").number_format = PCT
    ws.cell(i, 7, f'=IF(SUMIFS(CleanPartialWeek,CleanWeekLabel,A{i})>0,"Ya","Tidak")')
    ws.cell(i, 8, f'=IF(B{i}<30,"Ya","Tidak")')
    ws.cell(i, 9, f'=IF(AND(B{i}>=30,E{i}>F{i}),"DI ATAS UCL","Dalam batas")')
w_end = r + 2 + len(w_df)
body(ws, r + 3, w_end, 1, 9)
body(ws, r + 3, w_end, 2, 9, OUT)

# C. Tren bulanan
r = w_end + 2
ws.cell(r, 1, "C. Tren bulanan").font = BOLD
ws.cell(r + 1, 1, "Juli (mulai 19 Jul) dan Oktober (sampai 17 Okt) adalah bulan parsial.").font = NOTE
m_df = pd.read_csv(analysis / "monthly.csv")
header(ws, r + 2, 1, ["Bulan", "Uji", "Porsi uji", "Gagal", "Porsi gagal", "Tingkat gagal", "Tingkat lolos"])
for k, row in enumerate(m_df.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, iso_date(row.month_start)).number_format = "mmm yyyy"
    ws.cell(i, 2, f"=COUNTIFS(CleanMonth,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalTests").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanFail,CleanMonth,A{i})").number_format = INT
    ws.cell(i, 5, f"=D{i}/TotalFails").number_format = PCT
    ws.cell(i, 6, f"=D{i}/B{i}").number_format = PCT
    ws.cell(i, 7, f"=1-F{i}").number_format = PCT
m_end = r + 2 + len(m_df)
body(ws, r + 3, m_end, 1, 7)
body(ws, r + 3, m_end, 2, 7, OUT)

# D. Perbandingan shift 8 jam
r = m_end + 2
ws.cell(r, 1, "D. Perbandingan shift (8 jam)").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: apakah kegagalan terkonsentrasi pada shift tertentu?").font = NOTE
s_df = pd.read_csv(analysis / "shift.csv")
header(ws, r + 2, 1, ["Shift", "Uji", "Porsi uji", "Gagal", "Tingkat gagal", "Tingkat lolos"])
for k, row in enumerate(s_df.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.shift_name)
    ws.cell(i, 2, f"=COUNTIFS(CleanShift,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalTests").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanFail,CleanShift,A{i})").number_format = INT
    ws.cell(i, 5, f"=D{i}/B{i}").number_format = PCT
    ws.cell(i, 6, f"=1-E{i}").number_format = PCT
s_end = r + 2 + len(s_df)
body(ws, r + 3, s_end, 1, 6)
body(ws, r + 3, s_end, 2, 6, OUT)

# E. Hari dalam minggu
r = s_end + 2
ws.cell(r, 1, "E. Perbandingan hari dalam minggu").font = BOLD
d_df = pd.read_csv(analysis / "weekday.csv")
header(ws, r + 2, 1, ["Hari", "Uji", "Porsi uji", "Gagal", "Tingkat gagal", "Tingkat lolos"])
for k, row in enumerate(d_df.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.day_name)
    ws.cell(i, 2, f"=COUNTIFS(CleanDayName,A{i})").number_format = INT
    ws.cell(i, 3, f"=B{i}/TotalTests").number_format = PCT
    ws.cell(i, 4, f"=SUMIFS(CleanFail,CleanDayName,A{i})").number_format = INT
    ws.cell(i, 5, f"=D{i}/B{i}").number_format = PCT
    ws.cell(i, 6, f"=1-E{i}").number_format = PCT
d_end = r + 2 + len(d_df)
body(ws, r + 3, d_end, 1, 6)
body(ws, r + 3, d_end, 2, 6, OUT)

# F. Pengecualian harian (>= 3 gagal)
r = d_end + 2
ws.cell(r, 1, "F. Tabel pengecualian harian (>= 3 uji gagal)").font = BOLD
ex_df = pd.read_csv(analysis / "daily_exceptions.csv")
header(ws, r + 2, 1, ["Tanggal", "Minggu", "Hari", "Uji", "Gagal", "Tingkat gagal"])
for k, row in enumerate(ex_df.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, iso_date(row.test_date)).number_format = DAY
    ws.cell(i, 2, row.week_label)
    ws.cell(i, 3, row.day_name)
    ws.cell(i, 4, f"=COUNTIFS(CleanDate,A{i})").number_format = INT
    ws.cell(i, 5, f"=SUMIFS(CleanFail,CleanDate,A{i})").number_format = INT
    ws.cell(i, 6, f"=E{i}/D{i}").number_format = PCT
ex_end = r + 2 + len(ex_df)
body(ws, r + 3, ex_end, 1, 6)
body(ws, r + 3, ex_end, 4, 6, OUT)

widths(ws, {"A": 28, "B": 13, "C": 14, "D": 13, "E": 14, "F": 14, "G": 13, "H": 12, "I": 16})

# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris bersih = SQL", int(kpi.tests), "=COUNTA(CleanSourceRow)"),
    ("Baris fakta = SQL", int(kpi.tests), "=COUNTA(FactSourceRow)"),
    ("Total uji gagal", int(kpi.fails), "=SUM(CleanFail)"),
    ("Total uji lolos", int(kpi.passes), "=SUM(CleanPass)"),
    ("Jumlah uji per outcome = total", int(kpi.tests), "=SUM(OutcomeTests)"),
    ("Jumlah uji per minggu = total", int(kpi.tests), "=SUM(WeekTests)"),
    ("Jumlah uji per shift/jam = total", int(kpi.tests), "=SUM(ShiftTests)"),
    ("Jumlah uji per tanggal = total", int(kpi.tests), "=SUM(DateTests)"),
    ("Tanggal tanpa uji (dari 91 hari)", int(kpi.calendar_days - kpi.active_days), "=COUNTIF(DateTests,0)"),
    ("Baris minggu parsial (W29 & W42)", 107, "=SUM(CleanPartialWeek)"),
    ("Baris minggu basis <30 (W29 & W30)", 34, "=SUM(CleanLowBase)"),
    ("Baris cap waktu berulang", int(kpi.duplicate_ts_rows), "=SUM(CleanDupTs)"),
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
    ("source_row", "integer", "urutan berkas", "Kunci primer 1..1567 (satu baris = satu uji)", "0"),
    ("test_timestamp", "timestamp", "secom_labels.data", "Cap waktu uji ISO (YYYY-MM-DD HH:MM:SS)", "0"),
    ("test_date", "date", "turunan", "Tanggal kalender uji (19 Jul–17 Okt 2008)", "0"),
    ("month_start", "date", "turunan", "Awal bulan test_date", "0"),
    ("week_start", "date", "turunan", "Hari Senin minggu ISO dari test_date", "0"),
    ("week_label", "text", "turunan", "Label minggu ISO (2008-W29 s.d. 2008-W42)", "0"),
    ("day_name", "text", "turunan", "Nama hari dalam bahasa Indonesia (Senin–Minggu)", "0"),
    ("hour_of_day", "integer", "turunan", "Jam 0..23 dari test_timestamp", "0"),
    ("shift_name", "text", "turunan", "Jendela 8 jam: Malam (00-07), Pagi (08-15), Sore (16-23)", "0"),
    ("raw_label", "integer", "secom_labels.data", "Kode asli UCI SECOM (-1 lolos, 1 gagal)", "0"),
    ("outcome_label", "text", "turunan", "Label deskriptif: Lolos atau Gagal", "0"),
    ("test_count", "0/1", "turunan", "Selalu 1 untuk penyebut agregasi Looker", "0"),
    ("fail_flag", "0/1", "turunan", "1 jika raw_label = 1 (Gagal)", "0"),
    ("pass_flag", "0/1", "turunan", "1 jika raw_label = -1 (Lolos)", "0"),
    ("partial_week_flag", "0/1", "turunan", "1 untuk W29 (mulai Sab) dan W42 (akhir Jum)", "0"),
    ("low_base_flag", "0/1", "turunan", "1 jika total uji minggu < 30 (W29, W30)", "0"),
    ("duplicate_ts_flag", "0/1", "turunan", "1 jika cap waktu muncul pada >1 hasil uji (65 baris)", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Asal", "Definisi", "Null"])
for i, vals in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(vals, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 34, "B": 14, "C": 22, "D": 54, "E": 10})

# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "05 · Kegagalan uji produksi semikonduktor | UCI SECOM (2008)"
ws["A1"].font = TITLE
readme = [
    ("Keputusan", "Kapan proporsi uji gagal meningkat dengan basis sampel yang memadai (>=30)?"),
    ("Kelas data", "Observasi · UCI SECOM (id 179) · CC BY 4.0 · https://archive.ics.uci.edu/dataset/179/secom"),
    ("Cakupan", "19 Juli–17 Oktober 2008 · 86 hari produksi aktif (91 hari kalender) · 14 minggu ISO (W29–W42)"),
    ("Grain", "1 baris = 1 hasil uji in-house (source_row 1..1567) · 1.567 baris · 590 sinyal anonim dikecualikan"),
    ("Batas klaim", "Label SECOM semikonduktor 2008, bukan data reject pabrik Indonesia atau OEE"),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)

r = 5 + len(readme)
ws.cell(r, 1, "Navigasi").font = BOLD
tabs = [
    ("01_RAW_DATA", "Nilai asli secom_labels.data dengan tanda warna kualitas", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar sumber Looker Studio (17 kolom, rumus VLOOKUP)", len(clean)),
    ("03_CLEANING_LOG", "Log pembersihan before → after dengan contoh source_row asli", None),
    ("04_1NF", "Bukti 1NF: parsing teks mentah menjadi kolom atomik", len(sample_ids)),
    ("05_2NF", "Bukti 2NF: kunci tunggal source_row & 32 cap waktu berulang", len(dup_df)),
    ("06_3NF", "4 tabel referensi 3NF + hitung ulang per kategori", 2 + 14 + 24 + 91),
    ("07_FACT_TEST_RESULT", "Tabel fakta star schema (fact_test_result)", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan KPI, tren mingguan p-chart, bulanan, shift, hari, pengecualian", None),
    ("09_QA_DICTIONARY", "12 kontrol rekonsiliasi SQL ↔ Sheets dan kamus data", None),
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

out = root / "03-spreadsheet/SECOM-2008.xlsx"
wb.save(out)
print(out, [s.title for s in wb], len(names), "named ranges")
