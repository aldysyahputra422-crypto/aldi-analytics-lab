"""Render the Project 08 ERDs from live PostgreSQL metadata (schema p08).

Outputs: model.drawio (4 pages: Logical ERD, Physical ERD, Star schema, Data lineage)
with orthogonal Crow's Foot connectors anchored to FK rows. Run after `run.py --persist`."""
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

import psycopg

here = Path(__file__).resolve().parent
TABLES_3NF = ["brazil_state", "customer_account", "customer", "order_status", "orders"]
STAR = ["dim_date", "dim_geography", "dim_status", "fact_order"]
VERB = {
    ("brazil_state", "customer"): "locates",
    ("customer_account", "customer"): "owns",
    ("customer", "orders"): "places (1:1)",
    ("order_status", "orders"): "classifies",
}

CW, ROW, HEAD, GAP = 7.2, 24, 30, 56
EDGE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jumpStyle=arc;jumpSize=10;html=1;"
    "strokeColor=#000000;strokeWidth=1.6;fontFamily=Arial;fontSize=10;fontColor=#000000;"
    "labelBackgroundColor=#FFFFFF;endFill=0;startFill=0;"
)


def metadata(conn):
    cols = {}
    for t, c, typ, nullable in conn.execute("""
        SELECT table_name, column_name,
               CASE WHEN data_type = 'character' THEN 'char(' || character_maximum_length || ')'
                    ELSE data_type END, is_nullable = 'YES'
        FROM information_schema.columns WHERE table_schema = 'p08' ORDER BY table_name, ordinal_position"""):
        cols.setdefault(t, []).append({"name": c, "type": typ, "null": nullable, "keys": []})
    cons = conn.execute("""
        SELECT c.conname, c.contype, cl.relname, array_agg(a.attname ORDER BY k.ord),
               rf.relname, array_agg(af.attname ORDER BY k.ord)
        FROM pg_constraint c JOIN pg_class cl ON cl.oid = c.conrelid
        JOIN pg_namespace n ON n.oid = cl.relnamespace AND n.nspname = 'p08'
        CROSS JOIN LATERAL unnest(c.conkey) WITH ORDINALITY AS k(attnum, ord)
        JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum
        LEFT JOIN pg_class rf ON rf.oid = c.confrelid
        LEFT JOIN pg_attribute af ON af.attrelid = c.confrelid AND af.attnum = c.confkey[k.ord]
        WHERE c.contype IN ('p', 'f', 'u')
        GROUP BY c.conname, c.contype, cl.relname, rf.relname ORDER BY 1""").fetchall()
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
        SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'p08'
        AND indexname NOT LIKE '%pkey' AND indexname NOT LIKE '%key'"""):
        idx.setdefault(t, []).append(d.split(" USING btree ")[1])
    pk_cols = {t: [c["name"] for c in cs if "PK" in c["keys"]] for t, cs in cols.items()}
    return cols, fks, uniques, idx, pk_cols


def row_text(c, physical):
    keys = "/".join(k for k in ("PK", "FK", "UK") if k in c["keys"])
    tail = f"  {c['type']}{'' if c['null'] else ' NN'}" if physical else (" (O)" if c["null"] else "")
    return f"{keys + '  ' if keys else ''}{c['name']}{tail}"


def box_width(title, rows):
    return int(max(200, CW * max(len(r) for r in [title] + rows) + 42))


class Page:
    def __init__(self, name, title):
        self.page = ET.Element("diagram", name=name, id=name.replace(" ", "_"))
        model = ET.SubElement(self.page, "mxGraphModel", dx="1400", dy="900", grid="0", page="0",
                              background="#FFFFFF")
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.boxes, self.n = {}, 0
        t = ET.SubElement(self.root, "mxCell", id="title", value=escape(title), parent="1", vertex="1",
                          style="text;html=1;fontFamily=Arial;fontSize=18;fontStyle=1;align=left;verticalAlign=top;")
        ET.SubElement(t, "mxGeometry", x="40", y="10", width="1000", height="32", **{"as": "geometry"})

    def table(self, key, title, rows, x, y, notes=(), underline=()):
        w = box_width(title, list(rows) + list(notes))
        h = HEAD + ROW * (len(rows) + len(notes)) + (8 if notes else 0)
        cell = ET.SubElement(
            self.root, "mxCell", id=key, value=escape(title), parent="1", vertex="1",
            style="swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;"
                  "fillColor=#E6E6E6;strokeColor=#000000;strokeWidth=1.6;fontColor=#000000;"
                  "fontFamily=Arial;fontSize=12;collapsible=0;html=1;resizeParent=1;",
        )
        ET.SubElement(cell, "mxGeometry", x=f"{x:.0f}", y=f"{y:.0f}", width=f"{w}", height=f"{h}",
                      **{"as": "geometry"})
        for i, text in enumerate(list(rows) + list(notes)):
            note = i >= len(rows)
            style = (
                "text;align=left;verticalAlign=middle;spacingLeft=10;fontFamily=Arial;html=1;"
                + ("fontSize=9;fontStyle=2;fontColor=#444444;" if note else "fontSize=11;fontColor=#000000;")
                + ("fontStyle=4;" if i in underline else "")
            )
            r = ET.SubElement(self.root, "mxCell", id=f"{key}_{i}", value=escape(text), parent=key,
                              vertex="1", style=style)
            ET.SubElement(r, "mxGeometry", y=f"{HEAD + ROW * i + (8 if note else 0)}", width=f"{w}",
                          height=f"{ROW}", **{"as": "geometry"})
        self.boxes[key] = (x, y, w, h)
        return w, h

    def text(self, value, x, y, w, h, style=""):
        self.n += 1
        t = ET.SubElement(
            self.root, "mxCell", id=f"t{self.n}", value=value, parent="1", vertex="1",
            style="text;html=1;fontFamily=Arial;fontSize=11;align=left;verticalAlign=top;whiteSpace=wrap;" + style,
        )
        ET.SubElement(t, "mxGeometry", x=f"{x:.0f}", y=f"{y:.0f}", width=f"{w:.0f}", height=f"{h:.0f}",
                      **{"as": "geometry"})

    def edge(self, a, b, style, points, label="", exit=None, entry=None, label_pos=0):
        self.n += 1
        s = EDGE + style
        if exit:
            s += f"exitX={exit[0]};exitY={exit[1]:.4f};exitDx=0;exitDy=0;exitPerimeter=0;"
        if entry:
            s += f"entryX={entry[0]};entryY={entry[1]:.4f};entryDx=0;entryDy=0;entryPerimeter=0;"
        e = ET.SubElement(self.root, "mxCell", id=f"e{self.n}", value=escape(label), parent="1", edge="1",
                          source=a, target=b, style=s)
        g = ET.SubElement(e, "mxGeometry", x=f"{label_pos}", relative="1", **{"as": "geometry"})
        if points:
            arr = ET.SubElement(g, "Array", **{"as": "points"})
            for px, py in points:
                ET.SubElement(arr, "mxPoint", x=f"{px:.0f}", y=f"{py:.0f}")

    def row_y(self, key, i):
        _, y, _, h = self.boxes[key]
        return y + HEAD + ROW * i + ROW / 2, (HEAD + ROW * i + ROW / 2) / h


def er_style(fk, cols, pk_cols):
    nullable = any(c["null"] for c in cols[fk["table"]] if c["name"] in fk["cols"])
    identifying = set(fk["cols"]) <= set(pk_cols[fk["table"]])
    one_to_one = fk["table"] == "orders" and fk["ref"] == "customer"
    end_arrow = "ERmandOne" if one_to_one else "ERzeroToMany"
    return (
        f"startArrow={'ERzeroToOne' if nullable else 'ERmandOne'};endArrow={end_arrow};"
        f"startSize=12;endSize=12;" + ("" if identifying else "dashed=1;dashPattern=6 4;")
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

    # Left column: brazil_state, customer_account | Center: customer | Right: orders | Far-right: order_status
    x0 = 40
    x1 = x0 + max(W["brazil_state"], W["customer_account"]) + 150
    x2 = x1 + W["customer"] + 180
    x3 = x2 + W["orders"] + 160

    pos = {
        "customer_account": (x0, 70),
        "brazil_state": (x0, 70 + H["customer_account"] + GAP + 20),
        "customer": (x1, 100),
        "orders": (x2, 70),
        "order_status": (x3, 100),
    }
    for t in TABLES_3NF:
        page.table(t, t, rows[t], *pos[t], notes[t], under[t])

    bottom = max(pos[t][1] + H[t] for t in TABLES_3NF)
    legend_box(page, x0, bottom + 36)

    def idx_of(t, colname):
        return [c["name"] for c in cols[t]].index(colname)

    for fk in fks:
        if fk["table"] not in TABLES_3NF:
            continue
        child, parent = fk["table"], fk["ref"]
        style = er_style(fk, cols, pk_cols)
        lbl = VERB.get((parent, child), "") if not physical else ""
        ys, fs = page.row_y(parent, idx_of(parent, fk["ref_cols"][0]))
        yd, fd = page.row_y(child, idx_of(child, fk["cols"][0]))
        if parent in ("customer_account", "brazil_state") and child == "customer":
            mid = x0 + max(W["brazil_state"], W["customer_account"]) + (60 if parent == "customer_account" else 95)
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (1, fs), (0, fd), -0.3)
        elif parent == "customer" and child == "orders":
            mid = (x1 + W["customer"] + x2) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (1, fs), (0, fd), 0)
        elif parent == "order_status" and child == "orders":
            mid = (x2 + W["orders"] + x3) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (0, fs), (1, fd), 0)
    return page.page


def star_page(cols, fks, pk_cols, counts):
    page = Page("3 Star schema", "Star schema · fact_order (45,101 rows, one row per 2017 order)")
    rows = {t: [row_text(c, True) for c in cols[t]] for t in STAR}
    notes = {t: [f"{counts[t]:,} rows"] for t in STAR}
    W = {t: box_width(t, rows[t] + notes[t]) for t in STAR}
    H = {t: HEAD + ROW * (len(rows[t]) + 1) + 8 for t in STAR}

    left = ["dim_date", "dim_geography"]
    right = ["dim_status"]
    x1 = 40
    xc = x1 + max(W[t] for t in left) + 180
    xr = xc + W["fact_order"] + 180

    pos = {
        "dim_date": (x1, 70),
        "dim_geography": (x1, 70 + H["dim_date"] + GAP),
        "fact_order": (xc, 70),
        "dim_status": (xr, 110),
    }
    for t in STAR:
        page.table(t, t, rows[t], *pos[t], notes[t], {i for i, c in enumerate(cols[t]) if "PK" in c["keys"]})

    fy = 70 + H["fact_order"] + 28
    page.text(
        "<b>Grain</b>: one 2017 Olist order (order_id)<br>"
        "<b>Additive flags</b>: order_count, delivered_eval_flag, on_time_flag, late_flag, canceled_flag, unavailable_flag<br>"
        "<b>Semi-additive / durations</b>: lead_time_days, days_vs_estimate (NULL when delivered_eval_flag = 0)",
        xc, fy, W["fact_order"] + 60, 84, "strokeColor=#000000;dashed=1;spacing=8;",
    )

    fnames = [c["name"] for c in cols["fact_order"]]
    lanes_l = {"dim_date": x1 + max(W[t] for t in left) + 65, "dim_geography": x1 + max(W[t] for t in left) + 115}
    for fk in fks:
        if fk["table"] != "fact_order":
            continue
        ys, fs = page.row_y(fk["ref"], 0)
        yd, fd = page.row_y("fact_order", fnames.index(fk["cols"][0]))
        style = er_style(fk, cols, pk_cols)
        if fk["ref"] in left:
            mx = lanes_l[fk["ref"]]
            page.edge(fk["ref"], "fact_order", style, [(mx, ys), (mx, yd)], "", (1, fs), (0, fd))
        else:
            mx = (xc + W["fact_order"] + xr) / 2
            page.edge(fk["ref"], "fact_order", style, [(mx, ys), (mx, yd)], "", (0, fs), (1, fd))
    return page.page


def lineage_page():
    page = Page("4 Data lineage", "Data lineage · Olist 2017 source to marketplace operations decision")
    steps = [
        ("src", "Olist Kaggle Dataset", "CC BY-NC-SA 4.0 · v2"),
        ("raw", "Raw extract (private)", "99,441 orders + customers · SHA-256"),
        ("scope", "2017 scope + clean", "45,101 rows · ISO dates · anomaly flags"),
        ("stage", "PostgreSQL staging", "p08.stage + IBGE state_reference"),
        ("nf", "3NF model (5 tables)", "PK · FK · UK · CHECK · lossless"),
        ("star", "Star schema", "fact_order + 3 dimensions"),
        ("mart", "reporting_mart view", "1 row per order · 19 columns"),
        ("sheet", "Google Sheets", "02_CLEAN_DATA!A1:S45102 · 10 tabs · 14 QA"),
        ("looker", "Looker Studio", "1 page 1600x1000 · 5 KPIs · 5 visuals"),
        ("ins", "Operations review", "Q4 RJ spike & Nordeste SLA audit"),
    ]
    lanes = {
        "Source": ["src", "raw"],
        "Python (run.py)": ["scope"],
        "PostgreSQL 14 · schema p08": ["stage", "nf", "star", "mart"],
        "Consumption": ["sheet", "looker", "ins"],
    }
    info = {k: (t, d) for k, t, d in steps}
    bw = {k: int(max(220, CW * max(len(t), len(d)) + 44)) for k, (t, d) in info.items()}
    x, top, BH = 40, 70, 58
    where = {}
    for i, (lane, keys) in enumerate(lanes.items()):
        lw = max(bw[k] for k in keys) + 52
        lh = 46 + len(keys) * (BH + 42) + 12
        c = ET.SubElement(
            page.root, "mxCell", id=f"lane{i}", value=escape(lane), parent="1", vertex="1",
            style="swimlane;html=1;startSize=32;fontStyle=1;fontFamily=Arial;fontSize=12;"
                  "fillColor=#F2F2F2;strokeColor=#000000;dashed=1;collapsible=0;",
        )
        ET.SubElement(c, "mxGeometry", x=f"{x}", y=f"{top}", width=f"{lw}", height=f"{lh}", **{"as": "geometry"})
        for j, k in enumerate(keys):
            t, d = info[k]
            bx, by = x + (lw - bw[k]) / 2, top + 46 + j * (BH + 42)
            cell = ET.SubElement(
                page.root, "mxCell", id=k,
                value=f'<b>{escape(t)}</b><br><font style="font-size:10px">{escape(d)}</font>',
                parent="1", vertex="1",
                style="rounded=0;whiteSpace=wrap;html=1;fontFamily=Arial;fontSize=12;"
                      "strokeColor=#000000;strokeWidth=1.6;fillColor=#FFFFFF;",
            )
            ET.SubElement(cell, "mxGeometry", x=f"{bx:.0f}", y=f"{by:.0f}", width=f"{bw[k]}", height=f"{BH}",
                          **{"as": "geometry"})
            where[k] = (i, bx, by)
        x += lw + 90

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
        counts = {t: conn.execute(f"SELECT count(*) FROM p08.{t}").fetchone()[0] for t in TABLES_3NF + STAR}

    pages = [
        er_page("1 Logical ERD", "Logical ERD · Olist 2017 order fulfillment (3NF)",
                cols, fks, pk_cols, False, uniques, idx, counts),
        er_page("2 Physical ERD", "Physical ERD · PostgreSQL 14 schema p08",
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
