"""Doplní knowledge_vector úloh z anotace podle schůzky 30. 10. 2026.

VŠ kategorie 70:20:10, SŠ (a ZŠ) kategorie 50:30:20 (kategorie : vlastnosti
a typy : dovednosti), výpočet v engine/weights.py.

    DATABASE_URL=... python scripts/fill_knowledge_vectors.py            # nanečisto
    DATABASE_URL=... python scripts/fill_knowledge_vectors.py --commit   # zápis

Mění jen úlohy s prázdným vektorem (žádná nenulová váha). Ručně nastavené
vektory nechává být, úlohy bez kategorie přeskočí. Před zápisem uloží JSON
zálohu celé tabulky math_tasks (--backup-dir, výchozí .backups/) a zapisuje
v jedné transakci.
"""

import argparse
import collections
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sqlalchemy.orm.attributes import flag_modified  # noqa: E402

from database import init_db  # noqa: E402
from engine.weights import default_vector, level_of  # noqa: E402
from model import MathTask  # noqa: E402

COLUMNS = ["task_id", "content_latex", "results", "cognitive_load", "category",
           "knowledge_vector", "graph_vector", "irt_difficulty", "irt_discrimination",
           "properties", "task_type", "skills"]


def is_empty(kv):
    return not any(v for v in (kv or {}).values())


def backup(session, directory):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, f"math_tasks_full_{time.strftime('%Y%m%d_%H%M%S')}.json")
    rows = [{c: getattr(t, c) for c in COLUMNS} for t in session.query(MathTask).order_by(MathTask.task_id)]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    return path, len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="opravdu zapsat (jinak jen výpis)")
    ap.add_argument("--backup-dir", default=os.path.join(ROOT, ".backups"))
    ap.add_argument("--plan", default=None, help="kam uložit plán změn (JSON)")
    args = ap.parse_args()

    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("Chybí DATABASE_URL.")
    Session = init_db(url)
    s = Session()
    try:
        tasks = s.query(MathTask).order_by(MathTask.task_id).all()
        stats = collections.Counter()
        plan = {}
        for t in tasks:
            if not t.category:
                stats["bez kategorie (přeskočeno)"] += 1
                continue
            if not is_empty(t.knowledge_vector):
                stats["ručně nastavený vektor (beze změny)"] += 1
                continue
            vec = default_vector(t.category, t.properties, t.task_type, t.skills)
            if not vec:
                stats["kategorie mimo číselník (přeskočeno)"] += 1
                continue
            assert sum(vec.values()) == 100, (t.task_id, vec)
            plan[t.task_id] = vec
            stats[f"doplnit ({'SŠ 50:30:20' if level_of(t.category) == 'ss' else 'VŠ 70:20:10'})"] += 1

        print(f"Úloh celkem: {len(tasks)}")
        for k, v in sorted(stats.items()):
            print(f"  {k}: {v}")
        for tid in list(plan)[:3] + [k for k in plan if k.startswith("zsv_")][:1]:
            print(f"  příklad {tid}: {plan[tid]}")

        plan_path = args.plan or os.path.join(ROOT, "run", f"plan_knowledge_vectors_{time.strftime('%Y%m%d_%H%M%S')}.json")
        os.makedirs(os.path.dirname(plan_path), exist_ok=True)
        with open(plan_path, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=1)
        print(f"Plán změn: {plan_path}")

        if not args.commit:
            print("Nanečisto, nic se nezapsalo. Pro zápis spusť s --commit.")
            return

        path, n = backup(s, args.backup_dir)
        print(f"Záloha {n} úloh: {path}")
        by_id = {t.task_id: t for t in tasks}
        for tid, vec in plan.items():
            t = by_id[tid]
            t.knowledge_vector = vec
            flag_modified(t, "knowledge_vector")
        s.commit()
        print(f"Zapsáno: {len(plan)} úloh.")
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()


if __name__ == "__main__":
    main()
