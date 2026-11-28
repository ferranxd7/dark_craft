package com.darkcraft.mapa;

import java.util.ArrayList;
import java.util.List;

/**
 * Para saber deprisa que rio (o rio de lava) pasa cerca de un sitio: los tramos de las lineas, apuntados en una rejilla de
 * casillas de 256 bloques. {@link #cerca} da el mas cercano (por lo que le falta para estar dentro del cauce) con su
 * distancia, su ancho y su nivel en ese punto. Solo Java; se puede usar desde varios hilos (no cambia).
 */
public final class Lineas {
    private static final int CASILLA = 256;
    private final Mapa.Linea[] lineas;
    private final int celdas, minC;
    private final int[][] tramos;     // por casilla: pares (linea, tramo)

    /** Lo que da {@link #cerca}: la distancia al eje, el ancho del cauce, el nivel del agua y la linea (o -1: ninguna). */
    public static final class Cerca {
        public double d = Double.MAX_VALUE, ancho, nivel, t;
        /** El nivel en el punto de arriba y en el de abajo del tramo (el agua baja: arriba >= abajo). */
        public double arriba, abajo;
        public int linea = -1;
    }

    public Lineas(Mapa.Linea[] lineas, double margen) {
        this.lineas = lineas;
        minC = Math.floorDiv(-Mapa.MITAD - 2048, CASILLA);
        celdas = (Mapa.MITAD * 2 + 4096) / CASILLA + 1;
        List<List<Integer>> c = new ArrayList<>(celdas * celdas);
        for (int i = 0; i < celdas * celdas; i++) c.add(null);
        for (int k = 0; k < lineas.length; k++) {
            Mapa.Linea L = lineas[k];
            for (int s = 0; s + 1 < L.x.length; s++) {
                double m = Math.max(L.ancho[s], L.ancho[s + 1]) / 2 + margen;
                int x0 = Math.floorDiv((int) Math.floor(Math.min(L.x[s], L.x[s + 1]) - m), CASILLA) - minC;
                int x1 = Math.floorDiv((int) Math.ceil(Math.max(L.x[s], L.x[s + 1]) + m), CASILLA) - minC;
                int z0 = Math.floorDiv((int) Math.floor(Math.min(L.z[s], L.z[s + 1]) - m), CASILLA) - minC;
                int z1 = Math.floorDiv((int) Math.ceil(Math.max(L.z[s], L.z[s + 1]) + m), CASILLA) - minC;
                for (int a = Math.max(0, z0); a <= Math.min(celdas - 1, z1); a++)
                    for (int b = Math.max(0, x0); b <= Math.min(celdas - 1, x1); b++) {
                        int i = a * celdas + b;
                        if (c.get(i) == null) c.set(i, new ArrayList<>());
                        c.get(i).add(k);
                        c.get(i).add(s);
                    }
            }
        }
        tramos = new int[celdas * celdas][];
        for (int i = 0; i < tramos.length; i++) {
            List<Integer> l = c.get(i);
            if (l == null) continue;
            tramos[i] = l.stream().mapToInt(Integer::intValue).toArray();
        }
    }

    public Mapa.Linea linea(int k) {
        return lineas[k];
    }

    /**
     * El tramo mas cercano a (x, z) contando el ancho (el que tiene menos "distancia - ancho / 2"): rellena {@code out} y dice
     * si hay alguno en la casilla.
     */
    public boolean cerca(double x, double z, Cerca out) {
        out.d = Double.MAX_VALUE;
        out.linea = -1;
        int b = Math.floorDiv((int) Math.floor(x), CASILLA) - minC, a = Math.floorDiv((int) Math.floor(z), CASILLA) - minC;
        if (a < 0 || b < 0 || a >= celdas || b >= celdas) return false;
        int[] t = tramos[a * celdas + b];
        if (t == null) return false;
        double mejor = Double.MAX_VALUE;
        for (int i = 0; i < t.length; i += 2) {
            Mapa.Linea L = lineas[t[i]];
            int s = t[i + 1];
            double ax = L.x[s], az = L.z[s], vx = L.x[s + 1] - ax, vz = L.z[s + 1] - az;
            double l2 = vx * vx + vz * vz;
            double u = l2 > 0 ? ((x - ax) * vx + (z - az) * vz) / l2 : 0;
            u = Math.max(0, Math.min(1, u));
            double px = ax + u * vx - x, pz = az + u * vz - z;
            double d = Math.sqrt(px * px + pz * pz);
            double ancho = L.ancho[s] + (L.ancho[s + 1] - L.ancho[s]) * u;
            double f = d - ancho / 2;
            if (f < mejor) {
                mejor = f;
                out.d = d;
                out.ancho = ancho;
                out.nivel = L.nivel[s] + (L.nivel[s + 1] - L.nivel[s]) * u;
                out.arriba = Math.max(L.nivel[s], L.nivel[s + 1]);
                out.abajo = Math.min(L.nivel[s], L.nivel[s + 1]);
                out.t = (s + u) / (L.x.length - 1);
                out.linea = t[i];
            }
        }
        return out.linea >= 0;
    }
}
