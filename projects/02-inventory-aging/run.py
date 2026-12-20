"""Rebuild Project 02 (SIMULASI): generate deterministic FEFO lot ledger, verify hash,
profile, clean, load PostgreSQL 14 (schema p02), validate, and export."""
from datetime import date, timedelta
from pathlib import Path
import argparse
import hashlib
import random
import uuid

import pandas as pd
import psycopg

SEED = 202602
LATEST_AS_OF = date(2026, 6, 30)
SNAPSHOT_COUNT = 12
SNAPSHOT_DATES = [LATEST_AS_OF - timedelta(days=7 * (SNAPSHOT_COUNT - 1 - i)) for i in range(SNAPSHOT_COUNT)]

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
RAW_SIM = data / "inventory_raw_sim.csv"
CLEAN_SIM = data / "inventory_clean_sim.csv"
HASH_FILE = data / "raw_sha256.txt"

# 40 simulated FMCG-style SKUs (10 per category) across 3 storage zones.
SKU_CATALOG = [
    # Produk Susu & Olahan (10 SKUs, Zona Chiller, shorter shelf life 60-120 days)
    ("SKU-001", "Susu UHT Full Cream 1L (Sim)",       "Produk Susu & Olahan", "Zona Chiller",  "karton"),
    ("SKU-002", "Susu UHT Cokelat 1L (Sim)",          "Produk Susu & Olahan", "Zona Chiller",  "karton"),
    ("SKU-003", "Yogurt Minum Stroberi 250ml (Sim)",  "Produk Susu & Olahan", "Zona Chiller",  "dus"),
    ("SKU-004", "Yogurt Plain Cup 500g (Sim)",        "Produk Susu & Olahan", "Zona Chiller",  "dus"),
    ("SKU-005", "Keju Cheddar Blok 165g (Sim)",       "Produk Susu & Olahan", "Zona Chiller",  "pak"),
    ("SKU-006", "Mentega Tawar 200g (Sim)",           "Produk Susu & Olahan", "Zona Chiller",  "pak"),
    ("SKU-007", "Krim Masak Cair 500ml (Sim)",        "Produk Susu & Olahan", "Zona Chiller",  "karton"),
    ("SKU-008", "Susu Pasteurisasi 950ml (Sim)",      "Produk Susu & Olahan", "Zona Chiller",  "karton"),
    ("SKU-009", "Susu Almond Tanpa Gula 1L (Sim)",    "Produk Susu & Olahan", "Zona Chiller",  "karton"),
    ("SKU-010", "Minuman Probiotik 5x65ml (Sim)",     "Produk Susu & Olahan", "Zona Chiller",  "pak"),
    # Minuman Siap Saji (10 SKUs, 3 Chiller + 7 Zona Kering A, shelf life 90-210 days)
    ("SKU-011", "Jus Jeruk Dingin 1L (Sim)",          "Minuman Siap Saji",    "Zona Chiller",  "karton"),
    ("SKU-012", "Kopi Susu Botol 250ml (Sim)",        "Minuman Siap Saji",    "Zona Chiller",  "dus"),
    ("SKU-013", "Teh Hijau Dingin 500ml (Sim)",       "Minuman Siap Saji",    "Zona Chiller",  "dus"),
    ("SKU-014", "Teh Melati Botol 350ml (Sim)",       "Minuman Siap Saji",    "Zona Kering A", "dus"),
    ("SKU-015", "Air Mineral Botol 600ml (Sim)",      "Minuman Siap Saji",    "Zona Kering A", "dus"),
    ("SKU-016", "Minuman Isotonik 500ml (Sim)",       "Minuman Siap Saji",    "Zona Kering A", "dus"),
    ("SKU-017", "Teh Lemon Kotak 250ml (Sim)",        "Minuman Siap Saji",    "Zona Kering A", "karton"),
    ("SKU-018", "Sari Kacang Hijau 250ml (Sim)",      "Minuman Siap Saji",    "Zona Kering A", "karton"),
    ("SKU-019", "Kopi Hitam Kaleng 240ml (Sim)",      "Minuman Siap Saji",    "Zona Kering A", "dus"),
    ("SKU-020", "Air Kelapa Kemasan 330ml (Sim)",     "Minuman Siap Saji",    "Zona Kering A", "karton"),
    # Makanan Ringan (10 SKUs, Zona Kering A & B, shelf life 150-300 days)
    ("SKU-021", "Keripik Kentang Asin 120g (Sim)",    "Makanan Ringan",       "Zona Kering A", "dus"),
    ("SKU-022", "Keripik Singkong Balado 150g (Sim)", "Makanan Ringan",       "Zona Kering A", "dus"),
    ("SKU-023", "Biskuit Gandum 250g (Sim)",          "Makanan Ringan",       "Zona Kering A", "pak"),
    ("SKU-024", "Wafer Cokelat 140g (Sim)",           "Makanan Ringan",       "Zona Kering A", "pak"),
    ("SKU-025", "Kacang Panggang 180g (Sim)",         "Makanan Ringan",       "Zona Kering A", "pak"),
    ("SKU-026", "Krekers Keju 200g (Sim)",            "Makanan Ringan",       "Zona Kering B", "pak"),
    ("SKU-027", "Granola Bar Madu 6x30g (Sim)",       "Makanan Ringan",       "Zona Kering B", "pak"),
    ("SKU-028", "Biskuit Kelapa 300g (Sim)",          "Makanan Ringan",       "Zona Kering B", "dus"),
    ("SKU-029", "Keripik Pisang Manis 160g (Sim)",    "Makanan Ringan",       "Zona Kering B", "dus"),
    ("SKU-030", "Cokelat Batang Susu 90g (Sim)",      "Makanan Ringan",       "Zona Kering B", "pak"),
    # Bumbu & Saus (10 SKUs, Zona Kering B, shelf life 210-365 days)
    ("SKU-031", "Kecap Manis Botol 520ml (Sim)",      "Bumbu & Saus",         "Zona Kering B", "dus"),
    ("SKU-032", "Saus Sambal Ekstra 335ml (Sim)",     "Bumbu & Saus",         "Zona Kering B", "dus"),
    ("SKU-033", "Saus Tomat Botol 335ml (Sim)",       "Bumbu & Saus",         "Zona Kering B", "dus"),
    ("SKU-034", "Saus Tiram 270ml (Sim)",             "Bumbu & Saus",         "Zona Kering B", "dus"),
    ("SKU-035", "Minyak Wijen 150ml (Sim)",           "Bumbu & Saus",         "Zona Kering B", "pak"),
    ("SKU-036", "Kaldu Ayam Bubuk 250g (Sim)",        "Bumbu & Saus",         "Zona Kering B", "pak"),
    ("SKU-037", "Sambal Terasi Sachet 10x20g (Sim)",  "Bumbu & Saus",         "Zona Kering B", "pak"),
    ("SKU-038", "Bumbu Rendang Instan 50g (Sim)",     "Bumbu & Saus",         "Zona Kering B", "pak"),
    ("SKU-039", "Cuka Makan Botol 650ml (Sim)",       "Bumbu & Saus",         "Zona Kering B", "dus"),
    ("SKU-040", "Lada Putih Bubuk 100g (Sim)",        "Bumbu & Saus",         "Zona Kering B", "pak"),
]

SUPPLIERS = [
    "Pemasok Alpha (Sim)",
    "Pemasok Beta (Sim)",
    "Pemasok Gamma (Sim)",
    "Pemasok Delta (Sim)",
    "Pemasok Epsilon (Sim)",
]

SHELF_RANGE = {
    "Produk Susu & Olahan": (60, 115),
    "Minuman Siap Saji":    (90, 200),
    "Makanan Ringan":       (150, 290),
    "Bumbu & Saus":         (210, 365),
}


def generate_raw_sim():
    """Generate deterministic raw WMS simulation export with seed 202602."""
    rng = random.Random(SEED)
    lots = []
    # Explicit boundary overrides on LATEST_AS_OF (2026-06-30):
    #   LOT-001-A -> days_to_expiry = -1 (expires 2026-06-29, expired)
    #   LOT-001-B -> days_to_expiry = 0  (expires 2026-06-30, at-risk lower bound)
    #   LOT-002-A -> days_to_expiry = 30 (expires 2026-07-30, at-risk upper bound)
    #   LOT-002-B -> days_to_expiry = 31 (expires 2026-07-31, watch lower bound)
    boundary_overrides = {
        "LOT-001-A": (date(2026, 4, 10), date(2026, 6, 29), 38000, 42),
        "LOT-001-B": (date(2026, 4, 15), date(2026, 6, 30), 38000, 36),
        "LOT-002-A": (date(2026, 4, 25), date(2026, 7, 30), 36500, 50),
        "LOT-002-B": (date(2026, 4, 26), date(2026, 7, 31), 36500, 45),
    }

    for sku_idx, (sku_code, sku_name, category, zone, uom) in enumerate(SKU_CATALOG):
        # Assign primary supplier deterministically (Chiller leans toward Alpha & Beta)
        if zone == "Zona Chiller":
            sku_suppliers = [SUPPLIERS[0], SUPPLIERS[1], SUPPLIERS[2]]
        else:
            sku_suppliers = SUPPLIERS
        base_cost = rng.randrange(1500, 48000, 500)
        if category == "Produk Susu & Olahan":
            base_cost = rng.randrange(22000, 48500, 500)
        elif category == "Bumbu & Saus":
            base_cost = rng.randrange(5000, 26000, 500)

        # 4 lots per SKU staggered across 0-180 days before LATEST_AS_OF
        stagger_windows = [(120, 178), (75, 118), (35, 72), (2, 32)]
        lo_sl, hi_sl = SHELF_RANGE[category]
        for lot_pos, suffix in enumerate(["A", "B", "C", "D"]):
            lot_id = f"LOT-{sku_idx + 1:03d}-{suffix}"
            sup = rng.choice(sku_suppliers)
            if lot_id in boundary_overrides:
                rec, exp, cost, init_qty = boundary_overrides[lot_id]
            else:
                age_lo, age_hi = stagger_windows[lot_pos]
                rec = LATEST_AS_OF - timedelta(days=rng.randint(age_lo, age_hi))
                shelf = rng.randint(lo_sl, hi_sl)
                exp = rec + timedelta(days=shelf)
                cost = max(1000, min(50000, base_cost + rng.randrange(-1500, 2000, 500)))
                init_qty = rng.randint(45, 100)

            # Handling flags (multi-value for 1NF demonstration; 'None' when absent)
            flags = []
            if zone == "Zona Chiller":
                flags.append("Rantai Dingin")
            if (exp - rec).days <= 120:
                flags.append("Prioritas FEFO")
            if cost >= 35000 and zone != "Zona Chiller":
                flags.append("Nilai Tinggi")
            flag_str = ", ".join(sorted(flags)) if flags else "None"

            lots.append({
                "lot_id": lot_id,
                "sku": sku_code,
                "sku_name": sku_name,
                "category": category,
                "storage_zone": zone,
                "supplier": sup,
                "uom": uom,
                "received_on": rec,
                "expires_on": exp,
                "unit_cost_idr": cost,
                "handling_flags": flag_str,
                "init_qty": init_qty,
            })

    # Simulate weekly inventory balances across SNAPSHOT_DATES (12 weeks).
    # In Zona Kering A/B, strict FEFO dispatch is followed.
    # In Zona Chiller, 40% of weekly demand picks a newer lot first (simulated FEFO slippage),
    # leaving older chiller lots aging into 0-30d at-risk and <0d expired buckets.
    qty_state = {l["lot_id"]: l["init_qty"] for l in lots}
    lots_by_sku = {}
    for l in lots:
        lots_by_sku.setdefault(l["sku"], []).append(l)

    rows = []
    for snap_idx, as_of in enumerate(SNAPSHOT_DATES):
        if snap_idx > 0:
            for sku_code, sku_lots in lots_by_sku.items():
                available = [l for l in sku_lots if l["received_on"] <= as_of and qty_state[l["lot_id"]] > 0]
                if not available:
                    continue
                zone = available[0]["storage_zone"]
                demand = rng.randint(6, 18) if zone != "Zona Chiller" else rng.randint(5, 14)
                # Keep boundary test lots positive on LATEST_AS_OF so boundary tests are unambiguous
                slippage = (zone == "Zona Chiller") and (rng.random() < 0.42)
                order = sorted(available, key=lambda x: x["expires_on"], reverse=slippage)
                for l in order:
                    if demand <= 0:
                        break
                    # Never pick already-expired lots; keep boundary test lots >= 18 units
                    if l["expires_on"] < as_of:
                        continue
                    floor = 18 if l["lot_id"] in boundary_overrides else 0
                    take = min(demand, max(0, qty_state[l["lot_id"]] - floor))
                    qty_state[l["lot_id"]] -= take
                    demand -= take

        for l in lots:
            if l["received_on"] <= as_of:
                raw_zone = l["storage_zone"]
                raw_sku_name = l["sku_name"]
                # Inject deterministic raw WMS export quirks (logged & cleaned in profile_and_clean)
                if raw_zone == "Zona Chiller" and snap_idx in (0, 1) and int(l["sku"][-3:]) % 4 == 1:
                    raw_zone = "CHILLER-01"
                elif raw_zone == "Zona Kering A" and snap_idx == 2 and int(l["sku"][-3:]) % 5 == 0:
                    raw_zone = "kering_a"
                if snap_idx == 0 and l["lot_id"].endswith("-A") and int(l["sku"][-3:]) <= 12:
                    raw_sku_name = raw_sku_name + "  "

                rows.append({
                    "Lot ID": l["lot_id"],
                    "As Of": f"{as_of.isoformat()}T00:00:00Z",
                    "SKU": l["sku"],
                    "SKU Name": raw_sku_name,
                    "Category": l["category"],
                    "Storage Zone": raw_zone,
                    "Supplier": l["supplier"],
                    "UOM": l["uom"],
                    "Received On": f"{l['received_on'].isoformat()}T00:00:00Z",
                    "Expires On": f"{l['expires_on'].isoformat()}T00:00:00Z",
                    "Qty": qty_state[l["lot_id"]],
                    "Unit Cost IDR": l["unit_cost_idr"],
                    "Handling Flags": l["handling_flags"],
                })

    raw_df = pd.DataFrame(rows)
    raw_df.to_csv(RAW_SIM, index=False)
    digest = hashlib.sha256(RAW_SIM.read_bytes()).hexdigest()
    if HASH_FILE.exists():
        expected = HASH_FILE.read_text().strip().split()[0]
        if digest != expected:
            raise ValueError(f"Simulation hash drift: got {digest}, expected {expected}")
    else:
        HASH_FILE.write_text(f"{digest}  {RAW_SIM.name}\n")
    return RAW_SIM, digest


RENAME = {
    "Lot ID": "lot_id",
    "As Of": "as_of",
    "SKU": "sku",
    "SKU Name": "sku_name",
    "Category": "category",
    "Storage Zone": "storage_zone",
    "Supplier": "supplier",
    "UOM": "uom",
    "Received On": "received_on",
    "Expires On": "expires_on",
    "Qty": "qty",
    "Unit Cost IDR": "unit_cost_idr",
    "Handling Flags": "handling_flags",
}

ZONE_FIX = {
    "CHILLER-01": "Zona Chiller",
    "kering_a": "Zona Kering A",
}


def profile_and_clean(path):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    assert not raw.duplicated().any()
    assert not raw.duplicated(subset=["Lot ID", "As Of"]).any()

    df = raw.rename(columns=RENAME).copy()
    log = []

    def record(rule, column, affected, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(affected), "action": action})

    # C1: literal 'None' in handling_flags -> NULL
    none_mask = df["handling_flags"] == "None"
    df.loc[none_mask, "handling_flags"] = None
    record("C1", "handling_flags", none_mask.sum(), "Literal 'None' converted to NULL; not imputed")

    # C2: non-standard storage_zone codes -> canonical names
    for bad, good in ZONE_FIX.items():
        m = df["storage_zone"] == bad
        df.loc[m, "storage_zone"] = good
        record("C2", "storage_zone", m.sum(), f"Non-standard code '{bad}' standardized to '{good}'")

    # C3: ISO UTC timestamps -> YYYY-MM-DD calendar date
    for col in ["as_of", "received_on", "expires_on"]:
        ts = pd.to_datetime(df[col], utc=True)
        df[col] = ts.dt.strftime("%Y-%m-%d")
    record("C3", "as_of, received_on, expires_on", len(df), "ISO UTC timestamp reduced to calendar date YYYY-MM-DD")

    # C4: edge whitespace trimmed
    ws_count = 0
    for col in df.columns:
        if df[col].dtype == object:
            stripped = df[col].str.strip()
            changed = (stripped != df[col]) & df[col].notna()
            ws_count += int(changed.sum())
            df.loc[changed, col] = stripped[changed]
    record("C4", "sku_name", ws_count, "Trailing whitespace trimmed; other text columns verified clean")

    # Integrity assertions matching CONTRACT.md
    qty_num = df["qty"].astype(int)
    cost_num = df["unit_cost_idr"].astype(int)
    shelf_days = (pd.to_datetime(df["expires_on"]) - pd.to_datetime(df["received_on"])).dt.days
    age_days = (pd.to_datetime(df["as_of"]) - pd.to_datetime(df["received_on"])).dt.days

    assert df["sku"].nunique() == 40
    assert df["lot_id"].nunique() == 160
    assert df.groupby("sku")["lot_id"].nunique().eq(4).all()
    assert (qty_num.between(0, 100)).all()
    assert (cost_num.between(1000, 50000)).all()
    assert (shelf_days.between(60, 365)).all()
    assert (age_days >= 0).all()
    assert df.groupby("lot_id")[["sku", "supplier", "received_on", "expires_on", "unit_cost_idr"]].nunique().max().max() == 1
    assert df.groupby("sku")[["sku_name", "category", "storage_zone", "uom"]].nunique().max().max() == 1

    zones_ref = set(pd.read_csv(data / "reference/zone_reference.csv")["zone_name"])
    sups_ref = set(pd.read_csv(data / "reference/supplier_reference.csv")["supplier_name"])
    assert set(df["storage_zone"]) <= zones_ref
    assert set(df["supplier"]) <= sups_ref

    order = [
        "lot_id", "as_of", "sku", "sku_name", "category", "storage_zone",
        "supplier", "uom", "received_on", "expires_on", "qty", "unit_cost_idr", "handling_flags",
    ]
    df = df[order].sort_values(["as_of", "lot_id"]).reset_index(drop=True)
    df.to_csv(CLEAN_SIM, index=False)

    prof = pd.DataFrame({
        "non_null": df.notna().sum(),
        "null": df.isna().sum(),
        "distinct": df.nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print(f"clean rows={len(df)} lots={df['lot_id'].nunique()} skus={df['sku'].nunique()} snapshots={df['as_of'].nunique()}")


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
        if persist:
            conn.execute("DROP SCHEMA IF EXISTS p02 CASCADE;")
        else:
            schema = schema.replace("p02", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN_SIM.read_bytes())
        with conn.cursor().copy("COPY zone_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "reference/zone_reference.csv").read_bytes())
        with conn.cursor().copy("COPY supplier_reference FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write((data / "reference/supplier_reference.csv").read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            "category": "SELECT * FROM category ORDER BY 1",
            "storage_zone": "SELECT * FROM storage_zone ORDER BY 1",
            "supplier": "SELECT * FROM supplier ORDER BY 1",
            "sku": "SELECT * FROM sku ORDER BY 1",
            "lot": "SELECT * FROM lot ORDER BY 1",
            "lot_balance": "SELECT * FROM lot_balance ORDER BY as_of, lot_id",
            "handling_flag": "SELECT * FROM handling_flag ORDER BY 1",
            "lot_handling_flag": "SELECT * FROM lot_handling_flag ORDER BY 1, 2",
            "reporting_mart": "SELECT * FROM reporting_mart ORDER BY as_of, lot_id",
        }
        (analytics / "model").mkdir(exist_ok=True)
        (analytics / "analysis").mkdir(exist_ok=True)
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
    parser.add_argument("--regenerate", action="store_true", help="regenerate deterministic raw simulation CSV")
    parser.add_argument("--persist", action="store_true", help="persist schema p02 in PostgreSQL")
    args = parser.parse_args()
    if args.regenerate or not RAW_SIM.exists() or not CLEAN_SIM.exists():
        raw_path, digest = generate_raw_sim()
        print("raw_sha256", digest)
        profile_and_clean(raw_path)
    build(args.database, args.persist)
