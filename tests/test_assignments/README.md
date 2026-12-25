# Testy vyhodnocovania odpovedí

Skúšajú skutočnú funkciu `evaluateResult` zo `static/learn_eval.js`. Kód aplikácie len čítajú.

Potrebujú Node.js a raz nainštalované knižnice: `npm install --prefix tests/test_assignments`

Z koreňa repozitára:

- `python -m tests.test_assignments`: jednotkové testy. Známe chyby aplikácie vypíše, ale nepočíta ich ako zlyhanie.

V tomto priečinku:

- `pisanie_zoznam.mjs`: čo študenti píšu na klávesnici. Sem pridávaj ďalšie zápisy.
- `pisanie_zname.json`: zápisy, ktoré aplikácia zatiaľ hodnotí zle.
- `navrh_parsera.mjs`: návrh zjednotenia zápisu pred porovnaním, aplikácia ho nepoužíva. `node navrh_parsera.mjs` porovná výsledky s ním a bez neho.

- `npm run vsetko`: všetky úlohy v rôznych zápisoch, výsledok je v `SPRAVA.md`.
- `npm run prehliadac`: rovnaké skúšky v prehliadači na http://localhost:5055, až po `npm run vsetko`. Adresa http://localhost:5055/pisanie znova zachytí, čo pole uloží (`pisanie.json`), treba to po zmene zoznamu alebo verzie MathLive.

Úlohy zo servera: export tabuľky `math_tasks` (JSON) daj sem a spusti
`python3 export_uloh.py export.json && node over_ulohy.mjs && node sprava.mjs`.
