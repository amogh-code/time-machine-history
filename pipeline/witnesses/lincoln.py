import re, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
D = re.compile(MRE + r'\s*(\d{1,2})\s?(?:st|nd|rd|th)?\s*,?\s*\[?(1[78]\d\d)\]?')
DM = re.compile(MRE + r',?\s*\[?(1[78]\d\d)\]?')
def kind(h):
    if re.search(r'TELEGRAM|DESPATCH|DISPATCH', h): return 'telegram'
    if re.search(r'PROCLAMATION|ORDER|MESSAGE|EXECUTIVE|AMNESTY|INSTRUCTIONS|MEMORANDUM|CALL FOR|PASS |PERMIT|APPROV|RECOMMENDATION|APPOINTMENT|ENDORSEMENT|INDORSEMENT', h): return 'official'
    if re.search(r'SPEECH|ADDRESS|REMARKS|REPLY|DEBATE|EULOGY|REJOINDER|RESPONSE|LECTURE|INTERVIEW|OPENING|ARGUMENT', h): return 'speech'
    if re.search(r'^(TO|LETTER|NOTE) |\bTO\b', h): return 'letter'
    return 'writing'
def build():
    global last
    o = Out('lincoln'); skipped = 0
    FIRST = {2653: 'ADDRESS TO THE PEOPLE OF SANGAMON', 2654: 'FIRST CHILD', 2655: 'SPEECH AT CHICAGO, JULY 10', 2656: 'LINCOLN AND DOUGLAS FOURTH DEBATE', 2657: 'TO SYDNEY SPRING', 2658: 'RECOMMENDATION OF NAVAL', 2659: 'TO GENERAL SCHOFIELD'}
    YEAR0 = {2653: 1832, 2654: 1843, 2655: 1858, 2656: 1858, 2657: 1858, 2658: 1862, 2659: 1863}
    for pg in range(2653, 2660):
        P = pgtext.paragraphs(pg); n = len(P)
        i = [k for k, p in enumerate(P) if p.strip().startswith(FIRST[pg])][1]   # the first hit is the contents page
        year = YEAR0[pg]; last = {}
        cur = None; head = None; when = None
        def flush():
            nonlocal cur
            cur = None
        while i < n:
            p = P[i].strip(); up = p.upper() == p and re.search(r'[A-Z]{3}', p)
            if re.fullmatch(r'1[78]\d\d\.?', p): year = int(p[:4]); i += 1; continue
            sig = re.fullmatch(r'(\(?SIGNED\)?:? ?)?(YOURS.{0,30})?A\.? ?B?\.? ?LINCOLN[.,]?|ABRAHAM LINCOLN[.,]?|L\. ?S\.|\W+', p)
            junk = re.match(r'^(EXECUTIVE MANSION|WASHINGTON|WAR DEPARTMENT|SPRINGFIELD, I|STATE OF ILL|WILLIAM H\. SEWARD|SECRETARY OF|HEADQUARTERS|MY DEAR|EDWIN|E\. ?M\. STANTON|GENTLEMEN|FELLOW|SIR|THE PRESIDENT OF THE UNITED STATES OF AMERICA|JUDGE-ADVOCATE|JOHN G|WM\. H|W\. H\. SEWARD|M\. D|WHIG COMMITTEE)', p) or p.rstrip().endswith(':') or re.match(r'^(HON\.|MAJOR-GENERAL|GENERAL|GOVERNOR|COLONEL|LIEUTENANT-GENERAL|MRS?\.|REV\.) [A-Z.\- ]+[,:]', p)
            if up and not sig and not junk and not D.match(p.title()) and len(p) < 260:
                if cur is None and head: head += ' | ' + p
                else: head = p; when = None
                cur = None
                for j in range(i, min(n, i + 5)):
                    q = P[j].strip()
                    if j > i and q.upper() == q and re.search('[A-Z]{4}', q) and P[j - 1].strip() and not D.search(q.title()): pass
                    m = D.search(q.title() if q.upper() == q else q[:220])
                    if m and 1832 <= int(m[3]) <= 1865 and (j == i or len(q) < 240 or m.start() < 90): when = when or date(int(m[3]), month(m[1]), int(m[2])); break
                if not when:
                    for j in range(i, min(n, i + 4)):
                        q = P[j].strip(); m = DM.search(q.title()[:160] if q.upper() == q else q[:120])
                        if m and 1832 <= int(m[2]) <= 1865: when = date(int(m[2]), month(m[1])); break
                if not when:
                    m = re.search(r'\b(18[3-6]\d)\b', p); when = date(int(m[1])) if m and 1832 <= int(m[1]) <= 1865 else None
                i += 1; continue
            if head is None: i += 1; continue
            if cur is None:
                if len(p) < 200 and (D.search(p) or D.search(p.title())) and not re.search(r'[a-z]{3,} [a-z]{3,} [a-z]{3,} [a-z]{3,}', p):
                    m = re.match(r'^([A-Z][A-Za-z.,\' ]{3,60}?),?\s*' + MRE, p); place = m[1].title() if m and not m[1].lower().startswith(('in ', 'on ')) else None
                    P[i] = ''; head_place = place; i += 1
                    if place: pl[0] = place
                    continue
                if re.search(r'(PRESIDENT|LINCOLN)\.?$', head) and re.search(r'\bTO (THE )?(PRESIDENT|LINCOLN|MR\. LINCOLN)', head) or re.search(r'^(GENERAL|SECRETARY|GEN\.) [A-Z. ]+ TO ', head): skipped += 1; head = None; i += 1; continue
                w = when or (dict(last) if last else date(year or 1832)); ca = when is None
                if ca: w['ca'] = 1; w.pop('d', None)
                last = {k: v for k, v in w.items() if k != 'ca'}
                hs = [h.strip(' .,') for h in head.split(' | ')]; t = hs[0] if len(hs) == 1 or len(hs[0]) > 22 else ', '.join(hs[:2]); t = re.sub(r'\s+', ' ', t).strip(' .'); k = kind(t); to = None
                m = re.search(r'\bTO (?!THE (PEOPLE|SENATE|HOUSE)|CONGRESS)(.+)$', t)
                if m and k in ('letter', 'telegram'): to = re.sub(r'[,.]? ?(' + MRE.upper() + r'|1[78]\d\d).*$', '', m[2]).title().replace('Mcc', 'McC').strip(' ,.')
                key = f"{w['y']}-{w.get('m',0):02d}-{w.get('d',0):02d}"
                tt = t.title().replace("'S", "'s").replace('Mccl', 'McCl')
                cur = o.add(key, k, tt, w, [p], f'pg{pg}', aud='private' if k == 'letter' else 'official' if k in ('official', 'telegram') else 'public', ev='B' if k == 'speech' else 'A', to=to)
            else:
                if p: cur['paras'].append(clean(p))
            i += 1
    print('letters by others skipped:', skipped); o.save(); return o
last = {}; pl = [None]
if __name__ == '__main__': build()
