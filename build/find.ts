// node build/find.ts witness 'regex' ... : print the sentences that match
import { readFileSync } from 'node:fs'; import { cut } from '../src/core/passages.ts';
const [w, ...R] = process.argv.slice(2), n = +(process.env.N || 3), L = +(process.env.L || 260); const D = readFileSync(`data/docs/${w}.jsonl`, 'utf8').trim().split('\n').map(x => JSON.parse(x)); const k = cut(w, D);
for (const r of R) { const rx = new RegExp(r); let c = 0; console.log(`# ${w} /${r}/`); for (const p of k.pas) p.sents.forEach((s, i) => { if (rx.test(s) && c++ < n) { const d = k.docs[p.doc]; console.log(`  [${d.id.split('/')[1]} ${d.date.y}] ${s.slice(0, L)}${p.sents[i + 1] ? ' ¶ ' + p.sents[i + 1].slice(0, 90) : ''}`); } }); if (c > n) console.log('   …', c); }
