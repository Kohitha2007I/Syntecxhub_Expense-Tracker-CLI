from pathlib import Path
from collections import defaultdict
from database import get_transactions_by_month

CHARTS_DIR = Path(__file__).parent / "charts"
CHARTS_DIR.mkdir(exist_ok=True)

def pie_chart_expenses(year, month):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = get_transactions_by_month(year, month)
    expenses = [r for r in rows if r["type"] == "expense"]
    if not expenses:
        print("No expense data for this month.")
        return
    cat_totals = defaultdict(float)
    for r in expenses:
        cat_totals[r["category"]] += r["amount"]
    labels = list(cat_totals.keys())
    sizes = list(cat_totals.values())
    colors = ["#FF6B6B","#4ECDC4","#45B7D1","#96CEB4","#FFEAA7","#DDA0DD","#98D8C8","#F7DC6F"]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.pie(sizes, labels=labels, autopct="%1.1f%%", colors=colors[:len(labels)], startangle=140)
    ax.set_title(f"Expense Breakdown - {year}-{month:02d}", fontsize=14, fontweight="bold")
    path = CHARTS_DIR / f"pie_{year}_{month:02d}.png"
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Pie chart saved -> {path}")
    return path

def bar_chart_monthly(year):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    months = range(1, 13)
    incomes, expenses = [], []
    for m in months:
        rows = get_transactions_by_month(year, m)
        incomes.append(sum(r["amount"] for r in rows if r["type"] == "income"))
        expenses.append(sum(r["amount"] for r in rows if r["type"] == "expense"))
    if all(v == 0 for v in incomes + expenses):
        print("No data found for this year.")
        return
    x = np.arange(12)
    width = 0.35
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(x - width/2, incomes, width, label="Income", color="#4ECDC4")
    ax.bar(x + width/2, expenses, width, label="Expense", color="#FF6B6B")
    ax.set_xlabel("Month")
    ax.set_ylabel("Amount")
    ax.set_title(f"Income vs Expense - {year}", fontsize=14, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    path = CHARTS_DIR / f"bar_{year}.png"
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Bar chart saved -> {path}")
    return path
