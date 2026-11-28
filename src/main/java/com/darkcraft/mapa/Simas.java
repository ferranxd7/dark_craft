package com.darkcraft.mapa;

/**
 * Las Simas de Umbria (fase 2, parte 9f): la region de abajo, bajo el Lago de Aurelia y los prados. Cuevas inmensas (salas
 * de 90 a 180 bloques de ancho y hasta 80 de alto unidas por galerias, con pilares), un rio que las cruza de noroeste a sur
 * (con su cauce, sus orillas y sus saltos) y las simas que dan nombre a la region: pozos que bajan desde los prados hasta
 * las cuevas. Todo en 2,5 D: para cada columna, el suelo y el techo de la cueva (con el techo algo desigual, como de
 * estalactitas) y el agua; el techo, siempre a 22 o mas de la superficie (bajo el lago, mas abajo). El techo de cristales y
 * raices que relucen (el "cielo falso") lo pone la vegetacion ({@code Vegetacion.decorarSimas}).
 *
 * <p>Solo Java (se prueba fuera del juego). Se puede usar desde varios hilos.</p>
 */
public final class Simas {
    public static final int SIN = Integer.MIN_VALUE;

    /** Lo de una columna: la cueva de {@code suelo} (el ultimo bloque macizo de abajo) a {@code techo} (el primero de
     *  arriba), el agua hasta {@code agua} - 1 y si es una sima (abierta al cielo: la superficie baja al suelo). */
    public static final class Hueco {
        public int suelo = SIN, techo = SIN, agua = SIN;
        public boolean pozo;
        /** Lo que baja la superficie (el borde de una sima, en embudo). */
        public int hundir;

        void nada() {
            suelo = techo = agua = SIN;
            pozo = false;
            hundir = 0;
        }

        public boolean hay() {
            return suelo != SIN;
        }
    }

    private final double[] px, pz;
    private final double minX, maxX, minZ, maxZ;
    // la distancia al borde (+ dentro), en una rejilla de 32 (de lejos se interpola)
    private static final int CELDA = 32;
    private final int gx, gz;
    private final float[] borde;
    private final Lineas rio;
    private final Ruido rCam = new Ruido(9301), rAlt = new Ruido(9302), rTun = new Ruido(9303), rPil = new Ruido(9304),
            rTecho = new Ruido(9305), rSuelo = new Ruido(9306), rBorde = new Ruido(9307), rPozo = new Ruido(9308);

    private static volatile Simas unica;

    public static Simas get() {
        Simas s = unica;
        if (s == null) {
            synchronized (Simas.class) {
                s = unica;
                if (s == null) unica = s = new Simas();
            }
        }
        return s;
    }

    public Simas() {
        int[] c = DatosContinente.SIMAS_CONTORNO;
        int n = c.length / 2;
        px = new double[n];
        pz = new double[n];
        double a = Double.MAX_VALUE, b = -Double.MAX_VALUE, e = Double.MAX_VALUE, f = -Double.MAX_VALUE;
        for (int i = 0; i < n; i++) {
            px[i] = c[2 * i];
            pz[i] = c[2 * i + 1];
            a = Math.min(a, px[i]);
            b = Math.max(b, px[i]);
            e = Math.min(e, pz[i]);
            f = Math.max(f, pz[i]);
        }
        minX = a;
        maxX = b;
        minZ = e;
        maxZ = f;
        gx = (int) Math.ceil((maxX - minX) / CELDA) + 2;
        gz = (int) Math.ceil((maxZ - minZ) / CELDA) + 2;
        borde = new float[gx * gz];
        for (int j = 0; j < gz; j++)
            for (int i = 0; i < gx; i++) borde[j * gx + i] = (float) distancia(minX + i * CELDA, minZ + j * CELDA);
        // el rio: niveles a escalones de 4 (asi el agua no va en rampa: salta)
        int[] r = DatosContinente.SIMAS_RIO;
        int m = r.length / 2;
        float[] rx = new float[m], rz = new float[m], ancho = new float[m], nivel = new float[m];
        for (int i = 0; i < m; i++) {
            rx[i] = r[2 * i];
            rz[i] = r[2 * i + 1];
            double t = (double) i / (m - 1);
            ancho[i] = (float) (16 + 10 * t);
            double nv = DatosContinente.SIMAS_RIO_ARRIBA + (DatosContinente.SIMAS_RIO_ABAJO - DatosContinente.SIMAS_RIO_ARRIBA) * t;
            nivel[i] = (float) (Math.round(nv / 4.0) * 4);
        }
        rio = new Lineas(new Mapa.Linea[]{new Mapa.Linea("rio de las Simas", rx, rz, ancho, nivel)}, 80);
    }

    /** La distancia al contorno (+ dentro, - fuera). */
    private double distancia(double x, double z) {
        boolean dentro = false;
        double mejor = Double.MAX_VALUE;
        int n = px.length;
        for (int i = 0, j = n - 1; i < n; j = i++) {
            if ((pz[i] > z) != (pz[j] > z) && x < (px[j] - px[i]) * (z - pz[i]) / (pz[j] - pz[i]) + px[i]) dentro = !dentro;
            double vx = px[i] - px[j], vz = pz[i] - pz[j], l2 = vx * vx + vz * vz;
            double u = l2 > 0 ? Math.max(0, Math.min(1, ((x - px[j]) * vx + (z - pz[j]) * vz) / l2)) : 0;
            double dx = px[j] + u * vx - x, dz = pz[j] + u * vz - z;
            mejor = Math.min(mejor, dx * dx + dz * dz);
        }
        return (dentro ? 1 : -1) * Math.sqrt(mejor);
    }

    /** Lo que esta dentro del contorno (+, en bloques) o fuera (-). */
    public double borde(double x, double z) {
        double fx = (x - minX) / CELDA, fz = (z - minZ) / CELDA;
        int i = (int) Math.floor(fx), j = (int) Math.floor(fz);
        if (i < 0 || j < 0 || i + 1 >= gx || j + 1 >= gz) return -1000;
        double u = fx - i, v = fz - j;
        return (borde[j * gx + i] * (1 - u) + borde[j * gx + i + 1] * u) * (1 - v)
                + (borde[(j + 1) * gx + i] * (1 - u) + borde[(j + 1) * gx + i + 1] * u) * v;
    }

    /** Si la columna puede tener algo de las Simas (lo de fuera del rectangulo, seguro que no). */
    public boolean cerca(double x, double z) {
        return x > minX - 8 && x < maxX + 8 && z > minZ - 8 && z < maxZ + 8;
    }

    private static double suave(double a, double b, double v) {
        double t = Math.max(0, Math.min(1, (v - a) / (b - a)));
        return t * t * (3 - 2 * t);
    }

    /** El azar de una casilla (de 0 a 1). */
    private static double azar(int a, int b, int sal) {
        long h = a * 0x9E3779B97F4A7C15L ^ b * 0xC2B2AE3D27D4EB4FL ^ sal * 0x165667B19E3779F9L;
        h ^= h >>> 31;
        h *= 0xBF58476D1CE4E5B9L;
        h ^= h >>> 29;
        return (h >>> 11) * 0x1.0p-53;
    }

    private static final double SALA = 420;

    /**
     * La cueva de la columna (x, z), que tiene la superficie en {@code superficie} (el ultimo bloque macizo): rellena
     * {@code h} (o lo deja vacio si no hay cueva).
     */
    public void hueco(double x, double z, int superficie, Hueco h) {
        h.nada();
        if (!cerca(x, z)) return;
        double bd = borde(x, z);
        if (bd < 0) return;
        // las salas: la casilla mas cercana con su sala (centro y radio al azar)
        double cam = -1;
        int ci = (int) Math.floor(x / SALA), cj = (int) Math.floor(z / SALA);
        for (int dj = -1; dj <= 1; dj++)
            for (int di = -1; di <= 1; di++) {
                int a = ci + di, b = cj + dj;
                double sx = (a + 0.2 + 0.6 * azar(a, b, 1)) * SALA, sz = (b + 0.2 + 0.6 * azar(a, b, 2)) * SALA;
                double rad = 85 + 85 * azar(a, b, 3);
                if (azar(a, b, 4) < 0.15) continue;           // alguna casilla sin sala
                double d = Math.hypot(x - sx, z - sz) / rad;
                cam = Math.max(cam, 1 - d);
            }
        cam += 0.16 * rBorde.fbm(x, z, 60, 2);
        // las galerias: donde un ruido pasa por cero (lineas que serpentean entre las salas)
        double tun = Math.max(1 - Math.abs(rTun.fbm(x, z, 640, 3)) / 0.055, 1 - Math.abs(rTun.fbm(z + 5000, x - 3000, 900, 2)) / 0.05);
        // el rio y las simas: siempre con cueva alrededor
        Lineas.Cerca rc = new Lineas.Cerca();
        boolean hayRio = rio.cerca(x, z, rc) && rc.d < 90;
        double riv = hayRio ? 1 - rc.d / (rc.ancho * 1.6) : -1;
        double pz = -1, radioPozo = 0, dPozo = 1e9;
        for (int[] p : DatosContinente.SIMAS_POZOS) {
            double d = Math.hypot(x - p[0], z - p[1]);
            if (d < p[2] * 3.2) {
                pz = Math.max(pz, 1 - d / (p[2] * 3.2));
                if (d - p[2] < dPozo - radioPozo) {
                    dPozo = d;
                    radioPozo = p[2];
                }
            }
        }
        double o = Math.max(Math.max(cam, tun * 0.75), Math.max(riv, pz));
        // cerca del borde de la region, menos cueva (se acaba en paredes, no de golpe)
        o -= 0.9 * (1 - suave(0, 160, bd));
        // pilares de roca en las salas
        if (o > 0 && o < 0.92 && pz < 0.4 && riv < 0.2 && rPil.fbm(x, z, 26, 2) > 0.58) return;
        if (o <= 0) return;
        double oo = Math.min(1, o);
        int suelo = Math.max(DatosContinente.MIN_Y + 6, (int) Math.round(-50 + 7 * rSuelo.fbm(x, z, 90, 3) - 5 * oo));
        // en cupula: con o = 1 - d (la distancia al borde de la sala), el alto va como la raiz de 1 - d^2
        double alto = 7 + 72 * Math.sqrt(oo * (2 - oo)) * (0.7 + 0.45 * (rAlt.fbm(x, z, 220, 2) + 0.5));
        int techo = (int) Math.round(suelo + alto - 5 * Math.max(0, rTecho.fbm(x, z, 9, 2)) - 2 * Math.max(0, rTecho.fbm(x + 77, z, 3, 1)));
        int agua = SIN;
        if (hayRio && rc.d < 70) {
            int nivel = (int) Math.round(rc.nivel);
            // las orillas suben hasta el nivel del rio; el cauce, por debajo
            double cerca = suave(70, 0, rc.d);
            suelo = (int) Math.round(suelo + (Math.max(suelo, nivel + 1) - suelo) * cerca);
            double medio = rc.ancho / 2;
            if (rc.d < medio) suelo = (int) Math.round(nivel - 2 - 3 * (1 - rc.d / medio));
            if (suelo < nivel) agua = nivel;
            techo = Math.max(techo, suelo + 12);
        }
        double rp = radioPozo * (1 + 0.18 * rPozo.fbm(x, z, 14, 2));
        boolean pozo = radioPozo > 0 && dPozo < rp;
        // el borde de la sima se hunde en embudo (el terreno que se ha ido cayendo dentro)
        if (radioPozo > 0 && !pozo && dPozo < rp * 1.55) {
            double f = 1 - (dPozo - rp) / (rp * 0.55);
            h.hundir = (int) Math.round(22 * f * f);
        }
        if (pozo) {
            h.suelo = suelo;
            h.techo = superficie + 1;
            h.agua = agua;
            h.pozo = true;
            return;
        }
        techo = Math.min(techo, Math.min(28, superficie - h.hundir - 22));
        if (techo - suelo < 5) return;
        h.suelo = suelo;
        h.techo = techo;
        h.agua = agua;
    }

    /** La cueva de las Simas, para los biomas (sin la superficie: el techo, sin recortar). */
    public void huecoSinSuperficie(double x, double z, Hueco h) {
        hueco(x, z, 200, h);
    }
}
