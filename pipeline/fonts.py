"""Cut the open fonts (SIL OFL) down to the letters the texts use. usage: fonts.py DIR"""
import sys, glob, os
from fontTools import subset
from fontTools.ttLib import TTFont
U = list(range(32, 127)) + list(range(160, 384)) + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x2032, 0x2033, 0x20AC, 0x00D7, 0x2192]
for f in sorted(glob.glob(sys.argv[1] + '/*.ttf')):
    t = TTFont(f); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'mark', 'mkmk', 'ccmp', 'calt']; o.hinting = False; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=U); s.subset(t); n = 'public/fonts/' + os.path.basename(f)[:-4] + '.woff2'; subset.save_font(t, n, o); print(n, os.path.getsize(n), [a.axisTag for a in t['fvar'].axes] if 'fvar' in t else '')
