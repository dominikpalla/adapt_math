// Zopakuje skúšky z vysledky.json v prehliadači s MathLive a Compute Engine
// z rovnakých adries ako stránka. Otvor http://localhost:5055 (koniec: Ctrl + C).
import http from 'node:http';
import fs from 'node:fs';
const u = p => new URL(p, import.meta.url);
const kniznice = fs.readFileSync(u('../../templates/learn.html'), 'utf8')
    .match(/<script[^>]*src="https:\/\/unpkg\.com[^"]*"[^>]*><\/script>/g).join('\n');
const html = `<!doctype html><meta charset="utf-8"><title>Test odpovedí</title>${kniznice}
<script src="/learn_eval.js"></script><h1 id="s">Prebieha…</h1><pre id="p"></pre><script>
addEventListener('load', async () => {
  const X = await (await fetch('/vysledky.json')).json(); const rozdiel = [];
  for (const [i, x] of X.entries()) {
    const r = { type: x.typ_pola, expected: x.expected, tolerance: x.tolerance };
    let ok; try { ok = (await evaluateResult(r, x.zapis)).ok; } catch (e) { ok = null; }
    if (ok !== x.uznane) rozdiel.push(x.task_id + ' | ' + x.typ + ' | ' + x.zapis + ' | Node ' + x.uznane + ', prehliadač ' + ok);
    if (i % 200 === 0) { s.textContent = i + ' / ' + X.length; await new Promise(r => setTimeout(r)); }
  }
  s.textContent = 'Hotovo: ' + X.length + ' skúšok, rozdielov ' + rozdiel.length; p.textContent = rozdiel.join('\\n');
});</script>`;
const subory = { '/learn_eval.js': ['../../static/learn_eval.js', 'text/javascript'], '/vysledky.json': ['vysledky.json', 'application/json'] };
http.createServer((q, o) => {
    const f = subory[q.url];
    o.setHeader('Content-Type', (f ? f[1] : 'text/html') + '; charset=utf-8');
    o.end(f ? fs.readFileSync(u(f[0])) : html);
}).listen(5055, '127.0.0.1', () => console.log('http://localhost:5055'));
