// Small things every page around the switchboard uses.
import { Wires, loadFaces, calm } from './wires.ts';
export const $ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document) => r.querySelector(s) as unknown as T;
export const el = (t: string, c = '', x = '') => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; };
export const num = (n: number) => Math.round(n).toLocaleString('en');
/** The shared data. Asks again when the network comes back, so a slow start never leaves a dead page. */
export async function board(): Promise<any> { for (let wait = 800; ; wait = Math.min(8000, wait * 2)) { try { const r = await fetch('data/board.json'); if (!r.ok) throw 0; const [b] = await Promise.all([r.json(), loadFaces('data/portraits.bin')]); return b; } catch { await new Promise(r => setTimeout(r, wait)); } } }
/** A face you can pluck, kept as many wires as its box can show. */
export function portrait(cv: HTMLCanvasElement, per = 4.2) { const w = new Wires(cv, 60), fit = () => { w.wires(Math.min(cv.offsetHeight, cv.offsetWidth * 1.27) / per); w.draw(); }; new ResizeObserver(fit).observe(cv); let ly = 0; cv.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(), y = e.clientY - r.top; if (Math.abs(y - ly) < 60) w.pluck(e.clientX - r.left, y, Math.max(-420, Math.min(420, (y - ly) * 26)), 3); ly = y; }); return Object.assign(w, { fit }); }
/** Run a loop only while its picture is on screen. */
export function loop(at: Element, every: number, go: () => void, end: () => void) { let id = 0; new IntersectionObserver(e => { const on = e[e.length - 1].isIntersecting; if (calm.matches) { end(); return; } if (on && !id) { go(); id = window.setInterval(go, every); } else if (!on && id) { clearInterval(id); id = 0; } }, { threshold: .3 }).observe(at); }
export const seen = (at: Element, f: () => void, part = .3) => { new IntersectionObserver((e, io) => { if (e.some(x => x.isIntersecting)) { io.disconnect(); f(); } }, { threshold: part }).observe(at); };
/** A canvas sized to its box, redrawn when the box changes. */
export function sheet(cv: HTMLCanvasElement, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void) { const g = cv.getContext('2d')!, go = () => { const d = Math.min(2, devicePixelRatio || 1), w = cv.offsetWidth, h = cv.offsetHeight; if (!w || !h) return; if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); } g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); draw(g, w, h); }; new ResizeObserver(go).observe(cv); go(); return go; }
/** The same dots every time. */
export const dice = (s: number) => () => (s = s * 16807 % 2147483647) / 2147483647;
