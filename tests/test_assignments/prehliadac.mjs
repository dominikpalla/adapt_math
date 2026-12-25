// Zopakuje skúšky z vysledky.json v prehliadači s MathLive a Compute Engine
// z rovnakých adries ako stránka. Otvor http://localhost:5055 (koniec: Ctrl + C).
// http://localhost:5055/pisanie napíše zápisy z pisanie_zoznam.mjs a uloží pisanie.json.
import http from 'node:http';
import fs from 'node:fs';
import { zoznam } from './pisanie_zoznam.mjs';
const u = p => new URL(p, import.meta.url);
const kniznice = fs.readFileSync(u('../../templates/learn.html'), 'utf8')
    .match(/<script[^>]*src="https:\/\/unpkg\.com[^"]*"[^>]*><\/script>/g).join('\n');
const html = `<!doctype html><meta charset="utf-8"><title>Test odpovedí</title>${kniznice}
<script src="/learn_eval.js"></script><h1 id="s">Prebieha…</h1><pre id="p"></pre><script>
addEventListener('load', async () => {
  const X = await (await fetch('/vysledky.json')).json(); const rozdiel = [];
  for (const [i, x] of X.entries()) {
    const r = { type: x.typ_pola, expected: x.expected, tolerance: x.tolerance };
    MathfieldElement.computeEngine = new (ComputeEngine.ComputeEngine || ComputeEngine)();  // čerstvá stránka
    let ok; try { ok = (await evaluateResult(r, x.zapis)).ok; } catch (e) { ok = null; }
    if (ok !== x.uznane) rozdiel.push((x.task_id || x.pisanie) + ' | ' + x.typ + ' | ' + x.zapis + ' | Node ' + x.uznane + ', prehliadač ' + ok);
    if (i % 200 === 0) { s.textContent = i + ' / ' + X.length; await new Promise(r => setTimeout(r)); }
  }
  s.textContent = 'Hotovo: ' + X.length + ' skúšok, rozdielov ' + rozdiel.length; p.textContent = rozdiel.join('\\n');
});</script>`;
const pisanie = `<!doctype html><meta charset="utf-8"><title>Písanie</title>${kniznice}
<script src="/learn_eval.js"></script><h1 id="s">Prebieha…</h1><pre id="p"></pre><script>
const ZOZNAM = ${JSON.stringify(zoznam)};
const spat = ms => new Promise(r => setTimeout(r, ms));
const KLAVESY = { '(': ['Digit9', 1], ')': ['Digit0', 1], '^': ['Digit6', 1], '/': ['Slash', 0], '|': ['Backslash', 1],
  '+': ['Equal', 1], '-': ['Minus', 0], '=': ['Equal', 0], '<': ['Comma', 1], '>': ['Period', 1], ',': ['Comma', 0],
  '.': ['Period', 0], '*': ['Digit8', 1], ' ': ['Space', 0], '!': ['Digit1', 1], '_': ['Minus', 1], '{': ['BracketLeft', 1],
  '}': ['BracketRight', 1], '[': ['BracketLeft', 0], ']': ['BracketRight', 0], ';': ['Semicolon', 0], ':': ['Semicolon', 1] };
// Nové pole pre každý zápis, inak by predošlé znaky ovplyvnili skratky.
async function napis(text) {
  const f = document.createElement('math-field'); document.body.append(f); await spat(25);
  const ciel = f.shadowRoot.querySelector('[part=keyboard-sink]') || f.shadowRoot.querySelector('[contenteditable]');
  f.focus();
  for (const key of text) {
    const [code, shift] = KLAVESY[key] || (/[0-9]/.test(key) ? ['Digit' + key, 0] : /[a-z]/i.test(key) ? ['Key' + key.toUpperCase(), /[A-Z]/.test(key)] : ['', 0]);
    const o = { key, code, shiftKey: !!shift, bubbles: true, cancelable: true, composed: true };
    if (ciel.dispatchEvent(new KeyboardEvent('keydown', o))) {
      ciel.dispatchEvent(new KeyboardEvent('keypress', o));
      ciel.dispatchEvent(new InputEvent('input', { data: key, inputType: 'insertText', bubbles: true, composed: true }));
    }
    ciel.dispatchEvent(new KeyboardEvent('keyup', o)); await spat(3);
  }
  const v = f.value; f.remove(); return v;
}
addEventListener('load', async () => {
  await customElements.whenDefined('math-field'); await spat(1000);
  for (const x of ZOZNAM) x.ulozene = await napis(x.napisane);
  await fetch('/pisanie.json', { method: 'POST', body: JSON.stringify(ZOZNAM) });
  p.textContent = ZOZNAM.map(x => x.napisane + '   ->   ' + x.ulozene).join('\\n');
  s.textContent = 'Hotovo: ' + ZOZNAM.length + ' zápisov uložených';
});</script>`;
const subory = { '/learn_eval.js': ['../../static/learn_eval.js', 'text/javascript'], '/vysledky.json': ['vysledky.json', 'application/json'] };
http.createServer((q, o) => {
    if (q.method === 'POST' && q.url === '/pisanie.json') {
        let t = ''; q.on('data', d => t += d);
        q.on('end', () => { fs.writeFileSync(u('pisanie.json'), JSON.stringify(JSON.parse(t), null, 1) + '\n'); o.end(); });
        return;
    }
    const f = subory[q.url];
    o.setHeader('Content-Type', (f ? f[1] : 'text/html') + '; charset=utf-8');
    o.end(f ? fs.readFileSync(u(f[0])) : q.url === '/pisanie' ? pisanie : html);
}).listen(5055, '127.0.0.1', () => console.log('http://localhost:5055'));
