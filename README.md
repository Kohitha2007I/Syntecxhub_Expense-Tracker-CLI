\# Expense Tracker CLI



A command-line app to track income and expenses.



\## Features

\- Add income/expense entries (date, category, amount)

\- SQLite database storage

\- Monthly summary reports

\- Export to CSV and Excel

\- Generate pie and bar charts



\## Installation

pip install openpyxl matplotlib tabulate



\## Usage

python main.py add

python main.py list

python main.py summary --year 2026 --month 4

python main.py export excel --year 2026 --month 4

python main.py chart pie --year 2026 --month 4

python main.py chart bar --year 2026

python main.py delete --id 1

