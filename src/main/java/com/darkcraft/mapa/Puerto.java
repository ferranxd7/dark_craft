package com.darkcraft.mapa;

/**
 * El terreno de la Ciudad Portuaria (parte 10o, 1-12-2026; respuestas 21 a 24, 37, 46 y 47 del formulario de 50 preguntas:
 * "por toda la costa de la region", "el resto de la region, campos y aldeas", "los acantilados, de unos 200", "muchas
 * cascadas", "al fondo, colinas", "el Rio de Hiel cruza la ciudad, con puentes"). Solo Java (lo usa {@link Terreno#alturaDe};
 * despues lo usaran las obras de la ciudad).
 *
 * <p>Todo se mide desde <b>el frente</b>: una linea a mano por toda la costa de la region (de norte a sur), el pie de los
 * acantilados en el agua o el borde de los muelles; de cada columna, {@code d} (lo lejos del frente: + tierra adentro) y
 * {@code zf} (la z del punto del frente mas cercano: el frente siempre va hacia el sur, asi que zf dice en que tramo se
 * esta). Los tramos, de norte a sur:</p>
 * <ul>
 * <li>los acantilados del norte: de unos 190 a pico sobre el mar, con repisas, cascadas que caen al mar y, al pie, a ratos,
 * unas rocas;</li>
 * <li>el astillero: al pie del acantilado, una tira llana junto al agua (los muelles, el astillero y el barrio de pescadores;
 * dos cascadas caen en pozas al fondo);</li>
 * <li>el cabo: la tira se estrecha a un muelle de 18 que da la vuelta al pie del cabo (en el cabo ira el faro);</li>
 * <li>el puerto: la tira ancha (de 110 a 140: los muelles, el mercado y la ciudad baja); al norte del rio, detras, la ciudad
 * que sube en once gradas (de 15 en 15 y de unos 19 de fondo: la piedra a pico; a veces dos se juntan en una) hasta lo alto (la
 * ciudad alta) y el castillo en un cerro sobre la garganta del rio; al sur del rio, el acantilado a pico, verde, con tres
 * cascadas que caen en pozas al fondo de la tira (como en la imagen); el Rio de Hiel llega por una garganta honda y cae al
 * fondo de la tira en una cascada de 112 y cruza la tira en un canal hasta el puerto; la darsena, honda;</li>
 * <li>los acantilados del sur, como los del norte (mas bajos hacia el Paramo).</li>
 * </ul>
 * <p>Lo alto, a unos 253 (190 sobre el mar), baja despacio tierra adentro hasta las colinas del diseno (de 650 a 1.500 del
 * frente). Las obras (los muelles, las casas, el castillo...) van encima, en partes que vienen.</p>
 */
public final class Puerto {
    // ------------------------------------------------------------------ las medidas

    /** La altura del suelo de la tira de abajo (el agua del mar llega a 63: la tira queda 3 por encima). */
    public static final int TIRA = Terreno.MAR + 3;
    /** Las alturas de las once gradas del puerto (de abajo arriba; de 15 en 15 y de 16 en 16). */
    public static final int[] GRADAS = {83, 98, 114, 129, 145, 160, 176, 191, 207, 222, 238};
    /** El suelo de la alcoba del pie de la cascada del rio (la poza es el rio). */
    public static final int MUESCA_SUELO = Terreno.MAR + 2;
    /** El nivel del Rio de Hiel en lo alto (el agua llega hasta 177: su superficie, a 178). */
    public static final int NIVEL_RIO = 178;
    /** El castillo: el cerro de lo alto (el centro, lo alto llano y su radio). */
    public static final double CASTILLO_X = 10800, CASTILLO_Z = -4180;
    public static final int CASTILLO_Y = 298;
    public static final double CASTILLO_R = 100;

    /** Lo que es una columna ({@link Terreno.Columna#puerto}). */
    public static final int NADA = 0, P_TIRA = 1, P_GRADA = 2, P_PARED = 3, P_ALTO = 4, P_MUESCA = 5, P_PIE = 6, P_MAR = 7,
            P_GARGANTA = 8;

    // ------------------------------------------------------------------ el frente

    /**
     * El frente (de norte a sur): el pie de los acantilados o el borde de los muelles. Los del puerto, rectos (los muelles:
     * el del norte, el largo y el del sur); los demas siguen la costa del diseno.
     */
    private static final double[][] PUNTOS = {
            {9852, -6800}, {9856, -6600}, {9868, -6420}, {9890, -6280}, {9906, -6150}, {9934, -6040}, {9978, -5935},
            {10025, -5835}, {10055, -5730}, {10100, -5630}, {10185, -5530}, {10280, -5430}, {10385, -5325},
            {10480, -5215}, {10560, -5110}, {10630, -5015},
            // el astillero (recto)
            {10700, -4945}, {10810, -4845}, {10920, -4745}, {11030, -4645}, {11120, -4562},
            // el cabo
            {11185, -4480}, {11232, -4380}, {11258, -4280}, {11256, -4210},
            // el puerto: el muelle del norte, el largo y el del sur
            {11232, -4140}, {11205, -4070}, {11178, -4000}, {11166, -3950}, {11165, -3880}, {11165, -3800},
            {11165, -3720}, {11165, -3640}, {11168, -3590}, {11185, -3525}, {11220, -3460}, {11258, -3400},
            {11290, -3340},
            // los acantilados del sur
            {11300, -3260}, {11305, -3150}, {11310, -3020}, {11309, -2900}, {11305, -2790}, {11290, -2690},
            {11266, -2600}, {11250, -2490}, {11240, -2390}, {11228, -2280}, {11210, -2150}};

    /** Los puntos del frente, cada PASO bloques (de la curva por los puntos de arriba): x, z y lo andado. */
    private static final double PASO = 6;
    private static final double[] FX, FZ, FS;
    private static final int N;
    private static final double X_MIN, X_MAX, Z_MIN, Z_MAX;

    static {
        // una curva de Catmull-Rom centripeta por los puntos (asi los tramos rectos siguen rectos) y, sobre ella, puntos cada PASO
        int n = PUNTOS.length;
        java.util.List<double[]> fino = new java.util.ArrayList<>();
        for (int i = 0; i + 1 < n; i++) {
            double[] p0 = PUNTOS[Math.max(0, i - 1)], p1 = PUNTOS[i], p2 = PUNTOS[i + 1], p3 = PUNTOS[Math.min(n - 1, i + 2)];
            for (int k = 0; k < 40; k++) fino.add(catmull(p0, p1, p2, p3, k / 40.0));
        }
        fino.add(PUNTOS[n - 1]);
        double[] largo = new double[fino.size()];
        for (int i = 1; i < fino.size(); i++)
            largo[i] = largo[i - 1] + Math.hypot(fino.get(i)[0] - fino.get(i - 1)[0], fino.get(i)[1] - fino.get(i - 1)[1]);
        int m = (int) Math.floor(largo[largo.length - 1] / PASO) + 1;
        FX = new double[m];
        FZ = new double[m];
        FS = new double[m];
        int j = 0;
        double xmin = 1e9, xmax = -1e9;
        for (int i = 0; i < m; i++) {
            double s = i * PASO;
            while (j + 2 < largo.length && largo[j + 1] < s) j++;
            double u = (s - largo[j]) / Math.max(1e-9, largo[j + 1] - largo[j]);
            u = Math.max(0, Math.min(1, u));
            FX[i] = fino.get(j)[0] + (fino.get(j + 1)[0] - fino.get(j)[0]) * u;
            FZ[i] = fino.get(j)[1] + (fino.get(j + 1)[1] - fino.get(j)[1]) * u;
            FS[i] = s;
            xmin = Math.min(xmin, FX[i]);
            xmax = Math.max(xmax, FX[i]);
            if (i > 0 && FZ[i] <= FZ[i - 1]) throw new IllegalStateException("el frente del puerto no va siempre hacia el sur");
        }
        N = m;
        X_MIN = xmin;
        X_MAX = xmax;
        Z_MIN = FZ[0];
        Z_MAX = FZ[m - 1];
    }

    private static double[] catmull(double[] p0, double[] p1, double[] p2, double[] p3, double t) {
        double t0 = 0, t1 = t0 + Math.pow(Math.max(1e-6, Math.hypot(p1[0] - p0[0], p1[1] - p0[1])), 0.5);
        double t2 = t1 + Math.pow(Math.max(1e-6, Math.hypot(p2[0] - p1[0], p2[1] - p1[1])), 0.5);
        double t3 = t2 + Math.pow(Math.max(1e-6, Math.hypot(p3[0] - p2[0], p3[1] - p2[1])), 0.5);
        double tt = t1 + (t2 - t1) * t;
        double[] r = new double[2];
        for (int c = 0; c < 2; c++) {
            double a1 = (t1 - tt) / (t1 - t0) * p0[c] + (tt - t0) / (t1 - t0) * p1[c];
            double a2 = (t2 - tt) / (t2 - t1) * p1[c] + (tt - t1) / (t2 - t1) * p2[c];
            double a3 = (t3 - tt) / (t3 - t2) * p2[c] + (tt - t2) / (t3 - t2) * p3[c];
            double b1 = (t2 - tt) / (t2 - t0) * a1 + (tt - t0) / (t2 - t0) * a2;
            double b2 = (t3 - tt) / (t3 - t1) * a2 + (tt - t1) / (t3 - t1) * a3;
            r[c] = (t2 - tt) / (t2 - t1) * b1 + (tt - t1) / (t2 - t1) * b2;
        }
        return r;
    }

    /**
     * El punto del frente mas cercano a (x, z), si esta a menos de {@code max}: {@code o} = {d (+ tierra adentro), s (lo
     * andado por el frente desde el norte), zf, xf, nx, nz (hacia tierra)}.
     */
    public static boolean frente(double x, double z, double max, double[] o) {
        if (x < X_MIN - max || x > X_MAX + max || z < Z_MIN - max || z > Z_MAX + max) return false;
        // el primero con FZ >= z (el frente va siempre hacia el sur: FZ crece)
        int lo = 0, hi = N - 1;
        while (lo < hi) {
            int mid = (lo + hi) >>> 1;
            if (FZ[mid] < z) lo = mid + 1;
            else hi = mid;
        }
        double mejor = max * max;
        int bi = -1;
        double bu = 0;
        // hacia el norte y hacia el sur hasta que la z de los tramos ya queda mas lejos que lo mejor
        for (int i = Math.min(lo, N - 2); i >= 0; i--) {
            double dz = z - FZ[i + 1];
            if (dz > 0 && dz * dz > mejor) break;
            double[] r = tramo(i, x, z);
            if (r[0] < mejor) {
                mejor = r[0];
                bi = i;
                bu = r[1];
            }
        }
        for (int i = Math.max(0, lo); i < N - 1; i++) {
            double dz = FZ[i] - z;
            if (dz > 0 && dz * dz > mejor) break;
            double[] r = tramo(i, x, z);
            if (r[0] < mejor) {
                mejor = r[0];
                bi = i;
                bu = r[1];
            }
        }
        if (bi < 0) return false;
        double tx = FX[bi + 1] - FX[bi], tz = FZ[bi + 1] - FZ[bi], tl = Math.hypot(tx, tz);
        tx /= tl;
        tz /= tl;
        double xf = FX[bi] + (FX[bi + 1] - FX[bi]) * bu, zf = FZ[bi] + (FZ[bi + 1] - FZ[bi]) * bu;
        double nx = -tz, nz = tx;
        // con signo: + hacia tierra (a la derecha yendo hacia el sur: el oeste)
        double d = Math.sqrt(mejor);
        double lado = (x - xf) * nx + (z - zf) * nz;
        o[0] = lado >= 0 ? d : -d;
        o[1] = FS[bi] + PASO * bu;
        o[2] = zf;
        o[3] = xf;
        o[4] = nx;
        o[5] = nz;
        return true;
    }

    private static final ThreadLocal<double[]> TR = ThreadLocal.withInitial(() -> new double[2]);

    private static double[] tramo(int i, double x, double z) {
        double ax = FX[i], az = FZ[i], vx = FX[i + 1] - ax, vz = FZ[i + 1] - az;
        double l2 = vx * vx + vz * vz;
        double u = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / l2));
        double px = ax + u * vx - x, pz = az + u * vz - z;
        double[] r = TR.get();
        r[0] = px * px + pz * pz;
        r[1] = u;
        return r;
    }

    /** El punto del frente a la altura zf (el primero con FZ >= zf): x, z, nx, nz. */
    public static double[] puntoEn(double zf) {
        int i = 0;
        while (i + 2 < N && FZ[i + 1] < zf) i++;
        double u = Math.max(0, Math.min(1, (zf - FZ[i]) / (FZ[i + 1] - FZ[i])));
        double tx = FX[i + 1] - FX[i], tz = FZ[i + 1] - FZ[i], tl = Math.hypot(tx, tz);
        return new double[]{FX[i] + (FX[i + 1] - FX[i]) * u, zf, -tz / tl, tx / tl};
    }

    // ------------------------------------------------------------------ los tramos (por la z del punto del frente)

    /** Lo que es astillero (la tira de 100), cabo (el muelle de 18) o puerto (la tira ancha y las gradas), de 0 a 1. */
    static double astillero(double zf) {
        return Terreno.suave(-5060, -4985, zf) * Terreno.suave(-4520, -4590, zf);
    }

    static double cabo(double zf) {
        return Terreno.suave(-4600, -4520, zf) * Terreno.suave(-4140, -4215, zf);
    }

    static double puerto(double zf) {
        return Terreno.suave(-4225, -4150, zf) * Terreno.suave(-3330, -3405, zf);
    }

    /** Las gradas: en el puerto, al norte del rio (se cierran hacia el cabo y hacia la garganta). */
    static double gradas(double zf) {
        return Terreno.suave(-4215, -4150, zf) * Terreno.suave(-3925, -3965, zf);
    }

    /** Lo que hay muelle (el agua honda al pie de la tira: astillero, cabo y puerto). */
    static double muelle(double zf) {
        return Math.max(astillero(zf), Math.max(cabo(zf), puerto(zf)));
    }

    // ------------------------------------------------------------------ el terreno

    private final int hiel;
    private final Ruido rAlto = new Ruido(9701), rTira = new Ruido(9702), rGrada = new Ruido(9703), rPie = new Ruido(9704),
            rPiso = new Ruido(9705), rRepisa = new Ruido(9706), rFondo = new Ruido(9707), rRio = new Ruido(9708),
            rCima = new Ruido(9709), rCanal = new Ruido(9710);

    /** {@code hiel}: el numero del Rio de Hiel entre los rios del mapa (el ultimo). */
    Puerto(int hiel) {
        this.hiel = hiel;
    }

    /** Lo que se sabe de una columna (ademas de su altura). */
    static final class Sitio {
        int que;
        boolean repisa, mar;
        double d, s, zf;
        /** La grada (1 a 11), 0 en la tira, 12 en lo alto (-1: ninguna). */
        int grada;
        /** El nivel del rio aqui (NaN: el del mapa) y, en la cascada del rio, la y del agua de arriba (Simas.SIN: no). */
        double rioNivel;
        int cae;

        void limpiar() {
            que = NADA;
            repisa = false;
            mar = false;
            d = Double.NaN;
            s = 0;
            zf = 0;
            grada = -1;
            rioNivel = Double.NaN;
            cae = Simas.SIN;
        }
    }

    private static final ThreadLocal<double[]> FR = ThreadLocal.withInitial(() -> new double[6]);

    /** Si (x, z) puede tocar la ciudad (para no buscar el frente en todo el mapa). */
    static boolean cerca(double x, double z) {
        return x > X_MIN - 1800 && x < X_MAX + 900 && z > Z_MIN - 300 && z < Z_MAX + 300;
    }

    /** El ancho de la tira de abajo en el sitio (zf, con su ruido). */
    double tira(double x, double z, double zf) {
        double a = astillero(zf), c = cabo(zf), p = puerto(zf);
        double wp = 125 + 14 * rTira.fbm(x, z, 520, 2), wa = 100 + 10 * rTira.fbm(x + 900, z, 420, 2);
        return Math.max(Math.max(wa * a, 18 * c), wp * p);
    }

    /** Lo alto (la ciudad alta): unos 253 con lomas suaves, mas bajo hacia el Paramo. */
    double alto(double x, double z, double zf) {
        double t = 253 + 7 * rAlto.fbm(x, z, 900, 2) + 2.2 * rAlto.fbm(x + 300, z - 100, 170, 2);
        return t - 52 * Terreno.suave(-3100, -2560, zf);
    }

    /** El cerro del castillo encima de lo alto (lo alto del cerro, llano, a CASTILLO_Y). */
    double castillo(double x, double z, double t) {
        double dc = Math.hypot(x - CASTILLO_X, z - CASTILLO_Z);
        if (dc > CASTILLO_R + 70) return t;
        double borde = CASTILLO_R + 6 * rCima.en(x / 40.0, z / 40.0) + 2 * rCima.en(x / 11.0, z / 11.0);
        double q = Terreno.suave(borde + 62, borde, dc);
        // (la ladera, empinada: en escalones de roca)
        double y = t + (CASTILLO_Y - t) * q;
        if (q < 1) y = Math.min(CASTILLO_Y, Terreno.terraza(y, 9, 0.35));
        return Math.max(t, y);
    }

    /**
     * El borde de delante de la grada k (1 a 11, la ultima: el pie de lo alto; 0: el fondo de la tira), con su ruido. Cada una,
     * de unos 19 de fondo (de 9 a 29); a ratos, ninguno (dos se juntan en una pared de 30).
     */
    double borde(int k, double x, double z, double W, double wg) {
        double e = W;
        for (int j = 0; j < k; j++) e += wg * Math.max(0, 19 + 12 * rGrada.fbm(x + j * 1013, z - j * 731, 260, 2));
        return e + wg * 2.5 * rGrada.fbm(x - 77 * k, z + 31 * k, 120, 2);
    }

    /** Cuantas gradas hay. */
    static final int NG = GRADAS.length;

    /**
     * La altura de una pared a pico con repisas a la distancia e de su pie (+ hacia dentro): pisos de 22 a 38 de alto; cada
     * uno se mete hacia dentro de 0 a 2,5 bloques (las repisas; {@code repisas} 0 las quita). Por dentro de lo que se meten
     * todos, sin limite (lo corta lo alto).
     */
    double pared(double e, double x, double z, double base, double repisas) {
        if (e < 0) return Double.NEGATIVE_INFINITY;
        double y = base, dentro = 0;
        for (int k = 0; k < 16; k++) {
            y += 30 + 8 * rPiso.en(x / 190.0 + k * 3.1, z / 190.0 - k * 1.3);
            dentro += repisas * Math.max(0, 1.5 * rRepisa.en(x / 46.0 + k * 1.7, z / 46.0 - k * 2.3) + 0.25);
            if (e < dentro) return y;
        }
        return Double.POSITIVE_INFINITY;
    }

    /**
     * Lo que se mete la pared de un acantilado (de 0 a unos 12): canales y espolones de 10 a 30 de ancho que bajan de arriba
     * abajo, como en las paredes de verdad (con la luz y la sombra de cada uno), y otros mas finos a trozos; nada junto a las
     * cascadas (la pared recta de su alcoba) ni junto al Rio de Hiel ({@code lejosRio}: lo lejos de su orilla).
     */
    double canales(double x, double z, double cerca, double lejosRio) {
        double c = 7.5 * rCanal.en(x / 26.0, z / 26.0) + 2.0 * rCanal.en(x / 11.0 + 31.7, z / 11.0 - 12.1) + 2.5;
        return Math.max(0, c) * Terreno.suave(12, 22, cerca) * Terreno.suave(8, 30, lejosRio);
    }

    /** Lo que se aparta el pie de un acantilado del frente (las rocas del pie: de 0 a 6), sin nada junto a las cascadas. */
    double pie(double x, double z, double cerca) {
        double p = 2.2 + 3.5 * rPie.fbm(x, z, 110, 2) + 1.3 * rPie.en(x / 17.0, z / 17.0);
        return Math.max(0, p) * Terreno.suave(4, 9, cerca);
    }

    /**
     * La altura nueva de la columna (x, z) a partir de la que hay ({@code h}; {@code hb}: la del diseno); {@code costa}: lo
     * lejos de la costa del diseno; {@code w}: el peso de la region; {@code rioLinea}, {@code rioD}, {@code rioMitad}: el rio
     * mas cercano, lo lejos de su eje y la mitad de su ancho (MAX_VALUE si ninguno).
     */
    double aplicar(double x, double z, double h, double costa, double w, int rioLinea, double rioD, double rioMitad, Sitio s) {
        s.limpiar();
        if (!cerca(x, z) || costa > 1700 || costa < -700) return h;
        double fuerza = Terreno.suave(0.18, 0.55, w);
        if (fuerza <= 0) return h;
        double[] f = FR.get();
        if (!frente(x, z, 1750, f)) return h;
        double d = f[0], zf = f[2];
        s.d = d;
        s.s = f[1];
        s.zf = zf;
        if (d > 1500 || d < -600) return h;
        boolean esHiel = rioLinea == hiel && rioD < Double.MAX_VALUE;
        double cerca = cascadaCerca(x, z);
        double W = tira(x, z, zf);
        double wg = gradas(zf);
        double top = alto(x, z, zf);
        double ponte;
        int que;
        boolean repisa = false;
        int grada = -1;
        if (d < 0) {
            // el mar: la darsena del puerto, honda y llana; delante de los acantilados, hondo enseguida
            double mu = muelle(zf);
            double acant = Terreno.MAR - 2.5 + 0.45 * d + 1.6 * rFondo.fbm(x, z, 34, 2);
            double dars = Terreno.MAR - 11 + 1.1 * rFondo.fbm(x + 500, z, 46, 2) + 2.5 * Terreno.suave(-6, 0, d) * (1 - mu);
            double fo = acant + (dars - acant) * mu * Terreno.suave(-330, -230, d);
            fo = Math.min(fo, Terreno.MAR - 1.6);
            // (lejos, el fondo del diseno)
            double lejos = Terreno.suave(-260, -480, d);
            ponte = fo + (Math.min(h, Terreno.MAR - 1.6) - fo) * lejos;
            que = P_MAR;
            s.mar = true;
        } else {
            double pieAc = pie(x, z, cerca) * (1 - Terreno.suave(2, 10, W));
            // los canales de la pared (no en las gradas)
            double can = wg > 0.06 ? 0 : canales(x, z, cerca, esHiel ? rioD - rioMitad : 999);
            if (d < W || (W >= 1 && d < W + can)) {
                // la tira: llana (tambien en el fondo de los canales del acantilado de detras)
                ponte = TIRA;
                que = P_TIRA;
                grada = 0;
            } else if (W < 1 && d < pieAc + can) {
                // el pie de un acantilado (y el fondo de sus canales): unas rocas junto al agua
                ponte = Terreno.MAR + 1 + 0.9 * rPie.en(x / 6.0, z / 6.0);
                que = P_PIE;
            } else {
                // las gradas y lo alto
                double eN = borde(NG, x, z, W, wg);
                double base = W < 1 ? Terreno.MAR + 1 : TIRA;
                boolean hayGradas = wg > 0.06;
                if (hayGradas && d < eN) {
                    grada = 1;
                    while (grada < NG && d >= borde(grada, x, z, W, wg)) grada++;
                    ponte = GRADAS[grada - 1];
                    que = P_GRADA;
                } else {
                    // la pared de la ultima grada (o del acantilado) y lo alto, con el cerro del castillo
                    double alto = castillo(x, z, top);
                    double desde = hayGradas ? GRADAS[NG - 1] : base;
                    double e = d - (hayGradas ? eN : W + pieAc + can);
                    double rep = Terreno.suave(3.5, 8, cerca) * (1 - 0.6 * wg);
                    double p = pared(e, x, z, desde, rep);
                    ponte = Math.min(p, alto);
                    que = ponte >= alto - 0.01 ? P_ALTO : P_PARED;
                    repisa = que == P_PARED && p > desde + 2;
                    grada = que == P_ALTO ? NG + 1 : -1;
                }
            }
            // tierra adentro: lo alto baja despacio hasta las colinas del diseno
            double dentro = Terreno.suave(1500, 650, d);
            ponte = h + (ponte - h) * dentro;
        }
        // el Rio de Hiel: la garganta honda en lo alto, la muesca de la cascada en las gradas y el canal de la tira
        if (esHiel && d > -60 && d < 1500) {
            double mitad = rioMitad;
            // el borde de la cascada: metido en la garganta, a unos 14 del pie del acantilado (la alcoba de la poza)
            double brinco = W + 14 + 2 * rRio.fbm(x + 40, z, 30, 1);
            double ruido = 2.2 * rRio.fbm(x, z, 60, 2) + 0.8 * rRio.en(x / 9.0, z / 9.0);
            if (d >= brinco) {
                // la garganta: el suelo a 2 por encima del agua y las paredes a pico hasta lo de arriba
                double ancho = mitad + 5 + ruido;
                double q = Terreno.suave(ancho, ancho + 9, rioD);
                double fondoG = NIVEL_RIO + 2;
                double hasta = Terreno.suave(1400, 900, d);
                if (hasta > 0 && ponte > fondoG) {
                    double nuevo = fondoG + (ponte - fondoG) * q;
                    ponte = ponte + (nuevo - ponte) * hasta;
                    if (q < 0.99 && hasta > 0.5) {
                        que = rioD < ancho + 1 ? P_GARGANTA : P_PARED;
                        grada = -1;
                        repisa = false;
                    }
                }
                if (d < 1000) s.rioNivel = NIVEL_RIO;
                // la cascada: el agua que cae justo delante del borde
            } else {
                // la alcoba del pie de la cascada (del fondo de la tira al borde: mas ancha que la garganta) y el canal de la tira
                double ancho = mitad + 14 + 8 * Terreno.suave(W, brinco, d) + ruido;
                if (d >= W - 1 && rioD < ancho + 0.5) {
                    ponte = MUESCA_SUELO;
                    que = P_MUESCA;
                    grada = -1;
                    repisa = false;
                }
                s.rioNivel = Terreno.MAR;
                if (rioD < mitad && d >= brinco - 2) s.cae = NIVEL_RIO - 1;
            }
        }
        // las cascadas: el acantilado de detras, recto (sin repisas), y delante, hueco hasta el agua o la poza
        if (cerca < 12) ponte = alcoba(x, z, ponte, s);
        s.que = que;
        s.repisa = repisa;
        s.grada = grada;
        double nuevo = h + (ponte - h) * fuerza;
        if (s.mar && nuevo >= Terreno.MAR - 1) s.mar = false;
        return nuevo;
    }

    // ------------------------------------------------------------------ las cascadas

    /**
     * Las cascadas (como las de la Cienaga de Morvos: x, z de la primera columna del agua, hacia la pared, la y de la fuente,
     * la de la poza —{@link Morvos#SIN_POZA}: cae al mar—, hacia que lado siguen y el ancho): las de los acantilados del norte
     * y del sur caen al mar; las del astillero, en pozas al fondo de la tira. Salen de los tramos de arriba (se calculan al
     * empezar).
     */
    public static final int[][] CASCADAS;

    /** Donde van (zf, ancho, lo que baja la fuente desde lo alto). */
    private static final double[][] SITIOS_CASCADAS = {
            // los acantilados del norte
            {-6240, 4, 9}, {-6060, 3, 14}, {-5880, 5, 8}, {-5700, 3, 12}, {-5520, 4, 7}, {-5330, 3, 15}, {-5150, 4, 10},
            // el astillero (caen en pozas al fondo de la tira)
            {-4890, 3, 10}, {-4690, 4, 8},
            // el acantilado del puerto, al sur del rio (como en la imagen: caen en pozas al fondo de la tira, detras de las
            // casas)
            {-3790, 4, 9}, {-3655, 3, 13}, {-3500, 5, 7},
            // los acantilados del sur
            {-3215, 4, 9}, {-3060, 3, 13}, {-2905, 5, 8}, {-2760, 3, 11}};

    static {
        Puerto p = new Puerto(-1);
        int[][] t = new int[SITIOS_CASCADAS.length][];
        for (int i = 0; i < t.length; i++) {
            double zf = SITIOS_CASCADAS[i][0];
            int ancho = (int) SITIOS_CASCADAS[i][1];
            double[] pt = puntoEn(zf);
            double nx = pt[2], nz = pt[3];
            // hacia la pared: el eje que mas se parece a la normal
            int dx = 0, dz = 0;
            if (Math.abs(nx) > Math.abs(nz)) dx = nx > 0 ? 1 : -1;
            else dz = nz > 0 ? 1 : -1;
            double W = p.tira(pt[0], pt[1], zf);
            // el pie de la pared: el frente (o el fondo de la tira) y, delante, la columna del agua. Con tira, se busca andando
            // tierra adentro por la normal hasta donde acaba la tira de verdad (con el frente curvo, el punto del frente mas
            // cercano de cada columna y su ancho son otros: en la build 89 la de -3500 quedo 24 dentro de la tira, y su pared
            // recta hasta lo alto era un pilar de 7 x 9 en medio)
            double pie = W;
            if (W > 1) {
                double[] f = new double[6];
                for (double u = Math.max(1, W - 60); u < W + 90; u += 0.5) {
                    double qx = pt[0] + nx * u, qz = pt[1] + nz * u;
                    if (frente(qx, qz, 1750, f) && f[0] >= p.tira(qx, qz, f[2])) {
                        pie = u;
                        break;
                    }
                }
            }
            double px = pt[0] + nx * pie, pz = pt[1] + nz * pie;
            int cx = (int) Math.floor(px) - dx, cz = (int) Math.floor(pz) - dz;
            // el lado: la primera columna, a un lado del centro
            int sx = -dz, sz = dx;
            int bx = cx - sx * ((ancho - 1) / 2), bz = cz - sz * ((ancho - 1) / 2);
            double top = p.alto(px + nx * 12, pz + nz * 12, zf);
            int fuente = (int) Math.floor(top - SITIOS_CASCADAS[i][2]);
            int poza = W > 1 ? TIRA - 1 : Morvos.SIN_POZA;
            t[i] = new int[]{bx, bz, dx, dz, fuente, poza, 1, ancho};
        }
        CASCADAS = t;
    }

    private static int[] cascadaRio;

    /**
     * La cascada del Rio de Hiel como las de {@link #CASCADAS} (para el cliente: la bruma, la espuma y el ruido; y para la
     * prueba): la busca una vez en el terreno (las columnas del agua que cae, cerca de donde el rio llega al acantilado del
     * puerto). Null si no la encuentra.
     */
    public static synchronized int[] cascadaRio(Terreno T) {
        if (cascadaRio != null) return cascadaRio.length == 0 ? null : cascadaRio;
        int x0 = Integer.MAX_VALUE, x1 = Integer.MIN_VALUE, z0 = Integer.MAX_VALUE, z1 = Integer.MIN_VALUE, arriba = 0;
        for (int z = -3940; z <= -3830; z++)
            for (int x = 11120; x >= 10960; x--) {
                Terreno.Columna c = T.columna(x, z);
                if (c.cae == Simas.SIN || !c.cauce) continue;
                x0 = Math.min(x0, x);
                x1 = Math.max(x1, x);
                z0 = Math.min(z0, z);
                z1 = Math.max(z1, z);
                arriba = Math.max(arriba, c.cae);
            }
        if (x0 > x1) {
            cascadaRio = new int[0];
            return null;
        }
        // (cae hacia el este: la pared, al oeste; la linea de las columnas, de norte a sur por la de mas al este)
        cascadaRio = new int[]{x1, z0, -1, 0, arriba, Terreno.MAR - 1, -1, z1 - z0 + 1};
        return cascadaRio;
    }

    /** Lo lejos de la cascada mas cercana (99 si ninguna a menos de 14). */
    static double cascadaCerca(double x, double z) {
        double mejor = 99;
        for (int[] c : CASCADAS) {
            double mx = c[0] - c[3] * c[6] * (c[7] - 1) * 0.5, mz = c[1] + c[2] * c[6] * (c[7] - 1) * 0.5;
            double dx = x - mx, dz = z - mz;
            if (Math.abs(dx) > 14 || Math.abs(dz) > 14) continue;
            mejor = Math.min(mejor, Math.sqrt(dx * dx + dz * dz) - (c[7] - 1) * 0.5);
        }
        return mejor;
    }

    /**
     * Junto a una cascada, la pared recta (de lado a lado del agua y dos mas a cada lado): detras de la linea del agua, la roca
     * hasta lo alto; en la linea y delante, hueco (hasta el agua del mar o la tira de la poza).
     */
    private double alcoba(double x, double z, double h, Sitio s) {
        int bx = (int) Math.floor(x), bz = (int) Math.floor(z);
        for (int[] c : CASCADAS) {
            int dx = c[2], dz = c[3];
            int sx = -dz * c[6], sz = dx * c[6];
            // a lo largo de la linea (l: de 0 a ancho - 1) y hacia la pared (a: 0 la linea del agua)
            int ex = bx - c[0], ez = bz - c[1];
            int l = ex * sx + ez * sz, a = ex * dx + ez * dz;
            if (l < -2 || l > c[7] + 1 || a < -5 || a > 7) continue;
            if (a >= 1) {
                double top = alto(x, z, s.zf) - 0.5;
                h = Math.max(h, top);
            } else if (l >= -1 && l <= c[7]) {
                double base = c[5] == Morvos.SIN_POZA ? Terreno.MAR - 3 : TIRA;
                if (h > base) h = base;
                if (c[5] == Morvos.SIN_POZA) s.mar = true;
            }
        }
        return h;
    }
}
