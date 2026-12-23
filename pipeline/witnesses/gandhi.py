import re, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
def build():
    o = Out('gandhi')
    # Hind Swaraj: a dialogue, so the questions are already there
    P = pgtext.paragraphs('40461'); a = next(i for i, p in enumerate(P) if p.startswith('INDIAN HOME RULE CHAPTER I')); b = [i for i, p in enumerate(P) if p.startswith('APPENDICES')][-1]
    toc = {re.sub(r'[^a-z]', '', x.lower()) for x in P[53:113] if len(x) > 4}
    ch = 'The Congress and Its Officials'; paras = []; tags = []; n = 1; tag = 'q'
    def put():
        nonlocal paras, tags, n
        if paras: 
            d = o.add(f'hind-swaraj-{n:02d}', 'dialogue', f'Hind Swaraj: {ch}', date(1909, 11, 22), ['x'], 'pg40461', aud='public', ev='A', asker='the Reader (a voice Gandhi wrote himself)'); d['paras'] = paras; d['tags'] = tags; n += 1
        paras = []; tags = []
    for p in P[a + 1:b]:
        p = clean(p)
        if re.match(r'^(CHAPTER )?[IVX]+\.?$', p): continue
        m = re.match(r'^(Reader|Editor)\s*[:.]\s*(.*)$', p, re.S)
        if m: tag = 'q' if m[1] == 'Reader' else 'w'; paras.append(m[2]); tags.append(tag); continue
        k = re.sub(r'[^a-z]', '', p.lower())
        if len(p) < 90 and any(k == t or (len(k) > 8 and t.startswith(k)) for t in toc): put(); ch = clean(p).strip(' .'); continue
        if paras: paras.append(p); tags.append(tag)
    put()
    # Autobiography, serialised weekly from 1925; two volumes, 1927 and 1929
    part = None
    for f, t, ps in pgtext.se_chapters('gandhi'):
        m = re.match(r'^chapter-(\d)-(\d+)$', f)
        if m:
            v = int(m[1]); d = date(1927) if v <= 3 else date(1929)
            o.add(f'autobiography-{v}-{int(m[2]):02d}', 'memoir', 'Autobiography: ' + re.sub(r'^[IVXL]+: ', '', t), d, ps, 'se-gandhi', aud='public', ev='A')
        elif re.match(r'^(introduction|preface|farewell)', f) and ps: 
            if 'farewell' in f or 'introduction' in f: o.add(f'autobiography-{f}', 'memoir', 'Autobiography: ' + t, date(1927) if 'intro' in f else date(1929), ps, 'se-gandhi', aud='public', ev='A')
    # Short essays, 1916 and 1917
    P = pgtext.paragraphs('24461'); D = {'THIRD CLASS IN INDIAN RAILWAYS[1]': ('third-class', 'Third Class in Indian Railways', date(1917, 9, 25)), 'VERNACULARS AS MEDIA OF INSTRUCTION[2]': ('vernaculars', 'Vernaculars as Media of Instruction', date(1917)), 'SWADESHI[3]': ('swadeshi', 'Swadeshi: address to the Missionary Conference, Madras', date(1916, 2, 14)), 'AHIMSA[4]': ('ahimsa', 'Ahimsa', date(1916, 10)), 'THE MORAL BASIS OF CO-OPERATION[5]': ('moral-basis', 'The Moral Basis of Co-operation', date(1917, 9, 17)), 'NATIONAL DRESS[6]': ('dress', 'National Dress', date(1917))}
    cur = None
    for p in P:
        if p in D: k, t, d = D[p]; cur = o.add(k, 'speech' if k == 'swadeshi' else 'article', t, d, ['x'], 'pg24461', aud='public', ev='A'); cur['paras'] = []; continue
        if p.startswith('FOOTNOTE') or p.startswith('['): cur = None if p.startswith('FOOTNOTE') else cur; continue
        if cur is not None: cur['paras'].append(clean(p))
    # Freedom's Battle: Young India articles and speeches of 1920 and 1921, and the trial of 1922
    P = pgtext.paragraphs('10366'); i = next(k for k, p in enumerate(P) if p.startswith('II. THE KHILAFAT') and k > 15)
    cur = None; pend = None
    for p in P[i:]:
        h = re.match(r"^((?:[A-Z][A-Z'’\-]*|I|A|\d+)(?:[ ,\.\-:]+(?:[A-Z'’\-]+|\d+))*)\s+(?=[A-Z“\"'(\[][a-z']|I |A |\"|\[)", p); q = p
        t = None
        if p.upper() == p and len(p) < 120: pend = re.sub(r'^[IVX]+\.\s*', '', p); continue
        if h and len(h[1]) > 6: t = h[1]; q = p[h.end():].strip()
        if t is None: t = pend
        dm = [m for m in re.finditer(r'(\d{1,2})(?:st|nd|rd|th)?\s+' + FULL + r'\.?,?\s+(19(?:19|2[0-2]))|' + FULL + r'\.?\s*,?\s*(\d{1,2})?(?:st|nd|rd|th)?,?\s+(19(?:19|2[0-2]))', q)]
        d = date(1920, circa=True)
        if 'STATEMENT' in (t or '') or 'Ahmedabad on the 18th March' in q: d = date(1922, 3, 18); 
        elif dm and (dm[-1].start() > len(q) - 60 or dm[0].start() < 260):
            m = dm[0] if dm[0].start() < 260 else dm[-1]
            if m[1]: d = date(int(m[3]), month(m[2]), int(m[1]))
            else: d = date(int(m[6]), month(m[4]), int(m[5]) if m[5] else None)
        if t and (h or pend): 
            tt = t.title().replace("'S", "'s").strip(' .'); cur = o.add('fb-' + re.sub(r'[^a-z]+', '-', tt.lower()).strip('-')[:40], 'speech' if 'SPEECH' in t else 'trial' if 'STATEMENT' in t else 'article', "Freedom's Battle: " + tt, d, [q], 'pg10366', aud='public', ev='A' if 'SPEECH' not in t else 'B'); pend = None
        elif cur: cur['paras'].append(clean(q))
    # The Wheel of Fortune
    P = pgtext.paragraphs('41954'); i = [k for k, p in enumerate(P) if p == 'INDIAN ECONOMICS'][0]; j = next(k for k, p in enumerate(P) if p == 'APPENDICES' and k > i); cur = None
    for p in P[i:j]:
        if p.upper() == p and 5 < len(p) < 90 and 'GANDHI' not in p and 'SIR' not in p: t = p.title().strip(' ."'); cur = o.add('wheel-' + re.sub(r'[^a-z]+', '-', t.lower()).strip('-')[:40], 'article', 'The Wheel of Fortune: ' + t, date(1921, circa=True), ['x'], 'pg41954', aud='public', ev='A'); cur['paras'] = []; continue
        if cur is not None: cur['paras'].append(clean(p))
    o.docs = [d for d in o.docs if not re.search(r'pennington-s-letter-to|two-englishmen-reply|speech-at-madras$', d['id'])]   # written by other people
    for d in o.docs:                          # articles there are dated at the foot
        if d['src'] == 'pg41954' and d['paras']:
            m = re.search(r'(\d{1,2})(?:st|nd|rd|th)?,?\s+' + FULL + r'\.?,?\s*,?\s*(19\d\d)|' + FULL + r'\.?\s*(\d{1,2})?(?:st|nd|rd|th)?,?\s+(19\d\d)', d['paras'][-1][-80:])
            if m: d['date'] = date(int(m[3]), month(m[2]), int(m[1])) if m[1] else date(int(m[6]), month(m[4]), int(m[5]) if m[5] else None)
    # A Guide to Health: written in Gujarati for Indian Opinion, translated 1921
    P = pgtext.paragraphs('40373'); i = [k for k, p in enumerate(P) if p == 'INTRODUCTION'][-1]; cur = None; pend = None
    for p in P[i:]:
        if re.match(r'^(PART|CHAPTER|Chapter)', p) or p.upper() == p and len(p) < 80: pend = p; cur = None; continue
        if cur is None: cur = o.add(f'health-{sum(1 for d in o.docs if d["src"]=="pg40373")+1:02d}', 'book', 'A Guide to Health' + (': ' + re.sub(r'^CHAPTER [IVXL]+\.?\s*', '', pend).title() if pend else ''), date(1921, note='English translation; written earlier in Gujarati'), [p], 'pg40373', aud='public', ev='A')
        else: cur['paras'].append(clean(p))
    o.docs = [d for d in o.docs if d['paras']]; o.save(); return o
if __name__ == '__main__': build()
