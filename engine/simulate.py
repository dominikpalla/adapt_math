"""Simulovaní studenti a experimenty nad enginem.

Každý simulovaný student má skrytou skutečnou znalost true_k pro všech 79 vah.
Na úlohu odpovídá podle IRT se slip/guess:
    θ* = logit(Σ w_k · true_k)
    P(správně) = g + (1 − g − s) · σ(1.7 · a · (θ* − b))
a procvičováním se skutečně učí: true_k ← true_k + (1 − true_k) · L · r · w_k.
Připravenost r ∈ [0.25, 1] vyjadřuje zvládnutí prerekvizit kategorie úlohy:
průměr min(1, true_p / 0.7) přes prerekvizity z tabulky masky, vážený číslem
z tabulky jako mírou důležitosti prerekvizity (prahy samotné simulátor
nepoužívá, aby experiment s maskou nebyl kruhový). Bez prerekvizit se student
učí pomaleji a θ* se mu snižuje o 1.5 · (1 − r). Skutečný vektor vah úlohy, podle kterého
student odpovídá a učí se, může být jiný než vektor, se kterým počítá engine
(parametr truth v run_episode); jinak by experiment s poměry vah jen
porovnával různé světy, ne kvalitu odhadu.
Jistota je P(správně) posunutá o přehnané sebevědomí a zašuměná. Engine vidí
jen odpovědi, jistotu a nápovědu; srovnáním odhadu P_k se skutečností true_k
měříme, jak dobře model studenta sleduje a jestli výběr úloh míří do zóny
nejbližšího vývoje.
"""

import random
import statistics
from dataclasses import dataclass, field

from tasks.knowledge_weights import TASK_CATEGORIES
from engine import core, mask
from engine.weights import default_vector, normalized

PERSONAS = {
    "silny":       {"label": "Silný student",           "shift": 0.15, "learn": 0.25, "slip": 0.05, "guess": 0.10, "noise": 0.10, "over": 0.0,  "hint": 0.05},
    "prumerny":    {"label": "Průměrný student",        "shift": 0.0,  "learn": 0.15, "slip": 0.10, "guess": 0.15, "noise": 0.15, "over": 0.0,  "hint": 0.20},
    "slaby":       {"label": "Slabší student",          "shift": -0.1, "learn": 0.08, "slip": 0.15, "guess": 0.15, "noise": 0.20, "over": 0.0,  "hint": 0.40},
    "tipujici":    {"label": "Tipující (náhodná jistota)", "shift": 0.0, "learn": 0.08, "slip": 0.25, "guess": 0.30, "noise": None, "over": 0.0,  "hint": 0.0},
    "sebejisty":   {"label": "Přehnaně sebejistý",      "shift": 0.0,  "learn": 0.15, "slip": 0.10, "guess": 0.15, "noise": 0.10, "over": 0.35, "hint": 0.05},
    "miskoncepce": {"label": "Miskoncepce ve zlomcích", "shift": 0.0,  "learn": 0.15, "slip": 0.10, "guess": 0.15, "noise": 0.15, "over": 0.0,  "hint": 0.20,
                    "stuck_skill": "Dovednosti - Úpravy zlomků"},
}

TRUE_MASTERED = 0.8      # skutečné zvládnutí pro hodnocení rozhodnutí enginu
ZPD_LOW, ZPD_HIGH = 0.5, 0.85


class SimStudent:
    def __init__(self, persona="prumerny", seed=0, preset="novacek"):
        self.persona = persona
        self.cfg = PERSONAS[persona]
        init_rng = random.Random(seed)
        nominal = core.initial_mastery(core.Params(), preset)
        self.true = {
            k: min(0.97, max(0.02, v + self.cfg["shift"] + init_rng.gauss(0, 0.08)))
            for k, v in nominal.items()
        }
        self.stuck = self.cfg.get("stuck_skill")
        if self.stuck:
            self.true[self.stuck] = 0.05
        self.rng = random.Random(seed + 1)

    def readiness(self, info):
        req = mask.REQUIRED.get(info.category, {})
        if not req:
            return 1.0
        r = sum(w * min(1.0, self.true[p] / 0.7) for p, w in req.items()) / sum(req.values())
        return max(0.25, r)

    def theta(self, info):
        base = core.logit(sum(w * self.true.get(k, 0.1) for k, w in info.vector.items()))
        return base - 1.5 * (1.0 - self.readiness(info))

    def p_correct(self, info):
        c = self.cfg
        p = c["guess"] + (1 - c["guess"] - c["slip"]) * core.sigmoid(1.7 * info.a * (self.theta(info) - info.b))
        if self.stuck and info.vector.get(self.stuck, 0) > 0:
            p *= 0.4
        return p

    def respond(self, info):
        c = self.cfg
        p = self.p_correct(info)
        correct = self.rng.random() < p
        if c["noise"] is None:
            conf = self.rng.random()
        else:
            conf = p + c["over"] + self.rng.gauss(0, c["noise"]) + (0.1 if correct else -0.1)
        conf = round(max(0.0, min(1.0, conf)), 1)
        hint = self.rng.random() < c["hint"] * (1 - p)
        return correct, conf, hint

    def practice(self, info):
        r = self.readiness(info)
        for k, w in info.vector.items():
            if k == self.stuck:
                continue
            self.true[k] += (1 - self.true[k]) * self.cfg["learn"] * r * w


# --------------------------------------------------------------------------
# Experimenty
# --------------------------------------------------------------------------

def pool_with_ratio(tasks, ratio=None):
    """Banka úloh s vektory spočtenými zadaným poměrem (None = pravidlo schůzky)."""
    pool = []
    for t in tasks:
        if t.category not in TASK_CATEGORIES:
            continue
        vec = normalized(default_vector(t.category, t.properties, t.task_type, t.skills, ratio))
        if vec:
            pool.append(core.TaskInfo(t.task_id, t.category, vec,
                                      float(t.irt_difficulty if t.irt_difficulty is not None else 0.0),
                                      float(t.irt_discrimination or 1.0)))
    return pool


@dataclass
class Episode:
    persona: str
    seed: int
    steps: int
    mae_curve: list = field(default_factory=list)
    trajectory: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)


def run_episode(pool, persona, seed, params, steps=60, target=None, preset="absolvent_ss",
                keep_trajectory=False, track=None, truth=None):
    """truth = {task_id: TaskInfo} se skutečnými vektory; None = stejné jako engine."""
    rng = random.Random(seed * 7919 + 13)
    student = SimStudent(persona, seed, preset)
    true_start = {c: student.true[c] for c in TASK_CATEGORIES}
    mastery = core.initial_mastery(params, preset)
    hist = []
    by_id = {t.task_id: t for t in pool}
    target_cats = set(core.resolve_target(target))
    practicable = {t.category for t in pool}
    touched = set()
    ep = Episode(persona, seed, steps)
    zpd = boosts = repeats = done = 0
    first_target = None
    track = track or []

    for step in range(steps):
        sel = core.select_next(pool, mastery, hist, target, params, rng)
        if sel.task_id is None:
            done += 1
            break
        info = by_id[sel.task_id]
        real = truth[info.task_id] if truth else info
        p_true = student.p_correct(real)
        zpd += ZPD_LOW <= p_true <= ZPD_HIGH
        boosts += sel.reason == "boost"
        repeats += sel.reason == "repeat"
        if first_target is None and info.category in target_cats and sel.reason == "target":
            first_target = step + 1
        correct, conf, hint = student.respond(real)
        mastery, _ = core.update(mastery, info.vector, correct, conf, hint, params, info.b, info.a)
        student.practice(real)
        hist.append({"task_id": info.task_id, "category": info.category, "correct": correct})
        touched.update(info.vector)
        touched.update(real.vector)
        ep.mae_curve.append(_mae(mastery, student.true, touched))
        if keep_trajectory:
            ep.trajectory.append({
                "step": step + 1, "task_id": info.task_id, "category": info.category,
                "b": info.b, "reason": sel.reason, "correct": correct, "confidence": conf,
                "p_true": round(p_true, 3),
                "est": {c: round(mastery[c], 3) for c in track},
                "true": {c: round(student.true[c], 3) for c in track},
            })

    n = len(hist)
    cats = [c for c in touched if c in TASK_CATEGORIES]
    agree = [(mastery[c] >= params.mastery_threshold) == (student.true[c] >= TRUE_MASTERED) for c in cats]
    tgt = [c for c in target_cats if c in practicable]
    ep.metrics = {
        "answered": n,
        "accuracy": sum(h["correct"] for h in hist) / n if n else 0.0,
        "mae_end": ep.mae_curve[-1] if ep.mae_curve else None,
        "mae_cat_end": statistics.mean(abs(mastery[c] - student.true[c]) for c in cats) if cats else None,
        "decision_acc": sum(agree) / len(agree) if agree else None,
        "zpd_rate": zpd / n if n else 0.0,
        "boosts": boosts,
        "repeats": repeats,
        "first_target_step": first_target,
        "target_true_mean": statistics.mean(student.true[c] for c in tgt) if tgt else None,
        "target_true_mastered": sum(student.true[c] >= TRUE_MASTERED for c in tgt),
        "target_est_mastered": sum(mastery[c] >= params.mastery_threshold for c in tgt),
        "target_size": len(tgt),
        "categories_touched": len(cats),
        # Přírůstek skutečné znalosti přes všech 49 kategorií (součet), nezávisle na cíli.
        "gain_all": sum(student.true[c] - true_start[c] for c in TASK_CATEGORIES),
    }
    return ep


def _mae(est, true, keys):
    keys = list(keys)
    return sum(abs(est[k] - true[k]) for k in keys) / len(keys) if keys else 0.0


def summarize(episodes):
    keys = episodes[0].metrics.keys()
    out = {}
    for k in keys:
        vals = [e.metrics[k] for e in episodes if e.metrics[k] is not None]
        out[k] = statistics.mean(vals) if vals else None
    out["n"] = len(episodes)
    return out


def mean_curve(episodes):
    length = max(len(e.mae_curve) for e in episodes)
    curve = []
    for i in range(length):
        vals = [e.mae_curve[i] for e in episodes if len(e.mae_curve) > i]
        curve.append(statistics.mean(vals))
    return curve
