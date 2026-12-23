"""Ashoka's edicts, E. Hultzsch's 1925 translation, from the text of the two English Wikipedia articles."""
import sys, os, re; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
RAW = os.environ.get('TMH_RAW', '/home/user/scratch') + '/wp/'
o = Out('ashoka')
def wiki(t):
    t = re.sub(r'<ref[^>]*/>|<ref.*?</ref>', '', t, flags=re.S); t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t); t = re.sub(r"'{2,}|<[^>]+>", '', t)
    t = re.sub(r'\{\{[^{}]*\}\}', '', t); return t
def soft(p):                       # drop the brackets the translator put round words he supplied; the note says so
    p = re.sub(r'\((?:viz\.|lit\.)\s*[^)]*\)', '', p); p = p.replace('(viz.)', 'namely,'); return re.sub(r'\s+', ' ', re.sub(r'[()]', '', p)).strip()
for f, y, label, key in (('Major_Rock_Edicts', -256, 'Major Rock Edict', 'r'), ('Major_Pillar_Edicts', -241, 'Pillar Edict', 'p')):
    s = open(RAW + f + '.txt', encoding='utf-8').read(); seen = set()
    for m in re.finditer(r'\{\{blockquote\s*\|(.*?)\n?\|([^|]*?Translation by.*?)\n', s, re.S | re.I):
        if 'Hultzsch' not in m[2]: print('skip', m[2][:80]); continue
        n = re.search(r'(\d+)(?:st|nd|rd|th)', m[2]); name = ('Separate Edict ' if 'eparate' in m[2] else label + ' ') + (n[1] if n else str(1 + sum('Sep' in x for x in seen)))
        if name in seen: print('dup', name); continue
        seen.add(name); T = [soft(wiki(p)) for p in m[1].split('\n')]; T = [p for p in T if len(p) > 3 and 'thumb' not in p]; J = []
        for p in T:
            if J and not re.search(r'[.!?:;"]$', J[-1]): J[-1] += ' ' + p
            else: J.append(p)
        T = J
        o.add(key + name.split()[-1] + ('s' if 'Sep' in name else ''), 'edict', name + ', cut in stone', date(y, circa=True, note='Dated by the years of his reign.'), T, 'wp-' + f, ev='B', aud='public', place='Across his empire')
        print(name, len(T), sum(len(t.split()) for t in T), T[-1][-60:])
o.save()
