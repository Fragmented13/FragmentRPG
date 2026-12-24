/* The hot loops of fast3.py: textured quads into a picture with a depth buffer, as blocky.render draws them, some hundred times faster.
   Written for this project (Dec 24, 2026). gcc -O3 -march=native -ffast-math -shared -fPIC -o fast3.so fast3.c -lm */
#include <math.h>
#include <stdint.h>
#include <string.h>

enum { FULL = 1, FLAT = 2, TWO = 4, MIRROR = 8, NOSHADE = 16, GHOST = 32 };

static inline float minf(float a, float b) { return a < b ? a : b; }
static inline float maxf(float a, float b) { return a > b ? a : b; }

/* depth alone, from the sun: m is three rows (x, y, depth) of a world-to-map matrix, 4 floats each */
void shade_map(const float *V, const float *L, const uint8_t *fl, const int32_t *tid, int nf, const uint8_t *const *tex, const int32_t *twh,
               const float *m, float *map, int W, int H) {
    static const int T[2][3] = {{0, 1, 2}, {0, 2, 3}};
    static const float UV[4][2] = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};
    for (int f = 0; f < nf; f++) {
        if (fl[f] & (FULL | NOSHADE)) continue;
        const float *v = V + 12 * f, *l = L + 4 * f;
        const uint8_t *tx = tex[tid[f]];
        int tw = twh[2 * tid[f]], th = twh[2 * tid[f] + 1];
        float p[4][3];
        for (int i = 0; i < 4; i++) for (int k = 0; k < 3; k++) p[i][k] = m[4 * k] * v[3 * i] + m[4 * k + 1] * v[3 * i + 1] + m[4 * k + 2] * v[3 * i + 2] + m[4 * k + 3];
        for (int t = 0; t < 2; t++) {
            int a = T[t][0], b = T[t][1], c = T[t][2];
            float ar = (p[b][0] - p[a][0]) * (p[c][1] - p[a][1]) - (p[c][0] - p[a][0]) * (p[b][1] - p[a][1]);
            if (fabsf(ar) < 1e-6f) continue;
            int x0 = (int)maxf(0, floorf(minf(p[a][0], minf(p[b][0], p[c][0])))), x1 = (int)minf(W - 1, ceilf(maxf(p[a][0], maxf(p[b][0], p[c][0]))));
            int y0 = (int)maxf(0, floorf(minf(p[a][1], minf(p[b][1], p[c][1])))), y1 = (int)minf(H - 1, ceilf(maxf(p[a][1], maxf(p[b][1], p[c][1]))));
            float q = 1.0f / ar;
            for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
                float X = x + .5f, Y = y + .5f;
                float b0 = ((p[b][0] - X) * (p[c][1] - Y) - (p[c][0] - X) * (p[b][1] - Y)) * q, b1 = ((p[c][0] - X) * (p[a][1] - Y) - (p[a][0] - X) * (p[c][1] - Y)) * q, b2 = 1 - b0 - b1;
                if (b0 < 0 || b1 < 0 || b2 < 0) continue;
                float d = b0 * p[a][2] + b1 * p[b][2] + b2 * p[c][2];
                if (d >= map[y * W + x]) continue;
                float u = b0 * UV[a][0] + b1 * UV[b][0] + b2 * UV[c][0], w = b0 * UV[a][1] + b1 * UV[b][1] + b2 * UV[c][1];
                if (fl[f] & MIRROR) u = 1 - u;
                int px = (int)(l[0] + minf(.9999f, maxf(0, u)) * l[2]), py = (int)(l[1] + minf(.9999f, maxf(0, w)) * l[3]);
                if (px < 0) px = 0; if (py < 0) py = 0; if (px >= tw) px = tw - 1; if (py >= th) py = th - 1;
                if (!tx[4 * (py * tw + px) + 3]) continue;
                map[y * W + x] = d;
            }
        }
    }
}

void draw(const float *V, const float *N, const float *L, const uint8_t *fl, const float *tint, const int32_t *tid, int nf, const uint8_t *const *tex, const int32_t *twh,
          const float *view, const float *eye, float focal, int W, int H, const float *sun, const float *ambient, const float *diffuse, float flat, float gain,
          const float *m, const float *map, int MW, int MH, float bias, float dark, const float *lamps, int nl, float *rgb, float *emis, float *zb) {
    static const int T[2][3] = {{0, 1, 2}, {0, 2, 3}};
    static const float UV[4][2] = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};
    for (int f = 0; f < nf; f++) {
        const float *v = V + 12 * f, *l = L + 4 * f, *n0 = N + 3 * f;
        float sx[4], sy[4], iw[4], mid[3] = {0, 0, 0};
        int behind = 0;
        for (int i = 0; i < 4; i++) {
            float c[3];
            for (int k = 0; k < 3; k++) { c[k] = view[4 * k] * v[3 * i] + view[4 * k + 1] * v[3 * i + 1] + view[4 * k + 2] * v[3 * i + 2] + view[4 * k + 3]; mid[k] += v[3 * i + k] / 4; }
            if (c[2] > -1.0f) { behind = 1; break; }
            iw[i] = -1.0f / c[2]; sx[i] = W * .5f + focal * c[0] * iw[i]; sy[i] = H * .5f - focal * c[1] * iw[i];
        }
        if (behind) continue;
        float face = n0[0] * (eye[0] - mid[0]) + n0[1] * (eye[1] - mid[1]) + n0[2] * (eye[2] - mid[2]);
        if (face <= 0 && !(fl[f] & TWO)) continue;
        float n[3] = {n0[0], n0[1], n0[2]};
        if (face <= 0) { n[0] = -n[0]; n[1] = -n[1]; n[2] = -n[2]; }
        int full = fl[f] & FULL, isflat = fl[f] & FLAT, shaded = !full && map != 0;
        float nd = maxf(0, n[0] * sun[0] + n[1] * sun[1] + n[2] * sun[2]);
        const uint8_t *tx = tex[tid[f]];
        int tw = twh[2 * tid[f]], th = twh[2 * tid[f] + 1];
        const float *tn = tint + 3 * f;
        for (int t = 0; t < 2; t++) {
            int a = T[t][0], b = T[t][1], c = T[t][2];
            float ar = (sx[b] - sx[a]) * (sy[c] - sy[a]) - (sx[c] - sx[a]) * (sy[b] - sy[a]);
            if (fabsf(ar) < 1e-6f) continue;
            int x0 = (int)maxf(0, floorf(minf(sx[a], minf(sx[b], sx[c])))), x1 = (int)minf(W - 1, ceilf(maxf(sx[a], maxf(sx[b], sx[c]))));
            int y0 = (int)maxf(0, floorf(minf(sy[a], minf(sy[b], sy[c])))), y1 = (int)minf(H - 1, ceilf(maxf(sy[a], maxf(sy[b], sy[c]))));
            if (x0 > x1 || y0 > y1) continue;
            float q = 1.0f / ar;
            float dx0 = -((sy[c]) - (sy[b])) * q, dx1 = -((sy[a]) - (sy[c])) * q;
            for (int y = y0; y <= y1; y++) {
                float Y = y + .5f, X = x0 + .5f;
                float b0 = ((sx[b] - X) * (sy[c] - Y) - (sx[c] - X) * (sy[b] - Y)) * q, b1 = ((sx[c] - X) * (sy[a] - Y) - (sx[a] - X) * (sy[c] - Y)) * q;
                float *zr = zb + (size_t)y * W;
                for (int x = x0; x <= x1; x++, b0 += dx0, b1 += dx1) {
                    float b2 = 1 - b0 - b1;
                    if (b0 < -1e-5f || b1 < -1e-5f || b2 < -1e-5f) continue;
                    float w0 = b0 * iw[a], w1 = b1 * iw[b], w2 = b2 * iw[c], w = w0 + w1 + w2;
                    if (w <= 0) continue;
                    float z = 1.0f / w;
                    if (z >= zr[x] - .01f) continue;
                    float u = (w0 * UV[a][0] + w1 * UV[b][0] + w2 * UV[c][0]) * z, vv = (w0 * UV[a][1] + w1 * UV[b][1] + w2 * UV[c][1]) * z;
                    if (fl[f] & MIRROR) u = 1 - u;
                    int px = (int)(l[0] + minf(.99999f, maxf(0, u)) * l[2]), py = (int)(l[1] + minf(.99999f, maxf(0, vv)) * l[3]);
                    if (px < 0) px = 0; if (py < 0) py = 0; if (px >= tw) px = tw - 1; if (py >= th) py = th - 1;
                    const uint8_t *s = tx + 4 * (py * tw + px);
                    if (!s[3]) continue;
                    size_t i = ((size_t)y * W + x) * 3;
                    zr[x] = z;
                    if (full) {
                        for (int k = 0; k < 3; k++) { float cc = s[k] * tn[k]; rgb[i + k] = minf(255, cc * gain); emis[i + k] = cc; }
                        continue;
                    }
                    float sunk = 1;
                    float P[3];
                    for (int k = 0; k < 3; k++) P[k] = (w0 * v[3 * a + k] + w1 * v[3 * b + k] + w2 * v[3 * c + k]) * z;
                    if (shaded) {
                        float mx = m[0] * P[0] + m[1] * P[1] + m[2] * P[2] + m[3], my = m[4] * P[0] + m[5] * P[1] + m[6] * P[2] + m[7], md = m[8] * P[0] + m[9] * P[1] + m[10] * P[2] + m[11] - bias;
                        int hit = 0;
                        for (int j = 0; j < 4; j++) {
                            int ix = (int)(mx + ((j & 1) ? .7f : -.7f)), iy = (int)(my + ((j & 2) ? .7f : -.7f));
                            if (ix >= 0 && iy >= 0 && ix < MW && iy < MH && map[iy * MW + ix] < md) hit++;
                        }
                        sunk = 1 - hit * .25f;
                    }
                    float add[3] = {0, 0, 0};
                    for (int j = 0; j < nl; j++) {
                        const float *g = lamps + 7 * j;
                        float d[3] = {g[0] - P[0], g[1] - P[1], g[2] - P[2]}, r = sqrtf(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) + 1e-4f, at = 1 - r / g[6];
                        if (at <= 0) continue;
                        at *= at; at *= .4f + .6f * maxf(0, (n[0] * d[0] + n[1] * d[1] + n[2] * d[2]) / r);
                        for (int k = 0; k < 3; k++) add[k] += g[3 + k] * at;
                    }
                    for (int k = 0; k < 3; k++) {
                        float li = isflat ? flat * (dark + (1 - dark) * sunk) * (ambient[k] + diffuse[k] * .72f) / (ambient[1] + diffuse[1] * .72f) : ambient[k] + diffuse[k] * nd * sunk;
                        rgb[i + k] = minf(255, s[k] * tn[k] * (li + add[k]));
                        emis[i + k] = 0;
                    }
                }
            }
        }
    }
}
