// Finds a witness's own words for a question. It never writes an answer: it only returns passages that exist.
import { STOP, tokens, words } from './text.ts';
import type { Finder, Reader } from './model.ts';
import type { Pack, Passage, When } from './types.ts';

/** A day as one number. A text dated only to a span of years counts from the end of the span, when it had surely been written. */
export const stamp = (w: When) => w.y2 ? w.y2 * 372 + 371 : w.y * 372 + ((w.m || 1) - 1) * 31 + (w.d || 1) - 1;

export class Index {
  pack: Pack; post = new Map<string, number[]>(); len: Float32Array; avg = 1; vec?: Int8Array; scale = 1; dim = 0; N: number; first: Uint8Array; when: Float64Array;
  constructor(pack: Pack) {
    this.pack = pack; const n = this.N = pack.pas.length; this.len = new Float32Array(n); this.first = new Uint8Array(n); this.when = new Float64Array(n); let sum = 0;
    pack.pas.forEach((p, i) => {
      const text = p.sents.join(' '), tf = new Map<string, number>(), put = (s: string, w: number) => { for (const t of tokens(s)) tf.set(t, (tf.get(t) || 0) + w); };
      put(text, 1); if (p.asked) put(p.asked, .7); const d = pack.docs[p.doc]; if (/chapter|:|note|letter to/i.test(d.title)) put(d.title.replace(/^.*?:/, ''), .3);
      for (const [t, w] of tf) { let a = this.post.get(t); if (!a) this.post.set(t, a = []); a.push(i, w); }
      this.len[i] = words(text); sum += this.len[i]; this.when[i] = stamp(d.date);
      const me = (text.match(/\b(I|me|my|mine|myself|we|our)\b/g) || []).length; this.first[i] = me ? (me > 2 ? 2 : 1) : 0;
    });
    this.avg = sum / n;
  }
  /** Meaning vectors, made ahead of time by pipeline/vectors.py: one scale, then 256 signed bytes a passage. */
  mean(buf: ArrayBuffer) { this.scale = new Float32Array(buf, 0, 1)[0]; this.vec = new Int8Array(buf, 4); this.dim = this.vec.length / this.N; if (this.dim % 1) throw new Error(this.pack.id + ': vectors do not match the passages'); }
  idf(t: string) { const a = this.post.get(t); const df = a ? a.length / 2 : 0; return Math.log(1 + (this.N - df + .5) / (df + .5)); }
}

export interface Query { raw: string; terms: Map<string, number> }
const LEAD = /^(please |so |and |but |now |well |ok |okay |hey |hello |hi |sir |madam )*(can|could|would|will) you (please )?(tell|explain|describe|say)( to)?( me| us)? ?(about |to me )?/i;
export function parse(raw: string): Query {
  let q = raw.trim().replace(/\s+/g, ' ').replace(LEAD, '').replace(/^tell me (about |more about )?/i, '');
  const terms = new Map<string, number>();
  for (const t of tokens(q)) terms.set(t, STOP.has(t) ? .08 : 1);
  return { raw: q, terms };
}

export interface Hit { i: number; p: Passage; score: number; f: number[] }
export interface Weights { w: number[]; bias: number }
export const FEATURES = ['reader', 'words', 'rare words covered', 'meaning', 'first person', 'someone else speaking', 'length', 'asked before'];

export function candidates(ix: Index, q: Query, finder: Finder | null, until = Infinity, take = 24, since = -Infinity) {
  const s = new Float32Array(ix.N), cov = new Float32Array(ix.N); let tot = 0;
  for (const [t, w] of q.terms) {
    const idf = ix.idf(t) * w; if (w === 1) tot += ix.idf(t); const a = ix.post.get(t); if (!a) continue;
    for (let k = 0; k < a.length; k += 2) { const i = a[k], tf = a[k + 1]; s[i] += idf * tf * 2.2 / (tf + 1.2 * (.35 + .65 * ix.len[i] / ix.avg)); if (w === 1) cov[i] += ix.idf(t); }
  }
  const ok = (i: number) => ix.when[i] <= until && ix.when[i] >= since;
  const order = (v: Float32Array, n: number) => { const a: number[] = []; for (let i = 0; i < ix.N; i++) if (v[i] > 0 && ok(i)) a.push(i); return a.sort((x, y) => v[y] - v[x]).slice(0, n); };
  const A = order(s, take); let cos: Float32Array | null = null, B: number[] = [];
  if (finder && ix.vec) {
    cos = new Float32Array(ix.N); const e = finder.embed(q.raw, true), D = ix.dim, v = ix.vec;
    for (let i = 0, o = 0; i < ix.N; i++, o += D) { let x = 0; for (let j = 0; j < D; j++) x += e[j] * v[o + j]; cos[i] = x * ix.scale; }
    B = order(cos, take);
  }
  const rr = new Map<number, number>(); A.forEach((i, k) => rr.set(i, 1 / (12 + k))); B.forEach((i, k) => rr.set(i, (rr.get(i) || 0) + 1 / (12 + k)));
  const C = [...rr].sort((a, b) => b[1] - a[1]).slice(0, take).map(x => x[0]), top = A.length ? s[A[0]] : 1;
  return { C, bm: (i: number) => s[i] / (6 + top), cov: (i: number) => tot ? cov[i] / tot : 0, cos: (i: number) => cos ? cos[i] : 0 };
}

const QUOTE = /^["“'‘].*["”'’][^a-z]*$/s;
export function features(ix: Index, q: Query, c: ReturnType<typeof candidates>, i: number, reader: Reader | null): number[] {
  const p = ix.pack.pas[i], text = p.sents.join(' '), ctx = p.asked ? p.asked.slice(-140) + ' ' : '';
  let ask = 0; if (p.asked) { const t = new Set(tokens(p.asked)); let n = 0, m = 0; for (const [x, w] of q.terms) if (w === 1) { n++; if (t.has(x)) m++; } ask = n ? m / n : 0; }
  return [reader ? reader.score(q.raw, ctx + text) / 5 : 0, c.bm(i), c.cov(i), c.cos(i), ix.first[i] / 2, QUOTE.test(text) ? 1 : 0, Math.min(ix.len[i], 60) / 60, ask];
}
/** Which sentence of the passage carries the answer. */
export function point(q: string, p: Passage, reader: Reader): number {
  let best = 0, top = -1e9; if (p.sents.length > 1) p.sents.forEach((s, k) => { const v = reader.score(q, s) + Math.min(words(s), 14) * .12; if (v > top) { top = v; best = k; } }); return best;
}

export const DEFAULT: Weights = { w: [.54, .38, 1.16, 5.54, -.1, -.5, 1.63, -.34], bias: 0 };
export function rank(ix: Index, question: string, m: { finder: Finder | null; reader: Reader | null }, o: { until?: number; since?: number; take?: number; weights?: Weights } = {}): Hit[] {
  const q = parse(question), c = candidates(ix, q, m.finder, o.until, o.take, o.since), W = o.weights || DEFAULT;
  return c.C.map(i => { const f = features(ix, q, c, i, m.reader); return { i, p: ix.pack.pas[i], f, score: f.reduce((s, x, k) => s + x * W.w[k], W.bias) }; }).sort((a, b) => b.score - a.score);
}

/** How sure we are that the best passage is about the question at all. Fitted on 267 questions these people can answer and 480 nobody then could
 *  ("Do you watch television?"), and checked on people it was not fitted on: 87% of real questions kept, 92% of impossible ones met with silence. */
export const sure = (h: Hit | undefined) => h ? 1 / (1 + Math.exp(-(25.11 * h.f[3] + 3.36 * h.f[2] + 1.52 * h.f[0] - 9.28))) : 0;
/** Two wordings of one question. */
export const SAME = .825;
