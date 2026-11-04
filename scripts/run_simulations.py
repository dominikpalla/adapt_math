"""Experimenty se simulovanými studenty (agenty) nad enginem.

    .venv/bin/python scripts/run_simulations.py [--tasks zaloha.json] [--seeds 8] [--steps 60]

Bez --tasks vezme nejnovější .backups/math_tasks_full_*.json. Výstup jde do
reports/simulace_<datum>/: REPORT.md, grafy PNG a CSV se všemi epizodami.
Scénář: student po SŠ (preset absolvent_ss) s cílem skupina Limita, 6 typů
studentů × seeds, 60 odpovědí. Poměry vah se hodnotí proti dvěma hypotézám
o skutečném vektoru, který engine nezná. Mění se vždy jeden faktor proti výchozímu
nastavení (multiplikativní pravidlo, váhy podle schůzky, maska kategorií
s prahy z tabulky J. Medkové, Topic Boosting po 3 chybách, Δ = 0,2).
"""

import argparse
import csv
import glob
import json
import os
import sys
import time
from dataclasses import replace
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from engine import core  # noqa: E402
from engine.simulate import PERSONAS, pool_with_ratio, run_episode, summarize, mean_curve  # noqa: E402

# Paleta (dataviz, světlý režim): kategorické sloty v pevném pořadí.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"

TARGET = "group:limita"
PRESET = "absolvent_ss"

RATIOS = {
    "schůzka (VŠ 70:20:10, SŠ 50:30:20)": None,
    "70:20:10 všude": (70, 20, 10),
    "50:30:20 všude": (50, 30, 20),
    "jen kategorie 100:0:0": (100, 0, 0),
    "rovnoměrně 34:33:33": (34, 33, 33),
}

METRICS = [
    ("mae_cat_end", "Chyba odhadu P (MAE kategorií)", "{:.3f}"),
    ("decision_acc", "Shoda rozhodnutí „zvládnuto“", "{:.0%}"),
    ("zpd_rate", "Úlohy v zóně 50–85 % úspěchu", "{:.0%}"),
    ("accuracy", "Úspěšnost studenta", "{:.0%}"),
    ("target_true_mean", "Skutečná znalost cílových kategorií", "{:.3f}"),
    ("gain_all", "Přírůstek skutečné znalosti (součet 49 kategorií)", "{:.2f}"),
    ("first_target_step", "První úloha z cíle (krok)", "{:.1f}"),
    ("boosts", "Zásahy Topic Boostingu", "{:.1f}"),
    ("repeats", "Opakované úlohy", "{:.1f}"),
]


def load_tasks(path):
    rows = json.load(open(path, encoding="utf-8"))
    keys = ("task_id", "category", "properties", "task_type", "skills", "knowledge_vector",
            "irt_difficulty", "irt_discrimination")
    return [NS(**{k: r.get(k) for k in keys}) for r in rows]


TRUTHS = {
    "kategorie dominuje (80:10:10)": (80, 10, 10),
    "vyvážená (50:25:25)": (50, 25, 25),
}


def run_config(pool, params, seeds, steps, truth=None):
    eps = []
    for persona in PERSONAS:
        for seed in range(seeds):
            eps.append(run_episode(pool, persona, seed, params, steps, TARGET, PRESET, truth=truth))
    return eps


def style(ax, title, ylabel=None):
    ax.set_facecolor(SURFACE)
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=10)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, color=INK2, fontsize=9)


def bar_chart(path, labels, values, title, fmt, ylabel=None):
    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    bars = ax.bar(range(len(values)), values, color=SERIES[0], width=0.6)
    for b, v in zip(bars, values):
        ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8.5, color=INK2, xytext=(0, 2), textcoords="offset points")
    ax.set_xticks(range(len(values)))
    ax.set_xticklabels(labels, fontsize=8.5, color=INK2)
    style(ax, title, ylabel)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks")
    ap.add_argument("--seeds", type=int, default=8)
    ap.add_argument("--steps", type=int, default=60)
    ap.add_argument("--out")
    args = ap.parse_args()

    src = args.tasks or max(glob.glob(os.path.join(ROOT, ".backups", "math_tasks_full_*.json")))
    tasks = load_tasks(src)
    out = args.out or os.path.join(ROOT, "reports", f"simulace_{time.strftime('%Y%m%d')}")
    os.makedirs(out, exist_ok=True)
    base = core.Params()
    pools = {name: pool_with_ratio(tasks, r) for name, r in RATIOS.items()}
    base_pool = pools["schůzka (VŠ 70:20:10, SŠ 50:30:20)"]
    t0 = time.time()

    experiments = {
        "Pravidlo aktualizace": {
            "multiplikativní": (base_pool, base),
            "aditivní (původní)": (base_pool, replace(base, rule="additive")),
        },
        "Maska kategorií": {
            "bez masky": (base_pool, replace(base, unlock_threshold=0.0)),
            "tabulka ×0,8": (base_pool, replace(base, unlock_scale=0.8)),
            "tabulka (výchozí)": (base_pool, base),
            "tabulka ×1,2": (base_pool, replace(base, unlock_scale=1.2)),
            "jednotně 0,6": (base_pool, replace(base, unlock_threshold=0.6)),
        },
        "Topic Boosting": {
            "zapnutý (3 chyby)": (base_pool, base),
            "vypnutý": (base_pool, replace(base, stuck_window=10 ** 6)),
        },
        "Posun Δ (zóna nejbližšího vývoje)": {
            "Δ = 0": (base_pool, replace(base, delta_zpd=0.0)),
            "Δ = 0,2 (výchozí)": (base_pool, base),
            "Δ = 0,5": (base_pool, replace(base, delta_zpd=0.5)),
        },
    }

    truth_pools = {h: {t.task_id: t for t in pool_with_ratio(tasks, r)} for h, r in TRUTHS.items()}
    for h, tp in truth_pools.items():
        experiments[f"Poměr vah, skutečnost {h}"] = {name: (pool, base, tp) for name, pool in pools.items()}

    cache, results = {}, {}
    rows = []
    for exp, variants in experiments.items():
        results[exp] = {}
        for name, spec in variants.items():
            pool, params, truth = spec if len(spec) == 3 else (*spec, None)
            key = (id(pool), json.dumps(params.to_dict(), sort_keys=True), id(truth))
            if key not in cache:
                cache[key] = run_config(pool, params, args.seeds, args.steps, truth)
            eps = cache[key]
            results[exp][name] = (summarize(eps), eps)
            for e in eps:
                rows.append({"experiment": exp, "varianta": name, "persona": e.persona, "seed": e.seed, **e.metrics})
        print(f"{exp}: hotovo ({time.time() - t0:.0f} s)")

    with open(os.path.join(out, "souhrn.json"), "w", encoding="utf-8") as f:
        json.dump({"tasks": os.path.basename(src), "pool": len(base_pool), "seeds": args.seeds, "steps": args.steps,
                   "results": {exp: {name: st for name, (st, _) in v.items()} for exp, v in results.items()}},
                  f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "epizody.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # Graf 1: chyba odhadu v čase, multiplikativní vs aditivní
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    for i, (name, (_, eps)) in enumerate(results["Pravidlo aktualizace"].items()):
        curve = mean_curve(eps)
        ax.plot(range(1, len(curve) + 1), curve, color=SERIES[i], linewidth=2, label=name)
        ax.annotate(name, (len(curve), curve[-1]), xytext=(4, 0), textcoords="offset points",
                    fontsize=8.5, color=INK2, va="center")
    ax.set_xlabel("počet odpovědí", color=INK2, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    style(ax, "Průměrná odchylka odhadu P od skutečné znalosti", "MAE")
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "1_chyba_odhadu_pravidla.png"), facecolor=SURFACE)
    plt.close(fig)

    # Graf 2: ukázková trajektorie průměrného studenta
    track = ["Funkce - Definiční obor", "Limita - VOAL (dosazení)", "Limita - LVL (krácení)"]
    ep = run_episode(base_pool, "prumerny", 1, base, args.steps, TARGET, PRESET, keep_trajectory=True, track=track)
    fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    steps = [t["step"] for t in ep.trajectory]
    for i, c in enumerate(track):
        ax.plot(steps, [t["est"][c] for t in ep.trajectory], color=SERIES[i], linewidth=2, label=f"{c}: odhad")
        ax.plot(steps, [t["true"][c] for t in ep.trajectory], color=SERIES[i], linewidth=1.2, linestyle="--",
                label=f"{c}: skutečnost")
    ax.axhline(0.75, color=MUTED, linewidth=0.8, linestyle=":")
    ax.annotate("práh masky 75 % (např. VOAL pro LVL)", (steps[-1], 0.75), xytext=(-2, 3), textcoords="offset points",
                ha="right", fontsize=8, color=MUTED)
    ax.set_xlabel("počet odpovědí", color=INK2, fontsize=9)
    ax.set_ylim(0, 1)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right", ncol=1)
    style(ax, "Průměrný student: odhad enginu a skutečná znalost", "P")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "2_trajektorie_prumerny.png"), facecolor=SURFACE)
    plt.close(fig)
    with open(os.path.join(out, "trajektorie_prumerny.json"), "w", encoding="utf-8") as f:
        json.dump(ep.trajectory, f, ensure_ascii=False, indent=1)

    # Grafy 3 až 5: poměr vah a práh masky
    short = ["schůzka", "70:20:10", "50:30:20", "100:0:0", "34:33:33"]
    for fname, metric, title, fmt, ylabel in (
        ("3_vahy_chyba.png", "mae_cat_end", "Poměr vah v enginu: chyba odhadu P kategorií (nižší je lepší)", "{:.3f}", "MAE"),
        ("4_vahy_znalost.png", "target_true_mean", "Poměr vah v enginu: skutečná znalost cíle po 60 odpovědích", "{:.2f}", "P"),
    ):
        fig, ax = plt.subplots(figsize=(7.4, 3.6), dpi=150)
        fig.patch.set_facecolor(SURFACE)
        width = 0.38
        for i, h in enumerate(TRUTHS):
            vals = [st[metric] for st, _ in results[f"Poměr vah, skutečnost {h}"].values()]
            xs = [x + (i - 0.5) * (width + 0.02) for x in range(len(vals))]
            bars = ax.bar(xs, vals, width=width, color=SERIES[i], label=f"skutečnost: {h}")
            for b, v in zip(bars, vals):
                ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, b.get_height()), ha="center",
                            va="bottom", fontsize=7.5, color=INK2, xytext=(0, 2), textcoords="offset points")
        ax.set_xticks(range(len(short)))
        ax.set_xticklabels(short, fontsize=8.5, color=INK2)
        ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, -0.12), ncol=2)
        style(ax, title, ylabel)
        fig.tight_layout()
        fig.savefig(os.path.join(out, fname), facecolor=SURFACE)
        plt.close(fig)
    mv = results["Maska kategorií"]
    bar_chart(os.path.join(out, "5_maska_zpd.png"), list(mv.keys()), [s["zpd_rate"] for s, _ in mv.values()],
              "Maska kategorií: podíl úloh v zóně 50–85 % úspěchu", "{:.0%}", "podíl")
    bar_chart(os.path.join(out, "6_maska_znalost.png"), list(mv.keys()), [s["target_true_mean"] for s, _ in mv.values()],
              f"Maska kategorií: skutečná znalost cíle po {args.steps} odpovědích", "{:.2f}", "P")

    # Rozpad podle typu studenta pro výchozí nastavení
    base_eps = results["Pravidlo aktualizace"]["multiplikativní"][1]
    add_eps = results["Pravidlo aktualizace"]["aditivní (původní)"][1]

    lines = [
        f"# Simulace adaptivního enginu AdaptMath ({time.strftime('%d. %m. %Y')})",
        "",
        f"Banka úloh: {os.path.basename(src)}, použitelných úloh {len(base_pool)} (s kategorií). "
        f"Scénář: student po SŠ (startovní profil „Absolvent SŠ“), cíl skupina Limita, {args.steps} odpovědí, "
        f"{len(PERSONAS)} typů studentů × {args.seeds} opakování = {len(PERSONAS) * args.seeds} epizod na variantu.",
        "",
        "Simulovaný student má skrytou skutečnou znalost všech 79 vah, odpovídá podle IRT se slip a guess "
        "a procvičováním se skutečně učí. Engine vidí jen správnost, jistotu a nápovědu. Měříme, jak přesně "
        "odhad P sleduje skutečnost, zda úlohy míří do zóny nejbližšího vývoje (skutečná šance na úspěch "
        "50 až 85 %) a kolik se student naučí.",
        "",
        "Výchozí nastavení: multiplikativní pravidlo, váhy podle schůzky, maska kategorií s prahy z tabulky "
        "J. Medkové (4. 11. 2026, převážně 75 a 50 %), zvládnutí od 0,9, "
        "Topic Boosting po 3 chybách za sebou, Δ = 0,2. Každý experiment mění jeden faktor.",
        "",
        "Simulovaný student se bez zvládnutých prerekvizit učí pomaleji a častěji chybuje. U experimentu "
        "s poměrem vah odpovídá student podle skutečného vektoru, který engine nezná, ve dvou hypotézách "
        "(kategorie dominuje 80:10:10, vyvážená 50:25:25). Ostatní experimenty berou skutečný vektor "
        "shodný s enginem.",
        "",
    ]
    for exp, variants in results.items():
        lines += [f"## {exp}", "", "| Varianta | " + " | ".join(m[1] for m in METRICS) + " |",
                  "|---|" + "---:|" * len(METRICS)]
        for name, (s, _) in variants.items():
            vals = [m[2].format(s[m[0]]) if s[m[0]] is not None else "–" for m in METRICS]
            lines.append(f"| {name} | " + " | ".join(vals) + " |")
        lines.append("")
    lines += ["## Výchozí nastavení podle typu studenta", "",
              "| Typ studenta | Chyba odhadu (mult.) | Chyba odhadu (adit.) | Úlohy v zóně | Úspěšnost | Skutečná znalost cíle | Topic Boosting |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for p, cfg in PERSONAS.items():
        sm = summarize([e for e in base_eps if e.persona == p])
        sa = summarize([e for e in add_eps if e.persona == p])
        lines.append(f"| {cfg['label']} | {sm['mae_cat_end']:.3f} | {sa['mae_cat_end']:.3f} | {sm['zpd_rate']:.0%} | "
                     f"{sm['accuracy']:.0%} | {sm['target_true_mean']:.3f} | {sm['boosts']:.1f} |")
    lines += ["", "## Grafy", "",
              "![Chyba odhadu](1_chyba_odhadu_pravidla.png)", "",
              "![Trajektorie](2_trajektorie_prumerny.png)", "",
              "![Váhy: chyba](3_vahy_chyba.png)", "",
              "![Váhy: znalost](4_vahy_znalost.png)", "",
              "![Maska: zóna](5_maska_zpd.png)", "",
              "![Maska: znalost](6_maska_znalost.png)", "",
              f"Všechny epizody: `epizody.csv`. Doba běhu {time.time() - t0:.0f} s."]
    with open(os.path.join(out, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Výstup: {out}")


if __name__ == "__main__":
    main()
