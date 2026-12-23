import re, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
def q(p): return re.sub(r'^[“"]|[”"]\s*(\[\d+\])?\s*$', '', clean(p).strip())
def build():
    o = Out('galileo'); P = pgtext.paragraphs('46036')
    i = next(k for k, p in enumerate(P) if p.startswith('IN the present small treatise')); j = next(k for k, p in enumerate(P) if p.startswith('A PART OF THE PREFACE TO KEPLER'))
    side = 'Introduction'; buf = []; n = 0
    def put():
        nonlocal buf, n
        if buf: n += 1; o.add(f'sidereal-messenger-{n:02d}', 'book', f'The Sidereal Messenger: {side}', date(1610, 3, 13), buf, 'pg46036', aud='public', ev='A', place='Padua'); buf = []
    for p in P[i:j]:
        if re.match(r'^\[\d+\]', p) or p.startswith('_Original Config') or p.startswith('[Illustration') or p.endswith(' ]'): continue
        m = re.match(r'^\[Sidenote:\s*(.*?)\.?\]$', p)
        if m: put(); side = m[1]; continue
        p = re.sub(r'\[Sidenote:[^\]]*\]', '', p); buf.append(p)
    put()
    G = pgtext.paragraphs('60215')
    def at(s, a=0): return next(k for k in range(a, len(G)) if s in G[k][:160])
    L = [('1597-08-04-kepler', 'Johannes Kepler', date(1597, 8, 4), 'I count myself happy, in the search after truth', 1, 'Padua'),
         ('1609-landucci', 'Benedetto Landucci, his brother-in-law', date(1609), 'You must know then that about two months ago', 1, 'Venice'),
         ('1610-05-07-vinta', 'Belisario Vinta, secretary to the Grand Duke', date(1610, 5, 7), 'The works which I have to finish are chiefly', 1, 'Padua'),
         ('1610-08-19-kepler', 'Johannes Kepler', date(1610, 8, 19), 'You are the first and almost the only person', 1, 'Padua'),
         ('1616-picchena', 'Curzio Picchena', date(1616), 'My business is far more difficult', 1, 'Rome'),
         ('1616-02-06-picchena', 'Curzio Picchena', date(1616, 2, 6), 'My business, so far as it concerns myself', 1, 'Rome'),
         ('1618-05-leopold', 'Archduke Leopold of Austria', date(1618, 5), 'With this I send a treatise on the causes of the tides', 1, 'Florence'),
         ('1633-01-diodati', 'Elia Diodati', date(1633, 1), 'I am sorry that the two books of Morin', 2, 'Florence'),
         ('1633-04-23-bocchineri', 'Geri Bocchineri', date(1633, 4, 23), 'I am writing in bed, to which I have been confined', 1, 'Rome'),
         ('1634-04-27-bocchineri', 'Geri Bocchineri', date(1634, 4, 27), 'I am going to write to you about my health', 1, 'Arcetri'),
         ('1634-07-25-diodati', 'Elia Diodati', date(1634, 7, 25), 'I hope that when you hear of my past and present misfortune', 1, 'Arcetri'),
         ('1635-02-21-peiresc', 'Nicolas de Peiresc', date(1635, 2, 21), 'As I have said, I do not hope for any amelioration', 1, 'Arcetri'),
         ('1636-07-26-micanzio', 'Fulgenzio Micanzio', date(1636, 7, 26), 'I hear from Rome that his Eminence Cardinal Antonio', 1, 'Arcetri'),
         ('1638-01-02-diodati', 'Elia Diodati', date(1638, 1, 2), 'In reply to your very acceptable letter of 20th November', 1, 'Arcetri'),
         ('1638-08-14-diodati', 'Elia Diodati', date(1638, 8, 14), 'As ill luck would have it, the Holy Office', 1, 'Florence')]
    for key, to, d, s, k, pl in L:
        i = at(s); o.add('letter-' + key, 'letter', 'Letter', d, [q(x) for x in G[i:i + k]], 'pg60215', aud='private', ev='A', to=to, place=pl)
    # The four hearings of 1633, printed by von Gebler from the Vatican manuscript
    def hearing(key, title, d, items, note=None):
        x = o.add(key, 'trial', title, d, ['x'], 'pg60215', aud='official', ev='B', asker='the Inquisitor', place='Rome', note=note)
        x['paras'] = [q(p) for _, p in items]; x['tags'] = [t for t, _ in items]
    a = at('The Inquisitor asked whether he came'); items = []
    m = re.match(r'^(.*?\?)\s*[“"]?(.*)$', re.sub(r'^', '', G[a]), re.S); s0 = G[a]
    k = s0.find('“'); items += [('q', s0[:k]), ('w', re.sub(r'\[\d+\]', '', s0[k:]))]
    for p in G[a + 1: at('The Inquisitor now asks to be informed whether', a) + 2]:
        c = clean(p)
        if c.startswith('Galileo: '): items.append(('w', c[9:]))
        elif c.startswith('Inquisitor: '): items.append(('q', c[12:]))
        elif c.startswith(('Galileo was now requested', 'The Inquisitor now')) : items.append(('q', c))
    hearing('trial-1633-04-12', 'First hearing before the Inquisition', date(1633, 4, 12), items)
    a = at('In the course of some days’ continuous'); b = at('And in confirmation of my assertion', a)
    hearing('trial-1633-04-30', 'Second hearing before the Inquisition', date(1633, 4, 30), [('q', 'Asked to state what he had to say.')] + [('w', p) for p in (G[a:a + 2] + [G[b]]) if p.startswith('“') or p.startswith('This is what it occurs')], 'He asked to be heard a second time, after the Commissary had spoken to him privately.')
    a = at('When asked if I had signified'); hearing('trial-1633-05-10', 'Written defence handed to the Inquisition', date(1633, 5, 10), [('w', p) for p in G[a:a + 3]])
    a = at('Interrogated whether he holds or has held'); items = []
    for p in G[a:a + 6]:
        c = clean(p); items.append(('w', re.sub(r'^He answered: ', '', c)) if c.startswith('He answered') else ('q', c))
    hearing('trial-1633-06-21', 'Fourth hearing, under threat of torture', date(1633, 6, 21), items, 'He was questioned under a formal threat of torture. What he says here contradicts his own earlier letters.')
    a = at('I, Galileo Galilei, son of the late Vincenzo'); b = at('I, Galileo Galilei, have abjured', a)
    o.add('trial-1633-06-22', 'trial', 'The abjuration he was made to read', date(1633, 6, 22), [q(p) for p in G[a:b + 1]], 'pg60215', aud='official', ev='X', place='Rome', note='A text prepared by the Inquisition, read aloud on his knees after he was sentenced.')
    o.docs.sort(key=lambda d: (d['date']['y'], d['date'].get('m', 0), d['date'].get('d', 0))); o.save(); return o
if __name__ == '__main__': build()
