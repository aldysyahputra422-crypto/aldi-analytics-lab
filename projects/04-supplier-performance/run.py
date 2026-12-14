"""Rebuild Project 04 from the ICW/OCDS 2023 archive: verify hash, profile, clean, load PostgreSQL, export."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import tarfile
import urllib.request
import uuid

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
meta = json.loads((root.parents[1] / "research/DATASET_FEASIBILITY.json").read_text())["D04-01"]

CLEAN = data / "awards_clean.csv"
PUBLIC_RAW = data / "awards_raw_public.csv"
SUPPLIER_META = data / "supplier_meta.csv"

BUYER_TYPE_LABELS = {
    "K": "Kementerian",
    "L": "Lembaga",
    "D": "Pemerintah Daerah",
    "I": "Instansi Khusus",
    "B": "BUMD",
    "P": "Perguruan Tinggi Negeri",
    "N": "Pemda (Kode N)",
}
CATEGORY_LABELS = {"goods": "Barang", "services": "Jasa"}
SUBCATEGORY_LABELS = {
    "goods": "Barang",
    "other_services": "Jasa Lainnya",
    "consultancy_services": "Jasa Konsultansi",
}


def acquire():
    raw_dir = data / "raw"
    raw_dir.mkdir(mode=0o700, exist_ok=True)
    archive = raw_dir / "2023.csv.tar.gz"
    if not archive.exists():
        url = re.search(r"'(https://data\.open-contracting\.org/[^']+)'", meta["retrieval"])[1]
        with urllib.request.urlopen(url, timeout=180) as response:
            archive.write_bytes(response.read())
    expected_hash = meta["sha256"].split("=")[1].strip()
    actual_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual_hash != expected_hash:
        raise ValueError(f"Source archive hash changed: {actual_hash} != {expected_hash}")
    extracted = raw_dir / "extracted" / "2023"
    if not (extracted / "main.csv").exists():
        (raw_dir / "extracted").mkdir(exist_ok=True)
        with tarfile.open(archive, "r:gz") as tf:
            tf.extractall(raw_dir / "extracted")
    return extracted


def profile_and_clean(extracted):
    main = pd.read_csv(extracted / "main.csv", dtype=str, keep_default_na=False)
    awards = pd.read_csv(extracted / "awards.csv", dtype=str, keep_default_na=False)
    sup = pd.read_csv(extracted / "awards_suppliers.csv", dtype=str, keep_default_na=False)

    assert len(main) == 133846 and main["ocid"].is_unique
    assert len(awards) == 75619 and awards["id"].is_unique and awards["main_ocid"].is_unique
    assert len(sup) == 75620

    # Lock scope: awarded goods + services (non-construction) in 2023 -> 19,594 processes.
    m = main[(main["tender_status"] == "complete")
             & (main["tender_mainProcurementCategory"].isin(["goods", "services"]))].copy()
    m = m.merge(awards, left_on="ocid", right_on="main_ocid", suffixes=("_main", "_award"))
    assert len(m) == 19594 and m["ocid"].is_unique and m["id_award"].is_unique

    # Supplier stability audit & deterministic anonymization (private supplier names never published).
    sup_scope = sup[sup["awards_id"].isin(set(m["id_award"]))].copy()
    assert len(sup_scope) == 19595
    sup_scope["norm_name"] = (sup_scope["name"].str.strip().str.upper()
                              .str.replace(r"\s+", " ", regex=True))
    canon_names = sorted(sup_scope["norm_name"].unique())
    name_to_code = {nm: f"SUP-{idx:05d}" for idx, nm in enumerate(canon_names, start=1)}
    sup_scope["supplier_code"] = sup_scope["norm_name"].map(name_to_code)

    raw_id_counts = sup_scope.groupby("supplier_code")["id"].nunique().reset_index(name="raw_id_count")
    assert len(raw_id_counts) == 6654
    raw_id_counts.sort_values("supplier_code").to_csv(SUPPLIER_META, index=False)

    sup_grouped = (sup_scope.groupby("awards_id")["supplier_code"]
                   .agg(lambda s: ", ".join(sorted(set(s))))
                   .rename("supplier_codes"))
    sup_cnt = sup_scope.groupby("awards_id")["supplier_code"].nunique().rename("supplier_count")
    m = m.merge(sup_grouped, left_on="id_award", right_index=True, how="left")
    m = m.merge(sup_cnt, left_on="id_award", right_index=True, how="left")
    assert m["supplier_codes"].notna().all()

    # Build public raw layer (no private supplier names or package titles; raw values preserved for 01_RAW_DATA).
    raw_pub = pd.DataFrame({
        "ocid": m["ocid"],
        "award_id": m["id_award"],
        "award_date_raw": m["date_award"],
        "buyer_id": m["buyer_id"],
        "buyer_name": m["buyer_name"],
        "tender_procuringEntity_id": m["tender_procuringEntity_id"],
        "tender_procuringEntity_name": m["tender_procuringEntity_name"],
        "tender_mainProcurementCategory": m["tender_mainProcurementCategory"],
        "tender_additionalProcurementCategories": m["tender_additionalProcurementCategories"],
        "tender_datePublished_raw": m["tender_datePublished"],
        "tender_minValue_amount": m["tender_minValue_amount"],
        "award_value_amount": m["value_amount"],
        "award_value_currency": m["value_currency"],
        "supplier_codes": m["supplier_codes"],
        "tender_statusDetails": m["tender_statusDetails"],
    }).sort_values(["award_date_raw", "ocid"])
    raw_pub.to_csv(PUBLIC_RAW, index=False)

    log = []

    def record(rule, column, affected, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(affected), "action": action})

    # C1: Recover empty buyer_name deterministically via buyer_id -> buyer_name FD from full main.csv.
    nonempty_b = main[main["buyer_name"] != ""].groupby("buyer_id")["buyer_name"].nunique()
    assert nonempty_b.max() == 1
    buyer_map = main[main["buyer_name"] != ""].drop_duplicates("buyer_id").set_index("buyer_id")["buyer_name"].to_dict()
    missing_bn_with_id = (m["buyer_id"] != "") & (m["buyer_name"] == "")
    m.loc[missing_bn_with_id, "buyer_name"] = m.loc[missing_bn_with_id, "buyer_id"].map(buyer_map)
    assert m.loc[m["buyer_id"] != "", "buyer_name"].ne("").all() and m.loc[m["buyer_id"] != "", "buyer_name"].notna().all()
    record("C1", "buyer_name", missing_bn_with_id.sum(),
           "Empty buyer_name recovered via 1:1 buyer_id -> buyer_name lookup in main.csv; 3 rows with empty buyer_id kept NULL")

    # C2: Standardize procuring_entity_name typo on PE 25.
    pe25_typo = (m["tender_procuringEntity_id"] == "25") & (
        m["tender_procuringEntity_name"] == "LPSE Kementrian Pendidikan Nasional"
    )
    m.loc[pe25_typo, "tender_procuringEntity_name"] = "LPSE Kementerian Pendidikan dan Kebudayaan"
    assert m.groupby("tender_procuringEntity_id")["tender_procuringEntity_name"].nunique().max() == 1
    assert m.groupby("tender_procuringEntity_name")["tender_procuringEntity_id"].nunique().max() == 1
    record("C2", "tender_procuringEntity_name", pe25_typo.sum(),
           "PE 25 old/typo name standardized to LPSE Kementerian Pendidikan dan Kebudayaan")

    # C3 & C4: Parse ISO UTC timestamps -> calendar dates; separate 1970 placeholder publication dates.
    aw_dt = pd.to_datetime(m["date_award"], utc=True)
    pub_dt = pd.to_datetime(m["tender_datePublished"], utc=True)
    assert (aw_dt.dt.year == 2023).all()
    placeholder_pub = pub_dt.dt.year < 2008
    m["award_date"] = aw_dt.dt.strftime("%Y-%m-%d")
    m["tender_date_published"] = pub_dt.dt.strftime("%Y-%m-%d")
    m.loc[placeholder_pub, "tender_date_published"] = ""
    m["placeholder_pub_date"] = placeholder_pub
    record("C3", "tender_datePublished", placeholder_pub.sum(),
           "Placeholder 1970 publication dates set to NULL and flagged; excluded from lag KPI")
    record("C4", "award_date, tender_date_published", len(m),
           "ISO UTC timestamps reduced to YYYY-MM-DD calendar dates")

    # C5: Clean tender_statusDetails placeholders (" | ", "None | None").
    status_placeholder = m["tender_statusDetails"].isin([" | ", "None | None", ""])
    m["has_status_note"] = ~status_placeholder
    record("C5", "tender_statusDetails", status_placeholder.sum(),
           "Placeholder ' | ' and 'None | None' converted to has_status_note=false")

    # C6: Supplier ID stability & anonymization.
    multi_id_suppliers = int((raw_id_counts["raw_id_count"] > 1).sum())
    total_raw_ids = int(raw_id_counts["raw_id_count"].sum())
    merged_ids = int(total_raw_ids - len(raw_id_counts))
    record("C6", "supplier_code", merged_ids,
           f"{total_raw_ids:,} raw supplier IDs canonicalized to {len(raw_id_counts):,} anonymized SUP-xxxxx codes ({multi_id_suppliers} entities had multiple IDs)")

    # C7: Map main + additional procurement category to clean subcategory.
    m["category_code"] = m["tender_mainProcurementCategory"]
    m["category_label"] = m["category_code"].map(CATEGORY_LABELS)
    m["subcategory_code"] = "goods"
    m.loc[(m["category_code"] == "services") & (m["tender_additionalProcurementCategories"] == "consultancyServices"),
          "subcategory_code"] = "consultancy_services"
    m.loc[(m["category_code"] == "services") & (m["tender_additionalProcurementCategories"] == ""),
          "subcategory_code"] = "other_services"
    m["subcategory_label"] = m["subcategory_code"].map(SUBCATEGORY_LABELS)
    assert m.groupby("subcategory_code")["category_code"].nunique().max() == 1
    record("C7", "subcategory_code", (m["tender_additionalProcurementCategories"] == "").sum(),
           "Empty additionalProcurementCategories mapped explicitly to goods or other_services")

    m["buyer_type_code"] = m["buyer_id"].str[0]
    m["buyer_type_name"] = m["buyer_type_code"].map(BUYER_TYPE_LABELS).fillna("")
    assert set(m.loc[m["buyer_id"] != "", "buyer_type_code"]) <= set(BUYER_TYPE_LABELS)

    # Verify non-negative publish-to-award lag on valid dates.
    valid_lag = (pd.to_datetime(m.loc[~placeholder_pub, "award_date"])
                 - pd.to_datetime(m.loc[~placeholder_pub, "tender_date_published"])).dt.days
    assert (valid_lag >= 0).all()

    clean = pd.DataFrame({
        "ocid": m["ocid"],
        "award_id": m["id_award"],
        "award_date": m["award_date"],
        "buyer_id": m["buyer_id"].replace("", pd.NA),
        "buyer_name": m["buyer_name"].replace("", pd.NA),
        "buyer_type_code": m["buyer_type_code"].replace("", pd.NA),
        "buyer_type_name": m["buyer_type_name"].replace("", pd.NA),
        "procuring_entity_id": m["tender_procuringEntity_id"].astype(int),
        "procuring_entity_name": m["tender_procuringEntity_name"],
        "category_code": m["category_code"],
        "category_label": m["category_label"],
        "subcategory_code": m["subcategory_code"],
        "subcategory_label": m["subcategory_label"],
        "tender_date_published": m["tender_date_published"].replace("", pd.NA),
        "tender_min_value_idr": pd.to_numeric(m["tender_minValue_amount"]).map(lambda v: f"{v:.2f}"),
        "award_value_idr": pd.to_numeric(m["value_amount"]).map(lambda v: f"{v:.2f}"),
        "currency_code": m["value_currency"],
        "supplier_codes": m["supplier_codes"],
        "supplier_count": m["supplier_count"].astype(int),
        "placeholder_pub_date": m["placeholder_pub_date"].map({True: "true", False: "false"}),
        "has_status_note": m["has_status_note"].map({True: "true", False: "false"}),
    }).sort_values(["award_date", "ocid"])
    clean.to_csv(CLEAN, index=False)

    prof = pd.DataFrame({
        "non_null": clean.notna().sum(),
        "null": clean.isna().sum(),
        "distinct": clean.nunique(),
    })
    prof.to_csv(data / "profile.csv", index_label="field")
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    print("rows", len(clean), "valid_lag", valid_lag.agg(["min", "median", "max"]).to_dict())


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
            conn.execute("DROP SCHEMA IF EXISTS p04 CASCADE;")
        else:
            schema = schema.replace("p04", "check_" + uuid.uuid4().hex)
        conn.execute(schema)
        for name in ["create_tables", "constraints"]:
            conn.execute(sql(name))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        with conn.cursor().copy("COPY supplier_meta FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(SUPPLIER_META.read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(sql(name))

        exports = {
            "buyer_type": "SELECT * FROM buyer_type ORDER BY 1",
            "buyer": "SELECT * FROM buyer ORDER BY 1",
            "procuring_entity": "SELECT * FROM procuring_entity ORDER BY 1",
            "procurement_category": "SELECT * FROM procurement_category ORDER BY 1",
            "procurement_subcategory": "SELECT * FROM procurement_subcategory ORDER BY 1",
            "currency": "SELECT * FROM currency ORDER BY 1",
            "supplier": "SELECT * FROM supplier ORDER BY 1",
            "procurement_process": "SELECT * FROM procurement_process ORDER BY 1",
            "award": "SELECT * FROM award ORDER BY 1, 2",
            "award_supplier": "SELECT * FROM award_supplier ORDER BY 1, 2, 3",
            "reporting_mart": "SELECT * FROM reporting_mart ORDER BY award_date, ocid",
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
    parser.add_argument("--acquire", action="store_true", help="re-read the private raw extract and rebuild CSVs")
    parser.add_argument("--persist", action="store_true", help="persist schema p04 in PostgreSQL")
    args = parser.parse_args()
    if args.acquire or not CLEAN.exists():
        profile_and_clean(acquire())
    build(args.database, args.persist)
