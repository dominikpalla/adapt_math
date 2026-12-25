"""
Sloupce site a course_id v learner_interactions (docs/MOODLE_RESULTS_SPEC.md).

create_all nepřidává sloupce do existující tabulky, proto se skript pouští před
restartem nové verze. Sloupce smí být prázdné, takže stará verze běží dál.

Idempotentní: druhé spuštění nic nezmění. Data v tabulce nemění.
Transakce: buď vše, nebo nic.

Použití:
    DATABASE_URL=... python scripts/migrate_add_course.py             # dry-run
    DATABASE_URL=... python scripts/migrate_add_course.py --commit
"""

import argparse
import os
import sys

from sqlalchemy import create_engine, inspect, text

TABLE = "learner_interactions"
INDEX = "ix_learner_interactions_course"
COLUMNS = {"site": "VARCHAR(32)", "course_id": "VARCHAR(18)"}


def missing_steps(conn):
    insp = inspect(conn)
    if not insp.has_table(TABLE):
        sys.exit(f"Tabulka {TABLE} neexistuje, vytvoří ji aplikace při startu.")
    have = {c["name"] for c in insp.get_columns(TABLE)}
    steps = [f"ALTER TABLE {TABLE} ADD COLUMN {name} {kind}"
             for name, kind in COLUMNS.items() if name not in have]
    if INDEX not in {i["name"] for i in insp.get_indexes(TABLE)}:
        steps.append(f"CREATE INDEX {INDEX} ON {TABLE} (site, course_id)")
    return steps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="opravdu zapsat")
    args = ap.parse_args()
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("Chybí DATABASE_URL v prostředí.")
    with create_engine(url).begin() as conn:
        steps = missing_steps(conn)
        for sql in steps:
            print(sql)
            if args.commit:
                conn.execute(text(sql))
    if not steps:
        print("Nic k provedení, tabulka je aktuální.")
    elif not args.commit:
        print("Nanečisto, nic se nezapsalo. Zápis: --commit")


if __name__ == "__main__":
    main()
