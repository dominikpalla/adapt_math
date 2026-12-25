"""Výsledky kurzu pro Moodle: počet odpovědí a zvládnuté kategorie.

    GET /results?v=1&course_id=…&groups=derivace,limita&ts=…&nonce=…&sig=…

Podle docs/MOODLE_RESULTS_SPEC.md. Požadavek posílá server Moodlu, ne prohlížeč.
Podepisuje se stejným klíčem jako /launch, ale zpráva začíná slovem "results",
takže podpis jednoho endpointu neplatí pro druhý:

    sig = HMAC-SHA256(ADAPTMATH_LAUNCH_SECRET, "results|v|course_id|groups|ts|nonce")

Každý Moodle má vlastní klíč a dostane jen výsledky svých kurzů.
Při chybě 403 bez podrobností, důvod jen do logu. Neznámá skupina vrací 400.
Odhad P, jednotlivé odpovědi, jistota ani čas řešení se neposílají.
"""

import hashlib
import hmac
import logging
import re
import time

from flask import Blueprint, jsonify, request

import moodle_launch
from engine import core, mask
from model import LearnerInteraction, LearnerProfile, MathTask
from moodle_launch import CLOCK_SKEW, MAX_AGE, LaunchError
from tasks.knowledge_weights import TASK_CATEGORIES, WEIGHT_GROUPS

bp = Blueprint("results", __name__)
log = logging.getLogger("adaptmath.launch.results")  # dědí výstup z moodle_launch
SessionLocal = None

FIELDS = ("v", "course_id", "groups", "ts", "nonce")
FORMAT = {
    "v": re.compile(r"1"),
    "course_id": re.compile(r"[0-9]{1,18}"),
    "groups": re.compile(r"([a-z]+(,[a-z]+)*)?"),
    "ts": re.compile(r"[0-9]{1,12}"),
    "nonce": re.compile(r"[0-9a-f]{32}"),
}
GROUPS = {WEIGHT_GROUPS[c] for c in TASK_CATEGORIES}


def init(app, session_factory):
    global SessionLocal
    SessionLocal = session_factory
    app.register_blueprint(bp)


def sign(secret, params):
    message = "|".join(["results"] + [str(params[f]) for f in FIELDS])
    return hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()


def check_request(params, secret, now):
    """Ověří podpis, formát a stáří. Vrátí hodnoty, jinak vyhodí LaunchError."""
    if not secret:
        raise LaunchError("launch secret not configured")
    missing = [f for f in FIELDS + ("sig",) if params.get(f) is None]  # groups smí být prázdné
    if missing:
        raise LaunchError("missing parameters: " + ",".join(missing))
    if not hmac.compare_digest(sign(secret, params).encode("utf-8"), params["sig"].encode("utf-8")):
        raise LaunchError("bad signature")
    bad = [f for f, rx in FORMAT.items() if not rx.fullmatch(params[f])]
    if bad:
        raise LaunchError("bad format: " + ",".join(bad))
    age = now - int(params["ts"])
    if age > MAX_AGE:
        raise LaunchError(f"request expired ({age:.0f} s)")
    if age < -CLOCK_SKEW:
        raise LaunchError(f"request from the future ({-age:.0f} s)")
    return {f: params[f] for f in FIELDS}


def is_counted(answers):
    """Započítává se správná i chybná odpověď, ne „Nevím“ (prázdný seznam) ani autopilot (dict)."""
    return isinstance(answers, list) and len(answers) > 0


def in_groups(category, selection, groups):
    """Odpověď patří ke skupinám, když je z nich úloha nebo cíl, kvůli kterému ji engine zadal.

    Díky cíli se počítají i prerekvizity, přes které engine studenta k tématu vede.
    """
    goal = (selection or {}).get("goal")
    return not groups or bool({WEIGHT_GROUPS.get(category), WEIGHT_GROUPS.get(goal)} & groups)


def practicable_categories(pool, groups):
    """Kategorie s úlohami v daných skupinách, v pořadí číselníku. Prázdné skupiny = všechny."""
    with_tasks = {t.category for t in pool}
    return [c for c in TASK_CATEGORIES if c in with_tasks and (not groups or WEIGHT_GROUPS[c] in groups)]


def locked(mastery, pool, categories, params):
    """None, když maska studentovi otevírá aspoň jednu z kategorií. Jinak skupiny, které
    první z nich (podle kurikula) ještě vyžaduje (needs), a ty, přes které k ní teď vede cesta (next)."""
    if not categories:
        return None
    view, practicable = core._mask_view(mastery, pool, params)
    args = core._mask_args(params)
    if any(mask.is_unlocked(c, view, **args) for c in categories):
        return None
    goal = core.curriculum_order(categories)[0]
    path = [c for c in mask.frontier_towards(goal, view, **args) if c in practicable]
    unmet = [c for c in mask.unmet_prerequisites(goal, view, **args) if c in practicable] or path
    order = list(dict.fromkeys(WEIGHT_GROUPS[c] for c in TASK_CATEGORIES))
    return {"needs": sorted({WEIGHT_GROUPS[c] for c in unmet}, key=order.index),
            "next": sorted({WEIGHT_GROUPS[c] for c in path}, key=order.index)}


def course_results(db, site, course_id, groups, categories, pool):
    """Studenti s aspoň jednou započtenou odpovědí v kurzu. Ve vybraných skupinách může být nula odpovědí."""
    in_course = (LearnerInteraction.site == site, LearnerInteraction.course_id == course_id)
    answered, last = {}, {}
    rows = (db.query(LearnerInteraction.learner_id, LearnerInteraction.answers, LearnerInteraction.ts,
                     LearnerInteraction.category, LearnerInteraction.selection)
            .filter(*in_course))
    for pid, answers, ts, category, selection in rows:
        if not is_counted(answers):
            continue
        answered.setdefault(pid, 0)
        if in_groups(category, selection, groups):
            answered[pid] += 1
            last[pid] = max(last.get(pid, 0), ts)
    if not answered:
        return []

    params = core.Params()
    mastery = dict(db.query(LearnerProfile.learner_id, LearnerProfile.mastery)
                   .filter(LearnerProfile.learner_id.in_(
                       db.query(LearnerInteraction.learner_id).filter(*in_course))).tuples())
    return [{
        "pid": pid,
        "answered": answered[pid],
        "mastered": sum(1 for c in categories
                        if mastery[pid].get(c, params.p0) >= params.mastery_threshold),
        "total": len(categories),
        "last_answer_at": int(last[pid]) if pid in last else None,
        "locked": locked(mastery[pid], pool, categories, params),
    } for pid in sorted(answered)]


@bp.route("/results")
def results():
    now = time.time()
    try:
        site, secret = moodle_launch.find_site(request.args, sign, FIELDS)
        data = check_request(request.args, secret, now)
        moodle_launch._use_nonce(data["nonce"], now)
    except LaunchError as e:
        log.warning("results rejected: %s (ip %s)", e, request.remote_addr)
        return "Přístup odepřen.", 403
    groups = set(filter(None, data["groups"].split(",")))
    unknown = sorted(groups - GROUPS)
    if unknown:
        return jsonify({"error": "Unknown groups: " + ",".join(unknown)}), 400
    db = SessionLocal()
    try:
        pool = core.build_pool(db.query(MathTask).all())
        categories = practicable_categories(pool, groups)
        students = course_results(db, site, data["course_id"], groups, categories, pool)
        newcomer = locked(core.initial_mastery(core.Params()), pool, categories, core.Params())
    finally:
        db.close()
    log.info("results ok: moodle %s, course %s, students %d", site, data["course_id"], len(students))
    r = jsonify({"v": 1, "course_id": data["course_id"], "generated_at": int(now),
                 "categories": categories, "newcomer_locked": newcomer, "students": students})
    r.headers["Cache-Control"] = "no-store"
    return r
