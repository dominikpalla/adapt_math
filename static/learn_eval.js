/* Vykreslení zadání (KaTeX) a vyhodnocení odpovědi (MathLive Compute Engine).
 * Logika vyhodnocení odpovídá sandboxu Task Checkeru (templates/task_checker.html):
 * symbolicky → po zjednodušení → numericky, u mathlive i přes více variant. */

function escapeHtml(s) {
    return (s == null ? '' : String(s)).replace(/[&<>"']/g, c => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[c]);
}

function renderKaTeXIn(el) {
    if (!window.renderMathInElement || !el) return;
    renderMathInElement(el, {
        delimiters: [
            {left: '$$', right: '$$', display: true},
            {left: '$', right: '$', display: false}
        ],
        throwOnError: false,
        errorColor: '#cc0000'
    });
}

function preprocessTextLatex(s) {
    return (s || '')
        .replace(/\\textit\{([^}]*)\}/g, '<em>$1</em>')
        .replace(/\\emph\{([^}]*)\}/g, '<em>$1</em>')
        .replace(/\\textbf\{([^}]*)\}/g, '<strong>$1</strong>');
}

function renderTaskContent(raw) {
    if (!raw) return '';
    return /\$/.test(raw) ? preprocessTextLatex(raw) : '$$' + raw + '$$';
}

function renderInlineLatex(rawLatex) {
    if (!rawLatex) return '';
    return /\$/.test(rawLatex) ? preprocessTextLatex(rawLatex) : '$' + rawLatex + '$';
}

let _ce = null;
function getComputeEngine() {
    if (window.MathfieldElement && window.MathfieldElement.computeEngine) return window.MathfieldElement.computeEngine;
    if (!_ce && window.ComputeEngine) {
        // UMD build vystavuje jmenný prostor, třída je ComputeEngine.ComputeEngine.
        const Ctor = typeof window.ComputeEngine === 'function' ? window.ComputeEngine : window.ComputeEngine.ComputeEngine;
        if (Ctor) _ce = new Ctor();
    }
    return _ce;
}

/* České goniometrické zkratky (tg, cotg, arctg, arccotg) jako v Task Checkeru. */
function setupCzechMathLive() {
    if (!window.MathfieldElement) { setTimeout(setupCzechMathLive, 50); return; }
    MathfieldElement.macros = {
        ...(MathfieldElement.macros || {}),
        tg:      { def: '\\tan', args: 0 },
        cotg:    { def: '\\cot', args: 0 },
        arctg:   { def: '\\arctan', args: 0 },
        arccotg: { def: '\\operatorname{arccot}', args: 0 },
    };
    if (window.mathVirtualKeyboard) {
        window.mathVirtualKeyboard.layouts = [
            'numeric',
            {
                label: 'f(x)', tooltip: 'Funkce (česká notace)',
                rows: [
                    [
                        { latex: '\\sin', label: 'sin' }, { latex: '\\cos', label: 'cos' },
                        { latex: '\\tg', label: 'tg' }, { latex: '\\cotg', label: 'cotg' },
                        { latex: '\\ln', label: 'ln' }, { latex: '\\log', label: 'log' },
                        { latex: '\\exp', label: 'exp' },
                    ],
                    [
                        { latex: '\\arcsin', label: 'arcsin' }, { latex: '\\arccos', label: 'arccos' },
                        { latex: '\\arctg', label: 'arctg' }, { latex: '\\arccotg', label: 'arccotg' },
                        { latex: '\\sqrt{#0}', label: '√' }, { latex: '#0^2', label: 'x²' },
                        { latex: '#0^{#?}', label: 'xʸ' },
                    ],
                    [
                        { latex: '\\infty', label: '∞' }, { latex: '-\\infty', label: '−∞' },
                        { latex: '\\cup', label: '∪' }, { latex: '\\emptyset', label: '∅' },
                        { latex: '\\mathbb{R}', label: 'ℝ' }, { latex: '\\pi', label: 'π' },
                        { latex: '|#0|', label: '|·|' },
                    ],
                ],
            },
            'greek',
        ];
    }
}
setupCzechMathLive();
document.addEventListener('DOMContentLoaded', setupCzechMathLive);

function getMathliveVariants(r) {
    if (Array.isArray(r.expected)) return r.expected;
    if (typeof r.expected === 'string') return [r.expected];
    return [''];
}

async function evaluateResult(r, studentInput) {
    if (!studentInput) return { ok: false, detail: 'Prázdný vstup' };
    const ce = getComputeEngine();

    if (r.type === 'decimal') {
        let n = NaN;
        if (ce) { try { n = ce.parse(studentInput).N().valueOf(); } catch (e) {} }
        if (!Number.isFinite(n)) n = parseFloat(String(studentInput).replace(',', '.'));
        if (!Number.isFinite(n)) return { ok: false, detail: 'Nelze interpretovat jako číslo' };
        return { ok: Math.abs(n - Number(r.expected)) <= (r.tolerance || 0) };
    }
    if (r.type === 'mathlive') {
        if (!ce) return { ok: false, detail: 'Compute Engine se nenačetl' };
        const variants = getMathliveVariants(r).filter(v => v && v.trim());
        let s;
        try { s = ce.parse(studentInput); } catch (e) { return { ok: false, detail: 'Zápis nejde přečíst' }; }
        for (const expected of variants) {
            let c;
            try { c = ce.parse(expected); } catch (e) { continue; }
            try { if (s.canonical && c.canonical && s.canonical.isSame(c.canonical)) return { ok: true }; } catch (e) {}
            try { if (s.simplify().isSame(c.simplify())) return { ok: true }; } catch (e) {}
            try {
                const sN = s.N().valueOf(), cN = c.N().valueOf();
                if (sN === cN) return { ok: true };
                if (Number.isFinite(sN) && Number.isFinite(cN) &&
                    Math.abs(sN - cN) <= Math.max(r.tolerance || 0, 1e-9)) return { ok: true };
            } catch (e) {}
        }
        return { ok: false };
    }
    if (r.type === 'multiple_choice') return { ok: studentInput === r.expected };
    if (r.type === 'open_text') return { ok: null, detail: 'Otevřenou odpověď automat nehodnotí.' };
    return { ok: false, detail: 'Neznámý typ výsledku ' + r.type };
}

function expectedLatex(r) {
    if (r.type === 'multiple_choice') {
        const o = (r.options || []).find(o => o.key === r.expected);
        return o ? renderInlineLatex(o.label_latex) : escapeHtml(r.expected);
    }
    if (r.type === 'mathlive') return renderInlineLatex(getMathliveVariants(r)[0]);
    if (r.type === 'open_text') return escapeHtml(r.expected);
    return renderInlineLatex(String(r.expected));
}
