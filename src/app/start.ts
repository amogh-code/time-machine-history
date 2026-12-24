// The start page: three small pictures that really run, one guess, and the way in.
import { Wires, giveFaces, calm } from './wires.ts'; import { Rope } from './rope.ts'; import faces from './startfaces.json';
import { $, loop, sheet, dice } from './ui.ts';
const raw = faces.map(f => Uint8Array.from(atob(f), c => c.charCodeAt(0))), one = raw[0].length, all = new Uint8Array(one * raw.length); raw.forEach((r, i) => all.set(r, i * one)); giveFaces(all);
const now = () => performance.now(); let timers: number[] = [];
const after = (f: () => void, ms: number) => { timers.push(window.setTimeout(f, ms)); if (timers.length > 200) timers = timers.slice(-80); };

// 1: the plug flies into a face, and the face comes down the wire
{ const box = $('.p1'), art = $('.art', box), at = .64, face = new Wires($<HTMLCanvasElement>('.big', art), 72), rope = new Rope($<HTMLCanvasElement>('.cord', art)); face.face(0); let who = 0;
  const lay = () => { const w = art.clientWidth, h = art.clientHeight; face.wires(Math.min(h, w * 1.27) / 4); rope.place(w, h, { x: w * at, y: -14 }, h * .16); if (calm.matches) { rope.inn = 1; rope.pull = { x: w * at, y: h * .74 }; rope.run(); } face.draw(); };
  const go = () => { const w = art.clientWidth, h = art.clientHeight; box.classList.remove('lit'); rope.inn = 0; rope.pull = null; face.light(0); rope.nudge(14); rope.run(); after(() => { who = (who + 1) % 3; }, 500); after(() => { rope.pull = { x: w * at, y: h * .7 }; rope.run(); }, 1100); after(() => { rope.inn = 1; rope.pull = { x: w * at, y: h * .74 }; rope.run(); face.face(who); face.lit = face.litTo = 1; box.classList.add('lit'); face.transmit(() => face.shake(90)); }, 1850); };
  lay(); box.classList.add('lit'); loop(box, 5600, go, lay); new ResizeObserver(lay).observe(art); box.addEventListener('pointermove', e => { const r = art.getBoundingClientRect(); face.pluck(e.clientX - r.left, e.clientY - r.top, (e as PointerEvent).movementY * 22, 3); }); }

// 2: a question goes up, the words come down through four pairs of hands
{ const box = $('.p2'), say = $('.say', box), knots = [...box.querySelectorAll('.knots i')], full = say.textContent!; say.innerHTML = full.split(' ').map(w => `<span>${w} </span>`).join(''); const spans = [...say.children];
  const end = () => { box.classList.add('asked'); knots.forEach(k => k.classList.add('at')); spans.forEach(s => s.classList.add('up')); }, go = () => { box.classList.remove('asked'); knots.forEach(k => k.classList.remove('at')); spans.forEach(s => s.classList.remove('up')); after(() => box.classList.add('asked'), 350); knots.forEach((k, i) => after(() => k.classList.add('at'), 1200 + i * 380)); spans.forEach((s, i) => after(() => s.classList.add('up'), 2800 + i * 120)); };
  end(); loop(box, 8200, go, end); }

// 3: turn the year back and the lamps go out
{ const box = $('.p3'), cvs = [...box.querySelectorAll('canvas')], from = [1431, 1597, 1825, 1921], ws = cvs.map((c, i) => { const w = new Wires(c, 34); w.face([1, 2, 3, 4][i]); return w; }), grip = $('.grip', box), label = $('b', grip); let id = 0, y = 1930;
  const set = (v: number) => { y = v; label.textContent = String(Math.round(v)); grip.style.left = (v - 1400) / 530 * 100 + '%'; ws.forEach((w, i) => { const on = v >= from[i]; if (w.litTo !== +on) { w.light(+on); w.shake(24); cvs[i].parentElement!.classList.toggle('on', on); } }); };
  const slide = (to: number, ms: number) => { cancelAnimationFrame(id); const a = y, t0 = now(); const f = () => { const t = Math.min(1, (now() - t0) / ms), k = t < .5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2; set(a + (to - a) * k); if (t < 1) id = requestAnimationFrame(f); }; f(); };
  const lay = () => { ws.forEach(w => { w.wires(Math.min(w.cv.offsetHeight, w.cv.offsetWidth * 1.27) / 2.4); w.draw(); }); }; lay(); cvs.forEach(c => c.parentElement!.classList.add('on')); set(1930); new ResizeObserver(lay).observe(box); loop(box, 7600, () => { slide(1440, 3000); after(() => slide(1930, 2300), 4300); }, () => set(1700)); }

// the guess
document.querySelectorAll<HTMLButtonElement>('.picks button').forEach(b => b.addEventListener('click', () => { const G = b.closest('.guess')!; G.classList.add('done'); G.querySelectorAll('button').forEach(x => { x.disabled = true; if (x.dataset.right) x.classList.add('right'); }); b.classList.add('mine'); $('.why', G).hidden = $('.hands', G).hidden = false; }));

// the way in: someone who has been before can go back to the person they rang
{ const read = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } }, id = read('tmh-called'), name = read('tmh-name'), a = $<HTMLAnchorElement>('.back'); if (id && name && /^[a-z]+$/.test(id)) { a.textContent = `Ring ${name} again`; a.href = 'play.html#' + id; a.hidden = false; } }
addEventListener('keydown', e => { if (e.key === 'Enter' && !(e.target as HTMLElement).closest('a,button,summary')) location.href = 'play.html'; });
const rail = document.querySelector('.three')!, dots = [...document.querySelectorAll('.dots i')]; rail.addEventListener('scroll', () => { const n = Math.round(rail.scrollLeft / Math.max(1, rail.scrollWidth - rail.clientWidth) * 2); dots.forEach((d, i) => d.classList.toggle('at', i === n)); }, { passive: true });

// the doors to the other pages
sheet($<HTMLCanvasElement>('.flat'), (g, w, h) => { g.strokeStyle = '#FFE14D'; g.lineWidth = 2; for (let y = 14; y < h; y += 13) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } });
sheet($<HTMLCanvasElement>('.cloud'), (g, w, h) => { const r = dice(11), near = [w * .62, h * .5]; for (let i = 0; i < 700; i++) { const x = r() * w, y = r() * h, d = Math.hypot(x - near[0], y - near[1]); g.fillStyle = d < 42 ? '#E0245E' : '#a48fdb'; g.beginPath(); g.arc(x, y, d < 42 ? 6 : 3.2, 0, 7); g.fill(); } });
{ const cv = $<HTMLCanvasElement>('.joan'), w = new Wires(cv, 70); w.ink = '#fff'; w.face(1); const lay = () => { if (!cv.offsetWidth) return; w.wires(Math.min(cv.offsetHeight, cv.offsetWidth * 1.27) / 6); w.draw(); }; new ResizeObserver(lay).observe(cv); $('.guess').addEventListener('click', e => { if ((e.target as HTMLElement).closest('.picks') && cv.offsetWidth) w.shake(160); }); }
