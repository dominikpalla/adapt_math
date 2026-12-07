"""Export odpovědí studenta z dema /learn (jen čtení databáze).

    DATABASE_URL=... .venv/bin/python scripts/export_learner.py jirka --out exporty/

Najde studenty, jejichž ID obsahuje zadaný text (bez ohledu na velikost písmen),
a pro každého zapíše:
  <id>.json  profil a všechny odpovědi i se zadáním a správnými výsledky úloh,
  <id>.csv   přehled po odpovědích (co student zadal, co je správně, výsledek).
Do databáze nic nezapisuje (transakce jen pro čtení, žádný commit).
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model import LearnerProfile, LearnerInteraction, MathTask  # noqa: E402


def expected_of(result):
    """Správná odpověď jedné části úlohy v čitelné podobě."""
    if result.get("type") == "multiple_choice" or result.get("options"):
        key = result.get("expected")
        label = next((o.get("label_latex") for o in result.get("options", []) if o.get("key") == key), "")
        return f"{key}: {label}"
    return result.get("expected_latex") or result.get("expected") or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern")
    ap.add_argument("--out", default="exporty")
    args = ap.parse_args()

    engine = create_engine(os.environ["DATABASE_URL"])
    session = sessionmaker(bind=engine)()
    if engine.dialect.name == "postgresql":
        session.execute(text("SET TRANSACTION READ ONLY"))

    profiles = (session.query(LearnerProfile)
                .filter(LearnerProfile.learner_id.ilike(f"%{args.pattern}%"))
                .order_by(LearnerProfile.learner_id).all())
    if not profiles:
        print(f"Žádný student s ID obsahujícím „{args.pattern}“.")
        session.rollback()
        return
    os.makedirs(args.out, exist_ok=True)

    for prof in profiles:
        rows = (session.query(LearnerInteraction)
                .filter_by(learner_id=prof.learner_id)
                .order_by(LearnerInteraction.ts, LearnerInteraction.id).all())
        tasks = {t.task_id: t for t in session.query(MathTask)
                 .filter(MathTask.task_id.in_({r.task_id for r in rows})).all()}
        items = []
        for i, r in enumerate(rows, 1):
            t = tasks.get(r.task_id)
            items.append({
                "n": i,
                "cas": datetime.fromtimestamp(r.ts).strftime("%Y-%m-%d %H:%M:%S"),
                "task_id": r.task_id,
                "kategorie": r.category,
                "vyhodnoceno_spravne": r.correct,
                "odpoved_studenta": r.answers,
                "jistota": r.confidence,
                "napoveda": r.hint,
                "cas_s": r.time_spent,
                "pravidlo": r.rule,
                "zadani_latex": t.content_latex if t else None,
                "vysledky_ulohy": t.results if t else None,
            })
        base = os.path.join(args.out, prof.learner_id)
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump({
                "learner_id": prof.learner_id,
                "zalozen": datetime.fromtimestamp(prof.created_at).strftime("%Y-%m-%d %H:%M:%S"),
                "preset": prof.preset, "cil": prof.target, "pravidlo": prof.rule,
                "odpovedi": items,
            }, f, ensure_ascii=False, indent=1)
        with open(base + ".csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["n", "cas", "uloha", "kategorie", "vyhodnoceno", "cast", "student zadal",
                        "spravne je", "jistota", "napoveda"])
            for it in items:
                given = {a.get("key"): a.get("value") for a in (it["odpoved_studenta"] or [])
                         if isinstance(a, dict)}
                parts = it["vysledky_ulohy"] or [{}]
                for res in parts:
                    w.writerow([it["n"], it["cas"], it["task_id"], it["kategorie"],
                                "správně" if it["vyhodnoceno_spravne"] else "chybně",
                                res.get("key", ""), given.get(res.get("key"), ""), expected_of(res),
                                it["jistota"], "ano" if it["napoveda"] else ""])
        wrong = sum(1 for it in items if not it["vyhodnoceno_spravne"])
        print(f"{prof.learner_id}: {len(items)} odpovědí, {wrong} vyhodnoceno chybně → {base}.json, .csv")
    session.rollback()


if __name__ == "__main__":
    main()
