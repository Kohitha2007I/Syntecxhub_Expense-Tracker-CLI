import argparse, sys
from datetime import datetime, date
from database import init_db, add_transaction, list_transactions, delete_transaction, monthly_summary, all_months
from export import export_csv, export_excel
from charts import bar_chart, pie_chart, monthly_trend, MATPLOTLIB_AVAILABLE

def today_str():
    return date.today().isoformat()

def current_month():
    return date.today().strftime("%Y-%m")

def validate_date(s):
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return s
    except ValueError:
        raise argparse.ArgumentTypeError("Invalid date. Use YYYY-MM-DD.")

def validate_amount(s):
    try:
        v = float(s)
        if v <= 0:
            raise ValueError
        return v
    except ValueError:
        raise argparse.ArgumentTypeError("Amount must be a positive number.")

def cmd_add(args):
    row_id = add_transaction(args.date, args.type, args.category, args.amount, args.note or "")
    print(f"Added [{row_id}] {args.date} {args.type.upper()} {args.category} {args.amount} {args.note or ''}")

def cmd_list(args):
    rows = list_transactions(month=args.month, type_=args.type)
    if not rows:
        print("No transactions found.")
        return
    print(f"{'ID':<5} {'Date':<12} {'Type':<9} {'Category':<18} {'Amount':>12}  Note")
    print("-" * 65)
    for r in rows:
        sign = "+" if r["type"] == "income" else "-"
        print(f"{r['id']:<5} {r['date']:<12} {r['type']:<9} {r['category']:<18} {sign}Rs.{r['amount']:>10,.2f}  {r['note']}")
    print()

def cmd_delete(args):
    delete_transaction(args.id)
    print(f"Deleted transaction #{args.id}.")

def cmd_summary(args):
    month = args.month or current_month()
    rows = monthly_summary(month)
    if not rows:
        print(f"No data for {month}.")
        return
    print(f"Summary for {month}")
    print(f"{'Type':<10} {'Category':<20} {'Total':>12}")
    print("-" * 44)
    total_income = 0.0
    total_expense = 0.0
    for r in rows:
        sign = "+" if r["type"] == "income" else "-"
        print(f"{r['type']:<10} {r['category']:<20} {sign}Rs.{r['total']:>8,.2f}")
        if r["type"] == "income":
            total_income += r["total"]
        else:
            total_expense += r["total"]
    net = total_income - total_expense
    print("-" * 44)
    print(f"Total income : Rs.{total_income:,.2f}")
    print(f"Total expense: Rs.{total_expense:,.2f}")
    print(f"Net balance  : Rs.{net:,.2f}")
    print()

def cmd_export(args):
    month = args.month or None
    fmt = args.format.lower()
    if fmt == "csv":
        path = export_csv(month=month, filepath=args.output)
        print(f"Exported CSV -> {path}")
    elif fmt in ("xlsx", "excel"):
        path = export_excel(month=month, filepath=args.output)
        print(f"Exported Excel -> {path}")

def cmd_chart(args):
    if not MATPLOTLIB_AVAILABLE:
        print("matplotlib not installed.")
        return
    month = args.month or current_month()
    out = args.out or "."
    if args.kind == "bar":
        path = bar_chart(month, out_dir=out)
        print(f"Bar chart saved -> {path}")
    elif args.kind == "pie":
        path = pie_chart(month, type_=args.type or "expense", out_dir=out)
        print(f"Pie chart saved -> {path}")
    elif args.kind == "trend":
        path = monthly_trend(out_dir=out)
        print(f"Trend chart saved -> {path}")

def cmd_months(args):
    months = all_months()
    if not months:
        print("No data yet.")
    else:
        for m in months:
            print(f"  {m}")

def build_parser():
    parser = argparse.ArgumentParser(prog="expense", description="Expense Tracker CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add")
    p_add.add_argument("type", choices=["income", "expense"])
    p_add.add_argument("category")
    p_add.add_argument("amount", type=validate_amount)
    p_add.add_argument("--date", default=today_str(), type=validate_date)
    p_add.add_argument("--note", default="")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list")
    p_list.add_argument("--month")
    p_list.add_argument("--type", choices=["income", "expense"])
    p_list.set_defaults(func=cmd_list)

    p_del = sub.add_parser("delete")
    p_del.add_argument("id", type=int)
    p_del.set_defaults(func=cmd_delete)

    p_sum = sub.add_parser("summary")
    p_sum.add_argument("--month")
    p_sum.set_defaults(func=cmd_summary)

    p_exp = sub.add_parser("export")
    p_exp.add_argument("--format", default="csv", choices=["csv", "xlsx", "excel"])
    p_exp.add_argument("--month")
    p_exp.add_argument("--output")
    p_exp.set_defaults(func=cmd_export)

    p_chart = sub.add_parser("chart")
    p_chart.add_argument("kind", choices=["bar", "pie", "trend"])
    p_chart.add_argument("--month")
    p_chart.add_argument("--type", choices=["income", "expense"], default="expense")
    p_chart.add_argument("--out", default=".")
    p_chart.set_defaults(func=cmd_chart)

    p_m = sub.add_parser("months")
    p_m.set_defaults(func=cmd_months)

    return parser

if __name__ == "__main__":
    init_db()
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
