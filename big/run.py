"""Run the large cases on Postgres, and measure each query before and after its fix.

    python -m big.run

Rebuilds the schema "big" in the database that DATABASE_URL points to. Nothing else is touched.
"""
import json
import os
import re
from pathlib import Path

import psycopg

HERE = Path(__file__).parent
DEFAULT = "postgresql://postgres:postgres@localhost:5432/postgres"


def connect():
    db = psycopg.connect(os.environ.get("DATABASE_URL", DEFAULT), autocommit=True)
    db.execute("SET search_path = big")
    db.execute("SET max_parallel_workers_per_gather = 0")  # so two runs read the same pages
    return db


def run_script(db, sql):
    """One statement at a time, because VACUUM and CREATE INDEX CONCURRENTLY refuse to share."""
    for statement in re.split(r";\s*\n", re.sub(r"--.*", "", sql)):
        if statement.strip():
            db.execute(statement)


def parts(path):
    """Split a case file at its '-- @before', '-- @change' and '-- @after' lines."""
    found = re.split(r"^-- @(\w+)\n", path.read_text(encoding="utf-8"), flags=re.M)
    return dict(zip(found[1::2], found[2::2]))


def measure(db, query):
    """Pages read, time and the answer. Pages don't depend on how busy the computer is; time does."""
    query = query.strip().rstrip(";")
    rows = db.execute(query).fetchall()
    plan = db.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + query).fetchone()[0]
    plan = (json.loads(plan) if isinstance(plan, str) else plan)[0]
    top = plan["Plan"]
    return {"pages": top["Shared Hit Blocks"] + top["Shared Read Blocks"], "ms": plan["Execution Time"], "rows": rows}


def run_case(db, path):
    p = parts(path)
    before = measure(db, p["before"])
    if "change" in p:
        run_script(db, p["change"])
        db.execute("VACUUM ANALYZE orders")
    return before, measure(db, p["after"])


def case_files():
    return sorted((HERE / "cases").glob("*.sql"))


def main():
    with connect() as db:
        run_script(db, (HERE / "build.sql").read_text(encoding="utf-8"))
        print(f"{'case':<22}{'pages before':>14}{'after':>8}{'ms before':>12}{'after':>8}")
        for path in case_files():
            b, a = run_case(db, path)
            print(f"{path.stem:<22}{b['pages']:>14,}{a['pages']:>8,}{b['ms']:>12.1f}{a['ms']:>8.1f}")


if __name__ == "__main__":
    main()
