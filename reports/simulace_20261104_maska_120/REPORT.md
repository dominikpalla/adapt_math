# Simulace adaptivního enginu AdaptMath (04. 11. 2026)

Banka úloh: math_tasks_full_20260828_174135.json, použitelných úloh 728 (s kategorií). Scénář: student po SŠ (startovní profil „Absolvent SŠ“), cíl skupina Limita, 120 odpovědí, 6 typů studentů × 10 opakování = 60 epizod na variantu.

Simulovaný student má skrytou skutečnou znalost všech 79 vah, odpovídá podle IRT se slip a guess a procvičováním se skutečně učí. Engine vidí jen správnost, jistotu a nápovědu. Měříme, jak přesně odhad P sleduje skutečnost, zda úlohy míří do zóny nejbližšího vývoje (skutečná šance na úspěch 50 až 85 %) a kolik se student naučí.

Výchozí nastavení: multiplikativní pravidlo, váhy podle schůzky, maska kategorií s prahy z tabulky J. Medkové (4. 11. 2026, převážně 75 a 50 %), zvládnutí od 0,9, Topic Boosting po 3 chybách za sebou, Δ = 0,2. Každý experiment mění jeden faktor.

Simulovaný student se bez zvládnutých prerekvizit učí pomaleji a častěji chybuje. U experimentu s poměrem vah odpovídá student podle skutečného vektoru, který engine nezná, ve dvou hypotézách (kategorie dominuje 80:10:10, vyvážená 50:25:25). Ostatní experimenty berou skutečný vektor shodný s enginem.

## Pravidlo aktualizace

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| multiplikativní | 0.086 | 76% | 41% | 49% | 0.473 | 5.13 | 54.6 | 17.0 | 10.3 |
| aditivní (původní) | 0.092 | 74% | 39% | 49% | 0.461 | 4.97 | 50.4 | 16.7 | 8.1 |

## Maska kategorií

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bez masky | 0.093 | 83% | 21% | 39% | 0.421 | 3.07 | 1.0 | 27.8 | 44.7 |
| tabulka ×0,8 | 0.091 | 83% | 38% | 48% | 0.485 | 5.02 | 43.0 | 18.2 | 14.1 |
| tabulka (výchozí) | 0.086 | 76% | 41% | 49% | 0.473 | 5.13 | 54.6 | 17.0 | 10.3 |
| tabulka ×1,2 | 0.082 | 83% | 45% | 52% | 0.418 | 4.97 | 70.4 | 12.5 | 12.5 |
| jednotně 0,6 | 0.091 | 82% | 40% | 49% | 0.474 | 5.20 | 53.2 | 16.4 | 9.8 |

## Topic Boosting

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| zapnutý (3 chyby) | 0.086 | 76% | 41% | 49% | 0.473 | 5.13 | 54.6 | 17.0 | 10.3 |
| vypnutý | 0.088 | 85% | 38% | 49% | 0.523 | 5.10 | 49.5 | 0.0 | 15.2 |

## Posun Δ (zóna nejbližšího vývoje)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Δ = 0 | 0.089 | 77% | 45% | 51% | 0.472 | 5.08 | 52.8 | 16.1 | 10.3 |
| Δ = 0,2 (výchozí) | 0.086 | 76% | 41% | 49% | 0.473 | 5.13 | 54.6 | 17.0 | 10.3 |
| Δ = 0,5 | 0.086 | 75% | 36% | 47% | 0.454 | 4.99 | 57.5 | 18.8 | 10.7 |

## Poměr vah, skutečnost kategorie dominuje (80:10:10)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| schůzka (VŠ 70:20:10, SŠ 50:30:20) | 0.079 | 73% | 41% | 50% | 0.514 | 5.60 | 52.6 | 15.5 | 9.8 |
| 70:20:10 všude | 0.081 | 72% | 40% | 50% | 0.513 | 5.60 | 52.9 | 16.1 | 9.9 |
| 50:30:20 všude | 0.099 | 62% | 46% | 55% | 0.432 | 5.25 | 67.4 | 12.9 | 12.8 |
| jen kategorie 100:0:0 | 0.108 | 73% | 37% | 48% | 0.545 | 5.76 | 41.1 | 18.6 | 9.9 |
| rovnoměrně 34:33:33 | 0.174 | 43% | 48% | 60% | 0.272 | 4.62 | 82.7 | 9.2 | 22.9 |

## Poměr vah, skutečnost vyvážená (50:25:25)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| schůzka (VŠ 70:20:10, SŠ 50:30:20) | 0.124 | 77% | 38% | 48% | 0.387 | 4.06 | 58.0 | 18.1 | 12.6 |
| 70:20:10 všude | 0.128 | 77% | 37% | 47% | 0.386 | 4.05 | 58.9 | 18.6 | 12.5 |
| 50:30:20 všude | 0.092 | 82% | 44% | 52% | 0.337 | 4.00 | 71.9 | 13.5 | 15.9 |
| jen kategorie 100:0:0 | 0.182 | 72% | 32% | 45% | 0.385 | 3.90 | 45.1 | 22.0 | 16.4 |
| rovnoměrně 34:33:33 | 0.115 | 63% | 52% | 56% | 0.224 | 3.75 | 88.7 | 9.8 | 21.9 |

## Výchozí nastavení podle typu studenta

| Typ studenta | Chyba odhadu (mult.) | Chyba odhadu (adit.) | Úlohy v zóně | Úspěšnost | Skutečná znalost cíle | Topic Boosting |
|---|---:|---:|---:|---:|---:|---:|
| Silný student | 0.062 | 0.057 | 51% | 65% | 0.827 | 6.5 |
| Průměrný student | 0.056 | 0.072 | 50% | 52% | 0.547 | 13.4 |
| Slabší student | 0.115 | 0.109 | 24% | 40% | 0.176 | 24.6 |
| Tipující (náhodná jistota) | 0.125 | 0.142 | 38% | 46% | 0.298 | 18.4 |
| Přehnaně sebejistý | 0.086 | 0.089 | 43% | 50% | 0.592 | 15.6 |
| Miskoncepce ve zlomcích | 0.073 | 0.085 | 39% | 44% | 0.397 | 23.3 |

## Grafy

![Chyba odhadu](1_chyba_odhadu_pravidla.png)

![Trajektorie](2_trajektorie_prumerny.png)

![Váhy: chyba](3_vahy_chyba.png)

![Váhy: znalost](4_vahy_znalost.png)

![Maska: zóna](5_maska_zpd.png)

![Maska: znalost](6_maska_znalost.png)

Všechny epizody: `epizody.csv`. Doba běhu 18 s.
