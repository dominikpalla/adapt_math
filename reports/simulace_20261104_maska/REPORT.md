# Simulace adaptivního enginu AdaptMath (04. 11. 2026)

Banka úloh: math_tasks_full_20260828_174135.json, použitelných úloh 728 (s kategorií). Scénář: student po SŠ (startovní profil „Absolvent SŠ“), cíl skupina Limita, 60 odpovědí, 6 typů studentů × 10 opakování = 60 epizod na variantu.

Simulovaný student má skrytou skutečnou znalost všech 79 vah, odpovídá podle IRT se slip a guess a procvičováním se skutečně učí. Engine vidí jen správnost, jistotu a nápovědu. Měříme, jak přesně odhad P sleduje skutečnost, zda úlohy míří do zóny nejbližšího vývoje (skutečná šance na úspěch 50 až 85 %) a kolik se student naučí.

Výchozí nastavení: multiplikativní pravidlo, váhy podle schůzky, maska kategorií s prahy z tabulky J. Medkové (4. 11. 2026, převážně 75 a 50 %), zvládnutí od 0,9, Topic Boosting po 3 chybách za sebou, Δ = 0,2. Každý experiment mění jeden faktor.

Simulovaný student se bez zvládnutých prerekvizit učí pomaleji a častěji chybuje. U experimentu s poměrem vah odpovídá student podle skutečného vektoru, který engine nezná, ve dvou hypotézách (kategorie dominuje 80:10:10, vyvážená 50:25:25). Ostatní experimenty berou skutečný vektor shodný s enginem.

## Pravidlo aktualizace

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| multiplikativní | 0.092 | 83% | 40% | 50% | 0.211 | 3.07 | 45.0 | 8.3 | 1.0 |
| aditivní (původní) | 0.099 | 82% | 42% | 50% | 0.231 | 3.06 | 42.1 | 7.7 | 1.3 |

## Maska kategorií

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bez masky | 0.089 | 87% | 18% | 36% | 0.253 | 1.48 | 1.0 | 14.8 | 26.1 |
| tabulka ×0,8 | 0.091 | 89% | 37% | 48% | 0.252 | 3.04 | 40.0 | 8.8 | 2.4 |
| tabulka (výchozí) | 0.092 | 83% | 40% | 50% | 0.211 | 3.07 | 45.0 | 8.3 | 1.0 |
| tabulka ×1,2 | 0.084 | 84% | 44% | 52% | 0.164 | 2.82 | 50.0 | 6.6 | 1.6 |
| jednotně 0,6 | 0.092 | 86% | 38% | 49% | 0.221 | 3.10 | 44.2 | 8.3 | 0.7 |

## Topic Boosting

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| zapnutý (3 chyby) | 0.092 | 83% | 40% | 50% | 0.211 | 3.07 | 45.0 | 8.3 | 1.0 |
| vypnutý | 0.097 | 91% | 39% | 49% | 0.236 | 3.17 | 43.6 | 0.0 | 1.6 |

## Posun Δ (zóna nejbližšího vývoje)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Δ = 0 | 0.091 | 85% | 45% | 52% | 0.217 | 3.07 | 43.9 | 7.7 | 0.9 |
| Δ = 0,2 (výchozí) | 0.092 | 83% | 40% | 50% | 0.211 | 3.07 | 45.0 | 8.3 | 1.0 |
| Δ = 0,5 | 0.089 | 79% | 33% | 45% | 0.201 | 2.98 | 46.1 | 9.7 | 0.9 |

## Poměr vah, skutečnost kategorie dominuje (80:10:10)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| schůzka (VŠ 70:20:10, SŠ 50:30:20) | 0.085 | 78% | 42% | 51% | 0.227 | 3.39 | 44.0 | 8.0 | 0.9 |
| 70:20:10 všude | 0.088 | 78% | 42% | 50% | 0.226 | 3.38 | 43.2 | 8.2 | 0.9 |
| 50:30:20 všude | 0.117 | 66% | 45% | 53% | 0.168 | 3.19 | 50.6 | 7.0 | 0.8 |
| jen kategorie 100:0:0 | 0.111 | 85% | 36% | 48% | 0.287 | 3.44 | 38.8 | 8.9 | 1.0 |
| rovnoměrně 34:33:33 | 0.198 | 58% | 46% | 55% | 0.129 | 2.94 | 58.0 | 6.0 | 1.3 |

## Poměr vah, skutečnost vyvážená (50:25:25)

| Varianta | Chyba odhadu P (MAE kategorií) | Shoda rozhodnutí „zvládnuto“ | Úlohy v zóně 50–85 % úspěchu | Úspěšnost studenta | Skutečná znalost cílových kategorií | Přírůstek skutečné znalosti (součet 49 kategorií) | První úloha z cíle (krok) | Zásahy Topic Boostingu | Opakované úlohy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| schůzka (VŠ 70:20:10, SŠ 50:30:20) | 0.120 | 89% | 37% | 48% | 0.184 | 2.41 | 46.3 | 9.2 | 0.7 |
| 70:20:10 všude | 0.122 | 89% | 37% | 48% | 0.183 | 2.39 | 45.9 | 9.3 | 0.6 |
| 50:30:20 všude | 0.092 | 88% | 43% | 51% | 0.151 | 2.36 | 50.0 | 7.1 | 1.2 |
| jen kategorie 100:0:0 | 0.182 | 87% | 30% | 44% | 0.208 | 2.28 | 39.1 | 11.1 | 1.7 |
| rovnoměrně 34:33:33 | 0.128 | 78% | 45% | 53% | 0.125 | 2.20 | 58.7 | 6.0 | 2.6 |

## Výchozí nastavení podle typu studenta

| Typ studenta | Chyba odhadu (mult.) | Chyba odhadu (adit.) | Úlohy v zóně | Úspěšnost | Skutečná znalost cíle | Topic Boosting |
|---|---:|---:|---:|---:|---:|---:|
| Silný student | 0.101 | 0.075 | 59% | 66% | 0.504 | 2.6 |
| Průměrný student | 0.059 | 0.077 | 49% | 51% | 0.198 | 7.0 |
| Slabší student | 0.109 | 0.112 | 17% | 38% | 0.046 | 13.5 |
| Tipující (náhodná jistota) | 0.119 | 0.146 | 31% | 45% | 0.122 | 9.2 |
| Přehnaně sebejistý | 0.087 | 0.110 | 43% | 52% | 0.236 | 7.2 |
| Miskoncepce ve zlomcích | 0.075 | 0.076 | 44% | 46% | 0.162 | 10.5 |

## Grafy

![Chyba odhadu](1_chyba_odhadu_pravidla.png)

![Trajektorie](2_trajektorie_prumerny.png)

![Váhy: chyba](3_vahy_chyba.png)

![Váhy: znalost](4_vahy_znalost.png)

![Maska: zóna](5_maska_zpd.png)

![Maska: znalost](6_maska_znalost.png)

Všechny epizody: `epizody.csv`. Doba běhu 10 s.
