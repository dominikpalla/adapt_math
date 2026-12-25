"""Testy výsledků pro Moodle (/results): .venv/bin/python -m unittest tests.test_engine.test_results"""

import os
import secrets
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.test_engine.test_launch import link_params  # nastaví prostředí a testovací databázi
import moodle_launch
import moodle_results
from app import SessionLocal, app
from model import LearnerInteraction, LearnerProfile, MathTask

SPEC = Path(__file__).resolve().parents[2] / "docs" / "MOODLE_RESULTS_SPEC.md"
COURSE = "901"
OTHER_COURSE = "902"
CATEGORIES = {"t-lim": "limita", "t-der": "derivace"}


def request_params(**over):
    p = {"v": "1", "course_id": COURSE, "groups": "",
         "ts": str(int(time.time())), "nonce": secrets.token_hex(16)}
    p.update(over)
    p["sig"] = moodle_results.sign("test-secret", p)
    return p


def category_of(group):
    return next(c for c in moodle_results.TASK_CATEGORIES if moodle_results.WEIGHT_GROUPS[c] == group)


class ResultsTestCase(unittest.TestCase):
    def setUp(self):
        db = SessionLocal()
        db.query(LearnerInteraction).delete()
        db.query(LearnerProfile).delete()
        db.query(MathTask).delete()
        for task_id, group in CATEGORIES.items():
            c = category_of(group)
            db.add(MathTask(task_id=task_id, content_latex="x", category=c, irt_difficulty=0.0,
                            irt_discrimination=1.0, knowledge_vector={c: 100},
                            results=[{"key": "x", "type": "decimal", "expected": 1}]))
        db.commit()
        db.close()

    def login(self, pid=None, course=COURSE):
        client = app.test_client()
        pid = pid or secrets.token_hex(32)
        r = client.get("/launch", query_string=link_params(pid=pid, course_id=course))
        self.assertEqual(r.status_code, 302)
        client.get("/moodle")
        return client, pid

    def answer(self, client, pid, correct=True, answers=None):
        task = client.get(f"/api/learn/{pid}/state").get_json()["task"]
        r = client.post(f"/api/learn/{pid}/answer", json={
            "task_id": task["task_id"], "correct": correct, "confidence": 1,
            "answers": [{"key": "x", "value": "1"}] if answers is None else answers})
        self.assertEqual(r.status_code, 200)

    def results(self, **over):
        r = app.test_client().get("/results", query_string=request_params(**over))
        self.assertEqual(r.status_code, 200)
        return r.get_json()

    def set_mastery(self, pid, category, p):
        db = SessionLocal()
        profile = db.get(LearnerProfile, pid)
        profile.mastery = dict(profile.mastery, **{category: p})
        db.commit()
        db.close()


class RequestTest(ResultsTestCase):
    def test_spec_example(self):
        # Kontrolní příklad z docs/MOODLE_RESULTS_SPEC.md.
        p = {"v": "1", "course_id": "64", "groups": "derivace,limita",
             "ts": "1795790000", "nonce": "0123456789abcdef0123456789abcdef"}
        with open(SPEC, encoding="utf-8") as f:
            self.assertIn(moodle_results.sign("test-secret", p), f.read())

    def test_check_request_reasons(self):
        now = float(int(time.time()))
        cases = {
            "missing": ({k: v for k, v in request_params().items() if k != "groups"}, "missing"),
            "tampered": (dict(request_params(), course_id="65"), "bad signature"),
            "expired": (request_params(ts=str(int(now) - 61)), "expired"),
            "future": (request_params(ts=str(int(now) + 31)), "future"),
            "groups": (request_params(groups="limita,"), "bad format"),
            "course": (request_params(course_id="64\n"), "bad format"),
        }
        for name, (params, reason) in cases.items():
            with self.assertRaises(moodle_launch.LaunchError, msg=name) as cm:
                moodle_results.check_request(params, "test-secret", now)
            self.assertIn(reason, str(cm.exception), name)
        with self.assertRaises(moodle_launch.LaunchError):
            moodle_results.check_request(request_params(), "", now)

    def test_rejections_are_plain_403(self):
        for p in (dict(request_params(), sig="0" * 64), request_params(ts="1"), {}):
            r = app.test_client().get("/results", query_string=p)
            self.assertEqual(r.status_code, 403)
            self.assertNotIn(b"signature", r.data)

    def test_nonce_only_once(self):
        p = request_params()
        self.assertEqual(app.test_client().get("/results", query_string=p).status_code, 200)
        self.assertEqual(app.test_client().get("/results", query_string=p).status_code, 403)

    def test_launch_link_is_not_accepted(self):
        launch = link_params()
        r = app.test_client().get("/results", query_string=dict(launch, groups=""))
        self.assertEqual(r.status_code, 403)

    def test_unknown_group(self):
        for g in ("nic", "vlasnosti"):  # vlasnosti nejsou kategorie úloh
            r = app.test_client().get("/results", query_string=request_params(groups=g))
            self.assertEqual(r.status_code, 400)

    def test_response_is_not_cached(self):
        r = app.test_client().get("/results", query_string=request_params())
        self.assertEqual(r.headers["Cache-Control"], "no-store")


class CountingTest(ResultsTestCase):
    def test_empty_course(self):
        self.assertEqual(self.results()["students"], [])

    def test_counts_correct_and_wrong_but_not_dont_know(self):
        client, pid = self.login()
        self.answer(client, pid, correct=True)
        self.answer(client, pid, correct=False)
        self.answer(client, pid, correct=False, answers=[])  # Nevím
        data = self.results()
        self.assertEqual(data["course_id"], COURSE)
        self.assertEqual(len(data["students"]), 1)
        s = data["students"][0]
        self.assertEqual(set(s), {"pid", "answered", "mastered", "total", "last_answer_at", "locked"})
        self.assertEqual((s["pid"], s["answered"], s["total"]), (pid, 2, 2))
        self.assertAlmostEqual(s["last_answer_at"], time.time(), delta=5)

    def test_only_dont_know_is_not_listed(self):
        client, pid = self.login()
        self.answer(client, pid, correct=False, answers=[])
        self.assertEqual(self.results()["students"], [])

    def test_autopilot_is_not_counted(self):
        self.assertFalse(moodle_results.is_counted({"autopilot": "prumerny"}))
        self.assertFalse(moodle_results.is_counted(None))

    def test_answers_belong_to_the_course_opened(self):
        client, pid = self.login()
        self.answer(client, pid)
        client, _ = self.login(pid, OTHER_COURSE)
        self.answer(client, pid)
        self.answer(client, pid)
        self.assertEqual(self.results()["students"][0]["answered"], 1)
        self.assertEqual(self.results(course_id=OTHER_COURSE)["students"][0]["answered"], 2)

    def test_mastered_categories_by_group(self):
        client, pid = self.login()
        for target in ("group:limita", "group:derivace"):
            client.post(f"/api/learn/{pid}/target", json={"target": target})
            self.answer(client, pid)
        self.set_mastery(pid, category_of("limita"), 0.95)
        self.set_mastery(pid, category_of("derivace"), 0.5)
        self.set_mastery(pid, category_of("ui"), 0.95)  # bez úloh, nepočítá se

        def progress(groups):
            s = self.results(groups=groups)["students"][0]
            return s["mastered"], s["total"]
        self.assertEqual(progress(""), (1, 2))
        self.assertEqual(progress("limita"), (1, 1))
        self.assertEqual(progress("derivace"), (0, 1))
        self.assertEqual(progress("derivace,limita"), (1, 2))
        self.assertEqual(progress("ui"), (0, 0))

    def test_category_names_match_the_total(self):
        limita, derivace = category_of("limita"), category_of("derivace")
        self.assertEqual(self.results(groups="limita")["categories"], [limita])  # i bez studentů
        self.assertEqual(self.results(groups="ui")["categories"], [])            # bez úloh
        client, pid = self.login()
        self.answer(client, pid)
        data = self.results()
        self.assertEqual(sorted(data["categories"]), sorted([limita, derivace]))
        self.assertEqual(data["students"][0]["total"], len(data["categories"]))

    def test_answers_count_for_their_group(self):
        client, pid = self.login()
        client.post(f"/api/learn/{pid}/target", json={"target": "group:limita"})
        self.answer(client, pid)
        client.post(f"/api/learn/{pid}/target", json={"target": "group:derivace"})
        self.answer(client, pid)
        self.answer(client, pid)

        def answered(groups):
            s = self.results(groups=groups)["students"][0]
            self.assertEqual(s["last_answer_at"] is None, s["answered"] == 0)
            return s["answered"]
        self.assertEqual(answered(""), 3)
        self.assertEqual(answered("limita"), 1)
        self.assertEqual(answered("derivace"), 2)
        self.assertEqual(answered("derivace,limita"), 3)
        self.assertEqual(answered("pf"), 0)

    def test_prerequisite_counts_for_the_goal(self):
        ss, limita = category_of("ss"), category_of("limita")
        self.assertTrue(moodle_results.in_groups(ss, {"goal": limita}, {"limita"}))
        self.assertTrue(moodle_results.in_groups(ss, {"goal": limita}, {"ss"}))
        self.assertFalse(moodle_results.in_groups(ss, {"goal": limita}, {"pf"}))
        self.assertFalse(moodle_results.in_groups(ss, None, {"limita"}))

    def test_demo_has_no_course(self):
        client, _ = self.login()  # tým může mít zároveň otevřený Moodle
        client.get("/api/learn/demo-results/state")
        self.answer(client, "demo-results")
        self.assertEqual(self.results()["students"], [])


class TwoMoodlesTest(ResultsTestCase):
    """Dva Moodly se stejným číslem kurzu, každý se svým klíčem."""

    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ, {"ADAPTMATH_LAUNCH_SECRET_KURZY": "kurzy-secret"})
        env.start()
        self.addCleanup(env.stop)

    def signed(self, sign, params, secret):
        return dict(params, sig=sign(secret, params))

    def test_same_course_number_is_kept_apart(self):
        client, pid = self.login()
        self.answer(client, pid)
        client, other = app.test_client(), secrets.token_hex(32)
        link = self.signed(moodle_launch.sign, link_params(pid=other, course_id=COURSE), "kurzy-secret")
        self.assertEqual(client.get("/launch", query_string=link).status_code, 302)
        client.get("/moodle")
        self.answer(client, other)

        self.assertEqual([s["pid"] for s in self.results()["students"]], [pid])
        q = self.signed(moodle_results.sign, request_params(), "kurzy-secret")
        r = app.test_client().get("/results", query_string=q)
        self.assertEqual([s["pid"] for s in r.get_json()["students"]], [other])

    def test_unknown_secret_is_rejected(self):
        link = self.signed(moodle_launch.sign, link_params(), "jiny")
        self.assertEqual(app.test_client().get("/launch", query_string=link).status_code, 403)
        q = self.signed(moodle_results.sign, request_params(), "jiny")
        self.assertEqual(app.test_client().get("/results", query_string=q).status_code, 403)

    def test_no_secret_configured(self):
        with mock.patch.dict(os.environ, {"ADAPTMATH_LAUNCH_SECRET": "", "ADAPTMATH_LAUNCH_SECRET_KURZY": ""}):
            for sign, params, path in ((moodle_launch.sign, link_params(), "/launch"),
                                       (moodle_results.sign, request_params(), "/results")):
                r = app.test_client().get(path, query_string=self.signed(sign, params, ""))
                self.assertEqual(r.status_code, 403)


class LockedTest(ResultsTestCase):
    """Co studentovi otevírá maska kategorií."""

    def setUp(self):
        super().setUp()
        self.ss, self.obor, self.limita = "SŠ - Rovnice", "Funkce - Definiční obor", "Limita - VOAL (dosazení)"
        db = SessionLocal()
        db.query(MathTask).delete()
        for i, c in enumerate((self.ss, self.obor, self.limita)):
            db.add(MathTask(task_id=f"m{i}", content_latex="x", category=c, irt_difficulty=0.0, irt_discrimination=1.0,
                            knowledge_vector={c: 100}, results=[{"key": "x", "type": "decimal", "expected": 1}]))
        db.commit()
        db.close()

    def test_newcomer(self):
        def newcomer(groups):
            return self.results(groups=groups)["newcomer_locked"]
        self.assertIsNone(newcomer("ss"))
        self.assertIsNone(newcomer(""))
        self.assertIsNone(newcomer("limita,ss"))  # aspoň jedna kategorie je otevřená
        self.assertIsNone(newcomer("ui"))         # bez úloh není co zamknout
        self.assertEqual(newcomer("funkce"), {"needs": ["ss"], "next": ["ss"]})
        self.assertEqual(newcomer("limita"), {"needs": ["funkce"], "next": ["ss"]})

    def test_unlocks_with_mastery(self):
        client, pid = self.login()
        self.answer(client, pid)

        def state(groups):
            return self.results(groups=groups)["students"][0]["locked"]
        self.assertEqual(state("funkce")["needs"], ["ss"])
        self.set_mastery(pid, self.ss, 0.6)
        self.assertIsNone(state("funkce"))
        self.assertEqual(state("limita"), {"needs": ["funkce"], "next": ["funkce"]})
        self.set_mastery(pid, self.obor, 0.8)
        self.assertIsNone(state("limita"))


class LaunchTargetTest(ResultsTestCase):
    """Aktivita v Moodlu otevírá AdaptMath se svým cílem."""

    def open(self, client, pid, **extra):
        r = client.get("/launch", query_string=dict(link_params(pid=pid, course_id=COURSE), **extra))
        self.assertEqual(r.status_code, 302)
        self.assertNotIn("target", r.headers["Location"])
        client.get("/moodle")
        return client.get(f"/api/learn/{pid}/state").get_json()

    def test_target_follows_the_activity(self):
        client, pid = app.test_client(), secrets.token_hex(32)
        st = self.open(client, pid, target="group:limita")
        self.assertEqual((st["target"], st["task"]["task_id"]), ("group:limita", "t-lim"))
        st = self.open(client, pid, target="group:derivace")
        self.assertEqual((st["target"], st["task"]["task_id"]), ("group:derivace", "t-der"))
        self.assertEqual(self.open(client, pid)["target"], "group:derivace")  # starší plugin cíl neposílá
        self.assertIsNone(self.open(client, pid, target="")["target"])
        self.assertIsNone(self.open(client, pid, target="group:nic")["target"])

    def test_reload_keeps_the_target_chosen_by_student(self):
        client, pid = app.test_client(), secrets.token_hex(32)
        self.open(client, pid, target="group:limita")
        client.post(f"/api/learn/{pid}/target", json={"target": "group:derivace"})
        client.get("/moodle")
        self.assertEqual(client.get(f"/api/learn/{pid}/state").get_json()["target"], "group:derivace")


class DemoControlsTest(ResultsTestCase):
    def test_moodle_student_cannot_use_demo_controls(self):
        client, pid = self.login()
        self.answer(client, pid)
        self.assertEqual(client.post(f"/api/learn/{pid}/reset", json={}).status_code, 403)
        self.assertEqual(client.post(f"/api/learn/{pid}/autopilot", json={"steps": 5}).status_code, 403)
        self.assertEqual(self.results()["students"][0]["answered"], 1)

    def test_moodle_student_can_change_target_but_not_rule(self):
        client, pid = self.login()
        st = client.post(f"/api/learn/{pid}/target",
                         json={"target": "group:limita", "rule": "additive"}).get_json()
        self.assertEqual((st["target"], st["rule"]), ("group:limita", "multiplicative"))

    def test_moodle_student_cannot_choose_starting_profile(self):
        client = app.test_client()
        pid = secrets.token_hex(32)
        client.get("/launch", query_string=link_params(pid=pid))
        st = client.get(f"/api/learn/{pid}/state?preset=pokrocily&rule=additive").get_json()
        self.assertEqual((st["preset"], st["rule"]), ("novacek", "multiplicative"))

    def test_controls_hidden_only_for_moodle(self):
        client, _ = self.login()
        self.assertIn(b'<body class="moodle">', client.get("/moodle").data)
        self.assertIn(b"<body>", client.get("/learn/demo-results").data)

    def test_demo_still_works(self):
        client = app.test_client()
        client.get("/api/learn/demo-results/state")
        r = client.post("/api/learn/demo-results/autopilot", json={"steps": 2})
        self.assertEqual(r.get_json()["stats"]["answered"], 2)
        r = client.post("/api/learn/demo-results/reset", json={"preset": "pokrocily", "rule": "additive"})
        self.assertEqual((r.get_json()["preset"], r.get_json()["rule"]), ("pokrocily", "additive"))


if __name__ == "__main__":
    unittest.main()
