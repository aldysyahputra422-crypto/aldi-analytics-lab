"""Rebuild Project 03 (SIMULATION) from deterministic generator: generate, verify hash, profile, clean, load PostgreSQL, export."""
from datetime import date, timedelta
from pathlib import Path
import argparse
import hashlib
import json
import random
import uuid

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
RAW = data / "trade_promo_raw.csv"
CLEAN = data / "trade_promo_clean.csv"
META = data / "simulation_meta.json"

SEED = 202603
START_DATE = date(2026, 1, 5)  # Monday
N_DAYS = 84  # 12 full weeks (2026-01-05 .. 2026-03-29)

# 20 SKUs across 4 categories and 8 brands.
# list_price in Rp10,000..Rp90,000; cost in 55%..85% of list_price.
SKU_CATALOG = [
    # (sku_code, sku_name, brand_name, category_name, list_price, cost_ratio, base_units)
    ("SKU-01", "SegerTea Melati 500ml", "SegerTea", "Minuman", 12000, 0.58, 52),
    ("SKU-02", "SegerTea Lemon 1L", "SegerTea", "Minuman", 18000, 0.83, 44),
    ("SKU-03", "SegerTea Oolong 500ml", "SegerTea", "Minuman", 15000, 0.72, 40),
    ("SKU-04", "KopiNusa Latte 250ml", "KopiNusa", "Minuman", 22000, 0.62, 38),
    ("SKU-05", "KopiNusa Black 250ml", "KopiNusa", "Minuman", 20000, 0.75, 35),
    ("SKU-06", "KriukJaya Kentang 120g", "KriukJaya", "Makanan Ringan", 24000, 0.60, 46),
    ("SKU-07", "KriukJaya Singkong 150g", "KriukJaya", "Makanan Ringan", 16000, 0.84, 50),
    ("SKU-08", "KriukJaya Jagung 120g", "KriukJaya", "Makanan Ringan", 19000, 0.74, 42),
    ("SKU-09", "BiskuitSari Cokelat 200g", "BiskuitSari", "Makanan Ringan", 28000, 0.65, 36),
    ("SKU-10", "BiskuitSari Keju 200g", "BiskuitSari", "Makanan Ringan", 30000, 0.76, 33),
    ("SKU-11", "KilauClean Deterjen 800g", "KilauClean", "Perawatan Rumah", 42000, 0.73, 30),
    ("SKU-12", "KilauClean Cuci Piring 750ml", "KilauClean", "Perawatan Rumah", 25000, 0.82, 45),
    ("SKU-13", "KilauClean Lantai 900ml", "KilauClean", "Perawatan Rumah", 36000, 0.64, 28),
    ("SKU-14", "WangiFresh Pewangi 800ml", "WangiFresh", "Perawatan Rumah", 32000, 0.85, 34),
    ("SKU-15", "WangiFresh Semprot 250ml", "WangiFresh", "Perawatan Rumah", 48000, 0.56, 22),
    ("SKU-16", "HalusCare Sampo 340ml", "HalusCare", "Perawatan Diri", 58000, 0.59, 25),
    ("SKU-17", "HalusCare Kondisioner 340ml", "HalusCare", "Perawatan Diri", 64000, 0.71, 21),
    ("SKU-18", "HalusCare Serum 50ml", "HalusCare", "Perawatan Diri", 88000, 0.55, 18),
    ("SKU-19", "SegarBody Sabun Cair 450ml", "SegarBody", "Perawatan Diri", 45000, 0.81, 32),
    ("SKU-20", "SegarBody Losion 250ml", "SegarBody", "Perawatan Diri", 52000, 0.77, 24),
]

# 6 promo campaigns across 12 weeks; each campaign covers 7 days and 12 SKUs.
CAMPAIGNS = [
    # (promo_id, promo_name, mechanic_name, discount_rate, start_offset, end_offset, sku_indices)
    ("PRM-01", "Promo Gajian Jan TPR 10%", "TPR 10%", 0.10, 14, 20, [0, 1, 2, 4, 5, 6, 8, 10, 11, 14, 15, 18]),
    ("PRM-02", "Cuci Gudang Jan Deep 20%", "Deep Cut 20%", 0.20, 21, 27, [1, 2, 3, 6, 7, 9, 11, 12, 13, 16, 18, 19]),
    ("PRM-03", "Promo Imlek Feb TPR 10%", "TPR 10%", 0.10, 35, 41, [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19]),
    ("PRM-04", "Flash Promo Feb Deep 20%", "Deep Cut 20%", 0.20, 49, 55, [0, 1, 4, 6, 7, 10, 11, 13, 15, 16, 18, 19]),
    ("PRM-05", "Promo Awal Maret TPR 10%", "TPR 10%", 0.10, 63, 69, [0, 1, 3, 4, 5, 8, 9, 12, 13, 14, 16, 17]),
    ("PRM-06", "Tutup Kuartal Deep 20%", "Deep Cut 20%", 0.20, 77, 83, [1, 2, 5, 6, 8, 9, 11, 13, 14, 17, 18, 19]),
]

WEEKDAY_MULT = {1: 0.90, 2: 0.92, 3: 0.96, 4: 1.00, 5: 1.12, 6: 1.24, 7: 1.18}
TAG_OPTIONS = ["Endcap", "Flyer", "POSM", "Endcap, Flyer", "Flyer, POSM", "Endcap, POSM", "None"]


def generate_raw():
    """Generate deterministic simulated ERP/POS trade promotion export (seed 202603)."""
    data.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    # Map (sku_idx, day_offset) -> campaign tuple
    promo_map = {}
    for camp in CAMPAIGNS:
        _, _, _, _, d0, d1, idxs = camp
        for d in range(d0, d1 + 1):
            for idx in idxs:
                assert (idx, d) not in promo_map, "Overlapping promo on same SKU-day"
                promo_map[(idx, d)] = camp

    rows = []
    sale_id = 1
    for d_off in range(N_DAYS):
        day = START_DATE + timedelta(days=d_off)
        wday = day.isoweekday()
        for idx, (sku_code, sku_name, brand, category, list_price, cost_ratio, base_u) in enumerate(SKU_CATALOG):
            cost = int(round((list_price * cost_ratio) / 100.0) * 100)
            assert int(list_price * 0.55) <= cost <= int(list_price * 0.85) + 100
            camp = promo_map.get((idx, d_off))
            if camp is None:
                promo_id = "None"
                promo_name = "None"
                mechanic = "Regular (0%)"
                disc = 0.00
                promo_start = "None"
                promo_end = "None"
                promo_tags = "None"
                lift = 1.0
            else:
                promo_id, promo_name, mechanic, disc, d0, d1, _ = camp
                promo_start = (START_DATE + timedelta(days=d0)).isoformat()
                promo_end = (START_DATE + timedelta(days=d1)).isoformat()
                promo_tags = rng.choices(TAG_OPTIONS, weights=[18, 20, 12, 22, 12, 8, 8], k=1)[0]
                if disc == 0.10:
                    lift = rng.uniform(1.22, 1.52)
                else:
                    lift = rng.uniform(1.48, 2.08)

            # Zero-volume edge cases (~1.8% of rows, deterministic)
            if rng.random() < 0.018:
                units = 0
            else:
                expected = base_u * WEEKDAY_MULT[wday] * lift
                noise = rng.gauss(1.0, 0.11)
                units = max(1, min(150, int(round(expected * noise))))

            # Simulated raw ERP export quirks (explicitly logged in 03_CLEANING_LOG):
            # C2a: non-standard percentage string on ~8% of promo rows
            if disc > 0 and rng.random() < 0.08:
                raw_discount = f"{int(round(disc * 100))}%"
            else:
                raw_discount = f"{disc:.2f}"

            # C2b: lowercase + edge whitespace on ~1% of sku codes
            raw_sku = f" {sku_code.lower()} " if rng.random() < 0.01 else sku_code

            # C3: ISO UTC timestamp in raw export
            raw_day = f"{day.isoformat()}T00:00:00Z"

            rows.append({
                "Sale ID": str(sale_id),
                "Day": raw_day,
                "SKU": raw_sku,
                "SKU Name": sku_name,
                "Brand": brand,
                "Category": category,
                "Promo ID": promo_id,
                "Promo Name": promo_name,
                "Mechanic": mechanic,
                "Promo Start": promo_start,
                "Promo End": promo_end,
                "Promo Tags": promo_tags,
                "List Price": str(list_price),
                "Cost": str(cost),
                "Discount": raw_discount,
                "Units": str(units),
            })
            sale_id += 1

    raw_df = pd.DataFrame(rows)
    raw_df.to_csv(RAW, index=False)
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    meta = {
        "data_class": "SIMULASI",
        "seed": SEED,
        "skus": len(SKU_CATALOG),
        "days": N_DAYS,
        "rows": len(raw_df),
        "start_date": START_DATE.isoformat(),
        "end_date": (START_DATE + timedelta(days=N_DAYS - 1)).isoformat(),
        "raw_file": RAW.name,
        "raw_bytes": RAW.stat().st_size,
        "raw_sha256": digest,
        "generator": "projects/03-trade-promotion/run.py",
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    return RAW, digest


def verify_and_clean(path):
    meta = json.loads(META.read_text())
    actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual_hash != meta["raw_sha256"]:
        raise ValueError(f"Raw SHA-256 mismatch: {actual_hash} != {meta['raw_sha256']}")

    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    assert raw.shape == (1680, 16)
    assert raw["Sale ID"].is_unique
    assert not raw.duplicated().any()

    rename = {
        "Sale ID": "sale_id",
        "Day": "sale_date",
        "SKU": "sku_code",
        "SKU Name": "sku_name",
        "Brand": "brand_name",
        "Category": "category_name",
        "Promo ID": "promo_id",
        "Promo Name": "promo_name",
        "Mechanic": "mechanic_name",
        "Promo Start": "promo_start",
        "Promo End": "promo_end",
        "Promo Tags": "promo_tags",
        "List Price": "list_price",
        "Cost": "cost",
        "Discount": "discount_rate",
        "Units": "units",
    }
    df = raw.rename(columns=rename).copy()
    log = []

    def record(rule, column, affected, action, example_id=None, before="", after=""):
        log.append({
            "rule": rule,
            "column": column,
            "before": before,
            "after": after,
            "example_sale_id": example_id,
            "rows_affected": int(affected),
            "action": action,
        })

    # C1: literal 'None' -> NULL
    for col in ["promo_id", "promo_name", "promo_start", "promo_end", "promo_tags"]:
        mask = df[col] == "None"
        ex = int(df.loc[mask, "sale_id"].iloc[0]) if mask.any() else None
        df.loc[mask, col] = None
        record("C1", col, mask.sum(), "Literal 'None' converted to NULL; not imputed", ex, "None", "NULL")

    # C2a: percentage string discount -> decimal proportion
    pct_mask = df["discount_rate"].str.endswith("%")
    ex_pct = int(df.loc[pct_mask, "sale_id"].iloc[0]) if pct_mask.any() else None
    ex_pct_val = df.loc[pct_mask, "discount_rate"].iloc[0] if pct_mask.any() else ""
    df.loc[pct_mask, "discount_rate"] = df.loc[pct_mask, "discount_rate"].apply(
        lambda v: f"{int(v.rstrip('%')) / 100:.2f}"
    )
    record("C2", "discount_rate", pct_mask.sum(),
           "Percentage text ('10%'/'20%') standardized to decimal proportion",
           ex_pct, ex_pct_val, f"{int(ex_pct_val.rstrip('%')) / 100:.2f}" if ex_pct_val else "")

    # C2b: SKU edge whitespace + lowercase -> uppercase trimmed
    sku_mask = df["sku_code"] != df["sku_code"].str.strip().str.upper()
    ex_sku = int(df.loc[sku_mask, "sale_id"].iloc[0]) if sku_mask.any() else None
    ex_sku_val = df.loc[sku_mask, "sku_code"].iloc[0] if sku_mask.any() else ""
    df["sku_code"] = df["sku_code"].str.strip().str.upper()
    record("C2", "sku_code", sku_mask.sum(),
           "Trimmed whitespace and uppercased SKU code",
           ex_sku, ex_sku_val, ex_sku_val.strip().upper())

    # C3: ISO UTC timestamp -> calendar date
    ts_mask = df["sale_date"].str.contains("T")
    ex_ts_val = df.loc[ts_mask, "sale_date"].iloc[0]
    df["sale_date"] = pd.to_datetime(df["sale_date"], utc=True).dt.strftime("%Y-%m-%d")
    record("C3", "sale_date", ts_mask.sum(),
           "ISO timestamp (UTC) reduced to calendar date",
           int(df["sale_id"].iloc[0]), ex_ts_val, ex_ts_val[:10])

    # C4: edge whitespace check on remaining text columns
    ws_fixed = 0
    for col in df.columns:
        if df[col].dtype == object:
            stripped = df[col].str.strip()
            changed = (stripped != df[col]) & df[col].notna()
            assert not changed.any(), f"Unexpected edge whitespace in {col}"
    record("C4", "all text", ws_fixed, "Checked remaining text columns for edge whitespace; none found")

    # Domain & FD assertions
    assert df["sale_id"].astype(int).is_unique
    assert not df.duplicated(subset=["sku_code", "sale_date"]).any()
    assert df["sku_code"].nunique() == 20
    assert df["sale_date"].nunique() == 84
    assert df.groupby("sku_code")["list_price"].nunique().max() == 1
    assert df.groupby("sku_code")["cost"].nunique().max() == 1
    assert df.groupby("sku_code")["brand_name"].nunique().max() == 1
    assert df.groupby("brand_name")["category_name"].nunique().max() == 1
    assert df.dropna(subset=["promo_id"]).groupby("promo_id")["discount_rate"].nunique().max() == 1
    assert df.dropna(subset=["promo_id"]).groupby("promo_id")["mechanic_name"].nunique().max() == 1
    assert set(df["discount_rate"]) == {"0.00", "0.10", "0.20"}

    units_num = df["units"].astype(int)
    price_num = df["list_price"].astype(int)
    cost_num = df["cost"].astype(int)
    disc_num = df["discount_rate"].astype(float)
    assert (units_num >= 0).all() and (units_num <= 150).all()
    assert (units_num == 0).any(), "Contract requires zero-volume test cases"
    assert (price_num * (1 - disc_num) < cost_num).any(), "Contract requires negative-margin test cases"

    # Verify every (sku_code, iso_weekday) has non-promo matched baseline days
    df["_wday"] = pd.to_datetime(df["sale_date"]).dt.isocalendar().day
    non_promo_counts = df[df["promo_id"].isna()].groupby(["sku_code", "_wday"]).size()
    assert len(non_promo_counts) == 20 * 7 and (non_promo_counts >= 4).all()
    df = df.drop(columns="_wday")

    df = df.sort_values(["sale_date", "sku_code"]).reset_index(drop=True)
    df.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({
        "non_null": df.notna().sum(),
        "null": df.isna().sum(),
        "distinct": df.nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    log_df = pd.DataFrame(log)
    log_df["example_sale_id"] = log_df["example_sale_id"].astype("Int64")
    log_df.to_csv(data / "cleaning_log.csv", index=False)
    print("SIMULASI rows:", len(df), "zero_vol:", int((units_num == 0).sum()),
          "neg_margin_rows:", int((price_num * (1 - disc_num) < cost_num).sum()),
          "sha256:", actual_hash[:12])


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
            schema = schema.replace("p03", "check_" + uuid.uuid4().hex)
        else:
            conn.execute("DROP SCHEMA IF EXISTS p03 CASCADE;")
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))
        exports = {t: f"SELECT * FROM {t} ORDER BY 1" for t in [
            "category", "brand", "sku", "promo_mechanic", "promo_campaign", "tag", "daily_sale"]}
        exports["sale_tag"] = "SELECT * FROM sale_tag ORDER BY 1, 2"
        exports["reporting_mart"] = "SELECT * FROM reporting_mart ORDER BY sale_date, sku_code"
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
    parser.add_argument("--generate", action="store_true", help="regenerate simulated raw extract and clean CSV")
    parser.add_argument("--persist", action="store_true", help="persist schema p03 in PostgreSQL")
    args = parser.parse_args()
    if args.generate or not RAW.exists() or not META.exists():
        generate_raw()
    verify_and_clean(RAW)
    build(args.database, args.persist)
