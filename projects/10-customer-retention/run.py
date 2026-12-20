"""Rebuild Project 10 from UCI Online Retail (CC BY 4.0): verify hash, profile, clean, load PostgreSQL, export."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import urllib.request
import uuid
import zipfile

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D10-01"]
CLEAN = data / "transactions_clean.csv"
PUBLIC_RAW = data / "invoices_raw_public.csv"
SAMPLE_1NF = data / "sample_1nf_raw.csv"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def acquire():
    raw_dir = data / "raw"
    raw_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
    zip_path = raw_dir / "online_retail.zip"
    xlsx_path = raw_dir / "Online Retail.xlsx"
    hashes = re.findall(r"=([0-9a-f]{64})", meta["sha256"])
    zip_hash, xlsx_hash = hashes[0], hashes[1]

    if not zip_path.exists():
        url = re.search(r'"(https://archive\.ics\.uci\.edu/[^"]+)"', meta["retrieval"])[1]
        with urllib.request.urlopen(url, timeout=120) as response:
            content = response.read()
        with zip_path.open("wb") as output:
            output.write(content)
    if sha256(zip_path) != zip_hash:
        raise ValueError("ZIP hash mismatch against D10-01.")

    if not xlsx_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(raw_dir)
    if sha256(xlsx_path) != xlsx_hash:
        raise ValueError("XLSX hash mismatch against D10-01.")
    return xlsx_path


def profile_and_clean(path):
    raw = pd.read_excel(
        path,
        dtype={"InvoiceNo": str, "StockCode": str, "Description": str, "CustomerID": str, "Country": str},
    )
    assert raw.shape == (541909, 8), f"Unexpected raw shape: {raw.shape}"
    raw["line_id"] = range(1, len(raw) + 1)
    raw["CustomerID_clean"] = raw["CustomerID"].str.replace(r"\.0$", "", regex=True)
    raw["gross_rev"] = raw["Quantity"] * raw["UnitPrice"]

    # Raw invoice-level public layer (all 25,900 raw invoices across 13 months, fits Google Sheets)
    inv_raw = raw.groupby("InvoiceNo", sort=False).agg(
        CustomerID=("CustomerID_clean", lambda s: s.dropna().iloc[0] if s.notna().any() else ""),
        Country=("Country", "first"),
        FirstInvoiceDate=("InvoiceDate", lambda s: s.min().strftime("%Y-%m-%d %H:%M:%S")),
        LineCount=("StockCode", "count"),
        DistinctSKU=("StockCode", "nunique"),
        MinQuantity=("Quantity", "min"),
        MinUnitPrice=("UnitPrice", "min"),
        GrossRevenue=("gross_rev", lambda s: round(float(s.sum()), 2)),
        TimestampCount=("InvoiceDate", "nunique"),
    ).reset_index()
    assert len(inv_raw) == 25900
    inv_raw.to_csv(PUBLIC_RAW, index=False)

    # Save a real sample invoice with repeated StockCode & whitespace in Description for 04_1NF
    sample_inv = "536381"
    s1nf = raw.loc[
        raw["InvoiceNo"] == sample_inv,
        ["line_id", "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID_clean", "Country"],
    ].head(10).copy()
    s1nf["InvoiceDate"] = s1nf["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    s1nf.rename(columns={"CustomerID_clean": "CustomerID"}).to_csv(SAMPLE_1NF, index=False)

    # Sequential cleaning rules with real examples
    inv = raw["InvoiceNo"]
    log = []

    def record(rule, column, mask_rows, inv_count, example_inv, before, after, action):
        log.append({
            "rule": rule,
            "column": column,
            "rows_affected": int(mask_rows),
            "invoices_affected": int(inv_count),
            "example_invoice": example_inv,
            "before_sample": before,
            "after_sample": after,
            "action": action,
        })

    m_cancel = inv.str.startswith("C")
    ex_cancel = raw.loc[m_cancel, "InvoiceNo"].iloc[0]
    record("C1", "InvoiceNo", m_cancel.sum(), raw.loc[m_cancel, "InvoiceNo"].nunique(),
           ex_cancel, ex_cancel, "EXCLUDED", "Remove cancellation invoices (prefix C)")
    df = raw.loc[~m_cancel].copy()

    m_adj = df["InvoiceNo"].str.startswith("A")
    ex_adj = df.loc[m_adj, "InvoiceNo"].iloc[0]
    record("C2", "InvoiceNo", m_adj.sum(), df.loc[m_adj, "InvoiceNo"].nunique(),
           ex_adj, ex_adj, "EXCLUDED", "Remove bad-debt adjustment records (prefix A)")
    df = df.loc[~m_adj].copy()

    m_null_cust = df["CustomerID"].isna()
    ex_null = df.loc[m_null_cust, "InvoiceNo"].iloc[0]
    record("C3", "CustomerID", m_null_cust.sum(), df.loc[m_null_cust, "InvoiceNo"].nunique(),
           ex_null, "NULL", "EXCLUDED", "Remove guest/anonymous rows without CustomerID")
    df = df.loc[~m_null_cust].copy()

    m_qty = df["Quantity"] <= 0
    record("C4", "Quantity", m_qty.sum(), df.loc[m_qty, "InvoiceNo"].nunique(),
           "-", "<= 0", "EXCLUDED", "Check non-positive Quantity (0 remaining after C1 & C3)")
    df = df.loc[~m_qty].copy()

    m_price = df["UnitPrice"] <= 0
    ex_price = df.loc[m_price, "InvoiceNo"].iloc[0]
    all_zero_inv = df.groupby("InvoiceNo")["UnitPrice"].max()
    zero_inv_cnt = int((all_zero_inv <= 0).sum())
    record("C5", "UnitPrice", m_price.sum(), zero_inv_cnt,
           ex_price, "0.00", "EXCLUDED", "Remove zero/negative UnitPrice lines (4 full invoices + 36 mixed lines)")
    df = df.loc[~m_price].copy()

    assert len(df) == 397884
    assert len(raw) == len(df) + (m_cancel.sum() + m_adj.sum() + m_null_cust.sum() + m_qty.sum() + m_price.sum())

    # Trim edge whitespace on Description
    desc_raw = df["Description"].astype(str)
    desc_trim = desc_raw.str.strip()
    m_ws = desc_raw != desc_trim
    ex_ws_row = df.loc[m_ws].iloc[0]
    df["Description"] = desc_trim
    record("C6", "Description", m_ws.sum(), df.loc[m_ws, "InvoiceNo"].nunique(),
           ex_ws_row["InvoiceNo"], repr(ex_ws_row["Description"]), repr(ex_ws_row["Description"].strip()),
           "Trim leading/trailing whitespace in Description")

    # Standardize dates, types, and column names
    df["invoice_ts"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df["invoice_date"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d")
    df["customer_id"] = df["CustomerID_clean"].astype(int)
    record("C7", "InvoiceDate, CustomerID, line_id", len(df), df["InvoiceNo"].nunique(),
           df["InvoiceNo"].iloc[0], "Excel datetime / float ID", "ISO date + int ID + line_id PK",
           "Format ISO dates, cast CustomerID to integer, retain source sequence line_id")

    # Functional dependency assertions
    assert df["Description"].notna().all() and (df["Description"].str.len() > 0).all()
    assert df.groupby("InvoiceNo")["customer_id"].nunique().max() == 1
    assert df.groupby("InvoiceNo")["invoice_date"].nunique().max() == 1
    assert df.groupby("InvoiceNo")["Country"].nunique().max() == 1

    out = df[["line_id", "InvoiceNo", "StockCode", "Description", "Quantity",
              "invoice_ts", "invoice_date", "UnitPrice", "customer_id", "Country"]].rename(columns={
        "InvoiceNo": "invoice_no",
        "StockCode": "stock_code",
        "Description": "description",
        "Quantity": "quantity",
        "UnitPrice": "unit_price",
        "Country": "country",
    })
    out.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({
        "raw_non_null": raw[["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]].notna().sum(),
        "raw_null": raw[["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]].isna().sum(),
        "raw_distinct": raw[["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]].nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print(f"clean_lines={len(out)} invoices={out['invoice_no'].nunique()} customers={out['customer_id'].nunique()}")


def queries():
    text = (root / "05-sql/analytical_queries.sql").read_text()
    for block in text.split("-- name: ")[1:]:
        name, _, body = block.partition("\n")
        yield name.strip(), body.strip().rstrip(";")


def dump(conn, query, target):
    cur = conn.execute(query)
    frame = pd.DataFrame(cur.fetchall(), columns=[f.name for f in cur.description])
    frame.to_csv(target, index=False)
    print(target.relative_to(root), len(frame))


def build(database, persist):
    def sql(name):
        return (root / "05-sql" / f"{name}.sql").read_text()

    with psycopg.connect(dbname=database, host="/var/run/postgresql") as conn:
        schema = sql("schema")
        if not persist:
            schema = schema.replace("p10", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            "country": "SELECT * FROM country ORDER BY country_id",
            "customer": "SELECT * FROM customer ORDER BY customer_id",
            "product": "SELECT * FROM product ORDER BY stock_code",
            "invoice": "SELECT * FROM invoice ORDER BY invoice_date, invoice_no",
            "dim_cohort": "SELECT * FROM dim_cohort ORDER BY cohort_month",
            "dim_customer": "SELECT * FROM dim_customer ORDER BY customer_key",
            "fact_invoice": "SELECT * FROM fact_invoice ORDER BY date_key, invoice_no",
            "reporting_mart": "SELECT * FROM reporting_mart ORDER BY invoice_date, invoice_no",
        }
        (analytics / "model").mkdir(parents=True, exist_ok=True)
        (analytics / "analysis").mkdir(parents=True, exist_ok=True)
        for table, query in exports.items():
            target = analytics / ("reporting_mart.csv" if table == "reporting_mart" else f"model/{table}.csv")
            dump(conn, query, target)
        for name, query in queries():
            dump(conn, query, analytics / "analysis" / f"{name}.csv")
        if not persist:
            conn.rollback()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true", help="verify raw archive hash and rebuild clean CSV")
    parser.add_argument("--persist", action="store_true", help="persist schema p10 in PostgreSQL")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(acquire())
    build(args.database, args.persist)
