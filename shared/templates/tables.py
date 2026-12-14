"""Restrained XLSX tables. Each tab receives headers, column widths and rows."""
from textwrap import wrap

import xlsxwriter


def write_tables(path, tables):
    with xlsxwriter.Workbook(path, {"strings_to_formulas": False, "strings_to_urls": False}) as book:
        body = {"font_name": "Arial", "font_size": 10, "valign": "top", "text_wrap": True}
        text = book.add_format({**body, "font_color": "#172F46"})
        link = book.add_format({**body, "font_color": "#096C69", "underline": True})
        header = book.add_format({**body, "bold": True, "font_color": "white",
                                  "bg_color": "#172F46", "valign": "vcenter"})
        for name, titles, widths, rows in tables:
            if not rows or len(widths) != len(titles):
                raise ValueError(name)
            sheet = book.add_worksheet(name)
            sheet.write_row(0, 0, titles, header)
            sheet.set_row(0, 36)
            for j, width in enumerate(widths):
                sheet.set_column(j, j, width)
            for i, row in enumerate(rows, 1):
                if len(row) != len(titles):
                    raise ValueError((name, i))
                lines = 1
                for j, value in enumerate(row):
                    if str(value).startswith("https://") and " " not in value:
                        sheet.write_url(i, j, value, link, "Buka sumber")
                    else:
                        sheet.write(i, j, value, text)
                        lines = max(lines, sum(max(1, len(wrap(s, int(widths[j] * .85))))
                                               for s in str(value).splitlines()))
                sheet.set_row(i, min(405, lines * 15 + 8))
            if len(rows) > 1:
                sheet.autofilter(0, 0, len(rows), len(titles) - 1)
            sheet.set_landscape()
            sheet.fit_to_pages(1, 0)
