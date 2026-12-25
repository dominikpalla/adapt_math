// NÁVRH, aplikácia ho nepoužíva: zjednotí zápis pred porovnaním.
// Rovnako sa upraví odpoveď študenta aj správna odpoveď. Koľko by opravil: node navrh_parsera.mjs
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { evaluateResult } from './nacitaj.mjs';
import { split } from './varianty.mjs';

const lib = createRequire(import.meta.url)('@cortex-js/compute-engine');

// Názvy funkcií bez ohľadu na veľkosť písmen. Dlhšie názvy musia byť skôr.
const FUNKCIE = [['arccotg', '\\operatorname{arccot}'], ['arcsin', '\\arcsin'], ['arccos', '\\arccos'], ['arctan', '\\arctan'],
    ['arctg', '\\arctan'], ['cotg', '\\cot'], ['sqrt', '\\sqrt'], ['sin', '\\sin'], ['cos', '\\cos'], ['tan', '\\tan'],
    ['cot', '\\cot'], ['log', '\\log'], ['exp', '\\exp'], ['tg', '\\tan'], ['ln', '\\ln']];
// MathLive časť názvu niekedy zmení na príkaz: Sin -> S\in, Arcsin -> Arc\sin, ARCCOS -> AR\mathbb{C}OS.
const rozbal = s => s.replace(/\\operatorname\{\\mathrm\{([a-z]+)\}\}|\\operatorname\{([a-z]+)\}/g, (m, a, b) => '\\' + (a || b) + ' ')
    .replace(/S\\in(?![a-zA-Z])/g, 'Sin').replace(/AR\\mathbb\{C\}OS/g, 'ARCCOS')
    .replace(/(Arc|Ar|Co)\\(sin|cos|tan|tg|ctg)(?![a-zA-Z])/g, '$1$2');

function funkcie(s) {
    return s.replace(/\\[a-zA-Z]+|[a-zA-Z]+/g, w => {
        const prikaz = w[0] === '\\';
        const t = prikaz ? w.slice(1) : w;
        for (const [n, l] of FUNKCIE) {
            if (prikaz) { if (t === n) return l + ' '; continue; }
            // Cos, COS, xCos, Cosx. Malé "cos" zmení na príkaz už pole samo.
            for (const tvar of [n[0].toUpperCase() + n.slice(1), n.toUpperCase()]) {
                const i = t.indexOf(tvar);
                if (i >= 0) return funkcie(t.slice(0, i)) + l + ' ' + funkcie(t.slice(i + tvar.length));
            }
        }
        return w;
    });
}

export function zjednot(vstup) {
    let s = vstup.replace(/\\left(?![a-zA-Z])\s*|\\right(?![a-zA-Z])\s*/g, '').replace(/\\lbrack\s*/g, '[').replace(/\\rbrack\s*/g, ']')
        .replace(/\\langle\s*/g, '[').replace(/\s*\\rangle/g, ']').replace(/\\[,;:!]/g, ' ')
        .replace(/\\frac\s*(\d)\s*(\d)/g, '\\frac{$1}{$2}').replace(/\\sqrt\s*(\d)/g, '\\sqrt{$1}');
    s = funkcie(rozbal(s));
    s = s.replace(/\\log\s*_\{(\([^{}]*\))\}/g, '\\log $1').replace(/\\log\s*_\{\s*\}/g, '\\log ')       // log(x) -> \log_{(x)}
        .replace(/\\sqrt\s*\(([^()]*)\)/g, '\\sqrt{$1}')
        .replace(/\\Pi(?![a-zA-Z])/g, '\\pi ').replace(/PI(?![a-zA-Z])/g, '\\pi ')
        .replace(/(?<![a-zA-Z\\])(inf|Inf|INF|nekonecno)(?![a-zA-Z])/g, '\\infty ')
        .replace(/([)\]>])\s*[Uu]\s*(?=[(\[<])/g, '$1\\cup ')
        .replace(/\\in\s*(\\mathbb\{R\}|\\R(?![a-zA-Z])|R(?![a-zA-Z]))/g, '\\in \\mathbb{R}')
        .replace(/∅/g, '\\emptyset ').replace(/–/g, '-').replace(/<>/g, '\\neq ').replace(/=</g, '\\leq ')
        .replace(/^(\d+):(\d+)$/, '\\frac{$1}{$2}').replace(/\+\s*C$/, '+c');
    // Intervaly: < > ako [ ] a bodkočiarka ako čiarka, len keď ide o dvojicu v zátvorkách.
    s = s.replace(/([(\[<])([^()\[\]<>;,]+(?:,\d+)?)([;,])([^()\[\]<>;,]+(?:,\d+)?)([)\]>])/g, (m, a, x, o, y, b) =>
        (a === '<' ? '[' : a) + (o === ';' ? x.replace(/(\d),(\d)/, '$1.$2') : x) + ',' + (o === ';' ? y.replace(/(\d),(\d)/, '$1.$2') : y) + (b === '>' ? ']' : b));
    // Desatinná čiarka len mimo zátvoriek, vnútri môže oddeľovať dve čísla.
    let hlbka = 0;
    s = s.replace(/[(\[]|\\\{|\\\}|[)\]]|(\d),(?=\d)/g, (m, d) => {
        if (d !== undefined) return hlbka === 0 ? d + '.' : m;
        hlbka += /^(\(|\[|\\\{)$/.test(m) ? 1 : -1; return m;
    });
    // Zjednotenie nezávisí od poradia.
    if (/\\cup/.test(s) && !/=|\\in(?![a-zA-Z])|\\cap|\\bigcup|\\setminus/.test(s))
        s = split(s, (t, i) => /^\\cup(?![a-zA-Z])/.test(t.slice(i)) && { len: 4 }).map(x => x.replace(/\s+/g, '')).sort().join('\\cup ');
    return s;
}

const citatelne = s => { try { return new lib.ComputeEngine().parse(s).isValid; } catch { return false; } };

export async function evaluateSParserom(r, zapis) {
    if (r.type !== 'mathlive') return evaluateResult(r, zapis);
    const s = zjednot(zapis);
    for (const e of [].concat(r.expected).filter(Boolean).map(zjednot)) {
        // Rovnaký text je zhoda aj vtedy, keď ho Compute Engine nevie prečítať.
        if (s.replace(/\s+/g, '') === e.replace(/\s+/g, '')) return { ok: true };
        // Dve nečitateľné odpovede nie sú rovnaké len preto, že skončia rovnakou chybou.
        if (citatelne(s) && citatelne(e) && (await evaluateResult({ ...r, expected: e }, s)).ok) return { ok: true };
    }
    return { ok: false };
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
    const { Worker } = await import('node:worker_threads');
    const X = JSON.parse(fs.readFileSync(new URL('vysledky.json', import.meta.url)));
    const kod = `import { parentPort, workerData } from 'node:worker_threads';
        const { evaluateSParserom } = await import(workerData.modul);
        for (const x of workerData.x) x.parser = (await evaluateSParserom({ type: x.typ_pola, expected: x.expected, tolerance: x.tolerance }, x.zapis)).ok;
        parentPort.postMessage(workerData.x);`;
    const n = 4;
    const casti = await Promise.all(Array.from({ length: n }, (_, i) => new Promise((ok, zle) => new Worker(new URL('data:text/javascript,' + encodeURIComponent(kod)),
        { workerData: { modul: import.meta.url, x: X.filter((x, j) => j % n === i) } }).on('message', ok).on('error', zle))));
    const Y = casti.flat(), tab = {};
    for (const x of Y) {
        const k = x.druh + ' | ' + (x.pisanie ? 'písanie na klávesnici' : x.poskodene ? 'poškodené úlohy' : x.typ);
        tab[k] ??= { spolu: 0, 'uznané dnes': 0, 's parserom': 0 };
        tab[k].spolu++; if (x.uznane) tab[k]['uznané dnes']++; if (x.parser) tab[k]['s parserom']++;
    }
    console.table(Object.fromEntries(Object.entries(tab).filter(([, v]) => v['uznané dnes'] !== v['s parserom'] || process.argv[2] === '--vsetko')));
    console.log('zhoršené:', Y.filter(x => (x.druh === 'spravna' && x.uznane && !x.parser) || (x.druh === 'nespravna' && !x.uznane && x.parser)).map(x => (x.task_id || x.pisanie) + ' ' + x.typ + ' ' + x.zapis));
    console.log('nesprávne uznané s parserom:', Y.filter(x => x.druh === 'nespravna' && x.parser).map(x => (x.task_id || x.pisanie) + ' ' + x.typ + ' ' + x.zapis.slice(0, 80)));
    console.log('písanie, stále neuznané:', Y.filter(x => x.pisanie && x.druh === 'spravna' && !x.parser).map(x => x.pisanie).join('  '));
}
