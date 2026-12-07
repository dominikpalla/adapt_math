"""Testovací podepsaný odkaz na /launch (bez Moodlu). Platí 60 s a jen jednou.

    ADAPTMATH_LAUNCH_SECRET=... .venv/bin/python scripts/make_launch_link.py [--base URL] [--pid HEX64] [--role student]

Klíč se čte z proměnné prostředí, nikdy se nevypisuje.
"""

import argparse
import os
import secrets
import sys
import time
from urllib.parse import urlencode

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from moodle_launch import sign  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="https://moodlefim.uhk.cz/adaptmath")
ap.add_argument("--pid", default="0" * 63 + "1")
ap.add_argument("--course", default="64")
ap.add_argument("--role", default="student", choices=["student", "teacher"])
a = ap.parse_args()
secret = os.environ.get("ADAPTMATH_LAUNCH_SECRET")
if not secret:
    sys.exit("Chybí ADAPTMATH_LAUNCH_SECRET v prostředí.")
p = {"v": "1", "pid": a.pid, "course_id": a.course, "role": a.role,
     "ts": str(int(time.time())), "nonce": secrets.token_hex(16)}
p["sig"] = sign(secret, p)
print(f"{a.base.rstrip('/')}/launch?{urlencode(p)}")
