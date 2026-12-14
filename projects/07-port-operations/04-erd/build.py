"""Render the Project 07 ERDs from live PostgreSQL metadata (schema p07).

Outputs: one editable model.drawio with 4 pages (Logical ERD, Physical ERD, Star schema, Data lineage)
plus Graphviz fallback renders. Run export.sh to render published PNG/SVG via draw.io desktop CLI."""
from html import escape
from itertools import permutations
from pathlib import Path
import xml.etree.ElementTree as ET

import psycopg

here = Path(__file__).resolve().parent
TABLES_3NF = ["region", "economy", "cargo_segment", "commercial_market", "period",
              "missing_status", "port_call_observation"]
STAR = ["fact_port_call", "dim_period", "dim_economy", "dim_market", "dim_missing_status"]
VERB = {
    ("region", "economy"): "groups",
    ("cargo_segment", "commercial_market"): "classifies",
    ("period", "port_call_observation"): "dates",
    ("economy", "port_call_observation"): "locates",
    ("commercial_market", "port_call_observation"): "categorises",
    ("missing_status", "port_call_observation"): "explains gap",
}


def metadata(conn):
    cols = {}
    for t, c, typ, nullable in conn.execute("""
        SELECT table_name, column_name,
               CASE WHEN data_type = 'character' THEN 'char(' || character_maximum_length || ')'
                    WHEN data_type = 'numeric' THEN 'numeric(' || numeric_precision || ',' || numeric_scale || ')'
                    ELSE data_type END,
               is_nullable = 'YES'
        FROM information_schema.columns
        WHERE table_schema = 'p07'
        ORDER BY table_name, ordinal_position"""):
        cols.setdefault(t, []).append({"name": c, "type": typ, "null": nullable, "keys": []})

    cons = conn.execute("""
        SELECT c.conname, c.contype, cl.relname, array_agg(a.attname ORDER BY k.ord),
               rf.relname, array_agg(af.attname ORDER BY k.ord)
        FROM pg_constraint c
        JOIN pg_class cl ON cl.oid = c.conrelid
        JOIN pg_namespace n ON n.oid = cl.relnamespace AND n.nspname = 'p07'
        CROSS JOIN LATERAL unnest(c.conkey) WITH ORDINALITY AS k(attnum, ord)
        JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum
        LEFT JOIN pg_class rf ON rf.oid = c.confrelid
        LEFT JOIN pg_attribute af ON af.attrelid = c.confrelid AND af.attnum = c.confkey[k.ord]
        WHERE c.contype IN ('p', 'f', 'u')
        GROUP BY c.conname, c.contype, cl.relname, rf.relname
        ORDER BY 1""").fetchall()

    fks, uniques = [], {}
    for name, kind, table, columns, ref, ref_cols in cons:
        tag = {"p": "PK", "f": "FK", "u": "UK"}[kind]
        for col in cols[table]:
            if col["name"] in columns and tag not in col["keys"]:
                if tag == "UK" and len(columns) > 1:
                    continue
                col["keys"].append(tag)
        if kind == "f":
            fks.append({"name": name, "table": table, "cols": columns, "ref": ref, "ref_cols": ref_cols})
        if kind == "u" and len(columns) > 1:
            uniques.setdefault(table, []).append(columns)

    idx = {}
    for t, name, d in conn.execute("""
        SELECT tablename, indexname, indexdef
        FROM pg_indexes
        WHERE schemaname = 'p07'
          AND indexname NOT LIKE '%pkey'
          AND indexname NOT LIKE '%key'"""):
        idx.setdefault(t, []).append(d.split(" USING btree ")[1])

    pk_cols = {t: [c["name"] for c in cs if "PK" in c["keys"]] for t, cs in cols.items()}
    return cols, fks, uniques, idx, pk_cols


def row_text(c, physical):
    keys = "/".join(k for k in ("PK", "FK", "UK") if k in c["keys"])
    tail = f"  {c['type']}{'' if c['null'] else ' NN'}" if physical else (" (O)" if c["null"] else "")
    return f"{keys + '  ' if keys else ''}{c['name']}{tail}"


CW, ROW, HEAD, GAP = 7.2, 22, 28, 56
EDGE = ("edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jumpStyle=arc;jumpSize=10;html=1;"
        "strokeColor=#000000;strokeWidth=1.5;fontFamily=Arial;fontSize=10;fontColor=#000000;"
        "labelBackgroundColor=#FFFFFF;endFill=0;startFill=0;")


def box_width(title, rows):
    return int(max(200, CW * max(len(r) for r in [title] + list(rows)) + 44))


class Page:
    def __init__(self, name, title):
        self.page = ET.Element("diagram", name=name, id=name.replace(" ", "_"))
        model = ET.SubElement(self.page, "mxGraphModel", dx="1600", dy="1000", grid="0", page="0",
                              background="#FFFFFF")
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.boxes, self.n = {}, 0
        t = ET.SubElement(self.root, "mxCell", id="title", value=escape(title), parent="1", vertex="1",
                          style="text;html=1;fontFamily=Arial;fontSize=18;fontStyle=1;align=left;verticalAlign=top;")
        ET.SubElement(t, "mxGeometry", x="40", y="0", width="1050", height="32", **{"as": "geometry"})

    def table(self, key, title, rows, x, y, notes=(), underline=()):
        w = box_width(title, list(rows) + list(notes))
        h = HEAD + ROW * (len(rows) + len(notes)) + (6 if notes else 0)
        cell = ET.SubElement(self.root, "mxCell", id=key, value=escape(title), parent="1", vertex="1",
                             style="swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=28;"
                                   "fillColor=#E6E6E6;strokeColor=#000000;strokeWidth=1.5;fontColor=#000000;"
                                   "fontFamily=Arial;fontSize=12;collapsible=0;html=1;resizeParent=1;")
        ET.SubElement(cell, "mxGeometry", x=f"{x:.0f}", y=f"{y:.0f}", width=f"{w}", height=f"{h}",
                      **{"as": "geometry"})
        for i, text in enumerate(list(rows) + list(notes)):
            note = i >= len(rows)
            style = ("text;align=left;verticalAlign=middle;spacingLeft=8;fontFamily=Arial;html=1;"
                     + ("fontSize=9;fontStyle=2;fontColor=#555555;" if note else "fontSize=11;fontColor=#000000;")
                     + ("fontStyle=4;" if i in underline else ""))
            r = ET.SubElement(self.root, "mxCell", id=f"{key}_{i}", value=escape(text), parent=key,
                              vertex="1", style=style)
            ET.SubElement(r, "mxGeometry", y=f"{HEAD + ROW * i + (6 if note else 0)}", width=f"{w}",
                          height=f"{ROW}", **{"as": "geometry"})
        self.boxes[key] = (x, y, w, h)
        return w, h

    def text(self, value, x, y, w, h, style=""):
        self.n += 1
        t = ET.SubElement(self.root, "mxCell", id=f"t{self.n}", value=value, parent="1", vertex="1",
                          style="text;html=1;fontFamily=Arial;fontSize=11;align=left;verticalAlign=top;"
                                "whiteSpace=wrap;" + style)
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
        x, y, w, h = self.boxes[key]
        return y + HEAD + ROW * i + ROW / 2, (HEAD + ROW * i + ROW / 2) / h


def crossings(paths):
    def segs(L, R, yl, x, yr):
        return [("h", yl, min(L, x), max(L, x)), ("v", x, min(yl, yr), max(yl, yr)), ("h", yr, min(x, R), max(x, R))]
    n = 0
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            for a in segs(*paths[i]):
                for b in segs(*paths[j]):
                    if a[0] == b[0]:
                        continue
                    h, v = (a, b) if a[0] == "h" else (b, a)
                    if h[2] < v[1] < h[3] and v[2] < h[1] < v[3]:
                        n += 1
    return n


def route_gap(page, links, L, R):
    k = len(links)
    if k == 0:
        return
    lanes = [L + (R - L) * (i + 1) / (k + 1) for i in range(k)]
    best = None
    for perm in permutations(range(k)):
        paths = [(L, R, links[i][2], lanes[perm[i]], links[i][5]) if links[i][1]
                 else (L, R, links[i][5], lanes[perm[i]], links[i][2]) for i in range(k)]
        c = crossings(paths)
        if best is None or c < best[0]:
            best = (c, perm)
            if c == 0:
                break
    for i, (src, src_left, yl, fs, dst, yr, fd, style, label) in enumerate(links):
        x = lanes[best[1][i]]
        lpos = 0.55 if not src_left else -0.55
        if src_left:
            page.edge(src, dst, style, [(x, yl), (x, yr)], label, (1, fs), (0, fd), lpos)
        else:
            page.edge(src, dst, style, [(x, yl), (x, yr)], label, (0, fs), (1, fd), lpos)


def er_style(fk, cols, pk_cols):
    nullable = any(c["null"] for c in cols[fk["table"]] if c["name"] in fk["cols"])
    identifying = set(fk["cols"]) <= set(pk_cols[fk["table"]])
    return ((f"startArrow={'ERzeroToOne' if nullable else 'ERmandOne'};endArrow=ERzeroToMany;startSize=12;endSize=12;")
            + ("" if identifying else "dashed=1;dashPattern=6 4;"))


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
        t: ([f"UK ({', '.join(u)})" for u in uniques.get(t, [])]
            + [f"IX {i}" for i in idx.get(t, [])]
            + [f"{counts[t]:,} rows"]) if physical else []
        for t in TABLES_3NF
    }
    under = {t: {i for i, c in enumerate(cols[t]) if "PK" in c["keys"]} for t in TABLES_3NF}
    W = {t: box_width(t, rows[t] + notes[t]) for t in TABLES_3NF}
    H = {t: HEAD + ROW * (len(rows[t]) + len(notes[t])) + (6 if notes[t] else 0) for t in TABLES_3NF}

    x0 = 40
    x1 = x0 + max(W["region"], W["cargo_segment"]) + 110
    xc = x1 + max(W["period"], W["economy"], W["commercial_market"]) + 220
    xr = xc + W["port_call_observation"] + 210

    pos = {}
    pos["period"] = (x1, 60)
    pos["economy"] = (x1, 60 + H["period"] + GAP)
    pos["commercial_market"] = (x1, pos["economy"][1] + H["economy"] + GAP)
    pos["region"] = (x0, pos["economy"][1])
    pos["cargo_segment"] = (x0, pos["commercial_market"][1])
    pos["port_call_observation"] = (xc, 60)
    pos["missing_status"] = (xr, 140)

    for t in TABLES_3NF:
        page.table(t, t, rows[t], *pos[t], notes[t], under[t])

    bottom_y = max(pos[t][1] + H[t] for t in TABLES_3NF)
    legend_box(page, xr, 140 + H["missing_status"] + GAP)

    def idx_of(t, colname):
        return [c["name"] for c in cols[t]].index(colname)

    left_links, right_links = [], []
    for fk in fks:
        if fk["table"] not in TABLES_3NF:
            continue
        child, parent = fk["table"], fk["ref"]
        style = er_style(fk, cols, pk_cols)
        if not physical:
            lbl = VERB.get((parent, child), "")
            if parent == "missing_status":
                lbl = "calls gap" if fk["cols"][0].startswith("calls") else "days gap"
        else:
            lbl = ""
        ys, fs = page.row_y(parent, idx_of(parent, fk["ref_cols"][0]))
        if parent == "missing_status":
            delta = -5 if fk["cols"][0].startswith("calls") else 5
            ys += delta
            fs = (ys - pos[parent][1]) / H[parent]
        yd, fd = page.row_y(child, idx_of(child, fk["cols"][0]))
        if child == "port_call_observation" and parent in ("period", "economy", "commercial_market"):
            left_links.append((parent, True, ys, fs, child, yd, fd, style, lbl))
        elif child == "port_call_observation" and parent == "missing_status":
            right_links.append((parent, False, ys, fs, child, yd, fd, style, lbl))
        else:
            mid = (pos[parent][0] + W[parent] + x1) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (1, fs), (0, fd), 0)

    route_gap(page, left_links, x1 + max(W["period"], W["economy"], W["commercial_market"]), xc)
    route_gap(page, right_links, xc + W["port_call_observation"], xr)
    return page.page


def star_page(cols, fks, pk_cols, counts):
    page = Page("3 Star schema", "Star schema · fact_port_call (2,388 rows, grain: period × economy × market)")
    rows = {t: [row_text(c, True) for c in cols[t]] for t in STAR}
    notes = {t: [f"{counts[t]:,} rows"] for t in STAR}
    W = {t: box_width(t, rows[t] + notes[t]) for t in STAR}
    H = {t: HEAD + ROW * (len(rows[t]) + 1) + 6 for t in STAR}

    left = ["dim_period", "dim_economy", "dim_market"]
    right = ["dim_missing_status"]
    x1 = 40
    xc = x1 + max(W[t] for t in left) + 230
    xr = xc + W["fact_port_call"] + 230

    pos, y = {}, 60
    for t in left:
        pos[t] = (x1, y)
        y += H[t] + GAP
    pos["fact_port_call"] = (xc, 60)
    pos["dim_missing_status"] = (xr, 120)

    for t in STAR:
        page.table(t, t, rows[t], *pos[t], notes[t], {i for i, c in enumerate(cols[t]) if "PK" in c["keys"]})

    page.text(
        "<b>Grain</b>: one semester × economy × commercial market (2,388 rows)<br>"
        "<b>Additive measure</b>: calls (filter is_world_flag=0 &amp; is_all_ships_flag=0)<br>"
        "<b>Non-additive measures</b>: median_days, median_hours (read on source grain only)<br>"
        "<b>Vessel metrics</b>: avg_age_years, avg/max GT, DWT, TEU",
        xr, 120 + H["dim_missing_status"] + 40, 360, 125,
        "strokeColor=#000000;dashed=1;spacing=8;",
    )

    links_l, links_r = [], []
    fnames = [c["name"] for c in cols["fact_port_call"]]
    for fk in fks:
        if fk["table"] != "fact_port_call":
            continue
        ys, fs = page.row_y(fk["ref"], 0)
        if fk["ref"] == "dim_missing_status":
            delta = -5 if fk["cols"][0].startswith("calls") else 5
            ys += delta
            fs = (ys - pos[fk["ref"]][1]) / H[fk["ref"]]
        yd, fd = page.row_y("fact_port_call", fnames.index(fk["cols"][0]))
        item = (fk["ref"], fk["ref"] in left, ys, fs, "fact_port_call", yd, fd, er_style(fk, cols, pk_cols), "")
        (links_l if fk["ref"] in left else links_r).append(item)

    route_gap(page, links_l, x1 + max(W[t] for t in left), xc)
    route_gap(page, links_r, xc + W["fact_port_call"], xr)
    return page.page


def lineage_page():
    steps = [
        ("src", "UNCTADstat API", "US.PortCalls_S + Arrivals_S · CC BY 3.0 IGO"),
        ("raw", "Raw 7z extracts", "2,388 + 9,300 rows · SHA-256 verified"),
        ("pub", "Public raw layer", "1-to-1 join · 2,388 × 17 · empty Footnotes dropped"),
        ("clean", "Clean CSV", "Period split · Ro-Ro label fixed · NULL preserved"),
        ("stage", "PostgreSQL staging", "composite PK (period, economy, market)"),
        ("nf", "3NF model (7 tables)", "PK · FK · UK · CHECK · lossless EXCEPT ALL"),
        ("star", "Star schema", "fact_port_call + 4 dimensions"),
        ("mart", "reporting_mart view", "2,388 rows × 31 cols · YoY · hours · flags"),
        ("sheet", "Google Sheets", "10 tabs · 02_CLEAN_DATA · 15 QA checks"),
        ("looker", "Looker Studio", "1-page 1600×1000 · reads 02_CLEAN_DATA"),
        ("ins", "Network planning insights", "Dry bulk & liquid bulk pressure vs peers"),
    ]
    lanes = {
        "Source": ["src", "raw"],
        "Python (run.py)": ["pub", "clean"],
        "PostgreSQL 14 · schema p07": ["stage", "nf", "star", "mart"],
        "Consumption": ["sheet", "looker", "ins"],
    }
    page = Page("4 Data lineage", "Data lineage · UNCTADstat source to network planning decision")
    info = {k: (t, d) for k, t, d in steps}
    bw = {k: int(max(220, CW * max(len(t), len(d)) + 44)) for k, (t, d) in info.items()}
    x, top, BH = 40, 70, 58
    where = {}
    for i, (lane, keys) in enumerate(lanes.items()):
        lw = max(bw[k] for k in keys) + 48
        lh = 48 + len(keys) * (BH + 38) + 12
        c = ET.SubElement(page.root, "mxCell", id=f"lane{i}", value=escape(lane), parent="1", vertex="1",
                          style="swimlane;html=1;startSize=30;fontStyle=1;fontFamily=Arial;fontSize=12;"
                                "fillColor=#F2F2F2;strokeColor=#000000;dashed=1;collapsible=0;")
        ET.SubElement(c, "mxGeometry", x=f"{x}", y=f"{top}", width=f"{lw}", height=f"{lh}", **{"as": "geometry"})
        for j, k in enumerate(keys):
            t, d = info[k]
            bx, by = x + (lw - bw[k]) / 2, top + 46 + j * (BH + 38)
            cell = ET.SubElement(
                page.root, "mxCell", id=k,
                value=f"<b>{escape(t)}</b><br><font style=\"font-size:10px\">{escape(d)}</font>",
                parent="1", vertex="1",
                style="rounded=0;whiteSpace=wrap;html=1;fontFamily=Arial;fontSize=12;"
                      "strokeColor=#000000;strokeWidth=1.5;fillColor=#FFFFFF;",
            )
            ET.SubElement(cell, "mxGeometry", x=f"{bx:.0f}", y=f"{by:.0f}", width=f"{bw[k]}", height=f"{BH}",
                          **{"as": "geometry"})
            where[k] = (i, bx, by)
        x += lw + 85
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
        counts = {t: conn.execute(f"SELECT count(*) FROM p07.{t}").fetchone()[0] for t in TABLES_3NF + STAR}

    pages = [
        er_page("1 Logical ERD", "Logical ERD · UNCTADstat Port Calls 2018–2023 (3NF)",
                cols, fks, pk_cols, False, uniques, idx, counts),
        er_page("2 Physical ERD", "Physical ERD · PostgreSQL 14 schema p07",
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
