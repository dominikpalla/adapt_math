"""Testy enginu: .venv/bin/python -m unittest tests.test_engine.test_engine"""

import os
import random
import sys
import unittest
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from engine import core, mask  # noqa: E402
from engine.weights import default_vector, normalized, task_vector  # noqa: E402
from tasks.knowledge_weights import TASK_CATEGORIES  # noqa: E402

PROP = "Vlastnosti - Racionální funkce"
TYPE = "Typ - Aplikační"
SK1 = "Dovednosti - Úpravy zlomků"
SK2 = "Dovednosti - Aplikace vzorce"


class WeightsTest(unittest.TestCase):
    def test_vs_ratio(self):
        v = default_vector("Limita - LVL (krácení)", [PROP], [], [SK1, SK2])
        self.assertEqual(v, {"Limita - LVL (krácení)": 70, PROP: 20, SK1: 5, SK2: 5})

    def test_ss_ratio(self):
        v = default_vector("SŠ - Rovnice", [PROP], [], [SK1])
        self.assertEqual(v, {"SŠ - Rovnice": 50, PROP: 30, SK1: 20})

    def test_types_share_property_part(self):
        v = default_vector("Derivace - Součin", [PROP], [TYPE], [SK1])
        self.assertEqual(v[PROP], 10)
        self.assertEqual(v[TYPE], 10)

    def test_missing_groups_renormalize(self):
        self.assertEqual(default_vector("Derivace - Součin", [], [], []), {"Derivace - Součin": 100})
        v = default_vector("Derivace - Součin", [], [], [SK1])
        self.assertEqual(v, {"Derivace - Součin": 88, SK1: 12})

    def test_sum_is_always_100(self):
        rng = random.Random(3)
        props = [p for p in ["Vlastnosti - Lineární", "Vlastnosti - Kvadratická", "Vlastnosti - Mocninná", PROP]]
        skills = [SK1, SK2, "Dovednosti - Substituce"]
        for _ in range(200):
            cat = rng.choice(TASK_CATEGORIES)
            v = default_vector(cat, rng.sample(props, rng.randint(0, 4)), [], rng.sample(skills, rng.randint(0, 3)))
            self.assertEqual(sum(v.values()), 100)

    def test_no_category(self):
        self.assertEqual(default_vector(None, [PROP], [], [SK1]), {})
        self.assertEqual(default_vector("Neexistuje", [PROP], [], [SK1]), {})

    def test_manual_vector_wins(self):
        t = NS(knowledge_vector={"Derivace - Součin": 40, SK1: 60}, category="Derivace - Součin",
               properties=[], task_type=[], skills=[])
        self.assertAlmostEqual(task_vector(t)[SK1], 0.6)
        self.assertAlmostEqual(sum(normalized({"a": 1}).values() or [0]), 0)


class MaskTest(unittest.TestCase):
    LVL = "Limita - LVL (krácení)"

    def test_graph_is_complete_dag(self):
        self.assertEqual(set(mask.PREREQUISITES), set(TASK_CATEGORIES))
        for c in TASK_CATEGORIES:
            mask.depth_of(c)

    def test_table_values(self):
        # Hodnoty z tabulky masky kategorií (J. Medková, 4. 11. 2026).
        self.assertEqual(mask.REQUIRED[self.LVL]["Limita - VOAL (dosazení)"], 0.75)
        self.assertEqual(mask.REQUIRED[self.LVL]["Funkce - Skládání/rozkládání"], 0.5)
        self.assertEqual(mask.REQUIRED["SŠ - Nerovnice"], {"SŠ - Rovnice": 0.3})
        self.assertEqual(mask.REQUIRED["Výroková logika"], {})
        self.assertEqual(mask.REQUIRED["Derivace - Definice"], {})
        self.assertIn("Monotonie a extrémy - kvadratická", mask.SKIPPED_ROWS)

    def test_threshold_per_edge(self):
        m = {c: 0.95 for c in TASK_CATEGORIES}
        m["Funkce - Skládání/rozkládání"] = 0.5      # práh 50 → splněno
        self.assertTrue(mask.is_unlocked(self.LVL, m))
        m["Funkce - Skládání/rozkládání"] = 0.49
        self.assertEqual(mask.unmet_prerequisites(self.LVL, m), ["Funkce - Skládání/rozkládání"])
        m["Funkce - Skládání/rozkládání"] = 0.95
        m["Limita - VOAL (dosazení)"] = 0.7           # práh 75 → nesplněno
        self.assertFalse(mask.is_unlocked(self.LVL, m))
        self.assertTrue(mask.is_unlocked(self.LVL, m, threshold=0.6))
        self.assertTrue(mask.is_unlocked(self.LVL, m, threshold=0.0))

    def test_scale(self):
        self.assertAlmostEqual(mask.need(self.LVL, "Limita - VOAL (dosazení)", scale=0.8), 0.6)
        self.assertAlmostEqual(mask.need(self.LVL, "Limita - VOAL (dosazení)", scale=1.5), mask.SCALE_CAP)

    def test_direct_prerequisites_for_drawing(self):
        self.assertEqual(mask.direct_prerequisites(self.LVL), ["Limita - VOAL (dosazení)"])
        self.assertEqual(mask.direct_prerequisites("Derivace - Podíl"), ["Derivace - Součin"])

    def test_frontier_descends_to_unlocked(self):
        m = {c: 0.1 for c in TASK_CATEGORIES}
        m.update({"SŠ - Algebraické výrazy": 0.9, "SŠ - Elementární funkce": 0.9, "SŠ - Rovnice": 0.9})
        self.assertEqual(mask.frontier_towards(self.LVL, m), ["Funkce - Aritmetika", "SŠ - Nerovnice"])
        m.update({"SŠ - Nerovnice": 0.6, "Funkce - Aritmetika": 0.8})
        self.assertEqual(mask.frontier_towards(self.LVL, m), ["Funkce - Definiční obor"])
        m.update({"Funkce - Definiční obor": 0.8, "Funkce - Skládání/rozkládání": 0.5,
                  "Funkce - Sudá/lichá": 0.5, "Funkce - Inverzní funkce": 0.5})
        self.assertEqual(mask.frontier_towards(self.LVL, m), ["Limita - VOAL (dosazení)"])
        m["Limita - VOAL (dosazení)"] = 0.75
        self.assertEqual(mask.frontier_towards(self.LVL, m), [self.LVL])


def make_pool():
    pool = []
    for c in TASK_CATEGORIES:
        for i, b in enumerate((-2.0, 0.0, 2.0, 0.0)):
            pool.append(core.TaskInfo(f"{c}#{i}", c, normalized(default_vector(c, [PROP], [], [SK1])), b))
    return pool


class UpdateTest(unittest.TestCase):
    vec = {"Limita - LVL (krácení)": 0.7, PROP: 0.2, SK1: 0.1}

    def test_correct_raises_wrong_lowers(self):
        m = core.initial_mastery()
        for rule in ("multiplicative", "additive"):
            p = core.Params(rule=rule)
            up, _ = core.update(m, self.vec, True, 0.8, False, p)
            down, _ = core.update(m, self.vec, False, 0.8, False, p)
            for k in self.vec:
                self.assertGreater(up[k], m[k], (rule, k))
                self.assertLess(down[k], m[k] + 1e-9 + p.learn_rate * self.vec[k], (rule, k))

    def test_bigger_weight_bigger_change(self):
        m = {k: 0.3 for k in core.initial_mastery()}
        up, _ = core.update(m, self.vec, True, 1.0)
        self.assertGreater(up["Limita - LVL (krácení)"] - 0.3, up[PROP] - 0.3)
        self.assertGreater(up[PROP] - 0.3, up[SK1] - 0.3)

    def test_hint_and_confidence(self):
        m = core.initial_mastery()
        full, _ = core.update(m, self.vec, True, 1.0, False)
        hint, _ = core.update(m, self.vec, True, 1.0, True)
        low, _ = core.update(m, self.vec, True, 0.0, False)
        k = "Limita - LVL (krácení)"
        self.assertGreater(full[k], hint[k])
        self.assertGreater(full[k], low[k])

    def test_bounds(self):
        m = core.initial_mastery()
        for _ in range(100):
            m, _ = core.update(m, self.vec, True, 1.0)
        self.assertLessEqual(max(m.values()), core.P_MAX)
        for _ in range(200):
            m, _ = core.update(m, self.vec, False, 1.0)
        self.assertGreaterEqual(min(m.values()), core.P_MIN)

    def test_multiplicative_not_saturating_after_two(self):
        # Vada aditivního tvaru: dvě sebejisté správné odpovědi a strop.
        m = {k: 0.5 for k in core.initial_mastery()}
        vec = {"Limita - LVL (krácení)": 1.0}
        mm, ma = dict(m), dict(m)
        for _ in range(2):
            mm, _ = core.update(mm, vec, True, 1.0, params=core.Params(rule="multiplicative"))
            ma, _ = core.update(ma, vec, True, 1.0, params=core.Params(rule="additive"))
        self.assertLess(mm["Limita - LVL (krácení)"], 0.95)


class SelectTest(unittest.TestCase):
    def setUp(self):
        self.pool = make_pool()
        self.rng = random.Random(0)

    def test_locked_target_routes_to_prerequisite(self):
        m = core.initial_mastery()
        sel = core.select_next(self.pool, m, [], "Limita - LVL (krácení)", rng=self.rng)
        self.assertEqual(sel.reason, "prerequisite")
        cat = sel.task_id.split("#")[0]
        self.assertTrue(mask.is_unlocked(cat, m))

    def test_unlocked_target_and_irt_targeting(self):
        m = core.initial_mastery(preset="pokrocily")
        m["Limita - VOAL (dosazení)"] = 0.9
        for k in ("Limita - LVL (krácení)", PROP, SK1):
            m[k] = 0.15
        sel = core.select_next(self.pool, m, [], "Limita - LVL (krácení)", rng=self.rng)
        self.assertEqual(sel.reason, "target")
        self.assertTrue(sel.task_id.startswith("Limita - LVL (krácení)"))
        # Slabý student (θ ≈ −1.5) dostane lehkou úlohu.
        self.assertEqual(sel.b, -2.0)

    def test_strong_student_gets_harder_task(self):
        m = core.initial_mastery(preset="pokrocily")
        m["Limita - VOAL (dosazení)"] = 0.9
        for k in ("Limita - LVL (krácení)", PROP, SK1):
            m[k] = 0.85
        sel = core.select_next(self.pool, m, [], "Limita - LVL (krácení)", rng=self.rng)
        self.assertEqual(sel.b, 2.0)

    def test_answered_tasks_not_repeated(self):
        m = core.initial_mastery(preset="absolvent_ss")
        hist, seen = [], set()
        for _ in range(4):
            sel = core.select_next(self.pool, m, hist, "SŠ - Rovnice", rng=self.rng)
            self.assertNotIn(sel.task_id, seen)
            seen.add(sel.task_id)
            hist.append({"task_id": sel.task_id, "category": "SŠ - Rovnice", "correct": True})
        sel = core.select_next(self.pool, m, hist, "SŠ - Rovnice", rng=self.rng)
        self.assertEqual(sel.reason, "repeat")

    def test_topic_boosting_steps_back(self):
        m = core.initial_mastery(preset="pokrocily")
        m["Funkce - Aritmetika"] = 0.76
        target = "Derivace - Sčítání"
        hist = [{"task_id": f"{target}#{i}", "category": target, "correct": False} for i in range(3)]
        sel = core.select_next(self.pool, m, hist, target, rng=self.rng)
        self.assertEqual(sel.reason, "boost")
        self.assertEqual(sel.focus, ["Funkce - Aritmetika"])

    def test_topic_boosting_never_enters_locked_category(self):
        # Funkce - Definiční obor má P 0.6, ale sama je zamčená (SŠ - Nerovnice pod 50 %).
        m = core.initial_mastery(preset="pokrocily")
        m["SŠ - Nerovnice"] = 0.3
        m["Funkce - Definiční obor"] = 0.76
        target = "Derivace - Sčítání"
        hist = [{"task_id": f"{target}#{i}", "category": target, "correct": False} for i in range(3)]
        sel = core.select_next(self.pool, m, hist, target, rng=self.rng)
        self.assertEqual(sel.reason, "boost")
        self.assertNotIn("Funkce - Definiční obor", sel.focus)
        self.assertTrue(all(mask.is_unlocked(c, m) for c in sel.focus))

    def test_selected_task_always_passes_mask(self):
        rng = random.Random(5)
        for preset in core.PRESETS:
            for target in [None, "group:limita", "group:derivace", "Průběh funkce", "Primitivní funkce - Per partes"]:
                m = core.initial_mastery(preset=preset)
                hist = []
                for step in range(40):
                    sel = core.select_next(self.pool, m, hist, target, rng=rng)
                    if sel.task_id is None:
                        break
                    cat = sel.task_id.split("#")[0]
                    view, _ = core._mask_view(m, self.pool, core.Params())
                    self.assertTrue(mask.is_unlocked(cat, view), (preset, target, step, cat))
                    ok = rng.random() < 0.5
                    t = next(t for t in self.pool if t.task_id == sel.task_id)
                    m, _ = core.update(m, t.vector, ok, 0.6, False, None, t.b)
                    hist.append({"task_id": t.task_id, "category": cat, "correct": ok})

    def test_done_when_mastered(self):
        m = core.initial_mastery()
        m["SŠ - Rovnice"] = 0.95
        sel = core.select_next(self.pool, m, [], "SŠ - Rovnice", rng=self.rng)
        self.assertEqual(sel.reason, "done")
        self.assertIsNone(sel.task_id)

    def test_category_without_tasks_inherits_lock(self):
        pool = [t for t in self.pool if t.category != "Limita - Jednostranné limity"]
        m = core.initial_mastery()
        cats = {c["name"]: c for c in core.category_snapshot(m, pool)}
        self.assertFalse(cats["Spojitost - Spojitost"]["unlocked"])
        # Jednostranné limity nemají úlohy: jejich požadavek se splní, když jsou splněné jejich prerekvizity.
        m = core.initial_mastery(preset="pokrocily")
        m["Limita - Jednostranné limity"] = 0.1
        cats = {c["name"]: c for c in core.category_snapshot(m, pool)}
        self.assertTrue(cats["Spojitost - Spojitost"]["unlocked"])
        cats = {c["name"]: c for c in core.category_snapshot(m, self.pool)}
        self.assertFalse(cats["Spojitost - Spojitost"]["unlocked"])


if __name__ == "__main__":
    unittest.main()
