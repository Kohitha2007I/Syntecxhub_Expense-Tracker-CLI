"""
charts.py — Matplotlib chart export (optional)
"""
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from database import monthly_summary, all_months
from collections import defaultdict
import os


def _require_mpl():
    if not MATPLOTLIB_AVAILABLE:
        raise RuntimeError("matplotlib not installed. Run: pip install matplotlib")


def bar_chart(month, out_dir="."):
    _require_mpl()
    summary = monthly_summary(month)
    if not summary:
        raise ValueError(f"No data found for {month}")

    income_data = defaultdict(float)
    expense_data = defaultdict(float)
    for s in summary:
        if s["type"] == "income":
            income_data[s["category"]] += s["total"]
        else:
            expense_data[s["category"]] += s["total"]

    all_cats = sorted(set(income_data) | set(expense_data))
    x = range(len(all_cats))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))
    bars_i = ax.bar([i - width/2 for i in x], [income_data[c]  for c in all_cats], width, label="Income",  color="#4CAF50")
    bars_e = ax.bar([i + width/2 for i in x], [expense_data[c] for c in all_cats], width, label="Expense", color="#F44336")

    ax.set_title(f"Income vs Expense by Category — {month}", fontsize=14, weight="bold")
    ax.set_xlabel("Category")
    ax.set_ylabel("Amount")
    ax.set_xticks(list(x))
    ax.set_xticklabels(all_cats, rotation=30, ha="right")
    ax.legend()
    ax.bar_label(bars_i, fmt="%.0f", padding=2, fontsize=8)
    ax.bar_label(bars_e, fmt="%.0f", padding=2, fontsize=8)
    fig.tight_layout()

    path = os.path.join(out_dir, f"bar_{month}.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def pie_chart(month, type_="expense", out_dir="."):
    _require_mpl()
    summary = monthly_summary(month)
    data = {s["category"]: s["total"] for s in summary if s["type"] == type_}
    if not data:
        raise ValueError(f"No {type_} data for {month}")

    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        data.values(),
        labels=data.keys(),
        autopct="%1.1f%%",
        startangle=140,
        colors=plt.cm.Set3.colors,
    )
    for at in autotexts:
        at.set_fontsize(9)
    ax.set_title(f"{type_.capitalize()} breakdown — {month}", fontsize=14, weight="bold")
    fig.tight_layout()

    path = os.path.join(out_dir, f"pie_{type_}_{month}.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def monthly_trend(out_dir="."):
    _require_mpl()
    months = sorted(all_months())
    if not months:
        raise ValueError("No data available for trend chart")

    net = []
    for m in months:
        s = monthly_summary(m)
        income  = sum(r["total"] for r in s if r["type"] == "income")
        expense = sum(r["total"] for r in s if r["type"] == "expense")
        net.append(income - expense)

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ["#4CAF50" if v >= 0 else "#F44336" for v in net]
    ax.bar(months, net, color=colors)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Monthly Net Savings Trend", fontsize=14, weight="bold")