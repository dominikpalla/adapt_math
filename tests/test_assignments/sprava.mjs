// Zapíše SPRAVA.md z vysledky.json.
import fs from 'node:fs';
const X = JSON.parse(fs.readFileSync(new URL('vysledky.json', import.meta.url)));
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
let m = `# Test vyhodnocovania odpovedí v AdaptMath

Zdroj: ${U.length} úloh z repozitára \`tasks\`, ${X.length} skúšok. Vyhodnocuje skutočná funkcia \`evaluateResult\` zo \`static/learn_eval.js\`, kód nebol zmenený.
Úlohy na školskom serveri sa môžu líšiť, napríklad úlohy \`zsv_*\` v repozitári nie sú.

## 1. Uznaná nesprávna odpoveď (${ids(falosne).length} úloh)

Najzávažnejšie. V odpovedi bolo zmenené číslo alebo znamienko a aplikácia ju aj tak uznala.
Väčšinou ide o správne odpovede so zápisom ⟨ ⟩, ⋃ alebo so zvyškami sadzby.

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
`;
fs.writeFileSync(new URL('SPRAVA.md', import.meta.url), m);
console.log('falosne uznane', ids(falosne).length, 'z toho neposkodene', ids(falosne.filter(x => !x.poskodene)).length,
    '| poskodene', ids([...posk, ...prazdne]).length, '| ulohy s neuznanou spravnou', ids(typy('spravna').flatMap(t => t.zle)).length,
    '| aspon jeden problem 1-3', ids([...falosne, ...posk, ...prazdne, ...typy('spravna').flatMap(t => t.zle)]).length);
