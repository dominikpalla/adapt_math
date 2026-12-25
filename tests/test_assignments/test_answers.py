"""Spustí jednotkové testy odpovědí v Node.js: python -m tests.test_assignments

Vyhodnocování běží v prohlížeči, proto jsou samotné testy v jednotkove.test.mjs
a pisanie.test.mjs. Známé chyby aplikace jsou tam označené a výsledek nepokazí. Jakmile se některá
opraví, test selže a připomene, že se má označení odstranit.
"""

import re
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = re.compile(r"^\s*(not ok|ok) \d+ - (.*?)( # TODO.*)?$", re.M)


class AnswersTest(unittest.TestCase):
    def test_answers(self):
        if not shutil.which("node"):
            self.skipTest("chybí Node.js")
        if not (HERE / "node_modules").is_dir():
            self.skipTest("chybí knihovny, spusťte: npm install --prefix tests/test_assignments")
        r = subprocess.run(["node", "--test", "--test-reporter=tap", "jednotkove.test.mjs", "pisanie.test.mjs"],
                           cwd=HERE, capture_output=True, text=True, encoding="utf-8", timeout=120)
        rows = RESULT.findall(r.stdout)
        self.assertTrue(rows, r.stdout + r.stderr)
        known = [name for state, name, todo in rows if todo and state == "not ok"]
        fixed = [name for state, name, todo in rows if todo and state == "ok"]
        print(f"\nOdpovědi: známých chyb aplikace {len(known)}")
        for name in known:
            print("  -", name.replace("\\\\", "\\"))  # TAP zdvojuje zpětná lomítka
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(fixed, [], "Opravené chyby, odstraňte označení v jednotkove.test.mjs nebo pisanie_zname.json")


if __name__ == "__main__":
    unittest.main()
