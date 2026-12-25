"""Vypíše úlohy na testovanie do ulohy.json. Kód aplikácie len číta.

Bez argumentu berie úlohy z repozitára (tasks/). S argumentom berie
JSON export tabuľky math_tasks od kolegu:  python export_uloh.py export.json
"""
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    rows = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
else:
    sys.path.insert(0, str(here.parents[1]))
    from tasks import ALL_TASKS as rows
out = [{"task_id": t["task_id"], "results": t["results"]} for t in rows]
(here / "ulohy.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(out)} úloh, {sum(len(t['results']) for t in out)} odpovedí")
