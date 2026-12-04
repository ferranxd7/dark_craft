/* vista_malla.c: un dibujante por software para ver los enemigos (parte 13b) sin abrir el juego: triangulos con su normal en
 * cada punto (luz suave), su textura (con los recortes: lo transparente no se pinta), las caras de atras quitadas (como el
 * juego con las entidades), lo que brilla (los ojos: a plena luz y con un halo), la luz del sol con su sombra (un mapa de
 * sombras), la del cielo, la oclusion de pantalla, el suelo de losas y la niebla. Lo usa tools/enemigos/vista_malla.py.
 *
 * Compilar: gcc -O2 -o /tmp/vista_malla tools/enemigos/vista_malla.c -lm
 * Uso: vista_malla escena.bin salida.ppm ancho alto camx camy camz mirax miray miraz fov solx soly solz noche [ss]
 *
 * La escena (little endian): "DCM1"; la textura (ancho, alto, RGBA); cuantos triangulos y cada uno: 3 puntos (x, y, z en
 * bloques), 3 normales, 3 uv (de 0 a 1) y su modo (int: 0 solido, 1 brilla, 2 suelo).
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } V3;
static V3 v3(float x, float y, float z) { V3 r = {x, y, z}; return r; }
static V3 sub(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static V3 add(V3 a, V3 b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static V3 mul(V3 a, float s) { return v3(a.x * s, a.y * s, a.z * s); }
static float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V3 cross(V3 a, V3 b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static V3 norm(V3 a) { float l = sqrtf(dot(a, a)); return l > 1e-12f ? v3(a.x / l, a.y / l, a.z / l) : a; }

typedef struct { V3 p[3], n[3]; float u[3], v[3]; int modo; } Tri;
static int TW, TH; static uint8_t *TEX;
static Tri *tris; static int ntri;

static int W, H;
static float *zbuf, *col, *brillo, *suma;
static V3 *pos, *nor;
static int *modo;
static V3 C, F, R, U; static float FOC;
static int SW = 2048;
static float *sbuf; static V3 SL, SX, SY; static float sx0, sx1, sy0, sy1;

static void leer(const char *ruta) {
    FILE *f = fopen(ruta, "rb");
    if (!f) { perror(ruta); exit(1); }
    char mag[4];
    if (fread(mag, 1, 4, f) != 4 || memcmp(mag, "DCM1", 4)) { fprintf(stderr, "no es DCM1\n"); exit(1); }
    if (fread(&TW, 4, 1, f) != 1 || fread(&TH, 4, 1, f) != 1) exit(1);
    TEX = malloc((size_t)TW * TH * 4);
    if (fread(TEX, 1, (size_t)TW * TH * 4, f) != (size_t)TW * TH * 4) exit(1);
    if (fread(&ntri, 4, 1, f) != 1) exit(1);
    tris = malloc(sizeof(Tri) * (size_t)ntri);
    for (int i = 0; i < ntri; i++) {
        float b[24];
        if (fread(b, 4, 24, f) != 24) exit(1);
        for (int k = 0; k < 3; k++) {
            tris[i].p[k] = v3(b[k * 3], b[k * 3 + 1], b[k * 3 + 2]);
            tris[i].n[k] = v3(b[9 + k * 3], b[9 + k * 3 + 1], b[9 + k * 3 + 2]);
            tris[i].u[k] = b[18 + k * 2];
            tris[i].v[k] = b[18 + k * 2 + 1];
        }
        if (fread(&tris[i].modo, 4, 1, f) != 1) exit(1);
    }
    fclose(f);
}

static inline const uint8_t *muestra(float u, float v, int suelo) {
    if (suelo) { u -= floorf(u); v -= floorf(v); }
    int x = (int)(u * TW), y = (int)(v * TH);
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    if (x >= TW) x = TW - 1;
    if (y >= TH) y = TH - 1;
    return TEX + ((size_t)y * TW + x) * 4;
}

/* el suelo: losas grises con juntas (para ver los pies y las sombras) */
static void color_suelo(V3 p, float *r, float *g, float *b) {
    float s = 1.0f;
    float fx = p.x - floorf(p.x), fz = p.z - floorf(p.z);
    int ix = (int)floorf(p.x), iz = (int)floorf(p.z);
    unsigned h = (unsigned)(ix * 73856093) ^ (unsigned)(iz * 19349663);
    h = h * 1664525u + 1013904223u;
    float t = 0.82f + 0.12f * ((h >> 8) & 255) / 255.0f;
    if (fx < 0.03f || fz < 0.03f) s = 0.55f;
    *r = 0.46f * t * s; *g = 0.45f * t * s; *b = 0.43f * t * s;
}

typedef struct { float sx, sy, z; V3 w, n; float u, v; } Vert;

static void tri_cam(Vert a, Vert b, Vert c, int md) {
    float area = (b.sx - a.sx) * (c.sy - a.sy) - (b.sy - a.sy) * (c.sx - a.sx);
    /* las caras de atras (en la pantalla y hacia abajo, las de delante van en el sentido de las agujas del reloj) */
    if (md != 2 && area >= 0) return;
    if (fabsf(area) < 1e-12f) return;
    float minx = fminf(a.sx, fminf(b.sx, c.sx)), maxx = fmaxf(a.sx, fmaxf(b.sx, c.sx));
    float miny = fminf(a.sy, fminf(b.sy, c.sy)), maxy = fmaxf(a.sy, fmaxf(b.sy, c.sy));
    int x0 = (int)floorf(minx), x1 = (int)ceilf(maxx), y0 = (int)floorf(miny), y1 = (int)ceilf(maxy);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > W - 1) x1 = W - 1;
    if (y1 > H - 1) y1 = H - 1;
    if (x0 > x1 || y0 > y1) return;
    float ia = 1.0f / area;
    float iza = 1 / a.z, izb = 1 / b.z, izc = 1 / c.z;
    for (int y = y0; y <= y1; y++) {
        float py = y + 0.5f;
        for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f;
            float w0 = ((b.sx - px) * (c.sy - py) - (b.sy - py) * (c.sx - px)) * ia;
            float w1 = ((c.sx - px) * (a.sy - py) - (c.sy - py) * (a.sx - px)) * ia;
            float w2 = 1 - w0 - w1;
            if (w0 < -1e-6f || w1 < -1e-6f || w2 < -1e-6f) continue;
            float iz = w0 * iza + w1 * izb + w2 * izc;
            float z = 1 / iz;
            size_t k = (size_t)y * W + x;
            if (z >= zbuf[k]) continue;
            float u = (w0 * a.u * iza + w1 * b.u * izb + w2 * c.u * izc) * z;
            float v = (w0 * a.v * iza + w1 * b.v * izb + w2 * c.v * izc) * z;
            V3 wp = add(add(mul(a.w, w0 * iza * z), mul(b.w, w1 * izb * z)), mul(c.w, w2 * izc * z));
            float r, g, bb;
            if (md == 3) {
                const uint8_t *p = muestra(u, v, 0);
                float a = p[3] / 255.0f;
                suma[k * 3] += p[0] / 255.0f * a; suma[k * 3 + 1] += p[1] / 255.0f * a; suma[k * 3 + 2] += p[2] / 255.0f * a;
                continue;
            }
            if (md == 2) {
                color_suelo(wp, &r, &g, &bb);
            } else if (md == 4) {      /* un color (las armas de las vistas): r = u, g = v */
                r = a.u; g = a.v; bb = (a.u + a.v) * 0.5f;
            } else {
                const uint8_t *p = muestra(u, v, 0);
                if (p[3] < 128) continue;
                r = p[0] / 255.0f; g = p[1] / 255.0f; bb = p[2] / 255.0f;
            }
            zbuf[k] = z;
            col[k * 3] = r; col[k * 3 + 1] = g; col[k * 3 + 2] = bb;
            pos[k] = wp;
            nor[k] = norm(add(add(mul(a.n, w0 * iza * z), mul(b.n, w1 * izb * z)), mul(c.n, w2 * izc * z)));
            modo[k] = md == 4 ? 0 : md;
        }
    }
}

static Vert proyecta(V3 p, V3 n, float u, float v) {
    V3 d = sub(p, C);
    Vert r;
    r.z = dot(d, F);
    float zz = r.z > 1e-4f ? r.z : 1e-4f;
    r.sx = W * 0.5f + dot(d, R) / zz * FOC;
    r.sy = H * 0.5f - dot(d, U) / zz * FOC;
    r.u = u; r.v = v; r.w = p; r.n = n;
    return r;
}

#define CERCA 0.05f
static void dibuja_tri(const Tri *t) {
    float iz[3];
    int dentro = 0;
    for (int k = 0; k < 3; k++) { iz[k] = dot(sub(t->p[k], C), F); if (iz[k] >= CERCA) dentro++; }
    if (dentro < 3) return;   /* (lo que corta el plano de cerca no se dibuja: la camara va lejos) */
    Vert a = proyecta(t->p[0], t->n[0], t->u[0], t->v[0]);
    Vert b = proyecta(t->p[1], t->n[1], t->u[1], t->v[1]);
    Vert c = proyecta(t->p[2], t->n[2], t->u[2], t->v[2]);
    tri_cam(a, b, c, t->modo);
}

static void tri_sombra(const Tri *t) {
    if (t->modo == 2 || t->modo == 3) return;
    float X[3], Y[3], Z[3];
    float ex = (SW - 1) / (sx1 - sx0), ey = (SW - 1) / (sy1 - sy0);
    for (int k = 0; k < 3; k++) {
        X[k] = (dot(t->p[k], SX) - sx0) * ex;
        Y[k] = (dot(t->p[k], SY) - sy0) * ey;
        Z[k] = dot(t->p[k], SL);
    }
    float minx = fminf(X[0], fminf(X[1], X[2])), maxx = fmaxf(X[0], fmaxf(X[1], X[2]));
    float miny = fminf(Y[0], fminf(Y[1], Y[2])), maxy = fmaxf(Y[0], fmaxf(Y[1], Y[2]));
    int x0 = (int)floorf(minx), x1 = (int)ceilf(maxx), y0 = (int)floorf(miny), y1 = (int)ceilf(maxy);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > SW - 1) x1 = SW - 1;
    if (y1 > SW - 1) y1 = SW - 1;
    float area = (X[1] - X[0]) * (Y[2] - Y[0]) - (Y[1] - Y[0]) * (X[2] - X[0]);
    if (fabsf(area) < 1e-12f) return;
    float ia = 1.0f / area;
    for (int y = y0; y <= y1; y++) {
        float py = y + 0.5f;
        for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f;
            float w0 = ((X[1] - px) * (Y[2] - py) - (Y[1] - py) * (X[2] - px)) * ia;
            float w1 = ((X[2] - px) * (Y[0] - py) - (Y[2] - py) * (X[0] - px)) * ia;
            float w2 = 1 - w0 - w1;
            if (w0 < -1e-6f || w1 < -1e-6f || w2 < -1e-6f) continue;
            float z = w0 * Z[0] + w1 * Z[1] + w2 * Z[2];
            size_t k = (size_t)y * SW + x;
            if (z <= sbuf[k]) continue;
            const uint8_t *p = muestra(w0 * t->u[0] + w1 * t->u[1] + w2 * t->u[2], w0 * t->v[0] + w1 * t->v[1] + w2 * t->v[2], 0);
            if (p[3] < 128) continue;
            sbuf[k] = z;
        }
    }
}

static void mapa_sombras(void) {
    V3 up = fabsf(SL.y) > 0.9f ? v3(1, 0, 0) : v3(0, 1, 0);
    SX = norm(cross(up, SL));
    SY = cross(SL, SX);
    sx0 = sy0 = 1e30f; sx1 = sy1 = -1e30f;
    for (int i = 0; i < ntri; i++) {
        if (tris[i].modo == 2) continue;
        for (int k = 0; k < 3; k++) {
            float a = dot(tris[i].p[k], SX), b = dot(tris[i].p[k], SY);
            if (a < sx0) sx0 = a;
            if (a > sx1) sx1 = a;
            if (b < sy0) sy0 = b;
            if (b > sy1) sy1 = b;
        }
    }
    float m = 0.2f;
    sx0 -= m; sy0 -= m; sx1 += m; sy1 += m;
    sbuf = malloc(sizeof(float) * (size_t)SW * SW);
    for (size_t k = 0; k < (size_t)SW * SW; k++) sbuf[k] = -1e30f;
    for (int i = 0; i < ntri; i++) tri_sombra(&tris[i]);
}

static float sombra(V3 p, V3 n) {
    V3 q = add(p, add(mul(n, 0.015f), mul(SL, 0.01f)));
    float ex = (SW - 1) / (sx1 - sx0), ey = (SW - 1) / (sy1 - sy0);
    float x = (dot(q, SX) - sx0) * ex, y = (dot(q, SY) - sy0) * ey, z = dot(q, SL);
    float luz = 0; int n9 = 0;
    for (int dy = -1; dy <= 1; dy++)
        for (int dx = -1; dx <= 1; dx++) {
            int ix = (int)x + dx, iy = (int)y + dy;
            n9++;
            if (ix < 0 || iy < 0 || ix >= SW || iy >= SW) { luz += 1; continue; }
            luz += (z >= sbuf[(size_t)iy * SW + ix] - 0.012f) ? 1 : 0;
        }
    return luz / n9;
}

int main(int argc, char **argv) {
    if (argc < 16) {
        fprintf(stderr, "uso: vista_malla escena.bin salida.ppm ancho alto camx camy camz mirax miray miraz fov solx soly solz noche [ss]\n");
        return 1;
    }
    leer(argv[1]);
    int ss = argc > 16 ? atoi(argv[16]) : 2;
    int Wf = atoi(argv[3]), Hf = atoi(argv[4]);
    W = Wf * ss; H = Hf * ss;
    C = v3(atof(argv[5]), atof(argv[6]), atof(argv[7]));
    V3 M = v3(atof(argv[8]), atof(argv[9]), atof(argv[10]));
    float fov = atof(argv[11]);
    SL = norm(v3(atof(argv[12]), atof(argv[13]), atof(argv[14])));
    float noche = atof(argv[15]);
    F = norm(sub(M, C));
    R = norm(cross(F, v3(0, 1, 0)));
    U = cross(R, F);
    FOC = (H * 0.5f) / tanf(fov * 3.14159265f / 360.0f);
    size_t np = (size_t)W * H;
    zbuf = malloc(sizeof(float) * np); col = malloc(sizeof(float) * np * 3); pos = malloc(sizeof(V3) * np);
    nor = malloc(sizeof(V3) * np); modo = malloc(sizeof(int) * np); brillo = calloc(np, sizeof(float));
    suma = calloc(np * 3, sizeof(float));
    for (size_t k = 0; k < np; k++) zbuf[k] = 1e30f;
    for (int i = 0; i < ntri; i++) if (tris[i].modo != 3) dibuja_tri(&tris[i]);
    for (int i = 0; i < ntri; i++) if (tris[i].modo == 3) dibuja_tri(&tris[i]);
    mapa_sombras();

    /* de dia: el cielo gris claro de la Ciudad Portuaria; de noche, azul oscuro y la luz de la luna */
    V3 cielo_arriba = noche > 0.5f ? v3(0.02f, 0.025f, 0.05f) : v3(0.42f, 0.45f, 0.52f);
    V3 cielo_abajo = noche > 0.5f ? v3(0.06f, 0.07f, 0.11f) : v3(0.70f, 0.71f, 0.74f);

    float *ao = malloc(sizeof(float) * np);
    for (size_t k = 0; k < np; k++) ao[k] = 1;
    {
        const int NS = 10;
        float rad = 0.18f;
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                size_t k = (size_t)y * W + x;
                if (zbuf[k] > 1e29f || modo[k] == 1) continue;
                V3 p = pos[k], n = nor[k];
                int tapa = 0;
                unsigned s = (unsigned)(x * 73856093u ^ y * 19349663u);
                for (int i = 0; i < NS; i++) {
                    s = s * 1664525u + 1013904223u; float a = (s >> 8) / 16777216.0f * 2 - 1;
                    s = s * 1664525u + 1013904223u; float b = (s >> 8) / 16777216.0f * 2 - 1;
                    s = s * 1664525u + 1013904223u; float c = (s >> 8) / 16777216.0f * 2 - 1;
                    s = s * 1664525u + 1013904223u; float l = (s >> 8) / 16777216.0f;
                    V3 d = norm(v3(a, b, c));
                    if (dot(d, n) < 0) d = mul(d, -1);
                    float r = rad * (0.15f + 0.85f * l * l);
                    V3 m = add(p, add(mul(d, r), mul(n, 0.005f)));
                    V3 dm = sub(m, C);
                    float zm = dot(dm, F);
                    if (zm <= 0.05f) continue;
                    int mx = (int)(W * 0.5f + dot(dm, R) / zm * FOC), my = (int)(H * 0.5f - dot(dm, U) / zm * FOC);
                    if (mx < 0 || my < 0 || mx >= W || my >= H) continue;
                    float zz = zbuf[(size_t)my * W + mx];
                    if (zz < zm - 0.004f && zm - zz < rad * 3.0f) tapa++;
                }
                ao[k] = 1 - (float)tapa / NS * 0.75f;
            }
    }

    float *out = malloc(sizeof(float) * np * 3);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            size_t k = (size_t)y * W + x;
            float t = (float)y / H;
            V3 cie = add(cielo_arriba, mul(sub(cielo_abajo, cielo_arriba), t));
            if (zbuf[k] > 1e29f) { out[k * 3] = cie.x; out[k * 3 + 1] = cie.y; out[k * 3 + 2] = cie.z; continue; }
            V3 c = v3(col[k * 3], col[k * 3 + 1], col[k * 3 + 2]);
            if (modo[k] == 1) {   /* lo que brilla: su color a plena luz, y deja un halo */
                V3 r = mul(c, 1.6f);
                out[k * 3] = r.x; out[k * 3 + 1] = r.y; out[k * 3 + 2] = r.z;
                brillo[k] = 1;
                continue;
            }
            V3 n = nor[k], p = pos[k];
            float nl = dot(n, SL);
            float s = nl > 0 ? sombra(p, n) : 0;
            float dif = (nl > 0 ? nl : 0) * s;
            /* como el juego con las entidades: lo de la textura a lo sumo con su color (0,4 de fondo y 0,6 de la luz); con la
               sombra y la oclusion (como con Luz Aurea) */
            float l = 0.38f * (0.75f + 0.25f * n.y) * ao[k] + 0.62f * dif;
            if (l > 1) l = 1;
            V3 tinte = noche > 0.5f ? v3(0.15f, 0.17f, 0.26f) : v3(1.0f, 0.98f, 0.95f);
            V3 r = v3(c.x * l * tinte.x, c.y * l * tinte.y, c.z * l * tinte.z);
            float d = sqrtf(dot(sub(p, C), sub(p, C)));
            float fo = 1 - expf(-d / 60.0f);
            r = add(r, mul(sub(cielo_abajo, r), fo * fo));
            out[k * 3] = r.x; out[k * 3 + 1] = r.y; out[k * 3 + 2] = r.z;
        }
    /* el halo de lo que brilla: un desenfoque grande sumado */
    {
        int rad = (int)(H * 0.012f) + 1;
        float *tmp = calloc(np * 3, sizeof(float)), *halo = calloc(np * 3, sizeof(float));
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                size_t k = (size_t)y * W + x;
                if (!brillo[k]) continue;
                for (int dx = -rad; dx <= rad; dx++) {
                    int xx = x + dx;
                    if (xx < 0 || xx >= W) continue;
                    float w = expf(-(float)(dx * dx) / (rad * rad * 0.35f));
                    size_t j = (size_t)y * W + xx;
                    tmp[j * 3] += col[k * 3] * w; tmp[j * 3 + 1] += col[k * 3 + 1] * w; tmp[j * 3 + 2] += col[k * 3 + 2] * w;
                }
            }
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                size_t k = (size_t)y * W + x;
                if (tmp[k * 3] + tmp[k * 3 + 1] + tmp[k * 3 + 2] <= 0) continue;
                for (int dy = -rad; dy <= rad; dy++) {
                    int yy = y + dy;
                    if (yy < 0 || yy >= H) continue;
                    float w = expf(-(float)(dy * dy) / (rad * rad * 0.35f));
                    size_t j = (size_t)yy * W + x;
                    halo[j * 3] += tmp[k * 3] * w; halo[j * 3 + 1] += tmp[k * 3 + 1] * w; halo[j * 3 + 2] += tmp[k * 3 + 2] * w;
                }
            }
        float g = (noche > 0.5f ? 0.09f : 0.03f) / (rad * 0.5f);
        for (size_t k = 0; k < np * 3; k++) out[k] += halo[k] * g + suma[k];
        free(tmp); free(halo);
    }

    FILE *f = fopen(argv[2], "wb");
    fprintf(f, "P6\n%d %d\n255\n", Wf, Hf);
    for (int y = 0; y < Hf; y++)
        for (int x = 0; x < Wf; x++) {
            float s[3] = {0, 0, 0};
            for (int j = 0; j < ss; j++)
                for (int i = 0; i < ss; i++) {
                    size_t k = (size_t)(y * ss + j) * W + (x * ss + i);
                    s[0] += out[k * 3]; s[1] += out[k * 3 + 1]; s[2] += out[k * 3 + 2];
                }
            for (int c = 0; c < 3; c++) {
                float v = s[c] / (ss * ss);
                v = v / (1 + v * 0.25f) * 1.25f;
                v = powf(v < 0 ? 0 : v, 1 / 1.1f);
                int b = (int)(v * 255 + 0.5f);
                fputc(b < 0 ? 0 : b > 255 ? 255 : b, f);
            }
        }
    fclose(f);
    return 0;
}
