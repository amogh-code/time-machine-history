// A small BERT encoder in plain C for WebAssembly SIMD. No libraries. Both of this project's
// models run through it: the finder (6 layers, 384 wide) and the reader (2 layers, 128 wide).
// JavaScript unpacks the weights into memory and puts word vectors into x; run() turns them into meaning.
#include <wasm_simd128.h>
#define EXP(n) __attribute__((export_name(n)))
#define MAXL 256
#define MAXH 384
#define MAXF 1536
typedef float f32; typedef v128_t v4;
extern unsigned char __heap_base;
static f32 X[MAXL * MAXH], Q[MAXL * MAXH], K[MAXL * MAXH], W[MAXL * MAXH], Y[MAXL * MAXH], Z[MAXL * MAXF], A[MAXL];
void *memset(void *d, int c, unsigned long n) { unsigned char *p = d; while (n--) *p++ = c; return d; }
EXP("heap") int heap(void) { return ((int)&__heap_base + 63) & ~63; }
EXP("x") int x_at(void) { return (int)X; }
static f32 ex(f32 x) {
  if (x < -87.f) return 0; if (x > 88.f) x = 88.f;
  f32 t = x * 1.44269504f; int n = (int)(t + (t < 0 ? -.5f : .5f)); f32 r = x - n * 0.69314718f;
  f32 p = 1 + r * (1 + r * (.5f + r * (.16666667f + r * (.041666667f + r * (.0083333333f + r * .0013888889f)))));
  union { int i; f32 f; } u; u.i = (n + 127) << 23; return p * u.f; }
static f32 gelu(f32 x) {
  f32 a = x < 0 ? -x : x, z = a * 0.70710678f, t = 1 / (1 + .3275911f * z);
  f32 e = 1 - (((((1.061405429f * t - 1.453152027f) * t) + 1.421413741f) * t - .284496736f) * t + .254829592f) * t * ex(-z * z);
  return .5f * x * (1 + (x < 0 ? -e : e)); }
static f32 root(f32 x) { return __builtin_sqrtf(x); }
// out[n][b] = in[n][a] · w[a][b] + bias[b]
static void mul(const f32 *in, int n, int a, const f32 *w, const f32 *bias, int b, f32 *out) {
  for (int r = 0; r < n; r++) { f32 *o = out + r * b; const f32 *x = in + r * a;
    for (int j = 0; j < b; j += 4) wasm_v128_store(o + j, wasm_v128_load(bias + j));
    for (int k = 0; k < a; k += 4) { v4 x0 = wasm_f32x4_splat(x[k]), x1 = wasm_f32x4_splat(x[k+1]), x2 = wasm_f32x4_splat(x[k+2]), x3 = wasm_f32x4_splat(x[k+3]);
      const f32 *w0 = w + k * b, *w1 = w0 + b, *w2 = w1 + b, *w3 = w2 + b;
      for (int j = 0; j < b; j += 4) { v4 s = wasm_v128_load(o + j);
        s = wasm_f32x4_add(s, wasm_f32x4_mul(x0, wasm_v128_load(w0 + j))); s = wasm_f32x4_add(s, wasm_f32x4_mul(x1, wasm_v128_load(w1 + j)));
        s = wasm_f32x4_add(s, wasm_f32x4_mul(x2, wasm_v128_load(w2 + j))); s = wasm_f32x4_add(s, wasm_f32x4_mul(x3, wasm_v128_load(w3 + j)));
        wasm_v128_store(o + j, s); } } } }
static void norm(f32 *x, int n, int H, const f32 *w, const f32 *b) {
  for (int r = 0; r < n; r++) { f32 *p = x + r * H, m = 0, v = 0; for (int j = 0; j < H; j++) m += p[j]; m /= H; for (int j = 0; j < H; j++) v += (p[j]-m)*(p[j]-m); v = 1 / root(v / H + 1e-12f); for (int j = 0; j < H; j++) p[j] = (p[j]-m) * v * w[j] + b[j]; } }
// weights, in order: norm w, b | per layer: q k v o (matrix, bias), norm w b, up (matrix, bias), down (matrix, bias), norm w b
EXP("run") void run(const f32 *w, int n, int layers, int H, int F, int heads) {
  norm(X, n, H, w, w + H); w += 2 * H; const int d = H / heads, HH = H * H; const f32 inv = 1 / root(d);
  for (int L = 0; L < layers; L++) {
    mul(X, n, H, w, w + HH, H, Q); w += HH + H; mul(X, n, H, w, w + HH, H, K); w += HH + H; mul(X, n, H, w, w + HH, H, W); w += HH + H;
    for (int i = 0; i < n * H; i++) Y[i] = 0;
    for (int h = 0; h < heads; h++) for (int r = 0; r < n; r++) { f32 mx = -1e9f, sum = 0; const f32 *q = Q + r * H + h * d;
      for (int c = 0; c < n; c++) { const f32 *k = K + c * H + h * d; v4 s = wasm_f32x4_splat(0); for (int j = 0; j < d; j += 4) s = wasm_f32x4_add(s, wasm_f32x4_mul(wasm_v128_load(q + j), wasm_v128_load(k + j)));
        A[c] = (wasm_f32x4_extract_lane(s, 0) + wasm_f32x4_extract_lane(s, 1) + wasm_f32x4_extract_lane(s, 2) + wasm_f32x4_extract_lane(s, 3)) * inv; if (A[c] > mx) mx = A[c]; }
      for (int c = 0; c < n; c++) sum += A[c] = ex(A[c] - mx);
      f32 *o = Y + r * H + h * d; for (int c = 0; c < n; c++) { v4 s = wasm_f32x4_splat(A[c] / sum); const f32 *v = W + c * H + h * d; for (int j = 0; j < d; j += 4) wasm_v128_store(o + j, wasm_f32x4_add(wasm_v128_load(o + j), wasm_f32x4_mul(s, wasm_v128_load(v + j)))); } }
    mul(Y, n, H, w, w + HH, H, Q); w += HH + H; for (int i = 0; i < n * H; i++) X[i] += Q[i]; norm(X, n, H, w, w + H); w += 2 * H;
    mul(X, n, H, w, w + H * F, F, Z); w += H * F + F; for (int i = 0; i < n * F; i++) Z[i] = gelu(Z[i]);
    mul(Z, n, F, w, w + F * H, H, Q); w += F * H + H; for (int i = 0; i < n * H; i++) X[i] += Q[i]; norm(X, n, H, w, w + H); w += 2 * H; } }
