// Build everything the page loads: one pack of dated passages per witness, the board with its hand-picked answers, and the birds.
import { mkdirSync, readFileSync, writeFileSync, rmSync, existsSync } from 'node:fs'; import { cut } from '../src/core/passages.ts'; import { bank, load } from './bank.ts'; import { models } from './node.ts'; import { tokens, words, stem } from '../src/core/text.ts';
import type { Pack } from '../src/core/types.ts';
const J = (f: string) => JSON.parse(readFileSync(f, 'utf8')), OUT = 'public/data'; mkdirSync(OUT + '/birds', { recursive: true });
const people = J('data/people.json'), sources = J('data/sources.json'), credits = existsSync('data/portraits.json') ? J('data/portraits.json') : {};
const srcKey = (s: string) => sources[s] ? s : s.startsWith('ws-The_Complete_Works') ? 'vivekananda' : /^pg(265[3-9])$/.test(s) ? 'lincoln' : /^pg41(2|3|4|5|6|7|8|9)\d$/.test(s) && !sources[s] ? 'pepys' : s;
const link = (s: string) => s.startsWith('ws-') ? 'https://en.wikisource.org/wiki/' + encodeURI(s.slice(3)) : sources[s]?.u || (s.startsWith('pg') ? 'https://www.gutenberg.org/ebooks/' + s.slice(2) : '');
const { finder } = await models(); const packs = new Map<string, Pack>(), used = new Set<string>(), vecs: Float32Array[] = []; let bad = 0, total = 0, allWords = 0;
const board = people.map((p: any) => {
  const pack = cut(p.id, load(p.id)); packs.set(p.id, pack); const { cards, bad: b } = bank(p.id, pack); b.forEach(x => console.log('NOT FOUND', x)); bad += b.length;
  const docs = pack.docs.map(d => { const k = srcKey(d.src), u = link(d.src); if (!sources[k]) { console.log('NO SOURCE', p.id, d.src); bad++; } used.add(k); return { k, ...(u !== (sources[k]?.u || link(k)) ? { u } : {}), n: d.id.split('/')[1], c: d.kind, t: d.title, y: d.date, e: d.ev, ...(d.to ? { to: d.to } : {}), ...(d.place ? { at: d.place } : {}), ...(d.note ? { note: d.note } : {}), ...(d.asker ? { by: d.asker } : {}) }; });
  const hist = new Map<string, number>(); let w = 0; pack.pas.forEach(x => { const n = words(x.sents.join(' ')), D = pack.docs[x.doc].date, y = D.y + '|' + (D.y2 ?? D.y); w += n; hist.set(y, (hist.get(y) || 0) + n); });
  const spans = [...hist].map(([k, n]) => [...k.split('|').map(Number), n]).sort((a, b) => a[0] - b[0]); total += pack.pas.length; allWords += w;
  writeFileSync(`${OUT}/${p.id}.json`, JSON.stringify({ id: p.id, docs, pas: pack.pas.map(x => x.asked ? [x.doc, x.para, x.sents, x.asked] : [x.doc, x.para, x.sents]) }));
  return { ...p, pas: pack.pas.length, words: w, hist: spans, first: Math.min(...spans.map(s => s[1])), last: Math.max(...spans.map(s => s[1])), pic: credits[p.id], cards: cards.map(c => { const x = pack.pas[c.pas]; c.q.forEach(q => vecs.push(finder.embed(q, true))); return { chip: c.chip, q: c.q, i: c.pas, s: c.s, n: c.n, sents: x.sents, ...(x.asked ? { asked: x.asked } : {}), d: docs[x.doc] }; }) };
});
const V = new Int8Array(vecs.length * finder.dim); let m = 0; vecs.forEach(v => v.forEach(x => m = Math.max(m, Math.abs(x)))); vecs.forEach((v, i) => v.forEach((x, j) => V[i * finder.dim + j] = Math.round(x / m * 127)));
writeFileSync(`${OUT}/cards.vec`, Buffer.concat([Buffer.from(new Float32Array([m / 127]).buffer), Buffer.from(V.buffer)]));
const S = Object.fromEntries([...used].sort().map(k => [k, { t: sources[k].t, u: sources[k].u || link(k), h: sources[k].h }]));
writeFileSync(`${OUT}/board.json`, JSON.stringify({ people: board, sources: S, total, words: allWords })); console.log(board.length, 'people', total, 'passages', allWords, 'words', vecs.length, 'questions with a hand-picked answer', bad, 'problems');

// birds: for each everyday word, what each person said with it, and how old they were
const WORDS = readFileSync('data/birdwords.txt', 'utf8').trim().split(/\s+/), byStem = new Map<string, string>(); WORDS.forEach(w => { if (!byStem.has(stem(w))) byStem.set(stem(w), w); });
const B = new Map<string, any[][]>(); byStem.forEach(w => B.set(w, people.map(() => [])));
people.forEach((p: any, pi: number) => { const pack = packs.get(p.id)!; pack.pas.forEach((x, i) => { const d = pack.docs[x.doc]; if (d.ev === 'X') return; const mid = Math.round((d.date.y + (d.date.y2 ?? d.date.y)) / 2), age = mid - p.born; if (age < 3 || age > 95) return;
  x.sents.forEach((s, k) => { const n = words(s); if (n < 4 || n > 30 || /^["“'‘]/.test(s) || /\b(said|says|he|she) ?,? ?["“]/.test(s)) return; const seen = new Set<string>(); for (const t of tokens(s)) { const w = byStem.get(t); if (!w || seen.has(w)) continue; seen.add(w); const surf = new RegExp(`\\b${w.slice(0, Math.max(3, w.length - 2))}`, 'i').test(s); B.get(w)![pi].push({ age, i, k, s, y: d.date.y2 && d.date.y2 !== d.date.y ? [d.date.y, d.date.y2] : d.date.y, q: (/\b(I|my|me)\b/.test(s) ? 3 : 0) + (surf ? 2 : 0) - Math.abs(n - 13) / 8 }); } }); }); });
const list: [string, number][] = []; for (const [w, rows] of B) { const out = rows.map((r, pi) => { const byAge = new Map<number, any>(); for (const x of r) { const o = byAge.get(x.age); if (!o || x.q > o.q) byAge.set(x.age, x); } const a = [...byAge.values()].sort((a, b) => b.q - a.q).slice(0, 7).sort((a, b) => a.age - b.age); return { n: r.length, a: a.map(x => { const d = packs.get(people[pi].id)!.docs[packs.get(people[pi].id)!.pas[x.i].doc]; return [x.age, x.y, x.s, srcKey(d.src), d.title, d.ev]; }) }; });
  const folk = out.filter(o => o.n).length; if (folk < 7) { console.log('few birds for', w, folk); continue; } list.push([w, out.reduce((s, o) => s + o.n, 0)]); writeFileSync(`${OUT}/birds/${w}.json`, JSON.stringify(out)); }
writeFileSync(`${OUT}/birds.json`, JSON.stringify(list)); console.log(list.length, 'bird words');
// quotes to judge: a real one must be found word for word, a fake one must be missing, and the nearest real words are looked up
const plain = (s: string) => s.toLowerCase().replace(/[^a-z]+/g, ' ').trim();
writeFileSync(`${OUT}/fakes.json`, JSON.stringify(J('data/fakes.json').map((f: any) => { const pack = packs.get(f.who)!, all = load(f.who).flatMap(d => d.paras).join(' '); const at = (rx: (s: string) => boolean) => { for (const x of pack.pas) { const k = x.sents.findIndex(rx); if (k >= 0) { const d = pack.docs[x.doc], key = srcKey(d.src); return { text: x.sents[k], sents: x.sents, s: k, n: 1, d: { k: key, u: link(d.src), t: d.title, y: d.date, e: d.ev } }; } } return null; };
  const hit = f.real ? at(s => plain(s).includes(plain(f.q))) : at(s => s.includes(f.near)); if (!hit) { console.log('QUOTE NOT RESOLVED', f.q); bad++; } if (!f.real && (new RegExp(f.check).test(all) || plain(all).includes(plain(f.q)))) { console.log('A FAKE IS REAL', f.q); bad++; }
  return { who: f.who, q: f.q, real: !!f.real, line: f.line, hit }; })));
if (bad) process.exit(1);
