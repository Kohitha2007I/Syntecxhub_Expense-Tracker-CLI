from database import get_transactions_by_month, get_all_transactions
from tabulate import tabulate
from collections import defaultdict

def monthly_summary(year, month):
    rows = get_transactions_by_month(year, month)

    if not rows:
        print(f"\nNo transactions found for {year}-{month:02d}\n")
        return

    total_income = sum(r["amount"] for r in rows if r["type"] == "income")
    total_expense = sum(r["amount"] for r in rows if r["type"] == "expense")
    net = total_income - total_expense

    print(f"\n{'='*50}")
    print(f"  Monthly Summary  -  {year}-{month:02d}")
    print(f"{'='*50}")

    cat_totals = defaultdict(float)
    for r in rows:
        label = f"[{r['type'].upper()}] {r['category']}"
        cat_totals[label] += r["amount"]

    table_data = [[cat, f"Rs {amt:,.2f}"] for cat, amt in sorted(cat_totals.items())]
    print(tabulate(table_data, headers=["Category", "Amount"], tablefmt="rounded_outline"))

    print(f"\n  Total Income  : Rs {total_income:>10,.2f}")
    print(f"  Total Expense : Rs {total_expense:>10,.2f}")
    print(f"  Net Balance   : Rs {net:>10,.2f}")
    print(f"{'='*50}\n")

def list_transactions(rows=None, limit=20):
    if rows is None:
        rows = get_all_transactions()[:limit]

    if not rows:
        print("\nNo transactions found.\n")
        return

    table_data = [
        [
            r["id"],
            r["date"],
            r["type"].upper(),
            r["category"],
            r.get("description", "")[:25],
            f"Rs {r['amount']:,.2f}",
        ]
        for r in rows
    ]
    print(tabulate(
        table_data,
        headers=["ID", "Date", "Type", "Category", "Description", "Amount"],
        tablefmt="rounded_outline",
    ))