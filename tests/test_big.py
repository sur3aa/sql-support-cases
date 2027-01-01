"""These need Postgres. They are skipped when DATABASE_URL isn't set."""
import os

import pytest

psycopg = pytest.importorskip("psycopg")
if not os.environ.get("DATABASE_URL"):
    pytest.skip("DATABASE_URL is not set", allow_module_level=True)

from big.run import HERE, case_files, connect, run_case, run_script  # noqa: E402

REPAIR = (HERE / "repairs/remove_second_load.sql").read_text(encoding="utf-8")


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


def count(db, where):
    return db.execute(f"SELECT count(*) FROM orders WHERE {where}").fetchone()[0]


def test_the_repair_removes_only_exact_copies_and_can_be_undone(db):
    before = db.execute("SELECT * FROM orders ORDER BY id").fetchall()
    db.execute(REPAIR)
    assert count(db, "import_id = 900") == 3
    assert count(db, "import_id = 42") == 1000
    undo = REPAIR.split("-- To undo:")[1].replace("--", "")
    db.execute(undo)
    assert db.execute("SELECT * FROM orders ORDER BY id").fetchall() == before


@pytest.mark.parametrize("surprise", [
    "UPDATE orders SET cents = cents + 1 WHERE id = 641020",  # somebody corrected a copy since the ticket
    "DELETE FROM orders WHERE id = 41020",                    # an original has gone
])
def test_the_repair_changes_nothing_when_the_numbers_are_not_as_agreed(db, surprise):
    db.execute(surprise)
    before = count(db, "true")
    with pytest.raises(psycopg.errors.RaiseException, match="Nothing was changed"):
        db.execute(REPAIR)
    db.execute("ROLLBACK")
    assert count(db, "true") == before


def test_running_the_repair_twice_is_refused_or_harmless(db):
    db.execute(REPAIR)
    after = count(db, "true")
    db.execute(REPAIR)
    assert count(db, "true") == after
