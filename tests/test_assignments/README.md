# Testy vyhodnocovania odpovedí

Skúšajú skutočnú funkciu `evaluateResult` zo `static/learn_eval.js`. Kód aplikácie len čítajú.

Potrebujú Node.js a raz nainštalované knižnice: `npm install --prefix tests/test_assignments`

Z koreňa repozitára:

- `python -m tests.test_assignments`: jednotkové testy. Známe chyby aplikácie vypíše, ale nepočíta ich ako zlyhanie.

V tomto priečinku:

- `npm run vsetko`: všetky úlohy v rôznych zápisoch, výsledok je v `SPRAVA.md`.
- `npm run prehliadac`: rovnaké skúšky v prehliadači na http://localhost:5055, až po `npm run vsetko`.

Úlohy zo servera: export tabuľky `math_tasks` (JSON) daj sem a spusti
`python3 export_uloh.py export.json && node over_ulohy.mjs && node sprava.mjs`.
