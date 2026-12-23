"""Pack two small open models into one file the page loads.
finder: MongoDB/mdbr-leaf-ir (Apache-2.0), turns a question into a point in meaning space.
reader: cross-encoder/ms-marco-TinyBERT-L2-v2 (Apache-2.0), scores a question against a passage.
Matrices are stored as 4-bit numbers in groups of 32 with one 16-bit scale each; words the sources never need are dropped.
usage: weights.py MODELS_DIR DIM [bits]"""
import numpy as np, json, sys, os, re, struct
from safetensors.numpy import load_file
M, DIM = sys.argv[1], int(sys.argv[2]); BITS = int(sys.argv[3]) if len(sys.argv) > 3 else 4
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
voc = json.load(open(f'{M}/leaf/tokenizer.json'))['model']['vocab']; L = [None] * len(voc)
for w, i in voc.items(): L[i] = w
assert json.load(open(f'{M}/tiny/tokenizer.json'))['model']['vocab'] == voc
keep = [i for i, w in enumerate(L) if i in (0, 100, 101, 102, 103) or re.fullmatch(r"(##)?[a-z0-9]+|[!-~]", w)]
print('words', len(keep), 'of', len(L)); open(f'{OUT}/words.txt', 'w', encoding='utf-8').write('\n'.join(L[i] for i in keep))
def q(A):
    A = np.asarray(A, 'f4').ravel(); n = len(A); A = np.pad(A, (0, -n % 32)).reshape(-1, 32)
    lim = 7 if BITS == 4 else 127; best = None
    for f in ((.80, .86, .92, 1.0) if BITS == 4 else (1.0,)):             # pick the scale with the least error
        s = np.abs(A).max(1) * f / lim; s[s == 0] = 1e-7; s = s.astype('<f2').astype('f4'); s[s == 0] = 1e-7; k = np.clip(np.round(A / s[:, None]), -lim - (BITS == 4), lim); e = ((k * s[:, None] - A) ** 2).sum(1)
        if best is None: best = [e, s, k]
        else: b = e < best[0]; best[0][b] = e[b]; best[1][b] = s[b]; best[2][b] = k[b]
    s, k = best[1].astype('<f2'), best[2].astype('i1')
    if BITS == 8: return s.tobytes() + k.tobytes()
    u = (k + 8).astype('u1'); return s.tobytes() + (u[:, ::2] | (u[:, 1::2] << 4)).tobytes()
def pack(name, T, pre, layers, heads, extra, maxpos):
    g = lambda k: T[pre + k]; parts, spec = [], []
    def add(n, A, quant=True): A = np.ascontiguousarray(A, '<f4'); spec.append([n, int(A.size), 1 if quant else 0]); parts.append(q(A) if quant else A.tobytes()); parts[-1] += b'\0' * (-len(parts[-1]) % 4)
    H = g('embeddings.word_embeddings.weight').shape[1]; F = g('encoder.layer.0.intermediate.dense.weight').shape[0]
    add('word', g('embeddings.word_embeddings.weight')[keep]); add('pos', g('embeddings.position_embeddings.weight')[:maxpos]); add('type', g('embeddings.token_type_embeddings.weight'), False)
    add('n', np.concatenate([g('embeddings.LayerNorm.weight'), g('embeddings.LayerNorm.bias')]), False)
    for l in range(layers):
        p = f'encoder.layer.{l}.'
        for k in ('attention.self.query', 'attention.self.key', 'attention.self.value', 'attention.output.dense'): add('m', g(p + k + '.weight').T); add('b', g(p + k + '.bias'), False)
        add('b', np.concatenate([g(p + 'attention.output.LayerNorm.weight'), g(p + 'attention.output.LayerNorm.bias')]), False)
        for k in ('intermediate.dense', 'output.dense'): add('m', g(p + k + '.weight').T); add('b', g(p + k + '.bias'), False)
        add('b', np.concatenate([g(p + 'output.LayerNorm.weight'), g(p + 'output.LayerNorm.bias')]), False)
    for n, A in extra: add(n, A)
    head = json.dumps({'layers': layers, 'H': H, 'F': F, 'heads': heads, 'bits': BITS, 'spec': spec}).encode(); head += b' ' * (-len(head) % 4)
    b = struct.pack('<I', len(head)) + head + b''.join(parts); open(f'{OUT}/{name}.bin', 'wb').write(b); print(name, len(b))
D = load_file(f'{M}/leaf/2_Dense_model.safetensors'); pack('finder', load_file(f'{M}/leaf/model.safetensors'), '', 6, 12, [('outw', D['linear.weight'][:DIM].T), ('outb', D['linear.bias'][:DIM])], 128)
T = load_file(f'{M}/tiny/model.safetensors'); pack('reader', {k.replace('bert.', ''): v for k, v in T.items()}, '', 2, 2, [('poolw', T['bert.pooler.dense.weight'].T), ('poolb', T['bert.pooler.dense.bias']), ('cw', T['classifier.weight']), ('cb', T['classifier.bias'])], 160)
