/* vista.c: un dibujante por software para ver las obras (la Prision de Carcava, el puente...) sin abrir el juego, deprisa:
 * caras con su textura, z-buffer, la luz del sol con sombras (un mapa de sombras desde el sol), la del cielo, una oclusion
 * ambiental de pantalla, niebla y el cielo en degradado. Lo usa tools/estructuras/vista.py (que escribe la escena).
 *
 * Compilar: gcc -O2 -o /tmp/vista tools/estructuras/vista.c -lm
 * Uso: vista escena.bin salida.ppm ancho alto camx camy camz mirax miray miraz fov solx soly solz niebla [ss]
 *
 * La escena (little endian): "DCV1"; cuantas texturas y cada una (ancho, alto y los pixeles RGBA); cuantas caras y cada una:
 * 4 puntos (x, y, z en bloques), 4 uv (de 0 a 1), la textura (int) y la luz de la cara (float: la del juego, 0,5 a 1).
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } V3;
static V3 v3(float x, float y, float z) { V3 r = {x, y, z}; return r; }
static V3 sub(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V3 cross(V3 a, V3 b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static V3 norm(V3 a) { float l = sqrtf(dot(a, a)); return l > 1e-12f ? v3(a.x / l, a.y / l, a.z / l) : a; }

typedef struct { int w, h; uint8_t *px; } Tex;
typedef struct { V3 p[4]; float u[4], v[4]; int tex; float luz; } Quad;

static Tex *texs; static int ntex;
static Quad *quads; static int nquad;

/* ---------------------------------------------------------------- la camara y los buffers */
static int W, H;
static float *zbuf;          /* la hondura (z de la camara) de lo que se ve */
static float *col;           /* el color (rgb) */
static V3 *pos;              /* el punto del mundo de cada pixel (para la sombra) */
static V3 *nor;              /* la normal */
static float *luzc;          /* la luz de la cara */
static V3 C, F, R, U; static float FOC;

/* el mapa de sombras: ortografico desde el sol */
static int SW = 4096;
static float *sbuf; static V3 SL, SX, SY; static float sx0, sx1, sy0, sy1;

static void leer(const char *ruta) {
    FILE *f = fopen(ruta, "rb");
    if (!f) { perror(ruta); exit(1); }
    char mag[4];
    if (fread(mag, 1, 4, f) != 4 || memcmp(mag, "DCV1", 4)) { fprintf(stderr, "no es DCV1\n"); exit(1); }
    if (fread(&ntex, 4, 1, f) != 1) exit(1);
    texs = calloc(ntex, sizeof(Tex));
    for (int i = 0; i < ntex; i++) {
        if (fread(&texs[i].w, 4, 1, f) != 1 || fread(&texs[i].h, 4, 1, f) != 1) exit(1);
        size_t n = (size_t)texs[i].w * texs[i].h * 4;
        texs[i].px = malloc(n);
        if (fread(texs[i].px, 1, n, f) != n) exit(1);
    }
    if (fread(&nquad, 4, 1, f) != 1) exit(1);
    quads = malloc(sizeof(Quad) * (size_t)nquad);
    for (int i = 0; i < nquad; i++) {
        float b[12 + 8];
        if (fread(b, 4, 20, f) != 20) exit(1);
        for (int k = 0; k < 4; k++) { quads[i].p[k] = v3(b[k * 3], b[k * 3 + 1], b[k * 3 + 2]); quads[i].u[k] = b[12 + k * 2]; quads[i].v[k] = b[12 + k * 2 + 1]; }
        if (fread(&quads[i].tex, 4, 1, f) != 1 || fread(&quads[i].luz, 4, 1, f) != 1) exit(1);
    }
    fclose(f);
}

static inline const uint8_t *muestra(const Tex *t, float u, float v) {
    u -= floorf(u); v -= floorf(v);
    int x = (int)(u * t->w), y = (int)(v * t->h);
    if (x >= t->w) x = t->w - 1;
    if (y >= t->h) y = t->h - 1;
    return t->px + ((size_t)y * t->w + x) * 4;
}

/* ---------------------------------------------------------------- triangulos */
typedef struct { float sx, sy, z; float u, v; V3 w; } Vert;   /* en pantalla, hondura, uv y el punto del mundo */

static void tri_cam(Vert a, Vert b, Vert c, const Quad *q, V3 n) {
    float minx = fminf(a.sx, fminf(b.sx, c.sx)), maxx = fmaxf(a.sx, fmaxf(b.sx, c.sx));
    float miny = fminf(a.sy, fminf(b.sy, c.sy)), maxy = fmaxf(a.sy, fmaxf(b.sy, c.sy));
    int x0 = (int)floorf(minx), x1 = (int)ceilf(maxx), y0 = (int)floorf(miny), y1 = (int)ceilf(maxy);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > W - 1) x1 = W - 1;
    if (y1 > H - 1) y1 = H - 1;
    if (x0 > x1 || y0 > y1) return;
    float area = (b.sx - a.sx) * (c.sy - a.sy) - (b.sy - a.sy) * (c.sx - a.sx);
    if (fabsf(area) < 1e-12f) return;
    float ia = 1.0f / area;
    float iza = 1 / a.z, izb = 1 / b.z, izc = 1 / c.z;
    const Tex *t = &texs[q->tex];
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
            const uint8_t *p = muestra(t, u, v);
            if (p[3] < 128) continue;
            zbuf[k] = z;
            col[k * 3] = p[0] / 255.0f; col[k * 3 + 1] = p[1] / 255.0f; col[k * 3 + 2] = p[2] / 255.0f;
            V3 wp;
            wp.x = (w0 * a.w.x * iza + w1 * b.w.x * izb + w2 * c.w.x * izc) * z;
            wp.y = (w0 * a.w.y * iza + w1 * b.w.y * izb + w2 * c.w.y * izc) * z;
            wp.z = (w0 * a.w.z * iza + w1 * b.w.z * izb + w2 * c.w.z * izc) * z;
            pos[k] = wp; nor[k] = n; luzc[k] = q->luz;
        }
    }
}

static Vert proyecta(V3 p, float u, float v) {
    V3 d = sub(p, C);
    Vert r;
    r.z = dot(d, F);
    float zz = r.z > 1e-4f ? r.z : 1e-4f;
    r.sx = W * 0.5f + dot(d, R) / zz * FOC;
    r.sy = H * 0.5f - dot(d, U) / zz * FOC;
    r.u = u; r.v = v; r.w = p;
    return r;
}

/* recorta un poligono contra el plano z = cerca (en la camara) */
#define CERCA 0.05f
static void dibuja_quad(const Quad *q) {
    V3 n = norm(cross(sub(q->p[1], q->p[0]), sub(q->p[2], q->p[0])));
    if (dot(n, n) < 0.5f) n = norm(cross(sub(q->p[2], q->p[0]), sub(q->p[3], q->p[0])));
    /* el poligono con sus atributos */
    V3 P[8]; float Uu[8], Vv[8]; float Z[8]; int m = 0;
    V3 in[4]; float iu[4], iv[4], iz[4];
    for (int k = 0; k < 4; k++) { in[k] = q->p[k]; iu[k] = q->u[k]; iv[k] = q->v[k]; iz[k] = dot(sub(q->p[k], C), F); }
    int todos = 1, ninguno = 1;
    for (int k = 0; k < 4; k++) { if (iz[k] < CERCA) todos = 0; else ninguno = 0; }
    if (ninguno) return;
    if (todos) {
        for (int k = 0; k < 4; k++) { P[k] = in[k]; Uu[k] = iu[k]; Vv[k] = iv[k]; Z[k] = iz[k]; }
        m = 4;
    } else {
        for (int k = 0; k < 4; k++) {
            int j = (k + 1) % 4;
            int dk = iz[k] >= CERCA, dj = iz[j] >= CERCA;
            if (dk) { P[m] = in[k]; Uu[m] = iu[k]; Vv[m] = iv[k]; Z[m] = iz[k]; m++; }
            if (dk != dj) {
                float t = (CERCA - iz[k]) / (iz[j] - iz[k]);
                P[m] = v3(in[k].x + (in[j].x - in[k].x) * t, in[k].y + (in[j].y - in[k].y) * t, in[k].z + (in[j].z - in[k].z) * t);
                Uu[m] = iu[k] + (iu[j] - iu[k]) * t; Vv[m] = iv[k] + (iv[j] - iv[k]) * t; Z[m] = CERCA; m++;
            }
        }
    }
    Vert vs[8];
    for (int k = 0; k < m; k++) vs[k] = proyecta(P[k], Uu[k], Vv[k]);
    for (int k = 1; k + 1 < m; k++) tri_cam(vs[0], vs[k], vs[k + 1], q, n);
}

/* ---------------------------------------------------------------- sombras */
static void tri_sombra(float ax, float ay, float az, float bx, float by, float bz, float cx, float cy, float cz,
                       const Quad *q, float au, float av, float bu, float bv, float cu, float cv) {
    float minx = fminf(ax, fminf(bx, cx)), maxx = fmaxf(ax, fmaxf(bx, cx));
    float miny = fminf(ay, fminf(by, cy)), maxy = fmaxf(ay, fmaxf(by, cy));
    int x0 = (int)floorf(minx), x1 = (int)ceilf(maxx), y0 = (int)floorf(miny), y1 = (int)ceilf(maxy);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > SW - 1) x1 = SW - 1;
    if (y1 > SW - 1) y1 = SW - 1;
    if (x0 > x1 || y0 > y1) return;
    float area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    if (fabsf(area) < 1e-12f) return;
    float ia = 1.0f / area;
    const Tex *t = &texs[q->tex];
    for (int y = y0; y <= y1; y++) {
        float py = y + 0.5f;
        for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f;
            float w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) * ia;
            float w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) * ia;
            float w2 = 1 - w0 - w1;
            if (w0 < -1e-6f || w1 < -1e-6f || w2 < -1e-6f) continue;
            float z = w0 * az + w1 * bz + w2 * cz;
            size_t k = (size_t)y * SW + x;
            if (z <= sbuf[k]) continue;
            const uint8_t *p = muestra(t, w0 * au + w1 * bu + w2 * cu, w0 * av + w1 * bv + w2 * cv);
            if (p[3] < 128) continue;
            sbuf[k] = z;
        }
    }
}

static void mapa_sombras(void) {
    /* la base del sol */
    V3 up = fabsf(SL.y) > 0.9f ? v3(1, 0, 0) : v3(0, 1, 0);
    SX = norm(cross(up, SL));
    SY = cross(SL, SX);
    sx0 = sy0 = 1e30f; sx1 = sy1 = -1e30f;
    for (int i = 0; i < nquad; i++)
        for (int k = 0; k < 4; k++) {
            float a = dot(quads[i].p[k], SX), b = dot(quads[i].p[k], SY);
            if (a < sx0) sx0 = a;
            if (a > sx1) sx1 = a;
            if (b < sy0) sy0 = b;
            if (b > sy1) sy1 = b;
        }
    sbuf = malloc(sizeof(float) * (size_t)SW * SW);
    for (size_t k = 0; k < (size_t)SW * SW; k++) sbuf[k] = -1e30f;
    float ex = (SW - 1) / (sx1 - sx0), ey = (SW - 1) / (sy1 - sy0);
    for (int i = 0; i < nquad; i++) {
        const Quad *q = &quads[i];
        float X[4], Y[4], Z[4];
        for (int k = 0; k < 4; k++) {
            X[k] = (dot(q->p[k], SX) - sx0) * ex;
            Y[k] = (dot(q->p[k], SY) - sy0) * ey;
            Z[k] = dot(q->p[k], SL);
        }
        tri_sombra(X[0], Y[0], Z[0], X[1], Y[1], Z[1], X[2], Y[2], Z[2], q, q->u[0], q->v[0], q->u[1], q->v[1], q->u[2], q->v[2]);
        tri_sombra(X[0], Y[0], Z[0], X[2], Y[2], Z[2], X[3], Y[3], Z[3], q, q->u[0], q->v[0], q->u[2], q->v[2], q->u[3], q->v[3]);
    }
}

static float sombra(V3 p, V3 n) {
    /* 1 a la luz, 0 a la sombra (con un margen y 3 x 3 muestras) */
    V3 q = v3(p.x + n.x * 0.04f + SL.x * 0.02f, p.y + n.y * 0.04f + SL.y * 0.02f, p.z + n.z * 0.04f + SL.z * 0.02f);
    float ex = (SW - 1) / (sx1 - sx0), ey = (SW - 1) / (sy1 - sy0);
    float x = (dot(q, SX) - sx0) * ex, y = (dot(q, SY) - sy0) * ey, z = dot(q, SL);
    float luz = 0; int n9 = 0;
    for (int dy = -1; dy <= 1; dy++)
        for (int dx = -1; dx <= 1; dx++) {
            int ix = (int)x + dx, iy = (int)y + dy;
            n9++;
            if (ix < 0 || iy < 0 || ix >= SW || iy >= SW) { luz += 1; continue; }
            float s = sbuf[(size_t)iy * SW + ix];
            luz += (z >= s - 0.03f) ? 1 : 0;
        }
    return luz / n9;
}

/* ---------------------------------------------------------------- todo */
int main(int argc, char **argv) {
    if (argc < 16) {
        fprintf(stderr, "uso: vista escena.bin salida.ppm ancho alto camx camy camz mirax miray miraz fov solx soly solz niebla [ss]\n");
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
    float niebla = atof(argv[15]);
    F = norm(sub(M, C));
    R = norm(cross(F, v3(0, 1, 0)));
    U = cross(R, F);
    FOC = (H * 0.5f) / tanf(fov * 3.14159265f / 360.0f);

    size_t np = (size_t)W * H;
    zbuf = malloc(sizeof(float) * np); col = malloc(sizeof(float) * np * 3); pos = malloc(sizeof(V3) * np);
    nor = malloc(sizeof(V3) * np); luzc = malloc(sizeof(float) * np);
    for (size_t k = 0; k < np; k++) zbuf[k] = 1e30f;
    for (int i = 0; i < nquad; i++) dibuja_quad(&quads[i]);
    mapa_sombras();

    /* los colores del cielo, del sol y de la niebla: un dia de tormenta (como el cielo cubierto de Luz Aurea) */
    V3 cielo_arriba = v3(0.32f, 0.30f, 0.40f), cielo_abajo = v3(0.62f, 0.60f, 0.66f);
    V3 c_sol = v3(1.05f, 1.0f, 0.92f), c_cielo = v3(0.42f, 0.44f, 0.52f);
    V3 c_niebla = v3(0.60f, 0.59f, 0.65f);

    /* la oclusion ambiental de pantalla (con la hondura y la normal): cuanto de lo de alrededor tapa el cielo */
    float *ao = malloc(sizeof(float) * np);
    for (size_t k = 0; k < np; k++) ao[k] = 1;
    {
        const int NS = 12;
        float rad = 0.9f;   /* en bloques */
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                size_t k = (size_t)y * W + x;
                if (zbuf[k] > 1e29f) continue;
                V3 p = pos[k], n = nor[k];
                if (dot(n, sub(C, p)) < 0) n = v3(-n.x, -n.y, -n.z);
                int tapa = 0;
                unsigned s = (unsigned)(x * 73856093u ^ y * 19349663u);
                for (int i = 0; i < NS; i++) {
                    s = s * 1664525u + 1013904223u; float a = (s >> 8) / 16777216.0f * 2 - 1;
                    s = s * 1664525u + 1013904223u; float b = (s >> 8) / 16777216.0f * 2 - 1;
                    s = s * 1664525u + 1013904223u; float c = (s >> 8) / 16777216.0f * 2 - 1;
                    s = s * 1664525u + 1013904223u; float l = (s >> 8) / 16777216.0f;
                    V3 d = norm(v3(a, b, c));
                    if (dot(d, n) < 0) d = v3(-d.x, -d.y, -d.z);
                    float r = rad * (0.15f + 0.85f * l * l);
                    V3 m = v3(p.x + d.x * r + n.x * 0.02f, p.y + d.y * r + n.y * 0.02f, p.z + d.z * r + n.z * 0.02f);
                    V3 dm = sub(m, C);
                    float zm = dot(dm, F);
                    if (zm <= 0.05f) continue;
                    int mx = (int)(W * 0.5f + dot(dm, R) / zm * FOC), my = (int)(H * 0.5f - dot(dm, U) / zm * FOC);
                    if (mx < 0 || my < 0 || mx >= W || my >= H) continue;
                    float zz = zbuf[(size_t)my * W + mx];
                    if (zz < zm - 0.02f && zm - zz < rad * 2.5f) tapa++;
                }
                ao[k] = 1 - (float)tapa / NS * 0.85f;
            }
    }

    float *out = malloc(sizeof(float) * np * 3);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            size_t k = (size_t)y * W + x;
            float t = (float)y / H;
            V3 cie = v3(cielo_arriba.x + (cielo_abajo.x - cielo_arriba.x) * t, cielo_arriba.y + (cielo_abajo.y - cielo_arriba.y) * t,
                        cielo_arriba.z + (cielo_abajo.z - cielo_arriba.z) * t);
            if (zbuf[k] > 1e29f) { out[k * 3] = cie.x; out[k * 3 + 1] = cie.y; out[k * 3 + 2] = cie.z; continue; }
            V3 n = nor[k], p = pos[k];
            if (dot(n, sub(C, p)) < 0) n = v3(-n.x, -n.y, -n.z);
            float nl = dot(n, SL);
            float s = nl > 0 ? sombra(p, n) : 0;
            float dif = (nl > 0 ? nl : 0) * s;
            float cielo = (0.55f + 0.45f * n.y) * ao[k];
            float l = luzc[k];
            V3 c = v3(col[k * 3], col[k * 3 + 1], col[k * 3 + 2]);
            /* la luz de la cara del juego (sombreado por direcciones) pesa un poco: asi se parece a lo que se ve */
            float base = 0.55f + 0.45f * l;
            V3 L = v3((c_cielo.x * cielo + c_sol.x * dif * 0.95f) * base, (c_cielo.y * cielo + c_sol.y * dif * 0.95f) * base,
                      (c_cielo.z * cielo + c_sol.z * dif * 0.95f) * base);
            V3 r = v3(c.x * L.x * 1.35f, c.y * L.y * 1.35f, c.z * L.z * 1.35f);
            float d = sqrtf(dot(sub(p, C), sub(p, C)));
            float fo = 1 - expf(-d / niebla);
            fo = fo * fo;
            r = v3(r.x + (c_niebla.x - r.x) * fo, r.y + (c_niebla.y - r.y) * fo, r.z + (c_niebla.z - r.z) * fo);
            out[k * 3] = r.x; out[k * 3 + 1] = r.y; out[k * 3 + 2] = r.z;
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
                v = v / (1 + v * 0.25f) * 1.25f;          /* un poco de curva para que no se queme */
                v = powf(v < 0 ? 0 : v, 1 / 1.1f);
                int b = (int)(v * 255 + 0.5f);
                fputc(b < 0 ? 0 : b > 255 ? 255 : b, f);
            }
        }
    fclose(f);
    return 0;
}
