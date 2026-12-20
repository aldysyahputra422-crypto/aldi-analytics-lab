"""Compare a Google Sheets XLSX export with the PostgreSQL reporting mart, row by row."""
import sys
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
root = Path(__file__).resolve().parents[1]
path = sys.argv[1] if len(sys.argv) > 1 else root / "03-spreadsheet/CFPB-2024.xlsx"
sheet = pd.read_excel(path, sheet_name="02_CLEAN_DATA")
mart = pd.read_csv(root / "06-analytics/reporting_mart.csv")
cols = ["complaint_id", "date_received", "month_start", "product", "sub_product", "issue", "sub_issue",
        "company", "state", "state_name", "census_region", "submitted_via", "company_response",
        "timely_response", "late_flag", "monetary_relief_flag", "any_relief_flag",
        "older_american_flag", "servicemember_flag", "days_to_company"]
for frame in (sheet, mart):
    for c in ("date_received", "month_start"):
        frame[c] = pd.to_datetime(frame[c]).dt.strftime("%Y-%m-%d")
    frame["complaint_id"] = frame["complaint_id"].astype("int64")
    for c in cols[14:]:
        frame[c] = frame[c].astype("int64")
mart["state_name"] = mart["state_name"].fillna("Not provided")
a = sheet[cols].sort_values("complaint_id").reset_index(drop=True).astype(str)
b = mart[cols].sort_values("complaint_id").reset_index(drop=True).astype(str)
diff = (a != b)
print("rows sheet", len(a), "rows sql", len(b), "mismatched cells", int(diff.values.sum()))
if diff.values.any():
    print(diff.sum()[diff.sum() > 0])
    sys.exit(1)
