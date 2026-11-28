package com.darkcraft.mapa;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.SplittableRandom;

/**
 * El arbol aureo (fase 2, parte 9c): en el Corazon Aureo, el tronco de unos 240 de ancho hecho de siete hebras que se
 * retuercen (como el del Elden Ring), las siete raices que siguen las lomas del diseno, diez ramas enormes que se abren hacia
 * arriba con sus ramas segundas, y una copa de oro de mas de un kilometro que llega hasta ~2.015 (el techo del mundo es
 * 2.031): por encima de todas las montanas.
 *
 * <p>Todo es geometria (hebras, capsulas y elipsoides de hojas) que se calcula una vez; cada chunk pinta lo que le cae dentro
 * ({@link #pintar}). Solo Java (se puede dibujar fuera del juego). Las hojas de la copa son las que dejan pasar la luz del
 * cielo ({@code hojas_aureo_copa}); unas pocas, las aureas que dan luz.</p>
 */
public final class ArbolAureo {
    public static final int CX = DatosContinente.ARBOL_X, CZ = DatosContinente.ARBOL_Z;
    /** Los materiales: corteza, el corazon del tronco (de pie), las hojas de la copa, las que dan luz y los racimos. */
    public static final int CORTEZA = 1, TRONCO = 2, COPA = 3, LUZ = 4, RACIMO = 5;
    public static final int TECHO = DatosContinente.MIN_Y + DatosContinente.ALTO - 1 - 16;

    public interface Pintor {
        void pon(int x, int y, int z, int material);
    }

    private final int suelo, yBase, yCima;
    private static final int HEBRAS = 7;
    private final float[][] hx, hz, hr;      // por altura (desde yBase) y hebra: el centro y el radio
    private final float[] ex, ez;            // el eje del tronco a cada altura
    private final float[] hmax;              // lo que llegan las hebras desde el eje a cada altura
    private final float radioMax;            // lo mas ancho del tronco (con las raices de abajo)
    // las capsulas (raices y ramas): de A a B, radio de ra a rb
    private final List<float[]> caps = new ArrayList<>();
    // las masas de hojas: centro y radios (x = z, y)
    private final List<float[]> masas = new ArrayList<>();
    private final Map<Long, List<Integer>> capsChunk = new HashMap<>(), masasChunk = new HashMap<>();
    private final int minCX, maxCX, minCZ, maxCZ;

    private static volatile ArbolAureo unico;

    public static ArbolAureo get() {
        ArbolAureo a = unico;
        if (a == null) {
            synchronized (ArbolAureo.class) {
                a = unico;
                if (a == null) unico = a = new ArbolAureo(Mapa.get());
            }
        }
        return a;
    }

    public ArbolAureo(Mapa m) {
        SplittableRandom r = new SplittableRandom(20262026L);
        // el suelo: la media del diseno alrededor (en el centro las lomas de las raices hacen un pico)
        double s = 0;
        int n = 0;
        for (int a = 0; a < 16; a++)
            for (double d : new double[]{120, 200}) {
                s += m.altura(CX + Math.cos(a * Math.PI / 8) * d, CZ + Math.sin(a * Math.PI / 8) * d);
                n++;
            }
        suelo = (int) Math.round(s / n);
        yBase = suelo - 30;
        yCima = Math.min(1420, suelo + 860);
        int H = yCima - yBase + 1;
        hx = new float[H][HEBRAS];
        hz = new float[H][HEBRAS];
        hr = new float[H][HEBRAS];
        ex = new float[H];
        ez = new float[H];
        hmax = new float[H];
        double[] fase = new double[HEBRAS];
        for (int k = 0; k < HEBRAS; k++) fase[k] = k * 2 * Math.PI / HEBRAS + (r.nextDouble() - 0.5) * 0.4;
        float rmax = 0;
        for (int i = 0; i < H; i++) {
            int y = yBase + i;
            double t = (double) i / (H - 1);
            double sobre = Math.max(0, y - suelo);
            // el eje: una S suave
            ex[i] = (float) (CX + 22 * Math.sin(t * 2.1 + 0.5) - 22 * Math.sin(0.5));
            ez[i] = (float) (CZ + 18 * Math.sin(t * 1.7 + 2.0) - 18 * Math.sin(2.0));
            double abre = 80 * Math.pow(Math.max(0, 1 - sobre / 80.0), 2);       // abajo las hebras se abren en raices
            double R = 60 * (1 - 0.35 * t) + abre;
            double rr = 50 * (1 - 0.38 * t) + 16 * Math.pow(Math.max(0, 1 - sobre / 55.0), 2);
            double giro = t * 2 * Math.PI * 0.55;
            for (int k = 0; k < HEBRAS; k++) {
                double a = fase[k] + giro + 0.15 * Math.sin(t * 9 + k);
                double rk = rr * (0.9 + 0.2 * Math.sin(t * 5.3 + k * 1.7));
                hx[i][k] = (float) (ex[i] + Math.cos(a) * R);
                hz[i][k] = (float) (ez[i] + Math.sin(a) * R);
                hr[i][k] = (float) rk;
                rmax = (float) Math.max(rmax, R + rk + 30);
                hmax[i] = (float) Math.max(hmax[i], R + rk + 1);
            }
        }
        radioMax = rmax;
        // las raices: siete, siguiendo lo alto de las lomas del diseno (cos(7a)) hacia fuera
        for (int k = 0; k < 7; k++) {
            double a = k * 2 * Math.PI / 7 + 0.15;
            // la loma mas cercana a ese angulo, a 300 del centro
            double mejor = -1e9, aMejor = a;
            for (double da = -0.4; da <= 0.4; da += 0.02) {
                double h = m.altura(CX + Math.cos(a + da) * 300, CZ + Math.sin(a + da) * 300);
                if (h > mejor) {
                    mejor = h;
                    aMejor = a + da;
                }
            }
            a = aMejor;
            double px = CX + Math.cos(a) * 70, pz = CZ + Math.sin(a) * 70, py = suelo + 20;
            double radio = 42;
            for (double d = 70; d < 980; d += 30) {
                // seguir la loma: de tres angulos, el mas alto
                double mejorA = a, mh = -1e9;
                for (double da = -0.06; da <= 0.06; da += 0.03) {
                    double h = m.altura(CX + Math.cos(a + da) * (d + 30), CZ + Math.sin(a + da) * (d + 30));
                    if (h > mh) {
                        mh = h;
                        mejorA = a + da;
                    }
                }
                a = mejorA;
                double qx = CX + Math.cos(a) * (d + 30), qz = CZ + Math.sin(a) * (d + 30);
                double r2 = Math.max(5, 42 * (1 - (d + 30) / 1000.0));
                double qy = m.altura(qx, qz) + r2 * 0.35 - 2;
                caps.add(new float[]{(float) px, (float) py, (float) pz, (float) qx, (float) qy, (float) qz, (float) radio, (float) r2, CORTEZA});
                // raices pequenas a los lados, de vez en cuando
                if (r.nextDouble() < 0.18 && r2 > 10) {
                    double b = a + (r.nextBoolean() ? 1 : -1) * (0.5 + r.nextDouble() * 0.5);
                    double lx = qx + Math.cos(b) * (60 + r.nextDouble() * 60), lz = qz + Math.sin(b) * (60 + r.nextDouble() * 60);
                    caps.add(new float[]{(float) qx, (float) qy, (float) qz, (float) lx, (float) (m.altura(lx, lz) - 1), (float) lz,
                            (float) (r2 * 0.45), 3, CORTEZA});
                }
                px = qx;
                py = qy;
                pz = qz;
                radio = r2;
            }
        }
        // las ramas: diez enormes que salen de lo alto del tronco hacia fuera y arriba, cada una con sus ramas segundas
        int fin = H - 1;
        double topX = ex[fin], topZ = ez[fin];
        for (int i = 0; i < 10; i++) {
            double phi = i * 2 * Math.PI / 10 + (r.nextDouble() - 0.5) * 0.35;
            double y0 = yCima - 140 + r.nextDouble() * 150;
            double[] p0 = {topX, y0, topZ};
            double[] p1 = mas(p0, phi, 130 + r.nextDouble() * 40, 150 + r.nextDouble() * 40);
            double[] p2 = mas(p1, phi + (r.nextDouble() - 0.5) * 0.3, 190 + r.nextDouble() * 50, 120 + r.nextDouble() * 40);
            double[] p3 = mas(p2, phi + (r.nextDouble() - 0.5) * 0.4, 170 + r.nextDouble() * 60, 40 + r.nextDouble() * 40);
            p3[1] = Math.min(p3[1], TECHO - 60);
            capsula(p0, p1, 38, 26);
            capsula(p1, p2, 26, 15);
            capsula(p2, p3, 15, 7);
            masa(p3[0], p3[1] + 10, p3[2], 52, 20, r);
            double[][] desde = {p1, p2, p3};
            for (int j = 0; j < 3; j++)
                for (int k = 0; k < 3; k++) {
                    double b = phi + (k - 1) * (0.55 + r.nextDouble() * 0.3);
                    double largo = 90 + r.nextDouble() * 90, sube = 30 + r.nextDouble() * 70;
                    double[] q = mas(desde[j], b, largo, sube);
                    q[1] = Math.min(q[1], TECHO - 30);
                    capsula(desde[j], q, j == 0 ? 10 : 7, 3);
                    masa(q[0], q[1] + 6, q[2], 36 + r.nextDouble() * 18, 14 + r.nextDouble() * 6, r);
                }
        }
        // la cupula de la copa: masas repartidas por encima (puntos de Fibonacci), hasta casi el techo
        double cy = 1640, rH = 600, rV = TECHO - 18 - cy;
        int N = 150;
        for (int i = 0; i < N; i++) {
            double yy = 1 - (double) i / (N - 1) * 0.85;        // de arriba (1) hacia el ecuador (0,15)
            double rad = Math.sqrt(Math.max(0, 1 - yy * yy));
            double th = i * Math.PI * (3 - Math.sqrt(5));
            double px = topX + Math.cos(th) * rad * rH, pz = topZ + Math.sin(th) * rad * rH, py = cy + yy * rV;
            masa(px, py, pz, 46 + r.nextDouble() * 14, 15 + r.nextDouble() * 5, r);
        }
        // los indices por chunk
        int[] lim = {Integer.MAX_VALUE, Integer.MIN_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE};
        for (int i = 0; i < caps.size(); i++) {
            float[] c = caps.get(i);
            float rr = Math.max(c[6], c[7]) * 1.12F;
            indexar(capsChunk, i, Math.min(c[0], c[3]) - rr, Math.max(c[0], c[3]) + rr, Math.min(c[2], c[5]) - rr,
                    Math.max(c[2], c[5]) + rr, lim);
        }
        for (int i = 0; i < masas.size(); i++) {
            float[] c = masas.get(i);
            indexar(masasChunk, i, c[0] - c[3] - 3, c[0] + c[3] + 3, c[2] - c[3] - 3, c[2] + c[3] + 3, lim);
        }
        minCX = Math.min(lim[0], Math.floorDiv(CX - (int) radioMax - 40, 16));
        maxCX = Math.max(lim[1], Math.floorDiv(CX + (int) radioMax + 40, 16));
        minCZ = Math.min(lim[2], Math.floorDiv(CZ - (int) radioMax - 40, 16));
        maxCZ = Math.max(lim[3], Math.floorDiv(CZ + (int) radioMax + 40, 16));
    }

    private static double[] mas(double[] p, double phi, double largo, double sube) {
        return new double[]{p[0] + Math.cos(phi) * largo, p[1] + sube, p[2] + Math.sin(phi) * largo};
    }

    private void capsula(double[] a, double[] b, double ra, double rb) {
        caps.add(new float[]{(float) a[0], (float) a[1], (float) a[2], (float) b[0], (float) b[1], (float) b[2], (float) ra, (float) rb, CORTEZA});
    }

    /** Una masa de hojas: varias bolas que se solapan alrededor (no un disco suelto). */
    private void masa(double x, double y, double z, double rxz, double ry, SplittableRandom r) {
        int n = 3 + r.nextInt(3);
        for (int i = 0; i < n; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = i == 0 ? 0 : rxz * (0.35 + 0.35 * r.nextDouble());
            double bx = x + Math.cos(a) * d, bz = z + Math.sin(a) * d, by = y + (r.nextDouble() - 0.4) * ry * 0.8;
            double rr = rxz * (i == 0 ? 0.75 : 0.45 + 0.25 * r.nextDouble());
            double rv = Math.max(ry * 1.15, rr * (0.55 + 0.2 * r.nextDouble()));
            masas.add(new float[]{(float) bx, (float) Math.min(by, TECHO - rv), (float) bz, (float) rr, (float) rv, (float) r.nextInt(1 << 20)});
        }
    }

    private static void indexar(Map<Long, List<Integer>> idx, int i, double x0, double x1, double z0, double z1, int[] lim) {
        int a0 = Math.floorDiv((int) Math.floor(x0), 16), a1 = Math.floorDiv((int) Math.ceil(x1), 16);
        int b0 = Math.floorDiv((int) Math.floor(z0), 16), b1 = Math.floorDiv((int) Math.ceil(z1), 16);
        lim[0] = Math.min(lim[0], a0);
        lim[1] = Math.max(lim[1], a1);
        lim[2] = Math.min(lim[2], b0);
        lim[3] = Math.max(lim[3], b1);
        for (int a = a0; a <= a1; a++)
            for (int b = b0; b <= b1; b++) idx.computeIfAbsent(clave(a, b), k -> new ArrayList<>()).add(i);
    }

    private static long clave(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xFFFFFFFFL);
    }

    /** Si el arbol tiene algo en el chunk (cx, cz). */
    public boolean toca(int cx, int cz) {
        if (cx < minCX || cx > maxCX || cz < minCZ || cz > maxCZ) return false;
        long k = clave(cx, cz);
        if (capsChunk.containsKey(k) || masasChunk.containsKey(k)) return true;
        double dx = cx * 16 + 8 - CX, dz = cz * 16 + 8 - CZ;
        return dx * dx + dz * dz < (radioMax + 30) * (radioMax + 30);
    }

    public int suelo() {
        return suelo;
    }

    /** Lo mas alto del arbol en la columna (x, z) y si es hoja (para los dibujos desde arriba); null si no hay nada. */
    public int[] cimaEn(double x, double z) {
        int mejor = Integer.MIN_VALUE, mat = 0;
        long k = clave(Math.floorDiv((int) Math.floor(x), 16), Math.floorDiv((int) Math.floor(z), 16));
        List<Integer> ms = masasChunk.get(k);
        if (ms != null)
            for (int i : ms) {
                float[] c = masas.get(i);
                double ex2 = (x - c[0]) / c[3], ez2 = (z - c[2]) / c[3], q = 1 - ex2 * ex2 - ez2 * ez2;
                if (q <= 0) continue;
                int top = (int) (c[1] + c[4] * Math.sqrt(q));
                if (top > mejor) {
                    mejor = top;
                    mat = COPA;
                }
            }
        List<Integer> cs = capsChunk.get(k);
        if (cs != null)
            for (int i : cs) {
                float[] c = caps.get(i);
                double vx = c[3] - c[0], vz = c[5] - c[2], l2 = vx * vx + vz * vz;
                double t = l2 > 0 ? Math.max(0, Math.min(1, ((x - c[0]) * vx + (z - c[2]) * vz) / l2)) : 0;
                double qx = c[0] + vx * t - x, qz = c[2] + vz * t - z, r = c[6] + (c[7] - c[6]) * t;
                if (qx * qx + qz * qz > r * r) continue;
                int top = (int) (c[1] + (c[4] - c[1]) * t + r);
                if (top > mejor) {
                    mejor = top;
                    mat = CORTEZA;
                }
            }
        int i = hx.length - 1;
        if ((x - ex[i]) * (x - ex[i]) + (z - ez[i]) * (z - ez[i]) < hmax[i] * hmax[i] && yCima > mejor) {
            mejor = yCima;
            mat = CORTEZA;
        }
        return mat == 0 ? null : new int[]{mejor, mat};
    }

    /** Si la columna (x, z) puede tener algo del arbol (para no mirar el resto). */
    public boolean cerca(double x, double z) {
        int kx = Math.floorDiv((int) Math.floor(x), 16), kz = Math.floorDiv((int) Math.floor(z), 16);
        return kx >= minCX && kx <= maxCX && kz >= minCZ && kz <= maxCZ;
    }

    /**
     * Lo del arbol en la columna (x, z) como tramos, para la lejania (parte 9d): el tronco, las raices y las ramas pisan lo
     * que haya (como en el juego); las hojas, solo el aire. Macizo (de lejos no se ve que por dentro esta hueco) y alguna
     * hoja de las que dan luz arriba de cada masa.
     */
    public void tramos(double x, double z, Lejanos.Tramos t) {
        if (!cerca(x, z)) return;
        int kx = Math.floorDiv((int) Math.floor(x), 16), kz = Math.floorDiv((int) Math.floor(z), 16);
        // 1) el tronco: las alturas en las que la columna cae dentro de alguna hebra
        double dx = x - CX, dz = z - CZ;
        if (dx * dx + dz * dz < (radioMax + 30) * (radioMax + 30)) {
            int desde = -1;
            for (int i = 0; i <= hx.length; i++) {
                boolean dentro = false;
                if (i < hx.length && (x - ex[i]) * (x - ex[i]) + (z - ez[i]) * (z - ez[i]) <= hmax[i] * hmax[i])
                    for (int k = 0; k < HEBRAS && !dentro; k++) {
                        double ax = x - hx[i][k], az = z - hz[i][k];
                        dentro = ax * ax + az * az <= hr[i][k] * hr[i][k];
                    }
                if (dentro && desde < 0) desde = i;
                else if (!dentro && desde >= 0) {
                    t.poner(yBase + desde, yBase + i - 1, Lejanos.A_CORTEZA, true);
                    desde = -1;
                }
            }
        }
        // 2) las raices y las ramas: lo que la columna atraviesa de cada capsula
        List<Integer> cs = capsChunk.get(clave(kx, kz));
        if (cs != null)
            for (int i : cs) {
                float[] c = caps.get(i);
                double ax = c[0], ay = c[1], az = c[2], vx = c[3] - ax, vy = c[4] - ay, vz = c[5] - az;
                double ra = c[6], rb = c[7], rr = Math.max(ra, rb), l2 = vx * vx + vy * vy + vz * vz;
                // de lado, lejos de la capsula: nada
                double hx2 = Math.max(0, Math.max(Math.min(ax, c[3]) - rr - x, x - Math.max(ax, c[3]) - rr));
                double hz2 = Math.max(0, Math.max(Math.min(az, c[5]) - rr - z, z - Math.max(az, c[5]) - rr));
                if (hx2 > 0 || hz2 > 0) continue;
                int ya = (int) Math.floor(Math.min(ay, c[4]) - rr), yb = Math.min(TECHO, (int) Math.ceil(Math.max(ay, c[4]) + rr));
                int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
                for (int y = ya; y <= yb; y++) {
                    double px = x - ax, py = y + 0.5 - ay, pz = z - az;
                    double tt = l2 > 0 ? Math.max(0, Math.min(1, (px * vx + py * vy + pz * vz) / l2)) : 0;
                    double qx = px - vx * tt, qy = py - vy * tt, qz = pz - vz * tt, rad = ra + (rb - ra) * tt;
                    if (qx * qx + qy * qy + qz * qz <= rad * rad) {
                        if (y < lo) lo = y;
                        hi = y;
                    }
                }
                if (lo <= hi) t.poner(lo, hi, Lejanos.A_CORTEZA, true);
            }
        // 3) las hojas: lo que la columna atraviesa de cada masa (solo donde hay aire)
        List<Integer> ms = masasChunk.get(clave(kx, kz));
        if (ms != null)
            for (int i : ms) {
                float[] c = masas.get(i);
                double ex2 = (x - c[0]) / c[3], ez2 = (z - c[2]) / c[3], q = 1 - ex2 * ex2 - ez2 * ez2;
                if (q <= 0) continue;
                double h = c[4] * Math.sqrt(q);
                int lo = (int) Math.floor(c[1] - h), hi = Math.min(TECHO, (int) Math.floor(c[1] + h));
                if (lo > hi) continue;
                boolean luz = Terreno.azar((int) Math.floor(x), hi, (int) Math.floor(z), (int) c[5]) > 0.96;
                t.poner(lo, luz ? hi - 1 : hi, Lejanos.A_COPA, false);
                if (luz) t.poner(hi, hi, Lejanos.A_LUZ, false);
            }
    }

    /** Un dibujo del arbol (ARGB, fila a fila de arriba abajo). */
    public record Silueta(int ancho, int alto, int[] argb, double x0, double y0, double bloquesPorPixel) {}

    /**
     * El arbol entero visto de lado (desde el sur, sin perspectiva), con luz y sombra (parte 9e): la silueta que se dibuja en
     * el cielo cuando el arbol queda mas lejos de lo que se ve (asi se ve desde todo el mapa, como en Elden Ring). Sale de la
     * misma geometria: las hebras del tronco, las capsulas y las masas de hojas, con un z-buffer.
     */
    public Silueta silueta(int ancho, int colorHojas, int colorCorteza) {
        double x0 = CX - 860, x1 = CX + 860, y0 = suelo - 70, y1 = TECHO + 12;
        double bpp = (x1 - x0) / ancho;
        int alto = (int) Math.ceil((y1 - y0) / bpp);
        float[] z = new float[ancho * alto];
        java.util.Arrays.fill(z, Float.NEGATIVE_INFINITY);
        int[] px = new int[ancho * alto];
        double[] luz = {-0.45, 0.72, 0.53};
        // el tronco: cada 2 de alto, las hebras como discos (la mitad de delante)
        for (int i = 0; i < hx.length; i += 2) {
            double y = yBase + i;
            for (int k = 0; k < HEBRAS; k++)
                esfera(z, px, ancho, alto, x0, y0, bpp, hx[i][k], y, hz[i][k], hr[i][k], 2.5, colorCorteza, false, luz, 0);
        }
        // las raices y las ramas: esferas a lo largo de cada capsula
        for (float[] c : caps) {
            double l = Math.sqrt((c[3] - c[0]) * (c[3] - c[0]) + (c[4] - c[1]) * (c[4] - c[1]) + (c[5] - c[2]) * (c[5] - c[2]));
            int n = Math.max(2, (int) (l / Math.max(2, Math.min(c[6], c[7]) * 0.5)));
            for (int j = 0; j <= n; j++) {
                double t = (double) j / n;
                esfera(z, px, ancho, alto, x0, y0, bpp, c[0] + (c[3] - c[0]) * t, c[1] + (c[4] - c[1]) * t, c[2] + (c[5] - c[2]) * t,
                        c[6] + (c[7] - c[6]) * t, 0, colorCorteza, false, luz, 0);
            }
        }
        // las hojas
        for (float[] m : masas)
            esfera(z, px, ancho, alto, x0, y0, bpp, m[0], m[1], m[2], m[3], m[4], colorHojas, true, luz, (int) m[5]);
        return new Silueta(ancho, alto, px, x0, y0, bpp);
    }

    /**
     * Una esfera (o un elipsoide de radios r, rv; o un disco si rv &lt; 0: alto fijo) en el dibujo: la cara de delante con su
     * luz; las hojas con motas.
     */
    private static void esfera(float[] zb, int[] px, int ancho, int alto, double x0, double y0, double bpp, double cx, double cy,
                               double cz, double r, double rv, int color, boolean hojas, double[] luz, int sal) {
        if (rv <= 0) rv = r;
        boolean disco = rv == 2.5 && !hojas;
        int a0 = (int) Math.floor((cx - r - x0) / bpp), a1 = (int) Math.ceil((cx + r - x0) / bpp);
        int b0 = (int) Math.floor((y0 + alto * bpp - (cy + rv)) / bpp), b1 = (int) Math.ceil((y0 + alto * bpp - (cy - rv)) / bpp);
        for (int b = Math.max(0, b0); b <= Math.min(alto - 1, b1); b++)
            for (int a = Math.max(0, a0); a <= Math.min(ancho - 1, a1); a++) {
                double wx = x0 + (a + 0.5) * bpp, wy = y0 + (alto - b - 0.5) * bpp;
                double dx = (wx - cx) / r, dy = (wy - cy) / rv;
                double q = disco ? 1 - dx * dx : 1 - dx * dx - dy * dy;
                if (q <= 0 || disco && Math.abs(wy - cy) > 1.5) continue;
                double dz = Math.sqrt(q);
                float zz = (float) (cz + dz * r);
                int k = b * ancho + a;
                if (zz <= zb[k]) continue;
                zb[k] = zz;
                double nx = dx, ny = disco ? 0 : dy * r / rv, nz = dz, nl = Math.sqrt(nx * nx + ny * ny + nz * nz);
                double l = Math.max(0, (nx * luz[0] + ny * luz[1] + nz * luz[2]) / nl);
                double f = 0.42 + 0.68 * l;
                if (hojas) {
                    double az = Terreno.azar(a, b, sal, 7);
                    f *= 0.82 + 0.3 * az;
                    if (az > 0.985) f = 1.5;
                }
                int rr = (int) Math.min(255, ((color >> 16) & 255) * f), gg = (int) Math.min(255, ((color >> 8) & 255) * f),
                        bb = (int) Math.min(255, (color & 255) * f);
                px[k] = 0xFF000000 | rr << 16 | gg << 8 | bb;
            }
    }

    /** Pinta lo del arbol que cae en el chunk (cx, cz). */
    public void pintar(int cx, int cz, Pintor p) {
        int x0 = cx * 16, z0 = cz * 16;
        // 1) el tronco: las hebras a cada altura
        double dx = x0 + 8 - CX, dz = z0 + 8 - CZ;
        if (dx * dx + dz * dz < (radioMax + 30) * (radioMax + 30)) {
            for (int i = 0; i < hx.length; i++) {
                int y = yBase + i;
                // el punto del chunk mas cercano al eje: si queda mas lejos que las hebras, nada a esta altura
                double qx = Math.max(x0, Math.min(x0 + 16, ex[i])), qz = Math.max(z0, Math.min(z0 + 16, ez[i]));
                if ((qx - ex[i]) * (qx - ex[i]) + (qz - ez[i]) * (qz - ez[i]) > hmax[i] * hmax[i]) continue;
                for (int lz = 0; lz < 16; lz++)
                    for (int lx = 0; lx < 16; lx++) {
                        double x = x0 + lx + 0.5, z = z0 + lz + 0.5;
                        double hondo = -1e9;          // lo que la columna se mete en la hebra mas cercana (+ dentro)
                        for (int k = 0; k < HEBRAS; k++) {
                            double ax = x - hx[i][k], az = z - hz[i][k], r = hr[i][k];
                            double dist2 = ax * ax + az * az;
                            if (dist2 > r * r * 1.21) continue;
                            double dist = Math.sqrt(dist2), d;
                            if (dist < r * 0.88) d = r - dist;
                            else {
                                // la corteza con surcos que suben en espiral (si no, cada hebra era un tubo liso)
                                double th = Math.atan2(az, ax);
                                d = r * (1 + 0.065 * Math.sin(7 * th + y * 0.045 + k * 1.3) + 0.03 * Math.sin(13 * th - y * 0.08 + k)) - dist;
                            }
                            if (d > hondo) hondo = d;
                        }
                        if (hondo < 0) continue;
                        // por dentro, hueco (asi no son decenas de millones de bloques que nadie ve); abajo, macizo
                        if (hondo > 9 && y > suelo + 6) continue;
                        p.pon(x0 + lx, y, z0 + lz, hondo < 4 ? CORTEZA : TRONCO);
                    }
            }
        }
        // 2) las raices y las ramas
        List<Integer> cs = capsChunk.get(clave(cx, cz));
        if (cs != null) for (int i : cs) capsulaEn(caps.get(i), x0, z0, p);
        // 3) las hojas
        List<Integer> ms = masasChunk.get(clave(cx, cz));
        if (ms != null) for (int i : ms) masaEn(masas.get(i), x0, z0, p);
    }

    private void capsulaEn(float[] c, int x0, int z0, Pintor p) {
        double ax = c[0], ay = c[1], az = c[2], bx = c[3], by = c[4], bz = c[5], ra = c[6], rb = c[7];
        double rr = Math.max(ra, rb) * 1.12;          // con los surcos, algo mas
        int xa = Math.max(x0, (int) Math.floor(Math.min(ax, bx) - rr)), xb = Math.min(x0 + 15, (int) Math.ceil(Math.max(ax, bx) + rr));
        int za = Math.max(z0, (int) Math.floor(Math.min(az, bz) - rr)), zb = Math.min(z0 + 15, (int) Math.ceil(Math.max(az, bz) + rr));
        int ya = (int) Math.floor(Math.min(ay, by) - rr), yb = Math.min(TECHO, (int) Math.ceil(Math.max(ay, by) + rr));
        double vx = bx - ax, vy = by - ay, vz = bz - az, l2 = vx * vx + vy * vy + vz * vz, largo = Math.sqrt(l2);
        // dos ejes perpendiculares a la capsula, para los surcos de la corteza alrededor
        double ux, uy, uz;
        if (Math.abs(vy) < 0.9 * largo) {
            ux = vz;
            uy = 0;
            uz = -vx;
        } else {
            ux = 0;
            uy = -vz;
            uz = vy;
        }
        double ul = Math.max(1e-9, Math.sqrt(ux * ux + uy * uy + uz * uz));
        ux /= ul;
        uy /= ul;
        uz /= ul;
        double wx = (vy * uz - vz * uy) / Math.max(1e-9, largo), wy = (vz * ux - vx * uz) / Math.max(1e-9, largo),
                wz = (vx * uy - vy * ux) / Math.max(1e-9, largo);
        double fase = (c[0] * 0.37 + c[2] * 0.21) % 6.28, hondura = Math.min(0.09, 0.012 * Math.max(ra, rb));
        for (int x = xa; x <= xb; x++)
            for (int z = za; z <= zb; z++)
                for (int y = ya; y <= yb; y++) {
                    double px = x + 0.5 - ax, py = y + 0.5 - ay, pz = z + 0.5 - az;
                    double t = l2 > 0 ? Math.max(0, Math.min(1, (px * vx + py * vy + pz * vz) / l2)) : 0;
                    double qx = px - vx * t, qy = py - vy * t, qz = pz - vz * t;
                    double rad = ra + (rb - ra) * t;
                    double d2 = qx * qx + qy * qy + qz * qz;
                    if (d2 > rad * rad * 1.21) continue;
                    double dist = Math.sqrt(d2);
                    if (dist > rad * (1 - 1.5 * hondura)) {
                        // los surcos (solo cerca de la superficie): siguen la rama dando una vuelta lenta
                        double th = Math.atan2(qx * wx + qy * wy + qz * wz, qx * ux + qy * uy + qz * uz);
                        rad *= 1 + hondura * Math.sin(6 * th + t * largo * 0.05 + fase) + hondura * 0.4 * Math.sin(11 * th - t * largo * 0.09);
                        if (dist > rad) continue;
                    }
                    double hondo = rad - dist;
                    if (hondo > 9) continue;                 // las ramas gordas, huecas por dentro
                    p.pon(x, y, z, hondo < 3 ? CORTEZA : TRONCO);
                }
    }

    private void masaEn(float[] k, int x0, int z0, Pintor p) {
        double cx = k[0], cy = k[1], cz = k[2], rxz = k[3], ry = k[4];
        int sal = (int) k[5];
        int xa = Math.max(x0, (int) Math.floor(cx - rxz - 2)), xb = Math.min(x0 + 15, (int) Math.ceil(cx + rxz + 2));
        int za = Math.max(z0, (int) Math.floor(cz - rxz - 2)), zb = Math.min(z0 + 15, (int) Math.ceil(cz + rxz + 2));
        int ya = (int) Math.floor(cy - ry - 2), yb = Math.min(TECHO, (int) Math.ceil(cy + ry + 2));
        for (int x = xa; x <= xb; x++)
            for (int z = za; z <= zb; z++)
                for (int y = ya; y <= yb; y++) {
                    double ex = (x + 0.5 - cx) / rxz, ey = (y + 0.5 - cy) / ry, ez = (z + 0.5 - cz) / rxz;
                    double rho2 = ex * ex + ey * ey + ez * ez;
                    if (rho2 > 1.35) continue;
                    double az = Terreno.azar(x, y, z, sal);
                    // lo que falta hasta la superficie (en bloques): (1 - rho2) / |grad rho2|
                    double gr = 2 * Math.sqrt(ex * ex / (rxz * rxz) + ey * ey / (ry * ry) + ez * ez / (rxz * rxz));
                    double hondo = gr > 1e-6 ? (1 - rho2) / gr : 99;
                    if (rho2 <= 1.0) {
                        // una cascara de hojas de 5 con huecos (dentro, casi vacio: no se ve)
                        if (hondo < 5 ? az > 0.22 : az > 0.985) p.pon(x, y, z, az > 0.995 ? LUZ : COPA);
                    } else if (hondo > -2.5 && ey > -0.3 && az > 0.9) {
                        p.pon(x, y, z, RACIMO);
                    }
                }
    }
}
