/* The hot loops of lens7.py: a small path tracer for scenes made of our block models (Dec 25, 2026), and the filters the painter's hand uses over its pictures.
   Written for this project. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o lens7.so lens7.c -lm

   A scene is a list of parallelograms (every face of a block model is one), each with a rectangle of a texture whose texels are whole or absent, a material and a layer.
   What glows lights what stands beside it: a glowing face is sampled as a lamp, texel by texel, so the light of a flame has the flame's own shape. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

enum { FULL = 1, FLAT = 2, TWO = 4, MIRROR = 8, NOSHADE = 16 };
enum { CH = 36 };
enum { GLOW, GLO, GHI, F0, ROUGH, METAL, TRANS, IOR, TR, TG, TB, FROST, BUMP, LEAK, GAIN, BEVEL, GIVES, NMAT };
#define PI 3.14159265f
#define FAR_ 90.0f

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 a = {x, y, z}; return a; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float k) { return V(a.x * k, a.y * k, a.z * k); }
static inline v3 mad(v3 a, v3 b, float k) { return V(a.x + b.x * k, a.y + b.y * k, a.z + b.z * k); }
static inline v3 had(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float len(v3 a) { return sqrtf(dot(a, a)); }
static inline v3 norm(v3 a) { float l = len(a); return l > 1e-12f ? mul(a, 1 / l) : V(0, 1, 0); }
static inline float maxf(float a, float b) { return a > b ? a : b; }
static inline float minf(float a, float b) { return a < b ? a : b; }
static inline float clampf(float a, float l, float h) { return a < l ? l : a > h ? h : a; }
static inline float top3(v3 a) { return maxf(a.x, maxf(a.y, a.z)); }
static inline float smooth(float a, float b, float x) { float t = clampf((x - a) / (b - a + 1e-6f), 0, 1); return t * t * (3 - 2 * t); }

typedef struct { v3 n; float d; v3 du; float ou; v3 dv; float ov; } Quad;               /* n.P = d; u = du.P - ou; v = dv.P - ov */
typedef struct { float lo[3]; int first; float hi[3]; int count; } Node;
enum { WD = 16 };
typedef struct { float lo[3][WD], hi[3][WD]; int kid[WD]; int n, pad[15]; } __attribute__((aligned(64))) Wide;
typedef struct { float n[3][WD], d[WD], du[3][WD], ou[WD], dv[3][WD], ov[WD]; int f[WD]; uint32_t two, shade; int count, pad[13]; } __attribute__((aligned(64))) Pack;

typedef struct {
    int nf, nn, nl, ne;
    const float *Lay, *tint, *mat, *lamp;
    const uint8_t *fl, *layer;
    const int32_t *tid, *mid, *twh;
    const uint8_t *const *tex;
    Quad *q; Node *node; int *ord; Wide *wide; Pack *pack; int nw, np, root; uint8_t *solid;
    v3 *P0, *E1, *E2, *N;
    int *ef; float *ecdf, *earea; float epow;                                           /* the faces that glow, by what they give */
    float env[12];                                                                      /* up, side, down, and the strength they light with */
    float fog[12];                                                                      /* density, r, g, b, g, y0, height, noise, scale, ambient, near, - */
    float lampw[32], lampsum;
} World;

static float LIN[256];
static void tables(void) { for (int i = 0; i < 256; i++) LIN[i] = powf(i / 255.0f, 2.2f); }

/* ---------------------------------------------------------------- chance */
typedef struct { uint64_t s; uint32_t px; int i, dim; } Rng;
static inline uint32_t mix32(uint32_t h) { h ^= h >> 16; h *= 0x7feb352dU; h ^= h >> 15; h *= 0x846ca68bU; h ^= h >> 16; return h; }
static inline float rnd(Rng *r) {
    if (r->dim < 14) {                                                                  /* the first choices of a path are spread evenly over a pixel's samples */
        static const float A[14] = {0.41421356f, 0.73205081f, 0.23606798f, 0.64575131f, 0.31662479f, 0.60555128f, 0.12310563f, 0.35889894f, 0.79583152f, 0.38516481f, 0.56776436f, 0.08276253f, 0.40312424f, 0.55743852f};
        uint32_t h = mix32(r->px * 0x9e3779b9U + r->dim * 0x85ebca6bU);
        float v = h * 2.3283064e-10f + A[r->dim] * (float)r->i;
        r->dim++;
        v -= floorf(v);
        return v < 0.9999999f ? v : 0.9999999f;
    }
    r->s = r->s * 6364136223846793005ULL + 1442695040888963407ULL;
    uint32_t x = (uint32_t)(((r->s >> 18) ^ r->s) >> 27), rot = (uint32_t)(r->s >> 59);
    x = (x >> rot) | (x << ((-rot) & 31));
    return minf(x * 2.3283064e-10f, 0.9999999f);
}
static inline void frame(v3 n, v3 *t, v3 *b) {
    float s = n.z >= 0 ? 1.0f : -1.0f, a = -1.0f / (s + n.z), c = n.x * n.y * a;
    *t = V(1 + s * n.x * n.x * a, s * c, -s * n.x); *b = V(c, s + n.y * n.y * a, -n.y);
}
static inline v3 around(v3 n, float cosmax, float u, float w) {                         /* a way within a cone about n */
    float c = 1 - u * (1 - cosmax), s = sqrtf(maxf(0, 1 - c * c)), p = 2 * PI * w;
    v3 t, b; frame(n, &t, &b);
    return add(add(mul(t, s * cosf(p)), mul(b, s * sinf(p))), mul(n, c));
}
static inline v3 cosine(v3 n, float u, float w) {
    float r = sqrtf(u), p = 2 * PI * w; v3 t, b; frame(n, &t, &b);
    return add(add(mul(t, r * cosf(p)), mul(b, r * sinf(p))), mul(n, sqrtf(maxf(0, 1 - u))));
}

/* ---------------------------------------------------------------- the tree */
static void boxof(const World *w, int f, float *lo, float *hi) {
    v3 a = w->P0[f], c[4] = {a, add(a, w->E1[f]), add(a, w->E2[f]), add(add(a, w->E1[f]), w->E2[f])};
    for (int k = 0; k < 3; k++) { lo[k] = 1e30f; hi[k] = -1e30f; }
    for (int i = 0; i < 4; i++) { float *p = &c[i].x; for (int k = 0; k < 3; k++) { lo[k] = minf(lo[k], p[k]); hi[k] = maxf(hi[k], p[k]); } }
    for (int k = 0; k < 3; k++) { lo[k] -= 1e-4f; hi[k] += 1e-4f; }
}
static inline float area6(const float *lo, const float *hi) { float x = hi[0] - lo[0], y = hi[1] - lo[1], z = hi[2] - lo[2]; return x * y + y * z + z * x; }

static void build(World *w) {
    int n = w->nf;
    float *bb = malloc(sizeof(float) * 6 * n);
    w->ord = malloc(sizeof(int) * n); w->node = malloc(sizeof(Node) * (2 * n + 2));
    for (int i = 0; i < n; i++) { w->ord[i] = i; boxof(w, i, bb + 6 * i, bb + 6 * i + 3); }
    int *st = malloc(sizeof(int) * 3 * (2 * n + 2)), sp = 0; w->nn = 1;
    st[0] = 0; st[1] = 0; st[2] = n; sp = 1;
    while (sp) {
        sp--; int id = st[3 * sp], a = st[3 * sp + 1], z = st[3 * sp + 2];
        Node *nd = w->node + id;
        float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f};
        for (int k = 0; k < 3; k++) { nd->lo[k] = 1e30f; nd->hi[k] = -1e30f; }
        for (int i = a; i < z; i++) { float *b = bb + 6 * w->ord[i]; for (int k = 0; k < 3; k++) { nd->lo[k] = minf(nd->lo[k], b[k]); nd->hi[k] = maxf(nd->hi[k], b[k + 3]); float c = b[k] + b[k + 3]; cl[k] = minf(cl[k], c); ch[k] = maxf(ch[k], c); } }
        int cnt = z - a, mid = -1;
        if (cnt > WD) {
            float best = 1e30f; int bk = -1, bs = 0;
            for (int k = 0; k < 3; k++) {
                float ext = ch[k] - cl[k]; if (ext < 1e-6f) continue;
                enum { NB = 14 }; int c[NB] = {0}; float lo[NB][3], hi[NB][3];
                for (int i = 0; i < NB; i++) for (int j = 0; j < 3; j++) { lo[i][j] = 1e30f; hi[i][j] = -1e30f; }
                for (int i = a; i < z; i++) { float *b = bb + 6 * w->ord[i]; int s = (int)minf(NB - 1, NB * (b[k] + b[k + 3] - cl[k]) / ext); c[s]++; for (int j = 0; j < 3; j++) { lo[s][j] = minf(lo[s][j], b[j]); hi[s][j] = maxf(hi[s][j], b[j + 3]); } }
                float ra[NB]; int rc[NB]; float l[3] = {1e30f, 1e30f, 1e30f}, h[3] = {-1e30f, -1e30f, -1e30f}; int t = 0;
                for (int i = NB - 1; i > 0; i--) { t += c[i]; for (int j = 0; j < 3; j++) { l[j] = minf(l[j], lo[i][j]); h[j] = maxf(h[j], hi[i][j]); } ra[i] = t ? area6(l, h) : 0; rc[i] = t; }
                for (int j = 0; j < 3; j++) { l[j] = 1e30f; h[j] = -1e30f; } t = 0;
                for (int i = 0; i < NB - 1; i++) { t += c[i]; for (int j = 0; j < 3; j++) { l[j] = minf(l[j], lo[i][j]); h[j] = maxf(h[j], hi[i][j]); } if (!t || !rc[i + 1]) continue; float cost = area6(l, h) * t + ra[i + 1] * rc[i + 1]; if (cost < best) { best = cost; bk = k; bs = i; } }
            }
            if (bk >= 0) {
                int i = a, j = z - 1; float ext = ch[bk] - cl[bk];
                while (i <= j) { float *b = bb + 6 * w->ord[i]; int s = (int)minf(13, 14 * (b[bk] + b[bk + 3] - cl[bk]) / ext); if (s <= bs) i++; else { int t = w->ord[i]; w->ord[i] = w->ord[j]; w->ord[j] = t; j--; } }
                mid = i;
            } else mid = (a + z) / 2;
            if (mid <= a || mid >= z) mid = (a + z) / 2;
        }
        if (mid < 0) { nd->first = a; nd->count = cnt; }
        else {
            nd->first = w->nn; nd->count = 0; int l = w->nn; w->nn += 2;
            st[3 * sp] = l; st[3 * sp + 1] = a; st[3 * sp + 2] = mid; sp++;
            st[3 * sp] = l + 1; st[3 * sp + 1] = mid; st[3 * sp + 2] = z; sp++;
        }
    }
    free(st); free(bb);
}
static void wide(World *w);

typedef struct { float t, u, v; int f; } Hit;
static inline const uint8_t *texel(const World *w, int f, float u, float v, int *PX, int *PY) {
    const float *l = w->Lay + 4 * f; int tw = w->twh[2 * w->tid[f]], th = w->twh[2 * w->tid[f] + 1];
    if (w->fl[f] & MIRROR) u = 1 - u;
    int px = (int)(l[0] + clampf(u, 0, 0.99999f) * l[2]), py = (int)(l[1] + clampf(1 - v, 0, 0.99999f) * l[3]);
    px = px < 0 ? 0 : px >= tw ? tw - 1 : px; py = py < 0 ? 0 : py >= th ? th - 1 : py;
    if (PX) { *PX = px; *PY = py; }
    return w->tex[w->tid[f]] + 4 * (py * tw + px);
}

/* the tree made wide: sixteen boxes, or sixteen faces, are met at once */
static float widearea(const Node *n) { return area6(n->lo, n->hi); }
static int packed(World *w, int first, int count) {
    int k = w->np++; Pack *p = w->pack + k; memset(p, 0, sizeof *p); p->count = count;
    for (int i = 0; i < WD; i++) {
        p->f[i] = -1; p->d[i] = 1e30f; if (i >= count) continue;
        int f = w->ord[first + i]; const Quad *q = w->q + f; const float *a = &q->n.x, *b = &q->du.x, *c = &q->dv.x;
        for (int j = 0; j < 3; j++) { p->n[j][i] = a[j]; p->du[j][i] = b[j]; p->dv[j][i] = c[j]; }
        p->d[i] = q->d; p->ou[i] = q->ou; p->ov[i] = q->ov; p->f[i] = f;
        if ((w->fl[f] & TWO) || w->mat[NMAT * w->mid[f] + TRANS] > 0) p->two |= 1u << i;
        if (!(w->fl[f] & NOSHADE)) p->shade |= 1u << i;
    }
    return ~k;
}
static int widen(World *w, int id) {
    const Node *r = w->node + id;
    if (r->count) return packed(w, r->first, r->count);
    int k = w->nw++, kid[WD], n = 2; kid[0] = r->first; kid[1] = r->first + 1;
    while (n < WD) {
        int best = -1; float ba = 0;
        for (int i = 0; i < n; i++) if (!w->node[kid[i]].count) { float a = widearea(w->node + kid[i]); if (a > ba) { ba = a; best = i; } }
        if (best < 0) break;
        int c = w->node[kid[best]].first; kid[best] = c; kid[n++] = c + 1;
    }
    for (int i = 0; i < WD; i++) for (int j = 0; j < 3; j++) { w->wide[k].lo[j][i] = i < n ? w->node[kid[i]].lo[j] : 1e30f; w->wide[k].hi[j][i] = i < n ? w->node[kid[i]].hi[j] : -1e30f; }
    w->wide[k].n = n;
    for (int i = 0; i < n; i++) { int c = widen(w, kid[i]); w->wide[k].kid[i] = c; }
    return k;
}
static inline v3 inverse(v3 d) { return V(1 / (fabsf(d.x) > 1e-9f ? d.x : 1e-9f), 1 / (fabsf(d.y) > 1e-9f ? d.y : 1e-9f), 1 / (fabsf(d.z) > 1e-9f ? d.z : 1e-9f)); }

#ifdef __AVX512F__
#include <immintrin.h>
#define SET(x) _mm512_set1_ps(x)
static inline uint32_t boxes(const Wide *n, const v3 *o, const v3 *inv, float tmax, float *t) {
    __m512 ox = SET(o->x), oy = SET(o->y), oz = SET(o->z), ix = SET(inv->x), iy = SET(inv->y), iz = SET(inv->z);
    __m512 ax = _mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(n->lo[0]), ox), ix), bx = _mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(n->hi[0]), ox), ix);
    __m512 ay = _mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(n->lo[1]), oy), iy), by = _mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(n->hi[1]), oy), iy);
    __m512 az = _mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(n->lo[2]), oz), iz), bz = _mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(n->hi[2]), oz), iz);
    __m512 a = _mm512_max_ps(_mm512_max_ps(_mm512_min_ps(ax, bx), _mm512_min_ps(ay, by)), _mm512_max_ps(_mm512_min_ps(az, bz), _mm512_setzero_ps()));
    __m512 b = _mm512_min_ps(_mm512_min_ps(_mm512_max_ps(ax, bx), _mm512_max_ps(ay, by)), _mm512_min_ps(_mm512_max_ps(az, bz), SET(tmax)));
    _mm512_store_ps(t, a);
    return _mm512_cmp_ps_mask(a, b, _CMP_LE_OQ) & ((1u << n->n) - 1);
}
static inline uint32_t faces16(const Pack *p, const v3 *o, const v3 *d, float t0, float t1, int both, float *T, float *U, float *W_) {
    __m512 dx = SET(d->x), dy = SET(d->y), dz = SET(d->z), ox = SET(o->x), oy = SET(o->y), oz = SET(o->z), z = _mm512_setzero_ps(), one = SET(1.0f);
    __m512 nx = _mm512_load_ps(p->n[0]), ny = _mm512_load_ps(p->n[1]), nz = _mm512_load_ps(p->n[2]);
    __m512 dn = _mm512_fmadd_ps(nx, dx, _mm512_fmadd_ps(ny, dy, _mm512_mul_ps(nz, dz))), on = _mm512_fmadd_ps(nx, ox, _mm512_fmadd_ps(ny, oy, _mm512_mul_ps(nz, oz)));
    __m512 t = _mm512_div_ps(_mm512_sub_ps(_mm512_load_ps(p->d), on), dn);
    uint32_t m = _mm512_cmp_ps_mask(t, SET(t0), _CMP_GT_OQ) & _mm512_cmp_ps_mask(t, SET(t1), _CMP_LT_OQ) & ((1u << p->count) - 1);
    if (!both) m &= _mm512_cmp_ps_mask(dn, z, _CMP_LT_OQ) | p->two;
    if (!m) return 0;
    __m512 px = _mm512_fmadd_ps(dx, t, ox), py = _mm512_fmadd_ps(dy, t, oy), pz = _mm512_fmadd_ps(dz, t, oz);
    __m512 u = _mm512_sub_ps(_mm512_fmadd_ps(_mm512_load_ps(p->du[0]), px, _mm512_fmadd_ps(_mm512_load_ps(p->du[1]), py, _mm512_mul_ps(_mm512_load_ps(p->du[2]), pz))), _mm512_load_ps(p->ou));
    __m512 v = _mm512_sub_ps(_mm512_fmadd_ps(_mm512_load_ps(p->dv[0]), px, _mm512_fmadd_ps(_mm512_load_ps(p->dv[1]), py, _mm512_mul_ps(_mm512_load_ps(p->dv[2]), pz))), _mm512_load_ps(p->ov));
    m &= _mm512_cmp_ps_mask(u, z, _CMP_GE_OQ) & _mm512_cmp_ps_mask(u, one, _CMP_LE_OQ) & _mm512_cmp_ps_mask(v, z, _CMP_GE_OQ) & _mm512_cmp_ps_mask(v, one, _CMP_LE_OQ);
    if (m) { _mm512_store_ps(T, t); _mm512_store_ps(U, u); _mm512_store_ps(W_, v); }
    return m;
}
#else
static inline uint32_t boxes(const Wide *n, const v3 *o, const v3 *inv, float tmax, float *t) {
    uint32_t m = 0;
    for (int i = 0; i < n->n; i++) {
        float ax = (n->lo[0][i] - o->x) * inv->x, bx = (n->hi[0][i] - o->x) * inv->x, ay = (n->lo[1][i] - o->y) * inv->y, by = (n->hi[1][i] - o->y) * inv->y, az = (n->lo[2][i] - o->z) * inv->z, bz = (n->hi[2][i] - o->z) * inv->z;
        float a = maxf(maxf(minf(ax, bx), minf(ay, by)), maxf(minf(az, bz), 0)), b = minf(minf(maxf(ax, bx), maxf(ay, by)), minf(maxf(az, bz), tmax));
        t[i] = a; if (a <= b) m |= 1u << i;
    }
    return m;
}
static inline uint32_t faces16(const Pack *p, const v3 *o, const v3 *d, float t0, float t1, int both, float *T, float *U, float *W_) {
    uint32_t m = 0;
    for (int i = 0; i < p->count; i++) {
        float dn = p->n[0][i] * d->x + p->n[1][i] * d->y + p->n[2][i] * d->z; if (fabsf(dn) < 1e-9f || (!both && dn > 0 && !((p->two >> i) & 1))) continue;
        float t = (p->d[i] - p->n[0][i] * o->x - p->n[1][i] * o->y - p->n[2][i] * o->z) / dn; if (t <= t0 || t >= t1) continue;
        float x = o->x + d->x * t, y = o->y + d->y * t, z = o->z + d->z * t, u = p->du[0][i] * x + p->du[1][i] * y + p->du[2][i] * z - p->ou[i], v = p->dv[0][i] * x + p->dv[1][i] * y + p->dv[2][i] * z - p->ov[i];
        if (u < 0 || v < 0 || u > 1 || v > 1) continue;
        T[i] = t; U[i] = u; W_[i] = v; m |= 1u << i;
    }
    return m;
}
#endif

/* the nearest face; only: a bit for each layer a ray may meet */
static int nearest(const World *w, v3 o, v3 d, float tmin, float tmax, uint32_t only, int skip, Hit *h) {
    v3 inv = inverse(d); int st[256], sp = 0; float at[256]; h->f = -1; h->t = tmax;
    float t[WD] __attribute__((aligned(64))), u[WD] __attribute__((aligned(64))), v[WD] __attribute__((aligned(64)));
    st[sp] = w->root; at[sp++] = 0;
    while (sp) {
        int id = st[--sp]; if (at[sp] >= h->t) continue;
        if (id < 0) {
            const Pack *p = w->pack + ~id; uint32_t m = faces16(p, &o, &d, tmin, h->t, 0, t, u, v);
            while (m) {
                int b = -1; float bt = 1e30f; for (uint32_t q = m; q; q &= q - 1) { int i = __builtin_ctz(q); if (t[i] < bt) { bt = t[i]; b = i; } }
                m &= ~(1u << b); int f = p->f[b];
                if (f == skip || !((only >> w->layer[f]) & 1) || (!w->solid[f] && texel(w, f, u[b], v[b], 0, 0)[3] < 128)) continue;
                h->t = bt; h->u = u[b]; h->v = v[b]; h->f = f; break;
            }
            continue;
        }
        const Wide *n = w->wide + id; uint32_t m = boxes(n, &o, &inv, h->t, t); int s0 = sp;
        for (; m; m &= m - 1) {                                                        /* the nearest on top */
            int i = __builtin_ctz(m), j = sp++; float a = t[i];
            while (j > s0 && at[j - 1] < a) { at[j] = at[j - 1]; st[j] = st[j - 1]; j--; }
            at[j] = a; st[j] = n->kid[i];
        }
    }
    return h->f >= 0;
}
/* how much light comes through from o to tmax: nothing past a body, a tint past ice */
static v3 through(const World *w, v3 o, v3 d, float tmax, int skip) {
    v3 inv = inverse(d), T = V(1, 1, 1); int st[256], sp = 0;
    float t[WD] __attribute__((aligned(64))), u[WD] __attribute__((aligned(64))), v[WD] __attribute__((aligned(64)));
    st[sp++] = w->root;
    while (sp) {
        int id = st[--sp];
        if (id < 0) {
            const Pack *p = w->pack + ~id; if (!p->shade) continue;
            for (uint32_t m = faces16(p, &o, &d, 1e-4f, tmax, 1, t, u, v) & p->shade; m; m &= m - 1) {
                int i = __builtin_ctz(m), f = p->f[i];
                if (f == skip || (!w->solid[f] && texel(w, f, u[i], v[i], 0, 0)[3] < 128)) continue;
                const float *q = w->mat + NMAT * w->mid[f];
                if (q[TRANS] > 0) { T = mul(had(T, V(q[TR], q[TG], q[TB])), 0.55f + 0.45f * q[TRANS]); continue; }
                return V(0, 0, 0);
            }
            continue;
        }
        const Wide *n = w->wide + id;
        for (uint32_t m = boxes(n, &o, &inv, tmax, t); m; m &= m - 1) st[sp++] = n->kid[__builtin_ctz(m)];
    }
    return T;
}

static void wide(World *w) {
    w->wide = aligned_alloc(64, sizeof(Wide) * (w->nn + 2)); w->pack = aligned_alloc(64, sizeof(Pack) * (w->nn + 2)); w->solid = malloc(w->nf);
    for (int f = 0; f < w->nf; f++) {                                                    /* a face without a hole need not be asked texel by texel */
        const float *l = w->Lay + 4 * f; int tw = w->twh[2 * w->tid[f]], th = w->twh[2 * w->tid[f] + 1], x0 = (int)l[0], y0 = (int)l[1], x1 = (int)ceilf(l[0] + l[2]), y1 = (int)ceilf(l[1] + l[3]); const uint8_t *t = w->tex[w->tid[f]]; int ok = 1;
        for (int y = y0 < 0 ? 0 : y0; y < y1 && y < th && ok; y++) for (int x = x0 < 0 ? 0 : x0; x < x1 && x < tw; x++) if (t[4 * (y * tw + x) + 3] < 128) { ok = 0; break; }
        w->solid[f] = ok;
    }
    w->root = widen(w, 0);
}

/* ---------------------------------------------------------------- what is where */
static inline v3 sky(const World *w, v3 d) {
    const float *e = w->env; float t = d.y;
    v3 up = V(e[0], e[1], e[2]), side = V(e[3], e[4], e[5]), dn = V(e[6], e[7], e[8]);
    v3 c = t > 0 ? add(mul(side, 1 - sqrtf(t)), mul(up, sqrtf(t))) : add(mul(side, 1 - sqrtf(-t)), mul(dn, sqrtf(-t)));
    return mul(c, e[9]);
}
static inline float hash3(int x, int y, int z) { return mix32((uint32_t)x * 73856093U ^ (uint32_t)y * 19349663U ^ (uint32_t)z * 83492791U) * 2.3283064e-10f; }
static float noise3(v3 p) {
    float fx = floorf(p.x), fy = floorf(p.y), fz = floorf(p.z), x = p.x - fx, y = p.y - fy, z = p.z - fz; int X = (int)fx, Y = (int)fy, Z = (int)fz;
    x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
    float s = 0;
    for (int k = 0; k < 8; k++) { int i = k & 1, j = (k >> 1) & 1, l = k >> 2; s += hash3(X + i, Y + j, Z + l) * (i ? x : 1 - x) * (j ? y : 1 - y) * (l ? z : 1 - z); }
    return s;
}
static float density(const World *w, v3 p) {
    const float *g = w->fog; float d = g[0] * expf(-maxf(0, p.y - g[5]) / maxf(g[6], 1e-3f));
    if (g[7] > 0) { v3 q = mul(p, g[8]); float n = 0.68f * noise3(q) + 0.32f * noise3(mul(add(q, V(5.2f, 1.3f, 7.7f)), 2.3f)); d *= maxf(0, 1 + g[7] * (n * 2.6f - 1.3f)); }
    return d;
}

typedef struct { v3 p, n, g; v3 a; float f0, a2, metal, leak; v3 e; const float *m; int f, glow; } Spot;

/* the face that was hit: its colour, its normal (bent by the paint's own relief and by a worn edge), what it gives off */
static void spot(const World *w, const Hit *h, v3 o, v3 d, Spot *s) {
    int f = h->f, px, py; const float *m = w->mat + NMAT * w->mid[f];
    const uint8_t *t = texel(w, f, h->u, h->v, &px, &py); const float *tn = w->tint + 3 * f;
    s->m = m; s->f = f; s->p = mad(o, d, h->t);
    v3 n = w->N[f]; if (dot(n, d) > 0) n = mul(n, -1);
    s->g = n;
    v3 c = V(LIN[t[0]] * tn[0], LIN[t[1]] * tn[1], LIN[t[2]] * tn[2]);
    v3 T1 = norm(w->E1[f]), T2 = norm(w->E2[f]);
    if (m[BUMP] > 0) {
        const float *l = w->Lay + 4 * f; int tw = w->twh[2 * w->tid[f]], th = w->twh[2 * w->tid[f] + 1]; const uint8_t *tx = w->tex[w->tid[f]];
        int x0 = (int)l[0], y0 = (int)l[1], x1 = x0 + (int)l[2] - 1, y1 = y0 + (int)l[3] - 1;
        #define LU(x, y) (((x) < 0 || (y) < 0 || (x) >= tw || (y) >= th) ? 0.0f : (0.30f * tx[4 * ((y) * tw + (x))] + 0.59f * tx[4 * ((y) * tw + (x)) + 1] + 0.11f * tx[4 * ((y) * tw + (x)) + 2]) * 0.00392f)
        int xa = px > x0 ? px - 1 : px, xb = px < x1 ? px + 1 : px, ya = py > y0 ? py - 1 : py, yb = py < y1 ? py + 1 : py;
        float hx = LU(xb, py) - LU(xa, py), hy = LU(px, yb) - LU(px, ya);
        if (w->fl[f] & MIRROR) hx = -hx;
        n = norm(sub(n, mul(sub(mul(T1, hx), mul(T2, hy)), m[BUMP])));
    }
    if (m[BEVEL] > 0 && !(w->fl[f] & TWO)) {                                             /* the last texel before an edge is worn round */
        float lu = w->Lay[4 * f + 2], lv = w->Lay[4 * f + 3], b = 1.15f, a = h->u * lu, c_ = (1 - h->u) * lu, e = h->v * lv, g = (1 - h->v) * lv;
        v3 k = V(0, 0, 0);
        if (a < b) k = mad(k, T1, -(1 - a / b)); if (c_ < b) k = mad(k, T1, 1 - c_ / b);
        if (e < b) k = mad(k, T2, -(1 - e / b)); if (g < b) k = mad(k, T2, 1 - g / b);
        n = norm(mad(n, k, m[BEVEL]));
    }
    if (dot(n, d) > -0.02f) n = norm(sub(n, mul(d, dot(n, d) + 0.03f)));
    s->n = n;
    s->e = V(0, 0, 0); s->glow = 0;
    if (w->fl[f] & FULL) {
        float v = maxf(t[0], maxf(t[1], t[2])) * 0.00392157f, k = smooth(m[GLO], m[GHI], v);
        if (k > 0 && m[GLOW] > 0) { s->e = mul(c, k * m[GLOW]); s->glow = 1; }
        c = mul(c, 1 - 0.85f * k);
    }
    s->a = mul(c, m[GAIN]); s->f0 = m[F0]; s->metal = m[METAL]; s->leak = m[LEAK];
    float r = maxf(0.05f, m[ROUGH]);
    if (t[3] < 255) { float k = (t[3] - 128) / 126.0f; s->metal = maxf(s->metal, 0.92f * k); r = minf(r, 0.62f - 0.30f * k); s->f0 = maxf(s->f0, 0.04f); }
    s->a2 = r * r * r * r;
}

static inline v3 fres(const Spot *s, float c) {
    float k = powf(clampf(1 - c, 0, 1), 5); v3 f = V(s->f0, s->f0, s->f0);
    f = add(mul(f, 1 - s->metal), mul(s->a, s->metal));
    return add(f, mul(sub(V(1, 1, 1), f), k * (1 - 0.6f * sqrtf(sqrtf(s->a2)))));
}
/* light L from way l onto a spot: what is spread (without the spot's own colour) and what shines */
static inline void lit(const Spot *s, v3 v, v3 l, v3 L, float wide, v3 *D, v3 *S) {
    float nl = dot(s->n, l), gl = dot(s->g, l);
    if (gl <= 0 || nl <= 0) { if (s->leak > 0 && gl < 0) *D = add(*D, mul(L, s->leak * -gl / PI)); return; }
    *D = add(*D, mul(L, nl * (1 - s->leak * 0.5f) / PI));
    if (s->f0 <= 0 && s->metal <= 0) return;
    v3 h = norm(add(l, v)); float nh = maxf(0, dot(s->n, h)), nv = maxf(0.05f, dot(s->n, v)), vh = maxf(0, dot(v, h)), a2 = minf(1, s->a2 + wide * wide);
    float dd = nh * nh * (a2 - 1) + 1, k = sqrtf(a2) * 0.5f, G = 1 / ((nl * (1 - k) + k) * (nv * (1 - k) + k) * 4);
    float sp = a2 / (PI * dd * dd) * G * nl * (s->a2 / a2 + 1e-4f) ;
    *S = add(*S, had(L, mul(fres(s, vh), minf(sp, 60))));
}

/* one lamp's light at a point: i < nl a lamp of the list, i == nl a glowing face. The way to it, and what comes (without the surface). 0 if none */
static int lamp_at(const World *w, int i, v3 p, v3 n, float leak, int skip, Rng *r, v3 *l, v3 *L, float *wide) {
    float a = rnd(r), b = rnd(r);
    #define FROM (mad(p, n, dot(n, *l) >= 0 ? 2e-3f : -2e-3f))
    if (i < w->nl) {
        const float *q = w->lamp + 16 * i; v3 col = V(q[4], q[5], q[6]);
        if (q[0] > 0.5f) {                                                              /* a sun: a way and how wide it is */
            *l = around(norm(V(q[1], q[2], q[3])), cosf(q[7]), a, b); *wide = q[7];
            if (dot(n, *l) <= 0 && skip >= -1 && leak <= 0) return 0;
            v3 T = through(w, FROM, *l, 1e9f, skip); *L = had(col, T);
            return top3(*L) > 0;
        }
        v3 c = V(q[1], q[2], q[3]), to = sub(c, p); float dist = len(to), R = q[7];
        if (dist < 1e-3f) return 0;
        v3 ax = mul(to, 1 / dist); float sn = minf(0.9f, R / dist);
        *l = around(ax, sqrtf(1 - sn * sn), a, b); *wide = sn * 0.5f;
        float g = 1 / (dist * dist + R * R * 0.5f);
        if (q[8] > 0) { float k = 1 - powf(minf(1, dist / q[8]), 4); g *= k * k; }       /* how far it reaches */
        if (q[9] > -0.99f) { float c_ = -dot(ax, norm(V(q[10], q[11], q[12]))); g *= smooth(q[9], q[9] + (1 - q[9]) * 0.5f, c_); }   /* a cone */
        if (g <= 0 || (dot(n, *l) <= 0 && skip >= -1 && leak <= 0)) return 0;
        v3 T = q[13] > 0 ? V(1, 1, 1) : through(w, FROM, *l, maxf(1e-3f, dist - R), skip);
        *L = mul(had(col, T), g);
        return top3(*L) > 0;
    }
    /* a point on what glows */
    float x = rnd(r) * w->epow; int lo = 0, hi = w->ne - 1;
    while (lo < hi) { int m = (lo + hi) / 2; if (w->ecdf[m] < x) lo = m + 1; else hi = m; }
    int f = w->ef[lo]; float pf = (w->ecdf[lo] - (lo ? w->ecdf[lo - 1] : 0)) / w->epow;
    const uint8_t *t = texel(w, f, a, b, 0, 0);
    if (t[3] < 128) return 0;
    const float *m = w->mat + NMAT * w->mid[f], *tn = w->tint + 3 * f;
    float v = maxf(t[0], maxf(t[1], t[2])) * 0.00392157f, k = smooth(m[GLO], m[GHI], v) * m[GLOW] * m[GIVES];
    if (k <= 0) return 0;
    v3 q = add(w->P0[f], add(mul(w->E1[f], a), mul(w->E2[f], b))), to = sub(q, p); float d2 = dot(to, to) + 0.004f, dist = sqrtf(d2);
    *l = mul(to, 1 / dist); *wide = 0.25f;
    float cs = -dot(w->N[f], *l);
    if (w->fl[f] & TWO) cs = fabsf(cs) * 0.6f + 0.2f; else if (cs <= 0) return 0;         /* (a drawing of a flame stands for a flame that is round) */
    if (dot(n, *l) <= 0 && skip >= -1 && leak <= 0) return 0;
    v3 T = through(w, FROM, *l, dist * 0.995f, f);
    *L = had(mul(V(LIN[t[0]] * tn[0], LIN[t[1]] * tn[1], LIN[t[2]] * tn[2]), k * cs * w->earea[lo] / (d2 * maxf(pf, 1e-6f))), T);
    float top = top3(*L); if (top > 40) *L = mul(*L, 40 / top);
    return top > 0;
}
static inline int pick(const World *w, Rng *r, float *p) {
    int n = w->nl + (w->ne > 0); if (!n) return -1;
    float x = rnd(r) * w->lampsum; for (int i = 0; i < n; i++) { if (x < w->lampw[i] || i == n - 1) { *p = w->lampw[i] / w->lampsum; return i; } x -= w->lampw[i]; }
    return -1;
}
static inline float phase(float g, float c) { float d = 1 + g * g - 2 * g * c; return (1 - g * g) / (4 * PI * d * sqrtf(d)); }

/* ---------------------------------------------------------------- a picture
   out: H x W x CH floats: 0-2 spread light, 3-5 colour, 6-8 what shines, glows or lies behind, 9-11 light in the air, 12 how clear the air is, 13-15 normal (to the eye), 16 depth, 17 covered, 18-25 layers, 26-28 glow alone, 29 spread, 30 depth of the first thing, 31-33 how much of what lies behind is seen */
int trace(const float *VV, const float *Lay, const uint8_t *fl, const float *tint, const int32_t *tid, const int32_t *mid, const uint8_t *layer, int nf, const uint8_t *const *tex, const int32_t *twh,
          const float *mat, const float *lamps, int nl, const float *env, const float *fog, const float *cam, int W, int H, int y0, int y1, int spp, int bounces, uint32_t only, uint32_t seed, float *out) {
    tables();
    World w; memset(&w, 0, sizeof w);
    w.nf = nf; w.Lay = Lay; w.fl = fl; w.tint = tint; w.tid = tid; w.mid = mid; w.layer = layer; w.tex = tex; w.twh = twh; w.mat = mat; w.lamp = lamps; w.nl = nl;
    memcpy(w.env, env, sizeof w.env); memcpy(w.fog, fog, sizeof w.fog);
    w.q = malloc(sizeof(Quad) * nf); w.P0 = malloc(sizeof(v3) * nf); w.E1 = malloc(sizeof(v3) * nf); w.E2 = malloc(sizeof(v3) * nf); w.N = malloc(sizeof(v3) * nf);
    w.ef = malloc(sizeof(int) * nf); w.ecdf = malloc(sizeof(float) * nf); w.earea = malloc(sizeof(float) * nf);
    for (int f = 0; f < nf; f++) {
        const float *v = VV + 12 * f; v3 p = V(v[0], v[1], v[2]), a = sub(V(v[3], v[4], v[5]), p), b = sub(V(v[9], v[10], v[11]), p), n = cross(a, b); float nn = dot(n, n);
        if (nn < 1e-14f) { n = V(0, 1, 0); nn = 1; }
        v3 g = mul(n, 1 / nn);
        w.P0[f] = p; w.E1[f] = a; w.E2[f] = b; w.N[f] = norm(n);
        Quad *q = w.q + f; q->n = w.N[f]; q->d = dot(q->n, p); q->du = cross(b, g); q->ou = dot(q->du, p); q->dv = cross(g, a); q->ov = dot(q->dv, p);
        if ((fl[f] & FULL) && mat[NMAT * mid[f] + GLOW] > 0) {                            /* what this face gives, by its texels */
            const float *m = mat + NMAT * mid[f]; float s = 0; int k = 0;
            for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++, k++) { const uint8_t *t = texel(&w, f, (i + .5f) / 8, (j + .5f) / 8, 0, 0); if (t[3] < 128) continue; float x = maxf(t[0], maxf(t[1], t[2])) * 0.00392157f; s += smooth(m[GLO], m[GHI], x) * (LIN[t[0]] * tint[3 * f] + LIN[t[1]] * tint[3 * f + 1] + LIN[t[2]] * tint[3 * f + 2]); }
            float ar = sqrtf(dot(n, n)), pw = s / k * ar * m[GLOW] * m[GIVES];
            if (pw > 1e-7f) { w.epow += pw; w.ef[w.ne] = f; w.earea[w.ne] = ar; w.ecdf[w.ne++] = w.epow; }
        }
    }
    build(&w); wide(&w);
    for (int i = 0; i < nl; i++) { const float *q = lamps + 16 * i; float l = q[4] + q[5] + q[6]; w.lampw[i] = q[0] > 0.5f ? l * 2.0f + 0.05f : l * 0.12f + 0.05f; w.lampsum += w.lampw[i]; }
    if (w.ne) { w.lampw[nl] = minf(20, w.epow * 0.35f) + 0.05f; w.lampsum += w.lampw[nl]; }
    v3 eye = V(cam[0], cam[1], cam[2]), rt = V(cam[3], cam[4], cam[5]), up = V(cam[6], cam[7], cam[8]), ah = V(cam[9], cam[10], cam[11]);
    float focal = cam[12], ap = cam[13], fd = cam[14], cx = cam[15], cy = cam[16];
    #pragma omp parallel for schedule(dynamic, 4)
    for (int y = y0; y < y1; y++) for (int x = 0; x < W; x++) {
        float *o = out + (size_t)((y - y0) * W + x) * CH, sq = 0, sm = 0;
        memset(o, 0, sizeof(float) * CH);
        for (int i = 0; i < spp; i++) {
            Rng r; r.px = mix32((uint32_t)(y * 7919 + x) ^ (seed * 2654435761U)); r.i = i; r.dim = 0; r.s = ((uint64_t)r.px << 32) ^ (uint64_t)(i * 0x9e3779b97f4a7c15ULL + seed);
            float jx = rnd(&r), jy = rnd(&r);
            jx = jx < .5f ? sqrtf(2 * jx) - 1 : 1 - sqrtf(2 - 2 * jx); jy = jy < .5f ? sqrtf(2 * jy) - 1 : 1 - sqrtf(2 - 2 * jy);
            float sx = (x + .5f + .75f * jx - cx) / focal, sy = -(y + .5f + .75f * jy - cy) / focal;
            v3 d = add(ah, add(mul(rt, sx), mul(up, sy))), O = eye;
            if (ap > 0) {
                float a = rnd(&r), b = rnd(&r), rr = ap * sqrtf(a), ph = 2 * PI * b; v3 at = mad(eye, d, fd), off = add(mul(rt, rr * cosf(ph)), mul(up, rr * sinf(ph)));
                O = add(eye, off); d = sub(at, O);
            }
            d = norm(d);
            v3 T = V(1, 1, 1), S = V(0, 0, 0), D = V(0, 0, 0), A = V(0, 0, 0), E = V(0, 0, 0); Hit h; Spot s; int got = 0, inside = -1; float far_ = FAR_, first = FAR_;
            /* the eye's own ray, on through ice */
            v3 ro = O, rd = d; float gone = 0;
            for (int k = 0; k < 9; k++) {
                if (!nearest(&w, ro, rd, 1e-3f, FAR_, only, inside, &h)) break;
                const float *m = mat + NMAT * mid[h.f]; if (k == 0) first = h.t;
                if (m[TRANS] <= 0) { got = 1; far_ = gone + h.t; break; }
                /* a pane of ice: its white lines hide what is behind them, its clear parts let it through, a little bent and coloured; some of the light glances off */
                spot(&w, &h, ro, rd, &s); float c = -dot(s.n, rd); int in = dot(w.N[h.f], rd) < 0; float f0 = 0.05f, fr = in ? f0 + (1 - f0) * powf(1 - clampf(c, 0, 1), 4) : 0;
                float white = smooth(0.30f, 0.80f, s.a.x * .3f + s.a.y * .59f + s.a.z * .11f), tr = m[TRANS] * (1 - 0.90f * white);
                if (k < 2) {
                    if (k == 0) o[18 + layer[h.f]] += 1;
                    v3 vw = mul(rd, -1), dd = V(0, 0, 0), ss = V(0, 0, 0), l, L; float wd; Spot g = s; g.f0 = k ? 0 : 0.08f; g.a2 = maxf(s.a2, 0.0005f); g.metal = 0; g.leak = 0.6f;
                    for (int j = 0; j < nl; j++) if (lamp_at(&w, j, s.p, s.n, 0.6f, h.f, &r, &l, &L, &wd)) lit(&g, vw, l, L, wd, &dd, &ss);
                    dd = add(dd, mul(sky(&w, s.n), 0.9f));
                    S = add(S, had(T, add(mul(ss, in ? 1.0f : 0.0f), mul(had(dd, s.a), 1 - tr))));
                    if (in && k == 0) { v3 q = sub(rd, mul(s.n, 2 * dot(rd, s.n))); Hit h2; v3 c2; if (nearest(&w, mad(s.p, s.g, 2e-3f), q, 1e-3f, FAR_, 0xffffffffU, h.f, &h2)) { Spot s2; spot(&w, &h2, s.p, q, &s2); c2 = add(s2.e, mul(s2.a, 0.25f)); } else c2 = sky(&w, q); S = add(S, had(T, mul(c2, fr))); }
                }
                T = mul(T, tr * (1 - fr)); if (top3(T) < 0.01f) break;
                v3 nn = s.n; float eta = in ? 1 / m[IOR] : m[IOR]; float cs = -dot(nn, rd), k2 = 1 - eta * eta * (1 - cs * cs);
                v3 q = k2 > 0 ? add(mul(rd, eta), mul(nn, eta * cs - sqrtf(k2))) : rd;
                if (m[FROST] > 0) q = norm(add(q, mul(V(rnd(&r) - .5f, rnd(&r) - .5f, rnd(&r) - .5f), m[FROST])));
                T = had(T, V(m[TR], m[TG], m[TB])); gone += h.t; ro = s.p; rd = norm(q); inside = h.f;
            }
            /* the air before it */
            float clear = 1; v3 air = V(0, 0, 0);
            if (fog[0] > 0) {
                enum { K = 6 }; float end = minf(got ? far_ : 40.0f, 40.0f), a = fog[10], jit = rnd(&r), tau = 0, wsum = 0; v3 at = O; int have = 0;
                if (end > a) for (int k = 0; k < K; k++) {
                    float t0 = a + (end - a) * (k * k) / (float)(K * K), t1 = a + (end - a) * ((k + 1) * (k + 1)) / (float)(K * K), t = t0 + (t1 - t0) * jit; v3 p = mad(O, d, t);
                    float sg = density(&w, p) * (t1 - t0), ww = expf(-tau) * (1 - expf(-sg)); tau += sg; wsum += ww;
                    if (rnd(&r) * wsum < ww) { at = p; have = 1; }
                }
                clear = expf(-tau);
                if (have && wsum > 1e-5f) {
                    v3 fc = V(fog[1], fog[2], fog[3]); air = mul(had(fc, V(env[3] + env[0], env[4] + env[1], env[5] + env[2])), 0.5f * env[9] * fog[9] * wsum);
                    for (int j = 0; j < 2; j++) { float pr; int q = pick(&w, &r, &pr); v3 l, L; float wd; if (q >= 0 && lamp_at(&w, q, at, V(0, 0, 0), 0, -2, &r, &l, &L, &wd)) { v3 c = mul(had(fc, L), wsum * phase(fog[4], dot(d, l)) / pr * 0.5f); float tp = top3(c); if (tp > 6) c = mul(c, 6 / tp); air = add(air, c); } }
                }
            }
            if (got) {
                spot(&w, &h, ro, rd, &s); v3 v = mul(rd, -1), l, L; float wd;
                o[18 + layer[h.f]] += 1; o[17] += 1; o[16] += far_;
                v3 nv = V(dot(s.n, rt), dot(s.n, up), -dot(s.n, ah)); o[13] += nv.x; o[14] += nv.y; o[15] += nv.z;
                E = had(T, s.e); S = add(S, E); A = had(T, mul(s.a, 1 - s.metal));
                v3 sp = V(0, 0, 0);
                for (int j = 0; j < nl; j++) if (lamp_at(&w, j, s.p, s.g, s.leak, h.f, &r, &l, &L, &wd)) lit(&s, v, l, L, wd, &D, &sp);
                if (w.ne) for (int j = 0; j < 2; j++) if (lamp_at(&w, nl, s.p, s.g, s.leak, h.f, &r, &l, &L, &wd)) lit(&s, v, l, mul(L, 0.5f), wd, &D, &sp);
                S = add(S, had(T, sp));
                /* and what comes from everywhere else, one way at a time */
                for (int way = 0; way < 2; way++) {
                    int shine = way == 1; float ps = 0;
                    if (shine) { ps = maxf(s.f0, s.metal * 0.8f); if (ps < 0.03f || sqrtf(sqrtf(s.a2)) > 0.75f) break; if (rnd(&r) > ps) break; }
                    v3 q = cosine(s.n, rnd(&r), rnd(&r)), tp = V(1, 1, 1), po = s.p, pg = s.g; int pf = h.f;
                    if (shine) { v3 m = norm(add(s.n, mul(sub(V(rnd(&r), rnd(&r), rnd(&r)), V(.5f, .5f, .5f)), 1.4f * sqrtf(s.a2)))); q = sub(rd, mul(m, 2 * dot(rd, m))); if (dot(q, s.g) <= 0) break; tp = mul(fres(&s, maxf(0, dot(v, m))), 1 / ps); }
                    else if (dot(q, s.g) <= 0) continue;
                    v3 sum = V(0, 0, 0); int mirror = shine;
                    for (int b = 0; b < bounces; b++) {
                        Hit h2; v3 oo = mad(po, pg, 2e-3f);
                        if (!nearest(&w, oo, q, 1e-3f, FAR_, 0xffffffffU, pf, &h2)) { sum = add(sum, had(tp, sky(&w, q))); break; }
                        Spot s2; spot(&w, &h2, oo, q, &s2);
                        if (mirror) sum = add(sum, had(tp, s2.e));
                        v3 dd = V(0, 0, 0), ss = V(0, 0, 0); float pr; int li = pick(&w, &r, &pr); Spot plain = s2; plain.f0 = 0; plain.metal = 0;
                        if (li >= 0 && lamp_at(&w, li, s2.p, s2.g, s2.leak, h2.f, &r, &l, &L, &wd)) lit(&plain, mul(q, -1), l, mul(L, 1 / pr), wd, &dd, &ss);
                        sum = add(sum, had(tp, had(s2.a, dd)));
                        tp = had(tp, s2.a); mirror = 0;
                        if (top3(tp) < 0.02f) break;
                        po = s2.p; pg = s2.g; pf = h2.f; q = cosine(s2.n, rnd(&r), rnd(&r)); if (dot(q, pg) <= 0) break;
                    }
                    float t = top3(sum); if (t > 7) sum = mul(sum, 7 / t);
                    if (shine) S = add(S, had(T, sum)); else D = add(D, sum);
                }
            } else {
                o[16] += FAR_; o[31] += T.x * clear; o[32] += T.y * clear; o[33] += T.z * clear;      /* (what lies behind is painted in later) */
            }
            float *k = o; float lum = D.x * .3f + D.y * .59f + D.z * .11f; sq += lum * lum; sm += lum;
            k[0] += D.x; k[1] += D.y; k[2] += D.z; k[3] += A.x; k[4] += A.y; k[5] += A.z; k[6] += S.x * clear; k[7] += S.y * clear; k[8] += S.z * clear; k[9] += air.x; k[10] += air.y; k[11] += air.z; k[12] += clear;
            k[26] += E.x; k[27] += E.y; k[28] += E.z; k[30] += first;
        }
        for (int k = 0; k < CH; k++) o[k] /= spp;
        o[29] = maxf(0, sq / spp - (sm / spp) * (sm / spp)) / spp;
    }
    free(w.q); free(w.P0); free(w.E1); free(w.E2); free(w.N); free(w.ef); free(w.ecdf); free(w.earea); free(w.node); free(w.ord); free(w.wide); free(w.pack); free(w.solid);
    return 0;
}

/* ---------------------------------------------------------------- the filters */
/* light smoothed where the surface goes on: by normal, depth and how unsure each value is. in/out: H W 3; guide: nx ny nz depth; var: H W */
void calm(const float *in, float *out, const float *guide, const float *var, int W, int H, int step, float sn, float sz, float sl) {
    static const float K[3] = {0.375f, 0.25f, 0.0625f};
    #pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        const float *c = in + 3 * (y * W + x), *g = guide + 4 * (y * W + x); float s[3] = {0, 0, 0}, ws = 0, lc = c[0] * .3f + c[1] * .59f + c[2] * .11f, sd = sl * sqrtf(var[y * W + x] + 1e-6f) + 1e-4f;
        for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
            int X = x + i * step, Y = y + j * step; if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
            const float *q = in + 3 * (Y * W + X), *h = guide + 4 * (Y * W + X); float l = q[0] * .3f + q[1] * .59f + q[2] * .11f;
            float dn = (g[0] - h[0]) * (g[0] - h[0]) + (g[1] - h[1]) * (g[1] - h[1]) + (g[2] - h[2]) * (g[2] - h[2]), dz = fabsf(g[3] - h[3]) / (sz * g[3] * step + 1e-3f);
            float k = K[abs(i)] * K[abs(j)] * expf(-dn / sn - dz - fabsf(l - lc) / sd);
            s[0] += q[0] * k; s[1] += q[1] * k; s[2] += q[2] * k; ws += k;
        }
        float *o = out + 3 * (y * W + x); for (int k = 0; k < 3; k++) o[k] = s[k] / maxf(ws, 1e-8f);
    }
}

/* strokes: every place takes the calmest of eight sectors of an ellipse that lies along the picture's own lines (Kuwahara, after Kyprianidis). rgb: H W 3 in 0..1;
   way: H W 3 (cos, sin, how clear the line is 0..1); rad: H W, the ellipse's reach in px, 0 leaves the place as it is */
void strokes(const float *rgb, float *out, const float *way, const float *rad, int W, int H, float sharp) {
    #pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float R = rad[y * W + x]; float *o = out + 3 * (y * W + x); const float *c0 = rgb + 3 * (y * W + x), *a = way + 3 * (y * W + x);
        if (R < 0.8f) { o[0] = c0[0]; o[1] = c0[1]; o[2] = c0[2]; continue; }
        float A = a[2], ra = R * (1 + A), rb = R / (1 + A); if (rb < 1) rb = 1; int n = (int)ceilf(ra);
        float m[8][3] = {{0}}, s[8] = {0}, w[8] = {0};
        for (int j = -n; j <= n; j++) for (int i = -n; i <= n; i++) {
            float u = (i * a[0] + j * a[1]) / ra, v = (-i * a[1] + j * a[0]) / rb, d = u * u + v * v; if (d > 1) continue;
            int X = x + i, Y = y + j; X = X < 0 ? 0 : X >= W ? W - 1 : X; Y = Y < 0 ? 0 : Y >= H ? H - 1 : Y;
            const float *q = rgb + 3 * (Y * W + X); float g = expf(-2.2f * d), l = q[0] * q[0] + q[1] * q[1] + q[2] * q[2];
            if (i == 0 && j == 0) { for (int k = 0; k < 8; k++) { m[k][0] += q[0] * .125f; m[k][1] += q[1] * .125f; m[k][2] += q[2] * .125f; s[k] += l * .125f; w[k] += .125f; } continue; }
            float t = atan2f(v, u) * (4 / PI) + 8; int k = (int)t; float f = t - k; k &= 7; int k1 = (k + 1) & 7; f = f * f * (3 - 2 * f);
            float g0 = g * (1 - f), g1 = g * f;
            m[k][0] += q[0] * g0; m[k][1] += q[1] * g0; m[k][2] += q[2] * g0; s[k] += l * g0; w[k] += g0;
            m[k1][0] += q[0] * g1; m[k1][1] += q[1] * g1; m[k1][2] += q[2] * g1; s[k1] += l * g1; w[k1] += g1;
        }
        float t[3] = {0, 0, 0}, ws = 0;
        for (int k = 0; k < 8; k++) if (w[k] > 0) {
            float a0 = m[k][0] / w[k], a1 = m[k][1] / w[k], a2 = m[k][2] / w[k], sd = sqrtf(maxf(0, s[k] / w[k] - a0 * a0 - a1 * a1 - a2 * a2)), g = 1 / (1 + powf(255 * sd * 0.35f, sharp));
            t[0] += a0 * g; t[1] += a1 * g; t[2] += a2 * g; ws += g;
        }
        for (int k = 0; k < 3; k++) o[k] = t[k] / maxf(ws, 1e-9f);
    }
}

/* a noise drawn out along the picture's lines: the hairs of a brush. noise: H W; way as above; len: steps to each side */
void hairs(const float *noise, float *out, const float *way, int W, int H, int steps, float step) {
    #pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float s = noise[y * W + x], n = 1;
        for (int side = -1; side <= 1; side += 2) {
            float px = x, py = y, dx = way[3 * (y * W + x)] * side, dy = way[3 * (y * W + x) + 1] * side;
            for (int k = 0; k < steps; k++) {
                px += dx * step; py += dy * step; int X = (int)(px + .5f), Y = (int)(py + .5f); if (X < 0 || Y < 0 || X >= W || Y >= H) break;
                float g = 1 - (k + 1) / (float)(steps + 1); s += noise[Y * W + X] * g; n += g;
                float ax = way[3 * (Y * W + X)], ay = way[3 * (Y * W + X) + 1]; if (ax * dx + ay * dy < 0) { ax = -ax; ay = -ay; } dx = ax; dy = ay;
            }
        }
        out[y * W + x] = s / n;
    }
}

/* touches of a brush laid over a picture, one pass of one size. rgb: H W 3, painted over; body: H W, how thick the paint lies; src: what colour is wanted where; way: as above;
   where: H W 0..1, how surely a touch is set there; len, wid: half its length and breadth, px; apart: how far one is from the next, px; keep: how far a colour may be off before the
   brush stops (small: edges stay); shake: how much a touch's own colour strays; thick: how opaque */
void touches(float *rgb, float *body, const float *src, const float *way, const float *where, int W, int H, float len, float wid, float apart, float keep, float shake, float thick, uint32_t seed) {
    int gw = (int)(W / apart) + 2, gh = (int)(H / apart) + 2, n = gw * gh; int *ord = malloc(sizeof(int) * n);
    for (int i = 0; i < n; i++) ord[i] = i;
    for (int i = n - 1; i > 0; i--) { int j = mix32(seed * 31 + i) % (i + 1), t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    for (int q = 0; q < n; q++) {
        uint32_t h = mix32(ord[q] * 2654435761U ^ seed * 97U);
        #define RR() ((h = mix32(h + 0x9e3779b9U)) * 2.3283064e-10f)
        float cx = (ord[q] % gw - .5f + RR()) * apart, cy = (ord[q] / gw - .5f + RR()) * apart; int X = (int)cx, Y = (int)cy;
        if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
        size_t c = (size_t)Y * W + X; if (where[c] < RR()) continue;
        float L = len * (0.65f + 0.7f * RR()), B = wid * (0.7f + 0.6f * RR()), a = atan2f(way[3 * c + 1], way[3 * c]) + (RR() - .5f) * 0.45f, ca = cosf(a), sa = sinf(a), bend = (RR() - .5f) * 0.5f / L;
        float lum = 1 + (RR() - .5f) * shake * 2, col[3]; for (int k = 0; k < 3; k++) col[k] = src[3 * c + k] * lum * (1 + (RR() - .5f) * shake);
        float hair[24]; for (int k = 0; k < 24; k++) hair[k] = RR();
        int r = (int)ceilf(L + B) + 1, x0 = X - r < 0 ? 0 : X - r, x1 = X + r >= W ? W - 1 : X + r, y0 = Y - r < 0 ? 0 : Y - r, y1 = Y + r >= H ? H - 1 : Y + r; float s0[3] = {src[3 * c], src[3 * c + 1], src[3 * c + 2]};
        if (RR() < .5f) { ca = -ca; sa = -sa; }
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float dx = x - cx, dy = y - cy, u = dx * ca + dy * sa, v = -dx * sa + dy * ca + bend * (u * u - L * L * .3f); float au = u / L, av = v / B; if (au < -1 || au > 1 || av < -1 || av > 1) continue;
            float e = 1 - av * av, t = (av * .5f + .5f) * 22.999f; int i = (int)t; float f = t - i, hb = hair[i] * (1 - f) + hair[i + 1] * f;
            float end = smooth(-1.0f, -0.82f, au) * (1 - smooth(0.35f + 0.6f * hb, 0.55f + 0.6f * hb, au)), al = thick * end * smooth(0, .35f, e) * (0.62f + 0.38f * hb);
            if (al <= 0.004f) continue;
            size_t p = (size_t)y * W + x; const float *g = src + 3 * p; float d = fabsf(g[0] - s0[0]) + fabsf(g[1] - s0[1]) + fabsf(g[2] - s0[2]);
            al *= expf(-(d * d) / (keep * keep)); if (al <= 0.004f) continue;
            for (int k = 0; k < 3; k++) rgb[3 * p + k] = rgb[3 * p + k] * (1 - al) + col[k] * (0.93f + 0.14f * hb) * al;
            body[p] = body[p] * (1 - al) + (0.35f + 0.65f * hb) * al * (0.6f + 0.4f * e);
        }
    }
    free(ord);
}
