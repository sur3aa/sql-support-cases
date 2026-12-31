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


def test_every_expected_case_has_a_file():
    assert {p.stem for p in case_files()} == set(EXPECTED)


def test_the_totals_add_up():
    _, [(dashboard, copies, refunds, correct)] = run_case(build_database(), case_files("05")[0])
    assert dashboard - copies - refunds == correct
