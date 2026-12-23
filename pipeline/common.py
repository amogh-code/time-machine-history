"""Shared helpers for turning source texts into dated documents."""
import re, json, os, sys, hashlib
import pgtext
MONTHS = {m: i + 1 for i, m in enumerate('january february march april may june july august september october november december'.split())}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())}); MONTHS.update({'sept': 9, 'febry': 2, 'novr': 11, 'decr': 12, 'octr': 10, 'jany': 1, 'augt': 8, 'septr': 9})
MRE = r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)\.?'

def date(y, m=None, d=None, p=None, cal='G', y2=None, m2=None, d2=None, circa=False, note=None):
    o = {'y': y}
    if m: o['m'] = m
    if d: o['d'] = d
    if y2 is not None:
        o['y2'] = y2
        if m2: o['m2'] = m2
        if d2: o['d2'] = d2
    if circa: o['ca'] = 1
    if cal != 'G': o['cal'] = cal
    if note: o['note'] = note
    return o

def month(s): return MONTHS.get(s.lower().rstrip('.'))

def jdn(y, m, d, cal='G'):
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    if cal == 'G': return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083

def weekday(y, m, d, cal='G'): return (jdn(y, m, d, cal) + 1) % 7  # 0 = Sunday

def clean(p):
    p = re.sub(r'\[(Illustration|Sidenote|Footnote|Transcriber)[^\]]*\]', ' ', p)
    p = re.sub(r'\[(\d+|[A-Z]|\*|†|‡)\]', '', p)              # footnote markers
    p = re.sub(r'\{\d+\}|\[Pg \d+\]|\[p\. ?\d+\]', '', p)      # page numbers
    p = p.replace('_', '')                                      # plain-text italics
    p = re.sub(r'(?<=\w)=(?=[\s,.;:!?])|(?<=\s)=(?=\w)', '', p)
    p = re.sub(r'\s+([,.;:!?])', r'\1', p)
    return re.sub(r'\s+', ' ', p).strip()

# paragraphs that name the witness in the third person are the editor's, not theirs
EDITOR = {'leonardo': r"Leonardo|the [Mm]aster's|MS\.|Pl\. [IVXL]+|autograph|Vasari|Uzielli|Amoretti|RAVAISSON|JORDAN|RICHTER|Codex", 'cicero': r"Cicero(?! to)|B\.C\. ?\d|Tyrrell|MSS?\.", 'beethoven': r"Beethoven's|Beethoven (was|had|wrote|here)|Schindler (says|states)|autograph", 'napoleon': r"Napoleon's|Bonaparte's|Empress's|Napoleon (was|had)|Aubenas|Ménéval|Correspondence", 'mozart': r"Mozart('s| was| had| wrote)|the father|\[Footnote", 'vangogh': r"Van Gogh's|Van Gogh’s|Van Gogh (was|had)", 'scott': r"Capt(ain|\.) Scott|Scott's", 'babur': r"Bābur's|Babur's|Babur (was|had)", 'tagore': r"Transcriber", 'curie': r"Mme\. Curie's|TRANSCRIBER"}

class Out:
    def __init__(s, wid): s.w = wid; s.docs = []; s.seen = set()
    def add(s, key, kind, title, date, paras, src, **kw):
        paras = [clean(p) for p in paras]; paras = [p for p in paras if p]
        if not paras: return None
        k = f'{s.w}/{key}'; n = 2
        while k in s.seen: k = f'{s.w}/{key}-{n}'; n += 1
        s.seen.add(k)
        d = {'id': k, 'kind': kind, 'title': title, 'date': date, 'src': src}
        d.update({a: b for a, b in kw.items() if b is not None}); d['paras'] = paras
        s.docs.append(d); return d
    def save(s):
        for d in s.docs:                                            # a translator's bridging note runs to the end of its section
            k = next((i for i, p in enumerate(d['paras']) if re.match(r"TRANSLATOR.?S NOTE", p, re.I)), None)
            if k is not None: print(f"  {d['id']}: cut {len(d['paras']) - k} paragraphs of translator's note"); d['paras'] = d['paras'][:k]
        s.docs = [d for d in s.docs if d['paras']]
        rx = EDITOR.get(s.w)
        if rx:
            n = 0
            for d in s.docs:
                if d.get('tags'): continue
                k = [p for p in d['paras'] if not re.search(rx, p)]; n += len(d['paras']) - len(k); d['paras'] = k
            s.docs = [d for d in s.docs if d['paras']]; print(f'  dropped {n} paragraphs in which the editor talks about {s.w}')
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'docs', s.w + '.jsonl')
        with open(p, 'w', encoding='utf-8') as f:
            for d in s.docs: f.write(json.dumps(d, ensure_ascii=False) + '\n')
        w = sum(len(x.split()) for d in s.docs for x in d['paras'])
        ys = [d['date']['y'] for d in s.docs]
        print(f'{s.w}: {len(s.docs)} documents, {w:,} words, {min(ys)} to {max(ys)}')

FULL = r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)'
def head_date(s, lo=1000, hi=1999, default_year=None):
    """Read a letter heading such as 'Down, January 11th [1844?].' into a date."""
    s2 = s.replace('{', '[').replace('}', ']')
    ys = [int(y) for y in re.findall(r'\b(1[0-9]\d\d)\b', s2) if lo <= int(y) <= hi]
    y = ys[-1] if ys else default_year
    if y is None: return None
    ca = bool(re.search(r'\d{4}\s*\?', s2)) or not ys
    m = re.search(r'\b' + FULL + r'\b\.?\s*,?\s*(\d{1,2})?(?:st|nd|rd|th|d)?\b(?!\d)', s2, re.I)
    mm = month(m[1]) if m else None; d = int(m[2]) if m and m[2] and 1 <= int(m[2]) <= 31 else None
    if m and not d:
        k = re.search(r'\b(\d{1,2})(?:st|nd|rd|th|d)?\s*(?:day)?\s*(?:of\s+)?' + FULL + r'\b', s2, re.I)
        if k and 1 <= int(k[1]) <= 31: d = int(k[1]); mm = month(k[2])
    return date(y, mm, d, circa=ca)

EDNOTE = re.compile(r'\((?=[A-Z\'"“])(?!I |I\'|Is |O )(?:[^()]|\([^()]*\))*\)')
def strip_ednotes(p, minwords=4):
    p = re.sub(r'\([^()]*?\b\w[^()]{0,24}/\d+[a-z]?\.(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)', '', p)      # (61/1. note)
    return EDNOTE.sub(lambda m: '' if len(m.group(0).split()) >= minwords else m.group(0), p)
