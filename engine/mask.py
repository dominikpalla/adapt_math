"""Maska kategorií: minimální úroveň znalostí pro zadávání úloh z kategorie.

Student dostane úlohu z kategorie jen tehdy, když prošel maskou: každá
prerekvizita kategorie má odhad znalosti P aspoň na svém prahu. Prahy jsou
v tabulce engine/mask_table.py (vygenerovaná z podkladu J. Medkové
docs/podklady/AdaptMath_maska_kategorii_Medkova_20261104.xlsx, verze 4. 11. 2026):
číslo 75 u dvojice (kategorie, prerekvizita) znamená P(prerekvizita) ≥ 0.75.
Kategorie bez požadavků (ZŠ/SŠ, Výroková logika, Funkce - Aritmetika, kategorie
bez řádku v tabulce) jsou otevřené vždy.

Prerekvizity tvoří orientovaný acyklický graf nad 49 kategoriemi. Tabulka
vyjmenovává i nepřímé předchůdce (Limita - LVL vyžaduje i Funkce - Definiční
obor), pro kreslení grafu proto existuje direct_prerequisites() s tranzitivní
redukcí. Maska sama vždy kontroluje všechny požadavky z tabulky.

Parametr threshold u funkcí: None = prahy z tabulky; číslo = jednotný práh pro
všechny hrany (simulace, 0 = bez masky). scale násobí prahy z tabulky
(simulace citlivosti „je to moc, nebo málo?“), strop 0.95.
"""

from tasks.knowledge_weights import TASK_CATEGORIES
from engine.mask_table import MASK_TABLE, NOT_IN_TABLE, SKIPPED_ROWS  # noqa: F401

MASTERY_THRESHOLD = 0.9
SCALE_CAP = 0.95

# REQUIRED[kategorie] = {prerekvizita: minimální P}, pořadí podle TASK_CATEGORIES.
REQUIRED = {
    c: {p: MASK_TABLE[c][p] / 100.0 for p in TASK_CATEGORIES if p in MASK_TABLE.get(c, {})}
    for c in TASK_CATEGORIES
}
PREREQUISITES = {c: list(req) for c, req in REQUIRED.items()}


def need(category, prereq, threshold=None, scale=1.0):
    """Minimální P prerekvizity pro otevření kategorie."""
    if threshold is not None:
        return threshold
    v = REQUIRED[category][prereq]
    return v if scale == 1.0 else min(SCALE_CAP, v * scale)


def _check_graph():
    assert set(REQUIRED) == set(TASK_CATEGORIES)
    for cat, req in REQUIRED.items():
        for p, v in req.items():
            assert p in REQUIRED and p != cat, f"{cat}: neplatná prerekvizita {p}"
            assert 0 < v <= 1, f"{cat} / {p}: práh {v}"
    for c in TASK_CATEGORIES:
        depth_of(c)  # odhalí cyklus


_DEPTH = {}


def depth_of(category, _stack=()):
    """Délka nejdelší cesty od kořene grafu (kategorie bez prerekvizit = 0)."""
    if category in _DEPTH:
        return _DEPTH[category]
    if category in _stack:
        raise ValueError(f"Cyklus v grafu prerekvizit: {' -> '.join(_stack + (category,))}")
    pre = PREREQUISITES[category]
    d = 0 if not pre else 1 + max(depth_of(p, _stack + (category,)) for p in pre)
    _DEPTH[category] = d
    return d


_ANCESTORS = {}


def ancestors(category):
    """Všichni předchůdci kategorie v grafu (přímí i nepřímí)."""
    if category not in _ANCESTORS:
        out = set()
        for p in PREREQUISITES[category]:
            out.add(p)
            out |= ancestors(p)
        _ANCESTORS[category] = out
    return _ANCESTORS[category]


def direct_prerequisites(category):
    """Prerekvizity bez těch, ke kterým vede delší cesta přes jinou prerekvizitu
    (tranzitivní redukce). Jen pro kreslení grafu, maska kontroluje všechny."""
    pre = PREREQUISITES[category]
    return [p for p in pre if not any(p in ancestors(q) for q in pre if q != p)]


def successors(category):
    return [c for c, pre in PREREQUISITES.items() if category in pre]


def unmet_prerequisites(category, mastery, threshold=None, scale=1.0):
    return [p for p in PREREQUISITES.get(category, [])
            if mastery.get(p, 0.0) < need(category, p, threshold, scale)]


def is_unlocked(category, mastery, threshold=None, scale=1.0):
    return not unmet_prerequisites(category, mastery, threshold, scale)


def requirements(category, mastery, threshold=None, scale=1.0):
    """Požadavky masky s aktuálním stavem: [{name, need, p, met}]."""
    out = []
    for p in PREREQUISITES.get(category, []):
        n = need(category, p, threshold, scale)
        v = mastery.get(p, 0.0)
        out.append({"name": p, "need": round(n, 3), "p": round(v, 4), "met": v >= n})
    return out


def frontier_towards(target, mastery, threshold=None, scale=1.0):
    """Odemčené kategorie, přes které vede cesta k cíli.

    Když je cíl odemčený, vrátí [cíl]. Jinak sestoupí po nesplněných
    prerekvizitách až k těm, které už odemčené jsou (zpětný průchod grafem).
    """
    if is_unlocked(target, mastery, threshold, scale):
        return [target]
    out, seen, stack = [], set(), list(unmet_prerequisites(target, mastery, threshold, scale))
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        if is_unlocked(c, mastery, threshold, scale):
            out.append(c)
        else:
            stack.extend(unmet_prerequisites(c, mastery, threshold, scale))
    return sorted(out, key=lambda c: (depth_of(c), TASK_CATEGORIES.index(c)))


def unlocked_categories(mastery, threshold=None, scale=1.0):
    return [c for c in TASK_CATEGORIES if is_unlocked(c, mastery, threshold, scale)]


_check_graph()
