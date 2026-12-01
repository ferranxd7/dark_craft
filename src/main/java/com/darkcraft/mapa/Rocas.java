package com.darkcraft.mapa;

import java.util.SplittableRandom;

/**
 * Los montones de piedras del Paramo Carmesi (parte 10k; respuesta 30 del formulario de 40 preguntas: "muchos y variados",
 * "montones de piedras con detalles pixel a pixel", como en Caelid). Cada casilla de 40 x 40 bloques tiene o no una formacion,
 * de cinco clases: un monton de piedras redondas unas sobre otras, una pena grande medio enterrada con piedras al pie, una
 * aguja (piedras apiladas que adelgazan hacia arriba con un sombrero de la otra roca, como las chimeneas de hadas), lajas
 * inclinadas que se apoyan unas en otras y pedrisco suelto. Cada piedra es un elipsoide girado con la superficie aspera (un
 * ruido por encima). Las piedras se tallan en piezas de 16 x 16 x 16 ({@code talla_roca}, tools/estructuras/rocas.py): de
 * cada bloque, cuales de sus ocho esquinas quedan dentro de la piedra (como los "marching cubes"); dentro del todo, el
 * bloque entero de su roca (carmesi o arenisca). Solo en el aire: lo que queda bajo el suelo sigue siendo suelo (las
 * piedras salen medio enterradas). Solo Java (se prueba fuera del juego); se puede usar desde varios hilos.
 */
public final class Rocas {
    /** El lado de cada casilla (una formacion como mucho). */
    public static final int CELDA = 40;
    /** Lo mas que sale una formacion de su casilla. */
    private static final int MARGEN = 14;
    /** Lo que hay de formaciones: la mitad de las casillas del Paramo (las que pueden tenerla). */
    private static final double HAY = 0.55;

    private static volatile Rocas unica;

    public static Rocas get() {
        Rocas r = unica;
        if (r == null) {
            synchronized (Rocas.class) {
                r = unica;
                if (r == null) unica = r = new Rocas(Terreno.get());
            }
        }
        return r;
    }

    private final Terreno T;
    private final Ruido rAspero = new Ruido(9701), rAspero2 = new Ruido(9702);

    public Rocas(Terreno t) {
        T = t;
    }

    /** Una piedra: el centro, los radios, el giro (en y y la inclinacion sobre su eje x), su roca (1 o 2) y lo aspera que es. */
    record Piedra(double cx, double cy, double cz, double rx, double ry, double rz, double cosY, double sinY, double cosT,
                  double sinT, int ranura, double aspero) {
        double r() {
            return Math.max(rx, Math.max(ry, rz));
        }
    }

    /** Una formacion: su caja (en bloques, de x0 a x1 - 1...) y sus piedras. */
    public record Formacion(int x0, int y0, int z0, int x1, int y1, int z1, Piedra[] piedras, String clase) {}

    private static long mezcla(int a, int b) {
        long h = a * 0x9E3779B97F4A7C15L ^ b * 0xC2B2AE3D27D4EB4FL ^ 0x5DEECE66DL;
        h ^= h >>> 31;
        h *= 0xBF58476D1CE4E5B9L;
        h ^= h >>> 29;
        return h;
    }

    /** Lo alto del suelo (el ultimo bloque del terreno) en (x, z). */
    private int suelo(double x, double z) {
        return (int) Math.round(T.altura(x, z)) - 1;
    }

    // las formaciones ya hechas (se piden muchas veces: cada chunk de alrededor y cada columna de la lejania)
    private static final Object NADA = new Object();
    private final java.util.concurrent.ConcurrentHashMap<Long, Object> hechas = new java.util.concurrent.ConcurrentHashMap<>();

    /** La formacion de la casilla (ix, iz), o null si no hay. */
    public Formacion formacion(int ix, int iz) {
        long k = ((long) ix << 32) ^ (iz & 0xFFFFFFFFL);
        Object o = hechas.get(k);
        if (o == null) {
            Formacion f = hacer(ix, iz);
            o = f == null ? NADA : f;
            if (hechas.size() > 60000) hechas.clear();
            hechas.put(k, o);
        }
        return o == NADA ? null : (Formacion) o;
    }

    private Formacion hacer(int ix, int iz) {
        SplittableRandom r = new SplittableRandom(mezcla(ix, iz));
        if (r.nextDouble() > HAY) return null;
        double cx = ix * CELDA + 8 + r.nextDouble() * (CELDA - 16), cz = iz * CELDA + 8 + r.nextDouble() * (CELDA - 16);
        Terreno.Columna c = T.columna((int) Math.floor(cx), (int) Math.floor(cz));
        if (!DatosContinente.REGIONES[c.region].id().equals("paramo") || c.pesos[c.region] < 0.6) return null;
        // ni en el agua, ni en los caminos y los rios, ni en el pantano de sangre, ni en la Herida
        if (c.agua > c.yTop + 1 || c.cauce || c.orilla || c.camino || c.sangreQ < 1.4 || c.grieta != null || c.gI >= 0
                || c.rioD < c.rioAncho / 2 + 14 || T.distanciaCamino(cx, cz) < 10) return null;
        // ni en lo muy empinado (las paredes de los canones)
        int s0 = c.yTop, s1 = suelo(cx + 5, cz), s2 = suelo(cx - 5, cz), s3 = suelo(cx, cz + 5), s4 = suelo(cx, cz - 5);
        int mx = Math.max(Math.max(s1, s2), Math.max(s3, s4)), mn = Math.min(Math.min(s1, s2), Math.min(s3, s4));
        if (mx - mn > 7) return null;
        int ranura = r.nextDouble() < 0.75 ? 1 : 2, otra = 3 - ranura;
        double u = r.nextDouble();
        java.util.List<Piedra> l = new java.util.ArrayList<>();
        String clase;
        if (u < 0.30) {
            // un monton: de 4 a 9 piedras redondas, las pequenas encima de las grandes
            clase = "monton";
            int n = 4 + r.nextInt(6);
            double[][] ps = new double[n][];
            for (int i = 0; i < n; i++) {
                double rr = 1.3 + 2.0 * Math.pow(r.nextDouble(), 1.4);
                double a = r.nextDouble() * Math.PI * 2, d = 4.2 * Math.sqrt(r.nextDouble());
                ps[i] = new double[]{cx + Math.cos(a) * d, cz + Math.sin(a) * d, rr};
            }
            java.util.Arrays.sort(ps, (p, q) -> Double.compare(q[2], p[2]));
            for (double[] p : ps) {
                double rr = p[2], ry = rr * (0.72 + 0.25 * r.nextDouble());
                double y = suelo(p[0], p[1]) + 1 + ry * (0.15 - 0.3 * r.nextDouble());
                // encima de las que ya estan (si se tocan)
                for (Piedra q : l) {
                    double dd = Math.hypot(p[0] - q.cx(), p[1] - q.cz());
                    if (dd < q.rx() + rr * 0.6) y = Math.max(y, q.cy() + q.ry() * Math.sqrt(Math.max(0, 1 - (dd / (q.rx() + rr)) * (dd / (q.rx() + rr)))) + ry * 0.45);
                }
                l.add(piedra(r, p[0], y, p[1], rr, ry, rr * (0.8 + 0.25 * r.nextDouble()), r.nextDouble() * 0.35, ranura, 0.22));
            }
        } else if (u < 0.48) {
            // una pena: una piedra grande medio enterrada (algo inclinada) y unas pocas pequenas al pie
            clase = "pena";
            // (con uno o dos bultos que la deforman: sola, parecia una bola)
            double rx = 3.6 + 3.0 * r.nextDouble(), ry = rx * (0.5 + 0.22 * r.nextDouble()), rz = rx * (0.7 + 0.25 * r.nextDouble());
            double py = s0 + 1 + ry * 0.15 * r.nextDouble();
            l.add(piedra(r, cx, py, cz, rx, ry, rz, r.nextDouble() * 0.35, ranura, 0.3));
            int bultos = 1 + r.nextInt(2);
            for (int i = 0; i < bultos; i++) {
                double a = r.nextDouble() * Math.PI * 2, rr = rx * (0.42 + 0.2 * r.nextDouble());
                double bx = cx + Math.cos(a) * rx * 0.6, bz = cz + Math.sin(a) * rx * 0.6;
                l.add(piedra(r, bx, py + ry * (0.05 + 0.35 * r.nextDouble()), bz, rr, rr * 0.7, rr * 0.9, r.nextDouble() * 0.5, ranura, 0.28));
            }
            int n = 1 + r.nextInt(3);
            for (int i = 0; i < n; i++) {
                double a = r.nextDouble() * Math.PI * 2, d = rx + 0.5 + r.nextDouble() * 2;
                double px = cx + Math.cos(a) * d, pz = cz + Math.sin(a) * d, rr = 0.9 + r.nextDouble() * 1.1;
                l.add(piedra(r, px, suelo(px, pz) + 1 + rr * 0.1, pz, rr, rr * 0.8, rr, r.nextDouble() * 0.4, ranura, 0.12));
            }
        } else if (u < 0.63) {
            // una aguja: piedras apiladas que adelgazan hacia arriba y, encima, un sombrero ancho y plano de la otra roca
            clase = "aguja";
            int n = 3 + r.nextInt(3);
            double rr = 2.5 + 0.8 * r.nextDouble(), y = s0 + 1 + 0.4;
            double x = cx, z = cz, lean = 0.12 * r.nextDouble(), la = r.nextDouble() * Math.PI * 2;
            for (int i = 0; i < n; i++) {
                double ry = rr * (0.75 + 0.3 * r.nextDouble());
                if (i > 0) y += ry * 0.9;
                l.add(piedra(r, x, y, z, rr, ry, rr * (0.85 + 0.2 * r.nextDouble()), 0.1 * r.nextDouble(), ranura, 0.17));
                y += ry * 0.9;
                x += Math.cos(la) * lean * ry * 2;
                z += Math.sin(la) * lean * ry * 2;
                rr *= 0.74 + 0.12 * r.nextDouble();
            }
            double ancho = 2.2 + 1.2 * r.nextDouble();
            l.add(piedra(r, x, y + 0.6, z, ancho, 0.85 + 0.35 * r.nextDouble(), ancho * (0.8 + 0.2 * r.nextDouble()),
                    0.12 * r.nextDouble(), otra, 0.12));
        } else if (u < 0.78) {
            // lajas: de 2 a 4 piedras planas e inclinadas que se apoyan unas en otras
            clase = "lajas";
            int n = 2 + r.nextInt(3);
            double a0 = r.nextDouble() * Math.PI * 2;
            for (int i = 0; i < n; i++) {
                double a = a0 + i * (Math.PI * 2 / n) + (r.nextDouble() - 0.5) * 0.6, d = 1.2 + r.nextDouble() * 1.5;
                double px = cx + Math.cos(a) * d, pz = cz + Math.sin(a) * d;
                double rx = 2.6 + 1.8 * r.nextDouble(), ry = 0.75 + 0.45 * r.nextDouble(), rz = 1.8 + 1.3 * r.nextDouble();
                double tilt = 0.45 + 0.5 * r.nextDouble();
                l.add(new Piedra(px, suelo(px, pz) + 1 + rz * Math.sin(tilt) * 0.55, pz, rx, ry, rz,
                        Math.cos(a + Math.PI / 2), Math.sin(a + Math.PI / 2), Math.cos(tilt), Math.sin(tilt), ranura, 0.12));
            }
        } else {
            // pedrisco: piedras pequenas sueltas
            clase = "pedrisco";
            int n = 6 + r.nextInt(9);
            for (int i = 0; i < n; i++) {
                double a = r.nextDouble() * Math.PI * 2, d = 9 * Math.sqrt(r.nextDouble());
                double px = cx + Math.cos(a) * d, pz = cz + Math.sin(a) * d, rr = 0.6 + 0.75 * r.nextDouble();
                l.add(piedra(r, px, suelo(px, pz) + 1 + rr * 0.05, pz, rr, rr * (0.6 + 0.3 * r.nextDouble()), rr,
                        r.nextDouble() * 0.5, r.nextDouble() < 0.8 ? ranura : otra, 0.08));
            }
        }
        double a = Double.MAX_VALUE, b = -Double.MAX_VALUE, e = Double.MAX_VALUE, f = -Double.MAX_VALUE, g = Double.MAX_VALUE,
                h = -Double.MAX_VALUE;
        for (Piedra p : l) {
            double rr = p.r() * 1.25 + 1;
            a = Math.min(a, p.cx() - rr);
            b = Math.max(b, p.cx() + rr);
            e = Math.min(e, p.cy() - rr);
            f = Math.max(f, p.cy() + rr);
            g = Math.min(g, p.cz() - rr);
            h = Math.max(h, p.cz() + rr);
        }
        return new Formacion((int) Math.floor(a), (int) Math.floor(e), (int) Math.floor(g), (int) Math.ceil(b), (int) Math.ceil(f),
                (int) Math.ceil(h), l.toArray(new Piedra[0]), clase);
    }

    private static Piedra piedra(SplittableRandom r, double x, double y, double z, double rx, double ry, double rz, double tilt,
                                 int ranura, double aspero) {
        double a = r.nextDouble() * Math.PI * 2;
        return new Piedra(x, y, z, rx, ry, rz, Math.cos(a), Math.sin(a), Math.cos(tilt), Math.sin(tilt), ranura, aspero);
    }

    /** Lo de dentro de la formacion en (x, y, z): menor que 0 dentro; y la piedra mas metida (para su roca). */
    private double valor(Formacion fo, double x, double y, double z, int[] ranura) {
        double mejor = Double.MAX_VALUE;
        for (Piedra p : fo.piedras()) {
            double dx = x - p.cx(), dy = y - p.cy(), dz = z - p.cz();
            if (Math.abs(dx) > p.r() * 1.3 + 1 || Math.abs(dy) > p.r() * 1.3 + 1 || Math.abs(dz) > p.r() * 1.3 + 1) continue;
            // el giro: en y y luego la inclinacion sobre el eje x de la piedra
            double lx = dx * p.cosY() + dz * p.sinY(), lz = -dx * p.sinY() + dz * p.cosY();
            double ly = dy * p.cosT() - lz * p.sinT(), lz2 = dy * p.sinT() + lz * p.cosT();
            double q = Math.sqrt((lx / p.rx()) * (lx / p.rx()) + (ly / p.ry()) * (ly / p.ry()) + (lz2 / p.rz()) * (lz2 / p.rz()));
            // lo aspero: tres ruidos de planos cruzados (bultos de 2 a 4 bloques), mas fuerte en las piedras grandes
            double n = 0.6 * rAspero.en(x / 3.1 + y / 7.0, z / 3.1) + 0.5 * rAspero.en(y / 2.9, x / 3.3 - z / 9.0)
                    + 0.4 * rAspero2.en(z / 2.3 + 40, y / 2.6 - x / 8.0);
            // las grandes, ademas, bultos anchos (si no, parecian bolas)
            if (p.r() > 3) n += 0.8 * rAspero2.en(x / 7.3 + y / 13.0, z / 7.3 - y / 17.0);
            double v = q - 1 + p.aspero() * n / Math.min(1.6, Math.max(0.6, p.r() / 2.5));
            if (v < mejor) {
                mejor = v;
                if (ranura != null) ranura[0] = p.ranura();
            }
        }
        return mejor;
    }

    /** Lo que se pone: (x, y, z), la ranura (1 carmesi, 2 arenisca) y la pieza (0..253 de esa ranura; 255: el bloque entero). */
    @FunctionalInterface
    public interface Poner {
        void en(int x, int y, int z, int ranura, int esquinas);
    }

    /** Si alguna formacion toca el chunk (cx, cz). */
    public boolean toca(int cx, int cz) {
        int ix0 = Math.floorDiv(cx * 16 - MARGEN, CELDA), ix1 = Math.floorDiv(cx * 16 + 15 + MARGEN, CELDA);
        int iz0 = Math.floorDiv(cz * 16 - MARGEN, CELDA), iz1 = Math.floorDiv(cz * 16 + 15 + MARGEN, CELDA);
        // fuera del Paramo (con su borde), nada (sin calcular nada mas)
        double mx = cx * 16 + 8, mz = cz * 16 + 8;
        if (mx < 2000 || mx > 12000 || mz < -3000 || mz > 5600) return false;
        for (int ix = ix0; ix <= ix1; ix++)
            for (int iz = iz0; iz <= iz1; iz++) {
                Formacion f = formacion(ix, iz);
                if (f != null && f.x1() >= cx * 16 && f.x0() <= cx * 16 + 15 && f.z1() >= cz * 16 && f.z0() <= cz * 16 + 15)
                    return true;
            }
        return false;
    }

    /**
     * Pone lo de las formaciones que cae en el chunk (cx, cz) por encima del suelo ({@code suelo[lx + 16 * lz]}: lo mas alto
     * del terreno de cada columna).
     */
    public void pintar(int cx, int cz, int[] suelo, Poner p) {
        double mx = cx * 16 + 8, mz = cz * 16 + 8;
        if (mx < 2000 || mx > 12000 || mz < -3000 || mz > 5600) return;
        int ix0 = Math.floorDiv(cx * 16 - MARGEN, CELDA), ix1 = Math.floorDiv(cx * 16 + 15 + MARGEN, CELDA);
        int iz0 = Math.floorDiv(cz * 16 - MARGEN, CELDA), iz1 = Math.floorDiv(cz * 16 + 15 + MARGEN, CELDA);
        int[] ran = new int[1];
        for (int ix = ix0; ix <= ix1; ix++)
            for (int iz = iz0; iz <= iz1; iz++) {
                Formacion f = formacion(ix, iz);
                if (f == null) continue;
                int x0 = Math.max(f.x0(), cx * 16), x1 = Math.min(f.x1(), cx * 16 + 16);
                int z0 = Math.max(f.z0(), cz * 16), z1 = Math.min(f.z1(), cz * 16 + 16);
                if (x0 >= x1 || z0 >= z1) continue;
                int nx = x1 - x0 + 1, ny = f.y1() - f.y0() + 1, nz = z1 - z0 + 1;
                // las esquinas (las de los bloques: enteras)
                boolean[] dentro = new boolean[nx * ny * nz];
                for (int i = 0; i < nx; i++)
                    for (int j = 0; j < ny; j++)
                        for (int k = 0; k < nz; k++)
                            dentro[(i * ny + j) * nz + k] = valor(f, x0 + i, f.y0() + j, z0 + k, null) < 0;
                for (int i = 0; i + 1 < nx; i++)
                    for (int k = 0; k + 1 < nz; k++) {
                        int x = x0 + i, z = z0 + k;
                        int s = suelo[(x - cx * 16) + 16 * (z - cz * 16)];
                        for (int j = 0; j + 1 < ny; j++) {
                            int y = f.y0() + j;
                            if (y <= s) continue;
                            int e = 0;
                            for (int q = 0; q < 8; q++) {
                                int a = q & 1, b = (q >> 1) & 1, c = (q >> 2) & 1;
                                if (dentro[((i + a) * ny + j + b) * nz + k + c]) e |= 1 << q;
                            }
                            if (e == 0) continue;
                            valor(f, x + 0.5, y + 0.5, z + 0.5, ran);
                            p.en(x, y, z, ran[0], e);
                        }
                    }
            }
    }

    /**
     * Para la lejania: lo que las formaciones ponen en la columna (x, z) por encima de {@code suelo} (tramos de abajo arriba:
     * y0, y1, ranura...), mirando el centro de la columna cada bloque. Null si nada.
     */
    public int[] columna(int x, int z, int suelo) {
        if (x < 2000 || x > 12000 || z < -3000 || z > 5600) return null;
        int ix = Math.floorDiv(x, CELDA), iz = Math.floorDiv(z, CELDA);
        int[] out = null;
        int n = 0;
        int[] ran = new int[1];
        for (int a = ix - 1; a <= ix + 1; a++)
            for (int b = iz - 1; b <= iz + 1; b++) {
                Formacion f = formacion(a, b);
                if (f == null || x < f.x0() || x >= f.x1() || z < f.z0() || z >= f.z1()) continue;
                int desde = Integer.MIN_VALUE, mat = 0;
                for (int y = Math.max(f.y0(), suelo + 1); y <= f.y1(); y++) {
                    boolean d = valor(f, x + 0.5, y + 0.5, z + 0.5, ran) < 0;
                    if (d && desde == Integer.MIN_VALUE) {
                        desde = y;
                        mat = ran[0];
                    }
                    if (!d && desde != Integer.MIN_VALUE) {
                        if (out == null) out = new int[12];
                        if (n + 3 > out.length) out = java.util.Arrays.copyOf(out, out.length * 2);
                        out[n++] = desde;
                        out[n++] = y - 1;
                        out[n++] = mat;
                        desde = Integer.MIN_VALUE;
                    }
                }
            }
        return out == null ? null : java.util.Arrays.copyOf(out, n);
    }
}
