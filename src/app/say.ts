import { words } from '../core/text.ts';
/** The cord's colour says who held the pen. */
export const WIRE: Record<string, string> = { A: '#0B8F6A', B: '#1F6FEB', C: '#E0245E', D: '#E0245E', X: '#23104F' };
export const PEN: Record<string, string> = { A: 'Written by them', B: 'Taken down from speech', C: 'Told to someone else', D: 'Remembered by someone else', X: 'Said under threat' };
const M = 'Jan Feb Mar Apr May June July Aug Sept Oct Nov Dec'.split(' ');
export const yearText = (y: number) => y <= 0 ? `${1 - y} BC` : y < 300 ? `AD ${y}` : String(y);
export const dateText = (d: any, short = false) => { if (Array.isArray(d)) d = { y: d[0], y2: d[1] }; const c = d.ca ? 'about ' : ''; if (d.y2 && d.y2 !== d.y) return `${yearText(d.y).replace(/ BC$/, d.y2 <= 0 ? '' : ' BC')}–${d.y2 > 1000 && String(d.y2).slice(0, 2) === String(d.y).slice(0, 2) ? String(d.y2).slice(2) : yearText(d.y2)}`; if (short || !d.m) return c + yearText(d.y); return `${d.d ? d.d + ' ' : ''}${M[d.m - 1]} ${yearText(d.y)}`; };
export const sourceOf = (d: any) => d.t.length > 74 ? d.t.slice(0, 72).replace(/\s\S*$/, '') + '…' : d.t;
export const tidy = (s: string) => s.replace(/^[“"]|[”"]$/g, '');
/** At most about forty words, cut only at a pause, with every cut shown by an ellipsis. */
export function excerpt(a: { sents: string[]; s: number; n: number }, max = 42): string {
  let t = a.sents.slice(a.s, a.s + a.n).join(' '); while (a.n > 1 && words(t) > max) { a = { ...a, n: a.n - 1 }; t = a.sents.slice(a.s, a.s + a.n).join(' '); }
  if (words(t) > max + 10) { const w = t.split(/\s+/); let k = max; for (let i = max + 6; i > max * .55; i--) if (/[,;:.!?]$|—$/.test(w[i - 1])) { k = i; break; } t = w.slice(0, k).join(' ').replace(/[,;:—-]+$/, '') + ' …'; }
  const o = (t.match(/“/g) || []).length, c = (t.match(/”/g) || []).length; if (/^“/.test(t) && o > c) t = t.slice(1); else if (/”$/.test(t) && c > o) t = t.slice(0, -1); else if (/^“[^”]*”$/.test(t)) t = t.slice(1, -1); return t;
}
