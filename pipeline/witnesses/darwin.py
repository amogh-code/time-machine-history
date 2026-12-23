import re, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
def nm(s):
    s = re.sub(r'\s+', ' ', s.strip(' .,')).title().replace("'S", "'s"); s = re.sub(r'\b([A-Z])\.(?=[A-Z])', r'\1. ', s)
    s = s.replace('Mclennan', 'McLennan').replace(' And ', ' and ').replace(' De ', ' de ').replace('Dr. ', '')
    return {'J. D. Hooker': 'Joseph Dalton Hooker', 'Asa Gray': 'Asa Gray', 'C. Lyell': 'Charles Lyell', 'T. H. Huxley': 'Thomas Henry Huxley', 'A. R. Wallace': 'Alfred Russel Wallace', 'J. S. Henslow': 'John Stevens Henslow', 'W. D. Fox': 'William Darwin Fox', 'R. W. Darwin': 'his father, Robert Darwin'}.get(s, s)
def build():
    o = Out('darwin')
    # Autobiography, written for his children
    P = pgtext.paragraphs('2010'); a = [i for i, p in enumerate(P) if p.startswith('A German Editor')][0]
    sec = 'Youth'; buf = []
    def put(sec, buf, d):
        if buf: o.add(f"autobiography-{len(o.docs)+1}", 'memoir', f'Autobiography: {sec}', d, [strip_ednotes(x) for x in buf], 'pg2010', aud='private', ev='A', note='Written for his children, not for publication.')
    when = date(1876, 8, 3)
    for p in P[a:]:
        if p.upper() == p and len(p) < 160 and re.search('[A-Z]{4}', p):
            put(sec, buf, when); buf = []; sec = {'CAM': 'Cambridge', 'FRO': 'Marriage and London', 'RES': 'Life at Down', 'MY ': 'My books', 'WRI': 'Additions of 1881'}.get(p[:3], p.title())
            if p.startswith('WRITTEN MAY'): when = date(1881, 5, 1)
            continue
        if p.startswith('['): continue
        buf.append(p)
    put(sec, buf, when)
    # Letters in Life and Letters: the editor's narrative sits in square brackets between them
    for pg in ('2087', '2088'):
        P = pgtext.paragraphs(pg); cur = None; ybook = None; br = 0
        for p in P:
            m = re.match(r'^(?:CHARLES|C\.) ?DARWIN TO (.+)$', p)
            if m:
                h = m[1]; k = re.match(r'^((?:(?:DR|MRS|MR|MISS|SIR|PROF|REV|CAPT|LORD|LADY|ST|M|JUN)\.? ?|[A-Z]\. ?|[A-Z\'’\-]+(?: |,|\.|$))+)', h)
                who = k[1] if k else h[:30]; rest = h[len(who):]
                d = head_date(rest, 1825, 1882, ybook)
                if not d: cur = None; continue
                ybook = d['y']; br = 0
                pl = re.search(r'(Down|Shrewsbury|Cambridge|Rio de Janeiro|Valparaiso|Bahia|Ilkley|Malvern|Moor Park|Gower Street|Great Marlborough|Maldonado|Monte Video|Sydney|Lima|Edinburgh|Torquay)', rest)
                cur = o.add(f"letter-{d['y']}-{d.get('m',0):02d}-{d.get('d',0):02d}", 'letter', 'Letter', d, ['x'], f'pg{pg}', aud='private', ev='A', to=nm(who), place=pl[1] if pl else None)
                cur['paras'] = []; continue
            if re.match(r"^[A-Z][A-Z\.' ]{3,40} TO [A-Z]", p) or re.match(r'^(CHAPTER|APPENDIX|INDEX)', p): cur = None; continue
            if cur is None: continue
            if p.startswith('['): br += p.count('[') - p.count(']'); cur_was = cur; cur = None if br > 0 or p.endswith(']') else cur; continue
            if p.upper() == p and len(p) > 14 and not re.search(r'\d', p) and 'DARWIN' not in p: cur = None; continue
            cur['paras'].append(clean(strip_ednotes(p)))
    # Statements on religion quoted by his son in the chapter of that name
    P = pgtext.paragraphs('2087'); r = [i for i, p in enumerate(P) if p.startswith('CHAPTER 1.VIII')][-1]
    def grab(a, b): 
        i = next(k for k in range(r, r + 60) if P[k].lstrip('"').startswith(a)); j = next(k for k in range(i, r + 60) if P[k].lstrip('"').startswith(b))
        return [strip_ednotes(x).strip('"') for x in P[i:j + 1]]
    o.add('letter-1879-fordyce', 'letter', 'Letter', date(1879), grab('What my own views may be', 'What my own'), 'pg2087', aud='private', ev='A', to='John Fordyce')
    o.add('letter-1871-11-16-abbot', 'letter', 'Letter', date(1871, 11, 16), grab('I can say with entire truth', 'Now I have never'), 'pg2087', aud='private', ev='A', to='Francis Abbot')
    o.add('letter-1873-04-02-doedes', 'letter', 'Letter', date(1873, 4, 2), grab('I am sure you will excuse', 'It is impossible to answer'), 'pg2087', aud='private', ev='A', to='a Dutch student')
    o.add('letter-1879-german-student', 'letter', 'Letter', date(1879), grab('I am much engaged', 'I am much engaged'), 'pg2087', aud='private', ev='A', to='a German student')
    o.add('autobiography-religion', 'memoir', 'Autobiography: Religious belief', date(1876, 8, 3), grab('During these two years', 'I cannot pretend to throw'), 'pg2087', aud='private', ev='A', note='The family left this part out of the main text in 1887; the editor printed it, shortened, in a chapter on religion.')
    # More Letters
    for pg in ('2739', '2740'):
        P = pgtext.paragraphs(pg); cur = None; y0 = None
        for p in P:
            m = re.match(r'^LETTER \d+[A-Z]?\. (TO|[A-Z\. \']+ TO) (.+)$', p)
            if m:
                cur = None
                if m[1] != 'TO' and not m[1].startswith(('C. DARWIN', 'CHARLES DARWIN')): continue
                k = re.match(r'^((?:(?:DR|MRS|MR|MISS|SIR|PROF|REV|CAPT|LORD|LADY|ST|M)\.? ?|[A-Z]\. ?|[A-Z\'’\-]+(?: |,|\.|$))+)(.*)$', m[2]); 
                if not k: continue
                d = head_date(k[2], 1825, 1882, y0)
                if not d: continue
                y0 = d['y']
                cur = o.add(f"letter-{d['y']}-{d.get('m',0):02d}-{d.get('d',0):02d}", 'letter', 'Letter', d, ['x'], f'pg{pg}', aud='private', ev='A', to=nm(k[1]))
                cur['paras'] = []; continue
            if re.match(r'^(LETTER|CHAPTER|\d+\.[IVX]+\.|APPENDIX|INDEX)', p): cur = None; continue
            if cur is None or re.match(r'^\((Plate|\d+/|Chapter|CHAPTER)', p): continue
            if p.startswith('{') and len(p) > 60: continue
            cur['paras'].append(clean(strip_ednotes(p.replace('{', '[').replace('}', ']'))))
    # Books
    def book(pg, key, title, d, start, stop=None, skip=r'^$'):
        P = pgtext.paragraphs(pg); hits = [i for i, p in enumerate(P) if re.match(start, p)]; i = hits[-1] if key != 'origin' else hits[1]
        ch = 'Introduction'; buf = []; n = 0
        def put():
            nonlocal n, buf
            if buf: n += 1; o.add(f'{key}-{n:02d}', 'book', f'{title}: {ch}', d, buf, f'pg{pg}', aud='public', ev='A')
            buf = []
        for p in P[i:]:
            if stop and re.match(stop, p): break
            m = re.match(r'^CHAPTER ([IVXL\d]+)\.?\s*(.*)$', p)
            if m or p in ('INTRODUCTION.', 'INTRODUCTION'):
                put(); ch = ('Chapter ' + m[1] + (', ' + re.split(r'[.—]', m[2])[0].capitalize() if m[2] else '')) if m else 'Introduction'; continue
            if len(p) < 90 and p.upper() == p: 
                if ch.startswith('Chapter') and ',' not in ch and not buf: ch += ', ' + p.title().strip(' .')
                continue
            if re.search(r'--.*--.*--.*--', p[:400]) and len(p) < 1200 and not buf: continue      # chapter summary line
            if re.search(r' ?—.*—.*—.*—.*—', p) and not buf and len(p) < 1600: continue
            buf.append(p)
        put()
    book('944', 'beagle', 'The Voyage of the Beagle', date(1845, note='second edition; the voyage was 1831 to 1836'), r'^CHAPTER I$', r'^INDEX')
    book('1228', 'origin', 'On the Origin of Species', date(1859, 11, 24), r'^INTRODUCTION\.$', r'^(GLOSSARY|INDEX)')
    book('2300', 'descent', 'The Descent of Man', date(1874, note='second edition; first published 1871'), r'^INTRODUCTION\.$', r'^(SUPPLEMENTAL NOTE|INDEX|FOOTNOTES)')
    o.docs = [d for d in o.docs if d['paras']]; o.save(); return o
if __name__ == '__main__': build()
