"""Offline workbook: keep calculations; materialize the verified live pivot."""
import json
import sys
from pathlib import Path

import openpyxl
import xlsxwriter
from xlsxwriter.utility import xl_range_abs

tabs = json.load(sys.stdin)
mart = tabs["10_REPORTING_MART"]["values"][1:]
products = sorted(set(row[1] for row in mart))


def total(rows):
    return [sum(row[i] for row in rows) for i in range(3, 7)]


pivot = tabs["09_PIVOT"]
pivot["values"] = [["Produk • ringkasan statis", *[label for i, label in pivot["metrics"]]]]
for product in products:
    pivot["values"].append([product, *total([row for row in mart if row[1] == product])])
pivot["values"].append(["Grand Total", *total(mart)])
assert pivot["values"][-1][1:] == [23074, 823, 3103, 22251]
all_rows, late, money, timely = total(mart)
results = [all_rows, late, money, timely, late + timely, round(100 * timely / all_rows, 2)]
path = Path(__file__).with_name("CFPB-2024.xlsx")
with xlsxwriter.Workbook(path) as book:
    common = dict(font_name="Arial", font_size=10, text_wrap=True, valign="vcenter")
    head = book.add_format(dict(common, bold=True, bg_color="#172F46", font_color="#FFFFFF"))
    content = book.add_format(dict(common, font_color="#172F46"))
    computed = book.add_format(dict(common, font_color="#096C69"))
    date = book.add_format(dict(common, num_format="yyyy-mm-dd"))
    for name, tab in tabs.items():
        sheet = book.add_worksheet(name)
        values = tab["values"]
        for j, width in enumerate(tab["widths"]):
            sheet.set_column_pixels(j, j, width)
        for i, row in enumerate(values):
            sheet.set_row(i, 44 if len(values) < 15 else 33)
            for j, value in enumerate(row):
                if str(value).startswith("="):
                    observed = results[i - 1]
                    cached = [observed, observed-row[1], "OK" if observed == row[1] else "CEK"][j - 2]
                    sheet.write_formula(i, j, value, computed, cached)
                else:
                    fmt = date if j == 0 and tab.get("dates") else content
                    sheet.write(i, j, value, fmt if i else head)
        if len(values) > 15:
            sheet.autofilter(0, 0, len(values)-1, len(values[0])-1)
        for key, j in tab.get("named", {}).items():
            book.define_name(key, f"='{name}'!{xl_range_abs(1,j,len(values)-1,j)}")
        sheet.set_landscape()
        sheet.fit_to_pages(1, 0)
with path.open("rb") as f:
    check = openpyxl.load_workbook(f, data_only=True)
    assert list(check["09_PIVOT"].values)[-1][1:] == tuple(total(mart))
    assert all(row[4] == "OK" for row in list(check["11_VALIDASI"].values)[1:])
