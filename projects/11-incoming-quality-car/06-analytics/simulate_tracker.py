"""Simulated NCR/CAR tracker for the proposed to-be process (SIMULASI, not observed data).

One row per incoming lot for 2027. Sampling follows the ISO 2859-1 switching idea
(normal -> tightened after 2 of 5 consecutive lots rejected, back to normal after
5 consecutive accepted, discontinued after 5 rejected lots while tightened).
Plan values are an approximation for AQL 1.0, general level II; check the
official SNI ISO 2859-1 tables before using them for real inspection.
"""
from datetime import date, timedelta
from pathlib import Path
import csv
import random

random.seed(20270101)
OUT = Path(__file__).resolve().parent.parent / "02-data/sim_iqc_tracker.csv"
END = date(2027, 12, 31)
PLAN = [(500, "H", 50, 1, 1), (1200, "J", 80, 2, 1), (3200, "K", 125, 3, 2), (10000, "L", 200, 5, 3)]
SUPPLIERS = {  # supplier: (parts, base defect rate)
    "Supplier A": (["Part X", "Part X2", "Part X3"], 0.018),
    "Supplier B": (["Part B1", "Part B2", "Part B3"], 0.004),
    "Supplier C": (["Part C1", "Part C2", "Part C3"], 0.008),
    "Supplier D": (["Part D1", "Part D2", "Part D3"], 0.012),
    "Supplier E": (["Part E1", "Part E2", "Part E3"], 0.005),
    "Supplier F": (["Part F1", "Part F2", "Part F3"], 0.015),
    "Supplier G": (["Part G1", "Part G2", "Part G3"], 0.007),
    "Supplier H": (["Part H1", "Part H2", "Part H3"], 0.010),
}
DISPOSITIONS = [("Return ke supplier", 0.45), ("Sortir / rework + inspeksi ulang", 0.30),
                ("Scrap", 0.15), ("Konsesi tertulis", 0.10)]


def plan(qty, level):
    for top, letter, n, ac_n, ac_t in PLAN:
        if qty <= top:
            return letter, n, ac_n if level == "Normal" else ac_t
    raise ValueError(qty)


def binom(n, p):
    return sum(random.random() < p for _ in range(n))


def workdays(start, days):
    d = start
    while days > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            days -= 1
    return d


def pick(options):
    r, acc = random.random(), 0
    for name, w in options:
        acc += w
        if r < acc:
            return name
    return options[-1][0]


rows, ncr_no = [], 0
for supplier, (parts, base) in SUPPLIERS.items():
    for part in parts:
        p = base * random.uniform(0.8, 1.2)
        level, history, rej_tight, accepted_run = "Normal", [], 0, 0
        open_car, improve_on = None, None
        d = date(2027, 1, 4) + timedelta(days=random.randint(0, 9))
        k = 0
        while d <= END:
            k += 1
            if improve_on and d >= improve_on:
                p *= 0.4
                improve_on = None
            qty = random.choice(range(400, 6001, 50))
            letter, n, ac = plan(qty, level)
            found = binom(n, p)
            accepted = found <= ac
            row = dict(lot_id=f"{part.replace(' ', '')}-{d:%Y%m%d}", receipt_date=d.isoformat(),
                       month=d.strftime("%Y-%m"), supplier=supplier, part=part, lot_qty=qty,
                       inspection_level=level, code_letter=letter, sample_size=n, accept_no=ac,
                       defects_found=found, lot_result="Diterima" if accepted else "Ditolak",
                       rejected_flag=0 if accepted else 1, ncr_id="", ncr_source="", car_id="",
                       containment_hours="", containment_on_time_flag="", car_issue_days="",
                       car_on_time_flag="", disposition="", disposition_days="",
                       disposition_on_time_flag="", escalation_level="", d8_days="",
                       d8_on_time_flag="", car_status="", car_close_date="", car_age_days="",
                       car_open_flag="", car_closed_flag="", car_new_flag=0, repeat_ncr_flag=0, ncr_flag=0, lot_count=1,
                       data_class="Simulasi")
            line_escape = accepted and random.random() < p * 3
            tighten_next = False
            if not accepted or line_escape:
                ncr_no += 1
                row.update(ncr_flag=1, ncr_id=f"NCR-27-{ncr_no:03d}",
                           ncr_source="Inspeksi incoming" if not accepted else "Line / FQA")
                ch = round(random.lognormvariate(2.8, 0.35), 1)
                cd = random.choices([0, 1, 2, 3], [0.55, 0.3, 0.1, 0.05])[0]
                dd = random.choices(range(1, 9), [0.15, 0.3, 0.25, 0.12, 0.08, 0.05, 0.03, 0.02])[0]
                d8 = random.randint(6, 19)
                esc = "Direktur Operasional" if dd > 5 else "QA Manager" if dd >= 3 else "Tidak perlu"
                row.update(containment_hours=ch, containment_on_time_flag=int(ch <= 24), disposition=pick(DISPOSITIONS),
                           disposition_days=dd, disposition_on_time_flag=int(dd <= 3), escalation_level=esc)
                if open_car is None and d + timedelta(days=cd) <= END:
                    row.update(car_id=f"CAR-27-{ncr_no:03d}", car_new_flag=1, car_issue_days=cd,
                               car_on_time_flag=int(cd <= 1), d8_days=d8, d8_on_time_flag=int(d8 <= 14),
                               car_status="Terbuka", car_open_flag=1, car_closed_flag=0)
                    open_car, improve_on = row, workdays(d, d8)
                    tighten_next = True
                elif open_car is not None:
                    row.update(car_id=open_car["car_id"], car_new_flag=0, repeat_ncr_flag=1)
                if line_escape:
                    accepted = False
            if not row["rejected_flag"] and not line_escape:
                accepted_run += 1
            else:
                accepted_run = 0
            if open_car is not None and level == "Diperketat" and accepted_run >= 5:
                open_car.update(car_status="Ditutup", car_close_date=d.isoformat(), car_open_flag=0, car_closed_flag=1)
                p *= 0.55
                open_car, improve_on = None, None
            history = (history + [row["rejected_flag"]])[-5:]
            if level == "Normal" and sum(history) >= 2:
                level, rej_tight, accepted_run = "Diperketat", 0, 0
            elif level == "Diperketat":
                rej_tight += row["rejected_flag"]
                if accepted_run >= 5:
                    level, history = "Normal", []
                elif rej_tight >= 5:
                    level = "Dihentikan"
            elif level == "Dihentikan":
                level, rej_tight = "Diperketat", 0
            if tighten_next:
                level, rej_tight, accepted_run = "Diperketat", 0, 0
            rows.append(row)
            d += timedelta(days=random.choice([5, 7, 7, 9]))
            if level == "Dihentikan":
                d += timedelta(days=21)

for r in rows:
    if r["car_new_flag"]:
        start = date.fromisoformat(r["receipt_date"]) + timedelta(days=r["car_issue_days"])
        stop = date.fromisoformat(r["car_close_date"]) if r["car_close_date"] else END
        r["car_age_days"] = (stop - start).days
rows.sort(key=lambda r: (r["receipt_date"], r["lot_id"]))
with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(OUT.name, len(rows), "lots", sum(r["ncr_flag"] for r in rows), "NCR", sum(r["car_new_flag"] for r in rows), "CAR",
      sum(r["rejected_flag"] for r in rows), "rejected")
