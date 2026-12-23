"""Everyone from Franklin to Scott."""
import sys, os, re, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
from pgtext import paragraphs, se_chapters
FN = lambda s: re.sub(r'\[(\d+|[A-Z])(-\d+)?\]|\{[a-zA-Z]*\d+\}|\{[A-Z]+\}|\[Pg [^\]]+\]', '', s)
NOTE = re.compile(r'^\[(Illustration|Footnote|Transcriber|\d+\])|^\* *\*|^FOOTNOTES?')
def body(P, a, b): return [FN(p) for p in P[a:b] if not NOTE.match(p)]
def idx(P, rx, lo=0, n=0): return [i for i, p in enumerate(P) if i >= lo and re.search(rx, p)][n]
def chapters(o, P, heads, end, src, kind, date_, title, ev='A', aud='public', key='c', **k):
    for n, (a, b) in enumerate(zip(heads, heads[1:] + [end])):
        T = body(P, a + 1, b); sub = None
        while T and (len(T[0].split()) < 14 and not re.search(r'[.!?]$', T[0]) or T[0].startswith('_') and '--' in T[0]): 
            sub = sub or clean(T[0]).title() if not T[0].startswith('_') else sub; T = T[1:]
        o.add(f'{key}{n+1}', kind, f'{title}, chapter {n+1}' + (f': {sub}' if sub and len(sub) < 60 else ''), date_(n) if callable(date_) else date_, T, src, ev=ev, aud=aud, **k)

def franklin():
    o = Out('franklin'); P = paragraphs(148); a = idx(P, r'^HIS AUTOBIOGRAPHY'); m = idx(P, r'^Memo\. Thus far'); c = idx(P, r'^Continuation of the Account'); e = idx(P, r'^CHIEF EVENTS')
    fourth = idx(P, r'about to begin (my )?writing at home|And having.*August, 1788|now about to write at home|August, 1788') if any('1788' in p for p in P[c:e]) else e
    o.add('a1', 'memoir', 'Autobiography, part one', date(1771, 8), body(P, a + 1, m), 'pg148', ev='A', aud='private', to='his son', place='Twyford, England')
    o.add('a2', 'memoir', 'Autobiography, part two', date(1784), body(P, c + 1, fourth), 'pg148', ev='A', aud='public', place='Passy, France')
    if fourth < e: o.add('a3', 'memoir', 'Autobiography, parts three and four', date(1788, 8), body(P, fourth, e), 'pg148', ev='A', aud='public', place='Philadelphia')
    # letters and papers printed in the Complete Works (1806)
    for pid in (48136, 48137, 48138):
        P = paragraphs(pid)
        hs = [i for i, p in enumerate(P) if re.match(r'^_?(TO |Letter|LETTER)', p) and len(p) < 160]
    P = paragraphs(43809)
    o.save(); return P

def equiano():
    o = Out('equiano'); P = paragraphs(15399); hs = [i for i, p in enumerate(P) if re.match(r'^CHAP(TER)?\.? [IVX]+\.', p) and i > 96]; chapters(o, P, hs, len(P), 'pg15399', 'memoir', date(1789), 'The Interesting Narrative'); o.save()

def seacole():
    o = Out('seacole'); P = paragraphs(23031); hs = [i for i, p in enumerate(P) if re.match(r'^CHAPTER [IVX]+\.', p) and i > 60]; chapters(o, P, hs, len(P), 'pg23031', 'memoir', date(1857), 'Wonderful Adventures'); o.save()

def douglass():
    o = Out('douglass'); P = paragraphs(23); hs = [i for i, p in enumerate(P) if re.match(r'^CHAPTER [IVX]+', p)]; chapters(o, P, hs, len(P), 'pg23', 'memoir', date(1845), 'Narrative of the Life', key='n')
    P = paragraphs(202); hs = [i for i, p in enumerate(P) if re.match(r'^CHAPTER [IVX]+\.', p) and i > 90]; ap = next((i for i, p in enumerate(P) if i > hs[-1] and re.match(r'^(LIFE AS A FREEMAN|APPENDIX|RECEPTION SPEECH)', p)), len(P))
    chapters(o, P, hs, ap, 'pg202', 'memoir', date(1855), 'My Bondage and My Freedom', key='b')
    H = [i for i, p in enumerate(P) if i >= ap and re.match(r'^(RECEPTION SPEECH|DR?\. CAMPBELL|LETTER TO HIS OLD MASTER|THE NATURE OF SLAVERY|INHUMANITY OF SLAVERY|WHAT TO THE SLAVE|THE INTERNAL SLAVE|THE SLAVERY PARTY|THE ANTI-SLAVERY)', p, re.I) and len(p) < 200]
    print([P[i][:90] for i in H])
    S = {'RECEPTION': (1846, 5, 12, 'Speech at Finsbury Chapel, London'), 'LETTER TO HIS': (1848, 9, 8, 'Open letter to his old master, Thomas Auld'), 'THE NATURE': (1850, 12, 1, 'Lecture on the nature of slavery'), 'INHUMANITY': (1850, 12, 8, 'Lecture on the inhumanity of slavery'), 'WHAT TO THE': (1852, 7, 5, 'What to the slave is the Fourth of July?'), 'THE INTERNAL': (1852, 7, 5, 'The internal slave trade (Fourth of July speech)'), 'THE SLAVERY PARTY': (1853, 5, None, 'Speech on the slavery party'), 'THE ANTI-SLAVERY': (1855, None, None, 'The anti-slavery movement')}
    for a, b in zip(H, H[1:] + [len(P)]):
        for k, v in S.items():
            if P[a].upper().startswith(k): o.add('s-' + v[3][:12], 'letter' if 'letter' in v[3] else 'speech', v[3], date(v[0], v[1], v[2]), body(P, a + 1, b), 'pg202', ev='A', aud='public')
    P = paragraphs(99); a = idx(P, r'^My Escape from Slavery$', 5); b = idx(P, r'^Reconstruction$', a); 
    o.add('escape', 'essay', 'My Escape from Slavery', date(1881, 11), body(P, a + 1, b), 'pg99', ev='A', aud='public'); o.add('recon', 'essay', 'Reconstruction', date(1866, 12), body(P, b + 1, len(P)), 'pg99', ev='A', aud='public')
    P = paragraphs(67919); H = [i for i, p in enumerate(P) if re.match(r'^(THE LABOR QUESTION|ADDRESS|.*WASHINGTON|.*DELIVERED)', p) and len(p) < 200]; print([ (i, P[i][:120]) for i in range(3, 12)]); print([(i, P[i][:80]) for i in H])
    a = idx(P, r'.', 9); o.add('three', 'speech', 'Address to a convention of colored men, Louisville', date(1883, 9, 24), body(P, 10, 86), 'pg67919', ev='A', aud='public')
    P = paragraphs(59116); o.add('lynch', 'essay', 'Why is the Negro Lynched?', date(1894), body(P, 13, idx(P, r'^FREDERICK DOUGLASS\.$', 100)), 'pg59116', ev='A', aud='public')
    P = paragraphs(31839); a = idx(P, r'^INTRODUCTION'); o.add('brown', 'speech', 'Address on John Brown', date(1881, 5, 30), body(P, a + 4, len(P)), 'pg31839', ev='A', aud='public', place="Harper's Ferry")
    o.save()

def letters(wid, pid, src, lo, hi, num=r'^\d+\.$', ylo=1700, yhi=1900, o=None, key='l', year0=None, stop=None, titl='Letter'):
    P = paragraphs(pid); a = idx(P, num); hs = [i for i, p in enumerate(P) if re.match(num, p)] + [next((i for i, p in enumerate(P) if stop and re.match(stop, p)), len(P))]
    last = year0
    for x, y in zip(hs, hs[1:]):
        B = [p for p in P[x+1:y] if not NOTE.match(p)]; to = place = d = None; T = []
        for k, p in enumerate(B):
            q = FN(p).strip()
            if len(T) == 0 and k < 5:
                m = re.match(r'^(?:TO|FOR|For|To) (.+)$', q)
                if m and len(q) < 120 and to is None: to = re.sub(r'\[.*', '', m[1]).split('--')[0].split(',')[0].strip(' .').title(); continue
                h = head_date(q, ylo, yhi, None) if len(q) < 90 else None
                if h: d = h; last = h['y']; mm = re.match(r"^_?([A-Z][A-Za-zöäü'\. ]{2,24}),", q); place = mm[1] if mm and not month(mm[1].split()[0]) else None; continue
                if len(q) < 60 and re.search(r'[,\-—:]$', q): continue
                if q.isupper() and len(q) < 80: continue
            T.append(q)
        # editor's bridging notes at the end follow the signature
        sig = next((k for k, q in enumerate(T) if re.match(r'^_?(Your|Yours|LUDWIG|L\. V|BEETHOVEN|WOLFGANG|MOZART|W\. A|BONAPARTE|N\.|NAPOLEON|MARY)', q) and len(q) < 60 and k > 0), None)
        if sig is not None:
            ps = [q for q in T[sig+1:] if re.match(r'^(P\.? ?S|N\.? ?B)', q)]; T = T[:sig] + ps
        T = [q for q in T if not (len(q) < 30 and q.isupper())]
        if not T: continue
        if d is None and last is None: continue
        o.add(f'{key}{P[x].strip(". ").replace("No ","").replace("No. ","")}', 'letter', f'{titl} to {to}' if to else titl, d or date(last, circa=True), T, src, ev='A', aud='private', to=to, place=place)

def mozart():
    o = Out('mozart'); letters('mozart', 5307, 'pg5307', 0, 0, ylo=1760, yhi=1800, o=o, year0=1769); o.save()
def beethoven():
    o = Out('beethoven'); letters('beethoven', 13065, 'pg13065', 0, 0, ylo=1780, yhi=1828, o=o, year0=1792); letters('beethoven', 13272, 'pg13272', 0, 0, ylo=1780, yhi=1828, o=o, year0=1815, key='m'); o.save()
def napoleon():
    o = Out('napoleon'); P = paragraphs(37499); st = [i for i, p in enumerate(P) if re.match(r'^No\. ?\d+\.?$', p)]
    end = next(i for i in range(st[0], len(P)) if re.match(r'^NOTES', P[i])); st = [i for i in st if i < end] + [end]; n = 0
    for x, y in zip(st, st[1:]):
        to = d = place = None; T = []
        for p in P[x+1:y]:
            q = FN(p).strip()
            if NOTE.match(p) or re.match(r'^_?(January|February|March|April|May|June|July|August|September|October|November|December) \d.*--', q): continue
            m = re.match(r'^(?:TO|To) (.+)$', q)
            if m and len(q) < 90 and not T: to = re.sub(r'^(CITIZENESS |THE EMPRESS|CITIZEN )', '', m[1]).split(',')[0].strip(' .').title() or 'Josephine'; place = None; continue
            h = head_date(q, 1795, 1815) if len(q) < 90 and not T else None
            if h: d = h; mm = re.match(r"^_?([A-Z][A-Za-z\-éè'\. ]{2,24}),", q); place = mm[1] if mm else None; continue
            if re.match(r'^(BONAPARTE|NAPOLEON|N\.)\.?$', q): break
            T.append(q)
        if d and T: n += 1; o.add(f'l{n}', 'letter', 'Letter to Josephine', d, T, 'pg37499', ev='A', aud='private', to='Josephine', place=place)
    o.save()
def vangogh():
    o = Out('vangogh'); P = paragraphs(40393); a = idx(P, r'^LETTERS TO HIS BROTHER$'); b = idx(P, r'^LETTERS TO E\. BERNARD$'); c = idx(P, r'^FURTHER LETTERS'); d = idx(P, r'^TO E\. BERNARD\.$'); f = idx(P, r'^MORE LETTERS TO HIS'); e = idx(P, r'^NOTES$', f)
    for key, x, y, to, dt in (('b1', a, b, 'his brother Theo', date(1883, y2=1886, circa=True, note='The first printing left the dates off.')), ('e1', b, c, 'the painter Émile Bernard', date(1888, circa=True, note='The first printing left the dates off.')), ('b2', c, d, 'his brother Theo', date(1888, circa=True, note='The first printing left the dates off.')), ('e2', d, f, 'the painter Émile Bernard', date(1889, circa=True, note='The first printing left the dates off.')), ('b3', f, e, 'his brother Theo', date(1889, circa=True, note='The first printing left the dates off.'))):
        o.add(key, 'letter', f'Letters to {to}', dt, [p for p in body(P, x + 1, y) if not re.match(r'^(DEAR|MY DEAR|VINCENT|Your old|Yours)', p) or len(p) > 60], 'pg40393', ev='A', aud='private', to=to)
    o.save()
def geronimo():
    o = Out('geronimo'); P = paragraphs(31318); hs = [i for i, p in enumerate(P) if re.match(r'^CHAPTER [IVXL]+$', p) and i > 168]
    chapters(o, P, hs, len(P), 'pg31318', 'memoir', date(1906, note='Told in Apache in 1905 and 1906, while he was a prisoner of war.'), "Geronimo's Story of His Life", ev='C'); o.save()
def curie():
    o = Out('curie'); P = paragraphs(69617); a = idx(P, r'^AUTOBIOGRAPHICAL NOTES', 300); b = len(P)
    hs = [i for i, p in enumerate(P) if re.match(r'^(CHAPTER [IVX]+|AUTOBIOGRAPHICAL NOTES)', p) and i >= a]; chapters(o, P, hs, b, 'pg69617', 'memoir', date(1923), 'Autobiographical Notes')
    hs = [i for i, p in enumerate(P) if re.match(r'^CHAPTER [IVX]+$', p) and 100 < i < a]; chapters(o, P, hs, a - 1, 'pg69617', 'memoir', date(1923), 'Pierre Curie', key='p')
    P = paragraphs(61622); o.add('vassar', 'speech', 'The Discovery of Radium', date(1921, 5, 14), body(P, 5, 31), 'pg61622', ev='A', aud='public', place='Vassar College, New York'); o.save()
def keller():
    o = Out('keller'); P = paragraphs(2397); e = idx(P, r'^II\. LETTERS', 100); hs = [i for i, p in enumerate(P) if re.match(r'^CHAPTER [IVXL]+$', p) and 44 < i < e]
    chapters(o, P, hs, e, 'pg2397', 'memoir', date(1903), 'The Story of My Life')
    P = paragraphs(27683); hs = [i for i, p in enumerate(P) if re.match(r'^(CHAPTER )?[IVXL]+$', p) and i > 60]; print(len(hs)); chapters(o, P, hs, idx(P, r'^A CHANT OF DARKNESS', 336), 'pg27683', 'essay', date(1908), 'The World I Live In', key='w'); o.save()
def scott():
    o = Out('scott'); P = paragraphs(11579); D = re.compile(r'^_*(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,?_* *_*,? *(' + FULL[1:-1] + r')\.?_*,? *(\d{1,2})(.*?)_*\.?--(.*)', re.S)
    cur = None; y = 1910; lm = 11; docs = []; stop = next(i for i, p in enumerate(P) if i > 2400 and p.startswith('APPENDIX'))
    for i in range(110, stop):
        p = P[i]
        if NOTE.match(p): continue
        m = D.match(p)
        if m:
            mm = month(m[1]); dd = int(m[2])
            if mm < lm - 6: y += 1
            lm = mm; cur = [date(y, mm, dd), [m[4]]]; docs.append(cur); continue
        if re.match(r'^(CHAPTER|MESSAGE TO|Message to the Public)', p): cur = None
        if p.startswith('Message to the Public') and i > 1000: cur = [date(1912, 3, circa=True), []]; docs.append(cur + ['Message to the public']); cur = docs[-1]; continue
        if cur and not p.isupper(): cur[1].append(FN(p))
    for d in docs: o.add('j{y}-{m}-{d}'.format(**{'d': 'x', **d[0]}), 'diary' if len(d) == 2 else 'letter', 'Journal' if len(d) == 2 else d[2], d[0], d[1], 'pg11579', ev='A', aud='private' if len(d) == 2 else 'public', place='Antarctica')
    o.save()
def nightingale():
    o = Out('nightingale'); P = paragraphs(17366); hs = [25]; e = idx(P, r'^APPENDIX'); 
    T = [re.sub(r'^Appendix77.*?WHAT IT IS NOT\.\s*', '', p) for p in body(P, 25, e)]; T = [p for p in T if len(p.split()) > 11 or re.search(r'[.!?]$', p) and len(p.split()) > 7]
    for k in range(0, len(T), 24): o.add(f'nn{k//24+1}', 'book', 'Notes on Nursing', date(1860), T[k:k+24], 'pg17366', ev='A', aud='public')
    P = paragraphs(49732); H = [(i, head_date(p, 1870, 1901)) for i, p in enumerate(P) if len(p) < 60 and re.search(r'18\d\d|1900', p) and i > 26 and head_date(p, 1870, 1901)]; e = idx(P, r'^\[1\]'); print(len(H))
    for (a, d), (b, _) in zip(H, H[1:] + [(e, None)]): o.add(f'a{d["y"]}', 'letter', "Address to her nurses", d, [p for p in body(P, a + 1, b) if len(p.split()) > 6], 'pg49732', ev='A', aud='public', to='the nurses of St Thomas’s Hospital')
    o.save()
def tagore():
    o = Out('tagore'); P = paragraphs(7951); H = [(i, head_date(p, 1884, 1896)) for i, p in enumerate(P) if len(p) < 60 and re.search(r'18\d\d', p) and head_date(p, 1884, 1896)]
    e = len(P); y = None
    sub = [(i, d) for i, d in H]; extra = [(i, None) for i, p in enumerate(P) if i > H[0][0] and len(p) < 60 and re.match(r'^(_?\d{1,2}(st|nd|rd|th)|[A-Z ]{4,}[,.] )', p) and not re.search(r'18\d\d', p)]
    al = sorted(sub + extra); last = None
    for (a, d), (b, _) in zip(al, al[1:] + [(e, None)]):
        if d is None: d = head_date(P[a] + f' {last}', 1884, 1896) or date(last, circa=True)
        last = d['y']; T = [p for p in body(P, a + 1, b) if len(p) > 25]
        if T: o.add(f'g{a}', 'letter', 'Letter to his niece', d, T, 'pg7951', ev='A', aud='private', to='his niece Indira', place='Bengal')
    P = paragraphs(22217); hs = [i for i, p in enumerate(P) if re.match(r'^\(\d+\)', p) and len(p) < 60]
    if len(hs) < 20: hs = [i for i, p in enumerate(P) if re.match(r'^\(?\d+\)? [A-Z]', p) and len(p) < 60] or [88]
    o.add('rem', 'memoir', 'My Reminiscences', date(1917, note='First printed in Bengali in 1912.'), body(P, 89, len(P)), 'pg22217', ev='A', aud='public')
    P = paragraphs(40766); a, b, c = idx(P, r'^NATIONALISM IN THE WEST$'), idx(P, r'^NATIONALISM IN JAPAN$'), idx(P, r'^NATIONALISM IN INDIA$')
    for x, y, t, pl in ((a, b, 'Nationalism in the West', 'United States'), (b, c, 'Nationalism in Japan', 'Japan'), (c, len(P), 'Nationalism in India', 'United States')): o.add('n-' + t[-5:], 'speech', t, date(1917 if pl != 'Japan' else 1916), body(P, x + 1, y), 'pg40766', ev='A', aud='public', place=pl)
    P = paragraphs(23136); hs = [i for i, p in enumerate(P) if re.match(r"^(THE POET'S RELIGION|THE CREATIVE IDEAL|THE RELIGION OF THE FOREST|AN INDIAN FOLK RELIGION|EAST AND WEST|THE MODERN AGE|THE SPIRIT OF FREEDOM|THE NATION|WOMAN AND HOME|AN EASTERN UNIVERSITY)$", p)]
    for a, b in zip(hs, hs[1:] + [idx(P, r'^BY RABINDRANATH TAGORE$')]): o.add('cu-' + P[a][:12].lower(), 'essay', 'Creative Unity: ' + P[a].title().replace("'S", "'s"), date(1922), [p for p in body(P, a + 1, b) if len(p) > 6], 'pg23136', ev='A', aud='public')
    o.save()
def wollstonecraft():
    o = Out('wollstonecraft')
    for f, t, ps in se_chapters('vindication'):
        if re.match(r'(chapter|introduction|dedication|the-)', f): o.add(f, 'book', f'A Vindication of the Rights of Woman: {t}', date(1792), ps, 'se-vindication', ev='A', aud='public')
    P = paragraphs(34413); hs = [i for i, p in enumerate(P) if re.match(r'^LETTER [IVXL]+$', p)] + [idx(P, r'^(THE END|FOOTNOTES|CHISWICK)', 680) if any(re.match(r'^(THE END|FOOTNOTES|CHISWICK)', p) for p in P[680:]) else len(P)]; last = 1793
    for n, (a, b) in enumerate(zip(hs, hs[1:])):
        d = head_date(P[a+1], 1792, 1797) or date(last, circa=True); last = d['y']
        o.add(f'i{n+1}', 'letter', 'Letter to Gilbert Imlay', d, [p for p in body(P, a + 2, b) if not re.match(r'^_?(Yours|MARY|\*)', p)], 'pg34413', ev='A', aud='private', to='Gilbert Imlay', note='Godwin printed these in 1798, after her death.')
    s = '\n'.join(paragraphs(3529)); parts = re.split(r'LETTER [IVXL]+\.', s)[1:]
    for n, p in enumerate(parts): o.add(f's{n+1}', 'letter', f'Letters from Sweden, Norway and Denmark, {n+1}', date(1795, circa=True), p.split('\n'), 'pg3529', ev='A', aud='public', place='Scandinavia')
    P = paragraphs(62757); a = next(i for i, p in enumerate(P) if p.startswith('SIR')); o.add('men', 'book', 'A Vindication of the Rights of Men', date(1790), body(P, a, len(P)), 'pg62757', ev='A', aud='public', to='Edmund Burke')
    P = paragraphs(67466); o.add('edu', 'book', 'Thoughts on the Education of Daughters', date(1787), [p for p in body(P, 20, len(P)) if len(p) > 40], 'pg67466', ev='A', aud='public'); o.save()
def anthony():
    o = Out('anthony'); P = paragraphs(18281); a = idx(P, r'^MISS ANTHONY--Yes, your honor, I have many'); T = []; tg = []
    for p in P[a-1:idx(P, r'^MISS ANTHONY--May it please your honor, I shall never') + 3]:
        m = re.match(r'^(MISS ANTHONY|JUDGE HUNT|The COURT|THE COURT)[-:. ]+(.*)', p, re.S); 
        if m: who = 'w' if 'ANTHONY' in m[1] else 'q'; p = m[2]
        else: who = tg[-1] if tg else 'q'
        T.append(p); tg.append(who)
    print([(t, x[:50]) for t, x in zip(tg, T)])
    o.add('trial', 'trial', 'Told to stand up for sentencing', date(1873, 6, 18), T, 'pg18281', ev='B', aud='public', place='Canandaigua, New York', asker='Judge Ward Hunt', tags=tg)
    s = [i for i, p in enumerate(P) if re.search(r'SUSAN B\. ANTHONY', p) and len(p) < 120]; print([(i, P[i][:90]) for i in s]); return o, P
WS = None
def ws(rx):
    global WS
    WS = WS or json.load(open(os.environ.get('TMH_RAW', '/home/user/scratch') + '/ws_pages.json')); return [(t, x) for t, x in WS if re.search(rx, t)]
def tesla():
    o = Out('tesla'); x = ws('^My Inventions$')[0][1]; S = re.split(r'\n\s*(?=(?:I|II|III|IV|V|VI)\. (?:My|The) )', x); S = [s for s in S if len(s) > 2000]; print([s[:50] for s in S])
    for n, s in enumerate(S): h, *r = s.split('\n'); o.add(f'i{n+1}', 'memoir', 'My Inventions: ' + re.sub(r'^[IV]+\. ', '', h), date(1919), r, 'ws-My_Inventions', ev='A', aud='public')
    x = ws('^The Problem of Increasing')[0][1]; o.add('energy', 'essay', 'The Problem of Increasing Human Energy', date(1900, 6), [p for p in x.split('\n') if len(p) > 80], 'ws-The_Problem_of_Increasing_Human_Energy', ev='A', aud='public')
    P = paragraphs(13476); o.add('lecture', 'speech', 'Experiments with Alternate Currents', date(1892, 2, 3), body(P, 12, len(P)), 'pg13476', ev='A', aud='public', place='London'); o.save()
def vivekananda():
    o = Out('vivekananda'); Y = {'Parliament': date(1893, 9), 'Karma-Yoga': date(1896), 'Raja-Yoga': date(1896), 'Jnana': date(1896), 'Practical': date(1896), 'Colombo': date(1897), 'Lectures And': date(1896, y2=1900, circa=True), 'Bhakti': date(1896)}
    for t, x in ws('Vivekananda'):
        p = t.split('/')[1:]; vol = p[0]; sec = p[1] if len(p) > 1 else ''; name = p[-1]; src = 'ws-' + t.replace(' ', '_')
        T = [q for q in x.split('\n') if len(q) > 3 and not re.match(r'^(\[|←|→|\{)', q)]
        if 'Reports' in sec or 'Interview' in sec or 'Questions' in sec: continue
        if 'Epistles' in sec:
            hd = ' '.join(T[:6]); d = head_date(hd[:260], 1888, 1902)
            if not d: continue
            T = [q for q in T if len(q) > 60]; o.add('e' + name[:30], 'letter', 'Letter', d, T, src, ev='A', aud='private'); continue
        d = next((v for k, v in Y.items() if k in sec), None)
        if not d: continue
        if 'Parliament' in sec: d = {'Response to Welcome': date(1893, 9, 11), 'Why we disagree': date(1893, 9, 15), 'Paper on Hinduism': date(1893, 9, 19), 'Address at the Final Session': date(1893, 9, 27)}.get(name, d)
        o.add(name[:40], 'speech', name, d, T, src, ev='B', aud='public', place='Chicago' if 'Parliament' in sec else None)
    o.save()
if __name__ == '__main__':
    A = 'franklin equiano seacole douglass mozart beethoven napoleon vangogh geronimo curie keller scott nightingale tagore wollstonecraft tesla vivekananda'.split()
    import traceback
    for f in (sys.argv[1:] or A):
        try: globals()[f]()
        except Exception: print('!!', f); traceback.print_exc(limit=2)
