import { readFileSync, readdirSync } from 'node:fs';
import { cut } from '../src/core/passages.ts';
let P = 0, S = 0;
for (const f of readdirSync('data/docs')) { const D = readFileSync('data/docs/' + f, 'utf8').trim().split('\n').map(x => JSON.parse(x)); const k = cut(f.slice(0, -6), D); const b = JSON.stringify(k).length; P += k.pas.length; S += b; console.log(k.id.padEnd(16), D.length, 'docs', k.pas.length, 'passages', (b / 1e6).toFixed(2) + ' MB', k.pas[Math.floor(k.pas.length / 2)].sents.join(' | ').slice(0, 120)); }
console.log(P, S);
