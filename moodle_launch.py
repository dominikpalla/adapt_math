"""Přihlášení studenta z Moodlu podepsaným odkazem (plugin local_adaptmath).

    GET /launch?v=1&pid=…&course_id=…&role=…&ts=…&nonce=…&sig=…

Podle LAUNCH_SPEC.md (K. Šteflovič, 27. 11. 2026):
  1. všechny parametry přítomné,
  2. sig = HMAC-SHA256(ADAPTMATH_LAUNCH_SECRET, "v|pid|course_id|role|ts|nonce"),
     porovnání v konstantním čase,
  3. formát hodnot,
  4. stáří odkazu nejvýš 60 s, z budoucnosti nejvýš 30 s (rozdíl hodin),
  5. nonce jen jednou (tabulka launch_nonces),
  6. session.clear() a do session student_pid, course_id, role,
  7. přesměrování 302 na /moodle bez parametrů.
Při chybě 403 bez podrobností, důvod jen do logu.
Nepovinný parametr target nastaví cíl podle aktivity, např. group:limita; prázdný = celé kurikulum.

Student se pak v aplikaci pozná jen podle student_pid v session: learn._check_id
pustí pseudonym (64 hex znaků) jen tomu, komu patří session. Session studenta
platí nejvýš STUDENT_SESSION_HOURS od přihlášení.
"""

import hashlib
import hmac
import logging
import os
import re
import time

from flask import Blueprint, redirect, render_template, session, url_for
from flask import request
from sqlalchemy.exc import IntegrityError

from model import LaunchNonce

bp = Blueprint("launch", __name__)
log = logging.getLogger("adaptmath.launch")
SessionLocal = None

FIELDS = ("v", "pid", "course_id", "role", "ts", "nonce")
MAX_AGE = 60            # s, nejstarší přijatý odkaz
CLOCK_SKEW = 30         # s, tolerance odkazu z budoucnosti
NONCE_KEEP = 600        # s, jak dlouho držet použité nonce (víc než MAX_AGE + CLOCK_SKEW)
STUDENT_SESSION_HOURS = 4

PID_RE = re.compile(r"^[0-9a-f]{64}$")
FORMAT = {
    "v": re.compile(r"^1$"),
    "pid": PID_RE,
    "course_id": re.compile(r"^[0-9]{1,18}$"),
    "role": re.compile(r"^(student|teacher)$"),
    "ts": re.compile(r"^[0-9]{1,12}$"),
    "nonce": re.compile(r"^[0-9a-f]{32}$"),
    "sig": re.compile(r"^[0-9a-f]{64}$"),
}


class LaunchError(Exception):
    """Důvod odmítnutí, jen pro log."""


def init(app, session_factory):
    global SessionLocal
    SessionLocal = session_factory
    if not log.handlers:  # do stderr, tedy do journalu služby
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
        log.addHandler(h)
        log.setLevel(logging.INFO)
    app.register_blueprint(bp)


def sign(secret, params):
    message = "|".join(str(params[f]) for f in FIELDS)
    return hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()


def site_secrets():
    """{moodle: klíč}. Každý Moodle má vlastní klíč a podle něj se pozná.

    ADAPTMATH_LAUNCH_SECRET je "default", ADAPTMATH_LAUNCH_SECRET_KURZY je "kurzy".
    """
    prefix = "ADAPTMATH_LAUNCH_SECRET"
    out = {"default": os.environ.get(prefix, "")}
    for name, value in os.environ.items():
        if name.startswith(prefix + "_"):
            out[name[len(prefix) + 1:].lower()] = value
    return {site: secret for site, secret in out.items() if secret}


def find_site(params, sign_fn, required):
    """(moodle, klíč), kterému odpovídá podpis. Když žádnému, ("", první klíč)."""
    secrets = site_secrets()
    found = None
    if all(params.get(f) is not None for f in required + ("sig",)):
        for site, secret in secrets.items():
            ok = hmac.compare_digest(sign_fn(secret, params).encode("utf-8"), params["sig"].encode("utf-8"))
            if ok and found is None:
                found = (site, secret)
    return found or ("", next(iter(secrets.values()), ""))


def check_link(params, secret, now=None):
    """Kroky 1 až 4 specifikace. Vrátí ověřené hodnoty, jinak vyhodí LaunchError."""
    if not secret:
        raise LaunchError("launch secret not configured")
    missing = [f for f in FIELDS + ("sig",) if not params.get(f)]
    if missing:
        raise LaunchError("missing parameters: " + ",".join(missing))
    expected = sign(secret, params)
    if not hmac.compare_digest(expected.encode("utf-8"), params["sig"].encode("utf-8")):
        raise LaunchError("bad signature")
    bad = [f for f, rx in FORMAT.items() if not rx.match(params[f])]
    if bad:
        raise LaunchError("bad format: " + ",".join(bad))
    now = time.time() if now is None else now
    age = now - int(params["ts"])
    if age > MAX_AGE:
        raise LaunchError(f"link expired ({age:.0f} s)")
    if age < -CLOCK_SKEW:
        raise LaunchError(f"link from the future ({-age:.0f} s)")
    return {f: params[f] for f in FIELDS}


def _use_nonce(nonce, now):
    db = SessionLocal()
    try:
        db.query(LaunchNonce).filter(LaunchNonce.created_at < now - NONCE_KEEP).delete()
        db.add(LaunchNonce(nonce=nonce, created_at=now))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise LaunchError("nonce reused")
    finally:
        db.close()


def current_student():
    """student_pid z platné session studenta, jinak None."""
    pid = session.get("student_pid")
    started = session.get("launch_at") or 0
    if not pid or time.time() - started > STUDENT_SESSION_HOURS * 3600:
        return None
    return pid


def current_course():
    """(moodle, course_id) z platné session studenta, jinak (None, None)."""
    if not current_student():
        return None, None
    return session.get("site", "default"), session.get("course_id")


@bp.route("/launch")
def launch():
    now = time.time()
    try:
        site, secret = find_site(request.args, sign, FIELDS)
        data = check_link(request.args, secret, now)
        _use_nonce(data["nonce"], now)
    except LaunchError as e:
        log.warning("launch rejected: %s (pid %s…, ip %s)", e,
                    (request.args.get("pid") or "")[:8], request.remote_addr)
        return "Přístup odepřen.", 403
    session.clear()
    session["student_pid"] = data["pid"]
    session["site"] = site
    session["course_id"] = data["course_id"]
    session["role"] = data["role"]
    session["launch_at"] = now
    if "target" in request.args:  # nepodepsaný, cíl si student může změnit i na stránce
        session["launch_target"] = request.args["target"][:100]
    log.info("launch ok: pid %s…, moodle %s, course %s, role %s",
             data["pid"][:8], site, data["course_id"], data["role"])
    return redirect(url_for("launch.student_home"), code=302)


@bp.route("/moodle")
def student_home():
    pid = current_student()
    if not pid:
        return render_template("learn_moodle_only.html"), 403
    import learn  # až tady, learn importuje tenhle modul
    return learn.render_learner(pid, session.pop("launch_target", None))
