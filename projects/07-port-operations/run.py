"""Rebuild Project 07 from the published UNCTADstat extracts: acquire, verify hash, profile, clean, load PostgreSQL, export."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import urllib.request
import uuid

import pandas as pd
import psycopg
import py7zr

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D07-01"]

CLEAN = data / "port_calls_clean.csv"
PUBLIC_RAW = data / "port_calls_raw_public.csv"

ARCHIVES = {
    "US_PortCalls_S.7z": (
        "https://unctadstat-api.unctad.org/bulkdownload/US.PortCalls_S/US_PortCalls_S",
        "9787f6f18b29f0ce92b1c7cfd71a4e1cea52efa4a2c108d7cc73793c0861d612",
        "US_PortCalls_S.csv",
    ),
    "US_PortCallsArrivals_S.7z": (
        "https://unctadstat-api.unctad.org/bulkdownload/US.PortCallsArrivals_S/US_PortCallsArrivals_S",
        "8c54f54f522f1867c439973adb2ff6d56f67436237d26ebff83ca7569de79a67",
        "US_PortCallsArrivals_S.csv",
    ),
}

RAW_PUBLIC_COLS = [
    "Period",
    "Period Label",
    "Economy",
    "Economy Label",
    "CommercialMarket",
    "CommercialMarket Label",
    "Number of port calls",
    "Number of port calls Missing value",
    "Median time in port (days)",
    "Median time in port (days) Missing value",
    "Average age of vessels (years)",
    "Average size (GT) of vessels",
    "Average cargo carrying capacity (dwt) per vessel",
    "Average container carrying capacity (TEU) per container ship",
    "Maximum size (GT) of vessels",
    "Maximum cargo carrying capacity (dwt) of vessels",
    "Maximum container carrying capacity (TEU) of container ships",
]


def acquire():
    raw_dir = data / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for archive_name, (url, expected_sha, csv_name) in ARCHIVES.items():
        archive_path = raw_dir / archive_name
        if not archive_path.exists():
            with urllib.request.urlopen(url, timeout=90) as response:
                archive_path.write_bytes(response.read())
        actual_sha = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            raise ValueError(f"SHA-256 mismatch for {archive_name}: expected {expected_sha}, got {actual_sha}")
        csv_path = raw_dir / csv_name
        if not csv_path.exists():
            try:
                with py7zr.SevenZipFile(archive_path, mode="r") as z:
                    z.extractall(path=raw_dir)
            except Exception:
                subprocess.run(["7z", "x", "-y", str(archive_path), f"-o{raw_dir}"], check=True, stdout=subprocess.DEVNULL)
        paths[csv_name] = csv_path
    return paths


def profile_and_clean(paths):
    perf = pd.read_csv(paths["US_PortCalls_S.csv"], dtype=str, keep_default_na=False)
    arr = pd.read_csv(paths["US_PortCallsArrivals_S.csv"], dtype=str, keep_default_na=False)

    keys = ["Period", "Economy", "CommercialMarket"]
    assert perf.shape == (2388, 30) and not perf.duplicated(keys).any()
    assert arr.shape == (9300, 9) and not arr.duplicated(keys).any()

    # Validate 1-to-1 join on (Period, Economy, CommercialMarket): every US_PortCalls_S row matches exactly one row in Arrivals.
    merged = perf.merge(
        arr[keys + ["Number of port calls", "Number of port calls Footnote", "Number of port calls Missing value"]],
        on=keys,
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    assert (merged["_merge"] == "both").all(), "Unmatched rows in 1-to-1 join"
    merged = merged.drop(columns="_merge")

    # Save public raw layer (CC BY 3.0 IGO permits redistribution with attribution; all Footnote columns are 100% empty).
    footnote_cols = [c for c in merged.columns if c.endswith("Footnote")]
    assert all((merged[c] == "").all() for c in footnote_cols)
    merged[RAW_PUBLIC_COLS].to_csv(PUBLIC_RAW, index=False)

    log = []

    def record(rule, column, affected, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(affected), "action": action})

    record("C1", "US_PortCalls_S + US_PortCallsArrivals_S", len(merged),
           "1-to-1 inner join on (Period, Economy, CommercialMarket); 0 unmatched; 6,912 arrivals-only rows outside performance scope")
    record("C2", "9 Footnote columns", len(merged),
           "Dropped 9 Footnote columns that are 100% empty across all 2,388 rows")

    # Standardize Period Label ('S1   2018' -> '2018-S1') and parse atomic year_num, semester_num, period_start.
    triple_space_period = merged["Period Label"].str.contains(r"\s{2,}", regex=True)
    year_num = merged["Period"].str.slice(0, 4).astype(int)
    semester_num = merged["Period"].str.slice(6, 7).astype(int)
    period_label = year_num.astype(str) + "-S" + semester_num.astype(str)
    period_start = year_num.astype(str) + "-" + semester_num.map({1: "01-01", 2: "07-01"})
    record("C3", "Period Label", triple_space_period.sum(),
           "Normalized irregular triple spaces ('S1   2018' -> '2018-S1') and split composite Period into year_num, semester_num, period_start")

    # Standardize CommercialMarket Label ('Roll-on/ roll-off ships' -> 'Roll-on/roll-off ships').
    roro_mask = merged["CommercialMarket Label"] == "Roll-on/ roll-off ships"
    market_name = merged["CommercialMarket Label"].replace({"Roll-on/ roll-off ships": "Roll-on/roll-off ships"})
    record("C4", "CommercialMarket Label", roro_mask.sum(),
           "Removed stray space after slash ('Roll-on/ roll-off ships' -> 'Roll-on/roll-off ships')")

    # Convert empty numeric strings to NULL without imputation; preserve UNCTADstat missing-value reasons.
    calls_missing = merged["Number of port calls"] == ""
    days_missing = merged["Median time in port (days)"] == ""
    record("C5", "Number of port calls", calls_missing.sum(),
           "Empty string converted to NULL; not imputed (72 Singapore 2018S01-2021S02 'Not publishable')")
    record("C6", "Median time in port (days)", days_missing.sum(),
           "Empty string converted to NULL; not imputed (540 'Not available or not separately reported' + 56 'Not publishable')")

    # Check edge whitespace on all text identifiers.
    for c in ["Period", "Economy", "Economy Label", "CommercialMarket"]:
        assert (merged[c].str.strip() == merged[c]).all(), c
    record("C7", "ID and label text columns", 0, "Checked for leading/trailing whitespace; none found")

    def to_num_str(series, is_int=False):
        s = series.replace({"": None})
        if is_int:
            return s.map(lambda v: None if v is None else str(int(round(float(v)))))
        return s

    clean = pd.DataFrame({
        "period_code": merged["Period"],
        "period_label": period_label,
        "year_num": year_num,
        "semester_num": semester_num,
        "period_start": period_start,
        "economy_code": merged["Economy"],
        "economy_name": merged["Economy Label"],
        "market_code": merged["CommercialMarket"],
        "market_name": market_name,
        "calls": to_num_str(merged["Number of port calls"], is_int=True),
        "calls_missing_status": merged["Number of port calls Missing value"].replace({"": None}),
        "median_days": to_num_str(merged["Median time in port (days)"]),
        "median_days_missing_status": merged["Median time in port (days) Missing value"].replace({"": None}),
        "avg_age_years": to_num_str(merged["Average age of vessels (years)"]),
        "avg_size_gt": to_num_str(merged["Average size (GT) of vessels"], is_int=True),
        "avg_capacity_dwt": to_num_str(merged["Average cargo carrying capacity (dwt) per vessel"], is_int=True),
        "avg_capacity_teu": to_num_str(merged["Average container carrying capacity (TEU) per container ship"], is_int=True),
        "max_size_gt": to_num_str(merged["Maximum size (GT) of vessels"], is_int=True),
        "max_capacity_dwt": to_num_str(merged["Maximum cargo carrying capacity (dwt) of vessels"], is_int=True),
        "max_capacity_teu": to_num_str(merged["Maximum container carrying capacity (TEU) of container ships"], is_int=True),
    })

    # Verify reference coverage and functional dependencies before export.
    econ_ref = set(pd.read_csv(data / "reference/economy_region.csv", dtype=str).economy_code)
    mkt_ref = set(pd.read_csv(data / "reference/market_segment.csv", dtype=str).market_code)
    assert set(clean.economy_code) == econ_ref
    assert set(clean.market_code) == mkt_ref
    assert clean.groupby("economy_code").economy_name.nunique().max() == 1
    assert clean.groupby("market_code").market_name.nunique().max() == 1
    assert clean.groupby("period_code").period_label.nunique().max() == 1

    clean = clean.sort_values(["period_code", "economy_code", "market_code"]).reset_index(drop=True)
    clean.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({
        "non_null": clean.notna().sum(),
        "null": clean.isna().sum(),
        "distinct": clean.nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print("rows", len(clean), "economies", clean.economy_code.nunique(), "semesters", clean.period_code.nunique())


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
            schema = schema.replace("p07", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        with conn.cursor().copy("COPY economy_region_ref FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "reference/economy_region.csv").read_bytes())
        with conn.cursor().copy("COPY market_segment_ref FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "reference/market_segment.csv").read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            "region": "SELECT * FROM region ORDER BY region_code",
            "economy": "SELECT * FROM economy ORDER BY economy_code",
            "cargo_segment": "SELECT * FROM cargo_segment ORDER BY segment_code",
            "commercial_market": "SELECT * FROM commercial_market ORDER BY market_code",
            "period": "SELECT * FROM period ORDER BY period_code",
            "missing_status": "SELECT * FROM missing_status ORDER BY missing_status_id",
            "port_call_observation": "SELECT * FROM port_call_observation ORDER BY period_code, economy_code, market_code",
            "reporting_mart": "SELECT * FROM reporting_mart ORDER BY period_code, economy_code, market_code",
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
        for c in ["calls", "calls_missing_id", "median_days_missing_id", "avg_size_gt", "avg_capacity_dwt",
                  "avg_capacity_teu", "max_size_gt", "max_capacity_dwt", "max_capacity_teu"]:
            if c in frame.columns:
                frame[c] = pd.to_numeric(frame[c], errors="coerce").astype("Int64")
    frame.to_csv(target, index=False)
    print(target.relative_to(root), len(frame))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true", help="re-verify raw archives and rebuild clean CSV")
    parser.add_argument("--persist", action="store_true", help="keep schema p07 in PostgreSQL")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(acquire())
    build(args.database, args.persist)
