/* A world of small blocks drawn by a straight eye (design/render/map6.py): every pixel's ray walks the grid to the first block, and what it
   meets is lit by a sun that throws shadows, by the sky (so many looks upward) and by lamps, then read off the block's own ramp. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { const uint8_t *g; int X, Y, Z; } Grid;

static inline int at(const Grid *w, int x, int y, int z) {
    if (x < 0 || y < 0 || z < 0 || x >= w->X || y >= w->Y || z >= w->Z) return 0;
    return w->g[(size_t) x + (size_t) w->X * ((size_t) y + (size_t) w->Y * (size_t) z)];
}

static inline uint32_t hash3(int x, int y, int z, int s) {
    uint32_t h = (uint32_t) x * 374761393u + (uint32_t) y * 668265263u + (uint32_t) z * 2147483647u + (uint32_t) s * 1274126177u;
    h = (h ^ (h >> 13)) * 1274126177u;
    h ^= h >> 16;
    h *= 2246822519u;
    return h ^ (h >> 13);
}

static inline float noise(int x, int y, int z, int s) { return (hash3(x, y, z, s) & 0xffff) / 65535.0f; }

/* The first block on a ray, or 0. out: its cell, the face it was entered by (axis, and the side: the sign of the normal) and how far. */
static int walk(const Grid *w, const float *o, const float *d, float most, int *cell, int *axis, float *far) {
    float t0 = 0, t1 = most;
    const int n[3] = {w->X, w->Y, w->Z};
    int in = -1;
    for (int i = 0; i < 3; i++) {
        if (fabsf(d[i]) < 1e-9f) {
            if (o[i] < 0 || o[i] >= n[i]) return 0;
            continue;
        }
        float a = (0 - o[i]) / d[i], b = (n[i] - o[i]) / d[i];
        if (a > b) { float q = a; a = b; b = q; }
        if (a > t0) { t0 = a; in = i; }
        if (b < t1) t1 = b;
    }
    if (t0 >= t1) return 0;
    int c[3], st[3];
    float tm[3], td[3];
    for (int i = 0; i < 3; i++) {
        float p = o[i] + d[i] * (t0 + 1e-4f);
        c[i] = (int) floorf(p);
        if (c[i] < 0) c[i] = 0;
        if (c[i] >= n[i]) c[i] = n[i] - 1;
        st[i] = d[i] > 0 ? 1 : -1;
        td[i] = fabsf(d[i]) < 1e-9f ? 1e30f : fabsf(1 / d[i]);
        tm[i] = fabsf(d[i]) < 1e-9f ? 1e30f : ((c[i] + (d[i] > 0 ? 1 : 0)) - o[i]) / d[i];
    }
    float t = t0;
    int ax = in < 0 ? 1 : in;
    while (t < t1) {
        int m = w->g[(size_t) c[0] + (size_t) w->X * ((size_t) c[1] + (size_t) w->Y * (size_t) c[2])];
        if (m) {
            if (cell) { cell[0] = c[0]; cell[1] = c[1]; cell[2] = c[2]; }
            if (axis) *axis = ax;
            if (far) *far = t;
            return m;
        }
        ax = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2);
        t = tm[ax];
        c[ax] += st[ax];
        if (c[ax] < 0 || c[ax] >= n[ax]) return 0;
        tm[ax] += td[ax];
    }
    return 0;
}

/* mats: for each block kind 8 numbers: where its ramp begins, how many tones it has, how much its texels differ, how much its blocks differ,
   its pattern, its own light (0 none), the kind its sides are drawn with (0 its own), spare. ramps: rgb 0..1.
   out: rgb 0..1 and alpha; depth (for outlines), and glow (what gives light, for the bloom). */
void cast(const uint8_t *g, int X, int Y, int Z, const float *org, const float *du, const float *dv, const float *dir, int W, int H,
          const float *mats, const float *ramps, const float *sun, int suns, const float *sky, int skies, float reach, float amb, float key,
          const float *lamps, int nl, int T, int fan, float *rgba, float *depth, float *glow, int32_t *who) {
    Grid w = {g, X, Y, Z};
    const float *straight = dir;
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
        size_t k = (size_t) j * W + i;
        float o[3], turned[3];
        for (int q = 0; q < 3; q++) o[q] = org[q] + (fan ? 0 : du[q] * i + dv[q] * j);
        /* fan: an eye that stands in the land and sees it as his does; else a straight one */
        for (int q = 0; q < 3; q++) turned[q] = straight[q] + (fan ? du[q] * i + dv[q] * j : 0);
        const float *dir = turned;
        int c[3], ax;
        float far;
        int m = walk(&w, o, dir, 1e9f, c, &ax, &far);
        float *px = rgba + 4 * k;
        if (!m) {
            px[0] = px[1] = px[2] = px[3] = 0;
            depth[k] = 1e9f;
            glow[3 * k] = glow[3 * k + 1] = glow[3 * k + 2] = 0;
            if (who) who[k] = -1;
            continue;
        }
        depth[k] = far;
        if (who) who[k] = m;
        int side = dir[ax] > 0 ? -1 : 1;
        float p[3], n[3] = {0, 0, 0};
        for (int q = 0; q < 3; q++) p[q] = o[q] + dir[q] * far;
        n[ax] = side;
        p[ax] = side > 0 ? c[ax] + 1 + 1e-3f : c[ax] - 1e-3f;
        /* the face's own two ways: v is down for a side */
        int a0 = ax == 0 ? 2 : 0, a1 = ax == 1 ? 2 : 1;
        float fu = p[a0] - c[a0], fv = p[a1] - c[a1];
        fu = fu < 0 ? 0 : fu > 0.9999f ? 0.9999f : fu;
        fv = fv < 0 ? 0 : fv > 0.9999f ? 0.9999f : fv;
        int tu = (int) (fu * T), tv = (int) (fv * T);
        if (ax != 1) tv = T - 1 - tv;
        const float *M = mats + 8 * m;
        int pat = (int) M[4], shown = m;
        float grain = noise(c[0] * T + (ax == 0 ? side : tu), c[1] * T + (ax == 1 ? side : tv), c[2] * T + (ax == 2 ? side : ax == 0 ? tu : tv) + 7 * ax, 3) - 0.5f;
        /* sides of another kind (earth under grass), the top's own hanging over it by a texel or two */
        if (ax != 1 && M[6] > 0) {
            int hang = at(&w, c[0], c[1] + 1, c[2]) ? 0 : 1 + (int) (noise(c[0] * T + tu, c[1], c[2] * T + tu, 11) * 1.99f);
            if (tv >= hang) shown = (int) M[6];
        }
        M = mats + 8 * shown;
        /* the sky: how much of it this spot sees */
        float up = 0, sum = 0;
        for (int s = 0; s < skies; s++) {
            const float *q = sky + 3 * s;
            float nd = q[0] * n[0] + q[1] * n[1] + q[2] * n[2];
            if (nd <= 0.02f) continue;
            sum += nd;
            if (!walk(&w, p, q, reach, 0, 0, 0)) up += nd;
        }
        float seen = sum > 0 ? up / sum : 1;
        float lit = 0;
        for (int s = 0; s < suns; s++) {
            const float *q = sun + 3 * s;
            float nd = q[0] * n[0] + q[1] * n[1] + q[2] * n[2];
            if (nd <= 0) continue;
            if (!walk(&w, p, q, 1e9f, 0, 0, 0)) lit += nd / suns;
        }
        float hemi = n[1] > 0.5f ? 1.0f : n[1] < -0.5f ? 0.45f : 0.78f;
        float light = amb * hemi * (0.35f + 0.65f * seen) + key * lit;
        /* edges: a block's rim catches the light where nothing stands beside it */
        float e = 0, W1 = 1.0f / T;
        for (int s = 0; s < 4; s++) {
            int ax2 = s < 2 ? a0 : a1, sg = s & 1 ? 1 : -1;
            float to = sg > 0 ? 1 - (s < 2 ? fu : fv) : (s < 2 ? fu : fv);
            if (to > W1) continue;
            int b[3] = {c[0], c[1], c[2]};
            b[ax2] += sg;
            if (at(&w, b[0], b[1], b[2])) continue;
            if (ax == 1) e = fmaxf(e, 0.085f);
            else if (ax2 == 1 && sg > 0) e = fmaxf(e, 0.16f);
            else if (ax2 == 1) e = fminf(e, -0.06f);
            else e = fmaxf(e, 0.04f);
        }
        float v = light + e * (0.4f + 0.6f * light) + grain * M[2] + (noise(c[0], c[1], c[2], 5) - 0.5f) * M[3];
        /* patterns */
        if (pat == 1) {                                     /* blades: here and there a lighter tuft, a darker hollow */
            float q = noise(c[0] * T + tu, c[1], c[2] * T + tv, 23);
            if (ax == 1) v += q > 0.90f ? 0.12f : q < 0.08f ? -0.10f : 0;
        } else if (pat == 2) {                              /* planks: a seam a board, along x */
            if ((ax == 1 ? tv : tv) == 0) v -= 0.16f;
        } else if (pat == 3) {                              /* leaves: lumps of light */
            float q = noise((c[0] * T + tu) / 2, (c[1] * T + tv) / 2, (c[2] * T + tu) / 2, 29);
            v += q > 0.78f ? 0.13f : q < 0.20f ? -0.12f : 0;
        } else if (pat == 4) {                              /* water: long bright strokes */
            float q = noise((c[0] * T + tu) / 6, c[1], c[2] * T + tv, 31);
            if (ax == 1) v += q > 0.90f ? 0.28f : q > 0.80f ? 0.08f : 0;
        } else if (pat == 5) {                              /* courses of stone */
            int row = tv == T - 1, off = (c[1] & 1) ? 0 : T / 2;
            if (ax != 1 && (row || (tu + off) % T == 0)) v -= 0.13f;
        }
        int nt = (int) M[1], b0 = (int) M[0];
        float own = M[5];
        if (own > 0) v = own + grain * M[2] + e;
        float x = v * (nt - 1);
        x = x < 0 ? 0 : x > nt - 1.0001f ? nt - 1.0001f : x;
        int ix = (int) x;
        float fx = x - ix;
        const float *r0 = ramps + 3 * (b0 + ix), *r1 = r0 + 3;
        float col[3];
        for (int q = 0; q < 3; q++) col[q] = r0[q] + (r1[q] - r0[q]) * fx;
        for (int s = 0; s < nl; s++) {
            const float *L = lamps + 7 * s;
            float dx = L[0] - p[0], dy = L[1] - p[1], dz = L[2] - p[2], dd = sqrtf(dx * dx + dy * dy + dz * dz);
            if (dd > L[6] || own > 0) continue;
            float f = 1 - dd / L[6];
            f *= f * (0.45f + 0.55f * fmaxf(0, (dx * n[0] + dy * n[1] + dz * n[2]) / (dd + 1e-3f)));
            for (int q = 0; q < 3; q++) col[q] += (0.25f + col[q]) * L[3 + q] * f;
        }
        for (int q = 0; q < 3; q++) {
            px[q] = col[q] > 1 ? 1 : col[q];
            glow[3 * k + q] = own > 0 ? px[q] : 0;
        }
        px[3] = 1;
    }
}
