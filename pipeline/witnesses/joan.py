import re, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
S = [  # opening words, date, examiner, name of the sitting
 ('_On Wednesday, February 21st', (2, 21), 'Bishop Pierre Cauchon', 'First public examination'),
 ('_Thursday, February 22nd, in', (2, 22), 'Jean Beaupère', 'Second public examination'),
 ('_Saturday, 24th February', (2, 24), 'Jean Beaupère', 'Third public examination'),
 ('_Tuesday, February 27th', (2, 27), 'Jean Beaupère', 'Fourth public examination'),
 ('_Thursday, March 1st', (3, 1), 'the judges', 'Fifth public examination'),
 ('_Saturday, March 3rd', (3, 3), 'the judges', 'Sixth public examination'),
 ('Saturday, March 10th', (3, 10), 'Jean Delafontaine', 'First private examination'),
 ('_Monday, March 12th, in the morning', (3, 12), 'Jean Delafontaine', 'Second private examination'),
 ('_The same day, Monday', (3, 12), 'Jean Delafontaine', 'Third private examination'),
 ('_Monday, March 12th, assembled', None, None, None),
 ('_Tuesday, March 13th.', (3, 13), 'Jean Delafontaine', 'Fourth private examination'),
 ('_Wednesday, March 14th', (3, 14), 'Jean Delafontaine', 'Fifth private examination'),
 ('_The same day, Wednesday', (3, 14), 'Jean Delafontaine', 'Sixth private examination'),
 ('_The following Thursday, March 15th', (3, 15), 'Jean Delafontaine', 'Seventh private examination'),
 ('_The following Saturday, March 17th', (3, 17), 'Jean Delafontaine', 'Eighth and ninth private examinations'),
 ('_Meeting at the Bishop’s house of the Doctors', None, None, None),
 ('_On the following Saturday, March 24th', (3, 24), 'the judges', 'Reading of the register'),
 ('_Palm Sunday, 25th', (3, 25), 'Bishop Pierre Cauchon', 'Palm Sunday, in prison'),
 ('_Monday after Palm Sunday', None, None, None),
 ('_The next day, Tuesday after Palm', (3, 27), 'the judges', 'The seventy articles'),
 ('_And the following Saturday, the last day', (3, 31), 'Bishop Pierre Cauchon', 'Easter Eve, in prison'),
 ('_The Monday, Tuesday, and Wednesday after Easter', None, None, None),
 ('_Wednesday, 18th day of April', (4, 18), 'Bishop Pierre Cauchon', 'The private exhortation'),
 ('_Wednesday, the 2nd day of May', (5, 2), 'the judges', 'The public admonition'),
 ('_Wednesday, May 9th', (5, 9), 'the judges', 'Before the instruments of torture'),
 ('_Saturday, May 12th', None, None, None),
 ('_Wednesday, May 23rd', (5, 23), 'Pierre Maurice', 'The last admonition'),
 ('_On Thursday after Whitsuntide', (5, 24), 'Guillaume Erard', 'The abjuration at Saint-Ouen'),
 ('_Abjuration._', (5, 24), None, 'The abjuration she was made to sign'),
 ('_Exhortation made to Jeanne', None, None, None),
 ('_Here ends the First Part', None, None, None),
 ('_Monday, May 28th', (5, 28), 'Bishop Pierre Cauchon', 'The relapse'),
 ('_The next day, Tuesday, May 29th', None, None, None),
 ('_On the following day, Wednesday, 30th', (5, 30), 'the judges', 'The last morning'),
 ('_Wednesday, May 30th, towards', (5, 30), 'the judges', 'The last morning'),
 ('SUBSEQUENT EXAMINATIONS', None, None, None)]
ANS = re.compile(r'\b(she (answered|replied|added|said)|answered|Jeanne (answered|replied|said)|I answered)\b')
ASK = re.compile(r'\b(We (did )?(then )?(said|say|asked)|said We|We answered|said the Bishop|asked her|did We say)\b')
def build():
    o = Out('joan'); P = pgtext.paragraphs('57389')
    i0 = next(i for i, p in enumerate(P) if p.startswith('_On Wednesday, February 21st')); cur = None; exp = None; letters = {}
    i = i0
    while i < len(P):
        p = P[i]
        hit = next((s for s in S if p.startswith(s[0])), None)
        if hit:
            if hit[0].startswith('SUBSEQUENT'): break
            cur = None
            if hit[1]:
                m, d = hit[1]
                cur = o.add(f'1431-{m:02d}-{d:02d}', 'trial', hit[3], date(1431, m, d, cal='J'), ['x'], 'pg57389', aud='official', ev='B', asker=hit[2], place='Rouen')
                cur['paras'] = []; cur['tags'] = []
            exp = 'w' if hit[0] == '_Abjuration._' else 'q'; i += 1; continue
        if p.startswith('[Illustration') or p.endswith(' ]') or re.match(r'^(FOOTNOTES|\[?\d+\]?$)', p): i += 1; continue
        if re.match(r'^(FOOTNOTES|1\. |\[1\])', p) and cur is None: pass
        # the two letters read out in court
        if p.startswith('“_Jhesus Maria._'):
            j = i + 1; body = []
            while not P[j].startswith('“Do you know this') and not P[j].startswith('Then the Enquiry'): body.append(P[j].strip('“”')); j += 1
            letters[len(letters)] = body; i = j; continue
        if cur is None or p.startswith('“My very dear Lady') or p.startswith('“Yours in all things') or p.startswith('Jeanne’s Reply') or p.startswith('At this juncture') or p.startswith('Here a letter was read') or p.startswith('* * *'): i += 1; continue
        q = p.startswith('“') or re.search(r'“[^”]{12,}', p)
        if not q:
            cur['paras'].append(clean(p)); cur['tags'].append('n')
            if ANS.search(p[-90:]): exp = 'w'
            elif ASK.search(p[-90:]) or p.endswith(':'): exp = 'q'
            else: exp = 'q'
            i += 1; continue
        t = clean(p); tag = exp
        openq = cur['paras'] and cur['tags'][-1] in 'qw' and cur['paras'][-1].startswith('“') and '”' not in cur['paras'][-1][-6:] and p.startswith('“')
        ends_q = bool(re.search(r'\?[”’]*\s*$', t))
        head = t[:t.find('“') + 1] if not t.startswith('“') else ''
        said = re.sub(r'“[^”]*”?', ' ', t)
        if ANS.search(said) and not re.search(r'We (did )?(then )?say to her', said): tag = 'w'
        elif ASK.search(said): tag = 'q'
        elif ends_q and exp != 'w': tag = 'q'
        elif ends_q and exp == 'w' and len(t) < 120 and not re.search(r'\b(I|my|me)\b', t): tag = 'q'
        if openq: tag = cur['tags'][-1]
        cur['paras'].append(t); cur['tags'].append(tag)
        exp = 'w' if tag == 'q' else 'q'
        i += 1
    L = [('1429-08-22', 'To the Count of Armagnac', date(1429, 8, 22, cal='J'), 'Compiègne'), ('1429-03-22', 'To the King of England and the Duke of Bedford', date(1429, 3, 22, cal='J'), 'Poitiers')]
    for k, (key, title, d, pl) in enumerate(L):
        if k in letters: o.add(key, 'letter', title, d, letters[k], 'pg57389', aud='public' if k else 'private', ev='B', to=title[3:], place=pl, note='Dictated; she could not write. Read back to her in court on 1 March 1431, where she disputed some of the wording.')
    # read by hand: she answered these questions with a question, and once her answer runs on after a pause
    HERS = ('“Are there two of them?', '“Why should she speak English', '“Do you think God has not wherewithal', '“I went without hindrance to the King')
    for d in o.docs:
        for i, p in enumerate(d['paras']):
            if p.startswith(HERS): d['tags'][i] = 'w'
    for d in o.docs:
        if d['id'].endswith('05-24-2'):                       # the recantation she was given to sign
            k = [i for i, p in enumerate(d['paras']) if p.startswith('“')]
            d['paras'] = [d['paras'][i] for i in k]; d['tags'] = ['w'] * len(k); d['ev'] = 'X'
            d['note'] = 'A prepared text, signed on the scaffold under threat of burning. Four days later she took it back.'
    o.docs = [d for d in o.docs if d['paras'] and ('tags' not in d or 'w' in d['tags']) and '05-30' not in d['id']]; o.docs.sort(key=lambda d: (d['date']['y'], d['date'].get('m', 0), d['date'].get('d', 0)))
    o.save(); return o
if __name__ == '__main__': build()
