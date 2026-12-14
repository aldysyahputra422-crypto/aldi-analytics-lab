"""Rebuild Project 09 from the published CFPB extract: profile, clean, load PostgreSQL, export."""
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
CLEAN = data / "complaints_clean.csv"
PUBLIC_RAW = data / "complaints_raw_public.csv"
RENAME = {
    "Complaint ID": "complaint_id", "Date received": "date_received", "Product": "product",
    "Sub-product": "sub_product", "Issue": "issue", "Sub-issue": "sub_issue",
    "Company public response": "company_public_response", "Company": "company", "State": "state",
    "Tags": "tags", "Submitted via": "submitted_via", "Date sent to company": "date_sent_to_company",
    "Company response to consumer": "company_response", "Timely response?": "timely_response",
}


def acquire():
    path = data / "raw" / "cfpb.csv"
    path.parent.mkdir(mode=0o700, exist_ok=True)
    if not path.exists():
        url = re.search(r"'(https://www.consumerfinance.gov/[^']+)'", meta["retrieval"])[1]
        with urllib.request.urlopen(url, timeout=90) as response:
            content = response.read()
        with path.open("xb") as output:
            output.write(content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != meta["sha256"].split()[0]:
        raise ValueError("Source changed. Review the new snapshot before accepting it.")
    return path


def profile_and_clean(path):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    assert raw.shape == (23074, 15) and raw["Complaint ID"].is_unique
    assert not raw.duplicated().any() and not raw.drop(columns="Complaint ID").duplicated().any()
    # Raw layer for publication: original names and values, minus the ZIP code column.
    raw.drop(columns="ZIP code").to_csv(PUBLIC_RAW, index=False)

    df = raw.drop(columns="ZIP code").rename(columns=RENAME).replace({"None": None})
    log = []

    def record(rule, column, affected, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(affected), "action": action})

    for col in ["sub_issue", "company_public_response", "state", "tags"]:
        record("C1", col, df[col].isna().sum(), "Literal 'None' converted to NULL; not imputed")
    um = df.state == "UNITED STATES MINOR OUTLYING ISLANDS"
    df.loc[um, "state"] = "UM"
    record("C2", "state", um.sum(), "Full name replaced by USPS code UM")
    received = pd.to_datetime(df.date_received, utc=True)
    sent = pd.to_datetime(df.date_sent_to_company, utc=True)
    df["date_received"] = received.dt.strftime("%Y-%m-%d")
    df["date_sent_to_company"] = sent.dt.strftime("%Y-%m-%d")
    record("C3", "date_received, date_sent_to_company", len(df), "ISO timestamp (UTC) reduced to calendar date")
    for col in df.columns:
        if df[col].dtype == object:
            stripped = df[col].str.strip()
            changed = (stripped != df[col]) & df[col].notna()
            assert not changed.any(), col
    record("C4", "all text", 0, "Checked for edge whitespace; none found")

    lag = (pd.to_datetime(df.date_sent_to_company) - pd.to_datetime(df.date_received)).dt.days
    assert (received.dt.year == 2024).all() and (lag >= 0).all()
    assert set(df.timely_response) == {"Yes", "No"}
    assert df.groupby("sub_product").product.nunique().max() == 1
    assert df.dropna(subset=["sub_issue"]).groupby("sub_issue").issue.nunique().max() == 1
    states = set(pd.read_csv(data / "reference/state.csv").state_code)
    assert set(df.state.dropna()) <= states
    order = ["complaint_id", "date_received", "product", "sub_product", "issue", "sub_issue",
             "company_public_response", "company", "state", "tags", "submitted_via",
             "date_sent_to_company", "company_response", "timely_response"]
    df = df[order].sort_values(["date_received", "complaint_id"], key=lambda c: c.astype(int) if c.name == "complaint_id" else c)
    df.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({"non_null": df.notna().sum(), "null": df.isna().sum(), "distinct": df.nunique()})
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print("rows", len(df), "days_to_company", lag.agg(["min", "median", "max"]).to_dict())


def queries():
    text = (root / "05-sql/analytical_queries.sql").read_text()
    for block in text.split("-- name: ")[1:]:
        name, _, body = block.partition("\n")
        yield name.strip(), body.strip().rstrip(";")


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
            cp.write(CLEAN.read_bytes())
        with conn.cursor().copy("COPY state_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "reference/state.csv").read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))
        exports = {t: f"SELECT * FROM {t} ORDER BY 1" for t in [
            "product", "sub_product", "issue", "sub_issue", "company", "state", "channel",
            "company_response", "public_response", "tag", "complaint"]}
        exports["complaint_tag"] = "SELECT * FROM complaint_tag ORDER BY 1, 2"
        exports["reporting_mart"] = "SELECT * FROM reporting_mart ORDER BY date_received, complaint_id"
        (analytics / "model").mkdir(exist_ok=True)
        (analytics / "analysis").mkdir(exist_ok=True)
        for table, query in exports.items():
            target = analytics / ("reporting_mart.csv" if table == "reporting_mart" else f"model/{table}.csv")
            dump(conn, query, target)
        for name, query in queries():
            dump(conn, query, analytics / "analysis" / f"{name}.csv")
        if not persist:
            conn.rollback()


def dump(conn, query, target):
    cur = conn.execute(query)
    frame = pd.DataFrame(cur.fetchall(), columns=[f.name for f in cur.description])
    if target.parent.name == "model":
        for c in frame.select_dtypes("float"):
            frame[c] = frame[c].astype("Int64")
    frame.to_csv(target, index=False)
    print(target.relative_to(root), len(frame))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true", help="re-read the private raw extract and rebuild the clean CSV")
    parser.add_argument("--persist", action="store_true")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(acquire())
    build(args.database, args.persist)
