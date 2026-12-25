// Načíta skutočné vyhodnocovanie zo static/learn_eval.js (bez zmeny)
// a tú istú verziu Compute Engine, akú používa stránka.
import fs from 'node:fs';
import vm from 'node:vm';
import { createRequire } from 'node:module';

const src = fs.readFileSync(new URL('../../static/learn_eval.js', import.meta.url), 'utf8');
const lib = createRequire(import.meta.url)('@cortex-js/compute-engine');
const window = { ComputeEngine: lib.ComputeEngine };
const ctx = vm.createContext({
    window, console, setTimeout: () => 0,           // čakanie na MathLive tu netreba
    document: { addEventListener() {} },
});
vm.runInContext(src + '\n;globalThis.__evaluateResult = evaluateResult;', ctx);
export const evaluateResult = ctx.__evaluateResult;
