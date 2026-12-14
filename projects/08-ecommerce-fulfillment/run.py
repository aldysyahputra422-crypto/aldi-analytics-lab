"""Rebuild Project 08 from Olist (Kaggle, CC BY-NC-SA 4.0): verify hash, profile, clean, load PostgreSQL, export."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import uuid
import zipfile

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D08-01"]
CLEAN = data / "orders_clean.csv"
RAW_DIR = data / "raw"

EXPECTED_HASHES = {
    "olist.zip": "967e41e04fc306fe604e2a693f488995a8b41e5047418f8a5c8e4abd6deca784",
    "olist_orders_dataset.csv": "8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf",
    "olist_customers_dataset.csv": "983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2",
}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def acquire():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = RAW_DIR / "olist.zip"
    orders_csv = RAW_DIR / "olist_orders_dataset.csv"
    customers_csv = RAW_DIR / "olist_customers_dataset.csv"
    if not orders_csv.exists() or not customers_csv.exists():
        if not zip_path.exists():
            token = os.environ.get("KAGGLE_API_TOKEN")
            if not token:
                raise RuntimeError("KAGGLE_API_TOKEN is required to download Olist from Kaggle.")
            subprocess.run(
                ["curl", "-fSL", "-K", "-", "-o", str(zip_path),
                 "https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"],
                input=f'header = "Authorization: Bearer {token}"\n',
                text=True,
                check=True,
            )
        if sha256(zip_path) != EXPECTED_HASHES["olist.zip"]:
            raise ValueError("olist.zip SHA-256 mismatch against D08-01.")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(RAW_DIR)
    for name in ("olist_orders_dataset.csv", "olist_customers_dataset.csv"):
        if sha256(RAW_DIR / name) != EXPECTED_HASHES[name]:
            raise ValueError(f"{name} SHA-256 mismatch against D08-01.")
    return orders_csv, customers_csv


def profile_and_clean(orders_csv, customers_csv):
    orders = pd.read_csv(orders_csv, dtype=str, keep_default_na=False)
    customers = pd.read_csv(customers_csv, dtype=str, keep_default_na=False)
    assert orders.shape == (99441, 8) and orders["order_id"].is_unique
    assert customers.shape == (99441, 5) and customers["customer_id"].is_unique
    assert set(orders["customer_id"]) == set(customers["customer_id"])

    joined = orders.merge(
        customers[["customer_id", "customer_unique_id", "customer_state"]],
        on="customer_id",
        how="inner",
        validate="one_to_one",
    )
    assert len(joined) == len(orders)

    log = []

    def record(rule, column, affected, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(affected), "action": action})

    # Scope lock: complete calendar year 2017 (2016 has 329 partial orders; 2018 ends in Aug with 20 Sep-Oct tail).
    in_2017 = joined["order_purchase_timestamp"].str.startswith("2017-")
    excluded = (~in_2017).sum()
    df = joined[in_2017].copy()
    assert len(df) == 45101
    record("C1", "order_purchase_timestamp", excluded,
           "Scoped to complete calendar year 2017 (45,101 rows); excluded 329 rows in 2016 and 54,011 rows in 2018")

    # Parse timestamps (local Brazil time as published by Olist) and preserve anomaly flags before date truncation.
    ts_cols = {
        "order_purchase_timestamp": "purchase_date",
        "order_approved_at": "approved_date",
        "order_delivered_carrier_date": "carrier_date",
        "order_delivered_customer_date": "delivered_date",
        "order_estimated_delivery_date": "estimated_date",
    }
    parsed = {}
    for src, dst in ts_cols.items():
        blank = (df[src] == "").sum()
        if blank:
            record("C2", src, blank, "Empty string converted to NULL; not imputed")
        parsed[dst] = pd.to_datetime(df[src].replace("", pd.NA))
        df[dst] = parsed[dst].dt.strftime("%Y-%m-%d")

    record("C3", "5 timestamp columns", len(df),
           "Timestamp (local time) reduced to ISO calendar date YYYY-MM-DD for date-level SLA comparison")

    df["carrier_after_delivered"] = (
        parsed["carrier_date"].notna()
        & parsed["delivered_date"].notna()
        & (parsed["delivered_date"] < parsed["carrier_date"])
    )
    df["approved_after_carrier"] = (
        parsed["approved_date"].notna()
        & parsed["carrier_date"].notna()
        & (parsed["carrier_date"] < parsed["approved_date"])
    )
    record("C4", "order_delivered_customer_date", df["carrier_after_delivered"].sum(),
           "Flagged carrier_after_delivered=true (timestamp delivered < carrier); raw dates preserved")
    record("C5", "order_delivered_carrier_date", df["approved_after_carrier"].sum(),
           "Flagged approved_after_carrier=true (timestamp carrier < approved); raw dates preserved")

    delivered_no_date = ((df["order_status"] == "delivered") & parsed["delivered_date"].isna()).sum()
    record("C6", "order_delivered_customer_date", delivered_no_date,
           "Delivered orders without delivery date retained; excluded from SLA denominator (delivered_eval_flag=0)")

    # Whitespace & domain assertions
    for col in ["order_id", "customer_id", "customer_unique_id", "order_status", "customer_state"]:
        assert (df[col].str.strip() == df[col]).all(), col
    record("C7", "all text", 0, "Checked for edge whitespace; none found")

    states = set(pd.read_csv(data / "reference/brazil_state.csv").state_code)
    assert set(df["customer_state"]) == states
    assert (parsed["estimated_date"].dt.date >= parsed["purchase_date"].dt.date).all()
    assert (parsed["delivered_date"].dropna().dt.date >= parsed["purchase_date"].loc[parsed["delivered_date"].notna()].dt.date).all()
    assert (parsed["approved_date"].dropna().dt.date >= parsed["purchase_date"].loc[parsed["approved_date"].notna()].dt.date).all()
    assert (parsed["carrier_date"].dropna().dt.date >= parsed["purchase_date"].loc[parsed["carrier_date"].notna()].dt.date).all()

    cols = [
        "order_id", "customer_id", "customer_unique_id", "order_status",
        "purchase_date", "approved_date", "carrier_date", "delivered_date", "estimated_date",
        "customer_state", "carrier_after_delivered", "approved_after_carrier",
    ]
    df = df[cols].sort_values(["purchase_date", "order_id"])
    df.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({
        "non_null": df.notna().sum(),
        "null": df.isna().sum(),
        "distinct": df.nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print("cleaned rows:", len(df), "states:", df["customer_state"].nunique())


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
        if persist:
            conn.execute("DROP SCHEMA IF EXISTS p08 CASCADE")
        else:
            schema = schema.replace("p08", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        with conn.cursor().copy("COPY state_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "reference/brazil_state.csv").read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))
        exports = {
            "brazil_state": "SELECT * FROM brazil_state ORDER BY 1",
            "order_status": "SELECT * FROM order_status ORDER BY 1",
            "customer_account": "SELECT * FROM customer_account ORDER BY 1",
            "customer": "SELECT * FROM customer ORDER BY 1",
            "orders": "SELECT * FROM orders ORDER BY purchase_date, order_id",
            "fact_order": "SELECT * FROM fact_order ORDER BY date_key, order_id",
            "reporting_mart": "SELECT * FROM reporting_mart ORDER BY purchase_date, order_id",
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


def dump(conn, query, target):
    cur = conn.execute(query)
    frame = pd.DataFrame(cur.fetchall(), columns=[f.name for f in cur.description])
    if target.parent.name == "model":
        for c in frame.select_dtypes("float"):
            if frame[c].dropna().mod(1).eq(0).all():
                frame[c] = frame[c].astype("Int64")
    frame.to_csv(target, index=False)
    print(target.relative_to(root), len(frame))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true", help="verify raw Olist CSVs and rebuild orders_clean.csv")
    parser.add_argument("--persist", action="store_true", help="persist schema p08 in PostgreSQL")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(*acquire())
    build(args.database, args.persist)
