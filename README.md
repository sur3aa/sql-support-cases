# SQL support cases

![A dashboard total of 118500, less 46500 of second copies and 8000 of refunds, gives a correct total of 64000](assets/preview.png)

[![tests](https://github.com/sur3aa/sql-support-cases/actions/workflows/tests.yml/badge.svg)](https://github.com/sur3aa/sql-support-cases/actions/workflows/tests.yml)

"The report is wrong" can mean several different things. This project has five versions of that ticket, a small sample database with each fault in it, and the query that finds the cause.

| Case | What the user says | What went wrong |
| --- | --- | --- |
| [01](cases/01_wrong_day.sql) | An order is on the wrong day | Times are stored in UTC and read in Melbourne |
| [02](cases/02_missing_rows.sql) | An order was in the file but not in the system | The import dropped a line and still said "completed" |
| [03](cases/03_loaded_twice.sql) | Monday's sales have doubled | The same file was loaded twice |
| [04](cases/04_no_customer.sql) | The customer report is lower than the orders total | An `INNER JOIN` hides an order with an unknown customer |
| [05](cases/05_explain_the_total.sql) | Finance and the dashboard disagree | The dashboard counts second copies and refunds |

Each file explains the cause and the fix. The queries only read data.

## Run it

You need Python 3.10 or later. There is nothing to install, because it uses the SQLite that comes with Python.

```bash
python run_cases.py       # every case
python run_cases.py 05    # one case
```

```text
== 05_explain_the_total
dashboard_total  second_copies  refunds  correct_total
118500           46500          8000     64000
```

Amounts are in cents. The dashboard total, minus second copies and refunds, gives the correct total.

## Using another database

The joins, grouping and window function work the same way in MySQL 8 and SQL Server. The time zone line in case 01 is SQLite only: use `CONVERT_TZ` in MySQL or `AT TIME ZONE` in SQL Server.

## Run the tests

```bash
pip install pytest
python -m pytest
```

All names and numbers are invented. MIT licence.
