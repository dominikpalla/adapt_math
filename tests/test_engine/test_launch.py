"""Testy přihlášení z Moodlu (/launch): .venv/bin/python -m unittest tests.test_engine.test_launch"""

import os
import secrets
import sys
import tempfile
import time
import unittest

_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False).name
os.environ.update({
    "DATABASE_URL": f"sqlite:///{_DB}",
    "SESSION_COOKIE_SECURE": "0",
    "FLASK_SECRET_KEY": "test-flask-key",
    "ADAPTMATH_LAUNCH_SECRET": "test-secret",
})
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import moodle_launch  # noqa: E402
from app import app  # noqa: E402

PID = "e22fd69a80abb2ff596a5293aaa5b5fc9cf53eb4147e75a14e5dc6d50f64cd2e"


def link_params(**over):
    p = {"v": "1", "pid": PID, "course_id": "64", "role": "student",
         "ts": str(int(time.time())), "nonce": secrets.token_hex(16)}
    p.update(over)
    p["sig"] = moodle_launch.sign("test-secret", p)
    return p


class SignatureTest(unittest.TestCase):
    def test_spec_example(self):
        # Kontrolní příklad z LAUNCH_SPEC.md, ověřený proti lib.php pluginu.
        p = {"v": "1", "pid": PID, "course_id": "64", "role": "student",
             "ts": "1795790000", "nonce": "0123456789abcdef0123456789abcdef"}
        self.assertEqual(moodle_launch.sign("test-secret", p),
                         "e1c9024e157e6c86c491f48c7db5703ea0b8aa20ec9ebb44313e956cfdda67e6")

    def test_check_link_reasons(self):
        now = float(int(time.time()))
        cases = {
            "missing": ({k: v for k, v in link_params().items() if k != "nonce"}, "missing"),
            "tampered": (dict(link_params(), course_id="65"), "bad signature"),
            "expired": (link_params(ts=str(int(now) - 61)), "expired"),
            "future": (link_params(ts=str(int(now) + 31)), "future"),
            "role": (link_params(role="admin"), "bad format"),
            "pid": (link_params(pid="ABC"), "bad format"),
        }
        for name, (params, reason) in cases.items():
            with self.assertRaises(moodle_launch.LaunchError, msg=name) as cm:
                moodle_launch.check_link(params, "test-secret", now)
            self.assertIn(reason, str(cm.exception), name)
        with self.assertRaises(moodle_launch.LaunchError):
            moodle_launch.check_link(link_params(), "", now)
        # na hraně tolerance projde
        moodle_launch.check_link(link_params(ts=str(int(now) - 60)), "test-secret", now)
        moodle_launch.check_link(link_params(ts=str(int(now) + 30)), "test-secret", now)


class LaunchFlowTest(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_valid_link_logs_in_and_redirects_without_params(self):
        r = self.c.get("/launch", query_string=link_params())
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/moodle"))
        with self.c.session_transaction() as s:
            self.assertEqual(s["student_pid"], PID)
            self.assertEqual(s["course_id"], "64")
            self.assertEqual(s["role"], "student")
        self.assertEqual(self.c.get("/moodle").status_code, 200)
        self.assertEqual(self.c.get(f"/api/learn/{PID}/state").status_code, 200)

    def test_nonce_only_once(self):
        p = link_params()
        self.assertEqual(self.c.get("/launch", query_string=p).status_code, 302)
        self.assertEqual(app.test_client().get("/launch", query_string=p).status_code, 403)

    def test_rejections_are_plain_403(self):
        for p in (dict(link_params(), sig="0" * 64), link_params(ts="1"), {}):
            r = self.c.get("/launch", query_string=p)
            self.assertEqual(r.status_code, 403)
            self.assertNotIn(b"signature", r.data)

    def test_launch_clears_old_session(self):
        with self.c.session_transaction() as s:
            s["logged_in"] = True
        self.c.get("/launch", query_string=link_params())
        with self.c.session_transaction() as s:
            self.assertNotIn("logged_in", s)

    def test_pseudonym_needs_session(self):
        other = "f" * 64
        self.assertEqual(self.c.get("/moodle").status_code, 403)
        self.assertEqual(self.c.get(f"/api/learn/{PID}/state").status_code, 403)
        self.assertEqual(self.c.get(f"/learn/{PID}").status_code, 403)
        self.c.get("/launch", query_string=link_params())
        self.assertEqual(self.c.get(f"/api/learn/{other}/state").status_code, 403)
        self.assertEqual(self.c.post(f"/api/learn/{other}/reset", json={}).status_code, 403)

    def test_student_session_expires(self):
        self.c.get("/launch", query_string=link_params())
        with self.c.session_transaction() as s:
            s["launch_at"] = time.time() - moodle_launch.STUDENT_SESSION_HOURS * 3600 - 1
        self.assertEqual(self.c.get("/moodle").status_code, 403)

    def test_demo_ids_still_open(self):
        self.assertEqual(self.c.get("/api/learn/demo-test-launch/state").status_code, 200)


if __name__ == "__main__":
    unittest.main()
