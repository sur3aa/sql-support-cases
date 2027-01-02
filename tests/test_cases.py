import pytest

from run_cases import build_database, case_files, run_case

EXPECTED = {
    "01_wrong_day": [("A-1003", "2026-06-01", "2026-06-02"), ("A-1007", "2026-06-02", "2026-06-03")],
    "02_missing_rows": [("orders_0602.csv", 3, "A-1006", 9900)],
    "03_loaded_twice": [("A-1001", 2, 1, 3), ("A-1002", 2, 1, 3), ("A-1003", 2, 1, 3)],
    "04_no_customer": [("A-1005", 9, 15000)],
    "05_explain_the_total": [(118500, 46500, 8000, 64000)],
}


@pytest.mark.parametrize("path", case_files(), ids=lambda p: p.stem)
def test_case_finds_the_fault(path):
    _, rows = run_case(build_database(), path)
    assert rows == EXPECTED[path.stem]


def ask(case, *changes):
    """Run one case after something in the data has changed."""
    db = build_database()
    for change in changes:
        db.execute(change)
    return run_case(db, case_files(case)[0])[1]


def test_a_new_day_starts_at_midnight_in_melbourne():
    rows = ask("01", "UPDATE orders SET ordered_utc = '2026-06-01 13:59:59' WHERE id = 3",
               "UPDATE orders SET ordered_utc = '2026-06-01 14:00:00' WHERE id = 9")
    assert [r for r in rows if r[0] == "A-1003"] == [("A-1003", "2026-06-01", "2026-06-02")]
    rows = ask("01", "UPDATE orders SET ordered_utc = '2026-06-01 13:59:59' WHERE order_ref = 'A-1003'")
    assert [r[0] for r in rows] == ["A-1007"]


def test_a_line_dropped_from_one_file_is_not_hidden_by_the_other():
    assert ("orders_0601.csv", 2, "A-1002", 4500) in ask("02", "DELETE FROM orders WHERE id = 8")


def test_a_refund_on_both_copies_is_taken_off_once():
    assert ask("05", "UPDATE orders SET status = 'refunded' WHERE order_ref = 'A-1001'") == [
        (118500, 46500, 20000, 52000)]


def test_the_copy_that_counts_is_the_first_one_loaded():
    assert ask("05", "UPDATE orders SET amount_cents = 13000 WHERE id = 7") == [(119500, 47500, 8000, 64000)]


def test_every_expected_case_has_a_file():
    assert {p.stem for p in case_files()} == set(EXPECTED)


def test_the_totals_add_up():
    _, [(dashboard, copies, refunds, correct)] = run_case(build_database(), case_files("05")[0])
    assert dashboard - copies - refunds == correct
