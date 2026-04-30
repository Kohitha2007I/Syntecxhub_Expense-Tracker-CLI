"""
export.py — CSV and Excel export helpers
"""
import csv
import os
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    XLSX_AVAILABLE = True
except ImportError:
    XLSX_AVAILABLE = False

from database import list_transactions, monthly_summary


def export_csv(month=None, filepath=None):
    rows = list_transactions(month=month)
    if filepath is None:
        tag = month or "all"
        filepath = f"export_{tag}.csv"

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Date", "Type", "Category", "Amount", "Note"])
        for r in rows:
            writer.writerow([r["id"], r["date"], r["type"], r["category"], r["amount"], r["note"]])

    return filepath


def export_excel(month=None, filepath=None):
    if not XLSX_AVAILABLE:
        raise RuntimeError("openpyxl not installed. Run: pip install openpyxl")

    rows = list_transactions(month=month)
    tag = month or "all"
    if filepath is None:
        filepath = f"export_{tag}.xlsx"

    wb = openpyxl.Workbook()

    # Sheet 1: Transactions
    ws = wb.active
    ws.title = "Transactions"
    headers = ["ID", "Date", "Type", "Category", "Amount", "Note"]
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="2D6A9F")

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for row_idx, r in enumerate(rows, 2):
        ws.append([r["id"], r["date"], r["type"], r["category"], r["amount"], r["note"]])
        color = "D9EAD3" if r["type"] == "income" else "FCE8E8"
        for col in range(1, 7):
            ws.cell(row=row_idx, column=col).fill = PatternFill("solid", fgColor=color)

    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["D"].width = 18
    ws.column_dimensions["F"].width = 30

    # Sheet 2: Summary
    ws2 = wb.create_sheet("Summary")
    target_month = month or datetime.today().strftime("%Y-%m")
    summary = monthly_summary(target_month)

    ws2.append(["Type", "Category", "Total"])
    for cell in ws2[1]:
        cell.font = Font(bold=True)

    total_income = 0.0
    total_expense = 0.0
    for s in summary:
        ws2.append([s["type"], s["category"], s["total"]])
        if s["type"] == "income":
            total_income += s["total"]
        else:
            total_expense += s["total"]

    ws2.append([])
    ws2.append(["Net balance", "", total_income - total_expense])
    last = ws2.max_row
    ws2.cell(last, 1).font = Font(bold=True)
    ws2.cell(last, 3).font = Font(bold=True)

    wb.save(filepath)
    return filepath