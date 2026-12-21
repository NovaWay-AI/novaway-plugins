"""Reconcile two workspace ledgers without pairing ambiguous records."""
import csv
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal

from create_office import workspace_file, publish
from excel_engine import create


def rows(spec):
    path = workspace_file(spec["file"])
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            while True:
                line = reader.line_num + 1
                row = next(reader, None)
                if row is None:
                    return
                yield line, row
    elif path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, keep_links=False)
        try:
            sheet = book[spec["sheet"]] if spec.get("sheet") else book.worksheets[0]
            if len(book.worksheets) > 1 and not spec.get("sheet"):
                raise ValueError("Specify sheet for multi-sheet workbook")
            for line, cells in enumerate(sheet.rows, 1):
                values = []
                for cell in cells:
                    value = cell.value
                    if cell.data_type in ("f", "e"):
                        value = ("公式或错误值", value)
                    elif cell.data_type == "n" and isinstance(value, int) and re.fullmatch("0+", cell.number_format):
                        value = str(value).zfill(len(cell.number_format))
                    values.append(value)
                yield line, values
        finally:
            book.close()
    else:
        raise ValueError("Expected UTF-8 CSV or XLSX")


def original(value):
    if isinstance(value, tuple):
        return f"{value[0]} · {value[1]}"
    return "" if value is None else str(value)


def ledger(spec):
    header = spec.get("header", 1)
    indices = []
    records = []
    for line, row in rows(spec):
        if line < header:
            continue
        if line == header:
            for name in (spec["key"], spec["amount"]):
                if not name or row.count(name) != 1 or row.index(name) in indices:
                    raise ValueError(f"Missing, duplicate or ambiguous column: {name}")
                indices.append(row.index(name))
            continue
        if not any(v is not None and v != "" for v in row):
            continue
        key, raw = [row[i] if i < len(row) else None for i in indices]
        valid = isinstance(key, (str, int)) and not isinstance(key, bool)
        identifier = str(key).strip() if valid else ""
        text = "" if raw is None else str(raw).strip()
        value = Decimal(text.replace(",", "")) if re.fullmatch(
            r"[+-]?(?:[0-9]{1,15}|[0-9]{1,3}(?:,[0-9]{3}){1,4})(?:\.[0-9]{1,6})?", text
        ) else None
        records.append((identifier, line, original(key), original(raw), value))
    if not indices or not records:
        raise ValueError("Missing header or no ledger records")
    return records


def amount_cell(value):
    # Excel retains at most 15 significant digits. Preserve longer values as text.
    if len(value.as_tuple().digits) > 15:
        return str(value)
    return int(value) if value == value.to_integral_value() else float(value)


def report(spec):
    sides = [ledger(spec[name]) for name in ("left", "right")]
    groups = defaultdict(lambda: [[], []])
    for side, records in enumerate(sides):
        for record in records:
            key = record[0] or (side, record[1])
            groups[key][side].append(record)
    header = ["状态", "订单标识", "左行号", "左原始标识", "左原始金额", "右行号", "右原始标识", "右原始金额", "差额（左减右）"]
    detail, exceptions = [header], [header]
    totals = [[0, Decimal(0), 0, Decimal(0)] for _ in sides]
    for key, pair in groups.items():
        left, right = pair
        duplicate = max(map(len, pair)) > 1
        issues = []
        if not isinstance(key, str):
            issues.append("标识缺失或无效")
        elif not left or not right:
            issues.append("仅左侧" if left else "仅右侧")
        if duplicate:
            issues.append("重复标识")
        if any(r[4] is None for records in pair for r in records):
            issues.append("金额待核")
        diff = None if issues else left[0][4] - right[0][4]
        if diff:
            issues.append("金额不符")
        for side, records in enumerate(pair):
            for record in records:
                value = record[4]
                if value is None:
                    totals[side][0] += 1
                else:
                    totals[side][1] += value
                    if not issues:
                        totals[side][2] += 1
                        totals[side][3] += value
        entries = [(l, None) for l in left] + [(None, r) for r in right] if duplicate else [
            (left[0] if left else None, right[0] if right else None)
        ]
        for l, r in entries:
            row = ["、".join(issues) or "匹配", key if isinstance(key, str) else ""]
            for item in (l, r):
                row.extend(item[1:4] if item else [None] * 3)
            row.append(amount_cell(diff) if diff is not None else None)
            detail.append(row)
            if issues:
                exceptions.append(row)
    summary = [["来源", "文件", "工作表", "记录数", "金额待核数", "有效金额合计", "匹配数", "匹配金额", "未匹配数", "未匹配有效金额"]]
    for side, name in enumerate(("left", "right")):
        invalid, total, matched, subtotal = totals[side]
        count = len(sides[side])
        summary.append(["左侧" if not side else "右侧", spec[name]["file"], spec[name].get("sheet") or "首表或 CSV",
                        count, invalid, amount_cell(total), matched, amount_cell(subtotal), count - matched, amount_cell(total - subtotal)])
    return {"汇总": summary, "差异": exceptions, "明细": detail}


if __name__ == "__main__":
    from openpyxl import load_workbook
    source, destination = sys.argv[1:]
    output = workspace_file(destination)
    if output.suffix.lower() != ".xlsx":
        raise ValueError("Expected .xlsx output")
    sheets = report(json.loads(workspace_file(source).read_text(encoding="utf-8-sig")))
    with publish(output) as stage:
        create(stage, sheets)
        book = load_workbook(stage, read_only=True)
        try:
            for name, data in sheets.items():
                if book[name].max_row != len(data):
                    raise ValueError("Incomplete sheet")
                for actual, expected in zip(book[name].values, data, strict=True):
                    if list(actual) != [None if v == "" else v for v in expected]:
                        raise ValueError("Reopened worksheet differs from source")
        finally:
            book.close()
    print(json.dumps({"file": destination, "exception_rows": len(sheets["差异"]) - 1}))
