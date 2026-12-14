"""Render the Project 09 ERDs from live PostgreSQL metadata (schema p09).

Outputs: logical / physical / star / lineage as SVG + PNG (Graphviz) and one editable
model.drawio whose pages reuse the Graphviz layout. Run after `run.py --persist`."""
from html import escape
from pathlib import Path
import json
import subprocess
import xml.etree.ElementTree as ET

import psycopg

here = Path(__file__).resolve().parent
FONT = "Liberation Sans"
TABLES_3NF = ["product", "sub_product", "issue", "sub_issue", "company", "state", "channel",
              "company_response", "public_response", "tag", "complaint", "complaint_tag"]
STAR = ["fact_complaint", "dim_date", "dim_product", "dim_issue", "dim_company", "dim_geography",
        "dim_channel", "dim_response"]
VERB = {("product", "sub_product"): "classifies", ("issue", "sub_issue"): "details",
        ("sub_product", "complaint"): "is subject of", ("issue", "complaint"): "categorises",
        ("sub_issue", "complaint"): "refines", ("company", "complaint"): "receives",
        ("state", "complaint"): "locates", ("channel", "complaint"): "submits",
        ("company_response", "complaint"): "closes", ("public_response", "complaint"): "comments on",
        ("complaint", "complaint_tag"): "has", ("tag", "complaint_tag"): "labels"}


def metadata(conn):
    cols = {}
    for t, c, typ, nullable in conn.execute("""
        SELECT table_name, column_name,
               CASE WHEN data_type = 'character' THEN 'char(' || character_maximum_length || ')'
                    ELSE data_type END, is_nullable = 'YES'
        FROM information_schema.columns WHERE table_schema = 'p09' ORDER BY table_name, ordinal_position"""):
        cols.setdefault(t, []).append({"name": c, "type": typ, "null": nullable, "keys": []})
    cons = conn.execute("""
        SELECT c.conname, c.contype, cl.relname, array_agg(a.attname ORDER BY k.ord),
               rf.relname, array_agg(af.attname ORDER BY k.ord)
        FROM pg_constraint c JOIN pg_class cl ON cl.oid = c.conrelid
        JOIN pg_namespace n ON n.oid = cl.relnamespace AND n.nspname = 'p09'
        CROSS JOIN LATERAL unnest(c.conkey) WITH ORDINALITY AS k(attnum, ord)
        JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum
        LEFT JOIN pg_class rf ON rf.oid = c.confrelid
        LEFT JOIN pg_attribute af ON af.attrelid = c.confrelid AND af.attnum = c.confkey[k.ord]
        WHERE c.contype IN ('p', 'f', 'u')
        GROUP BY c.conname, c.contype, cl.relname, rf.relname ORDER BY 1""").fetchall()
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
        SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'p09'
        AND indexname NOT LIKE '%pkey' AND indexname NOT LIKE '%key'"""):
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
            rows.append(f'<TR><TD ALIGN="LEFT" WIDTH="34">{kb}</TD><TD ALIGN="LEFT">{name}</TD>'
                        f'<TD ALIGN="LEFT"><FONT POINT-SIZE="9">{escape(c["type"])}{nn}</FONT></TD></TR>')
        else:
            opt = " (O)" if c["null"] else ""
            kb = f"<B>{keys}</B>" if keys else " "
            rows.append(f'<TR><TD ALIGN="LEFT" WIDTH="34">{kb}</TD>'
                        f'<TD ALIGN="LEFT" COLSPAN="2">{name}{opt}</TD></TR>')
    extra = [f"UK ({', '.join(u)})" for u in uniques] + [f"IX {i}" for i in indexes]
    if note:
        extra.extend(note.split("|"))
    for e in extra:
        rows.append(f'<TR><TD COLSPAN="3" ALIGN="LEFT"><FONT POINT-SIZE="8.5"><I>{escape(e)}</I></FONT></TD></TR>')
    return "<<TABLE BORDER=\"1\" CELLBORDER=\"0\" CELLSPACING=\"0\" CELLPADDING=\"3\" COLOR=\"black\">" + "".join(rows) + "</TABLE>>"


def edge_attrs(fk, cols, pk_cols, logical):
    nullable = any(c["null"] for c in cols[fk["table"]] if c["name"] in fk["cols"])
    identifying = set(fk["cols"]) <= set(pk_cols[fk["table"]])
    attrs = {"dir": "both", "arrowtail": "teeodot" if nullable else "teetee", "arrowhead": "crowodot",
             "style": "solid" if identifying else "dashed", "penwidth": "1.1", "arrowsize": "1.1"}
    if logical:
        attrs["label"] = VERB.get((fk["ref"], fk["table"]), "")
    else:
        attrs["label"] = ", ".join(fk["cols"])
    return attrs


def dot_source(title, nodes, edges, rankdir="LR", graph_extra=""):
    lines = [f'digraph G {{ graph [rankdir={rankdir}, splines=polyline, nodesep=0.6, ranksep=1.4, pad=0.4, '
             f'fontname="{FONT}", fontsize=16, labelloc=t, label=<<B>{title}</B>>, bgcolor=white {graph_extra}];',
             f'node [shape=plain, fontname="{FONT}", fontsize=10, color=black];',
             f'edge [fontname="{FONT}", fontsize=9, color=black];']
    for n, lab in nodes:
        lines.append(f'"{n}" [label={lab}];')
    for a, b, attrs in edges:
        attr = ", ".join(f'{k}="{v}"' for k, v in attrs.items())
        lines.append(f'"{a}" -> "{b}" [{attr}];')
    lines.append("}")
    return "\n".join(lines)


def legend():
    return ("legend", '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3">'
            '<TR><TD COLSPAN="2" BGCOLOR="#E6E6E6"><B>Notation (IE / Crow\'s Foot)</B></TD></TR>'
            '<TR><TD ALIGN="LEFT">||</TD><TD ALIGN="LEFT">exactly one (FK NOT NULL)</TD></TR>'
            '<TR><TD ALIGN="LEFT">|o</TD><TD ALIGN="LEFT">zero or one (FK nullable)</TD></TR>'
            '<TR><TD ALIGN="LEFT">o&lt;</TD><TD ALIGN="LEFT">zero or many</TD></TR>'
            '<TR><TD ALIGN="LEFT">solid</TD><TD ALIGN="LEFT">identifying (FK in PK)</TD></TR>'
            '<TR><TD ALIGN="LEFT">dashed</TD><TD ALIGN="LEFT">non-identifying</TD></TR>'
            '<TR><TD ALIGN="LEFT">(O)</TD><TD ALIGN="LEFT">optional attribute</TD></TR>'
            '<TR><TD ALIGN="LEFT">NN</TD><TD ALIGN="LEFT">NOT NULL</TD></TR></TABLE>>')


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


def drawio_page(name, layout, tables, edges, titles=None, scale=1.35):
    """Rebuild a page as editable draw.io shapes at the Graphviz coordinates."""
    height = float(layout["bb"].split(",")[3]) * scale
    page = ET.Element("diagram", name=name, id=name)
    model = ET.SubElement(page, "mxGraphModel", dx="1400", dy="900", grid="0", page="0", background="#FFFFFF")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    for obj in layout.get("objects", []):
        if obj["name"] not in tables:
            continue
        x, y = (float(v) for v in obj["pos"].split(","))
        w, h = float(obj["width"]) * 72, float(obj["height"]) * 72
        rows = tables[obj["name"]]
        x, y = x * scale, y * scale
        cell = ET.SubElement(root, "mxCell", id=obj["name"], value=escape((titles or {}).get(obj["name"], obj["name"])),
                             parent="1", vertex="1",
                             style="swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=24;"
                                   "fillColor=#E6E6E6;strokeColor=#000000;fontColor=#000000;fontFamily=Arial;"
                                   "fontSize=11;collapsible=0;html=1;")
        ET.SubElement(cell, "mxGeometry", x=f"{x - w / 2:.0f}", y=f"{height - y - h / 2:.0f}",
                      width=f"{max(w, 160):.0f}", height=f"{24 + 20 * len(rows):.0f}", **{"as": "geometry"})
        for i, text in enumerate(rows):
            row = ET.SubElement(root, "mxCell", id=f"{obj['name']}_{i}", value=escape(text), parent=obj["name"],
                                vertex="1", style="text;align=left;verticalAlign=middle;spacingLeft=6;"
                                "fontFamily=Arial;fontSize=10;fontColor=#000000;html=1;"
                                + ("fontStyle=4;" if text.startswith("PK") and "·" not in text else ""))
            ET.SubElement(row, "mxGeometry", y=f"{24 + 20 * i}", width=f"{max(w, 160):.0f}", height="20",
                          **{"as": "geometry"})
    arrows = {"teetee": "ERmandOne", "teeodot": "ERzeroToOne", "crowodot": "ERzeroToMany"}
    for i, (a, b, attrs) in enumerate(edges):
        er = attrs.get("arrowhead") in arrows
        style = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#000000;fontFamily=Arial;fontSize=9;"
                 f"startArrow={arrows.get(attrs.get('arrowtail'), 'none')};startFill=0;"
                 + (f"endArrow={arrows[attrs['arrowhead']]};endFill=0;" if er else "endArrow=block;endFill=1;")
                 + ("dashed=1;" if attrs.get("style") == "dashed" else ""))
        e = ET.SubElement(root, "mxCell", id=f"e{i}", value=attrs.get("label", ""), parent="1", edge="1",
                          source=a, target=b, style=style)
        ET.SubElement(e, "mxGeometry", relative="1", **{"as": "geometry"})
    return page


def row_text(c, physical):
    keys = "/".join(k for k in ("PK", "FK", "UK") if k in c["keys"])
    tail = f"  {c['type']}{'' if c['null'] else ' NN'}" if physical else (" (O)" if c["null"] else "")
    return f"{keys + '  ' if keys else ''}{c['name']}{tail}"


def main():
    with psycopg.connect(dbname="analytics_lab", host="/var/run/postgresql") as conn:
        cols, fks, uniques, idx, pk_cols = metadata(conn)
        counts = {t: conn.execute(f"SELECT count(*) FROM p09.{t}").fetchone()[0] for t in TABLES_3NF + STAR}
    pages = []
    rel = [f for f in fks if f["table"] in TABLES_3NF]

    nodes = [(t, label(t, cols[t], False)) for t in TABLES_3NF] + [legend()]
    edges = [(f["ref"], f["table"], edge_attrs(f, cols, pk_cols, True)) for f in rel
             if not (f["table"] == "complaint" and f["ref"] == "sub_issue" and len(f["cols"]) == 1)]
    lay = render("logical", dot_source("Logical ERD · CFPB payment complaints 2024 (3NF)", nodes, edges))
    pages.append(drawio_page("1 Logical ERD", lay, {t: [row_text(c, False) for c in cols[t]] for t in TABLES_3NF}, edges))

    nodes = [(t, label(t, cols[t], True, uniques.get(t, []), idx.get(t, []), f"{counts[t]:,} rows"))
             for t in TABLES_3NF] + [legend()]
    edges = [(f["ref"], f["table"], edge_attrs(f, cols, pk_cols, False)) for f in rel]
    lay = render("physical", dot_source("Physical ERD · PostgreSQL 14 schema p09", nodes, edges))
    pages.append(drawio_page("2 Physical ERD", lay, {t: [row_text(c, True) for c in cols[t]] for t in TABLES_3NF}, edges))

    star_rel = [f for f in fks if f["table"] == "fact_complaint"]
    measures = "GRAIN: one published complaint (complaint_id)|MEASURES: complaint_count, late_flag,|monetary_relief_flag, any_relief_flag, days_to_company|TAG FLAGS: older_american_flag, servicemember_flag|23,074 rows"
    nodes = [(t, label(t, cols[t], True, note=(measures if t == "fact_complaint" else None)
                       or f"{counts[t]:,} rows")) for t in STAR]
    edges = [(f["ref"], f["table"], edge_attrs(f, cols, pk_cols, False)) for f in star_rel]
    lay = render("star", dot_source("Star schema · fact_complaint (23,074 rows)", nodes, edges,
                                    graph_extra=", splines=spline, layout=neato, overlap=false, sep=\"+30\""))
    pages.append(drawio_page("3 Star schema", lay, {t: [row_text(c, True) for c in cols[t]] for t in STAR}, edges))

    steps = [("src", "CFPB Consumer\nComplaint Database", "public API · CC0"),
             ("raw", "Raw extract", "23,074 rows × 15 · SHA-256 · private"),
             ("pub", "Public raw layer", "ZIP code removed · 14 columns"),
             ("clean", "Clean CSV", "'None' → NULL · UM code · ISO dates"),
             ("stage", "PostgreSQL staging", "complaint_id unique · 23,074 rows"),
             ("nf", "3NF model (12 tables)", "PK · FK · UK · CHECK · lossless"),
             ("star", "Star schema", "fact_complaint + 7 dimensions"),
             ("mart", "reporting_mart view", "1 row per complaint · 20 columns"),
             ("sheet", "Google Sheets", "02_CLEAN_DATA = mart · 7 tabs · 15 QA checks"),
             ("looker", "Looker Studio", "reads 02_CLEAN_DATA · 4 pages"),
             ("ins", "Management insights", "late-response concentration")]
    lanes = {"Source": ["src", "raw"], "Python (run.py)": ["pub", "clean"],
             "PostgreSQL 14 · schema p09": ["stage", "nf", "star", "mart"],
             "Consumption": ["sheet", "looker", "ins"]}
    box = {k: f'<<TABLE BORDER="1" CELLBORDER="0" CELLPADDING="5" BGCOLOR="white"><TR><TD><B>{escape(t).replace(chr(10), "<BR/>")}</B></TD></TR>'
              f'<TR><TD><FONT POINT-SIZE="9">{escape(d)}</FONT></TD></TR></TABLE>>' for k, t, d in steps}
    src = [f'digraph G {{ graph [rankdir=TB, splines=polyline, nodesep=0.35, ranksep=0.55, pad=0.4, fontname="{FONT}", '
           'fontsize=16, labelloc=t, label=<<B>Data lineage · source to decision</B>>, newrank=true];',
           f'node [shape=plain, fontname="{FONT}", fontsize=10]; edge [color=black, penwidth=1.1, arrowsize=0.8];']
    for i, (lane, keys) in enumerate(lanes.items()):
        src.append(f'subgraph cluster_{i} {{ label=<<B>{escape(lane)}</B>>; fontname="{FONT}"; fontsize=11; '
                   'style=dashed; color=black; margin=14;')
        src += [f'"{k}" [label={box[k]}];' for k in keys]
        src.append("{rank=same; " + " ".join(f'"{k}";' for k in keys) + "}")
        src.append("}")
    edges = [(a[0], b[0], {}) for a, b in zip(steps, steps[1:])]
    src += [f'"{a}" -> "{b}";' for a, b, _ in edges]
    src.append("}")
    lay = render("lineage", "\n".join(src))
    pages.append(drawio_page("4 Data lineage", lay, {k: [d] for k, t, d in steps}, edges,
                             {k: t.replace(chr(10), " ") for k, t, d in steps}, scale=1.6))

    mxfile = ET.Element("mxfile", host="build.py")
    mxfile.extend(pages)
    ET.indent(mxfile)
    (here / "model.drawio").write_text(ET.tostring(mxfile, encoding="unicode"))
    print("pages:", [p.get("name") for p in pages], "fks:", len(fks))


if __name__ == "__main__":
    main()
