# Test vyhodnocovania odpovedí v AdaptMath

Zdroj: 923 úloh z repozitára `tasks`, 5956 skúšok. Vyhodnocuje skutočná funkcia `evaluateResult` zo `static/learn_eval.js`, kód nebol zmenený.
Úlohy na školskom serveri sa môžu líšiť, napríklad úlohy `zsv_*` v repozitári nie sú.

| Problém | Počet úloh |
|---|---|
| Uzná sa nesprávna odpoveď | 96 (10 %) |
| Poškodená správna odpoveď | 69 (7 %) |
| Neuzná sa správna odpoveď | 267 (29 %) |
| **Aspoň jeden problém** | **372 (40 %)** |

Riadky sa nedajú sčítať, niektoré úlohy majú viac problémov.

## 1. Uznaná nesprávna odpoveď (96 úloh)

Najzávažnejšie. V odpovedi bolo zmenené číslo alebo znamienko a aplikácia ju aj tak uznala.
Väčšinou ide o zápis, ktorý Compute Engine nevie prečítať (⟨ ⟩, ⋃, zvyšky sadzby). Obe strany skončia rovnakou chybou a aplikácia ju považuje za zhodu.

**Pokazí sa aj ďalšia odpoveď.** Keď sa písmeno prvýkrát objaví pred zátvorkou, napríklad `a(b+c)` alebo `Tan(x)` (písmeno n), Compute Engine ho začne považovať za funkciu. V ďalších úlohách s tým písmenom sa potom uzná čokoľvek, kým sa stránka znova nenačíta. Testy sú v `jednotkove.test.mjs`.

| Úloha | Správna odpoveď | Uznaná nesprávna |
|---|---|---|
| `umat_06_08` | `-\tanx` | `2\cdot(-\tanx)` |
| `umat_06_08` | `-\tanx` | `-(-\tanx)` |
| `umat_06_09` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{17}{24}\pi+k\pi, \frac{25}{24}\pi +k \pi \right` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{27}{24}\pi+k\pi, \frac{25}{24}\pi +k \pi \right` |
| `umat_06_10` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{1}{2}\pi+6k\pi, \frac{3}{2}\pi+6k \pi \right \}` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{2}{2}\pi+6k\pi, \frac{3}{2}\pi+6k \pi \right \}` |
| `umat_06_11` | `\bigcup_{k \in {\mathbf Z}} \left \{ -\frac{1}{12}\pi+k\frac{1}{2}\pi, \frac{1}{3}\pi + k ` | `\bigcup_{k \in {\mathbf Z}} \left \{ -\frac{2}{12}\pi+k\frac{1}{2}\pi, \frac{1}{3}\pi + k ` |
| `umat_06_12` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{1}{4}\pi+k\frac{1}{2}\pi \right \}` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{2}{4}\pi+k\frac{1}{2}\pi \right \}` |
| `umat_06_13` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{11}{4}\pi+3k\pi \right \}` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{21}{4}\pi+3k\pi \right \}` |
| `umat_06_14` | `\bigcup_{k \in {\mathbf Z}} \left \{ k \pi, \frac{1}{4}\pi+2k\pi, \frac{3}{4}\pi +2k\pi \r` | `\bigcup_{k \in {\mathbf Z}} \left \{ k \pi, \frac{2}{4}\pi+2k\pi, \frac{3}{4}\pi +2k\pi \r` |
| `umat_06_15` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{1}{2}\pi+k \pi, \frac{3}{4}\pi+2k\pi, \frac{5}{` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{2}{2}\pi+k \pi, \frac{3}{4}\pi+2k\pi, \frac{5}{` |
| `umat_06_16` | `\bigcup_{k \in {\mathbf Z}} \left \{ k \pi, \frac{3}{4} \pi+ k \pi \right \}` | `\bigcup_{k \in {\mathbf Z}} \left \{ k \pi, \frac{4}{4} \pi+ k \pi \right \}` |
| `umat_06_17` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{1}{6}\pi+k\pi, \frac{2}{3}\pi + k\pi \right \}` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{2}{6}\pi+k\pi, \frac{2}{3}\pi + k\pi \right \}` |
| `umat_06_18` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{2}{3}\pi+k\pi, \frac{5}{6}\pi+k\pi \right \}` | `\bigcup_{k \in {\mathbf Z}} \left \{ \frac{3}{3}\pi+k\pi, \frac{5}{6}\pi+k\pi \right \}` |

Všetky: `umat_06_08`, `umat_06_09`, `umat_06_10`, `umat_06_11`, `umat_06_12`, `umat_06_13`, `umat_06_14`, `umat_06_15`, `umat_06_16`, `umat_06_17`, `umat_06_18`, `umat_06_19`, `umat_06_20`, `umat_06_21`, `umat_06_22`, `umat_06_23`, `umat_06_24`, `umat_06_25`, `umat_06_26`, `umat_06_27`, `umat_06_28`, `umat_06_29`, `umat_06_30`, `umat_06_31`, `umat_06_32`, `umat_06_41`, `umat_07_02`, `umat_07_04`, `umat_07_05`, `umat_07_10`, `umat_07_11`, `e01_07`, `e01_14`, `e01_16`, `e01_17`, `e01_18`, `e01_21`, `e01_23`, `e01_24`, `e01_25`, `e03_06`, `e03_10`, `e03_15`, `e03_16`, `e03_22`, `e03_25`, `e03_26`, `e03_28`, `e03_30`, `e03_34`, `e03_35`, `e04_02`, `e04_03`, `e04_04`, `e04_05`, `e04_06`, `e04_08`, `e04_10`, `e04_14`, `e04_15`, `e04_16`, `e04_18`, `e04_19`, `e04_20`, `e04_21`, `e04_23`, `e04_24`, `e04_25`, `e04_26`, `e04_27`, `e04_28`, `e04_29`, `e04_30`, `e04_31`, `e04_32`, `e04_33`, `e04_34`, `e04_35`, `e04_36`, `e04_37`, `e04_38`, `e04_39`, `e04_40`, `e04_41`, `e04_42`, `e04_43`, `e04_44`, `e10_02`, `e10_04`, `e10_05`, `e10_06`, `e10_07`, `e10_08`, `e11_11`, `e11_20`, `e11_28`

## 2. Poškodená správna odpoveď (69 úloh)

V správnej odpovedi zostali zvyšky sadzby, text alebo viac odpovedí naraz, prípadne je prázdna. Študent ju nemá ako napísať.

| Úloha | Uložená správna odpoveď |
|---|---|
| `umat_08_45` | `` |
| `umat_06_04` | `{$1-\cos x$}` |
| `umat_06_39` | `\bigcup_{k \in \Bbb Z} (\pi+2k\pi, 2\pi+2k\pi)` |
| `umat_06_40` | `\bigcup_{k \in \Bbb Z}(\frac{5}{6}\pi+2k\pi, \frac{13}{6}\pi+2k\pi)` |
| `umat_06_42` | `\bigcup_{k \in \Bbb Z} (\frac{5}{6}\pi+2k\pi, \frac{13}{6}\pi+2k\pi)` |
| `umat_07_02` | `k=7,$ $s_8=4066,3467` |
| `umat_07_04` | `a_{10}=-33$ nebo $a_{10}=42` |
| `umat_07_05` | `2, 6, 18, 54$ nebo $-4, 12, -36, 108` |
| `umat_07_10` | `2;\, 3,2;\, \dots;\, 8$ nebo $8;\, 6,8;\, \dots ;\,2` |
| `umat_07_11` | `2, 2\sqrt[5]{4}, \dots, 8$ nebo $8, 4\sqrt[5]{4}, \dots, 2` |
| `e01_08` | `\forall x\in \R:\quad x^2>0` |
| `e01_09` | `\forall x\in \R\ \exists y\in \N:\quad x+y>1000` |

Všetky: `umat_06_04`, `umat_06_39`, `umat_06_40`, `umat_06_42`, `umat_07_02`, `umat_07_04`, `umat_07_05`, `umat_07_10`, `umat_07_11`, `e01_08`, `e01_09`, `e01_10`, `e01_14`, `e01_16`, `e01_23`, `e01_24`, `e01_25`, `e03_06`, `e03_10`, `e03_15`, `e03_16`, `e03_21`, `e03_26`, `e03_30`, `e03_34`, `e03_35`, `e04_03`, `e04_06`, `e04_08`, `e04_10`, `e04_14`, `e04_15`, `e04_16`, `e04_18`, `e04_19`, `e04_20`, `e04_21`, `e04_22`, `e04_23`, `e04_24`, `e04_25`, `e04_26`, `e04_27`, `e04_28`, `e04_29`, `e04_30`, `e04_31`, `e04_32`, `e04_33`, `e04_34`, `e04_35`, `e04_36`, `e04_37`, `e04_38`, `e04_39`, `e04_40`, `e04_41`, `e04_42`, `e04_43`, `e04_44`, `e10_02`, `e10_04`, `e10_05`, `e10_06`, `e10_07`, `e11_11`, `e11_20`, `e11_28`, `umat_08_45`

## 3. Neuznaná správna odpoveď

| Zápis | Pole | Skúšané | Neuznané |
|---|---|---|---|
| funkcia s prvým veľkým písmenom (Cos) | mathlive | 118 | **118** |
| funkcia veľkými písmenami (COS) | mathlive | 118 | **118** |
| desatinné číslo s čiarkou | mathlive | 59 | **59** |
| nula navyše s čiarkou (0,50) | mathlive | 58 | **58** |
| inf namiesto ∞ | mathlive | 46 | **40** |
| Pi namiesto pi | mathlive | 57 | **33** |
| PI namiesto pi | mathlive | 57 | **33** |
| desatinné číslo vo výraze s čiarkou (0,5x) | mathlive | 28 | **28** |
| veľké C v integračnej konštante | mathlive | 25 | **25** |
| bodkočiarka v intervale | mathlive | 35 | **23** |
| U namiesto ∪ | mathlive | 27 | **22** |
| český zápis ⟨ ⟩ namiesto [ ] | mathlive | 15 | **15** |
| zápis < > namiesto [ ] | mathlive | 12 | **12** |
| zjednotenie v inom poradí | mathlive | 11 | **11** |
| tg a cotg namiesto tan a cot | mathlive | 4 | **4** |
| zlomok pod sebou namiesto lomky (9/2x) | mathlive | 4 | **4** |
| výber možnosti | multiple_choice | 134 | 0 |
| zátvorky bez \left a \right | mathlive | 46 | 0 |
| zlomok v tvare \frac12 (tak ho ukladá MathLive) | mathlive | 144 | 0 |
| desatinné číslo s bodkou | mathlive | 58 | 0 |
| nula navyše s bodkou (0.50) | mathlive | 58 | 0 |
| číslo s bodkou | decimal | 184 | 0 |
| násobenie s bodkou (2·x) | mathlive | 58 | 0 |
| sčítance v inom poradí | mathlive | 109 | 0 |
| odmocnina ako mocnina 1/2 | mathlive | 73 | 0 |
| desatinné číslo vo výraze s bodkou (0.5x) | mathlive | 28 | 0 |
| desatinné číslo s čiarkou | decimal | 51 | 0 |
| nula navyše s bodkou (0.50) | decimal | 51 | 0 |
| nula navyše s čiarkou (0,50) | decimal | 51 | 0 |
| prvky množiny v inom poradí | mathlive | 8 | 0 |

**český zápis ⟨ ⟩ namiesto [ ]**, napríklad `cv01_04`: správne `[1, 6]`, zadané `\langle 1, 6\rangle `

Úlohy: `cv01_04`, `cv01_05`, `cv01_14`, `cv01_15`, `cv01_17`, `cv01_18`, `cv02_10`, `cv02_28`, `cv02_29`, `ss04_05`, `ss05_09`, `ss05_10`, `ss05_11`, `ss05_12`

**zápis < > namiesto [ ]**, napríklad `cv01_04`: správne `[1, 6]`, zadané `<1, 6>`

Úlohy: `cv01_04`, `cv01_14`, `cv01_15`, `cv01_17`, `cv02_10`, `cv02_28`, `ss04_05`, `ss05_09`, `ss05_10`, `ss05_11`, `ss05_12`

**bodkočiarka v intervale**, napríklad `cv01_04`: správne `[1, 6]`, zadané `[1; 6]`

Úlohy: `cv01_04`, `cv01_05`, `cv01_07`, `cv01_08`, `cv01_11`, `cv01_12`, `cv01_14`, `cv01_15`, `cv01_16`, `cv01_17`, `cv01_18`, `cv01_20`, `cv02_10`, `cv02_26`, `cv02_28`, `cv02_29`, `ss03_04`, `ss04_05`, `ss05_09`, `ss05_10`, `ss05_11`, `ss05_12`

**inf namiesto ∞**, napríklad `cv01_05`: správne `(-\infty, 2] \cup [3, \infty)`, zadané `(-inf, 2] \cup [3, inf)`

Úlohy: `cv01_05`, `cv01_07`, `cv01_08`, `cv01_11`, `cv01_12`, `cv01_14`, `cv01_16`, `cv01_18`, `cv01_19`, `cv01_20`, `cv01_22`, `cv02_10`, `cv02_22`, `cv02_26`, `cv02_27`, `cv02_28`, `cv02_29`, `cv04_12`, `cv04_13`, `cv04_14`, `cv04_18`, `cv05_17`, `cv05_18`, `cv08_21`, `cv08_29`, `cv08_31`, `ss03_04`, `ss04_05`, `ss05_09`, `ss05_10`, `ss05_11`, `ss05_12`, `e01_19`, `e03_12`, `e03_13`, `e03_19`, `e03_24`, `e03_29`, `e03_31`

**U namiesto ∪**, napríklad `cv01_05`: správne `(-\infty, 2] \cup [3, \infty)`, zadané `(-\infty, 2] U [3, \infty)`

Úlohy: `cv01_05`, `cv01_07`, `cv01_08`, `cv01_11`, `cv01_12`, `cv01_16`, `cv01_18`, `cv01_20`, `cv02_26`, `cv02_29`, `ss03_04`, `umat_06_37`, `umat_06_38`, `e03_13`, `e03_19`, `e03_24`, `e03_27`, `e03_29`, `e03_31`, `e03_32`, `e03_33`, `e04_04`

**zjednotenie v inom poradí**, napríklad `cv01_05`: správne `(-\infty, 2] \cup [3, \infty)`, zadané `[3, \infty)\cup (-\infty, 2]`

Úlohy: `cv01_05`, `cv01_07`, `cv01_08`, `cv01_11`, `cv01_12`, `cv01_16`, `cv01_18`, `cv01_20`, `cv02_26`, `cv02_29`, `ss03_04`

**desatinné číslo s čiarkou**, napríklad `cv01_29`: správne `\frac{1}{4}`, zadané `0,25`

Úlohy: `cv01_29`, `cv01_30`, `cv01_34`, `cv04_05`, `cv04_08`, `cv04_16`, `cv05_15`, `cv05_20`, `cv05_23`, `cv05_27`, `cv05_31`, `cv05_40`, `cv06_16`, `cv06_19`, `cv08_15`, `cv08_24`, `cv08_33`, `ss01_01`, `ss01_21`, `ss02_01`, `ss02_03`, `ss04_04`, `umat_06_07`, `umat_07_16`, `umat_07_21`, `umat_07_22`, `umat_07_37`, `umat_07_38`, `umat_07_39`, `umat_08_05`, `umat_08_06`, `umat_08_09`, `umat_08_14`, `umat_08_15`, `umat_08_18`, `umat_08_21`, `umat_08_22`, `umat_08_26`, `umat_08_27`, `umat_08_28`, `umat_08_32`, `umat_08_34`, `umat_08_50`, `umat_08_53`, `umat_08_56`, `umat_08_60`, `umat_08_63`, `umat_08_66`, `umat_08_68`, `umat_08_70`, `umat_08_71`, `umat_08_72`, `umat_09_04`, `umat_09_05`

**nula navyše s čiarkou (0,50)**, napríklad `cv01_29`: správne `\frac{1}{4}`, zadané `0,250`

Úlohy: `cv01_29`, `cv01_30`, `cv01_34`, `cv04_05`, `cv04_08`, `cv04_16`, `cv05_15`, `cv05_20`, `cv05_23`, `cv05_27`, `cv05_31`, `cv05_40`, `cv06_16`, `cv06_19`, `cv08_15`, `cv08_24`, `cv08_33`, `ss01_21`, `ss02_01`, `ss02_03`, `ss04_04`, `umat_06_07`, `umat_07_16`, `umat_07_21`, `umat_07_22`, `umat_07_37`, `umat_07_38`, `umat_07_39`, `umat_08_05`, `umat_08_06`, `umat_08_09`, `umat_08_14`, `umat_08_15`, `umat_08_18`, `umat_08_21`, `umat_08_22`, `umat_08_26`, `umat_08_27`, `umat_08_28`, `umat_08_32`, `umat_08_34`, `umat_08_50`, `umat_08_53`, `umat_08_56`, `umat_08_60`, `umat_08_63`, `umat_08_66`, `umat_08_68`, `umat_08_70`, `umat_08_71`, `umat_08_72`, `umat_09_04`, `umat_09_05`

**funkcia s prvým veľkým písmenom (Cos)**, napríklad `cv02_12`: správne `\sin x`, zadané `S\in x`

Úlohy: `cv02_12`, `cv02_13`, `cv02_14`, `cv02_23`, `cv02_24`, `cv02_26`, `cv02_28`, `cv02_29`, `cv07_09`, `cv07_10`, `cv07_13`, `cv07_14`, `cv07_15`, `cv07_16`, `cv07_17`, `cv07_18`, `cv07_19`, `cv07_20`, `cv07_21`, `cv07_26`, `cv07_27`, `cv07_29`, `cv07_30`, `cv07_33`, `cv07_34`, `cv07_37`, `cv07_39`, `cv07_42`, `cv07_46`, `cv12_05`, `cv12_06`, `cv12_08`, `cv12_09`, `cv12_10`, `cv12_11`, `cv12_14`, `cv12_15`, `cv12_16`, `cv12_17`, `cv12_18`, `cv12_19`, `cv12_20`, `cv12_21`, `cv12_22`, `cv12_23`, `cv12_24`, `cv12_25`, `cv12_26`, `cv12_27`, `cv12_29`, `cv12_30`, `cv12_31`, `cv12_32`, `cv12_33`, `cv12_34`, `cv12_35`, `cv12_36`, `cv12_38`, `cv12_39`, `cv12_40`, `cv12_41`, `cv12_42`, `cv12_45`, `cv12_46`, `cv12_47`, `cv12_48`, `cv12_49`, `cv12_51`, `cv12_53`, `cv12_54`, `cv12_55`, `cv12_57`, `cv12_58`, `cv13_01`, `cv13_02`, `cv13_03`, `cv13_04`, `cv13_05`, `cv13_06`, `cv13_07`, `cv13_08`, `cv13_09`, `cv13_10`, `ss02_16`, `ss02_17`, `ss05_03`, `ss05_04`, `ss05_07`, `umat_06_01`, `umat_06_02`, `umat_06_03`, `umat_06_05`, `umat_09_07`, `umat_09_10`, `umat_09_11`, `umat_09_12`, `umat_09_15`, `umat_09_16`, `umat_09_18`, `umat_09_20`, `umat_09_23`, `umat_09_24`, `umat_09_25`, `umat_09_26`, `umat_09_27`, `umat_09_28`, `umat_09_29`, `umat_09_32`, `e11_02`, `e11_08`, `e11_09`, `e11_10`, `e11_15`, `e11_16`, `e11_22`, `e11_25`, `e11_26`, `e11_27`

**funkcia veľkými písmenami (COS)**, napríklad `cv02_12`: správne `\sin x`, zadané `SIN x`

Úlohy: `cv02_12`, `cv02_13`, `cv02_14`, `cv02_23`, `cv02_24`, `cv02_26`, `cv02_28`, `cv02_29`, `cv07_09`, `cv07_10`, `cv07_13`, `cv07_14`, `cv07_15`, `cv07_16`, `cv07_17`, `cv07_18`, `cv07_19`, `cv07_20`, `cv07_21`, `cv07_26`, `cv07_27`, `cv07_29`, `cv07_30`, `cv07_33`, `cv07_34`, `cv07_37`, `cv07_39`, `cv07_42`, `cv07_46`, `cv12_05`, `cv12_06`, `cv12_08`, `cv12_09`, `cv12_10`, `cv12_11`, `cv12_14`, `cv12_15`, `cv12_16`, `cv12_17`, `cv12_18`, `cv12_19`, `cv12_20`, `cv12_21`, `cv12_22`, `cv12_23`, `cv12_24`, `cv12_25`, `cv12_26`, `cv12_27`, `cv12_29`, `cv12_30`, `cv12_31`, `cv12_32`, `cv12_33`, `cv12_34`, `cv12_35`, `cv12_36`, `cv12_38`, `cv12_39`, `cv12_40`, `cv12_41`, `cv12_42`, `cv12_45`, `cv12_46`, `cv12_47`, `cv12_48`, `cv12_49`, `cv12_51`, `cv12_53`, `cv12_54`, `cv12_55`, `cv12_57`, `cv12_58`, `cv13_01`, `cv13_02`, `cv13_03`, `cv13_04`, `cv13_05`, `cv13_06`, `cv13_07`, `cv13_08`, `cv13_09`, `cv13_10`, `ss02_16`, `ss02_17`, `ss05_03`, `ss05_04`, `ss05_07`, `umat_06_01`, `umat_06_02`, `umat_06_03`, `umat_06_05`, `umat_09_07`, `umat_09_10`, `umat_09_11`, `umat_09_12`, `umat_09_15`, `umat_09_16`, `umat_09_18`, `umat_09_20`, `umat_09_23`, `umat_09_24`, `umat_09_25`, `umat_09_26`, `umat_09_27`, `umat_09_28`, `umat_09_29`, `umat_09_32`, `e11_02`, `e11_08`, `e11_09`, `e11_10`, `e11_15`, `e11_16`, `e11_22`, `e11_25`, `e11_26`, `e11_27`

**desatinné číslo vo výraze s čiarkou (0,5x)**, napríklad `cv02_24`: správne `\frac{1}{2} \log\frac{x}{2 - x}`, zadané `0,5 \log\frac{x}{2 - x}`

Úlohy: `cv02_24`, `cv03_42`, `cv11_20`, `cv12_07`, `cv12_15`, `cv12_16`, `cv12_17`, `cv12_28`, `cv12_30`, `cv12_31`, `cv12_33`, `cv12_35`, `cv12_38`, `cv12_45`, `cv12_47`, `cv12_52`, `cv12_55`, `cv12_56`, `cv13_04`, `cv13_06`, `ss07_05`, `e11_02`, `e11_04`, `e11_05`, `e11_06`, `e11_07`, `e11_15`, `e11_16`

**Pi namiesto pi**, napríklad `cv02_28`: správne `[1, 1 + \pi/2)`, zadané `[1, 1 + \Pi/2)`

Úlohy: `cv02_28`, `cv02_29`, `cv08_11`, `cv11_15`, `ss01_15`, `ss01_31`, `ss01_34`, `ss01_36`, `ss02_04`, `ss02_05`, `ss02_06`, `ss02_07`, `ss02_21`, `ss02_22`, `ss02_23`, `ss02_24`, `ss02_25`, `ss02_26`, `ss02_27`, `ss02_28`, `ss02_29`, `ss02_30`, `ss02_31`, `ss02_32`, `ss02_33`, `umat_06_33`, `umat_06_34`, `umat_06_35`, `umat_06_36`, `umat_06_37`, `umat_06_38`, `umat_06_43`, `umat_09_29`

**PI namiesto pi**, napríklad `cv02_28`: správne `[1, 1 + \pi/2)`, zadané `[1, 1 + PI /2)`

Úlohy: `cv02_28`, `cv02_29`, `cv08_11`, `cv11_15`, `ss01_15`, `ss01_31`, `ss01_34`, `ss01_36`, `ss02_04`, `ss02_05`, `ss02_06`, `ss02_07`, `ss02_21`, `ss02_22`, `ss02_23`, `ss02_24`, `ss02_25`, `ss02_26`, `ss02_27`, `ss02_28`, `ss02_29`, `ss02_30`, `ss02_31`, `ss02_32`, `ss02_33`, `umat_06_33`, `umat_06_34`, `umat_06_35`, `umat_06_36`, `umat_06_37`, `umat_06_38`, `umat_06_43`, `umat_09_29`

**tg a cotg namiesto tan a cot**, napríklad `cv07_37`: správne `-\tan x`, zadané `-\operatorname{\mathrm{tg}} x`

Úlohy: `cv07_37`, `cv12_09`, `ss02_17`, `umat_06_02`

**veľké C v integračnej konštante**, napríklad `e11_01`: správne `x^3+x^2-4x+c`, zadané `x^3+x^2-4x+C`

Úlohy: `e11_01`, `e11_02`, `e11_03`, `e11_04`, `e11_05`, `e11_06`, `e11_07`, `e11_08`, `e11_09`, `e11_10`, `e11_12`, `e11_13`, `e11_14`, `e11_15`, `e11_16`, `e11_17`, `e11_18`, `e11_19`, `e11_21`, `e11_22`, `e11_23`, `e11_24`, `e11_25`, `e11_26`, `e11_27`

**zlomok pod sebou namiesto lomky (9/2x)**, napríklad `e11_12`: správne `-x^4+4x^3-9/2x^2+2x+c`, zadané `-x^4+4x^3-\frac{9}{2}x^2+2x+c`

Úlohy: `e11_12`, `e11_15`, `e11_18`, `e11_19`

## 4. Na rozhodnutie

Matematicky to isté v inom tvare. Treba určiť, či sa má uznať.

| Zápis | Skúšané | Neuznané |
|---|---|---|
| zaokrúhlené na 2 miesta s bodkou (0.33) | 24 | 24 |
| zaokrúhlené na 2 miesta s čiarkou (0,33) | 24 | 24 |
| vymenené strany rovnice | 88 | 88 |
| bez úvodného y = alebo y' = | 35 | 35 |
| x^10 bez zátvorky (pole ukáže x¹0) | 2 | 2 |
| bez úvodného x ∈ | 25 | 21 |

## 5. Písanie na klávesnici

Zápisy napísané po znakoch do skutočného poľa MathLive. Neuznaných správnych: 71 z 143. Uznaných nesprávnych: 0 z 27.

| Zápis | Uznané | Neuznané, má sa uznať | Neuznané, na rozhodnutie |
|---|---|---|---|
| funkcia malými | `sin(x)` `cos(x)` `tan(x)` `cot(x)` `ln(x)` `exp(x)` `arcsin(x)` `arccos(x)` `arctan(x)` `arctg(x)` `sqrt(x)` | `tg(x)` `cotg(x)` `log(x)` | - |
| funkcia s prvým veľkým (Cos) | - | `Sin(x)` `Cos(x)` `Tan(x)` `Tg(x)` `Cot(x)` `Cotg(x)` `Ln(x)` `Log(x)` `Exp(x)` `Arcsin(x)` `Arccos(x)` `Arctan(x)` `Arctg(x)` `Sqrt(x)` | - |
| funkcia veľkými (COS) | - | `SIN(x)` `COS(x)` `TAN(x)` `TG(x)` `COT(x)` `COTG(x)` `LN(x)` `LOG(x)` `EXP(x)` `ARCSIN(x)` `ARCCOS(x)` `ARCTAN(x)` `ARCTG(x)` `SQRT(x)` | - |
| funkcia bez zátvoriek | `cos x` `cosx` `log x` `ln x` `lnx` | `Cos x` `COS x` `COSx` `tg x` `tgx` `Tg x` `Ln x` `LN x` | - |
| funkcia vo výraze | `sinx+cosx` `xcosx` `x*cos(x)` `sin2x` `sin(2x)` | `Sin(x)+Cos(x)` `SIN(x)+COS(x)` `xCos(x)` `xCOS(x)` `Sin(2x)` `SIN(2x)` | - |
| mocnina funkcie | `(sin(x))^2` | `(Sin(x))^2` `(SIN(x))^2` | `sin^2(x)` `sin^2x` |
| iný názov funkcie | - | - | `atan(x)` `sinus(x)` `abs(x-1)` |
| π | `pi` `π` `pi/2` `2pi` `2*pi` | `Pi` `PI` `Pi/2` `PI/2` `2Pi` `2PI` | - |
| nekonečno | `(-oo,2)` `(-∞,2)` `(-infinity,2)` `(2,oo)` `(2,+oo)` | `(-inf,2)` `(-Inf,2)` `(-nekonecno,2)` `(2,inf)` | - |
| zjednotenie | `(1,2)∪(3,4)` | `(1,2)U(3,4)` `(1,2)u(3,4)` `(1,2) U (3,4)` | - |
| interval | `[1,6)` `(1,2)` `(1;2)` | `[1;6)` `<1,6)` `<1;6)` `⟨1,6)` | - |
| množina čísel | `x∈ℝ` `x in RR` | `x in R` `x∈R` | - |
| prázdna množina | `{}` | `∅` | - |
| nerovnosť | `x!=3` `x≠3` `x<=3` `x≤3` | `x<>3` `x=<3` | - |
| veľké písmeno premennej | - | - | `X^2+1` `E^x` |
| mocnina | `x^2` `x²` `x^(2)` `x*x` `x^-1` `x^(-1)` `1/x` | - | `x2` `x**2` |
| mocnina s viacerými číslicami | `x^(10)` | - | `x^10` `e^2x` |
| násobenie | `2x` `2*x` `2·x` `2×x` `2 x` | - | - |
| zlomok | `1/2` `½` `(1)/(2)` `1÷2` `(1/2)x` `x/2` | `1:2` | - |
| odmocnina | `√x` `x^(1/2)` | - | - |
| mínus | `-5` `−5` `- 5` | `–5` | - |
| bodka alebo medzera navyše | `5.` ` 5 ` `+5` `(5)` | - | - |
| tisíce s medzerou | `1 000` | - | - |
| výsledok aj s premennou | - | - | `x=5` `=5` |
