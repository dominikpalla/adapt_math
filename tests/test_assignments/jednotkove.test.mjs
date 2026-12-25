// Jednotkové testy funkcie evaluateResult zo static/learn_eval.js.
// chyba(...) je známy problém aplikácie: test neprejde, ale celkový výsledok nepokazí.
import { test, describe } from 'node:test';
import assert from 'node:assert/strict';
import { evaluateResult, stranka } from './nacitaj.mjs';

const ml = expected => ({ type: 'mathlive', expected, tolerance: 0 });
const over = (nazov, r, zapis, ma, moznosti = {}) => test(`${nazov}: ${zapis || '(prázdne)'}`, moznosti, async () =>
    assert.equal((await evaluateResult(r, zapis)).ok, ma));
const chyba = (nazov, r, zapis, ma) => over(nazov, r, zapis, ma, { todo: 'známa chyba aplikácie' });

describe('správne odpovede sa majú uznať', () => {
    over('π', ml('4\\pi'), '4\\pi', true);
    chyba('π napísané ako Pi (ss02_06)', ml('4\\pi'), '4\\Pi', true);
    over('zlomok ako desatinné číslo s bodkou', ml('\\frac{1}{2}'), '0.5', true);
    chyba('zlomok ako desatinné číslo s čiarkou', ml('\\frac{1}{2}'), '0,5', true);
    over('nula navyše s bodkou', ml('\\frac{1}{2}'), '0.50', true);
    chyba('nula navyše s čiarkou', ml('\\frac{1}{2}'), '0,50', true);
    over('desatinné číslo vo výraze s bodkou', ml('\\frac{1}{2}x+1'), '0.5x+1', true);
    chyba('desatinné číslo vo výraze s čiarkou', ml('\\frac{1}{2}x+1'), '0,5x+1', true);
    over('číselné pole, nula navyše s čiarkou', { type: 'decimal', expected: 0.5, tolerance: 0 }, '0,50', true);
    over('sčítance v inom poradí', ml('5c+15d'), '15d+5c', true);
    chyba('zjednotenie v inom poradí', ml('(-\\infty, 2) \\cup (3, \\infty)'), '(3,\\infty)\\cup(-\\infty,2)', true);
    chyba('české zátvorky intervalu', ml('[1, 6]'), '\\langle1,6\\rangle', true);
    chyba('bodkočiarka v intervale', ml('[1, 6]'), '[1;6]', true);
    chyba('integračná konštanta C', ml('x^2+c'), 'x^2+C', true);
    over('množina v inom poradí', ml('\\{1, 2\\}'), '\\{2,1\\}', true);
    over('podmienka a výraz (ako zsv_211)', ml('p \\neq -3;\\quad 6p-2'), 'p\\ne-3;6p-2', true);
    chyba('výraz a podmienka naopak (ako zsv_211)', ml('p \\neq -3;\\quad 6p-2'), '6p-2;p\\ne-3', true);
    over('číselné pole s čiarkou', { type: 'decimal', expected: 0.5, tolerance: 0 }, '0,5', true);
    over('číselné pole na hranici tolerancie', { type: 'decimal', expected: 2, tolerance: 0.5 }, '2.5', true);
    over('výber možnosti', { type: 'multiple_choice', expected: 'a' }, 'a', true);
});

describe('nesprávne odpovede sa nesmú uznať', () => {
    over('prázdne pole', ml('5c+15d'), '', false);
    over('iný koeficient', ml('5c+15d'), '5c+14d', false);
    over('opačné znamienko', ml('6p-2'), '-6p+2', false);
    over('otvorený interval namiesto uzavretého', ml('[1, 6]'), '(1,6)', false);
    over('chýbajúca časť zjednotenia', ml('(-\\infty, 2) \\cup (3, \\infty)'), '(-\\infty,2)', false);
    over('chýbajúca podmienka (ako zsv_211)', ml('p \\neq -3;\\quad 6p-2'), '6p-2', false);
    over('číslo mimo tolerancie', { type: 'decimal', expected: 2, tolerance: 0.5 }, '2.6', false);
    over('iná možnosť', { type: 'multiple_choice', expected: 'a' }, 'b', false);
    chyba('zjednotenie so zmeneným číslom', ml('\\bigcup_{k \\in {\\mathbf Z}} \\left \\{ \\frac{1}{4}\\pi+k\\pi \\right \\}'),
        '\\bigcup_{k \\in {\\mathbf Z}} \\left \\{ \\frac{3}{4}\\pi+k\\pi \\right \\}', false);
});

// Uznanie zaokrúhlenia je na rozhodnutí. Test zachytáva dnešné správanie: neuzná sa.
describe('zaokrúhlenie (dnešné správanie)', () => {
    over('1/3 na dve miesta', ml('\\frac{1}{3}'), '0.33', false);
    over('1/3 na dve miesta s čiarkou', ml('\\frac{1}{3}'), '0,33', false);
});

// Dva zápisy, ktoré aplikácia nevie prečítať, skončia rovnakou chybou a považuje ich za zhodné.
describe('nečitateľný zápis', () => {
    chyba('interval ⟨1,6) s iným číslom', ml('\\langle 1, 6)'), '\\langle 1, 7)', false);
});

// Keď sa písmeno a prvýkrát objaví v odpovedi a(b+c), Compute Engine si zapamätá, že je to funkcia.
// Ďalšie odpovede s písmenom a potom skončia chybou a uzná sa čokoľvek, kým sa stránka znova nenačíta.
describe('predošlá odpoveď nesmie ovplyvniť ďalšiu', () => {
    over('bez predošlej odpovede', ml('a+2'), 'a+1', false);
    over('bez predošlej odpovede', ml('\\frac{n + 2}{n - 2}'), '\\frac{n+5}{n-7}', false);
    for (const [predtym, zapis, r] of [
        ['a\\left(b+c\\right)', 'a+1', ml('a+2')],
        ['Tan\\left(x\\right)', '\\frac{n+5}{n-7}', ml('\\frac{n + 2}{n - 2}')],
        ['\\left(1,2\\right)U\\left(3,4\\right)', 'U+1', ml('U+2')],
    ]) test(`po ${predtym}: ${zapis}`, { todo: 'známa chyba aplikácie' }, async () => {
        const s = stranka();
        await s.evaluateResult(ml('7'), predtym);
        assert.equal((await s.evaluateResult(r, zapis)).ok, false);
    });
});
