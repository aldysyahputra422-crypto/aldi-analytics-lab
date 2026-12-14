"""Render the Project 04 ERDs from live PostgreSQL metadata (schema p04).

Outputs: logical / physical / star / lineage as SVG + PNG (Graphviz) and one editable
model.drawio with a hand-tuned layout (fixed-lane connectors anchored to FK rows).
Run after `run.py --persist`."""
from html import escape
from pathlib import Path
import json
import subprocess
import xml.etree.ElementTree as ET

import psycopg

here = Path(__file__).resolve().parent
FONT = "Liberation Sans"
TABLES_3NF = [
    "buyer_type", "buyer", "procuring_entity",
    "procurement_category", "procurement_subcategory",
    "currency", "supplier",
    "procurement_process", "award", "award_supplier",
]
STAR = [
    "fact_award", "dim_date", "dim_buyer",
    "dim_procuring_entity", "dim_category", "dim_supplier",
]
VERB = {
    ("buyer_type", "buyer"): "classifies",
    ("buyer", "procurement_process"): "commissions",
    ("procuring_entity", "procurement_process"): "runs",
    ("procurement_category", "procurement_subcategory"): "subdivides",
    ("procurement_category", "procurement_process"): "categorizes",
    ("procurement_subcategory", "procurement_process"): "refines",
    ("procurement_process", "award"): "results in",
    ("currency", "award"): "denominates",
    ("award", "award_supplier"): "awards to",
    ("supplier", "award_supplier"): "wins",
}


def metadata(conn):
    cols = {}
    for t, c, typ, nullable in conn.execute("""
        SELECT table_name, column_name,
               CASE WHEN data_type = 'character' THEN 'char(' || character_maximum_length || ')'
                    WHEN data_type = 'numeric' AND numeric_precision IS NOT NULL
                         THEN 'numeric(' || numeric_precision || ',' || numeric_scale || ')'
                    ELSE data_type END,
               is_nullable = 'YES'
        FROM information_schema.columns
        WHERE table_schema = 'p04'
        ORDER BY table_name, ordinal_position"""):
        cols.setdefault(t, []).append({"name": c, "type": typ, "null": nullable, "keys": []})
    cons = conn.execute("""
        SELECT c.conname, c.contype, cl.relname, array_agg(a.attname ORDER BY k.ord),
               rf.relname, array_agg(af.attname ORDER BY k.ord)
        FROM pg_constraint c
        JOIN pg_class cl ON cl.oid = c.conrelid
        JOIN pg_namespace n ON n.oid = cl.relnamespace AND n.nspname = 'p04'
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
            fks.append({"table": table, "cols": columns, "ref": ref, "ref_cols": ref_cols})
        if kind == "u" and len(columns) > 1:
            uniques.setdefault(table, []).append(columns)
    idx = {}
    for t, name, d in conn.execute("""
        SELECT tablename, indexname, indexdef FROM pg_indexes
        WHERE schemaname = 'p04'
          AND indexname NOT LIKE '%pkey'
          AND indexname NOT LIKE '%key'"""):
        idx.setdefault(t, []).append(d.split(" USING btree ")[1])
    pk_cols = {t: [c["name"] for c in cs if "PK" in c["keys"]] for t, cs in cols.items()}
    return cols, fks, uniques, idx, pk_cols


def label(table, columns, physical, uniques=(), indexes=(), note=None):
    rows = [f'<TR><TD COLSPAN="3" BGCOLOR="#E6E6E6" ALIGN="CENTER"><B>{table}</B></TD></TR>']
    for c in columns:
        keys = " ".join(k for k in ("PK", "FK", "UK") if k in c["keys"])
        name = f"<U>{c['name']}</U>" if "PK" in c["keys"] else c["name"]
        if physical:
            nn = "" if c["null"] else " NN"
            kb = f"<B>{keys}</B>" if keys else " "
            rows.append(
                f'<TR><TD ALIGN="LEFT" WIDTH="36">{kb}</TD><TD ALIGN="LEFT">{name}</TD>'
                f'<TD ALIGN="LEFT"><FONT POINT-SIZE="9">{escape(c["type"])}{nn}</FONT></TD></TR>'
            )
        else:
            opt = " (O)" if c["null"] else ""
            kb = f"<B>{keys}</B>" if keys else " "
            rows.append(
                f'<TR><TD ALIGN="LEFT" WIDTH="36">{kb}</TD>'
                f'<TD ALIGN="LEFT" COLSPAN="2">{name}{opt}</TD></TR>'
            )
    extra = [f"UK ({', '.join(u)})" for u in uniques] + [f"IX {i}" for i in indexes]
    if note:
        extra.extend(note.split("|"))
    for e in extra:
        rows.append(f'<TR><TD COLSPAN="3" ALIGN="LEFT"><FONT POINT-SIZE="8.5"><I>{escape(e)}</I></FONT></TD></TR>')
    return '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="black">' + "".join(rows) + "</TABLE>>"


def edge_attrs(fk, cols, pk_cols, logical):
    nullable = any(c["null"] for c in cols[fk["table"]] if c["name"] in fk["cols"])
    identifying = set(fk["cols"]) <= set(pk_cols[fk["table"]])
    attrs = {
        "dir": "both",
        "arrowtail": "teeodot" if nullable else "teetee",
        "arrowhead": "crowodot",
        "style": "solid" if identifying else "dashed",
        "penwidth": "1.2",
        "arrowsize": "1.1",
    }
    attrs["label"] = VERB.get((fk["ref"], fk["table"]), "") if logical else ", ".join(fk["cols"])
    return attrs


def dot_source(title, nodes, edges, rankdir="LR", graph_extra=""):
    lines = [
        f'digraph G {{ graph [rankdir={rankdir}, splines=polyline, nodesep=0.6, ranksep=1.4, pad=0.4, '
        f'fontname="{FONT}", fontsize=16, labelloc=t, label=<<B>{escape(title)}</B>>, bgcolor=white {graph_extra}];',
        f'node [shape=plain, fontname="{FONT}", fontsize=10, color=black];',
        f'edge [fontname="{FONT}", fontsize=9, color=black];',
    ]
    for n, lab in nodes:
        lines.append(f'"{n}" [label={lab}];')
    for a, b, attrs in edges:
        attr = ", ".join(f'{k}="{v}"' for k, v in attrs.items())
        lines.append(f'"{a}" -> "{b}" [{attr}];')
    lines.append("}")
    return "\n".join(lines)


def legend():
    return (
        "legend",
        '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3">'
        '<TR><TD COLSPAN="2" BGCOLOR="#E6E6E6"><B>Notation (IE / Crow\'s Foot)</B></TD></TR>'
        '<TR><TD ALIGN="LEFT">||</TD><TD ALIGN="LEFT">exactly one (FK NOT NULL)</TD></TR>'
        '<TR><TD ALIGN="LEFT">|o</TD><TD ALIGN="LEFT">zero or one (FK nullable)</TD></TR>'
        '<TR><TD ALIGN="LEFT">o&lt;</TD><TD ALIGN="LEFT">zero or many</TD></TR>'
        '<TR><TD ALIGN="LEFT">solid</TD><TD ALIGN="LEFT">identifying (FK in PK)</TD></TR>'
        '<TR><TD ALIGN="LEFT">dashed</TD><TD ALIGN="LEFT">non-identifying</TD></TR>'
        '<TR><TD ALIGN="LEFT">(O)</TD><TD ALIGN="LEFT">optional attribute</TD></TR>'
        '<TR><TD ALIGN="LEFT">NN</TD><TD ALIGN="LEFT">NOT NULL</TD></TR></TABLE>>',
    )


def render(name, src):
    (here / f"{name}.dot").write_text(src)
    for fmt in ("svg", "png", "json"):
        args = ["dot", f"-T{fmt}", "-o", str(here / f"{name}.{fmt}")]
        if fmt == "png":
            args.insert(2, "-Gdpi=170")
        subprocess.run(args + [str(here / f"{name}.dot")], check=True)
    layout = json.loads((here / f"{name}.json").read_text())
    (here / f"{name}.json").unlink()
    (here / f"{name}.dot").unlink()
    return layout


def row_text(c, physical):
    keys = "/".join(k for k in ("PK", "FK", "UK") if k in c["keys"])
    tail = f"  {c['type']}{'' if c['null'] else ' NN'}" if physical else (" (O)" if c["null"] else "")
    return f"{keys + '  ' if keys else ''}{c['name']}{tail}"


# ------------------------------------------------------------------ draw.io (hand layout)
CW, ROW, HEAD, GAP = 6.9, 22, 28, 52
EDGE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jumpStyle=arc;jumpSize=10;html=1;"
    "strokeColor=#000000;strokeWidth=1.6;fontFamily=Arial;fontSize=10;fontColor=#000000;"
    "labelBackgroundColor=#FFFFFF;endFill=0;startFill=0;"
)


def box_width(title, rows):
    return int(max(185, CW * max(len(r) for r in [title] + rows) + 42))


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
            style="text;html=1;fontFamily=Arial;fontSize=18;fontStyle=1;align=left;verticalAlign=top;",
        )
        ET.SubElement(t, "mxGeometry", x="40", y="0", width="1100", height="30", **{"as": "geometry"})

    def table(self, key, title, rows, x, y, notes=(), underline=()):
        w = box_width(title, list(rows) + list(notes))
        h = HEAD + ROW * (len(rows) + len(notes)) + (6 if notes else 0)
        cell = ET.SubElement(
            self.root, "mxCell", id=key, value=escape(title), parent="1", vertex="1",
            style="swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=28;"
                  "fillColor=#E6E6E6;strokeColor=#000000;strokeWidth=1.5;fontColor=#000000;"
                  "fontFamily=Arial;fontSize=12;collapsible=0;html=1;resizeParent=1;",
        )
        ET.SubElement(cell, "mxGeometry", x=f"{x:.0f}", y=f"{y:.0f}", width=f"{w}", height=f"{h}",
                      **{"as": "geometry"})
        for i, text in enumerate(list(rows) + list(notes)):
            note = i >= len(rows)
            style = (
                "text;align=left;verticalAlign=middle;spacingLeft=8;fontFamily=Arial;html=1;"
                + ("fontSize=9;fontStyle=2;fontColor=#555555;" if note else "fontSize=11;fontColor=#000000;")
                + ("fontStyle=4;" if i in underline else "")
            )
            r = ET.SubElement(
                self.root, "mxCell", id=f"{key}_{i}", value=escape(text), parent=key, vertex="1", style=style
            )
            ET.SubElement(
                r, "mxGeometry", y=f"{HEAD + ROW * i + (6 if note else 0)}", width=f"{w}", height=f"{ROW}",
                **{"as": "geometry"},
            )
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
        e = ET.SubElement(
            self.root, "mxCell", id=f"e{self.n}", value=escape(label), parent="1", edge="1",
            source=a, target=b, style=s,
        )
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
    from itertools import permutations
    k = len(links)
    if k == 0:
        return
    lanes = [L + (R - L) * (i + 1) / (k + 1) for i in range(k)]
    best = None
    for perm in permutations(range(k)):
        paths = [
            (L, R, links[i][2], lanes[perm[i]], links[i][5]) if links[i][1]
            else (L, R, links[i][5], lanes[perm[i]], links[i][2])
            for i in range(k)
        ]
        c = crossings(paths)
        if best is None or c < best[0]:
            best = (c, perm)
            if c == 0:
                break
    for i, (src, src_left, yl, fs, dst, yr, fd, style, label) in enumerate(links):
        x = lanes[best[1][i]]
        if src_left:
            page.edge(src, dst, style, [(x, yl), (x, yr)], label, (1, fs), (0, fd), -0.35)
        else:
            page.edge(src, dst, style, [(x, yl), (x, yr)], label, (0, fs), (1, fd), -0.35)


def er_style(fk, cols, pk_cols):
    nullable = any(c["null"] for c in cols[fk["table"]] if c["name"] in fk["cols"])
    identifying = set(fk["cols"]) <= set(pk_cols[fk["table"]])
    end_arrow = "ERzeroToOne" if fk["table"] == "award" and fk["ref"] == "procurement_process" else "ERzeroToMany"
    return (
        f"startArrow={'ERzeroToOne' if nullable else 'ERmandOne'};endArrow={end_arrow};startSize=12;endSize=12;"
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
    H = {t: HEAD + ROW * (len(rows[t]) + len(notes[t])) + (6 if notes[t] else 0) for t in TABLES_3NF}

    col1 = ["buyer", "procuring_entity", "procurement_subcategory"]
    x0 = 40
    x1 = x0 + max(W["buyer_type"], W["procurement_category"]) + 110
    xc = x1 + max(W[t] for t in col1) + 220
    xr = xc + W["procurement_process"] + 150
    xr2 = xr + max(W["award"], W["award_supplier"]) + 140

    pos = {}
    y = 60
    for t in col1:
        pos[t] = (x1, y)
        y += H[t] + GAP
    bottom_left = y

    pos["buyer_type"] = (x0, pos["buyer"][1])
    gap_y = pos["procuring_entity"][1] + H["procuring_entity"] + GAP / 2
    pos["procurement_category"] = (x0, gap_y - HEAD - ROW / 2)
    pos["procurement_process"] = (xc, 60)
    pos["award"] = (xr, 60)
    pos["currency"] = (xr2, 60)
    pos["award_supplier"] = (xr, 60 + H["award"] + GAP + 20)
    pos["supplier"] = (xr2, pos["award_supplier"][1])

    for t in TABLES_3NF:
        page.table(t, t, rows[t], *pos[t], notes[t], under[t])

    bottom_right = max(pos["award_supplier"][1] + H["award_supplier"], pos["supplier"][1] + H["supplier"])
    legend_box(page, x0, max(bottom_left, 60 + H["procurement_process"], bottom_right) + 30)

    def idx_of(t, colname):
        return [c["name"] for c in cols[t]].index(colname)

    left = []
    for fk in fks:
        if fk["table"] not in TABLES_3NF:
            continue
        child, parent = fk["table"], fk["ref"]
        style = er_style(fk, cols, pk_cols)
        lbl = VERB.get((parent, child), "") if not physical else ""
        ys, fs = page.row_y(parent, idx_of(parent, fk["ref_cols"][0]))
        yd, fd = page.row_y(child, idx_of(child, fk["cols"][0]))

        if child == "procurement_process":
            left.append((parent, True, ys, fs, child, yd, fd, style, lbl))
        elif parent == "buyer_type" and child == "buyer":
            mid = (pos["buyer_type"][0] + W["buyer_type"] + x1) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (1, fs), (0, fd), 0)
        elif parent == "procurement_category" and child == "procurement_subcategory":
            cx = pos["procurement_category"][0] + W["procurement_category"] / 2
            page.edge(parent, child, style, [(cx, yd)], lbl, (0.5, 1), (0, fd), 0.3)
        elif parent == "procurement_process" and child == "award":
            mid = (xc + W["procurement_process"] + xr) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (1, fs), (0, fd), 0)
        elif parent == "currency" and child == "award":
            mid = (xr + W["award"] + xr2) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (0, fs), (1, fd), 0)
        elif parent == "award" and child == "award_supplier":
            cx = xr + W["award"] / 2
            page.edge(parent, child, style, [(cx, pos["award"][1] + H["award"] + 30)], lbl, (0.5, 1), (0.5, 0), 0)
        elif parent == "supplier" and child == "award_supplier":
            mid = (xr + W["award_supplier"] + xr2) / 2
            page.edge(parent, child, style, [(mid, ys), (mid, yd)], lbl, (0, fs), (1, fd), 0)

    route_gap(page, left, x1 + max(W[t] for t in col1), xc)
    return page.page


def star_page(cols, fks, pk_cols, counts):
    page = Page("3 Star schema", "Star schema · fact_award (19,594 rows, one row per awarded goods/services process)")
    rows = {t: [row_text(c, True) for c in cols[t]] for t in STAR}
    notes = {t: [f"{counts[t]:,} rows"] for t in STAR}
    W = {t: box_width(t, rows[t] + notes[t]) for t in STAR}
    H = {t: HEAD + ROW * (len(rows[t]) + 1) + 6 for t in STAR}

    left = ["dim_date", "dim_buyer", "dim_procuring_entity"]
    right = ["dim_category", "dim_supplier"]
    x1 = 40
    xc = x1 + max(W[t] for t in left) + 220
    xr = xc + W["fact_award"] + 220

    pos, y = {}, 60
    for t in left:
        pos[t] = (x1, y)
        y += H[t] + GAP
    y = 60
    for t in right:
        pos[t] = (xr, y)
        y += H[t] + GAP
    pos["fact_award"] = (xc, 60)

    for t in STAR:
        page.table(t, t, rows[t], *pos[t], notes[t], {i for i, c in enumerate(cols[t]) if "PK" in c["keys"]})

    fy = 60 + H["fact_award"] + 30
    page.text(
        "<b>Grain</b>: one awarded goods/services process (ocid)<br>"
        "<b>Measures</b>: award_value_idr, tender_min_value_idr, award_to_min_ratio, supplier_count, days_pub_to_award<br>"
        "<b>Flags</b>: eligible_concentration_flag, multi_supplier_flag, missing_buyer_flag, placeholder_pub_date_flag<br>"
        "<b>Note</b>: supplier_key=0 ('MULTI') for 1 multi-supplier award and buyer_key=0 ('Tidak tercatat') for 3 rows without buyer_id (all 4 excluded from HHI denominator)",
        xc, fy, W["fact_award"] + 80, 125, "strokeColor=#000000;dashed=1;spacing=8;",
    )

    links_l, links_r = [], []
    names = [c["name"] for c in cols["fact_award"]]
    for fk in fks:
        if fk["table"] != "fact_award":
            continue
        ys, fs = page.row_y(fk["ref"], 0)
        yd, fd = page.row_y("fact_award", names.index(fk["cols"][0]))
        item = (fk["ref"], fk["ref"] in left, ys, fs, "fact_award", yd, fd, er_style(fk, cols, pk_cols), "")
        (links_l if fk["ref"] in left else links_r).append(item)
    route_gap(page, links_l, x1 + max(W[t] for t in left), xc)
    route_gap(page, links_r, xc + W["fact_award"], xr)
    return page.page


def lineage_page(steps, lanes):
    page = Page("4 Data lineage", "Data lineage · ICW/OCP OCDS 2023 to buyer concentration decision")
    info = {k: (t.replace(chr(10), " "), d) for k, t, d in steps}
    bw = {k: int(max(210, CW * max(len(t), len(d)) + 44)) for k, (t, d) in info.items()}
    x, top, BH = 40, 70, 58
    where = {}
    for i, (lane, keys) in enumerate(lanes.items()):
        lw = max(bw[k] for k in keys) + 50
        lh = 44 + len(keys) * (BH + 40) + 10
        c = ET.SubElement(
            page.root, "mxCell", id=f"lane{i}", value=escape(lane), parent="1", vertex="1",
            style="swimlane;html=1;startSize=30;fontStyle=1;fontFamily=Arial;fontSize=12;"
                  "fillColor=#F2F2F2;strokeColor=#000000;dashed=1;collapsible=0;",
        )
        ET.SubElement(c, "mxGeometry", x=f"{x}", y=f"{top}", width=f"{lw}", height=f"{lh}", **{"as": "geometry"})
        for j, k in enumerate(keys):
            t, d = info[k]
            bx, by = x + (lw - bw[k]) / 2, top + 44 + j * (BH + 40)
            cell = ET.SubElement(
                page.root, "mxCell", id=k,
                value=f'<b>{escape(t)}</b><br><font style="font-size:10px">{escape(d)}</font>',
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
        counts = {t: conn.execute(f"SELECT count(*) FROM p04.{t}").fetchone()[0] for t in TABLES_3NF + STAR}

    pages = []
    rel = [f for f in fks if f["table"] in TABLES_3NF]

    nodes = [(t, label(t, cols[t], False)) for t in TABLES_3NF] + [legend()]
    edges = [(f["ref"], f["table"], edge_attrs(f, cols, pk_cols, True)) for f in rel]
    render("logical", dot_source("Logical ERD · ICW/OCP OCDS 2023 goods & services (3NF)", nodes, edges))
    pages.append(er_page("1 Logical ERD", "Logical ERD · ICW/OCP OCDS 2023 goods & services (3NF)",
                         cols, fks, pk_cols, False, uniques, idx, counts))

    nodes = [(t, label(t, cols[t], True, uniques.get(t, []), idx.get(t, []), f"{counts[t]:,} rows"))
             for t in TABLES_3NF] + [legend()]
    edges = [(f["ref"], f["table"], edge_attrs(f, cols, pk_cols, False)) for f in rel]
    render("physical", dot_source("Physical ERD · PostgreSQL 14 schema p04", nodes, edges))
    pages.append(er_page("2 Physical ERD", "Physical ERD · PostgreSQL 14 schema p04",
                         cols, fks, pk_cols, True, uniques, idx, counts))

    star_rel = [f for f in fks if f["table"] == "fact_award"]
    measures = (
        "GRAIN: one awarded goods/services process (ocid)|"
        "MEASURES: award_value_idr, tender_min_value_idr, award_to_min_ratio,|"
        "supplier_count, days_pub_to_award|"
        "FLAGS: eligible_concentration_flag, multi_supplier_flag, placeholder_pub_date_flag|"
        "19,594 rows"
    )
    nodes = [(t, label(t, cols[t], True, note=(measures if t == "fact_award" else None) or f"{counts[t]:,} rows"))
             for t in STAR]
    edges = [(f["ref"], f["table"], edge_attrs(f, cols, pk_cols, False)) for f in star_rel]
    render("star", dot_source("Star schema · fact_award (19,594 rows)", nodes, edges,
                              graph_extra=', splines=spline, layout=neato, overlap=false, sep="+30"'))
    pages.append(star_page(cols, fks, pk_cols, counts))

    steps = [
        ("src", "ICW / OCP OCDS\nPublication 101", "2023.csv.tar.gz · ODbL 1.0"),
        ("raw", "Raw archive", "133,846 main · 75,619 awards · SHA-256"),
        ("pub", "Public raw layer", "19,594 goods/services · SUP-00001..06654"),
        ("clean", "Clean CSV + log", "FD buyer_name · 1970→NULL · ISO dates"),
        ("stage", "PostgreSQL staging", "19,594 rows · unique ocid & award_id"),
        ("nf", "3NF model (10 tables)", "PK · FK · UK · CHECK · lossless"),
        ("star", "Star schema", "fact_award + 5 dimensions"),
        ("mart", "reporting_mart view", "1 row per award · 22 columns"),
        ("sheet", "Google Sheets", "02_CLEAN_DATA = mart · 10 tabs · QA OK"),
        ("looker", "Looker Studio", "reads 02_CLEAN_DATA · 1 page 1600×1000"),
        ("ins", "Management insights", "buyer concentration & HHI review"),
    ]
    lanes = {
        "Source": ["src", "raw"],
        "Python (run.py)": ["pub", "clean"],
        "PostgreSQL 14 · schema p04": ["stage", "nf", "star", "mart"],
        "Consumption": ["sheet", "looker", "ins"],
    }
    box = {
        k: f'<<TABLE BORDER="1" CELLBORDER="0" CELLPADDING="5" BGCOLOR="white">'
           f'<TR><TD><B>{escape(t).replace(chr(10), "<BR/>")}</B></TD></TR>'
           f'<TR><TD><FONT POINT-SIZE="9">{escape(d)}</FONT></TD></TR></TABLE>>'
        for k, t, d in steps
    }
    src = [
        f'digraph G {{ graph [rankdir=TB, splines=polyline, nodesep=0.35, ranksep=0.55, pad=0.4, '
        f'fontname="{FONT}", fontsize=16, labelloc=t, label=<<B>Data lineage · source to decision</B>>, newrank=true];',
        f'node [shape=plain, fontname="{FONT}", fontsize=10]; edge [color=black, penwidth=1.2, arrowsize=0.8];',
    ]
    for i, (lane, keys) in enumerate(lanes.items()):
        src.append(
            f'subgraph cluster_{i} {{ label=<<B>{escape(lane)}</B>>; fontname="{FONT}"; fontsize=11; '
            'style=dashed; color=black; margin=14;'
        )
        src += [f'"{k}" [label={box[k]}];' for k in keys]
        src.append("{rank=same; " + " ".join(f'"{k}";' for k in keys) + "}")
        src.append("}")
    edges = [(a[0], b[0], {}) for a, b in zip(steps, steps[1:])]
    src += [f'"{a}" -> "{b}";' for a, b, _ in edges]
    src.append("}")
    render("lineage", "\n".join(src))
    pages.append(lineage_page(steps, lanes))

    mxfile = ET.Element("mxfile", host="build.py")
    mxfile.extend(pages)
    ET.indent(mxfile)
    (here / "model.drawio").write_text(ET.tostring(mxfile, encoding="unicode"))
    print("pages:", [p.get("name") for p in pages], "fks:", len(fks))


if __name__ == "__main__":
    main()
