package com.darkcraft.mapa;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.SplittableRandom;

/**
 * Los arboles aureos pequenos (parte 10l; respuestas 34 a 36 del formulario de 40 preguntas: "de 60 a 80 bloques", "unos pocos
 * alrededor del grande y uno en cada region", "dan luz de noche, hojas de oro que caen, raices grandes al pie"; "como los de
 * Elden Ring, con su toque de transparencia"): como el arbol aureo, pero de 60 a 80 bloques. El tronco de tres hebras que se
 * retuercen, de seis a ocho raices grandes que salen arqueadas por el suelo, cinco a siete ramas que se abren y una copa de
 * masas de hojas de oro: por fuera, una capa de hojas aureas de luz (translucidas, {@code hojas_aureo_velo}: dan luz de noche y
 * dejan ver lo de dentro), dentro las de la copa del grande y alguna aurea que da luz, y racimos en el borde. Las hojas que
 * caen las suelta el cliente ({@code client/mapa/AireRegiones}).
 *
 * <p>Los sitios se buscaron fuera del juego (llanos, en tierra, lejos de los rios, los caminos, las obras, la grieta, el
 * pantano, el oasis, los huesos y las raices del arbol grande): seis alrededor del arbol aureo, entre sus raices, y uno en cada
 * region (menos el Corazon, que ya tiene los suyos, y las Simas, que es bajo tierra). Solo Java (se prueba fuera del
 * juego); se puede usar desde varios hilos (no cambia).</p>
 */
public final class ArbolesAureos {
    /** Los sitios (x, z). */
    public static final int[][] SITIOS = {
            // alrededor del arbol aureo (entre sus raices, a unos 1.000)
            {1456, -1388}, {627, -700}, {46, -1029}, {-349, -1753}, {210, -2666}, {1434, -2254},
            // uno en cada region
            {-4200, 5000},      // Prados de Velmora
            {100, 9900},        // Hondaraiz
            {-4760, 2604},      // Llanos de los Ecos
            {-7520, -400},      // Aurelia (en una isla del lago)
            {-8900, -4600},     // Sauceluto
            {-10020, 3188},     // Cefiro
            {-1400, -2600},     // Altiplano de Orvanne
            {-3900, -4400},     // Lithar
            {-6063, -7245},     // Monte Fragua (en la ladera, junto al crater)
            {-9440, -7800},     // Yermo de Arena
            {-1000, -6080},     // Ferrogris
            {2662, -7673},      // Cumbres de Nevermar
            {8332, -9156},      // Campos de Escarcha
            {6320, 1800},       // Paramo Carmesi (en lo alto)
            {10840, -3640},     // Ciudad Portuaria (parte 10o, respuesta 48: "en una plaza": la de la ciudad alta, al sur del rio)
            {3800, -1400},      // Penumbra de Vael
            {7400, 6800},       // Cienaga de Morvos
            {1800, 5400},       // Brezales de los Tumulos
    };
    /** Los materiales: corteza, hojas de la copa, hojas aureas que dan luz, racimos y hojas de luz translucidas. */
    public static final int CORTEZA = 1, COPA = 3, LUZ = 4, RACIMO = 5, VELO = 6;

    public interface Pintor {
        void pon(int x, int y, int z, int material);
    }

    /** Uno: su sitio, su suelo y alto, las capsulas (corteza) y las masas de hojas, y su caja. */
    static final class Uno {
        final int x, z, suelo, alto;
        final List<float[]> caps = new ArrayList<>();     // ax ay az bx by bz ra rb
        final List<float[]> masas = new ArrayList<>();    // cx cy cz rh rv sal
        double copaX, copaZ, copaY, copaR;
        int x0 = Integer.MAX_VALUE, x1 = Integer.MIN_VALUE, z0 = Integer.MAX_VALUE, z1 = Integer.MIN_VALUE;

        Uno(int x, int z, int suelo, int alto) {
            this.x = x;
            this.z = z;
            this.suelo = suelo;
            this.alto = alto;
        }

        void caja(double a, double b, double c, double d) {
            x0 = (int) Math.min(x0, Math.floor(a));
            x1 = (int) Math.max(x1, Math.ceil(b));
            z0 = (int) Math.min(z0, Math.floor(c));
            z1 = (int) Math.max(z1, Math.ceil(d));
        }

        void capsula(double ax, double ay, double az, double bx, double by, double bz, double ra, double rb) {
            caps.add(new float[]{(float) ax, (float) ay, (float) az, (float) bx, (float) by, (float) bz, (float) ra, (float) rb});
            double r = Math.max(ra, rb) + 1;
            caja(Math.min(ax, bx) - r, Math.max(ax, bx) + r, Math.min(az, bz) - r, Math.max(az, bz) + r);
        }

        void masa(double cx, double cy, double cz, double rh, double rv, SplittableRandom r) {
            masas.add(new float[]{(float) cx, (float) cy, (float) cz, (float) rh, (float) rv, (float) r.nextInt(1 << 20)});
            caja(cx - rh * 1.2 - 1, cx + rh * 1.2 + 1, cz - rh * 1.2 - 1, cz + rh * 1.2 + 1);
        }
    }

    private static volatile ArbolesAureos unica;

    public static ArbolesAureos get() {
        ArbolesAureos a = unica;
        if (a == null) {
            synchronized (ArbolesAureos.class) {
                a = unica;
                if (a == null) unica = a = new ArbolesAureos(Terreno.get());
            }
        }
        return a;
    }

    private final List<Uno> arboles = new ArrayList<>();
    private final Map<Long, List<Integer>> porChunk = new HashMap<>();

    public ArbolesAureos(Terreno T) {
        for (int i = 0; i < SITIOS.length; i++) {
            SplittableRandom r = new SplittableRandom(0xA0E0L + i * 7919L);
            int x = SITIOS[i][0], z = SITIOS[i][1];
            int suelo = (int) Math.round(T.altura(x + 0.5, z + 0.5));
            Uno u = new Uno(x, z, suelo, 60 + r.nextInt(21));
            hacer(T, u, r);
            arboles.add(u);
            for (int a = Math.floorDiv(u.x0, 16); a <= Math.floorDiv(u.x1, 16); a++)
                for (int b = Math.floorDiv(u.z0, 16); b <= Math.floorDiv(u.z1, 16); b++)
                    porChunk.computeIfAbsent(clave(a, b), k -> new ArrayList<>()).add(i);
        }
    }

    private static long clave(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xFFFFFFFFL);
    }

    /** La geometria de un arbol: tronco, raices, ramas y copa. */
    private static void hacer(Terreno T, Uno u, SplittableRandom r) {
        double H = u.alto, y0 = u.suelo;
        double cx = u.x + 0.5, cz = u.z + 0.5;
        // el tronco: tres hebras que se retuercen alrededor de un eje algo inclinado
        double fuste = H * (0.55 + 0.06 * r.nextDouble());
        double inclina = 2 + 3 * r.nextDouble(), hacia = r.nextDouble() * Math.PI * 2;
        int hebras = 3;
        double[] fase = new double[hebras];
        for (int k = 0; k < hebras; k++) fase[k] = k * 2 * Math.PI / hebras + (r.nextDouble() - 0.5) * 0.5;
        int pasos = 10;
        double topX = cx, topZ = cz, topY = y0 + fuste;
        for (int k = 0; k < hebras; k++) {
            double px = 0, py = 0, pz = 0, pr = 0;
            for (int i = 0; i <= pasos; i++) {
                double t = (double) i / pasos;
                double ex = cx + Math.cos(hacia) * inclina * Math.pow(t, 1.5), ez = cz + Math.sin(hacia) * inclina * Math.pow(t, 1.5);
                double ang = fase[k] + t * Math.PI * 2 * 0.65;
                // (gordo abajo: el pie se abre hacia las raices)
                double pie = Math.pow(Math.max(0, 1 - t / 0.22), 2);
                double R = 3.2 - 1.8 * t + 2.2 * pie, rad = 3.5 - 1.9 * t + 1.0 * pie;
                double x = ex + Math.cos(ang) * R, z = ez + Math.sin(ang) * R, y = y0 - 3 + t * (fuste + 3);
                if (i > 0) u.capsula(px, py, pz, x, y, z, pr, rad);
                px = x;
                py = y;
                pz = z;
                pr = rad;
                if (i == pasos) {
                    topX = ex;
                    topZ = ez;
                }
            }
        }
        // las raices: de seis a ocho, grandes, arqueadas por el suelo (lo siguen)
        int nr = 6 + r.nextInt(3);
        for (int k = 0; k < nr; k++) {
            double a = k * 2 * Math.PI / nr + (r.nextDouble() - 0.5) * 0.5;
            double px = cx + Math.cos(a) * 3.5, pz = cz + Math.sin(a) * 3.5, py = y0 + 4.5, pr = 4.2;
            double[] largos = {8 + 4 * r.nextDouble(), 8 + 4 * r.nextDouble(), 7 + 4 * r.nextDouble(), 6 + 4 * r.nextDouble()};
            double[] sobre = {3.6, 2.4, 0.9, -1.2}, radios = {3.1, 2.2, 1.3, 0.7};
            for (int s = 0; s < largos.length; s++) {
                a += (r.nextDouble() - 0.5) * 0.35;
                double x = px + Math.cos(a) * largos[s], z = pz + Math.sin(a) * largos[s];
                double y = T.altura(x, z) - 0.5 + sobre[s];
                u.capsula(px, py, pz, x, y, z, pr, radios[s]);
                // una raiz pequena a un lado, a veces
                if (s == 1 && r.nextDouble() < 0.5) {
                    double b = a + (r.nextBoolean() ? 0.9 : -0.9), qx = x + Math.cos(b) * 6, qz = z + Math.sin(b) * 6;
                    u.capsula(x, y, z, qx, T.altura(qx, qz) - 1, qz, radios[s] * 0.6, 0.5);
                }
                px = x;
                py = y;
                pz = z;
                pr = radios[s];
            }
        }
        // las ramas: de cinco a siete que salen de lo alto del tronco y se abren hacia arriba, con una rama segunda cada una
        int nb = 5 + r.nextInt(3);
        double a0 = r.nextDouble() * Math.PI * 2;
        for (int k = 0; k < nb; k++) {
            double b = a0 + k * 2 * Math.PI / nb + (r.nextDouble() - 0.5) * 0.4;
            double qx = topX + Math.cos(b) * 1.2, qz = topZ + Math.sin(b) * 1.2, qy = topY - 1 - 3 * r.nextDouble();
            double l1 = H * (0.15 + 0.05 * r.nextDouble()), s1 = H * (0.10 + 0.05 * r.nextDouble());
            double x1 = qx + Math.cos(b) * l1, z1 = qz + Math.sin(b) * l1, y1 = qy + s1;
            u.capsula(qx, qy, qz, x1, y1, z1, 2.0, 1.3);
            double b2 = b + (r.nextDouble() - 0.5) * 0.5;
            double l2 = H * (0.12 + 0.05 * r.nextDouble()), s2 = H * (0.07 + 0.04 * r.nextDouble());
            double x2 = x1 + Math.cos(b2) * l2, z2 = z1 + Math.sin(b2) * l2, y2 = y1 + s2;
            u.capsula(x1, y1, z1, x2, y2, z2, 1.3, 0.7);
            u.masa(x2, y2 + 2, z2, H * (0.12 + 0.03 * r.nextDouble()), H * (0.07 + 0.02 * r.nextDouble()), r);
            double b3 = b + (r.nextBoolean() ? 0.7 : -0.7);
            double x3 = x1 + Math.cos(b3) * H * 0.1, z3 = z1 + Math.sin(b3) * H * 0.1, y3 = y1 + H * 0.1;
            u.capsula(x1, y1, z1, x3, y3, z3, 0.9, 0.5);
            u.masa(x3, y3 + 2, z3, H * (0.1 + 0.03 * r.nextDouble()), H * (0.065 + 0.02 * r.nextDouble()), r);
        }
        // la cupula de la copa: masas repartidas por encima (puntos de Fibonacci)
        double copaY = y0 + H * 0.78, rH = H * 0.34, rV = H * 0.15;
        int N = 14;
        for (int i = 0; i < N; i++) {
            double yy = 1 - (double) i / (N - 1) * 0.9;
            double rad = Math.sqrt(Math.max(0, 1 - yy * yy));
            double th = i * Math.PI * (3 - Math.sqrt(5)) + a0;
            u.masa(topX + Math.cos(th) * rad * rH, copaY + yy * rV, topZ + Math.sin(th) * rad * rH, H * (0.12 + 0.03 * r.nextDouble()),
                    H * (0.07 + 0.02 * r.nextDouble()), r);
        }
        u.copaX = topX;
        u.copaZ = topZ;
        u.copaY = y0 + H * 0.62;
        u.copaR = rH;
    }

    /** Si algun arbol tiene algo en el chunk (cx, cz). */
    public boolean toca(int cx, int cz) {
        return porChunk.containsKey(clave(cx, cz));
    }

    /** Si (x, z) esta a menos de {@code margen} bloques de la caja de algun arbol (para que no crezcan otros dentro). */
    public boolean cerca(double x, double z, double margen) {
        int a0 = Math.floorDiv((int) Math.floor(x - margen), 16), a1 = Math.floorDiv((int) Math.floor(x + margen), 16);
        int b0 = Math.floorDiv((int) Math.floor(z - margen), 16), b1 = Math.floorDiv((int) Math.floor(z + margen), 16);
        for (int a = a0; a <= a1; a++)
            for (int b = b0; b <= b1; b++) {
                List<Integer> l = porChunk.get(clave(a, b));
                if (l == null) continue;
                for (int i : l) {
                    Uno u = arboles.get(i);
                    if (x >= u.x0 - margen && x <= u.x1 + margen && z >= u.z0 - margen && z <= u.z1 + margen) return true;
                }
            }
        return false;
    }

    /** Si el punto (x, y, z) cae dentro de la corteza (tronco, raices o ramas) de algun arbol (para las pruebas). */
    public boolean corteza(double x, double y, double z) {
        List<Integer> l = porChunk.get(clave(Math.floorDiv((int) Math.floor(x), 16), Math.floorDiv((int) Math.floor(z), 16)));
        if (l == null) return false;
        for (int i : l) {
            Uno u = arboles.get(i);
            for (float[] c : u.caps) {
                double ax = c[0], ay = c[1], az = c[2], vx = c[3] - ax, vy = c[4] - ay, vz = c[5] - az;
                double l2 = vx * vx + vy * vy + vz * vz, px = x - ax, py = y - ay, pz = z - az;
                double t = l2 > 0 ? Math.max(0, Math.min(1, (px * vx + py * vy + pz * vz) / l2)) : 0;
                double qx = px - vx * t, qy = py - vy * t, qz = pz - vz * t, r = c[6] + (c[7] - c[6]) * t + 1;
                if (qx * qx + qy * qy + qz * qz <= r * r) return true;
            }
        }
        return false;
    }

    /** Las copas (para las hojas que caen): x, y (lo bajo de la copa), z y el radio de cada una. */
    public List<double[]> copas() {
        List<double[]> l = new ArrayList<>();
        for (Uno u : arboles) l.add(new double[]{u.copaX, u.copaY, u.copaZ, u.copaR, u.alto});
        return l;
    }

    /** Los sitios de la base de cada arbol (x, suelo, z, alto): para las pruebas. */
    public List<int[]> bases() {
        List<int[]> l = new ArrayList<>();
        for (Uno u : arboles) l.add(new int[]{u.x, u.suelo, u.z, u.alto});
        return l;
    }

    /** Lo que cae en el chunk (cx, cz) de cada arbol: la corteza y las hojas. */
    public void pintar(int cx, int cz, Pintor p) {
        List<Integer> l = porChunk.get(clave(cx, cz));
        if (l == null) return;
        int bx0 = cx * 16, bz0 = cz * 16;
        for (int i : l) {
            Uno u = arboles.get(i);
            for (float[] c : u.caps) capsula(c, bx0, bz0, p);
            for (float[] m : u.masas) masa(m, bx0, bz0, p);
        }
    }

    private static void capsula(float[] c, int bx0, int bz0, Pintor p) {
        double ax = c[0], ay = c[1], az = c[2], vx = c[3] - ax, vy = c[4] - ay, vz = c[5] - az;
        double rr = Math.max(c[6], c[7]), l2 = vx * vx + vy * vy + vz * vz;
        int x0 = Math.max(bx0, (int) Math.floor(Math.min(ax, c[3]) - rr)), x1 = Math.min(bx0 + 15, (int) Math.ceil(Math.max(ax, c[3]) + rr));
        int z0 = Math.max(bz0, (int) Math.floor(Math.min(az, c[5]) - rr)), z1 = Math.min(bz0 + 15, (int) Math.ceil(Math.max(az, c[5]) + rr));
        int y0 = (int) Math.floor(Math.min(ay, c[4]) - rr), y1 = (int) Math.ceil(Math.max(ay, c[4]) + rr);
        for (int x = x0; x <= x1; x++)
            for (int z = z0; z <= z1; z++)
                for (int y = y0; y <= y1; y++) {
                    double px = x + 0.5 - ax, py = y + 0.5 - ay, pz = z + 0.5 - az;
                    double t = l2 > 0 ? Math.max(0, Math.min(1, (px * vx + py * vy + pz * vz) / l2)) : 0;
                    double qx = px - vx * t, qy = py - vy * t, qz = pz - vz * t, r = c[6] + (c[7] - c[6]) * t;
                    if (qx * qx + qy * qy + qz * qz <= r * r) p.pon(x, y, z, CORTEZA);
                }
    }

    private static void masa(float[] m, int bx0, int bz0, Pintor p) {
        double cx = m[0], cy = m[1], cz = m[2], rh = m[3], rv = m[4];
        int sal = (int) m[5];
        int x0 = Math.max(bx0, (int) Math.floor(cx - rh * 1.2 - 1)), x1 = Math.min(bx0 + 15, (int) Math.ceil(cx + rh * 1.2 + 1));
        int z0 = Math.max(bz0, (int) Math.floor(cz - rh * 1.2 - 1)), z1 = Math.min(bz0 + 15, (int) Math.ceil(cz + rh * 1.2 + 1));
        int y0 = (int) Math.floor(cy - rv * 1.2 - 1), y1 = (int) Math.ceil(cy + rv * 1.2 + 1);
        for (int x = x0; x <= x1; x++)
            for (int z = z0; z <= z1; z++)
                for (int y = y0; y <= y1; y++) {
                    double ex = (x + 0.5 - cx) / rh, ey = (y + 0.5 - cy) / rv, ez = (z + 0.5 - cz) / rh;
                    double d = ex * ex + ey * ey + ez * ez;
                    if (d > 1.4) continue;
                    double a = Terreno.azar(x, y, z, sal);
                    if (d <= 1.0) {
                        if (d > 0.6) {
                            if (a < 0.72) p.pon(x, y, z, VELO);
                        } else if (a < 0.07) p.pon(x, y, z, LUZ);
                        else if (a < 0.62) p.pon(x, y, z, COPA);
                    } else if (ey > -0.5 && a < 0.16) p.pon(x, y, z, RACIMO);
                }
    }

    /** Lo de la columna (x, z) para la lejania: la corteza pisa; las hojas solo en el aire (macizas, de lejos). */
    public void tramos(double x, double z, Lejanos.Tramos t) {
        List<Integer> l = porChunk.get(clave(Math.floorDiv((int) Math.floor(x), 16), Math.floorDiv((int) Math.floor(z), 16)));
        if (l == null) return;
        for (int i : l) {
            Uno u = arboles.get(i);
            if (x < u.x0 || x > u.x1 || z < u.z0 || z > u.z1) continue;
            for (float[] c : u.caps) {
                double ax = c[0], ay = c[1], az = c[2], vx = c[3] - ax, vy = c[4] - ay, vz = c[5] - az;
                double rr = Math.max(c[6], c[7]), l2 = vx * vx + vy * vy + vz * vz;
                if (x < Math.min(ax, c[3]) - rr || x > Math.max(ax, c[3]) + rr || z < Math.min(az, c[5]) - rr || z > Math.max(az, c[5]) + rr)
                    continue;
                int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
                for (int y = (int) Math.floor(Math.min(ay, c[4]) - rr); y <= (int) Math.ceil(Math.max(ay, c[4]) + rr); y++) {
                    double px = x - ax, py = y + 0.5 - ay, pz = z - az;
                    double tt = l2 > 0 ? Math.max(0, Math.min(1, (px * vx + py * vy + pz * vz) / l2)) : 0;
                    double qx = px - vx * tt, qy = py - vy * tt, qz = pz - vz * tt, r = c[6] + (c[7] - c[6]) * tt;
                    if (qx * qx + qy * qy + qz * qz <= r * r) {
                        lo = Math.min(lo, y);
                        hi = Math.max(hi, y);
                    }
                }
                if (lo <= hi) t.poner(lo, hi, Lejanos.A_CORTEZA, true);
            }
            for (float[] m : u.masas) {
                double ex = (x - m[0]) / m[3], ez = (z - m[2]) / m[3], q = 1 - ex * ex - ez * ez;
                if (q <= 0) continue;
                double h = m[4] * Math.sqrt(q);
                t.poner((int) Math.floor(m[1] - h), (int) Math.floor(m[1] + h), q > 0.85 ? Lejanos.A_LUZ : Lejanos.A_COPA, false);
            }
        }
    }
}
