import re, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
VOL = {1660: 4125, 1661: 4131, 1662: 4138, 1663: 4145, 1664: 4153, 1665: 4162, 1666: 4171, 1667: 4184, 1668: 4195, 1669: 4199}
HEAD = re.compile(r'^\s*(JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER)\s+(\d{4})(?:-(\d{2,4}))?\.?\s*$')
DAY = re.compile(r'^\s*(?:(?:Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.? )?(\d{1,2})\s?(?:st|nd|rd|th|d)\b\.?')
def notes(p):
    # editor's bracketed notes go; one- or two-word insertions stay, still in brackets
    p = re.sub(r'[—-]*\[(?=[^\]]*(?:[A-Z][^\]]* |\w+ \w+ \w+ \w+))[^\[\]]*(?:\[[^\]]*\][^\[\]]*)*\][—-]*', ' ', p)
    return p
def build():
    o = Out('pepys'); bad = []
    for y, pg in VOL.items():
        P = pgtext.paragraphs(pg); starts = [i for i, p in enumerate(P) if HEAD.match(p)]
        first = [i for i in starts if month(HEAD.match(P[i])[1]) == 1][-1]
        mon = None; cur = None; last = 0
        for p in P[first:]:
            h = HEAD.match(p)
            if h: mon = month(h[1]); cur = None; last = 0; continue
            if re.match(r'^\s*(END OF THE DIARY|DIARY OF SAMUEL PEPYS|ETEXT EDITOR|H\. R\. W)', p): cur = None; mon = None; continue
            if mon is None: continue
            m = DAY.match(p)
            if m and last < int(m[1]) <= 31:
                d = int(m[1]); last = d
                rest = p
                cur = o.add(f'{y}-{mon:02d}-{d:02d}', 'diary', 'Diary entry', date(y, mon, d, cal='J'), [notes(rest)], f'pg{pg}', aud='private', ev='A')
                if re.search(r"^.{0,30}\(?Lord'?s day", p) and weekday(y, mon, d, 'J') != 0: bad.append((y, mon, d))
            elif cur: cur['paras'].append(clean(notes(p)))
    sundays = sum(1 for d in o.docs if re.search(r"^.{0,30}Lord'?s day", d['paras'][0]))
    print('Lord\'s days:', sundays, 'not on a Sunday:', bad)
    o.save(); return o
if __name__ == '__main__': build()
