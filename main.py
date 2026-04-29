import argparse
import datetime
from database import init_db,add_transaction,delete_transaction
from summary import monthly_summary,list_transactions
from exporter import export_csv,export_excel
from charts import pie_chart_expenses,bar_chart_monthly

EXPENSE_CATEGORIES=["Food","Transport","Rent","Utilities","Healthcare","Entertainment","Shopping","Education","EMI","Other"]
INCOME_CATEGORIES=["Salary","Freelance","Business","Investment","Gift","Other"]

def prompt_add():
    print("--- Add Transaction ---")
    ttype=input("  Type [income/expense]: ").strip().lower()
    while ttype not in("income","expense"):
        ttype=input("  Try again: ").strip().lower()
    today=datetime.date.today().isoformat()
    date_input=input(f"  Date [default:{today}]: ").strip() or today
    cats=INCOME_CATEGORIES if ttype=="income" else EXPENSE_CATEGORIES
    for i,c in enumerate(cats):
        print(f"  [{i+1}] {c}")
    cat_input=input("  Choose number: ").strip()
    try:category=cats[int(cat_input)-1]
    except:category="Other"
    while True:
        try:
            amount=float(input("  Amount: "))
            if amount>0:break
        except:pass
    description=input("  Description: ").strip()
    confirm=input("  Save? [Y/n]: ").strip().lower()
    if confirm in("","y","yes"):
        add_transaction(date_input,ttype,category,amount,description)
        print("  Saved!")

def main():
    init_db()
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="command")
    sub.add_parser("add")
    p=sub.add_parser("list")
    p.add_argument("--limit",type=int,default=20)
    p=sub.add_parser("summary")
    p.add_argument("--year",type=int,default=datetime.date.today().year)
    p.add_argument("--month",type=int,default=datetime.date.today().month)
    p=sub.add_parser("export")
    p.add_argument("format",choices=["csv","excel"])
    p.add_argument("--year",type=int)
    p.add_argument("--month",type=int)
    p=sub.add_parser("chart")
    p.add_argument("type",choices=["pie","bar"])
    p.add_argument("--year",type=int,default=datetime.date.today().year)
    p.add_argument("--month",type=int,default=datetime.date.today().month)
    p=sub.add_parser("delete")
    p.add_argument("--id",type=int,required=True)
    args=parser.parse_args()
    if args.command=="add":prompt_add()
    elif args.command=="list":list_transactions(limit=args.limit)
    elif args.command=="summary":monthly_summary(args.year,args.month)
    elif args.command=="export":
        if args.format=="csv":export_csv(args.year,args.month)
        else:export_excel(args.year,args.month)
    elif args.command=="chart":
        if args.type=="pie":pie_chart_expenses(args.year,args.month)
        else:bar_chart_monthly(args.year)
    elif args.command=="delete":
        delete_transaction(args.id)
        print(f"Deleted {args.id}")
    else:parser.print_help()

if __name__=="__main__":
    main()
