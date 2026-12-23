"""Load a Project Gutenberg text and undo whatever line wrapping it arrived with."""
import os, re
HERE = os.environ.get('TMH_RAW', '/home/user/scratch')
TERM = '.!?:;"”’)]*_—-'

def raw(pgid):
    for d in ('pgm', 'pg'):
        p = f'{HERE}/{d}/{pgid}.txt'
        if os.path.exists(p):
            return open(p, encoding='utf-8', newline='').read().lstrip('\ufeff').replace('\r\n', '\n').replace('\r', '\n')
    raise FileNotFoundError(pgid)

def strip_boilerplate(s):
    m = re.search(r'\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*', s, re.S)
    if m: s = s[m.end():]
    m = re.search(r'\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG|End of (the )?Project Gutenberg', s)
    if m: s = s[:m.start()]
    return s

def paragraphs(pgid, keep_indent=False):
    s = strip_boilerplate(raw(pgid))
    s = re.sub(r'[ \t\u00a0]+\n', '\n', s)
    # which newline run lengths fall in the middle of a sentence?
    runs = {}
    for m in re.finditer(r'(\S)(\n+)[ \t]*(\S)', s):
        k = min(len(m.group(2)), 6); a, b = m.group(1), m.group(3)
        t = runs.setdefault(k, [0, 0]); t[0] += 1
        if a not in TERM and b.islower(): t[1] += 1
    wrap = {k for k, (n, c) in runs.items() if c / n > 0.45 and n > 20}
    if not wrap: wrap = {1}
    out, cur = [], ''
    pos = 0
    for m in re.finditer(r'\n+', s):
        line = s[pos:m.start()]; pos = m.end(); k = min(m.end() - m.start(), 6)
        cur += (line if keep_indent and not cur else line.strip())
        if k in wrap: cur += ' '
        else:
            if cur.strip(): out.append(re.sub(r'[ \t]+', ' ', cur).rstrip() if not keep_indent else re.sub(r'(?<=\S)[ \t]+', ' ', cur).rstrip())
            cur = ''
    cur += s[pos:].strip()
    if cur.strip(): out.append(re.sub(r'[ \t]+', ' ', cur).strip())
    return out
if __name__ == '__main__':
    import sys
    P = paragraphs(sys.argv[1]); print(len(P), sum(len(p.split()) for p in P)//max(1,len(P)), 'words per paragraph')
    a = int(sys.argv[2]) if len(sys.argv) > 2 else len(P)//3; b = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    for p in P[a:a+b]: print('¶', p[:int(sys.argv[4]) if len(sys.argv)>4 else 260])

def se_chapters(name):
    """Read a Standard Ebooks source tree: yields (file id, title, [paragraphs])."""
    import html, glob
    root = f'{HERE}/se/{name}/src/epub'
    order = re.findall(r'<itemref idref="([^"]+)"', open(f'{root}/content.opf', encoding='utf-8').read())
    for f in order:
        p = f'{root}/text/{f}'
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read(); body = s[s.find('<body'):]
        body = re.sub(r'<a[^>]*epub:type="noteref"[^>]*>.*?</a>', '', body, flags=re.S)
        title = re.search(r'<title>(.*?)</title>', s, re.S)
        ps = re.findall(r'<(?:p|li|blockquote)\b[^>]*>(.*?)</(?:p|li)>', body, re.S)
        clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<br\s*/?>', ' ', x) and re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', ' ', x)))).replace('\u2060', '').replace('\u200a', '').replace('\ufeff', '').strip()
        yield f.replace('.xhtml', ''), html.unescape(title[1]) if title else f, [c for c in map(clean, ps) if c]
