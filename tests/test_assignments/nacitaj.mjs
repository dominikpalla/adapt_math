// Načíta skutočné vyhodnocovanie zo static/learn_eval.js (bez zmeny)
// a tú istú verziu Compute Engine, akú používa stránka.
import fs from 'node:fs';
import vm from 'node:vm';
import { createRequire } from 'node:module';

const src = fs.readFileSync(new URL('../../static/learn_eval.js', import.meta.url), 'utf8');
const lib = createRequire(import.meta.url)('@cortex-js/compute-engine');
const skript = new vm.Script(src + '\n;globalThis.__vysledok = { evaluateResult, getComputeEngine };');

// Čerstvo načítaná stránka. Compute Engine si pamätá predošlé odpovede, preto
// na jeho stave záleží (pozri test "predošlá odpoveď" v jednotkove.test.mjs).
export function stranka() {
    const ctx = vm.createContext({
        window: { ComputeEngine: lib.ComputeEngine }, console, setTimeout: () => 0,  // čakanie na MathLive tu netreba
        document: { addEventListener() {} },
    });
    skript.runInContext(ctx);
    return ctx.__vysledok;
}

// Jedna odpoveď na čerstvo načítanej stránke.
export const evaluateResult = (r, zapis) => stranka().evaluateResult(r, zapis);
