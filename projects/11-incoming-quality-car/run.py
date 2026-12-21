"""Rebuild Project 11 from the transcribed case files: clean Lampiran 1, load PostgreSQL, validate, export."""
from pathlib import Path
import argparse
import re
import uuid

import pandas as pd
import psycopg

root = Path(__file__).resolve().parent
data = root / "02-data"
analytics = root / "06-analytics"
RAW = data / "recheck_raw_transcribed.csv"
EVENTS = data / "case_events.csv"
CLEAN = data / "recheck_clean.csv"
YEAR = 2026  # lot numbers 20260902 and 20260916
MONTHS = {"Okt": 10}
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
QTY = {"ok_raw": "ok_qty", "ng_raw": "ng_qty", "oleng_04_raw": "oleng_04_qty", "oleng_05_raw": "oleng_05_qty"}


def clean():
    raw = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    assert len(raw) == 14 and raw.iloc[-1]["tanggal_raw"] == "Total"
    log = []

    def record(rule, column, rows, before, after, action):
        log.append({"rule": rule, "column": column, "rows_affected": int(len(rows)),
                    "source_rows": " ".join(str(r) for r in rows), "before": before, "after": after, "action": action})

    total = raw.iloc[-1]
    body = raw.iloc[:-1].copy()
    record("C1", "tanggal_raw", [int(total.source_row)], "Total", "(dihapus)",
           "Baris Total dipisah dari data; dipakai sebagai kontrol rekonsiliasi")

    blank = body.index[body["tanggal_raw"] == ""]
    record("C2", "tanggal_raw", body.loc[blank, "source_row"].astype(int).tolist(), "(kosong)", "tanggal baris di atasnya",
           "Sel tanggal gabungan (merged) diisi ke bawah: baris lanjutan milik hari yang sama")
    body["tanggal_raw"] = body["tanggal_raw"].replace("", pd.NA).ffill()

    parts = body["tanggal_raw"].str.extract(r"^(\w+), (\d{1,2}) (\w+)$")
    assert parts.notna().all().all()
    body["day_name"] = parts[0]
    body["recheck_date"] = [pd.Timestamp(YEAR, MONTHS[m], int(d)) for d, m in zip(parts[1], parts[2])]
    record("C3", "tanggal_raw", body["source_row"].astype(int).tolist(), "Sabtu, 24 Okt", "2026-10-24",
           "Teks hari + tanggal dipecah jadi tanggal ISO dan nama hari; tahun 2026 dari nomor lot")
    actual = body["recheck_date"].dt.dayofweek.map(lambda i: DAYS[i])
    assert (actual == body["day_name"]).all(), "Nama hari tidak cocok dengan tanggal 2026"

    for col in QTY:
        sep = body.index[body[col].str.contains(r"\.")]
        if len(sep):
            record("C4", col, body.loc[sep, "source_row"].astype(int).tolist(), body.loc[sep[0], col],
                   body.loc[sep[0], col].replace(".", ""), "Titik pemisah ribuan format Indonesia dihapus")
        dash = body.index[body[col] == "–"]
        if len(dash):
            record("C5", col, body.loc[dash, "source_row"].astype(int).tolist(), "–", "0",
                   "Tanda strip dibaca 0; terbukti karena jumlah kolom hanya cocok dengan baris Total bila strip = 0")
        body[QTY[col]] = body[col].str.replace(".", "", regex=False).replace("–", "0").astype(int)
        assert body[QTY[col]].sum() == int(total[col].replace(".", "")), f"{col} tidak rekonsiliasi"

    body["surface"] = body["keterangan_raw"]
    record("C6", "keterangan_raw", body["source_row"].astype(int).tolist(), "Sudah/Belum sandblast", "surface",
           "Keterangan dipakai sebagai kondisi permukaan part; nilai hanya 2 jenis")
    assert set(body["surface"]) == {"Sudah sandblast", "Belum sandblast"}
    # 0,4/0,5 are separate from OK: row 11 has OK '–' (0) but 98 + 17 parts at 0,4/0,5.
    assert int(body.loc[body.source_row == "11", "ok_qty"].iloc[0]) == 0
    record("C7", "ok/ng/0,4/0,5", [11], "OK – ; 0,4 = 98 ; 0,5 = 17", "kolom saling lepas",
           "Kolom 0,4 dan 0,5 bukan bagian dari OK (baris 11 punya OK 0 tetapi 115 part 0,4/0,5); total dicek = OK + NG + 0,4 + 0,5")

    df = body[["source_row", "recheck_date", "day_name", "surface", *QTY.values()]].copy()
    df["source_row"] = df["source_row"].astype(int)
    df["recheck_date"] = df["recheck_date"].dt.strftime("%Y-%m-%d")
    df.to_csv(CLEAN, index=False)
    pd.DataFrame(log).to_csv(data / "cleaning_log.csv", index=False)
    prof = pd.DataFrame({"non_null": df.notna().sum(), "null": df.isna().sum(), "distinct": df.nunique()})
    prof.to_csv(data / "profile.csv", index_label="field")
    print("rows", len(df), "checked", int(df[list(QTY.values())].sum().sum()))


def queries():
    text = (root / "05-sql/analytical_queries.sql").read_text()
    for block in text.split("-- name: ")[1:]:
        name, _, body = block.partition("\n")
        yield name.strip(), body.strip().rstrip(";")


def build(database, persist):
    def sql(name):
        return (root / "05-sql" / f"{name}.sql").read_text()

    schema_name = "p11" if persist else "check_" + uuid.uuid4().hex

    def scoped(text):
        return re.sub(r"\bp11\b", schema_name, text)

    with psycopg.connect(dbname=database, host="/var/run/postgresql") as conn:
        if persist:
            conn.execute("DROP SCHEMA IF EXISTS p11 CASCADE")
        for name in ["schema", "create_tables", "constraints"]:
            conn.execute(scoped(sql(name)))
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(CLEAN.read_bytes())
        with conn.cursor().copy("COPY stage_event FROM STDIN WITH (FORMAT csv, HEADER true)") as cp:
            cp.write(EVENTS.read_bytes())
        for name in ["transformations", "star_schema", "reporting_mart", "validation_queries"]:
            conn.execute(scoped(sql(name)))
        (analytics / "model").mkdir(parents=True, exist_ok=True)
        (analytics / "analysis").mkdir(parents=True, exist_ok=True)
        for table in ["supplier", "part", "lot", "surface_condition", "recheck_day", "recheck_batch", "bpm_step", "case_event"]:
            dump(conn, f"SELECT * FROM {table} ORDER BY 1", analytics / "model" / f"{table}.csv")
        dump(conn, "SELECT * FROM reporting_mart ORDER BY source_row", analytics / "reporting_mart.csv")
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
    parser.add_argument("--persist", action="store_true", help="keep schema p11 in PostgreSQL")
    args = parser.parse_args()
    clean()
    build(args.database, args.persist)
