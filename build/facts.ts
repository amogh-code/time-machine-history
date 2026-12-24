// The real numbers drawn on the "How it's made" page. Run build/bench.ts first: it leaves every test score in /tmp/feat.json.
import { readFileSync, writeFileSync } from 'node:fs'; import { load } from './bank.ts';
const F: any[] = JSON.parse(readFileSync('/tmp/feat.json', 'utf8')), W = [.54, .38, 1.16, 5.54, -.1, -.5, 1.63, -.34], groups = new Map<string, any[]>();
for (const x of F) { const k = x.w + '|' + x.q; let g = groups.get(k); if (!g) groups.set(k, g = []); g.push(x); }
const sc = (x: any) => x.f.reduce((s: number, v: number, i: number) => s + v * W[i], 0), z = (x: any) => 25.11 * x.f[3] + 3.36 * x.f[2] + 1.52 * x.f[0] - 9.28, fair: number[] = [], not: number[] = []; let right = 0;
for (const g of groups.values()) { const h = g.reduce((a, b) => sc(b) > sc(a) ? b : a); (h.y === -1 ? not : fair).push(+z(h).toFixed(2)); if (h.y === 1) right++; }
const ids = JSON.parse(readFileSync('data/people.json', 'utf8')).map((p: any) => p.id), pens = ids.map((id: string) => { const n: Record<string, number> = {}; for (const d of load(id)) n[d.ev] = (n[d.ev] || 0) + d.paras.join(' ').split(/\s+/).length; return n; });
const S = JSON.parse(readFileSync('public/data/board.json', 'utf8')).sources, english = ids.filter((id: string) => { const j = JSON.parse(readFileSync(`public/data/${id}.json`, 'utf8')); let yes = 0, all = 0; for (const a of j.pas) { const n = a[2].join(' ').length; all += n; if (!S[j.docs[a[0]].k].h.some((h: string) => /into English|English by|from the German|translated/i.test(h))) yes += n; } return yes > all / 2; });
let lords = 0; for (const d of load('pepys')) if (/^[^.]{0,20}\d+\w*\.? ?\(Lord's day\)/.test(d.paras[0])) lords++;
writeFileSync('public/data/facts.json', JSON.stringify({ fair: fair.sort((a, b) => a - b), not: not.sort((a, b) => a - b), right, pens, lords, english }));
const keep = (a: number[]) => a.filter(x => x > 0).length; console.log({ fair: fair.length, answered: keep(fair), not: not.length, answeredNot: keep(not), right, lords, english: english.join(' ') });
