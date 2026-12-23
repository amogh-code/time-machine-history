// Cut every witness's documents into passages and write the exact text the finder will read, for pipeline/vectors.py.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { cut, gist } from '../src/core/passages.ts'; import { load } from './bank.ts';
const out: Record<string, string[]> = {}; let n = 0;
for (const p of JSON.parse(readFileSync('data/people.json', 'utf8'))) { out[p.id] = cut(p.id, load(p.id)).pas.map(gist); n += out[p.id].length; }
mkdirSync('work', { recursive: true }); writeFileSync('work/passages.json', JSON.stringify(out)); console.log(n, 'passages');
