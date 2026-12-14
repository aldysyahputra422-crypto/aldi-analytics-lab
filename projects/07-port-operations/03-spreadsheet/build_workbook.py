"""Build the 10-tab Project 07 workbook from the clean CSV and PostgreSQL exports.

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
INT, DEC2, DEC3, PCT, DAY = "#,##0", "0.00", "0.000", "0.0%", "yyyy-mm-dd"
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
    return pd.read_csv(model / f"{t}.csv", dtype=str, keep_default_na=False)


# ---------------------------------------------------------------- 01_RAW_DATA
raw = pd.read_csv(root / "02-data/port_calls_raw_public.csv", dtype=str, keep_default_na=False)
ws_raw = wb.active
ws_raw.title = "01_RAW_DATA"
ws_raw.append(list(raw.columns))
for values in raw.itertuples(index=False):
    ws_raw.append(list(values))
header(ws_raw, 1, 1, list(raw.columns))
nr = len(raw) + 1
ws_raw.auto_filter.ref = f"A1:{col(raw.shape[1])}{nr}"
widths(ws_raw, {
    col(i + 1): w for i, w in enumerate([10, 12, 9, 28, 10, 32, 14, 22, 14, 34, 12, 12, 14, 14, 12, 14, 14])
})
mark(ws_raw, f"G2:G{nr}", 'G2=""', YELLOW)
mark(ws_raw, f"I2:I{nr}", 'I2=""', YELLOW)
mark(ws_raw, f"B2:B{nr}", 'ISNUMBER(SEARCH("   ",B2))', ORANGE)
mark(ws_raw, f"F2:F{nr}", 'F2="Roll-on/ roll-off ships"', ORANGE)
mark(ws_raw, f"C2:C{nr}", 'C2="0000"', BLUE)
mark(ws_raw, f"E2:E{nr}", 'E2="00"', BLUE)
legend(ws_raw, 1, 19, [
    (YELLOW, "(kosong)", "Kosong di UNCTADstat (Not publishable / Not available) → NULL"),
    (ORANGE, "S1   2018 / Ro-Ro", "Spasi tidak standar → 2018-S1 & Roll-on/roll-off ships"),
    (BLUE, "0000 / 00", "Baris agregat (World / All ships) → jangan dijumlahkan dengan rincian"),
])
for label, letter in {
    "RawPeriod": "A", "RawPeriodLabel": "B", "RawEconomy": "C", "RawMarket": "E",
    "RawMarketLabel": "F", "RawCalls": "G", "RawCallsMiss": "H",
    "RawMedianDays": "I", "RawMedianMiss": "J",
}.items():
    name(label, ws_raw, f"{letter}2:{letter}{nr}")


# -------------------------------------------------------------- 02_CLEAN_DATA
mart = pd.read_csv(root / "06-analytics/reporting_mart.csv", dtype=str, keep_default_na=False)
ws = wb.create_sheet("02_CLEAN_DATA")
cols = [
    "period_code", "period_label", "year_num", "semester_num", "period_start",
    "economy_code", "economy_name", "region_name", "benchmark_group",
    "market_code", "market_name", "segment_name",
    "calls", "calls_prev_year", "calls_yoy_pct",
    "median_days", "median_hours",
    "avg_age_years", "avg_size_gt", "avg_capacity_dwt", "avg_capacity_teu",
    "max_size_gt", "max_capacity_dwt", "max_capacity_teu",
    "calls_status", "median_days_status",
    "is_world_flag", "is_all_ships_flag", "is_indonesia_flag",
    "has_calls_flag", "has_median_days_flag",
]
ws.append(cols)
iso = date.fromisoformat


def opt_int(v):
    return None if v == "" else int(round(float(v)))


def opt_float(v):
    return None if v == "" else float(v)


for i, r in enumerate(mart.itertuples(index=False), start=2):
    ws.append([
        r.period_code,
        r.period_label,
        int(r.year_num),
        int(r.semester_num),
        iso(r.period_start),
        r.economy_code,
        r.economy_name,
        f"=VLOOKUP(F{i},EconomyLookup,3,FALSE)",
        f"=VLOOKUP(F{i},EconomyLookup,4,FALSE)",
        r.market_code,
        r.market_name,
        f"=VLOOKUP(J{i},MarketLookup,3,FALSE)",
        opt_int(r.calls),
        opt_int(r.calls_prev_year),
        f'=IF(OR(M{i}="",N{i}="",N{i}=0),"",M{i}/N{i}-1)',
        opt_float(r.median_days),
        f'=IF(P{i}="","",ROUND(P{i}*24,2))',
        opt_float(r.avg_age_years),
        opt_int(r.avg_size_gt),
        opt_int(r.avg_capacity_dwt),
        opt_int(r.avg_capacity_teu),
        opt_int(r.max_size_gt),
        opt_int(r.max_capacity_dwt),
        opt_int(r.max_capacity_teu),
        r.calls_status,
        r.median_days_status,
        f'=IF(F{i}="0000",1,0)',
        f'=IF(J{i}="00",1,0)',
        f'=IF(F{i}="360",1,0)',
        f'=IF(M{i}="",0,1)',
        f'=IF(P{i}="",0,1)',
    ])

n = len(mart) + 1
header(ws, 1, 1, cols)
for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=5, max_col=5):
    cell.number_format = DAY
for cidx, fmt in [(13, INT), (14, INT), (15, PCT), (16, DEC3), (17, DEC2), (18, "0.0"),
                  (19, INT), (20, INT), (21, INT), (22, INT), (23, INT), (24, INT)]:
    for (cell,) in ws.iter_rows(min_row=2, max_row=n, min_col=cidx, max_col=cidx):
        cell.number_format = fmt
ws.auto_filter.ref = f"A1:AE{n}"
mark(ws, f"M2:M{n}", 'M2=""', GREY)
mark(ws, f"P2:P{n}", 'P2=""', GREY)
legend(ws, 1, 33, [
    (GREY, "(NULL)", "Nilai kosong di sumber UNCTADstat; tidak diimputasi"),
    (GREEN, "0 / 1", "Kolom flag untuk mencegah penjumlahan ganda World & All ships"),
])
widths(ws, {
    col(i + 1): w for i, w in enumerate([
        11, 11, 9, 12, 12, 12, 26, 22, 16, 11, 30, 22,
        12, 13, 12, 12, 12, 12, 12, 13, 13, 12, 13, 13,
        18, 34, 12, 14, 14, 12, 16,
    ])
})
for label, letter in {
    "CleanPeriod": "A", "CleanPeriodLabel": "B", "CleanYear": "C", "CleanSemester": "D",
    "CleanEconomyCode": "F", "CleanEconomy": "G", "CleanRegion": "H", "CleanBenchGroup": "I",
    "CleanMarketCode": "J", "CleanMarket": "K", "CleanSegment": "L",
    "CleanCalls": "M", "CleanCallsPrev": "N", "CleanMedianDays": "P", "CleanMedianHours": "Q",
    "CleanAvgGT": "S", "CleanAvgTEU": "U",
    "CleanCallsStatus": "Y", "CleanDaysStatus": "Z",
    "CleanIsWorld": "AA", "CleanIsAllShips": "AB", "CleanIsIndonesia": "AC",
    "CleanHasCalls": "AD", "CleanHasDays": "AE",
}.items():
    name(label, ws, f"{letter}2:{letter}{n}")


# ------------------------------------------------------------ 03_CLEANING_LOG
ws = wb.create_sheet("03_CLEANING_LOG")
ws["A1"] = "Log pembersihan · before → after"
ws["A1"].font = TITLE


def first_key(mask):
    row = raw.loc[mask].iloc[0]
    return f"{row['Period']} / {row['Economy']} / {row['CommercialMarket']}"


changes = [
    ("C1", "US_PortCalls_S + Arrivals", "2 berkas terpisah (2.388 & 9.300)", "Gabung 1:1 (2.388 baris)",
     first_key(raw["Period"] == "2018S01"), "=COUNTA(RawPeriod)", len(raw)),
    ("C2", "9 kolom Footnote", "9 kolom kosong 100%", "Dihapus di lapisan bersih",
     first_key(raw["Period"] == "2018S01"), "=COUNTA(RawPeriod)", len(raw)),
    ("C3", "Period Label", "S1   2018 (3 spasi)", "2018-S1 + year/semester/start",
     first_key(raw["Period Label"].str.contains("   ")), '=COUNTIF(RawPeriodLabel,"*   *")', len(raw)),
    ("C4", "CommercialMarket Label", "Roll-on/ roll-off ships", "Roll-on/roll-off ships",
     first_key(raw["CommercialMarket Label"] == "Roll-on/ roll-off ships"),
     '=COUNTIF(RawMarketLabel,"Roll-on/ roll-off ships")', int((raw["CommercialMarket Label"] == "Roll-on/ roll-off ships").sum())),
    ("C5", "Number of port calls", "(kosong; Not publishable)", "NULL (tidak diimputasi)",
     first_key(raw["Number of port calls"] == ""), '=COUNTIF(RawCalls,"")', int((raw["Number of port calls"] == "").sum())),
    ("C6", "Median time in port (days)", "(kosong; Not available / publishable)", "NULL (tidak diimputasi)",
     first_key(raw["Median time in port (days)"] == ""), '=COUNTIF(RawMedianDays,"")', int((raw["Median time in port (days)"] == "").sum())),
    ("C7", "Spasi tepi teks", "Cek semua kolom kode & label", "0 sel berubah",
     None, None, 0),
]
header(ws, 3, 1, ["Aturan", "Kolom", "Before", "After", "Contoh kunci (Period/Econ/Mkt)",
                  "Baris (hitung di RAW)", "Baris (log)", "Status"])
for i, (rule, column, before, after, example, formula, rows) in enumerate(changes, start=4):
    for j, v in enumerate([rule, column, before, after, example], start=1):
        ws.cell(i, j, v)
    ws.cell(i, 3).fill = ORANGE if rule in ("C3", "C4") else YELLOW if rule in ("C5", "C6") else PatternFill()
    ws.cell(i, 4).fill = GREEN if rule in ("C3", "C4") else GREY if rule in ("C5", "C6") else PatternFill()
    ws.cell(i, 6, formula).number_format = INT
    ws.cell(i, 7, rows).number_format = INT
    ws.cell(i, 8, f'=IF(F{i}="","-",IF(F{i}=G{i},"OK","CEK"))')
last = 3 + len(changes)
body(ws, 4, last, 1, 8)
body(ws, 4, last, 6, 8, OUT)
ws.cell(last + 2, 1, "Baris US_PortCalls_S dihapus: 0 · baris ditambah: 0 · imputasi: 0 · baris Arrivals tanpa data performa (6.912) di luar lingkup 1:1.").font = NOTE
widths(ws, {"A": 8, "B": 28, "C": 36, "D": 30, "E": 28, "F": 20, "G": 12, "H": 9})


# --------------------------------------------------------------------- 04_1NF
ws = wb.create_sheet("04_1NF")
ws["A1"] = "1NF · atomisitas sel dan pemecahan atribut komposit Period"
ws["A1"].font = TITLE
ws["A2"] = "Tidak ada sel multi-nilai (seperti daftar koma) di UNCTADstat; tahap 1NF memecah Period komposit (2018S01) menjadi year_num, semester_num, period_start dan membuang 9 kolom Footnote kosong."
ws["A2"].font = NOTE

sample_raw = raw[raw["Economy"].isin(["360", "702"]) & raw["Period"].isin(["2018S01", "2023S02"]) & raw["CommercialMarket"].isin(["00", "03", "06"])].head(6)
ws["A4"] = "Before (nilai asli 01_RAW_DATA)"
ws["A4"].font = BOLD
header(ws, 5, 1, ["Period", "Period Label", "Economy", "CommercialMarket", "CommercialMarket Label"])
for i, r in enumerate(sample_raw.itertuples(index=False), start=6):
    ws.cell(i, 1, r[0])
    ws.cell(i, 2, r[1]).fill = ORANGE
    ws.cell(i, 3, r[2])
    ws.cell(i, 4, r[4])
    ws.cell(i, 5, r[5]).fill = ORANGE if r[5] == "Roll-on/ roll-off ships" else PatternFill()
body(ws, 6, 5 + len(sample_raw), 1, 5)

ws["G4"] = "After (atomik 1NF)"
ws["G4"].font = BOLD
header(ws, 5, 7, ["period_code", "period_label", "year_num", "semester_num", "period_start", "economy_code", "market_code", "market_name"])
for i, r in enumerate(sample_raw.itertuples(index=False), start=6):
    yr, sem = int(r[0][:4]), int(r[0][6])
    ws.cell(i, 7, r[0])
    ws.cell(i, 8, f"{yr}-S{sem}").fill = GREEN
    ws.cell(i, 9, yr)
    ws.cell(i, 10, sem)
    ws.cell(i, 11, date(yr, 1 if sem == 1 else 7, 1)).number_format = DAY
    ws.cell(i, 12, r[2])
    ws.cell(i, 13, r[4])
    ws.cell(i, 14, r[5].replace("Roll-on/ roll-off", "Roll-on/roll-off"))
body(ws, 6, 5 + len(sample_raw), 7, 14)
ws.cell(7 + len(sample_raw), 1, "Kunci kandidat 1NF: (period_code, economy_code, market_code) — 2.388 baris unik, 0 duplikat.").font = NOTE
widths(ws, {"A": 11, "B": 13, "C": 10, "D": 16, "E": 26, "F": 3, "G": 12, "H": 12, "I": 10, "J": 13, "K": 13, "L": 13, "M": 12, "N": 26})


# --------------------------------------------------------------------- 05_2NF
ws = wb.create_sheet("05_2NF")
ws["A1"] = "2NF · menghilangkan dependensi parsial pada kunci komposit"
ws["A1"].font = TITLE
ws["A2"] = "Kunci utama bersifat komposit (period_code, economy_code, market_code), sehingga atribut deskriptif yang hanya bergantung pada satu bagian kunci dipisahkan."
ws["A2"].font = NOTE
header(ws, 4, 1, ["Determinan", "Atribut non-kunci", "Jenis dependensi", "Tabel 2NF"])
deps2 = [
    ("period_code", "period_label, year_num, semester_num, period_start", "Parsial: hanya bergantung pada period_code", "period"),
    ("economy_code", "economy_name, region_code, region_name, benchmark_group, is_world", "Parsial: hanya bergantung pada economy_code", "economy"),
    ("market_code", "market_name, segment_code, segment_name, is_all_ships", "Parsial: hanya bergantung pada market_code", "commercial_market"),
    ("(period_code, economy_code, market_code)", "calls, median_days, avg_age, avg/max GT, DWT, TEU, status kosong", "Penuh: bergantung pada seluruh kunci komposit", "port_call_observation"),
]
for i, values in enumerate(deps2, start=5):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 5, 8, 1, 4)

header(ws, 10, 1, ["Tabel 2NF", "Kunci utama", "Baris (rumus)"])
for i, (t, k, f) in enumerate([
    ("period", "period_code", "=COUNTA(PeriodCode)"),
    ("economy", "economy_code", "=COUNTA(EconomyCode)"),
    ("commercial_market", "market_code", "=COUNTA(MarketCode)"),
    ("port_call_observation", "period_code + economy_code + market_code", "=COUNTA(FactPeriod)"),
], start=11):
    ws.cell(i, 1, t)
    ws.cell(i, 2, k)
    ws.cell(i, 3, f).number_format = INT
body(ws, 11, 14, 1, 3)
body(ws, 11, 14, 3, 3, OUT)

per_frame = load("period")
r0, r1 = table(ws, 16, 1, "period", per_frame, "PK period_code · UK (year_num, semester_num)")
name("PeriodCode", ws, f"A{r0}:A{r1}")
widths(ws, {"A": 36, "B": 48, "C": 38, "D": 24, "E": 14})


# --------------------------------------------------------------------- 06_3NF
ws = wb.create_sheet("06_3NF")
ws["A1"] = "3NF · menghilangkan dependensi transitif"
ws["A1"].font = TITLE
deps3 = [
    ("economy_code → region_code → region_name, benchmark_group", "23 ekonomi dipetakan ke 6 wilayah referensi", "region"),
    ("market_code → segment_code → segment_name", "9 pasar komersial dipetakan ke 5 segmen muatan", "cargo_segment"),
    ("calls_missing_status / median_days_missing_status (teks berulang)", "2 label alasan nilai kosong UNCTADstat", "missing_status"),
    ("economy_code ↛ market_code", "Negara melayani banyak jenis kapal (M:N melalui observasi)", "tidak dibuat relasi langsung"),
]
header(ws, 3, 1, ["Dependensi transitif", "Bukti dari data", "Tabel baru"])
for i, values in enumerate(deps3, start=4):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, 4, 3 + len(deps3), 1, 3)
widths(ws, {"A": 44, "B": 42, "C": 22, "D": 3})

econ_ref = pd.read_csv(root / "02-data/reference/economy_region.csv", dtype=str)
mkt_ref = pd.read_csv(root / "02-data/reference/market_segment.csv", dtype=str)

econ_tbl = load("economy").merge(econ_ref[["economy_code", "region_name", "benchmark_group"]], on="economy_code")
mkt_tbl = load("commercial_market").merge(mkt_ref[["market_code", "segment_name"]], on="market_code")

blocks = [
    ("region", "PK region_code", load("region"), None, None, None),
    ("economy", "PK economy_code · FK region_code", econ_tbl[["economy_code", "economy_name", "region_name", "benchmark_group", "region_code", "is_world"]], "CleanEconomyCode", 1, "EconomyCode"),
    ("cargo_segment", "PK segment_code", load("cargo_segment"), None, None, None),
    ("commercial_market", "PK market_code · FK segment_code", mkt_tbl[["market_code", "market_name", "segment_name", "segment_code", "is_all_ships"]], "CleanMarketCode", 1, "MarketCode"),
    ("missing_status", "PK missing_status_id", load("missing_status"), None, None, None),
]
c = 5
model_counts = {"period": len(per_frame)}
for t, note_txt, frame, clean_range, key_offset, range_name in blocks:
    r0, r1 = table(ws, 3, c, t, frame, note_txt)
    model_counts[t] = len(frame)
    width_extra = 0
    if clean_range:
        hc = c + len(frame.columns)
        header(ws, r0 - 1, hc, ["observations"])
        key = col(c + key_offset - 1)
        for r in range(r0, r1 + 1):
            ws.cell(r, hc, f"=COUNTIF({clean_range},{key}{r})").number_format = INT
        body(ws, r0, r1, hc, hc, OUT)
        name(f"{t.title().replace('_', '')}Obs", ws, f"{col(hc)}{r0}:{col(hc)}{r1}")
        width_extra = 1
    if range_name:
        name(range_name, ws, f"{col(c + key_offset - 1)}{r0}:{col(c + key_offset - 1)}{r1}")
    if t == "economy":
        name("EconomyLookup", ws, f"{col(c)}{r0}:{col(c + 3)}{r1}")
    if t == "commercial_market":
        name("MarketLookup", ws, f"{col(c)}{r0}:{col(c + 2)}{r1}")
    for j, f in enumerate(list(frame.columns) + (["observations"] if width_extra else [])):
        long = f in ("economy_name", "market_name", "region_name", "segment_name", "status_label", "benchmark_group")
        ws.column_dimensions[col(c + j)].width = 28 if long else 13
    c += len(frame.columns) + width_extra + 1
    ws.column_dimensions[col(c - 1)].width = 3


# ------------------------------------------------------- 07_FACT_PORT_CALL
ws = wb.create_sheet("07_FACT_PORT_CALL")
fact = load("port_call_observation")
ws.append(list(fact.columns))
for values in fact.itertuples(index=False):
    ws.append([
        values[0], values[1], values[2],
        opt_int(values[3]), opt_int(values[4]),
        opt_float(values[5]), opt_int(values[6]),
        opt_float(values[7]), opt_int(values[8]), opt_int(values[9]), opt_int(values[10]),
        opt_int(values[11]), opt_int(values[12]), opt_int(values[13]),
    ])
header(ws, 1, 1, list(fact.columns))
nf = len(fact) + 1
for cidx, fmt in [(4, INT), (6, DEC3), (8, "0.0"), (9, INT), (10, INT), (11, INT), (12, INT), (13, INT), (14, INT)]:
    for (cell,) in ws.iter_rows(min_row=2, max_row=nf, min_col=cidx, max_col=cidx):
        cell.number_format = fmt
ws.auto_filter.ref = f"A1:N{nf}"
widths(ws, {col(i + 1): w for i, w in enumerate([12, 13, 12, 11, 15, 12, 20, 13, 12, 15, 15, 12, 15, 15])})
name("FactPeriod", ws, f"A2:A{nf}")


# ---------------------------------------------------------- 08_PIVOT_ANALYSIS
ws = wb.create_sheet("08_PIVOT_ANALYSIS")
ws["A1"] = "Analisis beban kunjungan dan waktu kapal di pelabuhan · UNCTADstat 2018S01–2023S02"
ws["A1"].font = TITLE
ws["A2"] = "Aturan agregasi: kategori All ships (00) tidak dijumlahkan dengan 8 jenis kapal; median waktu dibaca pada grain sumber (periode × ekonomi × jenis kapal) dan tidak dirata-ratakan."
ws["A2"].font = NOTE

# A. KPI block
r = 4
ws.cell(r, 1, "A. Angka utama").font = BOLD
header(ws, r + 1, 1, ["Metrik", "Nilai", "Definisi"])
kpi_rows = [
    ("Total sel observasi", "=COUNTA(CleanPeriod)", INT, "Baris periode × ekonomi × jenis kapal (23 ekonomi × 12 semester)"),
    ("Sel dengan jumlah kunjungan", "=SUM(CleanHasCalls)", INT, "72 sel Singapura 2018S01–2021S02 berstatus Not publishable"),
    ("Sel dengan median waktu", "=SUM(CleanHasDays)", INT, "596 sel kosong (Passenger & Ro-Ro tidak dilaporkan + Not publishable)"),
    ("Total kunjungan Indonesia 2018–2023", '=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,"00")', INT, "Akumulasi 12 semester kategori All ships (00)"),
    ("Kunjungan Indonesia 2018-S1", '=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,"00",CleanPeriod,"2018S01")', INT, "Semester awal pengamatan"),
    ("Kunjungan Indonesia 2023-S2", '=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,"00",CleanPeriod,"2023S02")', INT, "Semester akhir pengamatan"),
    ("Pertumbuhan kunjungan Indonesia 2018-S1 → 2023-S2", f"=B{r+7}/B{r+6}-1", PCT, "(2023-S2 / 2018-S1) − 1"),
    ("Median waktu Indonesia 2023-S2 (hari)", '=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,"00",CleanPeriod,"2023S02")', DEC3, "All ships · grain sumber"),
    ("Median waktu Indonesia 2023-S2 (jam)", f"=B{r+9}*24", DEC2, "24 × median_days pada grain sumber"),
    ("Median waktu Dunia 2023-S2 (hari)", '=SUMIFS(CleanMedianDays,CleanEconomyCode,"0000",CleanMarketCode,"00",CleanPeriod,"2023S02")', DEC3, "Benchmark World · All ships"),
    ("Median waktu Singapura 2023-S2 (hari)", '=SUMIFS(CleanMedianDays,CleanEconomyCode,"702",CleanMarketCode,"00",CleanPeriod,"2023S02")', DEC3, "Benchmark ASEAN · All ships"),
]
for i, (label, f, fmt, d) in enumerate(kpi_rows, start=r + 2):
    ws.cell(i, 1, label)
    ws.cell(i, 2, f).number_format = fmt
    ws.cell(i, 3, d)
body(ws, r + 2, r + 1 + len(kpi_rows), 1, 3)
body(ws, r + 2, r + 1 + len(kpi_rows), 2, 2, OUT)
name("IdnTotalCalls", ws, f"B{r+5}")
name("WorldDays23S2", ws, f"B{r+11}")
r += len(kpi_rows) + 4

# B. Indonesia semester trend (All ships)
idn_sem = pd.read_csv(analysis / "indonesia_semester.csv")
ws.cell(r, 1, "B. Tren semesteran Indonesia · Semua kapal (All ships)").font = BOLD
header(ws, r + 1, 1, ["Periode", "Label", "Kunjungan", "Pertumbuhan YoY", "Median hari", "Median jam", "Curah kering (hari)", "Curah cair (hari)", "Peti kemas (hari)"])
for k, pcode in enumerate(idn_sem.period_code):
    i = r + 2 + k
    ws.cell(i, 1, pcode)
    ws.cell(i, 2, idn_sem.period_label.iloc[k])
    ws.cell(i, 3, f'=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,"00",CleanPeriod,A{i})').number_format = INT
    ws.cell(i, 4, "" if k < 2 else f"=C{i}/C{i-2}-1").number_format = PCT
    ws.cell(i, 5, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,"00",CleanPeriod,A{i})').number_format = DEC3
    ws.cell(i, 6, f"=E{i}*24").number_format = DEC2
    ws.cell(i, 7, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,"05",CleanPeriod,A{i})').number_format = DEC3
    ws.cell(i, 8, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,"02",CleanPeriod,A{i})').number_format = DEC3
    ws.cell(i, 9, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,"03",CleanPeriod,A{i})').number_format = DEC3
last = r + 1 + len(idn_sem)
body(ws, r + 2, last, 1, 9)
body(ws, r + 2, last, 3, 9, OUT)
r = last + 2

# C. Indonesia by commercial market
idn_mkt = pd.read_csv(analysis / "indonesia_market_summary.csv", dtype={"market_code": str})
idn_mkt["market_code"] = idn_mkt["market_code"].str.zfill(2)
ws.cell(r, 1, "C. Indonesia menurut jenis kapal (2018-S1 vs 2023-S2)").font = BOLD
ws.cell(r + 1, 1, "Pertanyaan: Jenis kapal mana yang mendorong kenaikan beban dan waktu di pelabuhan? (All ships ditampilkan terpisah sebagai total).").font = NOTE
header(ws, r + 2, 1, ["Kode", "Jenis kapal", "Total 2018–2023", "Porsi", "2018-S1", "2023-S2", "Perubahan 5,5 thn", "Median 2018-S1 (hari)", "Median 2023-S2 (hari)", "Median 2023-S2 (jam)"])
for k, row in enumerate(idn_mkt.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.market_code)
    ws.cell(i, 2, row.market_name)
    ws.cell(i, 3, f'=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,A{i})').number_format = INT
    ws.cell(i, 4, f"=C{i}/IdnTotalCalls").number_format = PCT
    ws.cell(i, 5, f'=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,A{i},CleanPeriod,"2018S01")').number_format = INT
    ws.cell(i, 6, f'=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,A{i},CleanPeriod,"2023S02")').number_format = INT
    ws.cell(i, 7, f"=F{i}/E{i}-1").number_format = PCT
    has_days = not pd.isna(row.median_days_2023s2)
    ws.cell(i, 8, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,A{i},CleanPeriod,"2018S01")' if has_days else None).number_format = DEC3
    ws.cell(i, 9, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"360",CleanMarketCode,A{i},CleanPeriod,"2023S02")' if has_days else None).number_format = DEC3
    ws.cell(i, 10, f'=IF(I{i}="","",I{i}*24)').number_format = DEC2
last = r + 2 + len(idn_mkt)
body(ws, r + 3, last, 1, 10)
body(ws, r + 3, last, 3, 10, OUT)
r = last + 2

# D. 23 economies benchmark 2023S02 All ships
bench = pd.read_csv(analysis / "benchmark_2023s2_all.csv", dtype={"economy_code": str})
bench["economy_code"] = bench["economy_code"].map(lambda x: "0000" if x in ("0", "0000") else x.zfill(3))
ws.cell(r, 1, "D. Benchmark 23 ekonomi · Semua kapal · 2023-S2 (urut median terlama)").font = BOLD
header(ws, r + 1, 1, ["Kode", "Ekonomi", "Kelompok", "Kunjungan 2023-S2", "Median hari", "Median jam", "Rasio vs Dunia", "Rata-rata GT"])
for k, row in enumerate(bench.itertuples(index=False)):
    i = r + 2 + k
    ws.cell(i, 1, row.economy_code)
    ws.cell(i, 2, row.economy_name)
    ws.cell(i, 3, row.benchmark_group)
    ws.cell(i, 4, f'=SUMIFS(CleanCalls,CleanEconomyCode,A{i},CleanMarketCode,"00",CleanPeriod,"2023S02")').number_format = INT
    ws.cell(i, 5, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,A{i},CleanMarketCode,"00",CleanPeriod,"2023S02")').number_format = DEC3
    ws.cell(i, 6, f"=E{i}*24").number_format = DEC2
    ws.cell(i, 7, f"=E{i}/WorldDays23S2").number_format = DEC2
    ws.cell(i, 8, f'=SUMIFS(CleanAvgGT,CleanEconomyCode,A{i},CleanMarketCode,"00",CleanPeriod,"2023S02")').number_format = INT
last = r + 1 + len(bench)
body(ws, r + 2, last, 1, 8)
body(ws, r + 2, last, 4, 8, OUT)
r = last + 2

# E. Exception table (top 12 longest country x ship type in 2023S02)
exc = pd.read_csv(analysis / "exception_table_2023s2.csv").head(12)
ws.cell(r, 1, "E. Tabel pengecualian · 12 pasangan negara × jenis kapal terlama (2023-S2)").font = BOLD
ws.cell(r + 1, 1, "Indonesia muncul di peringkat 10 global pada Curah kering (Dry bulk carriers, 2,583 hari / 62,0 jam; 6.339 kunjungan, +7,2% YoY).").font = NOTE
header(ws, r + 2, 1, ["Ekonomi", "Jenis kapal", "Kunjungan 2023-S2", "Median hari", "Median jam", "Median Dunia (hari)", "Selisih vs Dunia (hari)"])
for k, row in enumerate(exc.itertuples(index=False)):
    i = r + 3 + k
    ws.cell(i, 1, row.economy_name)
    ws.cell(i, 2, row.market_name)
    ws.cell(i, 3, f'=SUMIFS(CleanCalls,CleanEconomy,A{i},CleanMarket,B{i},CleanPeriod,"2023S02")').number_format = INT
    ws.cell(i, 4, f'=SUMIFS(CleanMedianDays,CleanEconomy,A{i},CleanMarket,B{i},CleanPeriod,"2023S02")').number_format = DEC3
    ws.cell(i, 5, f"=D{i}*24").number_format = DEC2
    ws.cell(i, 6, f'=SUMIFS(CleanMedianDays,CleanEconomyCode,"0000",CleanMarket,B{i},CleanPeriod,"2023S02")').number_format = DEC3
    ws.cell(i, 7, f"=D{i}-F{i}").number_format = DEC3
last = r + 2 + len(exc)
body(ws, r + 3, last, 1, 7)
body(ws, r + 3, last, 3, 7, OUT)

widths(ws, {"A": 28, "B": 32, "C": 16, "D": 16, "E": 15, "F": 16, "G": 18, "H": 18, "I": 18, "J": 18})


# ---------------------------------------------------------- 09_QA_DICTIONARY
ws = wb.create_sheet("09_QA_DICTIONARY")
ws["A1"] = "Kontrol mutu dan kamus data"
ws["A1"].font = TITLE
kpi = pd.read_csv(analysis / "kpi.csv").iloc[0]
checks = [
    ("Baris 02_CLEAN_DATA = SQL", int(kpi.total_rows), "=COUNTA(CleanPeriod)"),
    ("Baris 07_FACT_PORT_CALL = SQL", int(kpi.total_rows), "=COUNTA(FactPeriod)"),
    ("Sel dengan kunjungan (calls) = SQL", int(kpi.rows_with_calls), "=SUM(CleanHasCalls)"),
    ("Sel dengan median waktu = SQL", int(kpi.rows_with_median_days), "=SUM(CleanHasDays)"),
    ("Sel calls kosong (Singapura 2018-2021)", 72, '=COUNTIF(CleanCallsStatus,"Not publishable")'),
    ("Sel median waktu Not available", 540, '=COUNTIF(CleanDaysStatus,"Not available or not separately reported")'),
    ("Sel median waktu Not publishable", 56, '=COUNTIF(CleanDaysStatus,"Not publishable")'),
    ("Ekonomi (termasuk World)", int(kpi.economies_incl_world), "=COUNTA(EconomyCode)"),
    ("Jenis pasar komersial (termasuk All ships)", int(kpi.markets_incl_all), "=COUNTA(MarketCode)"),
    ("Semester tercakup", int(kpi.semesters), "=COUNTA(PeriodCode)"),
    ("Ekonomi tanpa observasi (yatim)", 0, "=COUNTIF(EconomyObs,0)"),
    ("Pasar tanpa observasi (yatim)", 0, "=COUNTIF(CommercialMarketObs,0)"),
    ("Total kunjungan Indonesia (All ships 00)", int(kpi.idn_total_calls_2018_2023), '=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,"00")'),
    ("Total kunjungan Indonesia (8 jenis kapal)", int(kpi.idn_specific_calls_sum), '=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanIsAllShips,0)'),
    ("Kunjungan Indonesia 2023-S2 (All ships)", int(kpi.idn_calls_2023s2), '=SUMIFS(CleanCalls,CleanEconomyCode,"360",CleanMarketCode,"00",CleanPeriod,"2023S02")'),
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
    ("period_code / period_label", "char(7)", "Period / Period Label", "Kode semester UNCTAD (2018S01..2023S02) dan label rapi (2018-S1)", "0"),
    ("year_num / semester_num", "smallint", "turunan Period", "Tahun (2018–2023) dan semester (1 atau 2)", "0"),
    ("period_start", "date", "turunan Period", "Tanggal awal semester (YYYY-01-01 atau YYYY-07-01) untuk sumbu waktu Looker", "0"),
    ("economy_code / economy_name", "text", "Economy / Economy Label", "Kode UN M49 (0000 = World, 360 = Indonesia) dan nama ekonomi", "0"),
    ("region_name / benchmark_group", "text", "referensi", "Wilayah geografis dan kelompok pembanding dari economy_region.csv", "0"),
    ("market_code / market_name", "char(2)/text", "CommercialMarket / Label", "Kode pasar kapal (00 = All ships; 01–08 = jenis kapal)", "0"),
    ("segment_name", "text", "referensi", "Segmen muatan dari market_segment.csv", "0"),
    ("calls", "integer", "Number of port calls", "Jumlah kunjungan kapal dalam semester; NULL bila Not publishable", "72"),
    ("calls_prev_year / calls_yoy_pct", "integer / %", "turunan SQL & rumus", "Kunjungan semester sama tahun lalu dan pertumbuhan YoY (calls/prev − 1)", "466"),
    ("median_days / median_hours", "numeric", "Median time in port (days)", "Median waktu di pelabuhan (hari) & 24 × median_days (jam). Jangan dirata-ratakan!", "596"),
    ("avg_age_years / avg_size_gt", "numeric / int", "Average age / size (GT)", "Rata-rata umur kapal (tahun) dan ukuran tonase kotor (GT)", "72"),
    ("avg_capacity_dwt / max_capacity_dwt", "integer", "Average / Max DWT", "Rata-rata dan maksimum kapasitas bobot mati (deadweight tonnage)", "608"),
    ("avg_capacity_teu / max_capacity_teu", "integer", "Average / Max TEU", "Kapasitas peti kemas (TEU); hanya terisi untuk Container & All ships", "1.852"),
    ("calls_status / median_days_status", "text", "Missing value", "Reported, Not publishable, atau Not available or not separately reported", "0"),
    ("is_world_flag / is_all_ships_flag", "0/1", "turunan", "1 jika baris agregat (World / All ships); filter = 0 sebelum menjumlahkan", "0"),
    ("is_indonesia_flag", "0/1", "turunan", "1 jika economy_code = 360 (Indonesia)", "0"),
    ("has_calls_flag / has_median_days_flag", "0/1", "turunan", "1 jika nilai tersedia (tidak NULL)", "0"),
]
ws.cell(r, 1, "B. Kamus data 02_CLEAN_DATA").font = BOLD
header(ws, r + 1, 1, ["Kolom", "Tipe", "Sumber UNCTADstat", "Definisi", "Null"])
for i, values in enumerate(dictionary, start=r + 2):
    for j, v in enumerate(values, start=1):
        ws.cell(i, j, v).alignment = WRAP
body(ws, r + 2, r + 1 + len(dictionary), 1, 5)
widths(ws, {"A": 38, "B": 14, "C": 28, "D": 56, "E": 12})


# ----------------------------------------------------------------- 00_README
ws = wb.create_sheet("00_README", 0)
ws["A1"] = "07 · Perubahan beban dan waktu kapal di pelabuhan | UNCTADstat 2018–2023"
ws["A1"].font = TITLE
readme = [
    ("Keputusan", "Bagaimana kunjungan dan waktu di pelabuhan berubah menurut jenis kapal? (Perencana jaringan)"),
    ("Kelas data", "OBSERVASI · UNCTADstat (US.PortCalls_S + US.PortCallsArrivals_S) · CC BY 3.0 IGO"),
    ("Sumber", "https://unctadstat.unctad.org/datacentre/reportInfo/US.PortCalls_S (diunduh 14 Desember 2026)"),
    ("Cakupan", "23 ekonomi (World + 22 negara maritim termasuk Indonesia, Singapura, Filipina) · 2018-S1 s.d. 2023-S2 (12 semester) · 9 kategori kapal"),
    ("Grain", "1 baris = 1 periode × 1 ekonomi × 1 kategori kapal · 2.388 baris"),
    ("Aturan penting", "Jangan menjumlahkan All ships (00) bersama 8 rincian jenis kapal, jangan menjumlahkan World (0000) bersama negara, dan jangan merata-ratakan median."),
]
header(ws, 3, 1, ["Item", "Isi"])
for i, (k, v) in enumerate(readme, start=4):
    ws.cell(i, 1, k)
    ws.cell(i, 2, v).alignment = WRAP
body(ws, 4, 3 + len(readme), 1, 2)
r = 5 + len(readme)
ws.cell(r, 1, "Navigasi").font = BOLD
tabs = [
    ("01_RAW_DATA", "Gabungan 1:1 nilai asli UNCTADstat, ditandai warna masalah", len(raw)),
    ("02_CLEAN_DATA", "Tabel datar bersih + rumus Lookup/YoY/jam/flag (sumber Looker Studio)", len(mart)),
    ("03_CLEANING_LOG", "Log pembersihan before → after dengan cek COUNTIF ke RAW", None),
    ("04_1NF", "Atomisitas sel & pemecahan atribut komposit Period", None),
    ("05_2NF", "Penghapusan dependensi parsial dari kunci komposit", None),
    ("06_3NF", "Tabel referensi 3NF (region, economy, cargo_segment, commercial_market, missing_status)", sum(model_counts.values())),
    ("07_FACT_PORT_CALL", "Tabel observasi inti port_call_observation dengan FK", len(fact)),
    ("08_PIVOT_ANALYSIS", "Ringkasan KPI, tren Indonesia, benchmark 23 ekonomi & tabel pengecualian", None),
    ("09_QA_DICTIONARY", "15 kontrol rekonsiliasi PostgreSQL ↔ Sheets + kamus data", None),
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

out = root / "03-spreadsheet/UNCTAD-PortCalls-2018-2023.xlsx"
wb.save(out)
print(out, [s.title for s in wb], len(names), "named ranges")
