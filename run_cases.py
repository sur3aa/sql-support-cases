"""Build the sample database in memory and run every support case against it."""
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent


def build_database():
    db = sqlite3.connect(":memory:")
    for name in ("schema.sql", "seed.sql"):
        db.executescript((HERE / name).read_text(encoding="utf-8"))
    return db


def run_case(db, path):
    """Run one case file. Returns the column names and the rows."""
    cursor = db.execute(path.read_text(encoding="utf-8"))
    return [c[0] for c in cursor.description], cursor.fetchall()


def case_files(wanted=""):
    return sorted(p for p in (HERE / "cases").glob("*.sql") if p.name.startswith(wanted))


def main():
    paths = case_files(sys.argv[1] if len(sys.argv) > 1 else "")
    if not paths:
        sys.exit("No case with that number. Try: python run_cases.py 03")
    db = build_database()
    for path in paths:
        columns, rows = run_case(db, path)
        table = [columns] + [[str(v) for v in r] for r in rows]
        widths = [max(len(r[i]) for r in table) for i in range(len(columns))]
        print(f"== {path.stem}")
        for r in table:
            print("  ".join(v.ljust(w) for v, w in zip(r, widths)).rstrip())
        print()


if __name__ == "__main__":
    main()
