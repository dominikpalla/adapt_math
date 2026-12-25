"""Testy aplikace. Spouštějí se z kořene repozitáře:

    python -m tests                      # všechny
    python -m tests.test_engine          # engine, přihlášení a výsledky pro Moodle
    python -m tests.test_assignments     # vyhodnocování odpovědí na úlohy
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(folder):
    """Spustí všechny soubory test*.py ve složce. Další argumenty, např. -v, předá unittestu."""
    unittest.main(module=None, argv=["unittest", "discover", "-s", str(folder), "-t", str(ROOT), *sys.argv[1:]])
