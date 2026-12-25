"""Demo adaptivního učení: /learn/<learner_id>, studenti z Moodlu na /moodle.

Demo pro tým je bez přihlášení, ID studenta nese URL. Studenti z Moodlu se
přihlašují podepsaným odkazem (/launch, moodle_launch.py) a jejich ID je
pseudonym z pluginu (64 hex znaků). Takové ID pustí _check_id jen tomu, komu
patří session; URL samotné nestačí.
Odpověď vyhodnocuje prohlížeč přes MathLive Compute Engine stejně jako Task
Checker; server dostane jen výsledek (správně / chybně), jistotu a nápovědu.
"""

import random
import re
import time
import zlib

from flask import Blueprint, abort, jsonify, render_template, request

import moodle_launch
from sqlalchemy.orm.attributes import flag_modified

from engine import core, mask
from engine.simulate import PERSONAS, SimStudent
from model import LearnerInteraction, LearnerProfile, MathTask
from tasks.knowledge_weights import (
    GROUP_LABELS, KNOWLEDGE_WEIGHTS, TASK_CATEGORIES, WEIGHT_GROUPS,
)

bp = Blueprint("learn", __name__)
SessionLocal = None

LEARNER_ID_RE = re.compile(r"^[A-Za-z0-9_.@-]{1,64}$")
HISTORY_LIMIT = 30


def init(app, session_factory):
    global SessionLocal
    SessionLocal = session_factory
    app.register_blueprint(bp)


def _check_id(learner_id):
    if not LEARNER_ID_RE.match(learner_id or ""):
        abort(400, "Neplatné ID studenta (povoleno: písmena, číslice, _ . @ -, max 64 znaků).")
    # Pseudonym studenta z Moodlu: jen s odpovídající session, nikdy jen podle URL.
    if moodle_launch.PID_RE.match(learner_id) and moodle_launch.current_student() != learner_id:
        abort(403, "Otevřete aplikaci z kurzu v Moodlu.")


def _is_moodle(learner_id):
    """Student z Moodlu (pseudonym), ne demo."""
    return bool(moodle_launch.PID_RE.match(learner_id))


def _demo_only(learner_id):
    """Ovládání dema by studentovi z Moodlu dovolilo smazat nebo obejít výsledky."""
    if _is_moodle(learner_id):
        abort(403, "Tato funkce je jen v demu.")


def _params(profile):
    return core.Params(rule=profile.rule or "multiplicative")


def _load_pool(session):
    tasks = session.query(MathTask).all()
    return core.build_pool(tasks), {t.task_id: t for t in tasks}


def _valid_target(target):
    if not target:
        return None
    if target in TASK_CATEGORIES:
        return target
    if target.startswith("group:") and target.split(":", 1)[1] in GROUP_LABELS:
        return target
    return None


def _new_profile(learner_id, preset="novacek", target=None, rule="multiplicative"):
    preset = preset if preset in core.PRESETS else "novacek"
    rule = rule if rule in ("multiplicative", "additive") else "multiplicative"
    now = time.time()
    return LearnerProfile(
        learner_id=learner_id,
        mastery=core.initial_mastery(core.Params(rule=rule), preset),
        target=_valid_target(target),
        rule=rule,
        preset=preset,
        created_at=now,
        updated_at=now,
    )


def _history(session, learner_id, limit=None):
    q = (session.query(LearnerInteraction)
         .filter_by(learner_id=learner_id)
         .order_by(LearnerInteraction.ts, LearnerInteraction.id))
    rows = q.all()
    return rows[-limit:] if limit else rows


def _select(session, profile, pool, rng=None):
    hist = [{"task_id": h.task_id, "category": h.category, "correct": h.correct}
            for h in _history(session, profile.learner_id)]
    sel = core.select_next(pool, profile.mastery, hist, profile.target, _params(profile),
                           rng or random.Random())
    profile.current_task_id = sel.task_id
    profile.current_selection = sel.to_dict()
    flag_modified(profile, "current_selection")
    return sel


def _task_payload(task, info):
    if task is None:
        return None
    return {
        "task_id": task.task_id,
        "content_latex": task.content_latex,
        "results": task.results,
        "category": task.category,
        "b": info.b if info else task.irt_difficulty,
        "a": info.a if info else task.irt_discrimination,
        "vector": [
            {"name": k, "w": round(w, 4), "group": WEIGHT_GROUPS.get(k)}
            for k, w in sorted((info.vector if info else {}).items(), key=lambda kv: -kv[1])
        ],
    }


def _state(session, profile, pool, tasks_by_id, last=None):
    params = _params(profile)
    info_by_id = {t.task_id: t for t in pool}
    hist_rows = _history(session, profile.learner_id)
    n = len(hist_rows)
    correct = sum(1 for h in hist_rows if h.correct)
    cats = core.category_snapshot(profile.mastery, pool, params)
    sel = profile.current_selection or {}
    others = [
        {"name": w, "group": WEIGHT_GROUPS[w], "p": round(profile.mastery.get(w, params.p0), 4)}
        for w in KNOWLEDGE_WEIGHTS if w not in TASK_CATEGORIES
    ]
    return {
        "learner_id": profile.learner_id,
        "rule": profile.rule,
        "preset": profile.preset,
        "target": profile.target,
        "target_label": core.target_label(profile.target),
        "params": params.to_dict(),
        "categories": cats,
        "others": others,
        "task": _task_payload(tasks_by_id.get(profile.current_task_id),
                              info_by_id.get(profile.current_task_id)),
        "selection": sel,
        "stats": {
            "answered": n,
            "correct": correct,
            "accuracy": round(correct / n, 3) if n else None,
            "mastered": sum(1 for c in cats if c["mastered"] and c["tasks"]),
            "unlocked": sum(1 for c in cats if c["unlocked"] and c["tasks"]),
            "practicable": sum(1 for c in cats if c["tasks"]),
            "pool": len(pool),
        },
        "history": [
            {
                "n": i + 1,
                "task_id": h.task_id,
                "category": h.category,
                "correct": h.correct,
                "confidence": h.confidence,
                "hint": h.hint,
                "reason": (h.selection or {}).get("reason"),
                "b": (h.selection or {}).get("b"),
                "p_expected": (h.selection or {}).get("p_expected"),
                "cat_change": (h.changes or {}).get(h.category),
            }
            for i, h in list(enumerate(hist_rows))[-HISTORY_LIMIT:]
        ][::-1],
        "last": last,
    }


def _get_or_create(session, learner_id):
    profile = session.get(LearnerProfile, learner_id)
    if profile is None:
        # Startovní profil a pravidlo si z URL volí jen demo, student z Moodlu začíná od nuly.
        args = {} if _is_moodle(learner_id) else request.args
        profile = _new_profile(
            learner_id,
            args.get("preset", "novacek"),
            args.get("target"),
            args.get("rule", "multiplicative"),
        )
        session.add(profile)
        session.flush()
    return profile


def _record_answer(session, profile, pool, tasks_by_id, correct, confidence, hint,
                   time_spent=None, answers=None, rng=None):
    info = next((t for t in pool if t.task_id == profile.current_task_id), None)
    if info is None:
        abort(409, "Aktuální úloha už v bance není, načti stav znovu.")
    params = _params(profile)
    site, course_id = moodle_launch.current_course() if _is_moodle(profile.learner_id) else (None, None)
    new_mastery, changes = core.update(profile.mastery, info.vector, correct, confidence, hint, params, info.b, info.a)
    session.add(LearnerInteraction(
        learner_id=profile.learner_id,
        task_id=info.task_id,
        category=info.category,
        ts=time.time(),
        time_spent=time_spent,
        correct=bool(correct),
        confidence=float(confidence),
        hint=bool(hint),
        answers=answers,
        rule=params.rule,
        vector=info.vector,
        changes={k: [round(a, 4), round(b, 4)] for k, (a, b) in changes.items()},
        selection=profile.current_selection,
        site=site,
        course_id=course_id,
    ))
    profile.mastery = new_mastery
    flag_modified(profile, "mastery")
    profile.updated_at = time.time()
    session.flush()
    _select(session, profile, pool, rng)
    return {
        "task_id": info.task_id,
        "category": info.category,
        "correct": bool(correct),
        "confidence": float(confidence),
        "hint": bool(hint),
        "changes": [
            {"name": k, "group": WEIGHT_GROUPS.get(k), "w": round(info.vector[k], 4),
             "before": round(a, 4), "after": round(b, 4)}
            for k, (a, b) in sorted(changes.items(), key=lambda kv: -info.vector[kv[0]])
        ],
    }


# --------------------------------------------------------------------------
# Stránky
# --------------------------------------------------------------------------

@bp.route("/learn")
def learn_start():
    session = SessionLocal()
    try:
        demo = (session.query(LearnerProfile)
                .filter(LearnerProfile.learner_id.like("demo%"))
                .order_by(LearnerProfile.updated_at.desc()).limit(20).all())
        return render_template(
            "learn_start.html",
            presets=core.PRESETS,
            groups=GROUP_LABELS,
            categories=TASK_CATEGORIES,
            demo=[{"id": p.learner_id, "target": core.target_label(p.target), "rule": p.rule} for p in demo],
            personas={k: v["label"] for k, v in PERSONAS.items()},
        )
    finally:
        session.close()


@bp.route("/learn/<learner_id>")
def learn_page(learner_id):
    _check_id(learner_id)
    return render_learner(learner_id)


def render_learner(learner_id, target=None):
    """Stránka studenta; volá ji demo i /moodle (po ověření session).

    target z aktivity v Moodlu přepne cíl, None ho nechá beze změny.
    """
    session = SessionLocal()
    try:
        profile = _get_or_create(session, learner_id)
        pool, tasks_by_id = _load_pool(session)
        new_target = target is not None and _valid_target(target) != profile.target
        if new_target:
            profile.target = _valid_target(target)
        if new_target or not profile.current_task_id or profile.current_task_id not in {t.task_id for t in pool}:
            _select(session, profile, pool)
        session.commit()
        return render_template(
            "learn.html",
            state=_state(session, profile, pool, tasks_by_id),
            moodle=_is_moodle(learner_id),
            presets=core.PRESETS,
            groups=GROUP_LABELS,
            categories=TASK_CATEGORIES,
            personas={k: v["label"] for k, v in PERSONAS.items()},
        )
    finally:
        session.close()


# --------------------------------------------------------------------------
# API
# --------------------------------------------------------------------------

@bp.route("/api/learn/<learner_id>/state")
def api_state(learner_id):
    _check_id(learner_id)
    session = SessionLocal()
    try:
        profile = _get_or_create(session, learner_id)
        pool, tasks_by_id = _load_pool(session)
        if not profile.current_task_id:
            _select(session, profile, pool)
        session.commit()
        return jsonify(_state(session, profile, pool, tasks_by_id))
    finally:
        session.close()


@bp.route("/api/learn/<learner_id>/answer", methods=["POST"])
def api_answer(learner_id):
    _check_id(learner_id)
    data = request.get_json(silent=True) or {}
    session = SessionLocal()
    try:
        profile = session.get(LearnerProfile, learner_id)
        if profile is None:
            abort(404, "Student neexistuje.")
        if data.get("task_id") != profile.current_task_id:
            return jsonify({"error": "Odpověď nepatří k aktuální úloze (jiná karta?). Načti stránku znovu."}), 409
        try:
            confidence = max(0.0, min(1.0, float(data.get("confidence", 0.5))))
            time_spent = float(data["time_spent"]) if data.get("time_spent") is not None else None
        except (TypeError, ValueError):
            return jsonify({"error": "confidence a time_spent musí být čísla."}), 400
        pool, tasks_by_id = _load_pool(session)
        last = _record_answer(
            session, profile, pool, tasks_by_id,
            correct=bool(data.get("correct")),
            confidence=confidence,
            hint=bool(data.get("hint")),
            time_spent=time_spent,
            answers=data.get("answers"),
        )
        session.commit()
        return jsonify(_state(session, profile, pool, tasks_by_id, last))
    finally:
        session.close()


@bp.route("/api/learn/<learner_id>/reset", methods=["POST"])
def api_reset(learner_id):
    _check_id(learner_id)
    _demo_only(learner_id)
    data = request.get_json(silent=True) or {}
    session = SessionLocal()
    try:
        old = session.get(LearnerProfile, learner_id)
        if old is not None:
            session.query(LearnerInteraction).filter_by(learner_id=learner_id).delete()
            session.delete(old)
            session.flush()
        profile = _new_profile(learner_id, data.get("preset"), data.get("target"), data.get("rule"))
        session.add(profile)
        pool, tasks_by_id = _load_pool(session)
        _select(session, profile, pool)
        session.commit()
        return jsonify(_state(session, profile, pool, tasks_by_id))
    finally:
        session.close()


@bp.route("/api/learn/<learner_id>/target", methods=["POST"])
def api_target(learner_id):
    _check_id(learner_id)
    data = request.get_json(silent=True) or {}
    session = SessionLocal()
    try:
        profile = session.get(LearnerProfile, learner_id)
        if profile is None:
            abort(404, "Student neexistuje.")
        profile.target = _valid_target(data.get("target"))
        if data.get("rule") in ("multiplicative", "additive") and not _is_moodle(learner_id):
            profile.rule = data["rule"]
        pool, tasks_by_id = _load_pool(session)
        _select(session, profile, pool)
        session.commit()
        return jsonify(_state(session, profile, pool, tasks_by_id))
    finally:
        session.close()


@bp.route("/api/learn/<learner_id>/autopilot", methods=["POST"])
def api_autopilot(learner_id):
    """Simulovaný student odpoví za studenta (1 až 20 kroků). Pro prezentaci a testy.

    Skutečná znalost simulovaného studenta se drží v paměti procesu jen po dobu
    požadavku; každé volání ji odvodí znovu ze seedu a z počtu odpovědí, takže
    výsledek je opakovatelný a server nemusí nic navíc ukládat.
    """
    _check_id(learner_id)
    _demo_only(learner_id)
    data = request.get_json(silent=True) or {}
    persona = data.get("persona") if data.get("persona") in PERSONAS else "prumerny"
    steps = max(1, min(20, int(data.get("steps", 1))))
    session = SessionLocal()
    try:
        profile = session.get(LearnerProfile, learner_id)
        if profile is None:
            abort(404, "Student neexistuje.")
        pool, tasks_by_id = _load_pool(session)
        info_by_id = {t.task_id: t for t in pool}
        done = _history(session, learner_id)
        seed = zlib.crc32(f"{learner_id}|{persona}".encode())
        student = SimStudent(persona, seed=seed, preset=profile.preset or "novacek")
        for h in done:
            if h.task_id in info_by_id:
                student.practice(info_by_id[h.task_id])
        last = None
        rng = random.Random(seed + len(done))
        student.rng = rng
        for _ in range(steps):
            info = info_by_id.get(profile.current_task_id)
            if info is None:
                break
            correct, conf, hint = student.respond(info)
            last = _record_answer(session, profile, pool, tasks_by_id, correct, conf, hint,
                                  time_spent=None, answers={"autopilot": persona}, rng=rng)
            student.practice(info)
        session.commit()
        st = _state(session, profile, pool, tasks_by_id, last)
        st["persona_truth"] = {c: round(student.true[c], 3) for c in TASK_CATEGORIES}
        return jsonify(st)
    finally:
        session.close()


@bp.route("/api/learn/<learner_id>", methods=["DELETE"])
def api_delete(learner_id):
    """Úklid po testovacích agentech: maže jen studenty s ID agent-*."""
    _check_id(learner_id)
    if not learner_id.startswith("agent-"):
        return jsonify({"error": "Mazat lze jen testovací studenty agent-*."}), 403
    session = SessionLocal()
    try:
        session.query(LearnerInteraction).filter_by(learner_id=learner_id).delete()
        session.query(LearnerProfile).filter_by(learner_id=learner_id).delete()
        session.commit()
        return jsonify({"ok": True})
    finally:
        session.close()
