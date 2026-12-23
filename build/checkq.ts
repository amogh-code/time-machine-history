import { readFileSync } from 'node:fs'; import { cut } from '../src/core/passages.ts';
const Q = JSON.parse(readFileSync('data/questions.json', 'utf8')); let n = 0;
for (const w in Q) { const D = readFileSync(`data/docs/${w}.jsonl`, 'utf8').trim().split('\n').map(x => JSON.parse(x)); const T = cut(w, D).pas.map(p => p.sents.join(' '));
  for (const [q, g] of Q[w]) { n++; const k = T.filter(t => new RegExp(g).test(t)).length; if (k < 1) console.log(w, '|', q, '|', g, k); } }
console.log(n, 'questions');
