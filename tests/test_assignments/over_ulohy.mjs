// Prejde všetky úlohy v ulohy.json, zapíše vysledky.json a prehľad spusti sprava.mjs.
import fs from 'node:fs';
import { evaluateResult } from './nacitaj.mjs';
import { varianty, POSKODENE } from './varianty.mjs';

const ulohy = JSON.parse(fs.readFileSync(new URL('ulohy.json', import.meta.url)));
const out = []; let max = [0, ''];
for (const t of ulohy) for (const r of t.results) {
    if (r.type === 'open_text') continue;
    const exp = [].concat(r.expected);
    const poskodene = r.type === 'mathlive' && exp.some(e => POSKODENE.test(e));
    for (const v of varianty(r)) {
        const t0 = performance.now(); let ok, chyba;
        try { ok = (await evaluateResult(r, v.zapis)).ok; } catch (e) { ok = null; chyba = String(e.message || e); }
        const ms = performance.now() - t0; if (ms > max[0]) max = [ms, t.task_id + ' ' + v.zapis];
        out.push({ task_id: t.task_id, key: r.key, typ_pola: r.type, expected: r.type === 'mathlive' ? (exp.length > 1 ? exp : exp[0]) : r.expected, tolerance: r.tolerance || 0, poskodene, ...v, uznane: ok, chyba, ms: Math.round(ms) });
    }
}
fs.writeFileSync(new URL('vysledky.json', import.meta.url), JSON.stringify(out, null, 1));
const tab = {};
for (const x of out) {
    if (x.poskodene) continue;
    const k = `${x.druh} | ${x.typ_pola} | ${x.typ}`;
    tab[k] ??= { spolu: 0, uznane: 0 }; tab[k].spolu++; if (x.uznane === true) tab[k].uznane++;
}
console.table(tab);
console.log('skúšok', out.length, 'výnimiek', out.filter(x => x.chyba).length, 'najpomalšia', Math.round(max[0]) + ' ms', max[1]);
