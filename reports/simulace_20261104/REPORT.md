# Simulace adaptivního enginu AdaptMath (04. 11. 2026)

Banka úloh: math_tasks_full_20260828_174135.json, použitelných úloh 728 (s kategorií). Scénář: student po SŠ (startovní profil „Absolvent SŠ“), cíl skupina Limita, 60 odpovědí, 6 typů studentů × 10 opakování = 60 epizod na variantu.

Simulovaný student má skrytou skutečnou znalost všech 79 vah, odpovídá podle IRT se slip a guess a procvičováním se skutečně učí. Engine vidí jen správnost, jistotu a nápovědu. Měříme, jak přesně odhad P sleduje skutečnost, zda úlohy míří do zóny nejbližšího vývoje (skutečná šance na úspěch 50 až 85 %) a kolik se student naučí.

Výchozí nastavení: multiplikativní pravidlo, váhy podle schůzky, práh masky 0,6, zvládnutí od 0,9, Topic Boosting po 3 chybách za sebou, Δ = 0,2. Každý experiment mění jeden faktor.

Simulovaný student se bez zvládnutých prerekvizit učí pomaleji a častěji chybuje. U experimentu s poměrem vah odpovídá student podle skutečného vektoru, který engine nezná, ve dvou hypotézách (kategorie dominuje 80:10:10, vyvážená 50:25:25). Ostatní experimenty berou skutečný vektor shodný s enginem.

## Pravidlo aktualizace

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| multiplikativní | 0.088 | 79% | 45% | 52% | 0.401 | 12.3 | 5.0 | 10.3 |
| aditivní (původní) | 0.095 | 81% | 41% | 50% | 0.389 | 10.9 | 5.7 | 8.5 |

## Práh masky

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bez masky | 0.094 | 78% | 28% | 42% | 0.347 | 1.0 | 10.2 | 22.5 |
| 0,5 | 0.087 | 81% | 43% | 51% | 0.396 | 10.6 | 5.5 | 12.1 |
| 0,6 (výchozí) | 0.088 | 79% | 45% | 52% | 0.401 | 12.3 | 5.0 | 10.3 |
| 0,7 | 0.083 | 72% | 46% | 52% | 0.396 | 14.5 | 5.1 | 8.9 |

## Topic Boosting

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| zapnutý (3 chyby) | 0.088 | 79% | 45% | 52% | 0.401 | 12.3 | 5.0 | 10.3 |
| vypnutý | 0.091 | 76% | 39% | 49% | 0.419 | 10.9 | 0.0 | 10.8 |

## Posun Δ (zóna nejbližšího vývoje)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Δ = 0 | 0.084 | 78% | 49% | 54% | 0.407 | 12.1 | 4.7 | 10.0 |
| Δ = 0,2 (výchozí) | 0.088 | 79% | 45% | 52% | 0.401 | 12.3 | 5.0 | 10.3 |
| Δ = 0,5 | 0.084 | 75% | 39% | 48% | 0.391 | 13.4 | 6.7 | 10.0 |

## Poměr vah, skutečnost kategorie dominuje (80:10:10)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| schůzka (VŠ 70:20:10, SŠ 50:30:20) | 0.084 | 73% | 44% | 53% | 0.434 | 11.8 | 4.1 | 8.6 |
| 70:20:10 všude | 0.083 | 74% | 44% | 53% | 0.434 | 11.7 | 4.2 | 8.5 |
| 50:30:20 všude | 0.100 | 73% | 45% | 57% | 0.403 | 14.6 | 3.8 | 11.8 |
| jen kategorie 100:0:0 | 0.091 | 77% | 40% | 50% | 0.442 | 8.5 | 6.2 | 8.6 |
| rovnoměrně 34:33:33 | 0.156 | 51% | 47% | 63% | 0.336 | 19.3 | 3.6 | 17.8 |

## Poměr vah, skutečnost vyvážená (50:25:25)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| schůzka (VŠ 70:20:10, SŠ 50:30:20) | 0.113 | 77% | 39% | 50% | 0.342 | 13.0 | 6.1 | 12.2 |
| 70:20:10 všude | 0.112 | 76% | 39% | 49% | 0.340 | 13.0 | 6.7 | 12.0 |
| 50:30:20 všude | 0.088 | 77% | 45% | 52% | 0.328 | 17.3 | 5.7 | 12.5 |
| jen kategorie 100:0:0 | 0.137 | 74% | 32% | 46% | 0.329 | 9.0 | 9.2 | 14.8 |
| rovnoměrně 34:33:33 | 0.110 | 71% | 51% | 58% | 0.287 | 23.1 | 5.3 | 16.3 |

## Výchozí nastavení podle typu studenta

| Typ studenta | Chyba odhadu (mult.) | Chyba odhadu (adit.) | Úlohy v zóně | Úspěšnost | Skutečná znalost cíle | Topic Boosting |
|---|---:|---:|---:|---:|---:|---:|
| Silný student | 0.099 | 0.078 | 51% | 65% | 0.627 | 2.1 |
| Průměrný student | 0.060 | 0.067 | 51% | 54% | 0.456 | 3.3 |
| Slabší student | 0.114 | 0.126 | 31% | 45% | 0.201 | 9.2 |
| Tipující (náhodná jistota) | 0.096 | 0.106 | 48% | 48% | 0.277 | 8.1 |
| Přehnaně sebejistý | 0.075 | 0.080 | 46% | 52% | 0.457 | 3.1 |
| Miskoncepce ve zlomcích | 0.086 | 0.112 | 41% | 47% | 0.385 | 3.9 |

## Grafy

![Chyba odhadu](1_chyba_odhadu_pravidla.png)

![Trajektorie](2_trajektorie_prumerny.png)

![Váhy: chyba](3_vahy_chyba.png)

![Váhy: znalost](4_vahy_znalost.png)

![Maska](5_maska_zpd.png)

Všechny epizody: `epizody.csv`. Doba běhu 6 s.
