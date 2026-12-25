// Prejde všetky úlohy v ulohy.json a zápisy v pisanie.json, zapíše vysledky.json a vypíše
// prehľad. Správu z nich spraví sprava.mjs. Každá skúška beží na čerstvej stránke.
import fs from 'node:fs';
import os from 'node:os';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { evaluateResult } from './nacitaj.mjs';
import { varianty, POSKODENE } from './varianty.mjs';

const citaj = f => JSON.parse(fs.readFileSync(new URL(f, import.meta.url)));

if (!isMainThread) {
    for (const x of workerData) {
        const t0 = performance.now();
        try { x.uznane = (await evaluateResult({ type: x.typ_pola, expected: x.expected, tolerance: x.tolerance }, x.zapis)).ok; }
        catch (e) { x.uznane = null; x.chyba = String(e.message || e); }
        x.ms = Math.round(performance.now() - t0);
    }
    parentPort.postMessage(workerData);
} else {
    const out = [];
    for (const t of citaj('ulohy.json')) for (const r of t.results) {
        if (r.type === 'open_text') continue;
        const exp = [].concat(r.expected);
        const poskodene = r.type === 'mathlive' && exp.some(e => POSKODENE.test(e));
        const expected = r.type === 'mathlive' ? (exp.length > 1 ? exp : exp[0]) : r.expected;
        for (const v of varianty(r))
            out.push({ task_id: t.task_id, key: r.key, typ_pola: r.type, expected, tolerance: r.tolerance || 0, poskodene, ...v });
    }
    for (const x of citaj('pisanie.json'))
        out.push({ pisanie: x.napisane, typ_pola: 'mathlive', expected: x.ocakavane, tolerance: 0, druh: x.druh, typ: x.typ, zapis: x.ulozene });

    const n = Math.max(1, Math.min(4, os.availableParallelism() - 1));
    const casti = await Promise.all(Array.from({ length: n }, (_, i) => new Promise((ok, zle) =>
        new Worker(new URL(import.meta.url), { workerData: out.filter((x, j) => j % n === i) }).on('message', ok).on('error', zle))));
    casti.forEach((c, i) => c.forEach((x, k) => { out[k * n + i] = x; }));
    fs.writeFileSync(new URL('vysledky.json', import.meta.url), JSON.stringify(out, null, 1));

    const tab = {};
    for (const x of out) {
        if (x.poskodene || x.pisanie) continue;
        const k = `${x.druh} | ${x.typ_pola} | ${x.typ}`;
        tab[k] ??= { spolu: 0, uznane: 0 }; tab[k].spolu++; if (x.uznane === true) tab[k].uznane++;
    }
    console.table(tab);
    console.log('skúšok', out.length, 'výnimiek', out.filter(x => x.chyba).length);
}
