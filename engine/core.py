"""Jádro adaptivního enginu: model studenta a výběr další úlohy.

Model studenta je vektor P_k ∈ [0.01, 0.99] nad 79 vahami znalostního grafu.
Úloha nese normalizovaný vektor vah w_k (součet 1, viz engine/weights.py).

Aktualizace po odpovědi (pravidlo z rodiny BKT), pro každou váhu k úlohy:
  multiplikativní (výchozí), šance P/(1−P) se násobí podle překvapení odpovědi:
      p̂ = σ(a · (θ_úlohy − b))                      očekávaná úspěšnost z odhadu (IRT)
      správně: λ = K⁺ · (c₀ + (1 − c₀)·C) · (1 − p̂)   (½ při nápovědě)
      chybně:  λ = −K⁻ · p̂
      logit P_k ← logit P_k + w_k · λ
    pak učení z procvičení (přechod T): P_k ← P_k + (1 − P_k) · T · w_k.
    Správná odpověď na těžkou úlohu nebo chyba v lehké úloze posune odhad víc
    než očekávaný výsledek; jistota C zesiluje důkaz správné odpovědi.
  aditivní (původní pravidlo z BTK.md, ponecháno pro srovnání):
      správně: P_k ← P_k + w_k · α · (1 − P_k),  α = 0.2 + 0.2·C (½ při nápovědě)
      chybně:  P_k ← P_k − w_k · β · P_k,        β = 0.03 + 0.02·C
Obojí se saturuje do [0.01, 0.99].

Výběr úlohy (IRT, 2PL):
  θ_úlohy = logit(Σ_k w_k · P_k)            schopnost studenta na skillech úlohy
  vyber min |b − (θ_úlohy + Δ)|             Δ = posun do zóny nejbližšího vývoje
  P(správně) = σ(a · (θ_úlohy − b))         očekávaná úspěšnost (do vysvětlení)
Kandidáti jsou jen úlohy z kategorií, které prošly maskou (engine/mask.py, prahy
z tabulky masky kategorií): cíl, a když je zamčený, jeho nejbližší odemčené
prerekvizity. Topic Boosting
zasáhne, když student v ohnisku opakovaně chybuje: krok zpět na nejslabší
prerekvizitu, případně snížení cílové obtížnosti.
"""

import math
import random
from dataclasses import dataclass, field, asdict
from typing import Optional

from tasks.knowledge_weights import (
    KNOWLEDGE_WEIGHTS, TASK_CATEGORIES, TASK_PROPERTIES, TASK_TYPES, TASK_SKILLS,
    WEIGHT_GROUPS, GROUP_LABELS,
)
from engine import mask
from engine.weights import task_vector

P_MIN, P_MAX = 0.01, 0.99


@dataclass
class Params:
    rule: str = "multiplicative"      # multiplicative | additive
    p0: float = 0.1                   # výchozí znalost, BTK.md
    # Kalibrace ze simulací 4. 11. 2026 (scripts/run_simulations.py, mřížka 54 nastavení).
    k_correct: float = 1.5            # K⁺, krok v logitu za správnou odpověď (plná váha, plné překvapení)
    k_wrong: float = 0.4              # K⁻, krok v logitu za chybu
    conf_low: float = 0.4             # násobek K⁺ při jistotě 0 (lineárně do 1.0 při jistotě 1)
    learn_rate: float = 0.06          # T, učení z procvičení
    hint_factor: float = 0.5
    delta_zpd: float = 0.2            # Δ_Vygotsky
    unlock_threshold: Optional[float] = None  # None = prahy z tabulky masky; číslo = jednotný práh (simulace)
    unlock_scale: float = 1.0         # násobek prahů z tabulky (simulace citlivosti)
    mastery_threshold: float = mask.MASTERY_THRESHOLD
    stuck_window: int = 3             # tolik chyb za sebou v ohnisku spustí Topic Boosting
    boost_delta: float = -1.0         # posun cílové obtížnosti při boostu bez prerekvizit
    need_weight: float = 0.15         # preference úloh, které trénují slabé skilly
    jitter: float = 0.02              # náhodná složka mezi rovnocennými úlohami

    def to_dict(self):
        return asdict(self)


def clamp(p):
    return max(P_MIN, min(P_MAX, p))


def logit(p):
    p = clamp(p)
    return math.log(p / (1.0 - p))


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def initial_mastery(params=None, preset="novacek"):
    """Výchozí profil studenta. Presety slouží demu a simulaci."""
    p0 = (params or Params()).p0
    m = {w: p0 for w in KNOWLEDGE_WEIGHTS}
    if preset == "absolvent_ss":
        for c in TASK_CATEGORIES:
            if c.startswith("SŠ - "):
                m[c] = 0.75
        m["Výroková logika"] = 0.6
        for w in TASK_PROPERTIES + TASK_SKILLS:
            m[w] = 0.5
        for w in TASK_TYPES:
            m[w] = 0.3
    elif preset == "pokrocily":
        for c in TASK_CATEGORIES:
            g = WEIGHT_GROUPS[c]
            if g in ("ss", "logika"):
                m[c] = 0.92
            elif g in ("funkce", "limita"):
                m[c] = 0.8
            else:
                m[c] = 0.2
        for w in TASK_PROPERTIES + TASK_SKILLS + TASK_TYPES:
            m[w] = 0.6
    return m


PRESETS = {
    "novacek": "Nováček (vše 0,1)",
    "absolvent_ss": "Absolvent SŠ (SŠ kategorie 0,75)",
    "pokrocily": "Pokročilý (SŠ zvládnutá, funkce a limity 0,8)",
}


# --------------------------------------------------------------------------
# Aktualizace znalostí
# --------------------------------------------------------------------------

def expected_correct(mastery, vector, b=0.0, a=1.0, p0=0.1):
    """P(správně) podle 2PL z aktuálního odhadu: σ(a · (θ_úlohy − b))."""
    return sigmoid(a * (logit(sum(w * mastery.get(k, p0) for k, w in vector.items())) - b))


def update(mastery, vector, correct, confidence=0.5, hint=False, params=None, b=0.0, a=1.0):
    """Vrátí (nový profil, {váha: (P_před, P_po)} pro dotčené váhy)."""
    params = params or Params()
    c = max(0.0, min(1.0, float(confidence)))
    p_exp = expected_correct(mastery, vector, b, a, params.p0)
    if correct:
        lam = params.k_correct * (params.conf_low + (1.0 - params.conf_low) * c) * (1.0 - p_exp)
        if hint:
            lam *= params.hint_factor
    else:
        lam = -params.k_wrong * p_exp
    new = dict(mastery)
    changes = {}
    for k, w in vector.items():
        p = mastery.get(k, params.p0)
        if params.rule == "additive":
            if correct:
                alpha = (0.2 + 0.2 * c) * (params.hint_factor if hint else 1.0)
                q = p + w * alpha * (1.0 - p)
            else:
                beta = 0.03 + 0.02 * c
                q = p - w * beta * p
        else:
            q = sigmoid(logit(p) + w * lam)
            q = q + (1.0 - q) * params.learn_rate * w
        q = clamp(q)
        new[k] = q
        changes[k] = (p, q)
    return new, changes


# --------------------------------------------------------------------------
# Výběr další úlohy
# --------------------------------------------------------------------------

@dataclass
class TaskInfo:
    task_id: str
    category: str
    vector: dict
    b: float
    a: float = 1.0

    @classmethod
    def from_task(cls, t):
        return cls(
            task_id=t.task_id,
            category=t.category,
            vector=task_vector(t),
            b=float(t.irt_difficulty if t.irt_difficulty is not None else 0.0),
            a=float(t.irt_discrimination or 1.0),
        )


def build_pool(tasks):
    """Úlohy použitelné enginem: mají kategorii z číselníku a nenulový vektor."""
    pool = []
    for t in tasks:
        if t.category in TASK_CATEGORIES:
            info = TaskInfo.from_task(t)
            if info.vector:
                pool.append(info)
    return pool


def task_theta(info, mastery, p0=0.1):
    return logit(sum(w * mastery.get(k, p0) for k, w in info.vector.items()))


def curriculum_order(categories):
    return sorted(categories, key=lambda c: (mask.depth_of(c), TASK_CATEGORIES.index(c)))


def resolve_target(target):
    """Cíl jako seznam kategorií: None = celé kurikulum, 'group:<klíč>' = skupina."""
    if not target:
        return list(TASK_CATEGORIES)
    if target.startswith("group:"):
        g = target.split(":", 1)[1]
        return [c for c in TASK_CATEGORIES if WEIGHT_GROUPS[c] == g]
    return [target] if target in TASK_CATEGORIES else list(TASK_CATEGORIES)


def target_label(target):
    if not target:
        return "Celé kurikulum"
    if target.startswith("group:"):
        return "Skupina " + GROUP_LABELS.get(target.split(":", 1)[1], target)
    return target


@dataclass
class Selection:
    task_id: str = None
    reason: str = ""                  # target | prerequisite | boost | advance | repeat | done
    reason_text: str = ""
    focus: list = field(default_factory=list)
    goal: str = None                  # kategorie, ke které právě směřujeme
    theta: float = None
    target_b: float = None
    b: float = None
    p_expected: float = None
    candidates: int = 0
    unlocked: int = 0
    unmet: list = field(default_factory=list)
    alternatives: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def _mask_args(params):
    return {"threshold": params.unlock_threshold, "scale": params.unlock_scale}


def _mask_view(mastery, pool, params):
    """Kategorie bez jediné úlohy nejde procvičit, maska ji proto přeskočí:
    je splněná, právě když jsou splněné její prerekvizity (stav se dědí grafem)."""
    practicable = {t.category for t in pool}
    view = dict(mastery)
    for c in sorted(TASK_CATEGORIES, key=mask.depth_of):
        if c not in practicable:
            view[c] = 1.0 if mask.is_unlocked(c, view, **_mask_args(params)) else 0.0
    return view, practicable


def _stuck(history, window):
    recent = history[-window:]
    return len(recent) >= window and not any(h["correct"] for h in recent)


def select_next(pool, mastery, history, target=None, params=None, rng=None):
    """Vybere další úlohu. history = [{task_id, category, correct}, ...] v pořadí."""
    params = params or Params()
    rng = rng or random.Random()
    view, practicable = _mask_view(mastery, pool, params)
    mk, thr_m = _mask_args(params), params.mastery_threshold

    goals = [c for c in curriculum_order(resolve_target(target))
             if c in practicable and mastery.get(c, params.p0) < thr_m]
    sel = Selection(unlocked=sum(1 for c in practicable if mask.is_unlocked(c, view, **mk)))
    if not goals:
        sel.reason, sel.reason_text = "done", "Cíl je zvládnutý: všechny jeho kategorie mají P ≥ %.2f." % thr_m
        return sel

    goal = goals[0]
    sel.goal = goal
    focus = [c for c in mask.frontier_towards(goal, view, **mk) if c in practicable]
    if focus == [goal]:
        reason = "target"
        text = f"Cíl „{goal}“ je odemčený, procvičuje se přímo."
    else:
        reason = "prerequisite"
        sel.unmet = mask.unmet_prerequisites(goal, view, **mk)
        short = [f"{p} {round(view.get(p, 0.0) * 100)} % < {round(mask.need(goal, p, **mk) * 100)} %"
                 for p in sel.unmet]
        text = (f"Cíl „{goal}“ je zamčený maskou (nesplněno: {'; '.join(short)}). "
                f"Průchod grafem vede přes: {', '.join(focus)}.")

    delta = params.delta_zpd
    if _stuck(history, params.stuck_window):
        last_cat = history[-1]["category"]
        # Chybuje i po kroku zpět: jdeme grafem o další krok níž.
        weakest = last_cat if last_cat not in focus else min(focus, key=lambda c: mastery.get(c, params.p0))
        # Krok zpět jen do kategorie, která sama prochází maskou.
        back = [p for p in mask.PREREQUISITES.get(weakest, [])
                if p in practicable and mask.is_unlocked(p, view, **mk)]
        if back:
            step = min(back, key=lambda c: mastery.get(c, params.p0))
            focus = [step]
            text = (f"Topic Boosting: {params.stuck_window}× chyba v „{weakest}“, "
                    f"krok zpět na nejslabší prerekvizitu „{step}“.")
        else:
            focus = [weakest] if weakest in practicable else focus
            delta = params.boost_delta
            text = (f"Topic Boosting: {params.stuck_window}× chyba v „{weakest}“ bez prerekvizit, "
                    f"cílová obtížnost snížena o {abs(params.boost_delta - params.delta_zpd):.1f}.")
        reason = "boost"

    answered = {h["task_id"] for h in history}
    cands = [t for t in pool if t.category in focus and t.task_id not in answered]
    if not cands:
        cands = [t for t in pool if t.category in focus]
        if cands:
            last_seen = {h["task_id"]: i for i, h in enumerate(history)}
            oldest = min(last_seen.get(t.task_id, -1) for t in cands)
            cands = [t for t in cands if last_seen.get(t.task_id, -1) == oldest]
            reason, text = "repeat", text + " Nové úlohy v ohnisku došly, opakuje se nejdéle neviděná."
    sel.focus = focus
    sel.candidates = len(cands)
    if not cands:
        sel.reason, sel.reason_text = "done", "V ohnisku nejsou žádné úlohy."
        return sel

    scored = []
    for t in cands:
        th = task_theta(t, mastery, params.p0)
        tb = th + delta
        need = sum(w * (1.0 - mastery.get(k, params.p0)) for k, w in t.vector.items())
        score = abs(t.b - tb) - params.need_weight * need + params.jitter * rng.random()
        scored.append((score, t, th, tb))
    scored.sort(key=lambda s: (s[0], s[1].task_id))
    _, best, th, tb = scored[0]

    sel.task_id = best.task_id
    sel.reason, sel.reason_text = reason, text
    sel.theta, sel.target_b, sel.b = round(th, 3), round(tb, 3), best.b
    sel.p_expected = round(sigmoid(best.a * (th - best.b)), 3)
    sel.alternatives = [
        {"task_id": t.task_id, "category": t.category, "b": t.b,
         "theta": round(x, 3), "score": round(s, 3)}
        for s, t, x, _ in scored[1:6]
    ]
    return sel


def category_snapshot(mastery, pool, params=None):
    """Stav kategorií pro vizualizaci grafu: P, zámek, zvládnutí, počet úloh."""
    params = params or Params()
    view, practicable = _mask_view(mastery, pool, params)
    mk = _mask_args(params)
    counts = {}
    for t in pool:
        counts[t.category] = counts.get(t.category, 0) + 1
    out = []
    for c in TASK_CATEGORIES:
        p = mastery.get(c, params.p0)
        out.append({
            "name": c,
            "group": WEIGHT_GROUPS[c],
            "p": round(p, 4),
            "tasks": counts.get(c, 0),
            "unlocked": mask.is_unlocked(c, view, **mk),
            "mastered": p >= params.mastery_threshold,
            "depth": mask.depth_of(c),
            "prereq": mask.PREREQUISITES[c],
            "edges": mask.direct_prerequisites(c),
            "requires": [dict(r, p=round(mastery.get(r["name"], params.p0), 4), empty=r["name"] not in practicable)
                         for r in mask.requirements(c, view, **mk)],
        })
    return out
