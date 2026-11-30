package com.darkcraft.mapa;

import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;

/**
 * Los huesos gigantes del Yermo de Arena (parte 10i; respuesta 20 del formulario de 40 preguntas: "huesos gigantes"): seis
 * esqueletos de bestias enormes (de 130 a 180 bloques) medio enterrados en las dunas, tumbados boca abajo: la columna en alto
 * sobre el pecho (de 14 a 20 bloques), las costillas que bajan en arco a los dos lados hasta meterse en la arena (se puede pasar por debajo, como por
 * un tunel), el cuello que baja hasta el craneo tirado en el suelo (con las cuencas de los ojos, la mandibula y dos cuernos
 * que se curvan hacia atras) y la cola que se pierde en la arena. Alguna costilla rota.
 *
 * <p>Cada esqueleto son capsulas (dos puntos y sus radios) y el craneo, en el mundo; el generador pinta en cada chunk lo
 * suyo ({@link #pintar}: por encima de la arena) y la lejania pide la columna ({@link #tramos}). Las alturas salen del terreno
 * (sigue las dunas). Solo Java: se prueba fuera del juego. Se puede usar desde varios hilos.</p>
 */
public final class Huesos {
    /** Donde esta cada esqueleto (x, z) y hacia donde mira (grados; 0 = al este). */
    static final double[][] SITIOS = {
            {-10450, -9150, 20}, {-9350, -8750, 140}, {-10250, -6950, 260}, {-9050, -6600, 75}, {-10900, -8100, 200},
            {-10700, -9450, 320},
    };

    /** Una capsula de hueso: de a a b, con su radio en cada punta; el eje (0 x, 1 y, 2 z) de los bloques. */
    record Capsula(double ax, double ay, double az, double bx, double by, double bz, double ra, double rb, int eje) {
        double minX() { return Math.min(ax - ra, bx - rb); }
        double maxX() { return Math.max(ax + ra, bx + rb); }
        double minY() { return Math.min(ay - ra, by - rb); }
        double maxY() { return Math.max(ay + ra, by + rb); }
        double minZ() { return Math.min(az - ra, bz - rb); }
        double maxZ() { return Math.max(az + ra, bz + rb); }

        /** Si el punto esta dentro (la distancia al segmento, con el radio de ese sitio). */
        boolean dentro(double x, double y, double z) {
            double vx = bx - ax, vy = by - ay, vz = bz - az;
            double l2 = vx * vx + vy * vy + vz * vz;
            double t = l2 > 0 ? ((x - ax) * vx + (y - ay) * vy + (z - az) * vz) / l2 : 0;
            t = Math.max(0, Math.min(1, t));
            double px = ax + vx * t - x, py = ay + vy * t - y, pz = az + vz * t - z;
            double r = ra + (rb - ra) * t;
            return px * px + py * py + pz * pz <= r * r;
        }
    }

    /** El craneo: un elipsoide (centro, semiejes a lo largo, de lado y de alto, hacia donde mira) sin las cuencas. */
    record Craneo(double cx, double cy, double cz, double largo, double ancho, double alto, double dx, double dz) {
        boolean dentro(double x, double y, double z) {
            double rx = x - cx, ry = y - cy, rz = z - cz;
            double u = rx * dx + rz * dz, v = -rx * dz + rz * dx;
            // el hocico se estrecha hacia delante
            double a = ancho * (1 - 0.45 * Math.max(0, u / largo)), h = alto * (1 - 0.35 * Math.max(0, u / largo));
            double e = (u / largo) * (u / largo) + (v / a) * (v / a) + (ry / h) * (ry / h);
            if (e > 1) return false;
            // hueco por dentro (la cascara de 1,6)
            double ei = (u / (largo - 1.6)) * (u / (largo - 1.6)) + (v / (a - 1.6)) * (v / (a - 1.6)) + (ry / (h - 1.6)) * (ry / (h - 1.6));
            if (ei < 1) return false;
            // las cuencas de los ojos (a los lados, delante y arriba) y la nariz
            for (int lado = -1; lado <= 1; lado += 2) {
                double ox = u - largo * 0.18, oy = ry - alto * 0.25, oz = v - lado * ancho * 0.62;
                if (ox * ox + oy * oy + oz * oz < (alto * 0.36) * (alto * 0.36)) return false;
            }
            double nx = u - largo * 0.86, ny = ry - alto * 0.05;
            return nx * nx + ny * ny + v * v * 2.5 >= (alto * 0.28) * (alto * 0.28);
        }
    }

    static final class Esqueleto {
        final List<Capsula> capsulas = new ArrayList<>();
        Craneo craneo;
        double minX = Double.MAX_VALUE, maxX = -Double.MAX_VALUE, minY = Double.MAX_VALUE, maxY = -Double.MAX_VALUE,
                minZ = Double.MAX_VALUE, maxZ = -Double.MAX_VALUE;

        void caja(double x0, double y0, double z0, double x1, double y1, double z1) {
            minX = Math.min(minX, x0);
            maxX = Math.max(maxX, x1);
            minY = Math.min(minY, y0);
            maxY = Math.max(maxY, y1);
            minZ = Math.min(minZ, z0);
            maxZ = Math.max(maxZ, z1);
        }

        void add(Capsula c) {
            capsulas.add(c);
            caja(c.minX(), c.minY(), c.minZ(), c.maxX(), c.maxY(), c.maxZ());
        }
    }

    private final List<Esqueleto> esqueletos = new ArrayList<>();
    // por casilla de 16 (de la caja de todos): las capsulas que la tocan (indices de esqueleto y capsula; -1: el craneo)
    private static final int CASILLA = 16;
    private final java.util.Map<Long, List<int[]>> casillas = new java.util.HashMap<>();

    private static volatile Huesos unico;

    public static Huesos get() {
        Huesos h = unico;
        if (h == null) {
            synchronized (Huesos.class) {
                h = unico;
                if (h == null) unico = h = new Huesos(Terreno.get());
            }
        }
        return h;
    }

    public Huesos(Terreno T) {
        for (int k = 0; k < SITIOS.length; k++) esqueletos.add(esqueleto(T, SITIOS[k][0], SITIOS[k][1], SITIOS[k][2], 0xB0E5L + k * 7919L));
        for (int e = 0; e < esqueletos.size(); e++) {
            Esqueleto s = esqueletos.get(e);
            for (int i = -1; i < s.capsulas.size(); i++) {
                double x0, x1, z0, z1;
                if (i < 0) {
                    Craneo c = s.craneo;
                    x0 = c.cx() - c.largo() - 1;
                    x1 = c.cx() + c.largo() + 1;
                    z0 = c.cz() - c.largo() - 1;
                    z1 = c.cz() + c.largo() + 1;
                } else {
                    Capsula c = s.capsulas.get(i);
                    x0 = c.minX();
                    x1 = c.maxX();
                    z0 = c.minZ();
                    z1 = c.maxZ();
                }
                for (int a = Math.floorDiv((int) Math.floor(x0), CASILLA); a <= Math.floorDiv((int) Math.ceil(x1), CASILLA); a++)
                    for (int b = Math.floorDiv((int) Math.floor(z0), CASILLA); b <= Math.floorDiv((int) Math.ceil(z1), CASILLA); b++)
                        casillas.computeIfAbsent(clave(a, b), q -> new ArrayList<>()).add(new int[]{e, i});
            }
        }
    }

    private static long clave(int a, int b) {
        return ((long) a << 32) ^ (b & 0xFFFFFFFFL);
    }

    /** Los esqueletos (para la prueba): x, z del centro y lo alto de la columna. */
    public List<double[]> sitios() {
        List<double[]> l = new ArrayList<>();
        for (Esqueleto s : esqueletos) l.add(new double[]{(s.minX + s.maxX) / 2, (s.minZ + s.maxZ) / 2, s.maxY});
        return l;
    }

    // ------------------------------------------------------------------ como es cada uno

    private static Esqueleto esqueleto(Terreno T, double cx, double cz, double grados, long semilla) {
        SplittableRandom r = new SplittableRandom(semilla);
        Esqueleto s = new Esqueleto();
        double ang = Math.toRadians(grados);
        // la columna: de la cabeza (delante) a la cola, con una curva suave
        int nv = 28 + r.nextInt(8);
        double paso = 4.4 + r.nextDouble() * 0.7;
        double curva = (r.nextDouble() - 0.5) * 0.04;
        double pecho = 14 + r.nextDouble() * 6;            // lo alto de la columna sobre el pecho
        double ancho = 10.5 + r.nextDouble() * 3.5;         // la mitad del ancho del pecho
        double[] vx = new double[nv], vy = new double[nv], vz = new double[nv];
        // empieza detras de la cabeza: el centro del esqueleto cae mas o menos en (cx, cz)
        double x = cx + Math.cos(ang) * nv * paso * 0.42, z = cz + Math.sin(ang) * nv * paso * 0.42, a = ang + Math.PI;
        for (int i = 0; i < nv; i++) {
            double f = (double) i / (nv - 1);
            double suelo = T.altura(x, z);
            // el cuello baja hasta la cabeza, el pecho en alto, el lomo baja y la cola se mete en la arena
            double h = f < 0.18 ? pecho * (0.25 + 0.75 * f / 0.18) : f < 0.5 ? pecho : pecho * Math.max(-0.4, 1 - (f - 0.5) / 0.38);
            vx[i] = x;
            vy[i] = suelo + h;
            vz[i] = z;
            a += curva + (r.nextDouble() - 0.5) * 0.04;
            x += Math.cos(a) * paso;
            z += Math.sin(a) * paso;
        }
        // las vertebras y lo que sale de ellas por arriba
        for (int i = 0; i < nv; i++) {
            double f = (double) i / (nv - 1);
            double rv = 1.8 + 1.4 * Math.sin(Math.PI * Math.min(1, f * 1.3)) * (1 - 0.6 * f);
            if (i + 1 < nv) s.add(new Capsula(vx[i], vy[i], vz[i], vx[i + 1], vy[i + 1], vz[i + 1], rv, rv * 0.92, eje(vx[i + 1] - vx[i], vy[i + 1] - vy[i], vz[i + 1] - vz[i])));
            double espina = (f > 0.12 && f < 0.75) ? 3.5 + 4.5 * Math.sin(Math.PI * (f - 0.12) / 0.63) : 0;
            if (espina > 0.5 && i % 1 == 0)
                s.add(new Capsula(vx[i], vy[i], vz[i], vx[i], vy[i] + espina, vz[i], rv * 0.55, 0.45, 1));
        }
        // las costillas: del pecho, a los dos lados, en arco hasta la arena (las de delante y las de detras, mas cortas)
        int c0 = (int) (nv * 0.16), c1 = (int) (nv * 0.55);
        for (int i = c0; i <= c1; i += 1) {
            if (i % 2 != 0) continue;
            double f = (double) (i - c0) / Math.max(1, c1 - c0);
            int j = Math.min(nv - 1, i + 1);
            double tx = vx[j] - vx[Math.max(0, i - 1)], tz = vz[j] - vz[Math.max(0, i - 1)], tl = Math.hypot(tx, tz);
            double nx = -tz / tl, nz = tx / tl;
            double lado0 = ancho * (0.75 + 0.25 * Math.sin(Math.PI * f));
            for (int lado = -1; lado <= 1; lado += 2) {
                // alguna rota (se queda a medias)
                double hasta = r.nextDouble() < 0.18 ? 0.45 + 0.3 * r.nextDouble() : 1.0;
                double suelo = T.altura(vx[i] + nx * lado * lado0, vz[i] + nz * lado * lado0);
                double baja = vy[i] - suelo + 3;
                double rc = 1.35 + 0.3 * r.nextDouble();
                double px = vx[i], py = vy[i], pz = vz[i];
                int tramos = 10;
                for (int k = 1; k <= tramos; k++) {
                    double t = (double) k / tramos;
                    if (t > hasta + 1e-9) break;
                    double L = lado0 * Math.sin(t * Math.PI / 2), V = -baja * (1 - Math.cos(t * Math.PI / 2)) + 1.6 * Math.sin(t * Math.PI);
                    double qx = vx[i] + nx * lado * L - tx / tl * t * 2.5, qy = vy[i] + V, qz = vz[i] + nz * lado * L - tz / tl * t * 2.5;
                    double ra = rc * (1 - 0.35 * (t - 1.0 / tramos)), rb = rc * (1 - 0.35 * t);
                    s.add(new Capsula(px, py, pz, qx, qy, qz, ra, rb, eje(qx - px, qy - py, qz - pz)));
                    px = qx;
                    py = qy;
                    pz = qz;
                }
            }
        }
        // el craneo, en el suelo delante del cuello, mirando hacia fuera; y sus cuernos hacia atras
        double hx = vx[0] - vx[1], hz = vz[0] - vz[1], hl = Math.hypot(hx, hz);
        double dx = hx / hl, dz = hz / hl;
        double largo = 9.5 + r.nextDouble() * 2.5, anchoC = 5.6 + r.nextDouble() * 1.4, alto = 5.0 + r.nextDouble() * 1.4;
        double kx = vx[0] + dx * (largo * 0.8), kz = vz[0] + dz * (largo * 0.8);
        double ky = T.altura(kx, kz) + alto * 0.55;
        s.craneo = new Craneo(kx, ky, kz, largo, anchoC, alto, dx, dz);
        s.caja(kx - largo - 1, ky - alto - 1, kz - largo - 1, kx + largo + 1, ky + alto + 1, kz + largo + 1);
        // la mandibula, algo abierta y medio enterrada
        s.add(new Capsula(kx - dx * largo * 0.4, ky - alto * 0.9, kz - dz * largo * 0.4, kx + dx * largo * 0.9, ky - alto * 1.25,
                kz + dz * largo * 0.9, 1.8, 1.2, eje(dx, 0, dz)));
        for (int lado = -1; lado <= 1; lado += 2) {
            double nx = -dz, nz = dx;
            double px = kx - dx * largo * 0.55 + nx * lado * anchoC * 0.6, py = ky + alto * 0.55, pz = kz - dz * largo * 0.55 + nz * lado * anchoC * 0.6;
            double cuerno = 16 + r.nextDouble() * 7;
            for (int k = 1; k <= 8; k++) {
                double t = k / 8.0;
                double qx = px - dx * cuerno / 8 + nx * lado * 0.8, qy = py + cuerno / 8 * (1.3 - 1.6 * t), qz = pz - dz * cuerno / 8 + nz * lado * 0.8;
                s.add(new Capsula(px, py, pz, qx, qy, qz, 2.0 * (1 - 0.8 * (t - 0.125)), 2.0 * (1 - 0.8 * t), eje(qx - px, qy - py, qz - pz)));
                px = qx;
                py = qy;
                pz = qz;
            }
        }
        return s;
    }

    private static int eje(double x, double y, double z) {
        double ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
        return ay >= ax && ay >= az ? 1 : (ax >= az ? 0 : 2);
    }

    // ------------------------------------------------------------------ el generador y la lejania

    /** Lo que se pone: el hueso (con su eje) en un bloque. */
    public interface Poner {
        void hueso(int x, int y, int z, int eje);
    }

    /** Si el chunk (cx, cz) tiene algo de algun esqueleto. */
    public boolean toca(int cx, int cz) {
        return casillas.containsKey(clave(cx, cz));
    }

    /**
     * Los huesos del chunk (cx, cz): solo por encima de lo de arriba de cada columna menos 2 ({@code suelo}: la y de arriba de
     * cada columna del chunk, x + 16 * z; lo enterrado no se ve).
     */
    public void pintar(int cx, int cz, int[] suelo, Poner p) {
        List<int[]> l = casillas.get(clave(cx, cz));
        if (l == null) return;
        int x0 = cx * 16, z0 = cz * 16;
        for (int[] q : l) {
            Esqueleto s = esqueletos.get(q[0]);
            if (q[1] < 0) {
                Craneo c = s.craneo;
                int ya = (int) Math.floor(c.cy() - c.alto() - 1), yb = (int) Math.ceil(c.cy() + c.alto() + 1);
                for (int lx = 0; lx < 16; lx++)
                    for (int lz = 0; lz < 16; lz++) {
                        int x = x0 + lx, z = z0 + lz;
                        for (int y = Math.max(ya, suelo[lx + 16 * lz] - 2); y <= yb; y++)
                            if (c.dentro(x + 0.5, y + 0.5, z + 0.5)) p.hueso(x, y, z, 0);
                    }
                continue;
            }
            Capsula c = s.capsulas.get(q[1]);
            int xa = Math.max(x0, (int) Math.floor(c.minX())), xb = Math.min(x0 + 15, (int) Math.ceil(c.maxX()));
            int za = Math.max(z0, (int) Math.floor(c.minZ())), zb = Math.min(z0 + 15, (int) Math.ceil(c.maxZ()));
            int ya = (int) Math.floor(c.minY()), yb = (int) Math.ceil(c.maxY());
            for (int x = xa; x <= xb; x++)
                for (int z = za; z <= zb; z++) {
                    int s0 = suelo[(x - x0) + 16 * (z - z0)] - 2;
                    for (int y = Math.max(ya, s0); y <= yb; y++)
                        if (c.dentro(x + 0.5, y + 0.5, z + 0.5)) p.hueso(x, y, z, c.eje());
                }
        }
    }

    /** Si la columna (x, z) puede tener hueso (para la lejania). */
    public boolean cerca(double x, double z) {
        return casillas.containsKey(clave(Math.floorDiv((int) Math.floor(x), CASILLA), Math.floorDiv((int) Math.floor(z), CASILLA)));
    }

    /** La columna (x, z) de la lejania: el hueso en las alturas en que cae dentro de algo (en el aire: no pisa el terreno). */
    public void tramos(double x, double z, int material, Lejanos.Tramos t) {
        List<int[]> l = casillas.get(clave(Math.floorDiv((int) Math.floor(x), CASILLA), Math.floorDiv((int) Math.floor(z), CASILLA)));
        if (l == null) return;
        for (int[] q : l) {
            Esqueleto s = esqueletos.get(q[0]);
            int ya, yb;
            if (q[1] < 0) {
                Craneo c = s.craneo;
                ya = (int) Math.floor(c.cy() - c.alto() - 1);
                yb = (int) Math.ceil(c.cy() + c.alto() + 1);
            } else {
                Capsula c = s.capsulas.get(q[1]);
                if (x < c.minX() - 0.5 || x > c.maxX() + 0.5 || z < c.minZ() - 0.5 || z > c.maxZ() + 0.5) continue;
                ya = (int) Math.floor(c.minY());
                yb = (int) Math.ceil(c.maxY());
            }
            int desde = Integer.MIN_VALUE;
            for (int y = ya; y <= yb + 1; y++) {
                boolean d = y <= yb && (q[1] < 0 ? s.craneo.dentro(x, y + 0.5, z) : s.capsulas.get(q[1]).dentro(x, y + 0.5, z));
                if (d && desde == Integer.MIN_VALUE) desde = y;
                if (!d && desde != Integer.MIN_VALUE) {
                    t.poner(desde, y - 1, material, false);
                    desde = Integer.MIN_VALUE;
                }
            }
        }
    }
}
