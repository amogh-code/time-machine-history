"""Place every passage in meaning space with the finder model, ahead of time. Writes public/data/<id>.vec:
one 32-bit scale, then 256 signed bytes for each passage. usage: vectors.py MODEL_DIR [cache.npz]"""
import json, numpy as np, onnxruntime as ort, os, sys, hashlib, time
from tokenizers import Tokenizer
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); M = sys.argv[1]; C = os.path.join(R, 'work', 'vectors.npz')
t = Tokenizer.from_file(M + '/tokenizer.json'); t.enable_truncation(160); t.enable_padding(pad_id=0, pad_token='[PAD]')
so = ort.SessionOptions(); so.intra_op_num_threads = 4; s = ort.InferenceSession(M + '/model.onnx', so)
key = lambda x: hashlib.md5(x.encode()).hexdigest()
cache = {}
if os.path.exists(C): z = np.load(C); cache = dict(zip(z['k'].tolist(), z['v']))
def encode(X):
    todo = sorted({x for x in X if key(x) not in cache}, key=len)
    for a in range(0, len(todo), 64):
        b = todo[a:a+64]; e = t.encode_batch(b)
        v = s.run(['sentence_embedding'], {'input_ids': np.array([x.ids for x in e]), 'attention_mask': np.array([x.attention_mask for x in e]), 'token_type_ids': np.array([x.type_ids for x in e])})[0][:, :256]
        v = v / np.linalg.norm(v, axis=1, keepdims=True)
        for x, y in zip(b, v): cache[key(x)] = y.astype('f4')
    return np.array([cache[key(x)] for x in X])
def save(): np.savez(C, k=np.array(list(cache)), v=np.array(list(cache.values()), 'f4'))
P = json.load(open(os.path.join(R, 'work', 'passages.json'))); T = time.time(); os.makedirs(os.path.join(R, 'public', 'data'), exist_ok=True)
for w, X in sorted(P.items(), key=lambda q: len(q[1])):
    V = encode(X); m = float(np.abs(V).max()); open(os.path.join(R, 'public', 'data', w + '.vec'), 'wb').write(np.array([m / 127], '<f4').tobytes() + np.round(V / m * 127).astype('i1').tobytes()); print(w, len(X), round(time.time() - T), flush=True)
    save()
print('DONE')
