// Zapíše SPRAVA.md z vysledky.json.
import fs from 'node:fs';
const VSETKO = JSON.parse(fs.readFileSync(new URL('vysledky.json', import.meta.url)));
const X = VSETKO.filter(x => x.task_id), K = VSETKO.filter(x => x.pisanie);
const U = JSON.parse(fs.readFileSync(new URL('ulohy.json', import.meta.url)));
const ids = a => [...new Set(a.map(x => x.task_id))];
const code = s => '`' + String(s).replace(/\s+/g, ' ').replace(/\|/g, '¦').replace(/`/g, "'").slice(0, 90) + '`';
const zoznam = a => ids(a).map(i => '`' + i + '`').join(', ');
const posk = X.filter(x => x.poskodene && x.typ.startsWith('presne'));
const prazdne = X.filter(x => x.typ.startsWith('presne') && !String(x.expected).trim());
const falosne = X.filter(x => x.druh === 'nespravna' && x.uznane === true);
const ok = X.filter(x => !x.poskodene);
const typy = d => [...new Set(ok.filter(x => x.druh === d && !x.typ.startsWith('presne')).map(x => x.typ_pola + '|' + x.typ))].map(k => {
    const [pole, typ] = k.split('|'); const a = ok.filter(x => x.druh === d && x.typ_pola === pole && x.typ === typ);
    return { pole, typ, spolu: a.length, zle: a.filter(x => !x.uznane) }; });
const neuznane = typy('spravna').flatMap(t => t.zle);
const pocet = a => { const n = ids(a).length; return `${n} (${Math.round(100 * n / U.length)} %)`; };
const pisane = [...new Set(K.filter(x => x.druh !== 'nespravna').map(x => x.typ))].map(typ => {
    const a = K.filter(x => x.typ === typ && x.druh !== 'nespravna');
    const vypis = f => [...new Set(a.filter(f).map(x => code(x.pisanie)))].join(' ') || '-';
    return `| ${typ} | ${vypis(x => x.uznane)} | ${vypis(x => !x.uznane && x.druh === 'spravna')} | ${vypis(x => !x.uznane && x.druh === 'rozhodnut')} |`;
});
let m = `# Test vyhodnocovania odpovedí v AdaptMath

Zdroj: ${U.length} úloh z repozitára \`tasks\`, ${VSETKO.length} skúšok. Vyhodnocuje skutočná funkcia \`evaluateResult\` zo \`static/learn_eval.js\`, kód nebol zmenený.
Úlohy na školskom serveri sa môžu líšiť, napríklad úlohy \`zsv_*\` v repozitári nie sú.

| Problém | Počet úloh |
|---|---|
| Uzná sa nesprávna odpoveď | ${pocet(falosne)} |
| Poškodená správna odpoveď | ${pocet([...posk, ...prazdne])} |
| Neuzná sa správna odpoveď | ${pocet(neuznane)} |
| **Aspoň jeden problém** | **${pocet([...falosne, ...posk, ...prazdne, ...neuznane])}** |

Riadky sa nedajú sčítať, niektoré úlohy majú viac problémov.

## 1. Uznaná nesprávna odpoveď (${ids(falosne).length} úloh)

Najzávažnejšie. V odpovedi bolo zmenené číslo alebo znamienko a aplikácia ju aj tak uznala.
Väčšinou ide o zápis, ktorý Compute Engine nevie prečítať (⟨ ⟩, ⋃, zvyšky sadzby). Obe strany skončia rovnakou chybou a aplikácia ju považuje za zhodu.

**Pokazí sa aj ďalšia odpoveď.** Keď sa písmeno prvýkrát objaví pred zátvorkou, napríklad \`a(b+c)\` alebo \`Tan(x)\` (písmeno n), Compute Engine ho začne považovať za funkciu. V ďalších úlohách s tým písmenom sa potom uzná čokoľvek, kým sa stránka znova nenačíta. Testy sú v \`jednotkove.test.mjs\`.

| Úloha | Správna odpoveď | Uznaná nesprávna |
|---|---|---|
${falosne.slice(0, 12).map(x => `| \`${x.task_id}\` | ${code(x.expected)} | ${code(x.zapis)} |`).join('\n')}

Všetky: ${zoznam(falosne)}

## 2. Poškodená správna odpoveď (${ids([...posk, ...prazdne]).length} úloh)

V správnej odpovedi zostali zvyšky sadzby, text alebo viac odpovedí naraz, prípadne je prázdna. Študent ju nemá ako napísať.

| Úloha | Uložená správna odpoveď |
|---|---|
${[...prazdne, ...posk.slice(0, 11)].map(x => `| \`${x.task_id}\` | ${code(x.expected)} |`).join('\n')}

Všetky: ${zoznam([...posk, ...prazdne])}

## 3. Neuznaná správna odpoveď

| Zápis | Pole | Skúšané | Neuznané |
|---|---|---|---|
${typy('spravna').sort((a, b) => b.zle.length - a.zle.length).map(t => `| ${t.typ} | ${t.pole} | ${t.spolu} | ${t.zle.length ? '**' + t.zle.length + '**' : 0} |`).join('\n')}

${typy('spravna').filter(t => t.zle.length).map(t => `**${t.typ}**, napríklad \`${t.zle[0].task_id}\`: správne ${code(t.zle[0].expected)}, zadané ${code(t.zle[0].zapis)}\n\nÚlohy: ${zoznam(t.zle)}`).join('\n\n')}

## 4. Na rozhodnutie

Matematicky to isté v inom tvare. Treba určiť, či sa má uznať.

| Zápis | Skúšané | Neuznané |
|---|---|---|
${typy('rozhodnut').map(t => `| ${t.typ} | ${t.spolu} | ${t.zle.length} |`).join('\n')}

## 5. Písanie na klávesnici

Zápisy napísané po znakoch do skutočného poľa MathLive. Neuznaných správnych: ${K.filter(x => x.druh === 'spravna' && !x.uznane).length} z ${K.filter(x => x.druh === 'spravna').length}. Uznaných nesprávnych: ${K.filter(x => x.druh === 'nespravna' && x.uznane).length} z ${K.filter(x => x.druh === 'nespravna').length}.

| Zápis | Uznané | Neuznané, má sa uznať | Neuznané, na rozhodnutie |
|---|---|---|---|
${pisane.join('\n')}
`;
fs.writeFileSync(new URL('SPRAVA.md', import.meta.url), m);
console.log('falosne uznane', ids(falosne).length, 'z toho neposkodene', ids(falosne.filter(x => !x.poskodene)).length,
    '| poskodene', ids([...posk, ...prazdne]).length, '| ulohy s neuznanou spravnou', ids(neuznane).length,
    '| aspon jeden problem 1-3', ids([...falosne, ...posk, ...prazdne, ...neuznane]).length);
