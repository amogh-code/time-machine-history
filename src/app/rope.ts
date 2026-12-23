// The cord: a chain of points that falls, swings and pulls, with a plug on the end.
import { calm } from './wires.ts';
export interface P { x: number; y: number }
export class Rope {
  cv: HTMLCanvasElement; g: CanvasRenderingContext2D; n = 22; x: Float32Array; y: Float32Array; px: Float32Array; py: Float32Array; seg = 20; top: P = { x: 0, y: 0 }; hold: P | null = null; pull: P | null = null; rest: P | null = null; vx = 0; vy = 0; W = 0; H = 0; id = 0; last = 0; still = 0;
  inn = 0; home = 300; onMove: (p: P) => void = () => {}; colour = '#E0245E'; ink = '#23104F'; hidden = false; reel = 1;
  constructor(cv: HTMLCanvasElement) { this.cv = cv; this.g = cv.getContext('2d')!; const n = this.n; this.x = new Float32Array(n); this.y = new Float32Array(n); this.px = new Float32Array(n); this.py = new Float32Array(n); }
  place(w: number, h: number, top: P, length: number, rest: P | null = null) {
    this.rest = rest;
    const d = Math.min(2, devicePixelRatio || 1); this.W = w; this.H = h; this.cv.width = w * d; this.cv.height = h * d; this.g.setTransform(d, 0, 0, d, 0, 0); this.top = top; this.home = length; this.seg = length / (this.n - 1);
    for (let i = 0; i < this.n; i++) { this.x[i] = this.px[i] = top.x + Math.sin(i / 5) * 3; this.y[i] = this.py[i] = rest ? top.y + (rest.y - top.y) * i / (this.n - 1) : top.y + i * this.seg; } this.run();
  }
  end(): P { return { x: this.x[this.n - 1], y: this.y[this.n - 1] }; }
  nudge(vx: number) { if (calm.matches) return; for (let i = 1; i < this.n; i++) this.px[i] -= vx * i / this.n; this.run(); }
  run() { this.still = 0; if (!this.id) { this.last = 0; this.id = requestAnimationFrame(this.tick); } }
  tick = (now: number) => {
    const dt = Math.min(.033, this.last ? (now - this.last) / 1000 : .016), n = this.n, e = n - 1; this.last = now; const { x, y, px, py } = this;
    const goal = this.hold || this.pull || this.rest; // a held plug lags a little, a flying plug springs to its jack
    let want = this.home; if (goal) want = Math.max(this.home * .7, Math.hypot(goal.x - this.top.x, goal.y - this.top.y) * 1.07 + 24); this.seg += (want / e - this.seg) * Math.min(1, dt * 9);
    if (calm.matches) { const g = goal || { x: this.top.x, y: this.top.y + this.home }; for (let i = 0; i < n; i++) { const t = i / e; x[i] = px[i] = this.top.x + (g.x - this.top.x) * t; y[i] = py[i] = this.top.y + (g.y - this.top.y) * t + Math.sin(t * Math.PI) * (goal ? 30 : 0); } this.draw(); this.onMove(this.end()); this.id = 0; return; }
    for (let i = 1; i < n; i++) { const vx = (x[i] - px[i]) * .985, vy = (y[i] - py[i]) * .985; px[i] = x[i]; py[i] = y[i]; x[i] += vx; y[i] += vy + (i === e ? 3400 : 2300) * dt * dt; }
    if (goal) { const s = this.hold ? 620 : 190, c = this.hold ? 34 : 19, sub = 4; let gx = px[e], gy = py[e]; for (let k = 0; k < sub; k++) { this.vx += ((goal.x - gx) * s - this.vx * c) * dt / sub; this.vy += ((goal.y - gy) * s - this.vy * c) * dt / sub; gx += this.vx * dt / sub; gy += this.vy * dt / sub; } x[e] = gx; y[e] = gy; } else { this.vx = (x[e] - px[e]) / dt; this.vy = (y[e] - py[e]) / dt; }
    for (let k = 0; k < 26; k++) { x[0] = this.top.x; y[0] = this.top.y; for (let i = 0; i < e; i++) { const dx = x[i + 1] - x[i], dy = y[i + 1] - y[i], d = Math.hypot(dx, dy) || 1e-4, f = (d - this.seg) / d; const a = i === 0 ? 0 : .5, b = i + 1 === e ? (goal ? 0 : .22) : .5, t = a + b || 1; x[i] += dx * f * (a / t) * (a ? 1 : 0); y[i] += dy * f * (a / t) * (a ? 1 : 0); x[i + 1] -= dx * f * (b / t); y[i + 1] -= dy * f * (b / t); } }
    let m = 0; for (let i = 1; i < n; i++) m += Math.abs(x[i] - px[i]) + Math.abs(y[i] - py[i]); this.still = m / n < .05 && !this.hold ? this.still + 1 : 0;
    this.draw(); this.onMove(this.end()); if (this.still < 50) this.id = requestAnimationFrame(this.tick); else this.id = 0;
  };
  draw() {
    const { g, x, y, n } = this, e = n - 1; g.clearRect(0, 0, this.W, this.H); if (this.hidden) return; const line = () => { g.beginPath(); g.moveTo(x[0], y[0]); for (let i = 1; i < e; i++) g.quadraticCurveTo(x[i], y[i], (x[i] + x[i + 1]) / 2, (y[i] + y[i + 1]) / 2); g.lineTo(x[e], y[e]); };
    g.lineCap = g.lineJoin = 'round'; line(); g.strokeStyle = this.ink; g.lineWidth = 15; g.stroke(); line(); g.strokeStyle = this.colour; g.lineWidth = 10; g.stroke(); line(); g.strokeStyle = '#ffffff66'; g.lineWidth = 3; g.setLineDash([7, 9]); g.stroke(); g.setLineDash([]);
    const a = Math.atan2(y[e] - y[e - 3], x[e] - x[e - 3]) - Math.PI / 2, s = this.inn; g.save(); g.translate(x[e], y[e]);
    if (s > .5) { g.fillStyle = this.ink; g.beginPath(); g.arc(0, 0, 25, 0, 7); g.fill(); g.fillStyle = this.colour; g.beginPath(); g.arc(0, 0, 19, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(-6, -7, 4, 0, 7); g.fill(); }
    else { g.rotate(a); g.lineWidth = 3; g.strokeStyle = this.ink; g.fillStyle = '#FFE14D'; g.beginPath(); g.roundRect(-6, 42, 12, 30, 5); g.fill(); g.stroke(); g.beginPath(); g.arc(0, 74, 9, 0, 7); g.fill(); g.stroke(); g.fillStyle = this.colour; g.beginPath(); g.roundRect(-16, -14, 32, 58, 9); g.fill(); g.stroke(); g.strokeStyle = '#ffffffaa'; g.beginPath(); g.moveTo(-6, 0); g.lineTo(-6, 28); g.moveTo(4, 0); g.lineTo(4, 28); g.stroke(); }
    g.restore();
  }
}
