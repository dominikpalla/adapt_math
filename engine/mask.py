"""Maska kategorií: minimální úroveň znalostí pro zadávání úloh z kategorie.

Kategorie je odemčená, když student na každé její prerekvizitě dosáhl
alespoň prahu UNLOCK_THRESHOLD. Prerekvizity tvoří orientovaný acyklický
graf nad 49 kategoriemi (TASK_CATEGORIES) a jsou to přímí předchůdci; ti
mají své vlastní prerekvizity, takže maska působí přes celý graf.

Návrh vychází z obvyklého pořadí výuky ZMI1 a je připravený k revizi
matematiky. Prahy i hrany ladí simulace (engine/simulate.py).
"""

from tasks.knowledge_weights import TASK_CATEGORIES

UNLOCK_THRESHOLD = 0.6
MASTERY_THRESHOLD = 0.9

PREREQUISITES = {
    "SŠ - Algebraické výrazy": [],
    "SŠ - Elementární funkce": ["SŠ - Algebraické výrazy"],
    "SŠ - Rovnice": ["SŠ - Algebraické výrazy"],
    "SŠ - Nerovnice": ["SŠ - Rovnice"],
    "SŠ - Soustavy rovnic": ["SŠ - Rovnice"],
    "SŠ - Posloupnosti": ["SŠ - Elementární funkce"],
    "SŠ - Množiny a relace": [],
    "SŠ - Analytická geometrie": ["SŠ - Soustavy rovnic"],
    "Výroková logika": [],
    "Funkce - Definiční obor": ["SŠ - Elementární funkce", "SŠ - Nerovnice"],
    "Funkce - Aritmetika": ["SŠ - Elementární funkce"],
    "Funkce - Skládání/rozkládání": ["Funkce - Aritmetika"],
    "Funkce - Sudá/lichá": ["SŠ - Elementární funkce"],
    "Funkce - Inverzní funkce": ["Funkce - Skládání/rozkládání", "Funkce - Definiční obor"],
    "Funkce - Tečna ke grafu": ["Derivace - Sčítání"],
    "Funkce - Asymptota": ["Limita - Vytknutí nejvyšší mocniny", "Limita - Jednostranné limity"],
    "Monotonie a extrémy": ["Derivace - Složená funkce", "SŠ - Nerovnice"],
    "Konvexnost/konkávnost": ["Derivace - Vyšší řády", "Monotonie a extrémy"],
    "Spojitost - Spojitost": ["Limita - Jednostranné limity"],
    "Spojitost - Bolzanova věta": ["Spojitost - Spojitost"],
    "Limita - VOAL (dosazení)": ["Funkce - Definiční obor"],
    "Limita - LVL (krácení)": ["Limita - VOAL (dosazení)"],
    "Limita - S odmocninou": ["Limita - LVL (krácení)"],
    "Limita - Vytknutí nejvyšší mocniny": ["Limita - VOAL (dosazení)"],
    "Limita - Jednostranné limity": ["Limita - VOAL (dosazení)"],
    "Limita - Limita složené funkce": ["Limita - VOAL (dosazení)", "Funkce - Skládání/rozkládání"],
    "Limita - Lhopitalovo pravidlo": ["Limita - LVL (krácení)", "Derivace - Podíl"],
    "Derivace - Definice": ["Limita - LVL (krácení)"],
    "Derivace - Sčítání": ["Funkce - Aritmetika"],
    "Derivace - Součin": ["Derivace - Sčítání"],
    "Derivace - Podíl": ["Derivace - Součin"],
    "Derivace - Složená funkce": ["Derivace - Sčítání", "Funkce - Skládání/rozkládání"],
    "Derivace - Diferenciál": ["Derivace - Složená funkce"],
    "Derivace - Taylorův polynom": ["Derivace - Vyšší řády"],
    "Derivace - Vyšší řády": ["Derivace - Složená funkce"],
    "Průběh funkce": ["Monotonie a extrémy", "Konvexnost/konkávnost", "Funkce - Asymptota"],
    "Primitivní funkce - Sčítání": ["Derivace - Sčítání"],
    "Primitivní funkce - Per partes": ["Primitivní funkce - Sčítání", "Derivace - Součin"],
    "Primitivní funkce - 1.věta o subustituci": ["Primitivní funkce - Sčítání", "Derivace - Složená funkce"],
    "Primitivní funkce - 2.věta o substituci": ["Primitivní funkce - 1.věta o subustituci"],
    "Primitivní funkce - Racionální funkce": ["Primitivní funkce - 1.věta o subustituci"],
    "Určitý integrál - Sčítání": ["Primitivní funkce - Sčítání"],
    "Určitý integrál - Aditivita": ["Určitý integrál - Sčítání"],
    "Určitý integrál - Per partes": ["Určitý integrál - Sčítání", "Primitivní funkce - Per partes"],
    "Určitý integrál - 1.věta o substituci": ["Určitý integrál - Sčítání", "Primitivní funkce - 1.věta o subustituci"],
    "Určitý integrál - 2.věta o substituci": ["Určitý integrál - 1.věta o substituci", "Primitivní funkce - 2.věta o substituci"],
    "Určitý integrál - Racionální funkce": ["Určitý integrál - Sčítání", "Primitivní funkce - Racionální funkce"],
    "Určitý integrál - Nevlastní": ["Určitý integrál - Sčítání", "Limita - Vytknutí nejvyšší mocniny"],
    "Určitý integrál - Obsah plochy": ["Určitý integrál - Aditivita", "SŠ - Rovnice"],
}


def _check_graph():
    assert set(PREREQUISITES) == set(TASK_CATEGORIES), \
        set(PREREQUISITES) ^ set(TASK_CATEGORIES)
    for cat, pre in PREREQUISITES.items():
        for p in pre:
            assert p in PREREQUISITES, f"{cat}: neznámá prerekvizita {p}"
    depth_of(TASK_CATEGORIES[0])  # odhalí cyklus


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


def successors(category):
    return [c for c, pre in PREREQUISITES.items() if category in pre]


def is_unlocked(category, mastery, threshold=UNLOCK_THRESHOLD):
    return all(mastery.get(p, 0.0) >= threshold for p in PREREQUISITES.get(category, []))


def unmet_prerequisites(category, mastery, threshold=UNLOCK_THRESHOLD):
    return [p for p in PREREQUISITES.get(category, []) if mastery.get(p, 0.0) < threshold]


def frontier_towards(target, mastery, threshold=UNLOCK_THRESHOLD):
    """Odemčené a nezvládnuté kategorie, přes které vede cesta k cíli.

    Když je cíl odemčený, vrátí [cíl]. Jinak sestoupí po nesplněných
    prerekvizitách až k těm, které už odemčené jsou (zpětný průchod grafem).
    """
    if is_unlocked(target, mastery, threshold):
        return [target]
    out, seen, stack = [], set(), list(unmet_prerequisites(target, mastery, threshold))
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        if is_unlocked(c, mastery, threshold):
            out.append(c)
        else:
            stack.extend(unmet_prerequisites(c, mastery, threshold))
    return sorted(out, key=lambda c: (depth_of(c), TASK_CATEGORIES.index(c)))


def unlocked_categories(mastery, threshold=UNLOCK_THRESHOLD):
    return [c for c in TASK_CATEGORIES if is_unlocked(c, mastery, threshold)]


_check_graph()
