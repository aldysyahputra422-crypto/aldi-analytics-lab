"""Reconcile a Google Sheets XLSX export of Project 05 against PostgreSQL reporting_mart.csv."""
from pathlib import Path
import sys

import pandas as pd
from openpyxl import load_workbook

root = Path(__file__).resolve().parents[1]


from datetime import date, datetime


DATE_COLS = {"test_date", "month_start", "week_start"}


def _fmt(col, v):
    if pd.isna(v):
        return ""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d") if col in DATE_COLS else v.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, date):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def _normalize(df):
    out = df.copy()
    for col in out.columns:
        out[col] = out[col].map(lambda v, c=col: _fmt(c, v))
    return out


def verify(xlsx_path):
    wb = load_workbook(xlsx_path, data_only=True)
    ws = wb["02_CLEAN_DATA"]
    rows = list(ws.iter_rows(values_only=True))
    sheet_df = pd.DataFrame(rows[1:], columns=rows[0]).iloc[:, :17]
    mart = pd.read_csv(root / "06-analytics/reporting_mart.csv")
    assert len(sheet_df) == len(mart), f"Row count mismatch: {len(sheet_df)} vs {len(mart)}"
    assert list(sheet_df.columns) == list(mart.columns), "Column header mismatch"

    s_norm = _normalize(sheet_df).reset_index(drop=True)
    m_norm = _normalize(mart).reset_index(drop=True)
    diff = s_norm.ne(m_norm)
    if diff.any().any():
        bad_cols = [c for c in diff.columns if diff[c].any()]
        first_row = int(diff.any(axis=1).idxmax())
        raise AssertionError(
            f"Cell value mismatch in columns {bad_cols}; first diff at row {first_row + 2}: "
            f"sheet={s_norm.loc[first_row, bad_cols].to_dict()} vs mart={m_norm.loc[first_row, bad_cols].to_dict()}"
        )

    qa = wb["09_QA_DICTIONARY"]
    statuses = [qa.cell(r, 5).value for r in range(5, 17)]
    assert all(s == "OK" for s in statuses), f"QA status failure: {statuses}"
    print("PASS:", len(sheet_df), "rows and all 17 columns reconciled cell-for-cell, 12/12 QA checks OK")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python verify_sheet.py <exported-from-google.xlsx>")
    verify(sys.argv[1])
