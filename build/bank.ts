// Resolve data/bank.txt against the passages. Every curated answer must be found word for word in a source, or the build fails.
import { readFileSync } from 'node:fs'; import { cut } from '../src/core/passages.ts'; import type { Doc, Pack } from '../src/core/types.ts';
export interface Card { chip: string; q: string[]; pas: number; s: number; n: number }
export function bank(w: string, pack: Pack): { cards: Card[]; bad: string[] } {
  const cards: Card[] = [], bad: string[] = [];
  for (const line of readFileSync('data/bank.txt', 'utf8').split('\n')) {
    if (!line.trim() || line[0] === '#') continue; const c = line.split(/ \| /).map(x => x.trim()); if (c[0] !== w) continue;
    const rx = new RegExp('^["“\'‘]*(' + c[3] + ')', 's'), n = +c[4] || 1; let hit: Card | null = null;
    pack.pas.some((p, i) => { if (c[5] && pack.docs[p.doc].id !== `${w}/${c[5]}`) return false; const s = p.sents.findIndex(t => rx.test(t)); if (s < 0) return false; hit = { chip: c[1], q: c[2].split(/ ; /), pas: i, s, n: Math.min(n, p.sents.length - s) }; return true; });
    if (hit) cards.push(hit); else bad.push(c.join(' | '));
  }
  return { cards, bad };
}
export const load = (w: string): Doc[] => readFileSync(`data/docs/${w}.jsonl`, 'utf8').trim().split('\n').map(x => JSON.parse(x));
if (process.argv[1]?.endsWith('bank.ts')) for (const w of process.argv.slice(2)) { const pack = cut(w, load(w)), { cards, bad } = bank(w, pack); for (const c of cards) { const p = pack.pas[c.pas]; console.log(`${w} ${c.chip} [${pack.docs[p.doc].id.split('/')[1]} ${pack.docs[p.doc].date.y}] ${p.sents.slice(c.s, c.s + c.n).join(' ¶ ').slice(0, +(process.env.L || 230))}`); } for (const b of bad) console.log('  !! ' + b); }
