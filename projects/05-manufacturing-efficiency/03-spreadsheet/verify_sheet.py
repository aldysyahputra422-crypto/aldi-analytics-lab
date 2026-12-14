"""Reconcile a Google Sheets XLSX export of Project 05 against PostgreSQL reporting_mart.csv."""
from pathlib import Path
import sys

import pandas as pd
from openpyxl import load_workbook

root = Path(__file__).resolve().parents[1]


def verify(xlsx_path):
    wb = load_workbook(xlsx_path, data_only=True)
    ws = wb["02_CLEAN_DATA"]
    rows = list(ws.iter_rows(values_only=True))
    sheet_df = pd.DataFrame(rows[1:], columns=rows[0])
    mart = pd.read_csv(root / "06-analytics/reporting_mart.csv")
    assert len(sheet_df) == len(mart), f"Row count mismatch: {len(sheet_df)} vs {len(mart)}"
    assert list(sheet_df.columns[:17]) == list(mart.columns), "Column header mismatch"
    qa = wb["09_QA_DICTIONARY"]
    statuses = [qa.cell(r, 5).value for r in range(5, 17)]
    assert all(s == "OK" for s in statuses), f"QA status failure: {statuses}"
    print("PASS:", len(sheet_df), "rows reconciled, 12/12 QA checks OK")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python verify_sheet.py <exported-from-google.xlsx>")
    verify(sys.argv[1])
