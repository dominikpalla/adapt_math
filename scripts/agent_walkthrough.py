"""Agenti procházejí demo přes jeho HTTP API stejně jako prohlížeč a kontrolují pravidla.

    .venv/bin/python scripts/agent_walkthrough.py --base http://127.0.0.1:5055
    .venv/bin/python scripts/agent_walkthrough.py --base https://moodlefim.uhk.cz/adaptmath --steps 40

Každý agent (typ studenta z engine/simulate.py) založí studenta agent-<typ>-<čas>,
čte stav (GET /api/learn/<id>/state), sám rozhodne o odpovědi podle své skryté
znalosti a odešle ji (POST /answer) se správností, jistotou a nápovědou. Po
každém kroku kontroluje:
  - odpověď API je 200 a vrací úlohu nebo stav „hotovo“,
  - vybraná úloha patří do odemčené kategorie (maska),
  - všechna P jsou v [0.01, 0.99] a změnily se jen váhy úlohy,
  - po správné odpovědi P kategorie úlohy vzrostlo,
  - počet odpovědí roste o jednu a důvod výběru je ze známé množiny.
Navíc ověří chybové stavy (cizí úloha 409, neplatné ID 400) a změnu cíle.
Zprávu zapíše do reports/agenti_<datum>.md. Studenty agent-* po sobě smaže
(DELETE funguje jen pro ID začínající agent-).
"""

import argparse
import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine import core  # noqa: E402
from engine.simulate import PERSONAS, SimStudent  # noqa: E402

REASONS = {"target", "prerequisite", "boost", "repeat", "done", "advance"}


class Api:
    def __init__(self, base):
        self.base = base.rstrip("/")

    def call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                return e.code, json.loads(raw or b"{}")
            except ValueError:
                return e.code, {"raw": raw[:200].decode(errors="replace")}


def run_agent(api, persona, steps, target, preset, seed):
    lid = f"agent-{persona}-{int(time.time())}"
    problems, log = [], []
    st_code, st = api.call("POST", f"/api/learn/{lid}/reset", {"preset": preset, "target": target})
    if st_code != 200:
        return {"id": lid, "persona": persona, "problems": [f"reset → HTTP {st_code}"], "log": []}
    student = SimStudent(persona, seed=seed, preset=preset)
    reasons, goals, touched = {}, [], set()

    for step in range(1, steps + 1):
        task = st.get("task")
        sel = st.get("selection") or {}
        if sel.get("reason") not in REASONS:
            problems.append(f"krok {step}: neznámý důvod výběru {sel.get('reason')!r}")
        if not task:
            log.append(f"{step}. hotovo: {sel.get('reason_text')}")
            break
        cats = {c["name"]: c for c in st["categories"]}
        if not cats[task["category"]]["unlocked"]:
            problems.append(f"krok {step}: úloha {task['task_id']} je ze zamčené kategorie {task['category']}")
        info = core.TaskInfo(task["task_id"], task["category"], {v["name"]: v["w"] for v in task["vector"]},
                             float(task["b"]), float(task["a"] or 1.0))
        correct, conf, hint = student.respond(info)
        before = {c["name"]: c["p"] for c in st["categories"]}
        answered = st["stats"]["answered"]
        code, new = api.call("POST", f"/api/learn/{lid}/answer", {
            "task_id": task["task_id"], "correct": correct, "confidence": conf, "hint": hint,
            "time_spent": 30, "answers": [{"key": "agent", "value": persona}]})
        if code != 200:
            problems.append(f"krok {step}: answer → HTTP {code} {new}")
            break
        student.practice(info)
        touched.add(task["category"])
        if new["stats"]["answered"] != answered + 1:
            problems.append(f"krok {step}: počet odpovědí {answered} → {new['stats']['answered']}")
        changed = {c["name"] for c in new["last"]["changes"]}
        if not changed <= set(info.vector):
            problems.append(f"krok {step}: změnily se váhy mimo úlohu: {changed - set(info.vector)}")
        for c in new["last"]["changes"]:
            if not (core.P_MIN - 1e-9 <= c["after"] <= core.P_MAX + 1e-9):
                problems.append(f"krok {step}: P mimo meze {c}")
        after = {c["name"]: c["p"] for c in new["categories"]}
        if correct and after[task["category"]] <= before[task["category"]] and before[task["category"]] < core.P_MAX:
            problems.append(f"krok {step}: správná odpověď nezvýšila P kategorie {task['category']}")
        reasons[sel["reason"]] = reasons.get(sel["reason"], 0) + 1
        if not goals or goals[-1] != sel.get("goal"):
            goals.append(sel.get("goal"))
        log.append(f"{step}. {task['task_id']} ({task['category']}, b={task['b']:+.0f}, důvod {sel['reason']}) "
                   f"{'✓' if correct else '✗'} jistota {conf:.1f}{' nápověda' if hint else ''}: "
                   f"P {before[task['category']]:.2f} → {after[task['category']]:.2f}")
        st = new

    est = {c["name"]: c["p"] for c in st["categories"]}
    mae = statistics.mean(abs(est[c] - student.true[c]) for c in touched) if touched else None
    return {
        "id": lid, "persona": persona, "label": PERSONAS[persona]["label"], "problems": problems, "log": log,
        "answered": st["stats"]["answered"], "accuracy": st["stats"]["accuracy"],
        "mastered": st["stats"]["mastered"], "unlocked": st["stats"]["unlocked"],
        "reasons": reasons, "goals": [g for g in goals if g], "mae": mae,
    }


def edge_cases(api):
    out = []
    lid = f"agent-edge-{int(time.time())}"
    code, st = api.call("POST", f"/api/learn/{lid}/reset", {"preset": "novacek", "target": "group:derivace"})
    out.append(("založení studenta s cílem Derivace", code == 200 and st["target"] == "group:derivace", code))
    code, _ = api.call("POST", f"/api/learn/{lid}/answer", {"task_id": "neexistuje", "correct": True})
    out.append(("odpověď na jinou než aktuální úlohu → 409", code == 409, code))
    code, _ = api.call("POST", f"/api/learn/{lid}/answer", {"task_id": st["task"]["task_id"], "correct": True, "confidence": "x"})
    out.append(("nečíselná jistota → 400", code == 400, code))
    code, _ = api.call("GET", "/api/learn/ne%20platne!/state")
    out.append(("neplatné ID studenta → 400", code == 400, code))
    code, st2 = api.call("POST", f"/api/learn/{lid}/target", {"target": "Limita - LVL (krácení)"})
    ok = code == 200 and st2["selection"]["reason"] in ("prerequisite", "target")
    out.append(("změna cíle na zamčenou kategorii vede přes prerekvizity", ok, code))
    code, st3 = api.call("POST", f"/api/learn/{lid}/target", {"target": "neexistujici"})
    out.append(("neznámý cíl → celé kurikulum", code == 200 and st3["target"] is None, code))
    code, st4 = api.call("POST", f"/api/learn/{lid}/autopilot", {"persona": "silny", "steps": 5})
    out.append(("autopilot 5 kroků", code == 200 and st4["stats"]["answered"] == 5, code))
    api.call("DELETE", f"/api/learn/{lid}")
    code, _ = api.call("DELETE", "/api/learn/demo-ui")
    out.append(("mazání cizího (ne agent-*) studenta odmítnuto → 403", code == 403, code))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:5055")
    ap.add_argument("--steps", type=int, default=40)
    ap.add_argument("--target", default="group:limita")
    ap.add_argument("--preset", default="absolvent_ss")
    ap.add_argument("--out")
    args = ap.parse_args()
    api = Api(args.base)

    results = [run_agent(api, p, args.steps, args.target, args.preset, seed=i + 1) for i, p in enumerate(PERSONAS)]
    edges = edge_cases(api)

    all_ok = not any(r["problems"] for r in results) and all(ok for _, ok, _ in edges)
    lines = [f"# Průchod dema agenty ({time.strftime('%d. %m. %Y %H:%M')})", "",
             f"Server `{args.base}`, cíl `{args.target}`, start `{args.preset}`, {args.steps} odpovědí na agenta.",
             "", f"**Výsledek: {'vše v pořádku' if all_ok else 'nalezeny problémy'}.**", "",
             "| Agent | Odpovědí | Úspěšnost | Zvládnuto kategorií | Odemčeno | Chyba odhadu | Důvody výběru | Problémy |",
             "|---|---:|---:|---:|---:|---:|---|---:|"]
    for r in results:
        acc = f"{r['accuracy']:.0%}" if r.get("accuracy") is not None else "–"
        mae = f"{r['mae']:.3f}" if r.get("mae") is not None else "–"
        rs = ", ".join(f"{k} {v}" for k, v in sorted(r.get("reasons", {}).items()))
        lines.append(f"| {r.get('label', r['persona'])} | {r.get('answered', 0)} | {acc} | {r.get('mastered', 0)} | "
                     f"{r.get('unlocked', 0)} | {mae} | {rs} | {len(r['problems'])} |")
    lines += ["", "## Chybové stavy a ovládání", "", "| Kontrola | Výsledek | HTTP |", "|---|---|---:|"]
    lines += [f"| {name} | {'v pořádku' if ok else 'CHYBA'} | {code} |" for name, ok, code in edges]
    for r in results:
        lines += ["", f"## {r.get('label', r['persona'])} (`{r['id']}`)", ""]
        if r.get("goals"):
            lines += ["Postup mezicílů: " + " → ".join(r["goals"]), ""]
        if r["problems"]:
            lines += ["Problémy:", ""] + [f"* {p}" for p in r["problems"]] + [""]
        lines += ["```"] + r["log"] + ["```"]
    out = args.out or os.path.join(ROOT, "reports", f"agenti_{time.strftime('%Y%m%d')}.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:16 + len(edges)]))
    print(f"\nZpráva: {out}")
    for r in results:
        api.call("DELETE", f"/api/learn/{r['id']}")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
