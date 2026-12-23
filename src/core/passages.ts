import { sentences, words } from './text.ts';
import type { Doc, Pack, Passage } from './types.ts';

const whole = (s: string) => /^["'“‘(\[—-]*[A-ZÀ-Þ0-9]/.test(s) && /[.!?…]["'”’)\]]*$/.test(s);
// One racial slur appears in a few nineteenth-century texts. Sentences with it are left out, and the page says so.
const SLUR = /\bn[i]gg[e]r/i, EDITOR = /translator's note|\bE\.? ?& ?R\b/i;
const TARGET = 55, MAX = 95;

/** Cut a witness's documents into passages of a few whole sentences. Broken sentences are left out. */
export function cut(id: string, docs: Doc[]): Pack {
  const pas: Passage[] = [], seen = new Set<string>(), heads: Pack['docs'] = [];
  docs.forEach((d, di) => {
    const { paras, tags, ...h } = d; heads.push(h); let asked = '', lead = '';
    paras.forEach((p, pi) => {
      if (/,$/.test(p) && words(p) < 9 && !tags) { lead = p + ' '; return; }        // "Sisters and Brothers of America,"
      if (lead) { p = lead + p; lead = ''; }
      const tag = tags?.[pi] || '';
      if (tag === 'q') { asked = p; return; }
      if (tag === 'n') return;
      const ss = sentences(p).filter(s => whole(s) && !SLUR.test(s) && !EDITOR.test(s)); let cur: string[] = [], n = 0;
      const flush = () => {
        if (!cur.length) return;
        const key = cur.join(' ').toLowerCase().replace(/[^a-z]+/g, '').slice(0, 90);
        if (key.length > 14 && !seen.has(key) && (n > 5 || asked)) { seen.add(key); pas.push({ doc: di, para: pi, sents: cur, ...(asked && tag === 'w' ? { asked: asked.length > 260 ? asked.slice(-260) : asked } : {}) }); }
        cur = []; n = 0;
      };
      for (const s of ss) {
        const w = words(s);
        if (n && n + w > MAX) flush();
        cur.push(s); n += w; if (n >= TARGET) flush();
      }
      flush();
    });
  });
  // join very short neighbours from the same document (diaries and letters are full of them)
  const out: Passage[] = [];
  for (const p of pas) {
    const q = out[out.length - 1], n = words(p.sents.join(' '));
    if (q && q.doc === p.doc && !p.asked && !q.asked && p.para - q.para <= 1 && n < 25 && words(q.sents.join(' ')) + n < 70) { q.sents = [...q.sents, ...p.sents]; q.para = p.para; }
    else out.push(p);
  }
  return { id, docs: heads, pas: out };
}

/** The text of a passage as the finder reads it: the question that was asked, if there was one, then the words. */
export const gist = (p: Passage) => (p.asked ? p.asked.slice(-140) + ' ' : '') + p.sents.join(' ');
