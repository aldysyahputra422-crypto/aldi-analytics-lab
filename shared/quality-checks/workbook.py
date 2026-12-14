"""Check structural rules on XLSX files. Does not replace visual or numeric QA."""
import re
import sys

from openpyxl import load_workbook


def inspect_sheet(sheet):
    errors = []
    if sheet.sheet_view.pane and sheet.sheet_view.pane.state.startswith("frozen"):
        errors.append("frozen pane")
    if sheet.merged_cells.ranges:
        errors.append("merged range")
    if sheet.sheet_state != "visible":
        errors.append("hidden tab")
    nonempty = False
    for row in sheet.iter_rows():
        for cell in row:
            nonempty |= cell.value is not None
            if cell.data_type == "e":
                errors.append(f"{cell.coordinate}: {cell.value}")
            if cell.data_type != "f":
                continue
            formula = str(cell.value).upper()
            if re.search(r"[$!]|#REF|\b(OFFSET|INDIRECT|ARRAYFORMULA)\s*\(", formula):
                errors.append(f"{cell.coordinate}: prohibited reference/function")
    if not nonempty:
        errors.append("empty tab")
    return errors


def check(path):
    book = load_workbook(path)
    errors = [f"{s.title}: {issue}" for s in book for issue in inspect_sheet(s)]
    print(path, len(book.sheetnames), "tabs", errors or "PASS (structure)")
    book.close()
    return not errors


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python workbook.py file.xlsx ...")
    sys.exit(not all([check(path) for path in sys.argv[1:]]))
