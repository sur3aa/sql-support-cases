# SQL support cases

![A dashboard total of 118,500 loses 46,500 loaded twice and 8,000 of refunds, leaving the correct 64,000](assets/hero.svg)

[![tests](https://github.com/sur3aa/sql-support-cases/actions/workflows/tests.yml/badge.svg)](https://github.com/sur3aa/sql-support-cases/actions/workflows/tests.yml)

Two kinds of ticket that end up with whoever knows SQL: **"the report is wrong"** and **"the report is slow"**. Each case here starts with what the user said and ends with the query that explains it.

## The report is wrong

A tiny database, small enough to check by eye, with five faults in it.

| Case | What the user says | What went wrong |
| --- | --- | --- |
| [01](cases/01_wrong_day.sql) | An order is on the wrong day | Times are stored in UTC and read in Melbourne |
| [02](cases/02_missing_rows.sql) | An order was in the file but not in the system | The import dropped a line and still said "completed" |
| [03](cases/03_loaded_twice.sql) | Monday's sales have doubled | The same file was loaded twice |
| [04](cases/04_no_customer.sql) | The customer report is lower than the orders total | An `INNER JOIN` hides an order with an unknown customer |
| [05](cases/05_explain_the_total.sql) | Finance and the dashboard disagree | The dashboard counts second copies and refunds |

Each file explains the cause and the fix. The queries only read data.

## The report is slow

Half a million orders in Postgres. Each query is measured before and after the fix. "Pages" are the 8 KB blocks Postgres had to read, which is the fairer number, because time depends on how busy the computer is.

| Case | What the user says | What went wrong | Pages before | After |
| --- | --- | --- | ---: | ---: |
| [06](big/cases/06_index_ignored.sql) | The daily report used to open at once | A function around the date hides it from the index | 4,588 | 12 |
| [07](big/cases/07_customer_history.sql) | One customer is as slow as the whole list | Every order is read to show ten | 2,983 | 13 |
| [08](big/cases/08_last_page.sql) | Page 1 is quick, page 20,000 times out | `OFFSET` reads everything it skips | 4,740 | 4 |
| [09](big/cases/09_index_not_worth_it.sql) | Please add an index | Nothing. It was quick already, so the answer is no | 92 | 22 |
| [10](big/cases/10_empty_list.sql) | The list is empty and it can't be | One `NULL` inside `NOT IN` | 256 | 256 |

Case 09 started as a mistake of mine. I wrote it as a slow query that needed an index, and the measurement said otherwise.

## Repairing the data

Finding the second copy is the easy half. [This script](big/repairs/remove_second_load.sql) takes an import out again without breaking anything else. It removes only exact copies, because three of them had been refunded since. It keeps what it deletes, and it cancels itself if the counts aren't the ones agreed in the ticket. The tests change the data behind its back in eight ways to check that it does, and then run the undo.

The first undo had a fault of its own. It put the orders back but left the saved copies behind, so the repair could never be run again: it counted 1,994 rows and refused. Undo now moves the rows, and a test does the repair, the undo and the repair again.

## Run it

The first five cases need Python 3.10 or later and nothing else, because they use the SQLite that comes with it.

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

The large ones need Postgres. They rebuild a schema called `big` and touch nothing else:

```bash
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:17
pip install "psycopg[binary]"
python -m big.run
```

## Using another database

The joins, grouping and window function in cases 01 to 05 work the same way in MySQL 8 and SQL Server. The time zone line in case 01 is SQLite only: use `CONVERT_TZ` in MySQL or `AT TIME ZONE` in SQL Server.

## Run the tests

```bash
pip install pytest
python -m pytest
```

Set `DATABASE_URL` to include the large cases. They also check that the page counts in the table above are still what Postgres measures.

[`tests/break_it.py`](tests/break_it.py) then puts 23 faults into the queries and the repair, one at a time, such as forgetting daylight saving or not checking a count. The tests have to notice every one.

All names and numbers are invented. MIT licence.
