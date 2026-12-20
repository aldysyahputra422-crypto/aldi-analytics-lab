"""Rebuild Project 05 from UCI SECOM (id 179): download, verify SHA-256, profile, clean, load PostgreSQL, export."""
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
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D05-01"]
CLEAN = data / "secom_clean.csv"
PUBLIC_RAW = data / "secom_labels_raw_public.csv"


def _expected_hash(token):
    m = re.search(rf"{re.escape(token)}\s+([0-9a-f]{{64}})", meta["sha256"])
    if not m:
        raise ValueError(f"Expected SHA-256 for {token} not found in DATASET_FEASIBILITY.json")
    return m.group(1)


def acquire():
    raw_dir = data / "raw"
    raw_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    zip_path = raw_dir / "secom.zip"
    labels_path = raw_dir / "secom_labels.data"
    if not zip_path.exists():
        url = re.search(r"(https://archive\.ics\.uci\.edu/[^\s;)]+\.zip)", meta["retrieval"]).group(1)
        with urllib.request.urlopen(url, timeout=90) as response:
            content = response.read()
        with zip_path.open("xb") as output:
            output.write(content)
    if hashlib.sha256(zip_path.read_bytes()).hexdigest() != _expected_hash("zip"):
        raise ValueError("Source zip hash mismatch. Review the snapshot before accepting it.")
    if not labels_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            zf.extract("secom_labels.data", raw_dir)
    if hashlib.sha256(labels_path.read_bytes()).hexdigest() != _expected_hash("secom_labels.data"):
        raise ValueError("secom_labels.data hash mismatch.")
    return labels_path


def profile_and_clean(path):
    records = []
    with path.open("r", encoding="utf-8") as fh:
        for idx, line in enumerate(fh, start=1):
            stripped = line.strip()
            parts = stripped.split(" ", 1)
            assert len(parts) == 2, f"Malformed line {idx}: {stripped}"
            records.append((idx, parts[0], parts[1]))
    raw = pd.DataFrame(records, columns=["source_row", "raw_label", "raw_timestamp"])
    assert raw.shape == (1567, 3)
    assert raw["source_row"].is_unique
    assert set(raw["raw_label"]) == {"-1", "1"}

    # Public raw layer: exact values from secom_labels.data (quotes stripped only by CSV framing), no unnamed signals.
    raw_pub = raw.copy()
    raw_pub["raw_timestamp"] = raw_pub["raw_timestamp"].str.strip('"')
    raw_pub.to_csv(PUBLIC_RAW, index=False)

    log = []

    def record(rule, column, affected, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(affected), "action": action})

    quoted = raw["raw_timestamp"].str.startswith('"') & raw["raw_timestamp"].str.endswith('"')
    record("C1", "raw_timestamp", quoted.sum(), "Double quotes stripped; DD/MM/YYYY HH:MM:SS parsed to ISO timestamp")

    ts = pd.to_datetime(raw_pub["raw_timestamp"], format="%d/%m/%Y %H:%M:%S")
    assert ts.notna().all()
    assert (ts.diff().dropna() >= pd.Timedelta(0)).all(), "Timestamps must be non-decreasing"
    assert str(ts.min()) == "2008-07-19 11:55:00" and str(ts.max()) == "2008-10-17 06:07:00"

    dup_mask = raw_pub["raw_timestamp"].duplicated(keep=False)
    record("C2", "source_row", len(raw), "1-based file order assigned as surrogate PK (65 rows share 32 repeated timestamps)")
    record("C3", "raw_label", len(raw), "Numeric code -1/1 mapped to outcome_label Lolos/Gagal")
    record("C4", "test_date, test_time, hour_of_day", len(raw), "Calendar date, time and hour extracted from ISO timestamp")
    record("C5", "secom.data (590 signals)", len(raw), "Unnamed sensor signals excluded per CONTRACT.md")

    df = pd.DataFrame({
        "source_row": raw["source_row"].astype(int),
        "test_timestamp": ts.dt.strftime("%Y-%m-%d %H:%M:%S"),
        "test_date": ts.dt.strftime("%Y-%m-%d"),
        "test_time": ts.dt.strftime("%H:%M:%S"),
        "hour_of_day": ts.dt.hour.astype(int),
        "raw_label": raw["raw_label"].astype(int),
        "outcome_label": raw["raw_label"].map({"-1": "Lolos", "1": "Gagal"}),
    })
    assert df["outcome_label"].isin(["Lolos", "Gagal"]).all()
    assert int((df["raw_label"] == 1).sum()) == 104
    assert int((df["raw_label"] == -1).sum()) == 1463
    assert int(dup_mask.sum()) == 65
    df.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({"non_null": df.notna().sum(), "null": df.isna().sum(), "distinct": df.nunique()})
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print("rows", len(df), "fails", int((df.raw_label == 1).sum()), "dup_ts_rows", int(dup_mask.sum()))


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
            conn.execute("DROP SCHEMA IF EXISTS p05 CASCADE")
        else:
            schema = schema.replace("p05", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            "test_outcome": "SELECT * FROM test_outcome ORDER BY outcome_id",
            "production_week": "SELECT * FROM production_week ORDER BY week_start",
            "production_date": "SELECT * FROM production_date ORDER BY test_date",
            "hour_shift": "SELECT * FROM hour_shift ORDER BY hour_of_day",
            "test_result": "SELECT * FROM test_result ORDER BY source_row",
            "fact_test_result": "SELECT * FROM fact_test_result ORDER BY source_row",
            "reporting_mart": "SELECT * FROM reporting_mart ORDER BY source_row",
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
    frame.to_csv(target, index=False)
    print(target.relative_to(root), len(frame))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true", help="verify raw SECOM archive and rebuild clean CSV")
    parser.add_argument("--persist", action="store_true", help="keep schema p05 in PostgreSQL")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(acquire())
    build(args.database, args.persist)
