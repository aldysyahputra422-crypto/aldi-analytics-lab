"""Rebuild Project 01 from FreshRetailNet-50K (City 3 eval scope): verify hash, profile, clean, load PostgreSQL, export."""
from pathlib import Path
import argparse
import hashlib
import json
import urllib.request
import uuid

import numpy as np
import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D01-01"]
REV = "c374e85975c82816c495acfa904cc55ab14a47d3"
BASE_URL = f"https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K/resolve/{REV}/data"
EXPECTED_SHA = {
    "train.parquet": "6706832db892bbae4969c19d87e07975d2543d2ba7d7d4756360654785de5a3d",
    "eval.parquet": "1b118840664280c6b88bffc84c80ee1f54c05d911e354b7599e5da10995e960e",
}
SCOPE_CITY = 3
PUBLIC_RAW = data / "forecast_raw_public.csv"
CLEAN = data / "forecast_clean.csv"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def acquire():
    raw_dir = data / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for fname, expected in EXPECTED_SHA.items():
        p = raw_dir / fname
        if not p.exists():
            urllib.request.urlretrieve(f"{BASE_URL}/{fname}", p)
        actual = sha256_file(p)
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {fname}: got {actual}, expected {expected}")
        paths[fname] = p
    return paths["train.parquet"], paths["eval.parquet"]


def fmt_vec(arr, is_int=False):
    if is_int:
        return ",".join(str(int(x)) for x in arr)
    return ",".join(f"{float(x):.4f}".rstrip("0").rstrip(".") if float(x) != 0 else "0" for x in arr)


def profile_and_clean(train_path: Path, eval_path: Path):
    tr = pd.read_parquet(train_path)
    ev = pd.read_parquet(eval_path)
    assert tr.shape == (4500000, 19) and ev.shape == (350000, 19)

    tr3 = tr[tr["city_id"] == SCOPE_CITY].copy()
    ev3 = ev[ev["city_id"] == SCOPE_CITY].copy()
    assert len(ev3) == 18536 and len(tr3) == 2648 * 90

    # Verify functional dependencies on City 3 scope
    assert ev3.groupby("store_id")["city_id"].nunique().max() == 1
    assert ev3.groupby("product_id")["third_category_id"].nunique().max() == 1
    assert ev3.groupby("third_category_id")["second_category_id"].nunique().max() == 1
    assert ev3.groupby("second_category_id")["first_category_id"].nunique().max() == 1
    assert ev3.groupby("first_category_id")["management_group_id"].nunique().max() == 1
    assert ev3.groupby(["store_id", "dt"])[["precpt", "avg_temperature", "avg_humidity", "avg_wind_level"]].nunique().max().max() == 1
    assert ev3.groupby("dt")["holiday_flag"].nunique().max() == 1
    assert not ev3.duplicated(subset=["store_id", "product_id", "dt"]).any()

    # Sort deterministically and assign obs_id 1..18536
    ev3 = ev3.sort_values(["dt", "store_id", "product_id"]).reset_index(drop=True)
    ev3.insert(0, "obs_id", np.arange(1, len(ev3) + 1, dtype=int))

    # Format 24-hour vectors as comma-separated strings for raw public CSV & PostgreSQL 1NF staging
    hours_sale_str = [fmt_vec(a, is_int=False) for a in ev3["hours_sale"]]
    hours_oos_str = [fmt_vec(a, is_int=True) for a in ev3["hours_stock_status"]]
    ev3["hours_sale"] = hours_sale_str
    ev3["hours_stock_status"] = hours_oos_str

    # Verify hourly sums against daily columns before export
    h_oos = np.array([[int(v) for v in s.split(",")] for s in hours_oos_str])
    h_sale = np.array([[float(v) for v in s.split(",")] for s in hours_sale_str])
    assert (h_oos[:, 6:22].sum(axis=1) == ev3["stock_hour6_22_cnt"].values).all()
    assert np.abs(h_sale.sum(axis=1) - ev3["sale_amount"].values).max() < 1e-6

    # Save public raw layer (City 3 eval rows, original column order without obs_id)
    raw_cols = ["city_id", "store_id", "management_group_id", "first_category_id", "second_category_id",
                "third_category_id", "product_id", "dt", "sale_amount", "hours_sale",
                "stock_hour6_22_cnt", "hours_stock_status", "discount", "holiday_flag",
                "activity_flag", "precpt", "avg_temperature", "avg_humidity", "avg_wind_level"]
    ev3[raw_cols].to_csv(PUBLIC_RAW, index=False)

    # Strictly out-of-sample baseline forecasts from train.parquet (2024-05-29..2024-06-25)
    tr3["dt_d"] = pd.to_datetime(tr3["dt"])
    ev3["dt_d"] = pd.to_datetime(ev3["dt"])
    last28 = tr3[tr3["dt_d"] >= pd.Timestamp("2024-05-29")][
        ["store_id", "product_id", "dt_d", "sale_amount", "stock_hour6_22_cnt"]
    ].copy()
    last28["dow"] = last28["dt_d"].dt.dayofweek
    ev3["dow"] = ev3["dt_d"].dt.dayofweek

    lag7 = last28[last28["dt_d"] >= pd.Timestamp("2024-06-19")].copy()
    lag7["eval_dt"] = lag7["dt_d"] + pd.to_timedelta(7, unit="D")
    lag7 = lag7.rename(columns={"sale_amount": "pred_lag7"})[["store_id", "product_id", "eval_dt", "pred_lag7"]]

    ma4 = last28.groupby(["store_id", "product_id", "dow"]).agg(
        pred_ma4=("sale_amount", "mean"),
        train4w_oos_days=("stock_hour6_22_cnt", lambda s: int((s > 0).sum())),
    ).reset_index()

    clean = ev3.merge(lag7, left_on=["store_id", "product_id", "dt_d"],
                      right_on=["store_id", "product_id", "eval_dt"], how="left")
    clean = clean.merge(ma4, on=["store_id", "product_id", "dow"], how="left")
    assert clean["pred_lag7"].notna().all() and clean["pred_ma4"].notna().all()
    clean["pred_lag7"] = clean["pred_lag7"].round(4)
    clean["pred_ma4"] = clean["pred_ma4"].round(6)
    clean["sale_amount"] = clean["sale_amount"].round(4)
    clean["discount"] = clean["discount"].round(4)

    clean_cols = [
        "obs_id", "city_id", "store_id", "management_group_id", "first_category_id",
        "second_category_id", "third_category_id", "product_id", "dt",
        "sale_amount", "stock_hour6_22_cnt", "discount", "holiday_flag", "activity_flag",
        "precpt", "avg_temperature", "avg_humidity", "avg_wind_level",
        "pred_lag7", "pred_ma4", "train4w_oos_days",
    ]
    clean[clean_cols].to_csv(CLEAN, index=False)

    # Profile scalar columns of clean dataset
    prof = pd.DataFrame({
        "non_null": clean[clean_cols].notna().sum(),
        "null": clean[clean_cols].isna().sum(),
        "distinct": clean[clean_cols].nunique(),
        "min": [clean[c].min() for c in clean_cols],
        "max": [clean[c].max() for c in clean_cols],
    })
    prof.to_csv(data / "profile.csv", index_label="field")

    # Cleaning log with real counts
    n_disc0 = int((clean["discount"] == 0).sum())
    n_act_no_disc = int(((clean["activity_flag"] == 1) & (clean["discount"] == 1.0)).sum())
    n_full_oos = int((clean["stock_hour6_22_cnt"] == 16).sum())
    n_zero_oos = int(((clean["sale_amount"] == 0) & (clean["stock_hour6_22_cnt"] > 0)).sum())
    log = [
        {"rule": "C1", "column": "city_id, dt", "rows_affected": len(clean),
         "action": "Locked row-level scope to City 3 eval window (2024-06-26..2024-07-02) from 350,000 eval rows"},
        {"rule": "C2", "column": "hours_sale, hours_stock_status", "rows_affected": len(clean),
         "action": "24-value arrays separated from daily table and expanded to 444,864 atomic 1NF rows"},
        {"rule": "C3", "column": "discount", "rows_affected": n_disc0,
         "action": "discount = 0.0 retained without imputation; flagged via discount_zero_flag = 1"},
        {"rule": "C4", "column": "activity_flag, discount", "rows_affected": n_act_no_disc,
         "action": "activity_flag = 1 with discount = 1.0 retained and documented as non-price promo"},
        {"rule": "C5", "column": "stock_hour6_22_cnt", "rows_affected": n_full_oos,
         "action": "Full daytime stockout (16/16 hours) flagged via full_day_oos_flag = 1; sales censored"},
        {"rule": "C6", "column": "sale_amount, stock_hour6_22_cnt", "rows_affected": n_zero_oos,
         "action": "Zero-sale rows on stockout days retained (not dropped); flagged via zero_sale_flag"},
        {"rule": "C7", "column": "pred_lag7, pred_ma4", "rows_affected": len(clean),
         "action": "Baselines joined strictly from train.parquet (2024-05-29..2024-06-25); zero eval leakage"},
    ]
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print(f"Cleaned City 3 eval: {len(clean)} rows, {clean['store_id'].nunique()} stores, {clean['product_id'].nunique()} products")


def queries():
    text = (root / "05-sql/analytical_queries.sql").read_text()
    for block in text.split("-- name: ")[1:]:
        name, _, body = block.partition("\n")
        yield name.strip(), body.strip().rstrip(";")


def build(database: str, persist: bool):
    def sql(name):
        return (root / "05-sql" / f"{name}.sql").read_text()

    clean_df = pd.read_csv(CLEAN)
    raw_df = pd.read_csv(PUBLIC_RAW, usecols=["store_id", "product_id", "dt", "hours_sale", "hours_stock_status"])
    stage_df = clean_df.merge(raw_df, on=["store_id", "product_id", "dt"], how="inner")
    assert len(stage_df) == len(clean_df) == 18536

    with psycopg.connect(dbname=database, host="/var/run/postgresql") as conn:
        schema = sql("schema")
        if not persist:
            schema = schema.replace("p01", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        buf = stage_df.to_csv(index=False).encode("utf-8")
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(buf)
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            t: f"SELECT * FROM {t} ORDER BY 1"
            for t in ["city", "store", "management_group", "first_category",
                      "second_category", "third_category", "product", "calendar_date", "daily_observation"]
        }
        exports["store_day_weather"] = "SELECT * FROM store_day_weather ORDER BY 1, 2"
        exports["reporting_mart"] = "SELECT * FROM reporting_mart ORDER BY dt, store_id, product_id"

        (analytics / "model").mkdir(parents=True, exist_ok=True)
        (analytics / "analysis").mkdir(parents=True, exist_ok=True)
        for table, query in exports.items():
            target = analytics / ("reporting_mart.csv" if table == "reporting_mart" else f"model/{table}.csv")
            dump(conn, query, target)
        for name, query in queries():
            dump(conn, query, analytics / "analysis" / f"{name}.csv")
        if not persist:
            conn.rollback()


def dump(conn, query, target: Path):
    cur = conn.execute(query)
    frame = pd.DataFrame(cur.fetchall(), columns=[f.name for f in cur.description])
    frame.to_csv(target, index=False)
    print(target.relative_to(root), len(frame))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="analytics_lab")
    parser.add_argument("--acquire", action="store_true", help="re-read raw parquet extracts and rebuild clean CSV")
    parser.add_argument("--persist", action="store_true", help="keep schema p01 in PostgreSQL")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists() or not PUBLIC_RAW.exists():
        profile_and_clean(*acquire())
    build(args.database, args.persist)
