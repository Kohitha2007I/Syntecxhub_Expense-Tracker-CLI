import csv
from pathlib import Path
from database import get_all_transactions, get_transactions_by_month

EXPORTS_DIR = Path(__file__).parent / "exports"
EXPORTS_DIR.mkdir(exist_ok=True)

def _get_rows(year=None, month=None):
    if year and month:
        return get_transactions_by_month(year, month)
    return get_all_transactions()

def export_csv(year=None, month=None):
    rows = _get_rows(year, month)
    if not rows:
        print("Nothing to export.")
        return None

    tag = f"{year}-{month:02d}" if year and month else "all"
    filename = EXPORTS_DIR / f"transactions_{tag}.csv"

    fieldnames = ["id", "date", "type", "category", "description", "amount"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV exported -> {filename}")
    return filename

def export_excel(year=None, month=None):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    rows = _get_rows(year, month)
    if not rows:
        print("Nothing to export.")
        return None

    tag = f"{year}-{month:02d}" if year and month else "all"
    filename = EXPORTS_DIR / f"transactions_{tag}.xlsx"

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Transactions"

    headers = ["ID", "Date", "Type", "Category", "Description", "Amount"]
    header_fill = PatternFill("solid", fgColor="4472C4")
    header_font = Font(bold=True, color="FFFFFF")

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    income_fill = PatternFill("solid", fgColor="E2EFDA")
    expense_fill = PatternFill("solid", fgColor="FCE4EC")

    for row_idx, r in enumerate(rows, 2):
        fill = income_fill if r["type"] == "income" else expense_fill
        values = [r["id"], r["date"], r["type"].capitalize(),
                  r["category"], r.get("description", ""), r["amount"]]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            cell.fill = fill

    ws2 = wb.create_sheet("Summary")
    total_income = sum(r["amount"] for r in rows if r["type"] == "income")
    total_expense = sum(r["amount"] for r in rows if r["type"] == "expense")
    net = total_income - total_expense

    ws2["A1"], ws2["B1"] = "Metric", "Amount"
    ws2["A2"], ws2["B2"] = "Total Income", total_income
    ws2["A3"], ws2["B3"] = "Total Expense", total_expense
    ws2["A4"], ws2["B4"] = "Net Balance", net

    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=0)
        ws.column_dimensions[get_column_letter(col[0].column)].width = max_len + 4

    wb.save(filename)
    print(f"Excel exported -> {filename}")
    return filename