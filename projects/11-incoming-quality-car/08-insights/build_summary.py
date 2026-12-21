"""Render the one-page Project 11 summary (HTML -> PDF) from the analysis exports."""
from pathlib import Path
import json
import subprocess

import pandas as pd

root = Path(__file__).resolve().parents[1]
a = root / "06-analytics/analysis"
LINKS = json.loads((root / "docs/links.json").read_text())
kpi = pd.read_csv(a / "kpi.csv").iloc[0]
daily = pd.read_csv(a / "daily.csv")
lead = pd.read_csv(a / "lead_times.csv").set_index("interval_name")["days"]
plan = json.loads((root / "06-analytics/rca_action.json").read_text())


def idn(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def daily_svg():
    w, h, left, top, bw = 330, 150, 26, 14, 30
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">']
    scale = 100 / 100
    for i, r in enumerate(daily.itertuples()):
        x = left + i * 43
        ok = 100 - r.ng_pct - r.borderline_pct
        y = top
        for val, fill in ((r.ng_pct, "#9C4A2F"), (r.borderline_pct, "#C9A66B"), (ok, "#B8C0CC")):
            hgt = val * scale
            out.append(f'<rect x="{x}" y="{y:.1f}" width="{bw}" height="{hgt:.1f}" fill="{fill}"/>')
            y += hgt
        out.append(f'<text x="{x + bw / 2}" y="{top + 10}" font-size="7" fill="#fff" text-anchor="middle" font-weight="700">{idn(r.ng_pct, 1)}</text>')
        day = pd.Timestamp(r.recheck_date)
        out.append(f'<text x="{x + bw / 2}" y="{top + 110}" font-size="7" fill="#5B6573" text-anchor="middle">{day.day} Okt</text>')
        out.append(f'<text x="{x + bw / 2}" y="{top + 119}" font-size="6.5" fill="#5B6573" text-anchor="middle">n={r.checked:,}</text>'.replace(",", "."))
    for k, (fill, label) in enumerate((("#9C4A2F", "NG >0,5 (%)"), ("#C9A66B", "0,4–0,5"), ("#B8C0CC", "OK"))):
        out.append(f'<rect x="{left + k * 90}" y="{top + 126}" width="8" height="8" fill="{fill}"/>'
                   f'<text x="{left + k * 90 + 11}" y="{top + 133}" font-size="7.5">{label}</text>')
    out.append("</svg>")
    return "\n".join(out)


def timeline_svg():
    start, end = pd.Timestamp("2026-09-02"), pd.Timestamp("2026-12-14")
    w, x0, x1 = 680, 20, 660
    span = (end - start).days

    def x(d):
        return x0 + (pd.Timestamp(d) - start).days / span * (x1 - x0)

    marks = [("2026-09-02", "Lot 1 datang, OK"), ("2026-09-16", "Lot 2 datang, OK"), ("2026-10-24", "Recheck mulai"),
             ("2026-11-02", "CAR terbit"), ("2026-12-14", "Eskalasi, belum ada disposisi")]
    out = [f'<svg width="{w}" height="64" viewBox="0 0 {w} 64" xmlns="http://www.w3.org/2000/svg" font-family="Arial">',
           f'<line x1="{x0}" y1="30" x2="{x1}" y2="30" stroke="#C9CED6" stroke-width="2"/>',
           f'<rect x="{x("2026-10-24"):.1f}" y="26" width="{x("2026-10-31") - x("2026-10-24"):.1f}" height="8" fill="#C9A66B"/>',
           f'<line x1="{x("2026-11-02"):.1f}" y1="30" x2="{x1}" y2="30" stroke="#9C4A2F" stroke-width="3"/>',
           f'<text x="{(x("2026-11-02") + x1) / 2:.1f}" y="46" font-size="8" fill="#9C4A2F" text-anchor="middle" font-weight="700">{lead["CAR terbit -> eskalasi ke Direktur (disposisi belum ada)"]} hari tanpa disposisi</text>']
    for k, (d, label) in enumerate(marks):
        anchor = "end" if k == len(marks) - 1 else "start" if k == 0 else "middle"
        out.append(f'<circle cx="{x(d):.1f}" cy="30" r="3.5" fill="#172F46"/>'
                   f'<text x="{x(d):.1f}" y="{16 if k % 2 == 0 else 60}" font-size="7.5" fill="#1d2733" text-anchor="{anchor}">'
                   f'{pd.Timestamp(d).day} {["Sep", "Okt", "Nov", "Des"][pd.Timestamp(d).month - 9]} · {label}</text>')
    out.append("</svg>")
    return "\n".join(out)


top_actions = [a_ for a_ in plan["actions"] if a_[0] in ("A1", "A2", "A4", "A9", "A11")]
actions = "".join(f"<li><b>{a_[3]} ({a_[4]}):</b> {a_[2]}</li>" for a_ in top_actions)
gaps = "".join(f"<tr><td>{g[0]}</td><td>{g[1]}</td><td>{g[2]}</td></tr>" for g in plan["gaps"] if g[0] in ("G1", "G3", "G5", "G6"))
html = f"""<!doctype html><html lang="id"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:13mm 14mm}}
body{{font-family:Arial,Helvetica,sans-serif;color:#1d2733;font-size:9.3pt;line-height:1.36;margin:0}}
.k{{color:#096C69;font-weight:700;font-size:8pt;letter-spacing:.08em;text-transform:uppercase}}
h1{{font-size:18pt;color:#172F46;margin:4px 0 2px}}
.sub{{color:#5B6573;font-size:9pt;margin-bottom:8px}}
.kp{{display:flex;gap:6px;margin:6px 0 8px}}.kp div{{flex:1;border:1px solid #C9CED6;border-radius:4px;padding:6px 8px}}
.kp b{{display:block;font-size:14.5pt;color:#172F46}}.kp span{{font-size:7.6pt;color:#5B6573}}
h2{{font-size:10.3pt;color:#172F46;margin:9px 0 4px;border-bottom:1px solid #C9CED6;padding-bottom:2px}}
table{{border-collapse:collapse;width:100%;font-size:8.2pt}}td,th{{border:1px solid #C9CED6;padding:3px 5px;text-align:left;vertical-align:top}}th{{background:#172F46;color:#fff}}
ol{{margin:4px 0 0 16px;padding:0}}li{{margin-bottom:3px}}
.cols{{display:flex;gap:14px}}.cols>div{{flex:1}}
.ft{{font-size:7.5pt;color:#5B6573;margin-top:8px;border-top:1px solid #C9CED6;padding-top:5px}}
a{{color:#096C69}}
</style></head><body>
<div class="k">Aldy Analytics Lab · 11 · Studi kasus IQC dari praktisi OpEx · kasus nyata dianonimkan · Sep–Des 2026</div>
<h1>Part X: masalah mutunya terlihat di hari pertama, keputusannya menggantung 42 hari</h1>
<div class="sub">Dua lot Part X dari Supplier A lolos inspeksi sampling, lalu ditemukan oleng di line PE. Analisis atas kronologi kasus, BPM IQC, dan hasil recheck 100% di Lampiran 1.</div>
<div class="kp"><div><b>{int(kpi.checked):,}</b><span>pcs dicek ulang 100%</span></div><div><b>{idn(kpi.ng_pct)}%</b><span>NG, oleng &gt;0,5 ({int(kpi.ng):,} pcs)</span></div><div><b>{idn(kpi.borderline_pct)}%</b><span>tepat di 0,4–0,5 ({int(kpi.borderline):,} pcs)</span></div><div><b>{lead["Recheck dimulai -> CAR terbit"]} hari</b><span>recheck mulai → CAR</span></div><div><b>{lead["CAR terbit -> eskalasi ke Direktur (disposisi belum ada)"]} hari</b><span>CAR → belum ada disposisi</span></div></div>
{timeline_svg()}
<div class="cols"><div>
<h2>Hasil recheck per hari</h2>
{daily_svg()}
<p>Hari pertama (24 Okt) sudah <b>30,77% NG</b> dari 78 pcs. Tingkat NG harian turun ke 11,11% pada 30 Okt, lalu naik lagi ke 18,00%. Hanya {idn(kpi.ok_pct)}% part yang jelas OK.</p>
<h2>Celah terhadap BPM</h2>
<table><tr><th>ID</th><th>Langkah</th><th>Yang terjadi</th></tr>{gaps}</table>
</div><div>
<h2>Akar masalah</h2>
<p>BPM tidak punya batas waktu dan pemilik keputusan untuk langkah 3–6, temuan dari line tidak punya jalur tertulis, Buyer mengambil langkah teknis mutu, dan tidak ada pelacak CAR. Dugaan yang perlu dicek: penutupan CAR tanpa verifikasi efektivitas, dan sampling yang tidak diperketat untuk part bermasalah.</p>
<h2>Rencana aksi</h2>
<ol>{actions}</ol>
<p style="font-size:8pt;color:#5B6573">12 aksi lengkap dengan ukuran selesai ada di tab 10_RCA_ACTION. Semua batas waktu adalah usulan.</p>
<h2>Batas</h2>
<p>Satu kasus. Lot per baris, nilai oleng di bawah 0,4, biaya, dan tanggal keluhan pertama tidak tercatat. Strip dibaca 0 dan kolom 0,4/0,5 dibaca terpisah dari OK; keduanya cocok dengan baris Total Lampiran 1.</p>
</div></div>
<div class="ft">Sumber: dokumen studi kasus "Prosedur IQC &amp; CAR" dari Head of Operational Excellence, dibagikan dengan izin publikasi; nama perusahaan, part, dan supplier dianonimkan di dokumen asli. Model: PostgreSQL 14, 8 tabel 3NF, 10 uji negatif constraint.<br>
<a href="{LINKS['sheet']}">Google Sheet</a> · <a href="{LINKS['drive']}">Folder Drive</a> · <a href="{LINKS['repo']}">Repo</a></div>
</body></html>"""
html = html.replace(f"{int(kpi.checked):,}", idn(kpi.checked, 0)).replace(f"{int(kpi.ng):,}", idn(kpi.ng, 0)).replace(f"{int(kpi.borderline):,}", idn(kpi.borderline, 0))
src = root / "08-insights/ringkasan.html"
src.write_text(html)
pdf = root / "08-insights/11-Ringkasan.pdf"
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", src.as_uri()], check=True, capture_output=True)
print(pdf.name, pdf.stat().st_size)
