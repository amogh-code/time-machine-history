"""Turn 30 public portraits into wire pictures: 104 wires, each a row of 168 thicknesses. The background is cut away first (IS-Net,
Apache-2.0), so every wire runs straight until it meets the person. usage: portraits.py PICTURES_DIR isnet.onnx u2net.onnx"""
import sys, os, json, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter, ImageOps
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D, M = sys.argv[1:3]; LINES, COLS = 104, 168
# file, centre x, centre y, height of the crop (all as fractions of the picture), how the background is cut: 1 by the model, robe by the second model plus a hand-made edge, oval by hand, tone not at all
C = {'ashoka': ('00', .585, .265, .40, 'oval'), 'socrates': ('02', .49, .42, .80, 1), 'cicero': ('cicero0', .49, .42, .80, 1), 'marcus': ('marcus2', .47, .26, .50, 1), 'murasaki': ('murasaki0', .35, .32, .62, 'tone'), 'joan': ('09', .49, .27, .42, 'oval'), 'leonardo': ('10', .56, .42, .60, 'chalk'), 'columbus': ('11', .54, .27, .50, 1), 'babur': ('babur0', .52, .34, .44, 1), 'galileo': ('13', .50, .29, .48, 1), 'pepys': ('pepys0', .48, .27, .50, 1), 'franklin': ('15', .50, .36, .62, 1), 'equiano': ('equiano1', .50, .30, .42, 1), 'wollstonecraft': ('17', .54, .34, .58, 1), 'napoleon': ('18', .50, .155, .30, 1), 'beethoven': ('19', .53, .31, .58, 1), 'seacole': ('21', .53, .38, .36, 1), 'darwin': ('darwin0', .52, .34, .58, 1), 'lincoln': ('25', .49, .42, .74, 1), 'douglass': ('26', .52, .40, .60, 1), 'nightingale': ('27', .47, .38, .68, 1), 'geronimo': ('geronimo1', .48, .38, .62, 'robe'), 'vangogh': ('30', .50, .42, .74, 1), 'tesla': ('31', .52, .34, .62, 1), 'tagore': ('32', .50, .36, .62, 1), 'vivekananda': ('34', .52, .40, .54, 1), 'curie': ('35', .49, .40, .62, 1), 'scott': ('scott0', .47, .25, .42, 1), 'gandhi': ('39', .50, .24, .46, 1), 'keller': ('keller0', .52, .45, .80, 1)}
s = ort.InferenceSession(M); s2 = ort.InferenceSession(sys.argv[3]); inp = s.get_inputs()[0].name; ids = [p['id'] for p in json.load(open(os.path.join(R, 'data', 'people.json')))]; out = []; shots = []
def mask(im):
    a = np.asarray(im.resize((1024, 1024), Image.BILINEAR), 'f4') / max(1, np.asarray(im).max()); a = ((a - .5) / 1.0).transpose(2, 0, 1)[None].astype('f4')
    m = s.run(None, {inp: a})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-6); return Image.fromarray((m * 255).astype('u1')).resize(im.size, Image.BILINEAR)
def mask2(im):
    a = np.asarray(im.resize((320, 320), Image.LANCZOS), 'f4') / 255; a = ((a - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype('f4')
    m = s2.run(None, {s2.get_inputs()[0].name: a})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-6); return Image.fromarray((m * 255).astype('u1')).resize(im.size, Image.BILINEAR)
YY, XX = np.mgrid[0:520, 0:416]; OVAL = np.clip((1 - np.hypot((XX - 208) / 235, (YY - 250) / 290)) * 5, 0, 1).astype('f4')
def clahe(g, m, n=6, clip=2.2):
    """Even out light and shade in small neighbourhoods so that faces stay readable as bare lines."""
    H, W = g.shape; ys = np.linspace(0, H, n + 1).astype(int); xs = np.linspace(0, W, n + 1).astype(int); T = np.zeros((n, n, 256))
    for i in range(n):
        for j in range(n):
            a, b = max(0, ys[i] - H // n // 2), min(H, ys[i+1] + H // n // 2); c, d = max(0, xs[j] - W // n // 2), min(W, xs[j+1] + W // n // 2)
            t, w = g[a:b, c:d].ravel(), m[a:b, c:d].ravel(); h = np.bincount(t[w > .5], minlength=256).astype(float) if (w > .5).sum() > 50 else np.bincount(g[m > .5].ravel(), minlength=256).astype(float)
            h = h / h.sum() * 256; e = np.clip(h - clip, 0, None).sum(); h = np.minimum(h, clip) + e / 256; T[i, j] = np.cumsum(h) / h.sum()
    y = np.clip((np.arange(H) + .5) / H * n - .5, 0, n - 1); x = np.clip((np.arange(W) + .5) / W * n - .5, 0, n - 1); y0 = y.astype(int); x0 = x.astype(int); y1 = np.minimum(y0 + 1, n - 1); x1 = np.minimum(x0 + 1, n - 1); fy = (y - y0)[:, None]; fx = (x - x0)[None]
    f = lambda a, b: T[a[:, None], b[None], g]; return (f(y0, x0) * (1 - fx) + f(y0, x1) * fx) * (1 - fy) + (f(y1, x0) * (1 - fx) + f(y1, x1) * fx) * fy
for w in ids:
    n, cx, cy, h, k = C[w]; p = next(f for f in (f'{D}/{n}.jpg', f'{D}/{n}.png') if os.path.exists(f)); im = ImageOps.exif_transpose(Image.open(p)).convert('RGB'); W, H = im.size; m = mask2(im) if k == 'robe' else mask(im)
    ch = h * H; cw = ch * .8; box = [int(cx * W - cw / 2), int(cy * H - ch / 2), int(cx * W + cw / 2), int(cy * H + ch / 2)]
    g = im.convert('L').crop(box).resize((416, 520), Image.LANCZOS); q = np.asarray(m.crop(box).resize((416, 520), Image.BILINEAR), 'f4') / 255
    if k == 'oval': q = OVAL
    if k == 'robe': q = np.maximum(q, np.clip((YY - 385 - .35 * np.abs(XX - 190)) / 12, 0, 1)).astype('f4')   # the model drops his blanket
    if k == 'tone': q = np.ones((520, 416), 'f4')
    if box[0] < 0 or box[1] < 0 or box[2] > W or box[3] > H: print('crop runs off the picture', w, box, im.size)
    a = np.asarray(g.filter(ImageFilter.UnsharpMask(3, 90, 2))); e = clahe(a, q); raw = np.asarray(a, 'f4') / 255; lo, hi = np.percentile(raw[q > .5], [2, 98]) if (q > .5).any() else (0, 1); e = np.clip(.5 * e + .5 * np.clip((raw - lo) / (hi - lo), 0, 1), 0, 1)
    if k == 'tone': lo, hi = np.percentile(raw, [1, 62]); e = np.clip((raw - lo) / (hi - lo), 0, 1)
    if k == 'chalk':                                     # red chalk on spotted paper: keep only strokes darker than the paper around them
        b = np.asarray(g.filter(ImageFilter.GaussianBlur(2.2)), 'f4'); far = np.asarray(g.filter(ImageFilter.GaussianBlur(60)), 'f4'); x = (far - b) + 6; lo, hi = np.percentile(x, [38, 98.5]); e = 1 - np.clip((x - lo) / (hi - lo), 0, 1) ** .8; q = OVAL
    ink = (1 - e) ** 1.45 * .95 + .05; ink = ink * np.clip(q * 1.25 - .12, 0, 1)
    v = np.asarray(Image.fromarray((np.clip(ink, 0, 1) * 255).astype('u1')).resize((COLS, LINES), Image.BOX), 'f4') / 255; out.append(np.round(v * 15).astype('u1')); shots.append(v)
A = np.stack(out).reshape(-1); open(os.path.join(R, 'public', 'data', 'portraits.bin'), 'wb').write((A[::2] | (A[1::2] << 4)).tobytes()); print(len(ids), 'portraits', len(A) // 2, 'bytes')
# contact sheet for checking by eye
S = Image.new('L', (10 * 210, 3 * 262), 255); px = S.load()
from PIL import ImageDraw
d = ImageDraw.Draw(S)
for i, v in enumerate(shots):
    X, Y = i % 10 * 210, i // 10 * 262
    for l in range(0, LINES, 2):
        for c in range(COLS): t = max(.35, (v[l, c] + v[min(l + 1, LINES - 1), c]) / 2 * 4.6); x = X + 2 + c * 1.21; y = Y + 4 + l * 2.42; d.rectangle((x, y - t / 2, x + 1.3, y + t / 2), fill=30)
S.save(os.path.join(R, 'work', 'faces.png'))
