"""Převede tabulku masky kategorií (xlsx) na engine/mask_table.py.

    python scripts/import_maska.py docs/podklady/AdaptMath_maska_kategorii_Medkova_20261104.xlsx

Potřebuje openpyxl (v produkčním venv není, stačí lokálně: pip install openpyxl).

Tvar tabulky (list „Maska“): řádek = kategorie, která se otevírá (sloupec B),
sloupce od I dál = prerekvizity. Číslo v buňce je, na kolik procent musí být
prerekvizita zvládnutá (P ≥ číslo / 100), aby se kategorie v řádku otevřela.
Prázdná buňka nebo 0 = bez požadavku.

Do masky jdou jen řádky, které jsou mezi TASK_CATEGORIES. Ostatní řádky
(např. navržené nové kategorie) a sloupce E–H (požadavky k testům) skript
vypíše jako přeskočené; jejich zapracování je samostatné rozhodnutí.
"""

import os
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tasks.knowledge_weights import TASK_CATEGORIES  # noqa: E402

FIRST_PREREQ_COL = 8   # sloupec I


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "engine", "mask_table.py")
    ws = openpyxl.load_workbook(src, data_only=True)["Maska"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    cols = {i: h for i, h in enumerate(hdr) if i >= FIRST_PREREQ_COL and h}
    bad_cols = [h for h in cols.values() if h not in TASK_CATEGORIES]
    if bad_cols:
        sys.exit(f"Neznámé kategorie ve sloupcích: {bad_cols}")

    table, skipped = {}, []
    for r in rows[1:]:
        cat = r[1]
        if not cat or cat == "CELKEM VÝSKYTŮ":
            continue
        if cat not in TASK_CATEGORIES:
            skipped.append(cat)
            continue
        req = {}
        for i, h in cols.items():
            v = r[i] if i < len(r) else None
            if v in (None, "", 0):
                continue
            v = int(round(float(v)))
            if not 0 < v <= 100:
                sys.exit(f"{cat} / {h}: hodnota {v} mimo 1–100")
            if h == cat:
                sys.exit(f"{cat}: kategorie nemůže být prerekvizitou sama sebe")
            req[h] = v
        table[cat] = req
    missing = [c for c in TASK_CATEGORIES if c not in table]

    lines = [
        '"""Maska kategorií: minimální zvládnutí prerekvizit v procentech.',
        "",
        "VYGENEROVÁNO skriptem scripts/import_maska.py z tabulky",
        f"{os.path.relpath(src, ROOT)}. Needitovat ručně, upravit tabulku a skript spustit znovu.",
        "",
        "MASK_TABLE[kategorie][prerekvizita] = minimální P prerekvizity v % pro otevření kategorie.",
        "Kategorie bez řádku v tabulce nebo s prázdným řádkem jsou otevřené vždy.",
        '"""',
        "",
        "MASK_TABLE = {",
    ]
    for cat in TASK_CATEGORIES:
        if cat not in table:
            continue
        req = table[cat]
        if not req:
            lines.append(f"    {cat!r}: {{}},")
            continue
        lines.append(f"    {cat!r}: {{")
        for h in TASK_CATEGORIES:
            if h in req:
                lines.append(f"        {h!r}: {req[h]},")
        lines.append("    },")
    lines += ["}", "", f"NOT_IN_TABLE = {missing!r}", f"SKIPPED_ROWS = {skipped!r}", ""]
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Zapsáno {out}: {len(table)} kategorií, {sum(len(v) for v in table.values())} požadavků.")
    print(f"Bez řádku v tabulce (otevřené vždy): {missing}")
    print(f"Přeskočené řádky (nejsou mezi kategoriemi): {skipped}")


if __name__ == "__main__":
    main()
