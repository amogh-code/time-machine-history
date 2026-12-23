// Runs the two small models with this project's own code (engine/encoder.c, compiled to WebAssembly).
import { fold } from './text.ts';

export class WordPiece {
  vocab = new Map<string, number>();
  constructor(list: string[]) { list.forEach((w, i) => this.vocab.set(w, i)); }
  id(w: string) { return this.vocab.get(w)!; }
  ids(s: string, max = 1e9): number[] {
    const out: number[] = [], unk = this.id('[UNK]');
    for (const w of fold(s).toLowerCase().match(/[a-z0-9]+|[^\sa-z0-9]/g) || []) {
      let a = 0; const start = out.length;
      while (a < w.length) {
        let b = w.length, id = -1;
        for (; b > a; b--) { const v = this.vocab.get((a ? '##' : '') + w.slice(a, b)); if (v !== undefined) { id = v; break; } }
        if (id < 0) { out.length = start; out.push(unk); break; }
        out.push(id); a = b;
      }
      if (out.length >= max) { out.length = max; break; }
    }
    return out;
  }
}

const half = (h: number) => { const e = (h >> 10) & 31, m = h & 1023, s = h & 32768 ? -1 : 1; return e === 0 ? s * m * 2 ** -24 : s * (1 + m / 1024) * 2 ** (e - 15); };

class Net {
  ex: any; mem: WebAssembly.Memory; h: any; base: number; at = new Map<string, number>(); buf: ArrayBuffer; word!: { s: Uint16Array; k: Uint8Array }; pos!: Float32Array; type!: Float32Array; out = new Map<string, Float32Array>();
  constructor(ex: any, buf: ArrayBuffer) {
    this.ex = ex; this.mem = ex.memory; this.buf = buf; const n = new Uint32Array(buf, 0, 1)[0]; this.h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n)));
    const core = this.h.spec.filter((s: any) => 'nmb'.includes(s[0])).reduce((a: number, s: any) => a + s[1], 0); this.base = ex.heap();
    const need = this.base + core * 4, have = this.mem.buffer.byteLength; if (need > have) this.mem.grow(Math.ceil((need - have) / 65536));
    const F = new Float32Array(this.mem.buffer); let o = 4 + n, w = this.base / 4;
    for (const [name, size, quant] of this.h.spec) {
      const groups = Math.ceil(size / 32), bytes = quant ? groups * 2 + groups * (this.h.bits === 4 ? 16 : 32) : size * 4;
      if (name === 'word') this.word = { s: new Uint16Array(buf, o, groups), k: new Uint8Array(buf, o + groups * 2, groups * (this.h.bits === 4 ? 16 : 32)) };
      else { const t = 'nmb'.includes(name) ? F.subarray(w, w + size) : new Float32Array(size); if (quant) this.unpack(buf, o, size, t); else t.set(new Float32Array(buf.slice(o, o + size * 4))); if ('nmb'.includes(name)) w += size; else if (name === 'pos') this.pos = t; else if (name === 'type') this.type = t; else this.out.set(name, t); }
      o += bytes + (4 - bytes % 4) % 4;
    }
  }
  private unpack(buf: ArrayBuffer, o: number, size: number, t: Float32Array) {
    const g = Math.ceil(size / 32), s = new Uint16Array(buf.slice(o, o + g * 2)), four = this.h.bits === 4, k = new Uint8Array(buf, o + g * 2), k8 = new Int8Array(buf, o + g * 2);
    for (let i = 0; i < g; i++) { const f = half(s[i]); for (let j = 0; j < 32; j++) { const p = i * 32 + j; if (p >= size) return; t[p] = f * (four ? ((k[p >> 1] >> (j & 1 ? 4 : 0)) & 15) - 8 : k8[p]); } }
  }
  run(ids: number[], split = 1e9): Float32Array {
    const { H, layers, F, heads, bits } = this.h, X = new Float32Array(this.mem.buffer, this.ex.x(), ids.length * H), { s, k } = this.word;
    ids.forEach((id, r) => { const o = r * H, a = id * H, t = r >= split ? H : 0; for (let j = 0; j < H; j++) { const p = a + j; X[o + j] = half(s[p >> 5]) * (bits === 4 ? ((k[p >> 1] >> (p & 1 ? 4 : 0)) & 15) - 8 : (k[p] << 24) >> 24) + this.pos[o + j] + this.type[t + j]; } });
    this.ex.run(this.base, ids.length, layers, H, F, heads); return new Float32Array(this.mem.buffer, this.ex.x(), ids.length * H);
  }
}
const start = async (wasm: BufferSource) => (await WebAssembly.instantiate(wasm, {}) as any).instance.exports;

/** The finder: a question becomes a point; passages with a similar meaning have been placed nearby ahead of time. */
export class Finder {
  static ASK = 'Represent this sentence for searching relevant passages: ';
  net: Net; wp: WordPiece; dim: number;
  private constructor(net: Net, wp: WordPiece) { this.net = net; this.wp = wp; this.dim = net.out.get('outb')!.length; }
  static async load(wasm: BufferSource, w: ArrayBuffer, wp: WordPiece) { return new Finder(new Net(await start(wasm), w), wp); }
  embed(s: string, ask = false): Float32Array {
    const ids = [this.wp.id('[CLS]'), ...this.wp.ids((ask ? Finder.ASK : '') + s, 126), this.wp.id('[SEP]')], H = this.net.h.H, X = this.net.run(ids), W = this.net.out.get('outw')!, B = this.net.out.get('outb')!, D = this.dim, m = new Float32Array(H), v = new Float32Array(D);
    for (let r = 0; r < ids.length; r++) for (let j = 0; j < H; j++) m[j] += X[r * H + j] / ids.length;
    let n = 0; for (let d = 0; d < D; d++) { let x = B[d]; for (let j = 0; j < H; j++) x += m[j] * W[j * D + d]; v[d] = x; n += x * x; } n = Math.sqrt(n); for (let d = 0; d < D; d++) v[d] /= n; return v;
  }
}

/** The reader: looks at a question and a passage together and scores how well one answers the other. */
export class Reader {
  net: Net; wp: WordPiece;
  private constructor(net: Net, wp: WordPiece) { this.net = net; this.wp = wp; }
  static async load(wasm: BufferSource, w: ArrayBuffer, wp: WordPiece) { return new Reader(new Net(await start(wasm), w), wp); }
  score(question: string, passage: string): number {
    const q = this.wp.ids(question, 40), S = this.wp.id('[SEP]'), ids = [this.wp.id('[CLS]'), ...q, S, ...this.wp.ids(passage, 125 - q.length), S], H = this.net.h.H, X = this.net.run(ids, q.length + 2), o = this.net.out, W = o.get('poolw')!, B = o.get('poolb')!, C = o.get('cw')!;
    let s = o.get('cb')![0]; for (let d = 0; d < H; d++) { let x = B[d]; for (let j = 0; j < H; j++) x += X[j] * W[j * H + d]; s += Math.tanh(x) * C[d]; } return s;
  }
}
