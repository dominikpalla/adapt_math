# Průchod dema agenty (04. 11. 2026 23:11)

Server `https://moodlefim.uhk.cz/adaptmath`, cíl `group:limita`, start `absolvent_ss`, 40 odpovědí na agenta.

**Výsledek: vše v pořádku.**

| Agent | Odpovědí | Úspěšnost | Zvládnuto kategorií | Odemčeno | Chyba odhadu | Důvody výběru | Problémy |
|---|---:|---:|---:|---:|---:|---|---:|
| Silný student | 40 | 65% | 0 | 15 | 0.136 | boost 4, prerequisite 30, target 6 | 0 |
| Průměrný student | 40 | 45% | 0 | 13 | 0.078 | boost 6, prerequisite 34 | 0 |
| Slabší student | 40 | 40% | 0 | 13 | 0.158 | boost 12, prerequisite 28 | 0 |
| Tipující (náhodná jistota) | 40 | 45% | 0 | 13 | 0.173 | boost 3, prerequisite 37 | 0 |
| Přehnaně sebejistý | 40 | 48% | 0 | 13 | 0.066 | boost 5, prerequisite 35 | 0 |
| Miskoncepce ve zlomcích | 40 | 57% | 0 | 13 | 0.071 | boost 5, prerequisite 35 | 0 |

## Chybové stavy a ovládání

| Kontrola | Výsledek | HTTP |
|---|---|---:|
| založení studenta s cílem Derivace | v pořádku | 200 |
| odpověď na jinou než aktuální úlohu → 409 | v pořádku | 409 |
| nečíselná jistota → 400 | v pořádku | 400 |
| neplatné ID studenta → 400 | v pořádku | 400 |
| změna cíle na zamčenou kategorii vede přes prerekvizity | v pořádku | 200 |
| neznámý cíl → celé kurikulum | v pořádku | 200 |
| autopilot 5 kroků | v pořádku | 200 |
| mazání cizího (ne agent-*) studenta odmítnuto → 403 | v pořádku | 403 |

## Silný student (`agent-silny-1793830237`)

Postup mezicílů: Limita - VOAL (dosazení)

```
1. e04_01 (Funkce - Definiční obor, b=-2, důvod prerequisite) ✗ jistota 0.8: P 0.10 → 0.12
2. cv01_24 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.12 → 0.15
3. cv01_20 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.15 → 0.18
4. cv03_31 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.5: P 0.10 → 0.13
5. cv03_39 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.6: P 0.13 → 0.25
6. cv03_37 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.25 → 0.27
7. cv03_38 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.27 → 0.42
8. cv03_33 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.42 → 0.58
9. cv03_35 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.58 → 0.69
10. cv01_07 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.18 → 0.32
11. cv01_08 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.32 → 0.48
12. cv01_10 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.48 → 0.63
13. e04_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.8: P 0.63 → 0.61
14. e04_04 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.61 → 0.71
15. cv01_25 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.71 → 0.79
16. e04_13 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.10 → 0.13
17. e04_10 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.13 → 0.24
18. e04_08 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.24 → 0.39
19. e04_12 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.39 → 0.54
20. e04_25 (Funkce - Skládání/rozkládání, b=-2, důvod prerequisite) ✓ jistota 0.8: P 0.10 → 0.17
21. e04_28 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.17 → 0.19
22. cv02_14 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.19 → 0.21
23. e04_29 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.6: P 0.21 → 0.23
24. cv01_18 (Funkce - Definiční obor, b=+2, důvod boost) ✗ jistota 0.5: P 0.79 → 0.79
25. umat_06_06 (SŠ - Elementární funkce, b=+0, důvod boost) ✓ jistota 0.8: P 0.75 → 0.80
26. e04_21 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.23 → 0.39
27. e04_23 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.39 → 0.55
28. cv03_07 (Funkce - Sudá/lichá, b=-2, důvod prerequisite) ✓ jistota 0.9: P 0.10 → 0.17
29. cv03_14 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.17 → 0.19
30. cv03_15 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.19 → 0.21
31. cv03_10 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.21 → 0.38
32. cv03_09 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.38 → 0.38
33. cv03_08 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.38 → 0.54
34. cv03_41 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.69 → 0.77
35. cv05_18 (Limita - VOAL (dosazení), b=+0, důvod target) ✓ jistota 0.4: P 0.10 → 0.19
36. cv05_17 (Limita - VOAL (dosazení), b=+0, důvod target) ✓ jistota 0.5: P 0.19 → 0.31
37. cv05_10 (Limita - VOAL (dosazení), b=+0, důvod target) ✓ jistota 0.7: P 0.31 → 0.45
38. cv04_15 (Limita - VOAL (dosazení), b=+0, důvod target) ✓ jistota 1.0: P 0.45 → 0.60
39. cv05_31 (Limita - VOAL (dosazení), b=+0, důvod target) ✓ jistota 1.0: P 0.60 → 0.71
40. cv04_07 (Limita - VOAL (dosazení), b=+0, důvod target) ✓ jistota 1.0: P 0.71 → 0.78
```

## Průměrný student (`agent-prumerny-1793830243`)

Postup mezicílů: Limita - VOAL (dosazení)

```
1. e04_02 (Funkce - Definiční obor, b=-2, důvod prerequisite) ✓ jistota 0.5: P 0.10 → 0.16
2. cv01_21 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.1 nápověda: P 0.16 → 0.19
3. e04_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.19 → 0.30
4. e04_04 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.1: P 0.30 → 0.31
5. cv01_15 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.0: P 0.31 → 0.32
6. cv01_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.32 → 0.33
7. cv03_42 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.1 nápověda: P 0.10 → 0.13
8. cv03_31 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.0: P 0.13 → 0.16
9. cv03_30 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.7: P 0.16 → 0.30
10. e04_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.33 → 0.33
11. cv01_14 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.33 → 0.34
12. cv01_25 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.34 → 0.47
13. cv01_07 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.47 → 0.46
14. cv01_08 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.46 → 0.45
15. cv01_28 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.45 → 0.44
16. cv03_29 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.7: P 0.30 → 0.45
17. cv01_20 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.44 → 0.59
18. cv03_37 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.45 → 0.44
19. cv03_38 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.6: P 0.44 → 0.43
20. cv03_39 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.43 → 0.43
21. cv03_34 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.6: P 0.43 → 0.42
22. cv03_33 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 1.0 nápověda: P 0.42 → 0.51
23. cv03_40 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.51 → 0.50
24. cv03_41 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.50 → 0.63
25. cv01_22 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8 nápověda: P 0.59 → 0.65
26. cv01_24 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.5 nápověda: P 0.65 → 0.70
27. cv03_32 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.63 → 0.71
28. cv01_19 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.70 → 0.78
29. e04_08 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.6 nápověda: P 0.10 → 0.17
30. e04_10 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.6: P 0.17 → 0.29
31. e04_09 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.29 → 0.30
32. e04_07 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.6: P 0.30 → 0.44
33. cv02_28 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.44 → 0.43
34. e04_11 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.6: P 0.43 → 0.43
35. cv02_26 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.43 → 0.54
36. cv03_07 (Funkce - Sudá/lichá, b=-2, důvod prerequisite) ✓ jistota 0.5: P 0.10 → 0.16
37. cv03_13 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.2: P 0.16 → 0.25
38. cv03_08 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.6 nápověda: P 0.25 → 0.27
39. cv03_15 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.27 → 0.28
40. cv03_11 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.3 nápověda: P 0.28 → 0.29
```

## Slabší student (`agent-slaby-1793830249`)

Postup mezicílů: Limita - VOAL (dosazení)

```
1. e04_02 (Funkce - Definiční obor, b=-2, důvod prerequisite) ✓ jistota 0.7 nápověda: P 0.10 → 0.15
2. e04_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.15 → 0.26
3. e04_04 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2 nápověda: P 0.26 → 0.27
4. cv01_14 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.0 nápověda: P 0.27 → 0.29
5. cv01_21 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.29 → 0.41
6. cv01_10 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.41 → 0.40
7. cv01_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.40 → 0.40
8. cv01_25 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.40 → 0.40
9. cv03_38 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.3: P 0.10 → 0.13
10. cv03_30 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.3 nápověda: P 0.13 → 0.16
11. cv03_31 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.5: P 0.16 → 0.19
12. cv03_33 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.4: P 0.19 → 0.21
13. cv03_32 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.0: P 0.21 → 0.23
14. cv03_40 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.1: P 0.23 → 0.25
15. cv03_41 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.2: P 0.25 → 0.26
16. cv03_35 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.4 nápověda: P 0.26 → 0.28
17. cv03_37 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.4: P 0.28 → 0.40
18. cv03_42 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.40 → 0.52
19. cv01_07 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3 nápověda: P 0.40 → 0.40
20. cv01_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.40 → 0.39
21. e04_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.39 → 0.39
22. umat_06_06 (SŠ - Elementární funkce, b=+0, důvod boost) ✗ jistota 0.1 nápověda: P 0.75 → 0.73
23. ss07_02 (SŠ - Elementární funkce, b=+0, důvod boost) ✓ jistota 0.5: P 0.73 → 0.78
24. cv01_08 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.39 → 0.54
25. cv03_29 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.52 → 0.63
26. cv01_24 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.54 → 0.53
27. cv01_16 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.53 → 0.51
28. cv01_20 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.51 → 0.50
29. e03_02 (SŠ - Rovnice, b=+0, důvod boost) ✓ jistota 0.8: P 0.75 → 0.80
30. cv01_12 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.4 nápověda: P 0.50 → 0.56
31. cv01_19 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.56 → 0.54
32. cv01_28 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7 nápověda: P 0.54 → 0.61
33. cv01_22 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.61 → 0.70
34. cv03_34 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.9 nápověda: P 0.63 → 0.68
35. cv03_36 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.3 nápověda: P 0.68 → 0.66
36. cv03_39 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.7 nápověda: P 0.66 → 0.71
37. cv01_17 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.70 → 0.68
38. cv01_15 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.68 → 0.75
39. e04_20 (Funkce - Skládání/rozkládání, b=-2, důvod prerequisite) ✓ jistota 0.3: P 0.10 → 0.16
40. e04_28 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.0: P 0.16 → 0.18
```

## Tipující (náhodná jistota) (`agent-tipujici-1793830255`)

Postup mezicílů: Limita - VOAL (dosazení)

```
1. e04_03 (Funkce - Definiční obor, b=-2, důvod prerequisite) ✗ jistota 0.7: P 0.10 → 0.12
2. cv01_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.12 → 0.15
3. cv01_08 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.15 → 0.27
4. cv01_20 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.9: P 0.27 → 0.28
5. cv01_28 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.28 → 0.29
6. cv01_07 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.0: P 0.29 → 0.30
7. cv03_38 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.9: P 0.10 → 0.23
8. cv01_22 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.30 → 0.46
9. cv01_21 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.1: P 0.46 → 0.45
10. e04_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.45 → 0.45
11. cv01_10 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.9: P 0.45 → 0.44
12. cv03_40 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.5: P 0.23 → 0.24
13. cv03_42 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.9: P 0.24 → 0.41
14. e04_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.9: P 0.44 → 0.43
15. e04_04 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.2: P 0.43 → 0.53
16. cv03_31 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.3: P 0.41 → 0.51
17. cv01_16 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.53 → 0.64
18. cv03_29 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.51 → 0.64
19. cv01_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.64 → 0.72
20. cv03_33 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.64 → 0.74
21. cv01_15 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.8: P 0.72 → 0.69
22. cv01_25 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.69 → 0.67
23. cv01_24 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.0: P 0.67 → 0.72
24. cv01_19 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.2: P 0.72 → 0.69
25. cv01_12 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.9: P 0.69 → 0.67
26. cv01_17 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.67 → 0.74
27. cv01_14 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.74 → 0.79
28. e04_13 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.0: P 0.10 → 0.13
29. e04_08 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.3: P 0.13 → 0.23
30. e04_10 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.23 → 0.24
31. cv02_27 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.24 → 0.26
32. e04_12 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.1: P 0.26 → 0.35
33. e04_38 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 1.0: P 0.35 → 0.36
34. cv02_22 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.36 → 0.53
35. e04_25 (Funkce - Skládání/rozkládání, b=-2, důvod prerequisite) ✓ jistota 0.2: P 0.10 → 0.15
36. e04_28 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.15 → 0.18
37. cv02_14 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.18 → 0.34
38. e04_23 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.8: P 0.34 → 0.34
39. e04_29 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.9: P 0.34 → 0.34
40. cv02_17 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.1: P 0.34 → 0.35
```

## Přehnaně sebejistý (`agent-sebejisty-1793830260`)

Postup mezicílů: Limita - VOAL (dosazení)

```
1. e04_03 (Funkce - Definiční obor, b=-2, důvod prerequisite) ✗ jistota 0.9: P 0.10 → 0.12
2. cv01_17 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.6: P 0.12 → 0.24
3. cv01_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.24 → 0.25
4. cv01_14 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.7: P 0.25 → 0.40
5. cv01_12 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.6: P 0.40 → 0.40
6. cv01_20 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.40 → 0.57
7. cv01_21 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.8: P 0.57 → 0.55
8. e04_05 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 1.0: P 0.55 → 0.53
9. cv01_16 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.53 → 0.66
10. e04_04 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.66 → 0.75
11. e04_25 (Funkce - Skládání/rozkládání, b=-2, důvod prerequisite) ✓ jistota 1.0: P 0.10 → 0.17
12. cv02_14 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.17 → 0.33
13. e04_21 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.33 → 0.33
14. e04_22 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.33 → 0.34
15. e04_29 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.34 → 0.34
16. cv03_40 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.5: P 0.10 → 0.13
17. cv01_10 (Funkce - Definiční obor, b=+0, důvod boost) ✓ jistota 1.0: P 0.75 → 0.82
18. cv02_20 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.34 → 0.51
19. cv03_38 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.13 → 0.27
20. cv03_37 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.27 → 0.44
21. cv03_35 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.8 nápověda: P 0.44 → 0.44
22. cv03_30 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.44 → 0.59
23. cv03_32 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.59 → 0.57
24. cv03_29 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.57 → 0.69
25. cv03_31 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.69 → 0.77
26. e04_13 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.6: P 0.10 → 0.13
27. e04_08 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.13 → 0.16
28. e04_10 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.16 → 0.19
29. cv01_18 (Funkce - Definiční obor, b=+2, důvod boost) ✗ jistota 0.4: P 0.82 → 0.81
30. ss07_06 (SŠ - Elementární funkce, b=+0, důvod boost) ✓ jistota 1.0: P 0.75 → 0.80
31. cv02_27 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.19 → 0.21
32. e04_15 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 1.0 nápověda: P 0.21 → 0.30
33. cv02_21 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.30 → 0.47
34. cv02_28 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.47 → 0.62
35. cv03_09 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.10 → 0.13
36. cv03_10 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.9: P 0.13 → 0.27
37. cv03_15 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.27 → 0.28
38. cv03_13 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.28 → 0.29
39. cv03_08 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.9: P 0.29 → 0.30
40. cv01_23 (Funkce - Definiční obor, b=+2, důvod boost) ✗ jistota 0.4: P 0.81 → 0.81
```

## Miskoncepce ve zlomcích (`agent-miskoncepce-1793830266`)

Postup mezicílů: Limita - VOAL (dosazení)

```
1. e04_02 (Funkce - Definiční obor, b=-2, důvod prerequisite) ✓ jistota 0.9: P 0.10 → 0.17
2. e04_06 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.17 → 0.19
3. cv01_21 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.19 → 0.31
4. cv01_10 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.5 nápověda: P 0.31 → 0.39
5. e04_04 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.6: P 0.39 → 0.52
6. cv01_08 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.0: P 0.52 → 0.51
7. cv01_07 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.1 nápověda: P 0.51 → 0.49
8. cv01_19 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.49 → 0.48
9. cv03_33 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 0.4: P 0.10 → 0.19
10. cv01_22 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.48 → 0.62
11. cv01_24 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.6 nápověda: P 0.62 → 0.67
12. cv03_36 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.5: P 0.19 → 0.32
13. cv03_31 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.1: P 0.32 → 0.32
14. cv03_35 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.32 → 0.33
15. cv03_32 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.33 → 0.33
16. cv03_29 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.3: P 0.33 → 0.34
17. cv03_30 (Funkce - Aritmetika, b=+0, důvod boost) ✗ jistota 0.3: P 0.34 → 0.34
18. cv03_34 (Funkce - Aritmetika, b=+0, důvod boost) ✓ jistota 1.0: P 0.34 → 0.51
19. cv03_39 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 0.6: P 0.51 → 0.62
20. cv03_42 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.62 → 0.60
21. cv03_37 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✗ jistota 0.5: P 0.60 → 0.58
22. cv03_41 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.58 → 0.70
23. cv01_20 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✗ jistota 0.7: P 0.67 → 0.64
24. cv01_12 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.64 → 0.73
25. cv03_40 (Funkce - Aritmetika, b=+0, důvod prerequisite) ✓ jistota 1.0: P 0.70 → 0.78
26. cv01_28 (Funkce - Definiční obor, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.73 → 0.80
27. e04_08 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.2 nápověda: P 0.10 → 0.16
28. e04_10 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.16 → 0.26
29. e04_13 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.26 → 0.38
30. e04_09 (Funkce - Inverzní funkce, b=+0, důvod prerequisite) ✓ jistota 0.6: P 0.38 → 0.51
31. cv03_09 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✗ jistota 0.4: P 0.10 → 0.13
32. cv03_10 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.3: P 0.13 → 0.23
33. cv03_15 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.8: P 0.23 → 0.38
34. cv03_13 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.3: P 0.38 → 0.48
35. cv03_26 (Funkce - Sudá/lichá, b=+0, důvod prerequisite) ✓ jistota 0.4: P 0.48 → 0.61
36. e04_29 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✓ jistota 0.3: P 0.10 → 0.18
37. e04_26 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.0: P 0.18 → 0.21
38. cv02_15 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.1: P 0.21 → 0.23
39. e04_30 (Funkce - Skládání/rozkládání, b=+0, důvod prerequisite) ✗ jistota 0.3: P 0.23 → 0.24
40. cv01_09 (Funkce - Definiční obor, b=+2, důvod boost) ✗ jistota 0.3: P 0.80 → 0.79
```
