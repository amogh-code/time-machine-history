// The searching happens here, off the page's main thread. Nothing you type leaves your computer.
import { WordPiece, Finder, Reader } from '../core/model.ts'; import { Index, candidates, parse, rank, sure, point, stamp, SAME } from '../core/engine.ts'; import { words } from '../core/text.ts';
let have = 0, want = 0, told = 0;
/** Fetch with a running count, so the page can show how much is still to come. */
const buf = async (u: string, size = 0) => {
  const r = await fetch(u); if (!r.ok) throw new Error(u); if (!r.body) return r.arrayBuffer(); want += size; const parts: Uint8Array[] = []; let n = 0; const rd = r.body.getReader();
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; have += Math.min(value.length, Math.max(0, size - n + value.length)); const now = performance.now(); if (now - told > 90) { told = now; postMessage({ t: 'load', part: Math.min(.99, have / Math.max(1, want)) }); } }
  have += Math.max(0, size - n); const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out.buffer;
};
let sizes: Record<string, number> = {}, base = '', kit: Promise<{ finder: Finder; reader: Reader; cards: Int8Array; scale: number }> | null = null, offsets: Record<string, [number, { i: number; n: number }[]]> = {}; const packs = new Map<string, Promise<Index>>();
const load = () => kit ||= (async () => { const [wasm, f, r, w, c] = await Promise.all([buf(base + 'engine.wasm'), buf(base + 'finder.bin', 12143088), buf(base + 'reader.bin', 2244944), fetch(base + 'words.txt').then(x => x.text()), buf(base + 'data/cards.vec')]); const wp = new WordPiece(w.split('\n')); return { finder: await Finder.load(wasm, f, wp), reader: await Reader.load(wasm, r, wp), cards: new Int8Array(c, 4), scale: new Float32Array(c, 0, 1)[0] }; })();
const pack = (id: string) => { let p = packs.get(id); if (!p) { p = (async () => { const [j, v] = await Promise.all([fetch(`${base}data/${id}.json`).then(x => x.json()), buf(`${base}data/${id}.vec`, sizes[id])]); const ix = new Index({ id, docs: j.docs.map((d: any) => ({ ...d, title: d.t, date: d.y })), pas: j.pas.map((a: any) => ({ doc: a[0], para: a[1], sents: a[2], ...(a[3] ? { asked: a[3] } : {}) })) }); ix.mean(v); return ix; })(); packs.set(id, p); if (packs.size > 4) packs.delete(packs.keys().next().value!); } return p; };
onmessage = async (e: MessageEvent) => { const m = e.data; try {
  if (m.t === 'init') { base = m.base; sizes = m.sizes; offsets = m.offsets; return; }
  if (m.t === 'open') { await Promise.all([load(), pack(m.id)]); postMessage({ t: 'ready', id: m.id }); return; }
  if (m.t === 'ask') {
    const [k, ix] = await Promise.all([load(), pack(m.id)]), until = m.until === null ? Infinity : stamp({ y: m.until + 1 }) - 1;
    const v = k.finder.embed(m.q, true), D = v.length, [from, qs] = offsets[m.id]; let best = 0, card = -1; qs.forEach((c, n) => { let s = 0; for (let j = 0, o = (from + n) * D; j < D; j++) s += v[j] * k.cards[o + j] * k.scale; if (s > best) { best = s; card = c.i; } });
    const t0 = performance.now(), near = m.trace ? candidates(ix, parse(m.q), k.finder, until, 24).C : [], t1 = performance.now();
    const hits = rank(ix, m.q, k, { until, take: m.id === 'pepys' || m.id === 'darwin' ? 30 : 24 }), p = sure(hits[0]);
    const cut = (h: any) => { const s = h.p.sents as string[]; let a = point(m.q, h.p, k.reader), n = 1, w = words(s[a]); while (a + n < s.length && w + words(s[a + n]) < 34) w += words(s[a + n++]); while (a > 0 && w < 9) { a--; n++; w += words(s[a]); } return { sents: s, s: a, n, d: ix.pack.docs[h.p.doc], asked: h.p.asked, i: h.i }; };
    postMessage({ t: 'answer', n: m.n, card: best >= SAME ? card : -1, sure: p, hits: hits.slice(0, 5).map(cut), ...(m.trace ? { trace: { all: ix.N, near, search: t1 - t0, read: Math.max(0, performance.now() - t1 - (t1 - t0)) } } : {}) });
  }
} catch (x: any) { kit = kit && await kit.catch(() => null) ? kit : null; packs.delete(m.id); have = want = 0; postMessage({ t: 'fail', n: m.n, id: m.id, why: String(x?.message || x) }); } };
