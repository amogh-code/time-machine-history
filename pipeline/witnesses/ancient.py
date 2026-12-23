"""Socrates, Cicero, Marcus Aurelius, Murasaki, Columbus, Leonardo, Babur."""
import sys, os, re; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
from pgtext import paragraphs
FN = lambda s: re.sub(r'\[\d+(-\d+)?\]', '', s)

def socrates():
    o = Out('socrates')
    P = paragraphs(1656); a = max(i for i, p in enumerate(P) if p == 'APOLOGY')
    T = [re.sub(r'^(SOCRATES|MELETUS|MEL|SOC)[.:]\s*', '', p) for p in P[a+1:]]
    tags = ['q' if re.match(r'^(MELETUS|MEL)[.:]', p) else 'w' for p in P[a+1:]]
    o.add('apology', 'speech', 'Defence at his trial', date(-398, circa=False, note='The trial was in 399 BC. Plato wrote it down some years later.'), T, 'pg1656', ev='D', aud='public', place='Athens', tags=tags)
    for pid, key, title, y, note in ((1657, 'crito', 'In prison, talking to Crito', -398, 'Set in 399 BC. Written by Plato some years later.'),):
        P = paragraphs(pid); a = [i for i, p in enumerate(P) if p.startswith('SCENE')][-1]
        T, tg = [], []
        for p in P[a+1:]:
            m = re.match(r'^(SOCRATES|CRITO):\s*(.*)', p, re.S)
            if m: who = m[1]; p = m[2]
            T.append(p); tg.append('w' if who == 'SOCRATES' else 'q')
        o.add(key, 'dialogue', title, date(y, note=note), T, f'pg{pid}', ev='D', aud='private', place='The prison, Athens', asker='Crito', tags=tg)
    # Phaedo: the narrator reports the last day. Only sentences that quote Socrates in the first person near the end are used.
    P = paragraphs(1658); a = [i for i, p in enumerate(P) if p.startswith('PLACE OF THE NARRATION')][-1]
    T = [p for p in P[a+1:] if re.search(r'commands for us, Socrates|Only, as I have always told you|In any way that you like|dear Crito, that to use words falsely|I owe a cock to Asclepius|You, my good friend, who are experienced|I understand, he said: but I may|What is this strange outcry|Yes, Crito, and they of whom you speak|Fetch the poison|How charming the man is', p)]
    print('phaedo', len(T))
    o.add('phaedo', 'dialogue', 'The last day, as Phaedo told it', date(-398, note='Set in 399 BC. Written by Plato years later; he says he was not there.'), T, 'pg1658', ev='D', aud='private', place='The prison, Athens', tags=['w'] * len(T))
    # Symposium: Socrates' own speech (Diotima) and Euthyphro / Meno
    for pid, key, title, other in ((1642, 'euthyphro', 'Outside the court, talking to Euthyphro', 'EUTHYPHRO'), (1643, 'meno', 'Talking to Meno', 'MENO|BOY|ANYTUS')):
        P = paragraphs(pid); a = [i for i, p in enumerate(P) if re.match(r'^(SOCRATES|MENO|EUTHYPHRO):', p)][0]
        T, tg = [], []; who = None
        for p in P[a:]:
            m = re.match(r'^(SOCRATES|' + other + r'):\s*(.*)', p, re.S)
            if m: who = m[1]; p = m[2]
            T.append(p); tg.append('w' if who == 'SOCRATES' else 'q')
        o.add(key, 'dialogue', title, date(-398 if key == 'euthyphro' else -401, circa=True, note='Written by Plato some years later.'), T, f'pg{pid}', ev='D', aud='private', place='Athens', asker=other.split('|')[0].title(), tags=tg)
    o.save()

def cicero():
    o = Out('cicero'); P = paragraphs(21200); a = [i for i, p in enumerate(P) if p.startswith('I (A I, 5)')][-1]
    n = 0; i = a; H = re.compile(r'^[IVXLCD]+ \(')
    end = next((k for k in range(a, len(P)) if re.match(r'^(INDEX|APPENDIX|FOOTNOTES)', P[k])), len(P))
    heads = [k for k in range(a, end) if H.match(P[k])] + [end]
    for h, h2 in zip(heads, heads[1:]):
        B = [p for p in P[h+1:h2]]
        k = next((j for j, p in enumerate(B) if re.match(r'^(TO |FROM |[A-Z. ]+ TO )', p) and p[:12].upper() == p[:12]), None)
        if k is None or not B[k].startswith('TO '): continue
        yr = None
        for p in B[:k+5]:
            m = re.search(r'B\.\s?C\.\s*(\d\d)', p)
            if m and 'Sidenote' in p: yr = int(m[1])
        if yr: last = yr
        else: yr = last
        place = None; body = []; mm = dd = None
        for p in B[k+1:]:
            if p.startswith('[Sidenote') or p.startswith('[Footnote'): continue
            if not body and len(p) < 70 and p[:4].upper() == p[:4]:
                m = re.search(r'(?:(\d{1,2})\s+)?' + FULL + r'\b\.?(?:\s+(\d{1,2}))?', p, re.I)
                if m: mm = month(m[2]); dd = int(m[1] or m[3] or 0) or None
                place = re.sub(r'[,(].*', '', p).strip().title() or place; continue
            if re.match(r'^\* \*', p) or re.match(r'^\[\d+\]', p): continue
            body.append(FN(p))
        to = re.sub(r'\s*\(.*', '', B[k][3:]).title()
        n += 1; o.add(f'l{n}', 'letter', f'Letter to {to}', date(1 - yr, mm, dd, cal='J', circa=not mm), body, 'pg21200', ev='A', aud='private', to=to, place=place)
    for pid in (50692, 51403):
        P = paragraphs(pid); i = 0
        while i < len(P):
            if 'CICERO TO ATTICUS' not in P[i]: i += 1; continue
            j = i + 1; body = []; d = None; place = None
            while j < len(P) and 'CICERO ATTICO' not in P[j] and 'CICERO TO ATTICUS' not in P[j]:
                p = P[j]; j += 1
                if p.startswith('[Sidenote'):
                    m = re.search(r'(\d\d)[_\]]', p.replace(' ', '')) or re.search(r'(\d\d)', p[::-1])
                    y = re.findall(r'\b_?(\d\d)_?\]?', p); yr = int(y[-1]) if y else None
                    q = p.replace('_', ''); m = re.search(FULL + r'\b\.?\s*(\d{1,2})?', q)
                    if yr and 40 < yr < 55: d = date(1 - yr, month(m[1]) if m else None, int(m[2]) if m and m[2] and int(m[2]) < 32 else None, cal='J', circa=not m or '?' in q)
                    place = re.sub(r'\[Sidenote:\s*', '', q).split(',')[0].strip(); continue
                if re.match(r'^(\* \*|Page \d+|[IVXLC]+[a-z]?$)', p): continue
                w = p.split()
                if len(w) > 12 and sum(x.lower().strip(',.;') in LATIN for x in w) / len(w) > .09: continue
                body.append(FN(p))
            i = j
            if d and body and d['y'] >= -51: n += 1; o.add(f'l{n}', 'letter', 'Letter to Atticus', d, body, f'pg{pid}', ev='A', aud='private', to='Atticus', place=place)
    o.save()
LATIN = set('et in non ad ut est cum quod sed si de me ex ab te quae qui enim nihil atque sit ne ego tu quidem autem esse mihi tibi quam vel nec'.split())

def marcus():
    o = Out('marcus'); P = [q for p in paragraphs(15877) for q in ([re.sub(r'\s+[IVX]+\.$', '', p), re.search(r'([IVX]+)\.$', p)[1] + '.'] if re.search(r'[.!?+—]\s+[IVX]+\.$', p) else [p])]
    a = [i for i, p in enumerate(P) if p == 'I.'][-1]; books = []; e = next((i for i in range(a, len(P)) if P[i].startswith('INDEX')), len(P))
    R = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII']; idx = []; k = a
    for r in R:
        j = next((i for i in range(k, e) if P[i].rstrip('.') == r or re.match('^' + r + r'\. (?:\d+\. )?[A-Z]', P[i])), None); idx.append(j); k = (j or k) + 1
    idx.append(e)
    for b in range(12):
        if idx[b] is None: print('missing', b); continue
        nx = next(x for x in idx[b+1:] if x)
        T = []
        for p in ([re.sub(r'^[IVX]+\. ', '', P[idx[b]])] if len(P[idx[b]]) > 8 else []) + P[idx[b]+1:nx]:
            for part in re.split(r'(?<=\S)\s+(?=\d{1,2}\. [A-Z])', p):
                part = re.sub(r'(?:^|\s)\[[A-H]\] (?=\S)[\s\S]*$', '', part)
                part = re.sub(r'\[[A-H]\]', '', part)
                if re.search(r'[α-ω]{3}', part) and not re.match(r'^\d+\.', part): continue
                if re.match(r'^(See |Compare |This passage|This is corrupt|Antoninus here|Comp\.)', part): continue
                part = re.sub(r'^\d{1,2}\.\s+', '', part)
                if len(part.split()) > 3: T.append(part)
        o.add(f'book{b+1}', 'notebook', f'Note to himself, Book {b+1}', date(172, y2=180, circa=True, note='Written on campaign in the 170s. The order of the notes is not dated.'), T, 'pg15877', ev='A', aud='private')
    o.save()

def murasaki():
    o = Out('murasaki'); P = paragraphs(47151); a = [i for i, p in enumerate(P) if p.startswith('THE DIARY OF MURASAKI')][-1]
    e = next(i for i in range(a + 5, len(P)) if 'IZUMI SHIKIBU' in P[i] and len(P[i]) < 80 or P[i].startswith('[1] ') and i > a + 60)
    T = [FN(p) for p in P[a+2:e] if not p.startswith('[Illustration') and not re.match(r'^\[\d+\]', p) and not p.endswith('must have been like this]')]
    cut = [k for k in range(0, len(T), 14)]
    # one long diary: split where the text names a new month or day
    seg = [0] + [k for k, p in enumerate(T) if k > 3 and re.match(r'^(The (first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twel\w+|thir\w+|four\w+|fif\w+|six\w+|seven\w+|eigh\w+|nine\w+|twen\w+)[ -]|[A-Z][a-z]+(-\w+)? day)', p)] + [len(T)]
    for n, (x, y) in enumerate(zip(seg, seg[1:])):
        o.add(f'd{n+1}', 'diary', 'Diary at court', date(1008 if n < len(seg) - 6 else 1010, circa=True, note='The diary covers about 1007 to 1010.'), T[x:y], 'pg47151', ev='A', aud='private', place='The Tsuchimikado mansion, Kyoto')
    o.save()

def columbus():
    o = Out('columbus'); P = paragraphs(18571); D = re.compile(r'^_?(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,? (\d{1,2})(?:st|nd|rd|th)? (?:of )?([A-Z][a-z]+)')
    lim = next(i for i, p in enumerate(P) if p.startswith('LETTER FROM COLUMBUS TO LUIS DE SANTANGEL') and i > 1000)
    st = [i for i in range(280, lim) if D.match(P[i]) and len(P[i]) < 60]; e = next(i for i in range(st[-1], lim) if P[i].startswith('FOOTNOTES')); y = 1492
    for x, nx in zip(st, st[1:] + [e]):
        m = D.match(P[x]); mm = month(m[3]); 
        if mm is None: print('?', P[x]); continue
        if mm < 8: y = 1493
        T = [FN(p) for p in P[x+1:nx] if not p.startswith('[') and not p.startswith('FOOTNOTE')]
        o.add(f'j{y}-{mm}-{m[2]}', 'log', "Ship's journal, first voyage", date(y, mm, int(m[2]), cal='J'), T, 'pg18571', ev='C', aud='official', to='the King and Queen of Spain', place='At sea' if y == 1492 and mm < 10 else None, note='The journal is lost. This is the summary made by Bartolomé de las Casas, who copied some parts word for word.')
    def let(a, b, key, title, d, **k):
        o.add(key, 'letter', title, d, [FN(p) for p in P[a:b] if len(p.split()) > 5], 'pg18571', ev='A', **k)
    f = lambda s, n=0: [i for i, p in enumerate(P) if p.startswith(s) and i > 1000][n]
    s = f('SIR: As I know'); let(s, f('Dated the 14th') , 'santangel', 'Letter announcing the voyage', date(1493, 2, 15, cal='J'), to='Luis de Santángel', aud='public')
    s = f('MOST HIGH AND POWERFUL'); let(s, f('S. S.A.S.'), 'settle', 'Letter on settling Española', date(1493, circa=True, cal='J'), to='the King and Queen of Spain', aud='official')
    s = f('_Most virtuous Lady_'); let(s, next(i for i in range(s, len(P)) if P[i].startswith('FOOTNOTES')), 'nurse', "Letter to the prince's nurse, sent home in chains", date(1500, circa=True, cal='J'), to='Juana de Torres', aud='private')
    s = f('_Most Serene, and very'); let(s, next(i for i in range(s, len(P)) if P[i].startswith('FOOTNOTES')), 'fourth', 'Letter from Jamaica, fourth voyage', date(1503, 7, 7, cal='J'), to='the King and Queen of Spain', aud='official', place='Jamaica')
    o.save()

def leonardo():
    o = Out('leonardo'); P = paragraphs(5000); num = re.compile(r'^(\d{1,4})\.$'); want = 1; cur = None; sec = {}
    chap = None
    for i, p in enumerate(P):
        m = num.match(p)
        if m and want <= int(m[1]) <= want + 6: cur = int(m[1]); want = cur + 1; sec[cur] = []; continue
        if cur is None: continue
        if re.match(r'^_?[IVXL]+\.$', p): cur = None; continue
        if p.startswith('[Footnote') or re.match(r'^_', p): 
            if p.startswith('[Footnote'): sec[cur].append(None)
            continue
        if None in sec[cur] and not re.match(r'^[A-Z]', p): continue
        sec[cur].append(p)
    for k, v in sec.items():
        T = []
        for p in v:
            if p is None: break
            if re.search(r'\(\d{1,4}(\s?[-–]\s?\d{1,4}|[.,] ?\d+)*\)\.?$', p) and len(p) < 120: continue
            if len(p.split()) < 4: continue
            if p.isupper() and len(p) < 110: continue
            T.append(re.sub(r'\[Footnote.*', '', p))
        if not T: continue
        d = date(1482, y2=1518, circa=True, note='Leonardo rarely dated his notes.')
        title = 'Notebook'; kind = 'notebook'; aud = 'private'
        if k == 1340: d = date(1482, circa=True); title = 'Draft letter offering his services to the Duke of Milan'; kind = 'letter'
        o.add(f'n{k}', kind, f'{title}, note {k}', d, T, 'pg5000', ev='A', aud=aud)
    o.save()

def babur():
    o = Out('babur'); P = paragraphs(44608); on = False
    for i, p in enumerate(P):                     # the translator's own bridging notes are not Babur's words
        if re.search(r"^\W*(Translator.s Note|TRANSLATOR.S NOTE)", p) and 'nd of' not in p.lower(): on = True
        if on or re.match(r"^\[?\+", p): P[i] = '' if not re.match(r'^\d{3} AH', p) else p
        if re.search(r'end of translator', p, re.I) or re.match(r'^\d{3} AH', p): on = False
    Y = re.compile(r'^(\d{3}) AH\W+(.*)$'); L = [(225, 1495), (1575, 1897), (2009, 3074)]; n = 0
    for a, b in L:
        hs = [i for i in range(a, b) if Y.match(P[i])] + [b]
        for h, h2 in zip(hs, hs[1:]):
            m = Y.match(P[h]); ys = [int(y) for y in re.findall(r'\b(1[45]\d\d)\b', m[2])]
            subs = [h] + [i for i in range(h + 1, h2) if re.match(r'^[_(]*\(?_?[a-z]{1,2}\. ', P[i]) and len(P[i]) < 140] + [h2]
            for x, y in zip(subs, subs[1:]):
                sub = clean(FN(P[x])).strip('()'); sub = re.sub(r'^[a-z]+\. ', '', sub).rstrip('.') if x != h else None
                T = [re.sub(r'\((?=[A-Za-zÀ-ž\' ]{1,40}\))|(?<=\w)\)', '', FN(p)) if False else FN(p) for p in P[x+1:y] if not re.match(r'^\[|^FOOTNOTE|^\(Author', p)]
                T = [re.sub(r'_|[ḤḥĀāĪīŪūṬṭẒẓṢṣḌḍḲḳĠġ`ʿ]', lambda q: {'_':'','Ḥ':'H','ḥ':'h','Ā':'A','ā':'a','Ī':'I','ī':'i','Ū':'U','ū':'u','Ṭ':'T','ṭ':'t','Ẓ':'Z','ẓ':'z','Ṣ':'S','ṣ':'s','Ḍ':'D','ḍ':'d','Ḳ':'K','ḳ':'k','Ġ':'G','ġ':'g','`':'','ʿ':''}[q.group(0)], t) for t in T]
                if not T: continue
                n += 1; o.add(f'm{n}', 'memoir', 'Memoirs' + (f': {sub}' if sub else ''), date(ys[0], y2=ys[-1], note='Babur wrote the early years later in life; the last years read like a diary.'), T, 'pg44608', ev='A', aud='private')
    o.save()
if __name__ == '__main__':
    for f in (sys.argv[1:] or ['socrates', 'cicero', 'marcus', 'murasaki', 'columbus', 'leonardo', 'babur']): globals()[f]()
