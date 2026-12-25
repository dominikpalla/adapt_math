// Zápisy z klávesnice (pisanie.json): čo pole uložilo a či to aplikácia uzná.
// Známe chyby aplikácie sú v pisanie_zname.json. Po oprave zápis z toho súboru odstráň.
import fs from 'node:fs';
import { test, describe } from 'node:test';
import assert from 'node:assert/strict';
import { evaluateResult } from './nacitaj.mjs';

const citaj = f => JSON.parse(fs.readFileSync(new URL(f, import.meta.url)));
const zname = new Set(citaj('pisanie_zname.json'));

for (const [druh, ma] of [['spravna', true], ['nespravna', false]]) {
    describe(ma ? 'napísané správne odpovede sa majú uznať' : 'napísané nesprávne odpovede sa nesmú uznať', () => {
        for (const x of citaj('pisanie.json').filter(x => x.druh === druh)) {
            const nazov = `${x.napisane} ~ ${x.ocakavane}`;
            test(`${x.typ}: ${nazov}`, zname.has(nazov) ? { todo: 'známa chyba aplikácie' } : {}, async () =>
                assert.equal((await evaluateResult({ type: 'mathlive', expected: x.ocakavane, tolerance: 0 }, x.ulozene)).ok, ma));
        }
    });
}
