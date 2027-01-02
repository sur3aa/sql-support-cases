"""Put one fault at a time into the queries and the repair, and check that the tests notice.

    python tests/break_it.py

Without DATABASE_URL, only the faults in the small cases are tried.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPAIR = "big/repairs/remove_second_load.sql"
AGREED = "(removed, kept, originals) IS DISTINCT FROM (997, 3, 1000)"

SMALL = [
    ("the day changes an hour late", "cases/01_wrong_day.sql", "WHERE date(ordered_utc) <> date(ordered_utc, '+10 hours')",
     "WHERE date(ordered_utc) <> date(ordered_utc, '+9 hours')"),
    ("a line dropped from one file is hidden by the other", "cases/02_missing_rows.sql",
     "o.import_id = l.import_id\n    AND ", ""),
    ("an order loaded twice isn't listed", "cases/03_loaded_twice.sql", "COUNT(*) > 1", "COUNT(*) > 2"),
    ("an order with an unknown customer stays hidden", "cases/04_no_customer.sql", "LEFT JOIN", "JOIN"),
    ("the last copy counts, not the first", "cases/05_explain_the_total.sql",
     "ORDER BY import_id, id)", "ORDER BY import_id DESC, id)"),
    ("a refund is taken off once for each copy", "cases/05_explain_the_total.sql",
     "copy_no = 1 AND status = 'refunded'", "status = 'refunded'"),
    ("refunds count as sales", "cases/05_explain_the_total.sql", "copy_no = 1 AND status <> 'refunded'", "copy_no = 1"),
]
BIG = [
    ("the daily report forgets daylight saving", "big/cases/06_index_ignored.sql",
     ">= timestamp '2026-06-02' AT TIME ZONE 'Australia/Melbourne'", ">= timestamp '2026-06-02' AT TIME ZONE 'Etc/GMT-10'"),
    ("an order at midnight is in two reports", "big/cases/06_index_ignored.sql", "ordered_at <  ", "ordered_at <= "),
    ("the new index is on the wrong column", "big/cases/07_customer_history.sql",
     "ON orders (customer_id, ordered_at DESC, id DESC)", "ON orders (cents)"),
    ("the next page repeats the last row", "big/cases/08_last_page.sql", "id > 400000", "id >= 400000"),
    ("the index from case 09 is on the wrong column", "big/cases/09_index_not_worth_it.sql",
     "ON orders (ordered_at, id) WHERE status = 'waiting'", "ON orders (cents)"),
    ("one NULL empties the list", "big/cases/10_empty_list.sql",
     "WHERE NOT EXISTS (SELECT FROM customers AS r WHERE r.referred_by = c.id)",
     "WHERE c.id NOT IN (SELECT referred_by FROM customers)"),
    ("a number in the README is out of date", "README.md", "| 4,588 | 12 |", "| 2,588 | 12 |"),
    ("the repair removes copies refunded since", REPAIR, "extra.cents, extra.status, extra.ordered_at", "extra.cents, original.status, extra.ordered_at"),
    ("the repair removes copies with another amount", REPAIR, "extra.customer_id, extra.cents,", "extra.customer_id, original.cents,"),
    ("the repair removes copies with another customer", REPAIR, "extra.order_ref, extra.customer_id,", "extra.order_ref, original.customer_id,"),
    ("the repair removes copies with another date", REPAIR, "extra.status, extra.ordered_at)", "extra.status, original.ordered_at)"),
    ("the repair doesn't check how many it removed", REPAIR, AGREED, "(kept, originals) IS DISTINCT FROM (3, 1000)"),
    ("the repair doesn't check how many are left", REPAIR, AGREED, "(removed, originals) IS DISTINCT FROM (997, 1000)"),
    ("the repair doesn't check the originals", REPAIR, AGREED, "(removed, kept) IS DISTINCT FROM (997, 3)"),
    ("the repair waits for ever for a locked row", REPAIR, "lock_timeout = '3s'", "lock_timeout = '0'"),
    ("undo leaves the saved copies behind", REPAIR,
     "WITH back AS (DELETE FROM big.removed_orders WHERE ticket = 'TICKET-1' RETURNING *)",
     "WITH back AS (SELECT * FROM big.removed_orders WHERE ticket = 'TICKET-1')"),
]


def passes(test_file):
    run = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", test_file]
    result = subprocess.run(run, cwd=ROOT, capture_output=True, text=True)
    if result.returncode not in (0, 1):  # anything else means the tests never ran
        sys.exit(result.stdout + result.stderr)
    return result.returncode == 0


def main():
    big = bool(os.environ.get("DATABASE_URL"))
    groups = [(SMALL, "tests/test_cases.py")] + ([(BIG, "tests/test_big.py")] if big else [])
    missed = tried = 0
    for faults, test_file in groups:
        if not passes(test_file):
            sys.exit(f"{test_file} fails before anything is broken")
        for name, file, old, new in faults:
            path = ROOT / file
            good = path.read_bytes()
            text = good.decode("utf-8").replace("\r\n", "\n")
            if text.count(old) != 1:
                sys.exit(f"{name}: the text to change is in {file} {text.count(old)} times, not once")
            try:
                path.write_bytes(text.replace(old, new).encode("utf-8"))
                noticed = not passes(test_file)
            finally:
                path.write_bytes(good)
            print("noticed " if noticed else "MISSED  ", name, flush=True)
            tried, missed = tried + 1, missed + (not noticed)
    print(f"\n{tried - missed} of {tried} faults noticed" + ("" if big else f". {len(BIG)} more need Postgres"))
    sys.exit(missed > 0)


if __name__ == "__main__":
    main()
