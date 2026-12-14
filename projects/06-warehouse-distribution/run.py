"""Rebuild Project 06 from the Mendeley Picking v1 extract: verify hash, profile, clean, load PostgreSQL, export."""
from pathlib import Path
import argparse
import hashlib
import json
import uuid

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
ref_dir = data / "reference"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D06-01"]

CLEAN = data / "picks_clean.csv"
PUBLIC_RAW = data / "picks_raw_public.csv"
SCOPE_MONTHS = ("2023-09", "2023-10")
REQUIRED_RAW = ("Picking_Wave.csv", "Customer_Order.csv", "Product.csv", "Storage_Location.csv")


def expected_hashes():
    hashes = {}
    for part in meta["sha256"].split(";"):
        part = part.strip()
        if "=" in part:
            name, rest = part.split("=", 1)
            hashes[name.strip()] = rest.strip().split()[0]
    return hashes


def verify_raw():
    raw_dir = data / "raw"
    hashes = expected_hashes()
    missing = [f for f in REQUIRED_RAW if not (raw_dir / f).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing raw Mendeley files in {raw_dir}: {missing}. "
            "Download v1 from https://data.mendeley.com/datasets/pf2w725pw3/1 via browser session "
            "(Cloudflare blocks direct curl on public-files)."
        )
    for name in REQUIRED_RAW:
        digest = hashlib.sha256((raw_dir / name).read_bytes()).hexdigest()
        if digest != hashes[name]:
            raise ValueError(f"SHA-256 mismatch for {name}: got {digest}, expected {hashes[name]}")
    return raw_dir


def profile_and_clean(raw_dir):
    pw = pd.read_csv(raw_dir / "Picking_Wave.csv", sep=";", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    co = pd.read_csv(raw_dir / "Customer_Order.csv", sep=";", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    pr = pd.read_csv(raw_dir / "Product.csv", sep=";", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    sl = pd.read_csv(raw_dir / "Storage_Location.csv", sep=",", dtype=str, keep_default_na=False, encoding="utf-8-sig")

    assert pw.shape == (215192, 6)
    assert co.shape == (122370, 9)
    assert pr.shape == (208, 3) and pr["Reference"].is_unique
    assert sl.shape == (2292, 5) and sl["originalLocation"].str.strip().is_unique

    # Assign 1-based source row number as pick_id before scoping so every pick is traceable.
    pw["pick_id"] = range(1, len(pw) + 1)

    # Aggregate Customer_Order to wave grain (never raw item-level join; preserves totals and omits codCustomer).
    co["dt"] = pd.to_datetime(co["creationDate"], format="%d/%m/%Y %H:%M")
    co["wave_date"] = co["dt"].dt.strftime("%Y-%m-%d")
    co["wave_month"] = co["dt"].dt.strftime("%Y-%m")
    assert co.groupby("waveNumber")["wave_date"].nunique().max() == 1

    wave_ref = co.groupby("waveNumber", as_index=False).agg(
        wave_date=("wave_date", "min"),
        wave_month=("wave_month", "min"),
        order_count=("orderNumber", "nunique"),
        ordered_units=("quantity (units)", lambda s: int(s.astype(int).sum())),
    )
    wave_ref["wave_number"] = wave_ref["waveNumber"].astype(int)

    # Scope to September-October 2023 (latest 2-month window) to keep row-level grain within Sheets limits.
    pw["wave_number"] = pw["waveNumber"].astype(int)
    scoped_waves = set(wave_ref.loc[wave_ref["wave_month"].isin(SCOPE_MONTHS), "wave_number"])
    raw_scoped = pw[pw["wave_number"].isin(scoped_waves)].copy()
    assert len(raw_scoped) == 36465

    # Public raw layer: original anonymized columns & raw values for 01_RAW_DATA visual audit.
    raw_cols = ["waveNumber", "reference", "Size (US)", "quantityToPick (units)", "locations", "operator"]
    raw_scoped[raw_cols].to_csv(PUBLIC_RAW, index=False)

    # Cleaning rules with exact affected counts.
    log = []

    def record(rule, column, before, after, example_pick_id, affected, action):
        log.append({
            "rule": rule,
            "column": column,
            "before_sample": before,
            "after_sample": after,
            "example_pick_id": int(example_pick_id) if example_pick_id is not None else "",
            "rows_affected": int(affected),
            "action": action,
        })

    df = raw_scoped.merge(wave_ref[["wave_number", "wave_date"]], on="wave_number", how="left")
    assert df["wave_date"].notna().all()

    loc_ws_mask = df["locations"] != df["locations"].str.strip()
    ex_loc = df.loc[loc_ws_mask].iloc[0]
    df["location_code"] = df["locations"].str.strip()
    record("C1", "locations", repr(ex_loc["locations"]), ex_loc["locations"].strip(),
           ex_loc["pick_id"], loc_ws_mask.sum(), "Trimmed trailing spaces on location codes")

    df["aisle_code"] = df["location_code"].str.split("-").str[0]
    record("C2", "location_code -> aisle_code", ex_loc["locations"].strip(),
           ex_loc["locations"].strip().split("-")[0], ex_loc["pick_id"], len(df),
           "Extracted aisle prefix before first hyphen")

    df["size_us"] = df["Size (US)"].astype(float)
    df["size_nonstandard_flag"] = df["size_us"] > 20.0
    ex_size = df.loc[df["size_nonstandard_flag"]].iloc[0]
    record("C3", "Size (US)", ex_size["Size (US)"], f"{ex_size['size_us']:.1f} (flagged)",
           ex_size["pick_id"], df["size_nonstandard_flag"].sum(),
           "Flagged sizes >20 (possible Mondopoint/mm) without imputing or dropping")

    df["quantity_to_pick"] = df["quantityToPick (units)"].astype(int)
    assert (df["quantity_to_pick"] == 1).all()

    # Clean reference tables.
    ref_dir.mkdir(parents=True, exist_ok=True)
    pr_clean = pr.rename(columns={"Reference": "reference", "ABCCOD": "abc_code", "Sector": "sector"}).copy()
    sec_ws = (pr_clean["sector"] != pr_clean["sector"].str.strip()).sum()
    pr_clean["sector"] = pr_clean["sector"].str.strip()
    pr_clean = pr_clean[pr_clean["reference"].isin(set(df["reference"]))].sort_values("reference")
    pr_clean.to_csv(ref_dir / "product.csv", index=False)
    record("C4", "Product.Sector", "'PF      '", "PF", None, sec_ws,
           "Trimmed trailing spaces in Product.csv reference table")

    sl_clean = sl.copy()
    sl_clean["location_code"] = sl_clean["originalLocation"].str.strip()
    sl_clean["aisle_code"] = sl_clean["location_code"].str.split("-").str[0]
    sl_clean["coord_x"] = sl_clean["x"].astype(int)
    sl_clean["coord_y"] = sl_clean["y"].astype(int)
    sl_clean["coord_z"] = sl_clean["z"].astype(int)
    sl_active = sl_clean[sl_clean["location_code"].isin(set(df["location_code"]))][
        ["location_code", "aisle_code", "coord_x", "coord_y", "coord_z"]
    ].sort_values("location_code")
    sl_active.to_csv(ref_dir / "storage_location.csv", index=False)

    unmapped_mask = ~df["location_code"].isin(set(sl_active["location_code"]))
    ex_unm = df.loc[unmapped_mask].iloc[0]
    record("C5", "locations (unmapped)", ex_unm["location_code"], f"{ex_unm['location_code']} (Unmapped)",
           ex_unm["pick_id"], unmapped_mask.sum(),
           "Retained picks without coordinates in Storage_Location.csv and flagged is_mapped=FALSE")

    wave_active = wave_ref[wave_ref["wave_number"].isin(set(df["wave_number"]))][
        ["wave_number", "wave_date", "order_count", "ordered_units"]
    ].sort_values("wave_number")
    wave_active.to_csv(ref_dir / "wave_order_summary.csv", index=False)
    record("C6", "Customer_Order.creationDate", "19/10/2023 07:18", "2023-10-19",
           df.iloc[0]["pick_id"], len(df),
           "Aggregated Customer_Order to wave_number and mapped ISO wave_date (1 date per wave)")
    record("C7", "Picking_Wave scope", "215,192 rows (Jan-Oct 2023)", "36,465 rows (Sep-Oct 2023)",
           None, len(pw) - len(df),
           "Scoped to latest 2-month window (Sep-Oct 2023) to preserve row-level grain within Sheets limits")

    clean_cols = [
        "pick_id", "wave_number", "wave_date", "reference", "size_us",
        "size_nonstandard_flag", "quantity_to_pick", "location_code", "aisle_code", "operator_name",
    ]
    df["operator_name"] = df["operator"].str.strip()
    out = df[clean_cols].sort_values(["wave_date", "wave_number", "pick_id"])
    out.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({
        "non_null": out.notna().sum(),
        "null": out.isna().sum(),
        "distinct": out.nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print(f"cleaned rows={len(out)} waves={out['wave_number'].nunique()} unmapped={int(unmapped_mask.sum())}")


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
            conn.execute("DROP SCHEMA IF EXISTS p06 CASCADE")
        else:
            schema = schema.replace("p06", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        with conn.cursor().copy("COPY product_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((ref_dir / "product.csv").read_bytes())
        with conn.cursor().copy("COPY location_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((ref_dir / "storage_location.csv").read_bytes())
        with conn.cursor().copy("COPY wave_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((ref_dir / "wave_order_summary.csv").read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            t: f"SELECT * FROM {t} ORDER BY 1"
            for t in ["abc_class", "product", "aisle", "storage_location", "operator", "wave", "pick_event"]
        }
        exports["wave_operator"] = "SELECT * FROM wave_operator ORDER BY 1, 2"
        exports["dim_wave"] = "SELECT * FROM dim_wave ORDER BY 1"
        exports["reporting_mart"] = "SELECT * FROM reporting_mart ORDER BY wave_date, wave_number, pick_id"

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
    parser.add_argument("--acquire", action="store_true", help="verify raw Mendeley files and rebuild clean CSVs")
    parser.add_argument("--persist", action="store_true")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(verify_raw())
    build(args.database, args.persist)
