"""Render the Project 02 ERDs (SIMULASI) from live PostgreSQL metadata (schema p02).

Outputs: model.drawio with 4 pages (Logical ERD, Physical ERD, Star schema, Data lineage)
with hand-tuned non-overlapping layout and Crow's Foot connectors anchored to FK rows.
Run after `run.py --persist`."""
from html import escape
from itertools import permutations
from pathlib import Path
import xml.etree.ElementTree as ET

import psycopg

here = Path(__file__).resolve().parent
TABLES_3NF = [
    "category", "storage_zone", "supplier", "sku",
    "lot", "lot_balance", "handling_flag", "lot_handling_flag",
]
STAR = [
    "fact_lot_balance", "dim_date", "dim_sku", "dim_supplier",
    "dim_lot", "dim_expiry_bucket",
]
VERB = {
    ("category", "sku"): "classifies",
    ("storage_zone", "sku"): "stores",
    ("sku", "lot"): "has",
    ("supplier", "lot"): "supplies",
    ("lot", "lot_balance"): "tracks balance of",
    ("lot", "lot_handling_flag"): "carries",
    ("handling_flag", "lot_handling_flag"): "labels",
}


def metadata(conn):
    cols = {}
    for t, c, typ, nullable in conn.execute("""
        SELECT table_name, column_name,
               CASE WHEN data_type = 'character' THEN 'char(' || character_maximum_length || ')'
                    ELSE data_type END,
               is_nullable = 'YES'
        FROM information_schema.columns
        WHERE table_schema = 'p02'
        ORDER BY table_name, ordinal_position
    """):
        cols.setdefault(t, []).append({"name": c, "type": typ, "null": nullable, "keys": []})

    cons = conn.execute("""
        SELECT c.conname, c.contype, cl.relname, array_agg(a.attname ORDER BY k.ord),
               rf.relname, array_agg(af.attname ORDER BY k.ord)
        FROM pg_constraint c
        JOIN pg_class cl ON cl.oid = c.conrelid
        JOIN pg_namespace n ON n.oid = cl.relnamespace AND n.nspname = 'p02'
        CROSS JOIN LATERAL unnest(c.conkey) WITH ORDINALITY AS k(attnum, ord)
        JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum
        LEFT JOIN pg_class rf ON rf.oid = c.confrelid
        LEFT JOIN pg_attribute af ON af.attrelid = c.confrelid AND af.attnum = c.confkey[k.ord]
        WHERE c.contype IN ('p', 'f', 'u')
        GROUP BY c.conname, c.contype, cl.relname, rf.relname
        ORDER BY 1
    """).fetchall()

    fks, uniques = [], {}
    for _, kind, table, columns, ref, ref_cols in cons:
        tag = {"p": "PK", "f": "FK", "u": "UK"}[kind]
        for col in cols[table]:
            if col["name"] in columns and tag not in col["keys"]:
                if tag == "UK" and len(columns) > 1:
                    continue
                col["keys"].append(tag)
        if kind == "f":
            fks.append({"table": table, "cols": columns, "ref": ref, "ref_cols": ref_cols})
        if kind == "u" and len(columns) > 1:
            uniques.setdefault(table, []).append(columns)

    idx = {}
    for t, _, d in conn.execute("""
        SELECT tablename, indexname, indexdef
        FROM pg_indexes
        WHERE schemaname = 'p02'
          AND indexname NOT LIKE '%pkey'
          AND indexname NOT LIKE '%key'
    """):
        idx.setdefault(t, []).append(d.split(" USING btree ")[1])

    pk_cols = {t: [c["name"] for c in cs if "PK" in c["keys"]] for t, cs in cols.items()}
    return cols, fks, uniques, idx, pk_cols


def row_text(c, physical):
    keys = "/".join(k for k in ("PK", "FK", "UK") if k in c["keys"])
    tail = f"  {c['type']}{'' if c['null'] else ' NN'}" if physical else (" (O)" if c["null"] else "")
    return f"{keys + '  ' if keys else ''}{c['name']}{tail}"


CW, ROW, HEAD, GAP = 7.2, 23, 30, 56
EDGE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jumpStyle=arc;jumpSize=10;html=1;"
    "strokeColor=#000000;strokeWidth=1.8;fontFamily=Arial;fontSize=10;fontColor=#000000;"
    "labelBackgroundColor=#FFFFFF;endFill=0;startFill=0;"
)


def box_width(title, rows):
    return int(max(195, CW * max(len(r) for r in [title] + list(rows)) + 42))


class Page:
    def __init__(self, name, title):
        self.page = ET.Element("diagram", name=name, id=name.replace(" ", "_"))
        model = ET.SubElement(
            self.page, "mxGraphModel", dx="1600", dy="1000", grid="0", page="0", background="#FFFFFF"
        )
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.boxes, self.n = {}, 0
        t = ET.SubElement(
            self.root, "mxCell", id="title", value=escape(title), parent="1", vertex="1",
            style="text;html=1;fontFamily=Arial;fontSize=18;fontStyle=1;align=left;verticalAlign=top;fontColor=#000000;",
        )
        ET.SubElement(t, "mxGeometry", x="40", y="10", width="1100", height="32", **{"as": "geometry"})

    def table(self, key, title, rows, x, y, notes=(), underline=()):
        all_rows = list(rows) + list(notes)
        w = box_width(title, all_rows)
        h = HEAD + ROW * len(all_rows) + (8 if notes else 0)
        cell = ET.SubElement(
            self.root, "mxCell", id=key, value=escape(title), parent="1", vertex="1",
            style=(
                "swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;"
                "fillColor=#E6E6E6;strokeColor=#000000;strokeWidth=1.6;fontColor=#000000;"
                "fontFamily=Arial;fontSize=12;collapsible=0;html=1;resizeParent=1;"
            ),
        )
        ET.SubElement(cell, "mxGeometry", x=f"{x:.0f}", y=f"{y:.0f}", width=f"{w}", height=f"{h}", **{"as": "geometry"})
        for i, text in enumerate(all_rows):
            is_note = i >= len(rows)
            style = (
                "text;align=left;verticalAlign=middle;spacingLeft=10;fontFamily=Arial;html=1;"
                + ("fontSize=9;fontStyle=2;fontColor=#444444;" if is_note else "fontSize=11;fontColor=#000000;")
                + ("fontStyle=4;" if i in underline else "")
            )
            r = ET.SubElement(self.root, "mxCell", id=f"{key}_{i}", value=escape(text), parent=key, vertex="1", style=style)
            ET.SubElement(
                r, "mxGeometry", y=f"{HEAD + ROW * i + (8 if is_note else 0)}",
                width=f"{w}", height=f"{ROW}", **{"as": "geometry"},
            )
        self.boxes[key] = (x, y, w, h)
        return w, h

    def text(self, value, x, y, w, h, style=""):
        self.n += 1
        t = ET.SubElement(
            self.root, "mxCell", id=f"t{self.n}", value=value, parent="1", vertex="1",
            style="text;html=1;fontFamily=Arial;fontSize=11;align=left;verticalAlign=top;whiteSpace=wrap;fontColor=#000000;" + style,
        )
        ET.SubElement(t, "mxGeometry", x=f"{x:.0f}", y=f"{y:.0f}", width=f"{w:.0f}", height=f"{h:.0f}", **{"as": "geometry"})

    def edge(self, a, b, style, points, label="", exit_pt=None, entry_pt=None, label_pos=0):
        self.n += 1
        s = EDGE + style
        if exit_pt:
            s += f"exitX={exit_pt[0]};exitY={exit_pt[1]:.4f};exitDx=0;exitDy=0;exitPerimeter=0;"
        if entry_pt:
            s += f"entryX={entry_pt[0]};entryY={entry_pt[1]:.4f};entryDx=0;entryDy=0;entryPerimeter=0;"
        e = ET.SubElement(self.root, "mxCell", id=f"e{self.n}", value=escape(label), parent="1", edge="1", source=a, target=b, style=s)
        g = ET.SubElement(e, "mxGeometry", x=f"{label_pos}", relative="1", **{"as": "geometry"})
        if points:
            arr = ET.SubElement(g, "Array", **{"as": "points"})
            for px, py in points:
                ET.SubElement(arr, "mxPoint", x=f"{px:.0f}", y=f"{py:.0f}")

    def row_y(self, key, i):
        x, y, w, h = self.boxes[key]
        return y + HEAD + ROW * i + ROW / 2, (HEAD + ROW * i + ROW / 2) / h


def er_style(fk, cols, pk_cols):
    nullable = any(c["null"] for c in cols[fk["table"]] if c["name"] in fk["cols"])
    identifying = set(fk["cols"]) <= set(pk_cols[fk["table"]])
    return (
        f"startArrow={'ERzeroToOne' if nullable else 'ERmandOne'};endArrow=ERzeroToMany;startSize=13;endSize=13;"
        + ("" if identifying else "dashed=1;dashPattern=6 4;")
    )


def legend_box(page, x, y):
    rows = [
        "||   exactly one (FK NOT NULL)",
        "|o   zero or one (FK nullable)",
        "o<   zero or many",
        "solid   identifying (FK in PK)",
        "dashed   non-identifying",
        "(O)   optional attribute",
        "NN   NOT NULL",
    ]
    page.table("legend", "Notation (IE / Crow's Foot)", rows, x, y)


def er_page(name, title, cols, fks, pk_cols, physical, uniques, idx, counts):
    page = Page(name, title)
    rows = {t: [row_text(c, physical) for c in cols[t]] for t in TABLES_3NF}
    notes = {
        t: (
            [f"UK ({', '.join(u)})" for u in uniques.get(t, [])]
            + [f"IX {i}" for i in idx.get(t, [])]
            + [f"{counts[t]:,} rows"]
        ) if physical else []
        for t in TABLES_3NF
    }
    under = {t: {i for i, c in enumerate(cols[t]) if "PK" in c["keys"]} for t in TABLES_3NF}
    W = {t: box_width(t, rows[t] + notes[t]) for t in TABLES_3NF}
    H = {t: HEAD + ROW * (len(rows[t]) + len(notes[t])) + (8 if notes[t] else 0) for t in TABLES_3NF}

    # 4 clean columns from left to right:
    # Col 0: category, storage_zone
    # Col 1: sku, supplier
    # Col 2: lot (center)
    # Col 3: lot_balance, lot_handling_flag
    # Col 4: handling_flag
    x0 = 40
    x1 = x0 + max(W["category"], W["storage_zone"]) + 140
    x2 = x1 + max(W["sku"], W["supplier"]) + 150
    x3 = x2 + W["lot"] + 160
    x4 = x3 + max(W["lot_balance"], W["lot_handling_flag"]) + 140

    pos = {
        "category":          (x0, 70),
        "storage_zone":      (x0, 70 + H["category"] + GAP),
        "sku":               (x1, 70),
        "supplier":          (x1, 70 + H["sku"] + GAP),
        "lot":               (x2, 120),
        "lot_balance":       (x3, 70),
        "lot_handling_flag": (x3, 70 + H["lot_balance"] + GAP + 20),
        "handling_flag":     (x4, 70 + H["lot_balance"] + GAP + 20),
    }

    for t in TABLES_3NF:
        page.table(t, t, rows[t], *pos[t], notes[t], under[t])

    bottom = max(pos[t][1] + H[t] for t in TABLES_3NF)
    legend_box(page, x0, bottom + 30)

    def idx_of(t, colname):
        return [c["name"] for c in cols[t]].index(colname)

    for fk in fks:
        if fk["table"] not in TABLES_3NF:
            continue
        child, parent = fk["table"], fk["ref"]
        style = er_style(fk, cols, pk_cols)
        lbl = VERB.get((parent, child), "") if not physical else ", ".join(fk["cols"])
        ys, fs = page.row_y(parent, idx_of(parent, fk["ref_cols"][0]))
        yd, fd = page.row_y(child, idx_of(child, fk["cols"][0]))

        if parent == "handling_flag" and child == "lot_handling_flag":
            mid = (x3 + W["lot_handling_flag"] + x4) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (0, fs), (1, fd), 0)
        elif parent in ("category", "storage_zone") and child == "sku":
            lane = x0 + max(W["category"], W["storage_zone"]) + (50 if parent == "category" else 95)
            page.edge(parent, child, style, [(lane, ys), (lane, yd)], lbl, (1, fs), (0, fd), -0.3)
        elif parent in ("sku", "supplier") and child == "lot":
            lane = x1 + max(W["sku"], W["supplier"]) + (55 if parent == "sku" else 100)
            page.edge(parent, child, style, [(lane, ys), (lane, yd)], lbl, (1, fs), (0, fd), -0.3)
        elif parent == "lot" and child in ("lot_balance", "lot_handling_flag"):
            lane = x2 + W["lot"] + (60 if child == "lot_balance" else 105)
            page.edge(parent, child, style, [(lane, ys), (lane, yd)], lbl, (1, fs), (0, fd), -0.25)

    return page.page


def star_page(cols, fks, pk_cols, counts):
    page = Page("3 Star schema", "Star schema (SIMULASI · seed 202602) · fact_lot_balance (1,409 rows, 1 row per lot × as_of)")
    rows = {t: [row_text(c, True) for c in cols[t]] for t in STAR}
    notes = {t: [f"{counts[t]:,} rows"] for t in STAR}
    W = {t: box_width(t, rows[t] + notes[t]) for t in STAR}
    H = {t: HEAD + ROW * (len(rows[t]) + 1) + 8 for t in STAR}

    left = ["dim_lot", "dim_date", "dim_sku"]
    right = ["dim_supplier", "dim_expiry_bucket"]
    x1 = 40
    xc = x1 + max(W[t] for t in left) + 220
    xr = xc + W["fact_lot_balance"] + 220

    pos, y = {}, 70
    for t in left:
        pos[t] = (x1, y)
        y += H[t] + GAP
    y = 70
    for t in right:
        pos[t] = (xr, y)
        y += H[t] + GAP
    pos["fact_lot_balance"] = (xc, 70)

    for t in STAR:
        page.table(t, t, rows[t], *pos[t], notes[t], {i for i, c in enumerate(cols[t]) if "PK" in c["keys"]})

    fy = 70 + H["fact_lot_balance"] + 28
    page.text(
        "<b>Grain</b>: one lot on one weekly snapshot date (lot_key, date_key) · SIMULASI seed 202602<br>"
        "<b>Semi-additive rule</b>: never sum qty or stock_value_idr across different as_of dates.<br>"
        "<b>Measures</b>: qty, stock_value_idr, age_days, days_to_expiry, at_risk_value_idr (0-30d), expired_value_idr (&lt;0d).",
        xc, fy, W["fact_lot_balance"] + 80, 118,
        "strokeColor=#000000;dashed=1;spacing=10;",
    )

    names = [c["name"] for c in cols["fact_lot_balance"]]
    left_links = [f for f in fks if f["table"] == "fact_lot_balance" and f["ref"] in left]
    right_links = [f for f in fks if f["table"] == "fact_lot_balance" and f["ref"] in right]

    for i, fk in enumerate(left_links):
        ys, fs = page.row_y(fk["ref"], 0)
        yd, fd = page.row_y("fact_lot_balance", names.index(fk["cols"][0]))
        lane = x1 + max(W[t] for t in left) + 55 + i * 55
        page.edge(fk["ref"], "fact_lot_balance", er_style(fk, cols, pk_cols),
                  [(lane, ys), (lane, yd)], fk["cols"][0], (1, fs), (0, fd), -0.45)

    for i, fk in enumerate(right_links):
        ys, fs = page.row_y(fk["ref"], 0)
        yd, fd = page.row_y("fact_lot_balance", names.index(fk["cols"][0]))
        lane = xc + W["fact_lot_balance"] + 70 + i * 70
        page.edge(fk["ref"], "fact_lot_balance", er_style(fk, cols, pk_cols),
                  [(lane, ys), (lane, yd)], fk["cols"][0], (0, fs), (1, fd), -0.45)

    return page.page


def lineage_page():
    page = Page("4 Data lineage", "Data lineage · SIMULASI FEFO (seed 202602) · generator to warehouse action")
    steps = [
        ("gen",    "Deterministic Generator", "run.py · seed 202602 · 40 SKU × 4 lots · 12 weeks"),
        ("raw",    "Raw WMS Sim CSV",         "inventory_raw_sim.csv · 1,409 rows · SHA-256"),
        ("clean",  "Clean CSV + Log",         "C1 None→NULL · C2 zones · C3 ISO dates · C4 trim"),
        ("stage",  "PostgreSQL Staging",      "TEMP stage (lot_id, as_of) · 1,409 rows"),
        ("nf",     "3NF Model (8 tables)",    "PK · FK · CHECK · 9 negative tests · lossless"),
        ("star",   "Star Schema",             "fact_lot_balance + 5 dimensions"),
        ("mart",   "reporting_mart View",     "1 row per (lot_id, as_of) · semi-additive"),
        ("sheet",  "Google Sheets (10 tabs)", "02_CLEAN_DATA A1:Z1410 · 20 QA checks = OK"),
        ("looker", "Looker Studio (1 page)",  "Default as_of=2026-06-30 · 12-week trend + queue"),
        ("act",    "Warehouse Action",        "FEFO priority on Zona Chiller & quarantine <0d"),
    ]
    lanes = {
        "Simulation Source":          ["gen", "raw"],
        "Python (run.py)":            ["clean"],
        "PostgreSQL 14 · schema p02": ["stage", "nf", "star", "mart"],
        "Consumption":                ["sheet", "looker", "act"],
    }
    info = {k: (t, d) for k, t, d in steps}
    bw = {k: int(max(240, CW * max(len(t), len(d)) + 36)) for k, (t, d) in info.items()}
    x, top, BH = 40, 70, 58
    where = {}
    for i, (lane, keys) in enumerate(lanes.items()):
        lw = max(bw[k] for k in keys) + 48
        lh = 46 + len(keys) * (BH + 38) + 12
        c = ET.SubElement(
            page.root, "mxCell", id=f"lane{i}", value=escape(lane), parent="1", vertex="1",
            style=(
                "swimlane;html=1;startSize=30;fontStyle=1;fontFamily=Arial;fontSize=12;"
                "fillColor=#F2F2F2;strokeColor=#000000;strokeWidth=1.4;dashed=1;collapsible=0;fontColor=#000000;"
            ),
        )
        ET.SubElement(c, "mxGeometry", x=f"{x}", y=f"{top}", width=f"{lw}", height=f"{lh}", **{"as": "geometry"})
        for j, k in enumerate(keys):
            t, d = info[k]
            bx, by = x + (lw - bw[k]) / 2, top + 46 + j * (BH + 38)
            cell = ET.SubElement(
                page.root, "mxCell", id=k,
                value=f"<b>{escape(t)}</b><br><font style=\"font-size:10px\">{escape(d)}</font>",
                parent="1", vertex="1",
                style=(
                    "rounded=0;whiteSpace=wrap;html=1;fontFamily=Arial;fontSize=12;"
                    "strokeColor=#000000;strokeWidth=1.5;fillColor=#FFFFFF;fontColor=#000000;"
                ),
            )
            ET.SubElement(cell, "mxGeometry", x=f"{bx:.0f}", y=f"{by:.0f}", width=f"{bw[k]}", height=f"{BH}", **{"as": "geometry"})
            where[k] = (i, bx, by)
        x += lw + 75

    order = [k for k, _, _ in steps]
    for a, b in zip(order, order[1:]):
        if where[a][0] == where[b][0]:
            page.edge(a, b, "endArrow=block;endFill=1;", [], "", (0.5, 1), (0.5, 0))
        else:
            page.edge(a, b, "endArrow=block;endFill=1;", [], "", (1, 0.5), (0, 0.5))
    return page.page


def main():
    with psycopg.connect(dbname="analytics_lab", host="/var/run/postgresql") as conn:
        cols, fks, uniques, idx, pk_cols = metadata(conn)
        counts = {t: conn.execute(f"SELECT count(*) FROM p02.{t}").fetchone()[0] for t in TABLES_3NF + STAR}

    pages = [
        er_page("1 Logical ERD", "Logical ERD · Inventory Aging FEFO (SIMULASI · 3NF)",
                cols, fks, pk_cols, False, uniques, idx, counts),
        er_page("2 Physical ERD", "Physical ERD · PostgreSQL 14 schema p02 (SIMULASI)",
                cols, fks, pk_cols, True, uniques, idx, counts),
        star_page(cols, fks, pk_cols, counts),
        lineage_page(),
    ]
    mxfile = ET.Element("mxfile", host="build.py")
    mxfile.extend(pages)
    ET.indent(mxfile)
    (here / "model.drawio").write_text(ET.tostring(mxfile, encoding="unicode"))
    print("pages:", [p.get("name") for p in pages], "fks:", len(fks))


if __name__ == "__main__":
    main()
