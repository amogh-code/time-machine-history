// A portrait made of wires. Every wire is a real string: pluck it and it swings, and a voice on the line makes it hum.
export const LINES = 104, COLS = 168; let bits: Uint8Array | null = null;
export async function loadFaces(url: string) { const r = await fetch(url); if (!r.ok) throw new Error(url); bits = new Uint8Array(await r.arrayBuffer()); }
export const giveFaces = (b: Uint8Array) => { bits = b; };
export const calm = matchMedia('(prefers-reduced-motion: reduce)');

export class Wires {
  cv: HTMLCanvasElement; g: CanvasRenderingContext2D; who = -1; L: number; W = 0; H = 0; T!: Float32Array; N = 40; u: Float32Array; v: Float32Array; ink = '#23104F'; paper = '';
  lit = 1; litTo = 1; scan = 1; scanning = 0; talk = 0; id = 0; last = 0; onScan: (() => void) | null = null;
  constructor(cv: HTMLCanvasElement, lines: number) { this.cv = cv; this.g = cv.getContext('2d')!; this.L = lines; this.u = new Float32Array(lines * this.N); this.v = new Float32Array(lines * this.N); }
  /** Use as many wires as the space can show clearly. */
  wires(n: number) { n = Math.max(20, Math.min(LINES, Math.round(n))); if (n === this.L) return; this.L = n; this.u = new Float32Array(n * this.N); this.v = new Float32Array(n * this.N); if (this.who >= 0) this.face(this.who); }
  face(i: number) {
    this.who = i; const T = this.T = new Float32Array(this.L * COLS), o = i * LINES * COLS, k = LINES / this.L;
    for (let l = 0; l < this.L; l++) for (let c = 0; c < COLS; c++) { let s = 0, n = 0; for (let q = Math.floor(l * k); q < Math.max(Math.floor(l * k) + 1, (l + 1) * k); q++) { const p = o + q * COLS + c; s += (bits![p >> 1] >> (p & 1 ? 4 : 0)) & 15; n++; } T[l * COLS + c] = s / n / 15; }
  }
  size() { const r = this.cv.getBoundingClientRect(), w = this.cv.offsetWidth || r.width, h = this.cv.offsetHeight || r.height, d = Math.min(2, devicePixelRatio || 1); if (!w || !h) return; if (this.W !== w || this.H !== h || this.cv.width !== Math.round(w * d)) { this.W = w; this.H = h; this.cv.width = Math.round(w * d); this.cv.height = Math.round(h * d); } this.g.setTransform(d, 0, 0, d, 0, 0); }
  draw() {
    this.size(); const { g, W, H, L, T, N, u } = this; if (!W || !T) return; g.clearRect(0, 0, W, H); if (this.paper) { g.fillStyle = this.paper; g.fillRect(0, 0, W, H); }
    // the face keeps its shape; the wires run on to both edges
    const fh = H, fw = Math.min(W * 1.02, fh * .8), fit = fw / .8, x0 = (W - fw) / 2, y0 = H - fit, gap = fit / L, extra = Math.max(0, Math.ceil(y0 / gap)), step = fw / COLS; g.fillStyle = this.ink; g.beginPath();
    const side = W > fw * 1.03; const min = Math.min(gap * .34, Math.max(.7, gap * .11)), cut = this.scan * (L + extra) - extra, P = COLS + 2;
    for (let l = -extra; l < L; l++) {
      if (l > cut) break; const y = y0 + (l + .5) * gap, on = l >= 0 ? this.lit * Math.min(1, (cut - l) / 5) : 0, uo = (l < 0 ? 0 : l) * N, to = l * COLS, soft = l < 0 ? .6 : 1; const top: number[] = [];
      for (let c = -1; c <= COLS; c++) { const edge = side ? Math.min(1, (c + .2) / 9, (COLS - .8 - c) / 9) : 1, x = c < 0 ? 0 : c === COLS ? W : x0 + (c + .5) * step, f = Math.max(0, Math.min(.9999, x / W)) * (N - 1), a = f | 0, b = f - a, d = (u[uo + a] * (1 - b) + u[uo + a + 1] * b) * soft, t = (min + (on && c >= 0 && c < COLS ? T[to + c] * gap * 1.04 * on * edge : 0)) / 2; if (c < 0) g.moveTo(x, y + d - t); else g.lineTo(x, y + d - t); top.push(x, y + d + t); }
      for (let i = P - 1; i >= 0; i--) g.lineTo(top[i * 2], top[i * 2 + 1]); g.closePath();
    }
    g.fill(); if (this.scan < 1) { g.fillStyle = '#fff'; g.fillRect(0, y0 + cut * gap, W, Math.max(3, gap * 1.5)); }
  }
  /** Pluck at a point given in CSS pixels, with a push up or down. */
  pluck(x: number, y: number, push: number, wide = 3) {
    if (calm.matches || !this.H) return; const fit = Math.min(this.W * 1.02, this.H * .8) / .8, gap = fit / this.L, l0 = (y - (this.H - fit)) / gap, n0 = x / this.W * (this.N - 1);
    for (let l = Math.max(0, Math.floor(l0 - wide)); l <= Math.min(this.L - 1, l0 + wide); l++) for (let n = 1; n < this.N - 1; n++) { const a = (n - n0) / 2.4, b = (l - l0) / wide; this.v[l * this.N + n] += push * Math.exp(-a * a - b * b * 1.6); } this.run();
  }
  shake(amount: number) { if (calm.matches) return; for (let l = 0; l < this.L; l++) for (let n = 1; n < this.N - 1; n++) this.v[l * this.N + n] += amount * Math.sin(n * .8 + l * .7) * (Math.random() + .3); this.run(); }
  light(on: number) { this.litTo = on; if (calm.matches) { this.lit = on; this.draw(); } else this.run(); }
  transmit(done?: () => void) { this.onScan = done || null; if (calm.matches) { this.scan = 1; this.draw(); done?.(); return; } this.scan = 0; this.scanning = 1; this.run(); }
  run() { if (!this.id) { this.last = 0; this.id = requestAnimationFrame(this.tick); } }
  tick = (now: number) => {
    const dt = Math.min(.033, this.last ? (now - this.last) / 1000 : .016); this.last = now; const { u, v, L, N } = this; let e = 0;
    if (this.scanning) { this.scan = Math.min(1, this.scan + dt / .95); if (this.scan >= 1) { this.scanning = 0; this.onScan?.(); } }
    this.lit += (this.litTo - this.lit) * Math.min(1, dt * 7);
    if (this.talk > .01) { for (let k = 0; k < 7; k++) { const l = Math.floor(L * (.45 + Math.random() * .4)), n = 6 + Math.floor(Math.random() * (N - 12)); for (let d = -3; d <= 3; d++) v[l * N + n + d] += (Math.random() - .5) * 420 * this.talk * (1 - Math.abs(d) / 4) * Math.min(1, this.H / 500 + .3); } }
    for (let s = 0; s < 3; s++) { const h = dt / 3; for (let l = 0; l < L; l++) { const o = l * N; for (let n = 1; n < N - 1; n++) { const i = o + n; v[i] += (2600 * (u[i - 1] + u[i + 1] - 2 * u[i]) - 90 * u[i] - 5.2 * v[i]) * h; } for (let n = 1; n < N - 1; n++) { u[o + n] += v[o + n] * h; } } }
    for (let i = 0; i < u.length; i += 3) e += Math.abs(u[i]) + Math.abs(v[i]) * .01;
    this.draw(); const busy = e / u.length > .006 || this.scanning || Math.abs(this.lit - this.litTo) > .004 || this.talk > .01; if (busy) this.id = requestAnimationFrame(this.tick); else { this.id = 0; u.fill(0); v.fill(0); this.lit = this.litTo; this.draw(); }
  };
  stop() { cancelAnimationFrame(this.id); this.id = 0; this.talk = 0; this.u.fill(0); this.v.fill(0); }
}
