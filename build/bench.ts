// Score the engine on data/questions.json: 267 questions, each with a pattern the right passage must match. usage: bench.ts [--show] [--only=a,b]
import { readFileSync, writeFileSync } from 'node:fs'; import { cut } from '../src/core/passages.ts'; import { Index, rank } from '../src/core/engine.ts'; import { models, ab } from './node.ts'; import { load } from './bank.ts';
const Q = JSON.parse(readFileSync('data/questions.json', 'utf8')), M = await models(), show = process.argv.includes('--show'), only = process.argv.find(a => a.startsWith('--only='))?.slice(7).split(',');
const modes: [string, any][] = [['words only', { finder: null, reader: null }], ['words + meaning', { finder: M.finder, reader: null }], ['words + meaning + reader', M]];
const S = modes.map(() => [0, 0, 0]); let n = 0; const dump: any[] = [];
for (const w in Q) { if (only && !only.includes(w)) continue;
  const ix = new Index(cut(w, load(w))); ix.mean(ab(`public/data/${w}.vec`));
  for (const [q, g] of Q[w]) { n++; const rx = new RegExp(g);
    modes.forEach(([, m], k) => { if (show && k < 2) return; const h = rank(ix, q, m), ok = (x: any) => rx.test(x.p.sents.join(' ')); if (h[0] && ok(h[0])) S[k][0]++; if (h.slice(0, 3).some(ok)) S[k][1]++; const r = h.findIndex(ok); if (r >= 0) S[k][2] += 1 / (r + 1);
      if (k === 2) { if (show) console.log(`\n${w.toUpperCase()} ${q}  [${ok(h[0]) ? 'ok' : 'MISS'}] ${h[0].score.toFixed(2)}\n   ${h[0].p.sents.join(' ').slice(0, 420)}`); dump.push(...h.map(x => ({ w, q, f: x.f, y: ok(x) ? 1 : 0, i: x.i }))); } });
  } }
if (!show) modes.forEach(([name], k) => console.log(name.padEnd(28), 'first', (100 * S[k][0] / n).toFixed(1), ' top 3', (100 * S[k][1] / n).toFixed(1), ' MRR', (S[k][2] / n).toFixed(3))); console.log(n);
if (!show) { // questions none of them could have answered: used only to set the point where the line goes quiet
  const U = readFileSync('data/unanswerable.txt', 'utf8').trim().split('\n'); for (const w in Q) { if (only && !only.includes(w)) continue; const ix = new Index(cut(w, load(w))); ix.mean(ab(`public/data/${w}.vec`)); for (const q of U) { const h = rank(ix, q, M); dump.push(...h.map(x => ({ w, q, f: x.f, y: -1, i: x.i }))); } } }
writeFileSync('/tmp/feat.json', JSON.stringify(dump));
