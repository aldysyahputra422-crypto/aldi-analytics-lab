"""Run with Python, pandas and psycopg against a fresh local database."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import urllib.request
import uuid

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D09-01"]


def profile():
    path = data / "raw" / "cfpb.csv"
    path.parent.mkdir(mode=0o700, exist_ok=True)
    if not path.exists():
        url = re.search(r"'(https://www.consumerfinance.gov/[^']+)'", meta["retrieval"])[1]
        with urllib.request.urlopen(url, timeout=90) as response:
            content = response.read()
        with path.open("xb") as output:
            output.write(content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != meta["sha256"].split()[0]:
        raise ValueError("Source changed. Review new snapshot; use published aggregates to reproduce.")
    df = pd.read_csv(path, dtype=str)
    assert df.shape == (23074, 15) and df["Complaint ID"].is_unique
    assert not df.duplicated().any() and not df.drop(columns="Complaint ID").duplicated().any()
    required = ["Complaint ID", "Date received", "Product", "Issue", "Timely response?",
                "Company response to consumer", "Date sent to company"]
    assert not df[required].isna().any().any()
    assert set(df.Product) == {"Prepaid card", "Money transfer, virtual currency, or money service"}
    assert set(df["Timely response?"]) == {"Yes", "No"}
    assert set(df["Company response to consumer"]) == {
        "Closed with explanation", "Closed with monetary relief",
        "Closed with non-monetary relief", "Untimely response"}
    assert df.Issue.nunique() == 21 and (df.Issue == df.Issue.str.strip()).all()
    received = pd.to_datetime(df["Date received"], utc=True)
    sent = pd.to_datetime(df["Date sent to company"], utc=True)
    lag = (sent.dt.normalize() - received.dt.normalize()).dt.days
    assert (received.dt.year == 2024).all() and (lag >= 0).all()
    audit = pd.DataFrame({"missing": df.isna().sum(), "distinct": df.nunique()})
    audit.to_csv(data / "profile.csv", index_label="field")
    print("Calendar days to referral (not response):", lag.agg(["min", "median", "max"]).to_dict())
    safe = pd.DataFrame({
        "month_start": received.dt.strftime("%Y-%m-01"), "product": df.Product,
        "issue": df.Issue, "complaints": 1, "late": (df["Timely response?"] == "No").astype(int),
        "monetary": (df["Company response to consumer"] == "Closed with monetary relief").astype(int)
    }).groupby(["month_start", "product", "issue"], as_index=False).sum()
    assert safe.complaints.sum() == len(df)
    safe.to_csv(data / "aggregates.csv", index=False)


def build(database, persist):
    def sql(name):
        return (root / "05-sql" / f"{name}.sql").read_text()

    with psycopg.connect(dbname=database, host="/var/run/postgresql") as conn:
        schema = sql("schema")
        if not persist:
            schema = schema.replace("p09", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "aggregates.csv").read_bytes())
        for name in ["transformations", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))
        for table, query in {
            "product": "SELECT * FROM product ORDER BY 1",
            "issue": "SELECT * FROM issue ORDER BY 1",
            "complaint_month": "SELECT * FROM complaint_month ORDER BY 1,2,3",
            "reporting_mart": 'SELECT * FROM reporting_mart ORDER BY 1, product COLLATE "C", issue COLLATE "C"',
            "benchmarks": sql("analytical_queries"),
        }.items():
            cur = conn.execute(query)
            result = pd.DataFrame(cur.fetchall(), columns=[field.name for field in cur.description])
            result.to_csv(analytics / f"{table}.csv", index=False)
            print(table, len(result))
        if not persist:
            conn.rollback()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true")
    parser.add_argument("--persist", action="store_true")
    args = parser.parse_args()
    if args.acquire:
        profile()
    build(args.database, args.persist)
