package com.darkcraft.mapa;

import java.util.SplittableRandom;

/**
 * Ruido simplex en 2D (el de Stefan Gustavson, de dominio publico) con su semilla: valores en [-1, 1], suave, sin rejilla
 * a la vista. Solo Java (sin Minecraft): asi el terreno se puede probar fuera del juego ({@code tools/mapa/java}). Las
 * semillas son fijas: el continente es el mismo en todos los mundos (esta hecho a mano).
 */
public final class Ruido {
    private static final double F2 = 0.5 * (Math.sqrt(3.0) - 1.0);
    private static final double G2 = (3.0 - Math.sqrt(3.0)) / 6.0;
    private static final int[][] GRAD = {{1, 1}, {-1, 1}, {1, -1}, {-1, -1}, {1, 0}, {-1, 0}, {0, 1}, {0, -1},
            {1, 1}, {-1, 1}, {1, -1}, {-1, -1}};

    private final short[] perm = new short[512];
    private final double ox, oz;

    public Ruido(long semilla) {
        SplittableRandom r = new SplittableRandom(semilla);
        short[] p = new short[256];
        for (short i = 0; i < 256; i++) p[i] = i;
        for (int i = 255; i > 0; i--) {
            int j = r.nextInt(i + 1);
            short t = p[i];
            p[i] = p[j];
            p[j] = t;
        }
        for (int i = 0; i < 512; i++) perm[i] = p[i & 255];
        // un desplazamiento propio: dos ruidos con la misma tabla no coinciden en el origen
        ox = r.nextDouble() * 4096;
        oz = r.nextDouble() * 4096;
    }

    /** El ruido en (x, z): [-1, 1]. */
    public double en(double xin, double zin) {
        xin += ox;
        zin += oz;
        double s = (xin + zin) * F2;
        int i = floor(xin + s), j = floor(zin + s);
        double t = (i + j) * G2;
        double x0 = xin - (i - t), y0 = zin - (j - t);
        int i1 = x0 > y0 ? 1 : 0, j1 = x0 > y0 ? 0 : 1;
        double x1 = x0 - i1 + G2, y1 = y0 - j1 + G2;
        double x2 = x0 - 1.0 + 2.0 * G2, y2 = y0 - 1.0 + 2.0 * G2;
        int ii = i & 255, jj = j & 255;
        double n = 0;
        double t0 = 0.5 - x0 * x0 - y0 * y0;
        if (t0 > 0) {
            int[] g = GRAD[perm[ii + perm[jj]] % 12];
            t0 *= t0;
            n += t0 * t0 * (g[0] * x0 + g[1] * y0);
        }
        double t1 = 0.5 - x1 * x1 - y1 * y1;
        if (t1 > 0) {
            int[] g = GRAD[perm[ii + i1 + perm[jj + j1]] % 12];
            t1 *= t1;
            n += t1 * t1 * (g[0] * x1 + g[1] * y1);
        }
        double t2 = 0.5 - x2 * x2 - y2 * y2;
        if (t2 > 0) {
            int[] g = GRAD[perm[ii + 1 + perm[jj + 1]] % 12];
            t2 *= t2;
            n += t2 * t2 * (g[0] * x2 + g[1] * y2);
        }
        return 70.0 * n;
    }

    /** Fractal: octavas de onda {@code onda}, onda/2... en [-1, 1] (mas o menos). */
    public double fbm(double x, double z, double onda, int octavas) {
        double suma = 0, amp = 1, total = 0, f = 1.0 / onda;
        for (int o = 0; o < octavas; o++) {
            suma += amp * en(x * f, z * f);
            total += amp;
            amp *= 0.5;
            f *= 2.03;
        }
        return suma / total;
    }

    /** Crestas (0-1): afiladas arriba, valles redondos; cada octava, mas fuerte donde la anterior es alta. */
    public double crestas(double x, double z, double onda, int octavas) {
        double suma = 0, amp = 1, total = 0, f = 1.0 / onda, peso = 1;
        for (int o = 0; o < octavas; o++) {
            double v = 1 - Math.abs(en(x * f, z * f));
            v = v * v * peso;
            peso = Math.min(1, v * 1.8);
            suma += amp * v;
            total += amp;
            amp *= 0.5;
            f *= 2.07;
        }
        return suma / total;
    }

    /** Lomos (0-1): crestas redondeadas (1 - |ruido|), sin las agujas de {@link #crestas}. */
    public double lomos(double x, double z, double onda, int octavas) {
        double suma = 0, amp = 1, total = 0, f = 1.0 / onda;
        for (int o = 0; o < octavas; o++) {
            double v = 1 - Math.abs(en(x * f, z * f));
            suma += amp * v * v;
            total += amp;
            amp *= 0.45;
            f *= 2.11;
        }
        return suma / total;
    }

    private static int floor(double v) {
        int i = (int) v;
        return v < i ? i - 1 : i;
    }
}
