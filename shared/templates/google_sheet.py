"""Build one Sheets batchUpdate per tab from tab definitions and read_sheet metadata."""
import json
import sys


def color(hexcode):
    return {k: int(hexcode[j:j+2], 16) / 255 for k, j in zip(["red", "green", "blue"], [0, 2, 4])}


def cell(value):
    kind = "numberValue" if isinstance(value, (int, float)) else "stringValue"
    if isinstance(value, str) and value.startswith("="):
        kind = "formulaValue"
    return {"userEnteredValue": {kind: value}}


def requests(name, tab, ids, tabs):
    sid = ids[name]
    nr, nc = len(tab["values"]) or 4, len(tab["widths"])
    grid = dict(sheetId=sid, startRowIndex=0, endRowIndex=nr, startColumnIndex=0, endColumnIndex=nc)
    start = dict(sheetId=sid, rowIndex=0, columnIndex=0)
    result = [{"updateSheetProperties": {"properties": {"sheetId": sid, "gridProperties": {
        "frozenRowCount": 0, "frozenColumnCount": 0, "hideGridlines": True}},
        "fields": "gridProperties(frozenRowCount,frozenColumnCount,hideGridlines)"}}]
    if tab.get("pivot"):
        source = tab["source"]
        pivot = dict(source=dict(grid, sheetId=ids[source], endRowIndex=len(tabs[source]["values"]),
                                 endColumnIndex=len(tabs[source]["widths"])),
                     rows=[dict(sourceColumnOffset=tab["group"], showTotals=True, sortOrder="ASCENDING")],
                     values=[dict(sourceColumnOffset=i, summarizeFunction="SUM", name=label)
                             for i, label in tab["metrics"]], valueLayout="HORIZONTAL")
        result.append({"updateCells": {"start": start, "rows": [{"values": [{"pivotTable": pivot}]}],
                                       "fields": "pivotTable"}})
    else:
        values = [{"values": [cell(v) for v in row]} for row in tab["values"]]
        result.append({"updateCells": {"start": start, "rows": values, "fields": "userEnteredValue"}})
    for i, width in enumerate(tab["widths"]):
        result.append({"updateDimensionProperties": {
            "range": dict(sheetId=sid, dimension="COLUMNS", startIndex=i, endIndex=i+1),
            "properties": {"pixelSize": width}, "fields": "pixelSize"}})
    for header in (False, True):
        fmt = dict(verticalAlignment="MIDDLE", wrapStrategy="WRAP",
                   textFormat=dict(fontFamily="Arial", fontSize=10, bold=header,
                                   foregroundColor=color("FFFFFF" if header else "172F46")))
        if header:
            fmt["backgroundColor"] = color("172F46")
        region = dict(grid, endRowIndex=1) if header else grid
        result.append({"repeatCell": {"range": region, "cell": {"userEnteredFormat": fmt},
                                      "fields": "userEnteredFormat"}})
    if tab.get("dates"):
        result.append({"repeatCell": {"range": dict(grid, startRowIndex=1, endColumnIndex=1),
                      "cell": {"userEnteredFormat": {"numberFormat": {"type":"DATE","pattern":"yyyy-mm-dd"}}},
                      "fields":"userEnteredFormat.numberFormat"}})
    if nr > 15:
        result.append({"setBasicFilter":{"filter":{"range":grid}}})
    if tab.get("pivot") or name.startswith("11_"):
        result.append({"repeatCell": {"range": dict(grid, startRowIndex=1, startColumnIndex=2),
                       "cell": {"userEnteredFormat":{"textFormat":{"foregroundColor":color("096C69")}}},
                       "fields":"userEnteredFormat.textFormat.foregroundColor"}})
    result.append({"autoResizeDimensions":{"dimensions":dict(sheetId=sid, dimension="ROWS",
                                                               startIndex=0, endIndex=nr)}})
    if nr < 16:
        result.append({"updateDimensionProperties":{
            "range":dict(sheetId=sid, dimension="ROWS", startIndex=0, endIndex=nr),
            "properties":{"pixelSize":56}, "fields":"pixelSize"}})
    for key, i in tab.get("named", {}).items():
        result.append({"addNamedRange":{"namedRange":{"name":key, "range":dict(
            grid,startRowIndex=1,startColumnIndex=i,endColumnIndex=i+1)}}})
    return result


if __name__ == "__main__":
    with open(sys.argv[1]) as source:
        tabs = json.load(source)
    with open(sys.argv[2]) as metadata:
        ids = {t["title"]:t["sheetId"] for t in json.load(metadata)["tabs"]}
    print(json.dumps({name:requests(name, tab, ids, tabs) for name, tab in tabs.items()}))
