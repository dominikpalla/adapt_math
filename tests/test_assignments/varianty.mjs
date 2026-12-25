// Rôzne zápisy tej istej správnej odpovede a niekoľko nesprávnych.
// druh: 'spravna'     = musí sa uznať,
//       'rozhodnut'   = matematicky rovnaké, ale uznanie je na vás,
//       'nespravna'   = nesmie sa uznať.

import fs from 'node:fs';
// Ako pole uloží napísaný názov funkcie, napr. Sin(x) -> S\\in\\left(x\\right).
const PISANIE = JSON.parse(fs.readFileSync(new URL('pisanie.json', import.meta.url)));
const ulozene = n => PISANIE.find(x => x.napisane === n + '(x)').ulozene.replace('\\left(x\\right)', '');
const prepis = (e, ako) => e.replace(/\\(sin|cos|tan|cot|ln|log|exp|arcsin|arccos|arctan)(?![a-zA-Z])/g, (m, f) => ulozene(ako(f)) + ' ');

// Rozdelí výraz na najvyššej úrovni zátvoriek.
export function split(s, isSep) {
    const out = []; let depth = 0, cur = '';
    for (let i = 0; i < s.length; i++) {
        const two = s.slice(i, i + 2);
        if (two === '\\{') { depth++; cur += two; i++; continue; }
        if (two === '\\}') { depth--; cur += two; i++; continue; }
        const word = s.slice(i).match(/^\\(langle|rangle|cup|left|right)(?![a-zA-Z])/);
        if (word && word[1] === 'langle') depth++;
        if (word && word[1] === 'rangle') depth--;
        if (!word && '([{'.includes(s[i])) depth++;
        if (!word && ')]}'.includes(s[i])) depth--;
        const n = depth === 0 ? isSep(s, i, cur) : 0;
        if (n) { out.push(cur); cur = n.keep || ''; i += n.len - 1; continue; }
        if (word) { cur += word[0]; i += word[0].length - 1; continue; }
        cur += s[i];
    }
    out.push(cur);
    return out.map(x => x.trim());
}

// Text, zvyšky sadzby alebo viac odpovedí v jednom poli: študent to nemá ako napísať.
export const POSKODENE = /\$|\\(clubsuit|vspace|hspace|pagebreak|section|text|Bbb|quad|dots|item|begin|end|newpage|bigskip|medskip)(?![a-zA-Z])|\\\\/;

const REL = /=|<|>|\\(in|leq?|geq?|neq?|lor|land|cup|cap|setminus|quad|approx|bigcup|langle|pm|mp)(?![a-zA-Z])|\\\{/;
const jeInterval = e => /^(\(|\[|\\langle)/.test(e) && /(\)|\]|\\rangle)$/.test(e) &&
    split(e.replace(/^(\(|\[|\\langle)|(\)|\]|\\rangle)$/g, ''), (s, i) => s[i] === ',' && { len: 1 }).length === 2;
const jeVyraz = e => !REL.test(e) && !/,/.test(e.replace(/\{,\}/g, '')) && !/\\mathbb|\\mathbf|\\infty|\\emptyset/.test(e);

export function mathlive(e0) {
    const v = [];
    const add = (druh, typ, s) => { if (s && s !== e0) v.push({ druh, typ, zapis: s }); };
    v.push({ druh: 'spravna', typ: 'presne ako v zadaní', zapis: e0 });
    add('nespravna', 'úplne iná odpoveď', '7z^{9}+123');
    const cislo = e0.match(/\d/);
    if (cislo) add('nespravna', 'zmenené jedno číslo', e0.replace(/\d/, d => String((Number(d) + 1) % 10 || 1)));
    if (POSKODENE.test(e0)) return v;
    if (/\d\/\d+[a-z]/.test(e0)) add('spravna', 'zlomok pod sebou namiesto lomky (9/2x)', e0.replace(/(\d+)\/(\d+)(?=[a-z])/g, '\\frac{$1}{$2}'));
    const e = e0.replace(/\\left(?![a-zA-Z])\s*|\\right(?![a-zA-Z])\s*/g, '').trim();
    add('spravna', 'zátvorky bez \\left a \\right', e);
    // MathLive skracuje jednociferné zlomky takto sám.
    add('spravna', 'zlomok v tvare \\frac12 (tak ho ukladá MathLive)', e.replace(/\\frac\{(\d)\}\{(\d)\}/g, '\\frac$1$2'));
    if (/\\pi(?![a-zA-Z])/.test(e)) add('spravna', 'Pi namiesto pi', e.replace(/\\pi(?![a-zA-Z])/g, '\\Pi'));
    if (/\\pi(?![a-zA-Z])/.test(e)) add('spravna', 'PI namiesto pi', e.replace(/\\pi(?![a-zA-Z])/g, 'PI '));
    if (/\\(sin|cos|tan|cot|ln|log|exp|arcsin|arccos|arctan)(?![a-zA-Z])/.test(e)) {
        add('spravna', 'funkcia s prvým veľkým písmenom (Cos)', prepis(e, f => f[0].toUpperCase() + f.slice(1)));
        add('spravna', 'funkcia veľkými písmenami (COS)', prepis(e, f => f.toUpperCase()));
    }
    if (/\\(tan|cot)(?![a-zA-Z])/.test(e)) add('spravna', 'tg a cotg namiesto tan a cot', prepis(e, f => ({ tan: 'tg', cot: 'cotg' })[f] || f));
    if (/\\infty/.test(e)) add('spravna', 'inf namiesto ∞', e.replace(/\\infty(?![a-zA-Z])/g, 'inf'));
    if (/\\cup(?![a-zA-Z])/.test(e)) add('spravna', 'U namiesto ∪', e.replace(/\\cup(?![a-zA-Z])/g, 'U'));
    if (/\\in\s*\\mathbb\{R\}/.test(e)) add('spravna', 'R namiesto ℝ', e.replace(/\\mathbb\{R\}/g, 'R'));
    if (/\^\{\d\d+\}/.test(e)) add('rozhodnut', 'x^10 bez zátvorky (pole ukáže x¹0)', e.replace(/\^\{(\d\d+)\}/g, '^$1'));
    if (/\+\s*c$/.test(e)) add('spravna', 'veľké C v integračnej konštante', e.replace(/c$/, 'C'));

    const zl = e.match(/^(-?)\\frac\{(\d+)\}\{(\d+)\}$/);
    if (zl) {
        const x = Number(zl[2]) / Number(zl[3]);
        if (Number.isInteger(+(x * 1e4).toFixed(8))) {
            add('spravna', 'desatinné číslo s bodkou', zl[1] + x);
            if (!Number.isInteger(x)) {
                add('spravna', 'desatinné číslo s čiarkou', zl[1] + String(x).replace('.', ','));
                add('spravna', 'nula navyše s bodkou (0.50)', zl[1] + x + '0');
                add('spravna', 'nula navyše s čiarkou (0,50)', zl[1] + String(x).replace('.', ',') + '0');
            }
        } else {
            add('rozhodnut', 'zaokrúhlené na 2 miesta s bodkou (0.33)', zl[1] + x.toFixed(2));
            add('rozhodnut', 'zaokrúhlené na 2 miesta s čiarkou (0,33)', zl[1] + x.toFixed(2).replace('.', ','));
        }
    }
    if (/\d\.\d/.test(e) && !/,/.test(e)) add('spravna', 'desatinné číslo s čiarkou', e.replace(/(\d)\.(\d)/g, '$1,$2'));

    const cupSep = (s, i) => /^\\cup(?![a-zA-Z])/.test(s.slice(i)) && { len: 4 };
    if (/\\cup/.test(e) && !/=|\\in(?![a-zA-Z])|\\cap|\\bigcup|\\setminus/.test(e)) {
        const p = split(e, cupSep);
        if (p.length > 1) add('spravna', 'zjednotenie v inom poradí', [...p].reverse().join('\\cup '));
    }
    const mn = e.match(/^\\\{(.*)\\\}$/);
    if (mn && !/\\\{|:|\\mid/.test(mn[1])) {
        const p = split(mn[1], (s, i) => s[i] === ',' && { len: 1 });
        if (p.length > 1) add('spravna', 'prvky množiny v inom poradí', '\\{' + [...p].reverse().join(', ') + '\\}');
    }
    const casti = /\\bigcup|=|\\in(?![a-zA-Z])|\\cap|\\setminus/.test(e) ? [] : split(e, cupSep);
    if (casti.length && casti.every(jeInterval)) {
        if (/\[|\]/.test(e)) add('spravna', 'český zápis ⟨ ⟩ namiesto [ ]', e.replace(/\[/g, '\\langle ').replace(/\]/g, '\\rangle '));
        if (/^\[|\]$|\\langle|\\rangle/.test(e)) add('spravna', 'zápis < > namiesto [ ]', e.replace(/\[|\\langle\s*/g, '<').replace(/\]|\s*\\rangle/g, '>'));
        if (/\\langle|\\rangle/.test(e)) add('spravna', 'zápis [ ] namiesto ⟨ ⟩', e.replace(/\\langle\s*/g, '[').replace(/\s*\\rangle/g, ']'));
        if (!/\{,\}|\d,\d/.test(e)) add('spravna', 'bodkočiarka v intervale', e.replace(/,/g, ';'));
        const prvy = casti[0];
        const ine = prvy[0] === '(' ? '[' + prvy.slice(1) : '(' + prvy.replace(/^(\[|\\langle)\s*/, '');
        add('nespravna', 'iný typ zátvorky na kraji intervalu', [ine, ...casti.slice(1)].join('\\cup '));
    }
    const inp = e.match(/^x\s*\\in(?![a-zA-Z])\s*(.*)$/);
    if (inp) add('rozhodnut', 'bez úvodného x ∈', inp[1]);

    if (jeVyraz(e) && !zl) {
        // Zlomok ako koeficient vo výraze, napr. \\frac{1}{2}x -> 0.5x. Len presne zapísateľné zlomky.
        const des = znak => e.replace(/(?<!\d\s*|\\[a-z]+\s*)\\frac\{(\d+)\}\{(\d+)\}(?!\s*[\d^])/g, (m, a, b) => {
            const y = a / b;
            return Number.isInteger(+(y * 1e4).toFixed(8)) && !Number.isInteger(y) ? String(y).replace('.', znak) : m;
        });
        if (des('.') !== e) add('spravna', 'desatinné číslo vo výraze s bodkou (0.5x)', des('.'));
        if (des('.') !== e) add('spravna', 'desatinné číslo vo výraze s čiarkou (0,5x)', des(','));
    }
    if (jeVyraz(e)) {
        const t = split(e, (s, i, cur) => (s[i] === '+' || s[i] === '-') && cur.trim() !== '' &&
            !/[\^_]\s*$|\\cdot\s*$|[+\-*/]\s*$/.test(cur) && { len: 1, keep: s[i] });
        // Absolútnu hodnotu |a - b| by delenie podľa + a - roztrhlo.
        if (t.length > 1 && t.every(x => (x.match(/\|/g) || []).length % 2 === 0)) {
            const r = [...t].reverse().map(x => /^[+-]/.test(x) ? x : '+' + x).join('');
            add('spravna', 'sčítance v inom poradí', r.replace(/^\+/, ''));
        }
        // Pri sin 2x a podobne by bodka alebo mocnina zmenili význam, preto sa vynechávajú.
        const fcia = /\\(sin|cos|tan|cot|tg|cotg|ln|log|arc\w*|exp)(?![a-zA-Z])/.test(e);
        if (!fcia && !/\d\/\d+[a-z]/.test(e)) add('spravna', 'násobenie s bodkou (2·x)', e.replace(/(?<![\\a-zA-Z\d._])(\d+)([a-z])/g, '$1\\cdot $2'));
        if (!fcia && !/[a-zA-Z]\s*\\sqrt|\\sqrt\{[^{}]*\}\s*\^/.test(e)) add('spravna', 'odmocnina ako mocnina 1/2', e.replace(/\\sqrt\{([^{}]*)\}/g, '($1)^{\\frac{1}{2}}'));
        // Nie "o 1 väčší": pri neurčitom integráli by to mohlo byť správne.
        add('nespravna', 'dvojnásobok výsledku', '2\\cdot(' + e + ')');
        add('nespravna', 'opačné znamienko', '-(' + e + ')');
    }
    const eq = split(e, (s, i) => s[i] === '=' && { len: 1 });
    if (eq.length === 2 && !/,|\\lor|\\land/.test(e)) {
        add('rozhodnut', 'vymenené strany rovnice', eq[1] + '=' + eq[0]);
        if (/^(y'?|f'\(x\))$/.test(eq[0])) add('rozhodnut', "bez úvodného y = alebo y' =", eq[1]);
        add('nespravna', 'rovnica s výsledkom o 1 väčším', eq[0] + '=' + eq[1] + '+1');
    }
    // Nula a podobné prípady, kde by "nesprávna" odpoveď bola v skutočnosti správna.
    return v.filter(x => !(/znamienko|dvojnásobok/.test(x.typ) && /^0$/.test(e)));
}

export function decimal(r) {
    const n = Number(r.expected), v = [];
    const s = Math.abs(n) < 1e-6 || Math.abs(n) >= 1e15 ? n.toFixed(12) : String(n);
    v.push({ druh: 'spravna', typ: 'číslo s bodkou', zapis: s });
    if (s.includes('.')) v.push({ druh: 'spravna', typ: 'desatinné číslo s čiarkou', zapis: s.replace('.', ',') });
    if (s.includes('.')) {
        v.push({ druh: 'spravna', typ: 'nula navyše s bodkou (0.50)', zapis: s + '0' });
        v.push({ druh: 'spravna', typ: 'nula navyše s čiarkou (0,50)', zapis: s.replace('.', ',') + '0' });
    }
    v.push({ druh: 'nespravna', typ: 'číslo mimo tolerancie', zapis: String(n + 1 + 2 * (r.tolerance || 0)) });
    if (n !== 0 && Math.abs(2 * n) > (r.tolerance || 0)) v.push({ druh: 'nespravna', typ: 'opačné znamienko', zapis: String(-n) });
    return v;
}

export function moznosti(r) {
    return (r.options || []).map(o => ({
        druh: o.key === r.expected ? 'spravna' : 'nespravna', typ: 'výber možnosti', zapis: o.key }));
}

export function varianty(r) {
    if (r.type === 'mathlive') return (Array.isArray(r.expected) ? r.expected : [r.expected]).flatMap(mathlive);
    if (r.type === 'decimal') return decimal(r);
    if (r.type === 'multiple_choice') return moznosti(r);
    return [];
}
