"""Lokální vývojová DB v SQLite naplněná ze zálohy úloh (JSON z .backups/).

    .venv/bin/python scripts/dev_sqlite.py [cesta/k/zaloze.json]
    DATABASE_URL=sqlite:///run/dev.db .venv/bin/python app.py

Bez argumentu vezme nejnovější .backups/math_tasks_full_*.json. Stávající
run/dev.db přepíše; produkční ani dockerová DB se nemění.
"""

import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import init_db  # noqa: E402
from model import MathTask  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "run", "dev.db")


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else max(glob.glob(os.path.join(ROOT, ".backups", "math_tasks_full_*.json")))
    rows = json.load(open(src, encoding="utf-8"))
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    Session = init_db(f"sqlite:///{DB_PATH}")
    s = Session()
    cols = {c.name for c in MathTask.__table__.columns}
    for r in rows:
        s.add(MathTask(**{k: v for k, v in r.items() if k in cols}))
    s.commit()
    print(f"{len(rows)} úloh z {os.path.basename(src)} → {DB_PATH}")


if __name__ == "__main__":
    main()
