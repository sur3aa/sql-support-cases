"""These need Postgres. They are skipped when DATABASE_URL isn't set."""
import os
import re

import pytest

psycopg = pytest.importorskip("psycopg")
if not os.environ.get("DATABASE_URL"):
    pytest.skip("DATABASE_URL is not set", allow_module_level=True)

from big.run import HERE, case_files, connect, parts, run_case, run_script  # noqa: E402

REPAIR = (HERE / "repairs/remove_second_load.sql").read_text(encoding="utf-8")
UNDO = REPAIR.split("-- To undo:")[1].split("--\n")[0].replace("--", "")


@pytest.fixture(scope="module")
def results():
    with connect() as db:
        run_script(db, (HERE / "build.sql").read_text(encoding="utf-8"))
        return {p.stem: run_case(db, p) for p in case_files()}


@pytest.fixture
def db():
    with connect() as c:
        run_script(c, (HERE / "build.sql").read_text(encoding="utf-8"))
        yield c


@pytest.mark.parametrize("case", ["06_index_ignored", "07_customer_history", "08_last_page"])
def test_the_fix_gives_the_same_answer_for_far_less_reading(results, case):
    before, after = results[case]
    assert before["rows"] == after["rows"] and before["rows"]
    assert after["pages"] * 20 < before["pages"]


def test_the_index_that_is_not_worth_it_was_quick_already(results):
    before, after = results["09_index_not_worth_it"]
    assert before["rows"] == after["rows"]
    assert before["pages"] < 200


def test_the_list_that_should_not_be_empty(results):
    before, after = results["10_empty_list"]
    assert before["rows"] == [(0,)]
    assert after["rows"] == [(18000,)]


@pytest.mark.parametrize("day, next_day", [
    ("2026-04-05", "2026-04-06"),  # 25 hours long in Melbourne
    ("2026-10-04", "2026-10-05"),  # 23 hours long
    ("2026-06-03", "2026-06-04"),  # an order came in at exactly midnight
])
def test_the_daily_report_gets_awkward_days_right(results, day, next_day):
    case = parts(HERE / "cases/06_index_ignored.sql")
    with connect() as db:
        slow, fast = (db.execute(case[k].replace("2026-06-03", next_day).replace("2026-06-02", day)).fetchall()
                      for k in ("before", "after"))
    assert slow == fast


def test_the_index_is_worth_it_once_the_waiting_orders_are_new(db):
    """Case 09 says no to the index, and says when to look again."""
    db.execute("UPDATE orders SET status = 'paid' WHERE status = 'waiting'")
    db.execute("UPDATE orders SET status = 'waiting' WHERE id BETWEEN 498751 AND 500000")
    db.execute("VACUUM ANALYZE orders")
    before, after = run_case(db, HERE / "cases/09_index_not_worth_it.sql")
    assert before["rows"] == after["rows"]
    assert before["pages"] > 1000 and after["pages"] < 50


def test_the_readme_has_the_numbers_that_were_measured(results):
    readme = (HERE.parent / "README.md").read_text(encoding="utf-8")
    table = re.findall(r"big/cases/(\w+)\.sql.*\| ([\d,]+) \| ([\d,]+) \|", readme)
    assert {name for name, _, _ in table} == set(results)
    for name, before, after in table:
        for written, measured in zip((before, after), results[name]):
            written = int(written.replace(",", ""))
            assert abs(written - measured["pages"]) <= max(3, written * 0.05), name


def everything(db):
    return db.execute("SELECT * FROM orders ORDER BY id").fetchall()


def count(db, where):
    return db.execute(f"SELECT count(*) FROM orders WHERE {where}").fetchone()[0]


def test_the_repair_removes_only_exact_copies_and_can_be_undone(db):
    before = everything(db)
    db.execute(REPAIR)
    assert count(db, "import_id = 900") == 3
    assert count(db, "import_id = 42") == 1000
    db.execute(UNDO)
    assert everything(db) == before


def test_the_repair_can_be_done_again_after_undoing_it(db):
    before = everything(db)
    db.execute(REPAIR)
    repaired = everything(db)
    db.execute(UNDO)
    db.execute(REPAIR)
    assert everything(db) == repaired
    db.execute(UNDO)
    db.execute(UNDO)  # pressed twice
    assert everything(db) == before


@pytest.mark.parametrize("surprise", [
    "UPDATE orders SET cents = cents + 1 WHERE id = 641020",  # somebody corrected a copy since the ticket
    "UPDATE orders SET customer_id = 5 WHERE id = 641020",
    "UPDATE orders SET ordered_at = ordered_at + interval '1 day' WHERE id = 641020",
    "DELETE FROM orders WHERE id = 41020",    # an original has gone
    "DELETE FROM orders WHERE id = 41003",    # an original of one of the three refunded since
    "DELETE FROM orders WHERE id = 641020",   # somebody has started cleaning up by hand
    "INSERT INTO orders VALUES (700000, 900, 'B-NEW', 5, 100, 'paid', now())",  # not a copy of anything
])
def test_the_repair_changes_nothing_when_the_numbers_are_not_as_agreed(db, surprise):
    db.execute(surprise)
    before = everything(db)
    with pytest.raises(psycopg.errors.RaiseException, match="Nothing was changed"):
        db.execute(REPAIR)
    db.execute("ROLLBACK")
    assert everything(db) == before


def test_the_repair_gives_up_when_somebody_is_using_a_row(db):
    before = everything(db)
    db.execute("SET statement_timeout = '20s'")
    with connect() as other:
        other.execute("BEGIN")
        other.execute("UPDATE orders SET status = 'refunded' WHERE id = 641020")
        with pytest.raises(psycopg.errors.LockNotAvailable):
            db.execute(REPAIR)
        db.execute("ROLLBACK")
        other.execute("ROLLBACK")
    assert everything(db) == before


def test_running_the_repair_twice_is_refused_or_harmless(db):
    db.execute(REPAIR)
    after = count(db, "true")
    db.execute(REPAIR)
    assert count(db, "true") == after
