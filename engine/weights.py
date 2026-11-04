"""Výchozí vektor znalostí úlohy z její anotace (schůzka 30. 10. 2026).

Podíl vah: kategorie : vlastnosti : dovednosti
  VŠ kategorie        70 : 20 : 10
  SŠ (a ZŠ) kategorie 50 : 30 : 20

Typy úloh (Aplikační, Extrémy funkcí) jdou do podílu vlastností: popisují
charakter úlohy stejně jako vlastnosti. Uvnitř skupiny se podíl dělí
rovnoměrně. Chybí-li skupina, její podíl se rozdělí mezi zbylé skupiny
v poměru jejich podílů. Výsledek jsou celá procenta se součtem přesně 100.
Úloha bez kategorie vektor nedostane: bez kategorie nevíme úroveň ani místo
ve znalostním grafu.
"""

from tasks.knowledge_weights import (
    KNOWLEDGE_WEIGHTS,
    TASK_CATEGORIES,
    TASK_PROPERTIES,
    TASK_SKILLS,
    TASK_TYPES,
)

RATIO_VS = (70, 20, 10)
RATIO_SS = (50, 30, 20)

_ORDER = {w: i for i, w in enumerate(KNOWLEDGE_WEIGHTS)}


def level_of(category):
    return "ss" if category and category.startswith("SŠ - ") else "vs"


def ratio_for(category):
    return RATIO_SS if level_of(category) == "ss" else RATIO_VS


def default_vector(category, properties=None, task_type=None, skills=None, ratio=None):
    """Vrátí {váha: int 0..100} se součtem 100, nebo {} když chybí kategorie."""
    if category not in TASK_CATEGORIES:
        return {}
    ratio = ratio or ratio_for(category)
    props = [p for p in (properties or []) if p in TASK_PROPERTIES]
    props += [t for t in (task_type or []) if t in TASK_TYPES and t not in props]
    sk = [s for s in (skills or []) if s in TASK_SKILLS]

    groups = [([category], ratio[0]), (props, ratio[1]), (sk, ratio[2])]
    groups = [(items, share) for items, share in groups if items and share > 0]
    total_share = sum(share for _, share in groups)

    raw = {}
    for items, share in groups:
        per_item = 100.0 * share / total_share / len(items)
        for name in items:
            raw[name] = raw.get(name, 0.0) + per_item
    return _round_to_100(raw)


def _round_to_100(raw):
    """Metoda největšího zbytku: celá čísla se součtem přesně 100."""
    floors = {k: int(v) for k, v in raw.items()}
    missing = 100 - sum(floors.values())
    by_remainder = sorted(raw, key=lambda k: (-round(raw[k] - floors[k], 9), -raw[k], _ORDER[k]))
    for k in by_remainder[:missing]:
        floors[k] += 1
    return {k: v for k, v in sorted(floors.items(), key=lambda kv: _ORDER[kv[0]]) if v > 0}


def normalized(vector):
    """{váha: podíl 0..1} se součtem 1; prázdný dict pro prázdný vektor."""
    clean = {k: float(v) for k, v in (vector or {}).items() if k in _ORDER and v and v > 0}
    s = sum(clean.values())
    return {k: v / s for k, v in clean.items()} if s > 0 else {}


def task_vector(task):
    """Vektor, se kterým engine počítá: ručně nastavený, jinak výchozí z anotace."""
    manual = normalized(getattr(task, "knowledge_vector", None) or {})
    if manual:
        return manual
    return normalized(default_vector(
        getattr(task, "category", None),
        getattr(task, "properties", None),
        getattr(task, "task_type", None),
        getattr(task, "skills", None),
    ))
