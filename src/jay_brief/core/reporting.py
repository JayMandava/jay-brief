"""Writers for the three report shapes every check produces.

The JSON report is the stable, machine-readable contract: anything consuming
check output programmatically (a future dashboard, a CI gate) reads that one.
CSV and Excel are human-facing exports of the same rows.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

FAIL_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
HEADER_FONT = Font(bold=True)


def write_json_report(path: Path, *, check: str, rows: list[dict[str, Any]], **meta: Any) -> None:
    payload = {
        "check": check,
        "row_count": len(rows),
        "passed": sum(1 for row in rows if row.get("passed")),
        "failed": sum(1 for row in rows if not row.get("passed")),
        **meta,
        "rows": rows,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def write_csv_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_excel_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    if not rows:
        workbook.save(path)
        return
    fieldnames = list(rows[0].keys())
    sheet.append(fieldnames)
    for cell in sheet[1]:
        cell.font = HEADER_FONT
    fail_col = fieldnames.index("passed") + 1 if "passed" in fieldnames else None
    for row in rows:
        sheet.append([row.get(key, "") for key in fieldnames])
        if fail_col and row.get("passed") is False:
            for cell in sheet[sheet.max_row]:
                cell.fill = FAIL_FILL
    workbook.save(path)
