package com.darkcraft.mapa;

/**
 * La muralla de la Ciudad Portuaria (parte 11f; el formulario de 40 del 2-12-2026, respuestas 29 a 35: "por todo el borde de
 * tierra de la region", "enorme, de 25 a 35 de alto", "torres redondas y cuadradas mezcladas", "cada 200, mas grandes en las
 * esquinas", "puertas pocas y enormes", "vieja, con algun tramo roto"). La linea, las torres, las puertas y los tramos rotos
 * salen de {@link DatosMuro} ({@code tools/mapa/muro.py}). Solo Java (se prueba fuera del juego): para cada columna, lo que
 * hay, con los materiales de esta clase ({@link #BLOQUES}) y su direccion; lo pone {@code GeneradorContinente} y la lejania
 * lo pinta por tramos ({@link #tramos}).
 *
 * <p>Todo se mide desde el tramo recto mas cercano de la linea: a lo largo ({@code s}) y de lado ({@code o}, + hacia fuera de
 * la region). <b>El lienzo</b>: el cuerpo de 8 de grueso (o de -5 a 3) hasta el adarve, las losas a {@link #ya} (lo mas alto
 * del terreno de alrededor mas 25 a 35, en escalones de 1 o 2 con su escalera), las almenas por fuera (merlones de 2 y huecos de
 * 1) sobre la cornisa, el pretil por dentro con braseros de trecho en trecho, el talud de fuera en tres escalones,
 * contrafuertes cada 15 que acaban en talud, estandartes de la ciudad y hiedra que cuelga; la piedra de varios tonos (la de
 * Carcava, la sucia, el sillar gris, el oscuro y algo del claro, a manchas) y con musgo abajo. <b>Las torres</b>, con el
 * centro 3 por fuera de la linea: redondas (radio 8; 11 en las esquinas) con el tejado conico de pizarra azul o almenas, y
 * cuadradas (de 15; 21 en las esquinas) con almenas y garitas en las esquinas; macizas hasta el adarve, que las cruza por dos
 * puertas, y huecas encima, con pisos cada 7, una escala de mano, saeteras y los matacanes bajo lo alto. <b>Las puertas</b>:
 * el cuerpo de 31 a lo largo y 24 de fondo, mas alto que el lienzo, con el paso de 11 de ancho y 17 de alto bajo el arco
 * apuntado (su rosca de piedra labrada en las dos caras), las hojas abiertas contra los lados, el rastrillo levantado, la sala
 * de encima a la altura del adarve, almenas, estandartes y braseros sobre pedestales; el suelo del paso, a la altura de los
 * caminos ({@code gY}), con su rampa de adoquines a los dos lados, y dos torres redondas grandes con el tejado conico a los
 * lados, por fuera. <b>Los tramos rotos</b>: la muralla baja hasta casi el suelo y los escombros caen a los dos lados (se
 * pasa por encima). Donde pasa un rio, el agua sigue por debajo, con su reja.
 */
public final class MuroRegion {
    public static final int AIRE = 0, PIEDRA = 1, SUCIA = 2, GRIS = 3, OSCURA = 4, CLARA = 5, MUSGOSA = 6, LABRADA = 7,
            CORNISA = 8, ESC_LABRADA = 9, LOSA_LABRADA = 10, ESC_PIEDRA = 11, LOSAS = 12, MADERA = 13, BARROTES = 14,
            BARROTES_AGUA = 15, PIZARRA = 16, ESC_PIZARRA = 17, ESTANDARTE = 18, BRASERO = 19, HIEDRA = 20, ADOQUIN = 21,
            ESCALA = 22, ESC_ADOQUIN = 23;
    /**
     * El bloque de cada material. Los de direccion: las escaleras, la cornisa, el estandarte y la escala, su {@code facing};
     * la hiedra, la cara a la que se agarra. Los barrotes del agua, anegados.
     */
    public static final String[] BLOQUES = {"minecraft:air", "darkcraft:carcava", "darkcraft:carcava_sucia",
            "darkcraft:sillar_gris", "darkcraft:sillar_oscuro", "darkcraft:sillar_puerto", "darkcraft:carcava_musgosa",
            "darkcraft:carcava_lisa", "darkcraft:carcava_lisa_cornisa", "darkcraft:carcava_lisa_escalera",
            "darkcraft:carcava_lisa_losa", "darkcraft:carcava_escalera", "darkcraft:losas_puerto", "darkcraft:madera_negra",
            "darkcraft:barrotes", "darkcraft:barrotes", "darkcraft:pizarra_azul", "darkcraft:pizarra_azul_escalera",
            "darkcraft:estandarte_puerto", "darkcraft:brasero", "darkcraft:hiedra", "darkcraft:adoquin_puerto",
            "darkcraft:escalera_mano_roble", "darkcraft:adoquin_puerto_escalera"};
    /** Las direcciones: 0 norte (-z), 1 este (+x), 2 sur (+z), 3 oeste (-x); -1, ninguna. */
    public static final int NORTE = 0, ESTE = 1, SUR = 2, OESTE = 3;
    /** Hasta donde llega la muralla desde su linea (las torres de las esquinas y de las puertas, las rampas, los escombros). */
    public static final int R = 24;
    private static final int CELDA = 32;

    /** Donde poner: (x, y, z), el material y la direccion. */
    public interface Poner {
        void en(int x, int y, int z, int mat, int dir);
    }

    private static volatile MuroRegion INST;

    public static MuroRegion get() {
        MuroRegion m = INST;
        if (m == null) {
            synchronized (MuroRegion.class) {
                m = INST;
                if (m == null) INST = m = new MuroRegion(null);
            }
        }
        return m;
    }

    private Terreno T;
    private final int n;
    private final double[] ax, az, ux, uz, nx, nz, ln, s0;
    private final double total;
    private final int minX, maxX, minZ, maxZ;
    // el indice: para cada celda de 32 x 32, los tramos que pueden quedar a menos de R + 4 de algun punto de ella
    private final int a0, b0, na, nb;
    private final int[][] celdas;
    private volatile int[] ya;
    private double[] subidas = new double[0];
    private final Torre[] torres;
    private final Puerta[] puertas;
    private final double[] rotos;
    private final Ruido tono = new Ruido(0x4D55524FL);

    private static final class Torre {
        double s, cx, cz, ux, uz, nx, nz, oc;
        boolean redonda, grande, conica;
        int radio, alto;
        // la escala de mano: su celda y hacia donde mira
        int lx, lz, ldir;
    }

    private static final class Puerta {
        double s, cx, cz, ux, uz, nx, nz;
        volatile int gY = Integer.MIN_VALUE;
        final Torre[] lados = new Torre[2];
    }

    /** {@code t}: el terreno (null: el de siempre, {@link Terreno#get}; solo se mira para la altura del adarve). */
    public MuroRegion(Terreno t) {
        this.T = t;
        int[] L = DatosMuro.LINEA;
        n = L.length / 2 - 1;
        ax = new double[n];
        az = new double[n];
        ux = new double[n];
        uz = new double[n];
        nx = new double[n];
        nz = new double[n];
        ln = new double[n];
        s0 = new double[n];
        double s = 0;
        // un sitio de dentro (la ciudad): hacia fuera es lo contrario
        double cxIn = 9600, czIn = -3700;
        int mnx = Integer.MAX_VALUE, mxx = Integer.MIN_VALUE, mnz = Integer.MAX_VALUE, mxz = Integer.MIN_VALUE;
        for (int i = 0; i < n; i++) {
            double x0 = L[2 * i], z0 = L[2 * i + 1], x1 = L[2 * i + 2], z1 = L[2 * i + 3];
            double dx = x1 - x0, dz = z1 - z0, l = Math.hypot(dx, dz);
            ax[i] = x0;
            az[i] = z0;
            ux[i] = dx / l;
            uz[i] = dz / l;
            double px = -uz[i], pz = ux[i];
            double mx = (x0 + x1) / 2, mz = (z0 + z1) / 2;
            if ((cxIn - mx) * px + (czIn - mz) * pz > 0) {
                px = -px;
                pz = -pz;
            }
            nx[i] = px;
            nz[i] = pz;
            ln[i] = l;
            s0[i] = s;
            s += l;
            mnx = (int) Math.min(mnx, Math.min(x0, x1));
            mxx = (int) Math.max(mxx, Math.max(x0, x1));
            mnz = (int) Math.min(mnz, Math.min(z0, z1));
            mxz = (int) Math.max(mxz, Math.max(z0, z1));
        }
        total = s;
        minX = mnx - R - 2;
        maxX = mxx + R + 2;
        minZ = mnz - R - 2;
        maxZ = mxz + R + 2;
        a0 = Math.floorDiv(minX - 8, CELDA);
        b0 = Math.floorDiv(minZ - 8, CELDA);
        na = Math.floorDiv(maxX + 8, CELDA) - a0 + 1;
        nb = Math.floorDiv(maxZ + 8, CELDA) - b0 + 1;
        celdas = new int[na * nb][];
        double alcance = R + 4 + CELDA * 0.75;
        for (int i = 0; i < n; i++) {
            double x0 = ax[i], z0 = az[i], x1 = ax[i] + ux[i] * ln[i], z1 = az[i] + uz[i] * ln[i];
            int ca = Math.max(a0, Math.floorDiv((int) Math.floor(Math.min(x0, x1) - alcance), CELDA));
            int cb = Math.min(a0 + na - 1, Math.floorDiv((int) Math.floor(Math.max(x0, x1) + alcance), CELDA));
            int ka = Math.max(b0, Math.floorDiv((int) Math.floor(Math.min(z0, z1) - alcance), CELDA));
            int kb = Math.min(b0 + nb - 1, Math.floorDiv((int) Math.floor(Math.max(z0, z1) + alcance), CELDA));
            for (int a = ca; a <= cb; a++)
                for (int b = ka; b <= kb; b++) {
                    double qx = (a + 0.5) * CELDA, qz = (b + 0.5) * CELDA;
                    if (distSeg(i, qx, qz) > alcance) continue;
                    int q = (a - a0) + (b - b0) * na;
                    int[] v = celdas[q];
                    int[] nv = v == null ? new int[1] : java.util.Arrays.copyOf(v, v.length + 1);
                    nv[nv.length - 1] = i;
                    celdas[q] = nv;
                }
        }
        // las torres
        int[] TT = DatosMuro.TORRES;
        torres = new Torre[TT.length / 3];
        for (int k = 0; k < torres.length; k++) {
            boolean redonda = TT[3 * k + 1] == 0, grande = TT[3 * k + 2] == 1;
            torres[k] = torre(TT[3 * k], 3, redonda, grande, redonda && Terreno.azar(k, 3, 7, 0x51) < 0.7,
                    redonda ? (grande ? 11 : 8) : (grande ? 10 : 7), 0);
        }
        // las puertas y sus dos torres
        puertas = new Puerta[DatosMuro.PUERTAS.length];
        for (int k = 0; k < puertas.length; k++) {
            Puerta g = new Puerta();
            g.s = DatosMuro.PUERTAS[k];
            int i = tramo(g.s);
            double tt = g.s - s0[i];
            g.ux = ux[i];
            g.uz = uz[i];
            g.nx = nx[i];
            g.nz = nz[i];
            g.cx = ax[i] + ux[i] * tt;
            g.cz = az[i] + uz[i] * tt;
            g.lados[0] = torre(g.s, 6, true, true, true, 9, -19);
            g.lados[1] = torre(g.s, 6, true, true, true, 9, 19);
            puertas[k] = g;
        }
        rotos = new double[DatosMuro.ROTOS.length];
        for (int k = 0; k < rotos.length; k++) rotos[k] = DatosMuro.ROTOS[k];
    }

    /** Una torre en s (desplazada {@code da} a lo largo), con el centro {@code oc} por fuera de la linea. */
    private Torre torre(double s, double oc, boolean redonda, boolean grande, boolean conica, int radio, double da) {
        Torre w = new Torre();
        w.s = s;
        w.oc = oc;
        w.redonda = redonda;
        w.grande = grande;
        w.conica = conica;
        w.radio = radio;
        w.alto = grande ? 20 : 14;
        int i = tramo(s);
        w.ux = ux[i];
        w.uz = uz[i];
        w.nx = nx[i];
        w.nz = nz[i];
        double t = s - s0[i] + da;
        w.cx = ax[i] + ux[i] * t + nx[i] * oc;
        w.cz = az[i] + uz[i] * t + nz[i] * oc;
        // la escala: contra el anillo, por el lado de dentro (hacia la ciudad), en linea recta desde el centro
        int d = dir(-w.nx, -w.nz);
        int ddx = d == ESTE ? 1 : d == OESTE ? -1 : 0, ddz = d == SUR ? 1 : d == NORTE ? -1 : 0;
        int icx = (int) Math.floor(w.cx), icz = (int) Math.floor(w.cz);
        double R0 = radio + 0.5;
        int k = 0;
        while (k < 30) {
            double[] ab = ab(w, icx + ddx * (k + 1), icz + ddz * (k + 1));
            if (r(w, ab[0], ab[1]) > R0 - 1.6) break;
            k++;
        }
        w.lx = icx + ddx * k;
        w.lz = icz + ddz * k;
        w.ldir = opuesto(d);
        return w;
    }

    private static double[] ab(Torre w, int x, int z) {
        double dx = x + 0.5 - w.cx, dz = z + 0.5 - w.cz;
        return new double[]{dx * w.ux + dz * w.uz, dx * w.nx + dz * w.nz};
    }

    private static double r(Torre w, double a, double b) {
        return w.redonda ? Math.hypot(a, b) : Math.max(Math.abs(a), Math.abs(b));
    }

    private double distSeg(int i, double x, double z) {
        double t = Math.max(0, Math.min(ln[i], (x - ax[i]) * ux[i] + (z - az[i]) * uz[i]));
        return Math.hypot(x - (ax[i] + ux[i] * t), z - (az[i] + uz[i] * t));
    }

    private int tramo(double s) {
        for (int i = 0; i < n; i++) if (s <= s0[i] + ln[i]) return i;
        return n - 1;
    }

    private int[] celda(double x, double z) {
        if (x < minX || x > maxX || z < minZ || z > maxZ) return null;
        int a = Math.floorDiv((int) Math.floor(x), CELDA) - a0, b = Math.floorDiv((int) Math.floor(z), CELDA) - b0;
        if (a < 0 || b < 0 || a >= na || b >= nb) return null;
        return celdas[a + b * na];
    }

    /** Si la muralla puede tocar el chunk. */
    public boolean toca(int cx, int cz) {
        int x0 = cx * 16, z0 = cz * 16;
        if (x0 + 15 < minX || x0 > maxX || z0 + 15 < minZ || z0 > maxZ) return false;
        for (int dx = 0; dx <= 16; dx += 15)
            for (int dz = 0; dz <= 16; dz += 15)
                if (celda(x0 + dx, z0 + dz) != null) return true;
        return false;
    }

    /** Lo lejos de la linea de la muralla (exacto hasta R + 4; mas alla, un numero grande o la distancia). */
    public double distancia(double x, double z) {
        int[] v = celda(x, z);
        if (v == null) return 1e9;
        double best = 1e9;
        for (int i : v) best = Math.min(best, distSeg(i, x, z));
        return best;
    }

    /** Si (x, z) esta a menos de d de la linea de la muralla (d hasta R + 4). */
    public boolean cerca(double x, double z, double d) {
        return distancia(x, z) < d;
    }

    /**
     * s y o del tramo mas cercano a (x, z) —{s, o, tramo}— o null si queda a mas de R + 2. En las puntas de fuera de la
     * primera y la ultima, o es 1e9 (alli acaba). Pasado el final de un tramo (en las esquinas), o es la distancia con signo.
     */
    private double[] lugar(double x, double z) {
        int[] v = celda(x, z);
        if (v == null) return null;
        double best = 1e9, bs = 0, bo = 0;
        int bi = -1;
        for (int i : v) {
            double t = (x - ax[i]) * ux[i] + (z - az[i]) * uz[i];
            double tc = Math.max(0, Math.min(ln[i], t));
            double qx = ax[i] + ux[i] * tc, qz = az[i] + uz[i] * tc;
            double d = Math.hypot(x - qx, z - qz);
            if (d < best) {
                best = d;
                bs = s0[i] + tc;
                double o = (x - qx) * nx[i] + (z - qz) * nz[i];
                if ((t < 0 && i == 0) || (t > ln[i] && i == n - 1)) bo = 1e9;
                else if (t < 0 || t > ln[i]) bo = Math.copySign(d, o);
                else bo = o;
                bi = i;
            }
        }
        if (bi < 0 || best > R + 2) return null;
        return new double[]{bs, bo, bi};
    }

    private Terreno terreno() {
        if (T == null) T = Terreno.get();
        return T;
    }

    /** El adarve (el bloque de losas) en s: lo mas alto del terreno de alrededor mas 25 a 35, en escalones de 1 o 2. */
    public int ya(double s) {
        int[] y = ya;
        if (y == null) {
            synchronized (this) {
                y = ya;
                if (y == null) ya = y = calcularYa();
            }
        }
        int i = (int) Math.floor(Math.max(0, Math.min(y.length - 1, s)));
        return y[i];
    }

    private int[] calcularYa() {
        Terreno t = terreno();
        int m = (int) Math.ceil(total) + 1;
        int[] g = new int[m];
        for (int i = 0; i < m; i += 2) {
            int k = tramo(i);
            double tt = i - s0[k];
            int mx = Terreno.MAR - 1;
            for (double o = -4; o <= 4; o += 4) {
                double x = ax[k] + ux[k] * tt + nx[k] * o, z = az[k] + uz[k] * tt + nz[k] * o;
                mx = Math.max(mx, (int) Math.floor(t.altura(x + 0.5, z + 0.5)));
            }
            g[i] = mx;
            if (i + 1 < m) g[i + 1] = mx;
        }
        Ruido rr = new Ruido(0x4D55524FL + 5);
        int[] y = new int[m];
        for (int i = 0; i < m; i++) {
            int mx = Terreno.MIN_Y;
            for (int d = -8; d <= 8; d++) mx = Math.max(mx, g[Math.max(0, Math.min(m - 1, i + d))]);
            double h = 30 + 6 * rr.fbm(i, 0, 420, 2);
            y[i] = mx + (int) Math.round(Math.max(25, Math.min(35, h)));
        }
        // llano por encima de cada torre y de cada puerta (con sus torres): su suelo y el del adarve que llega, a la misma
        // altura; y por encima de los rios (pasa recto)
        for (Torre w : torres) aplanar(y, w.s - w.radio - 4, w.s + w.radio + 4);
        for (Puerta pu : puertas) aplanar(y, pu.s - 33, pu.s + 33);
        for (double r : DatosMuro.RIOS) aplanar(y, r - 35, r + 35);
        // y que no cambie mas de 2 por bloque (en el monte, la muralla sube y baja en escalones de 1 y de 2: con 1 como mucho,
        // al pie de las cuestas mas empinadas quedaba a mas de 100 del suelo)
        for (int i = 1; i < m; i++) y[i] = Math.max(y[i], y[i - 1] - 2);
        for (int i = m - 2; i >= 0; i--) y[i] = Math.max(y[i], y[i + 1] - 2);
        subidas = calcularSubidas(t, y);
        return y;
    }

    private static void aplanar(int[] y, double a, double b) {
        int i0 = Math.max(0, (int) Math.floor(a)), i1 = Math.min(y.length - 1, (int) Math.ceil(b));
        int mx = Integer.MIN_VALUE;
        for (int i = i0; i <= i1; i++) mx = Math.max(mx, y[i]);
        for (int i = i0; i <= i1; i++) y[i] = mx;
    }

    /**
     * Las subidas al adarve: una escalera de 2 de ancho pegada a la cara de dentro, que sube 1 por bloque a lo largo de la
     * muralla hasta un rellano de 3 junto al hueco del pretil; una de cada tres torres, entre ella y la siguiente (lejos de
     * las puertas, de los tramos rotos y de los rios). {s del pie, s del rellano, y del pie}.
     */
    private double[] calcularSubidas(Terreno t, int[] y) {
        java.util.List<double[]> v = new java.util.ArrayList<>();
        for (int k = 1; k + 1 < torres.length; k += 3) {
            Torre w0 = torres[k], w1 = torres[k + 1];
            double fin = (w0.s + w1.s) / 2 + 20;
            if (fin + 6 > w1.s - w1.radio - 4) continue;
            int Yf = y[Math.min(y.length - 1, (int) Math.floor(fin))];
            double[] q = punto((w0.s + w1.s) / 2);
            int g = (int) Math.floor(t.altura(q[0] - q[2] * 6, q[1] - q[3] * 6));
            double ini = fin - (Yf - g);
            if (ini < w0.s + w0.radio + 4) continue;
            boolean mal = false;
            for (Puerta p : puertas) if (Math.abs(p.s - fin) < 80 || Math.abs(p.s - ini) < 80) mal = true;
            for (int i = 0; i + 1 < rotos.length; i += 2) if (fin > rotos[i] - 40 && ini < rotos[i + 1] + 40) mal = true;
            for (double r : DatosMuro.RIOS) if (fin > r - 40 && ini < r + 40) mal = true;
            if (!mal) v.add(new double[]{ini, fin, g});
        }
        double[] out = new double[v.size() * 3];
        for (int i = 0; i < v.size(); i++) System.arraycopy(v.get(i), 0, out, 3 * i, 3);
        return out;
    }

    /** El suelo del paso de una puerta: la media del terreno de sus dos rampas, por fuera y por dentro. */
    private int gY(Puerta g) {
        int v = g.gY;
        if (v == Integer.MIN_VALUE) {
            Terreno t = terreno();
            double a = t.altura(g.cx + g.nx * 17, g.cz + g.nz * 17), b = t.altura(g.cx - g.nx * 16, g.cz - g.nz * 16);
            v = Math.max(Terreno.MAR, (int) Math.floor((a + b) / 2));
            g.gY = v;
        }
        return v;
    }

    static int dir(double vx, double vz) {
        if (Math.abs(vx) >= Math.abs(vz)) return vx > 0 ? ESTE : OESTE;
        return vz > 0 ? SUR : NORTE;
    }

    static int opuesto(int d) {
        return (d + 2) & 3;
    }

    /** La piedra de un bloque: a manchas de tonos (la de Carcava, la sucia, el sillar gris y el oscuro, algo del claro) y musgo abajo. */
    private int piedra(int x, int y, int z, int suelo) {
        int alto = y - suelo;
        if (alto <= 4 && Terreno.azar(x * 3 + y, y * 7 - z, z * 5 + x, 0x52) < 0.5 - alto * 0.1) return MUSGOSA;
        // (a manchas grandes, y dentro de cada una casi todo de su piedra: con los tonos al azar bloque a bloque, de lejos se
        // veia moteada)
        double zona = tono.fbm(x + y * 0.7, z - y * 0.5, 22, 2);
        double v = Terreno.azar(x, y, z, 0x53);
        if (zona > 0.3) return v < 0.7 ? GRIS : v < 0.94 ? PIEDRA : OSCURA;
        if (zona < -0.32) return v < 0.72 ? SUCIA : v < 0.95 ? PIEDRA : CLARA;
        return v < 0.86 ? PIEDRA : v < 0.95 ? SUCIA : GRIS;
    }

    /** La subida al adarve que pasa por s ({s del pie, s del rellano, y del pie}; hasta 3 pasado el rellano) o null. */
    private double[] subida(double s) {
        ya(0);
        double[] v = subidas;
        for (int i = 0; i + 2 < v.length; i += 3)
            if (s >= v[i] && s < v[i + 1] + 3) return new double[]{v[i], v[i + 1], v[i + 2]};
        return null;
    }

    /** Cuanto esta rota la muralla en s (0 entera, 1 rota del todo: los tramos rotos, con 10 de transicion a cada lado). */
    private double roto(double s) {
        for (int i = 0; i + 1 < rotos.length; i += 2) {
            double a = rotos[i], b = rotos[i + 1];
            if (s > a - 10 && s < b + 10) {
                double f = s < a ? (s - (a - 10)) / 10 : s > b ? ((b + 10) - s) / 10 : 1;
                return f * f * (3 - 2 * f);
            }
        }
        return 0;
    }

    /** Si (x, z) es del cuerpo del lienzo (para lo que se agarra a el: la hiedra, la cornisa, los estandartes). */
    private boolean cuerpo(int x, int z) {
        double[] l = lugar(x + 0.5, z + 0.5);
        return l != null && l[1] > -5 && l[1] <= 3 && roto(l[0]) == 0;
    }

    /** La cara de al lado que es del cuerpo del lienzo (prefiere {@code d}); -1 si ninguna. */
    private int apoyo(int x, int z, int d) {
        for (int e : new int[]{d, (d + 1) & 3, (d + 3) & 3}) {
            int qx = x + (e == ESTE ? 1 : e == OESTE ? -1 : 0), qz = z + (e == SUR ? 1 : e == NORTE ? -1 : 0);
            if (cuerpo(qx, qz)) return e;
        }
        return -1;
    }

    // ------------------------------------------------------------------ la columna

    /** Lo de la muralla en la columna (x, z) del terreno {@code c}; lo pone con {@code p}. */
    public void columna(int x, int z, Terreno.Columna c, Poner p) {
        double[] l = lugar(x + 0.5, z + 0.5);
        if (l == null) return;
        double s = l[0], o = l[1];
        int k = (int) l[2];
        int suelo = c.yTop;
        boolean rio = c.cauce && c.agua > suelo + 1;
        // en el mar (las puntas, donde la tierra acaba), nada
        if (!rio && suelo < Terreno.MAR - 1) return;
        for (Puerta g : puertas)
            if (Math.abs(s - g.s) <= 34 && puerta(g, x, z, suelo, p)) return;
        for (Torre w : torres)
            if (Math.abs(s - w.s) <= w.radio + 8 && torre(w, x, z, suelo, p)) return;
        if (o == 1e9) return;
        lienzo(x, z, s, o, k, c, rio, p);
    }

    private void lienzo(int x, int z, double s, double o, int k, Terreno.Columna c, boolean rio, Poner p) {
        int suelo = c.yTop;
        int fuera = dir(nx[k], nz[k]), dentro = opuesto(fuera), along = dir(ux[k], uz[k]);
        int Y = ya(s);
        int si = (int) Math.floor(s);
        double rot = roto(s);
        // el rio: el agua sigue por debajo del arco (el cuerpo empieza por encima; en medio, mas alto)
        int base = suelo;
        if (rio) {
            double q = c.rioAncho > 0 ? Math.max(0, 1 - Math.pow(c.rioD / (c.rioAncho / 2 + 1.5), 2)) : 1;
            base = c.agua + 3 + (int) Math.round(4 * Math.sqrt(q));
        }
        // lo que queda de la muralla en los tramos rotos (casi hasta el suelo en medio; arriba, a trozos)
        int tope = Y;
        if (rot > 0) {
            int resto = suelo + 2 + (int) (Terreno.azar(si, 3, (int) Math.floor(o * 2), 0x77) * 4);
            tope = (int) Math.round(Y - (Y - resto) * rot);
        }
        if (o <= -5 && o > -8.2 && rot == 0) {
            // la subida al adarve: los peldanos (2 de ancho), su pretil por fuera y el rellano de arriba
            double[] sb = subida(s);
            if (sb != null) {
                boolean pretil = o <= -7.2;
                int h;
                if (s < sb[1]) h = Math.min(ya(sb[1]), (int) sb[2] + 1 + (int) Math.floor(s - sb[0]));
                else h = Y;
                boolean llano = s >= sb[1] || h >= ya(sb[1]);
                for (int y = suelo + 1; y < h; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
                if (h > suelo) {
                    if (pretil) {
                        p.en(x, h, z, piedra(x, h, z, suelo), -1);
                        p.en(x, h + 1, z, LOSA_LABRADA, -1);
                    } else p.en(x, h, z, llano ? LOSAS : ESC_LABRADA, along);
                }
                return;
            }
        }
        if (o > -5 && o <= 3) {
            for (int y = base + 1; y < Math.min(tope, Y); y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
            if (rio) {
                // el arco de piedra labrada y la reja por fuera (en el agua, anegada)
                p.en(x, base, z, LABRADA, -1);
                if (o > 2) {
                    for (int y = suelo + 1; y < c.agua; y++) p.en(x, y, z, BARROTES_AGUA, -1);
                    for (int y = c.agua; y < base; y++) p.en(x, y, z, BARROTES, -1);
                }
            }
            if (tope < Y) {
                if (Terreno.azar(x, tope, z, 0x78) < 0.6) p.en(x, tope, z, piedra(x, tope, z, suelo), -1);
                escombros(x, z, s, o, suelo, p);
                return;
            }
            p.en(x, Y, z, LOSAS, -1);
            if (o <= -4) {
                // el pretil de dentro (con su hueco junto al rellano de cada subida)
                double[] sb = subida(s);
                if (sb == null || s < sb[1] - 0.5) {
                    p.en(x, Y + 1, z, piedra(x, Y + 1, z, suelo), -1);
                    p.en(x, Y + 2, z, LOSA_LABRADA, -1);
                }
            } else if (o > 2) {
                // las almenas: merlones de 2 y huecos de 1
                p.en(x, Y + 1, z, piedra(x, Y + 1, z, suelo), -1);
                if (Math.floorMod(si, 3) != 2) {
                    p.en(x, Y + 2, z, piedra(x, Y + 2, z, suelo), -1);
                    p.en(x, Y + 3, z, LOSA_LABRADA, -1);
                }
            } else {
                // el paso del adarve: la escalera donde sube y, de trecho en trecho, un brasero junto al pretil
                if (ya(s + 1) > Y) p.en(x, Y + 1, z, ESC_LABRADA, along);
                else if (ya(s - 1) > Y) p.en(x, Y + 1, z, ESC_LABRADA, opuesto(along));
                else if (o <= -3 && Math.floorMod(si, 41) == 20) p.en(x, Y + 1, z, BRASERO, -1);
            }
            return;
        }
        if (o > 3 && o <= 4.2 && tope >= Y) {
            // la cara de fuera: la cornisa bajo las almenas, los estandartes de la ciudad y la hiedra que cuelga
            int ap = apoyo(x, z, dentro);
            if (ap >= 0) {
                p.en(x, Y - 1, z, CORNISA, opuesto(ap));
                if (Math.floorMod(si, 60) == 37) p.en(x, Y - 4, z, ESTANDARTE, opuesto(ap));
                else if (Terreno.azar(si, 9, 1, 0x79) < 0.12) {
                    int largo = 4 + (int) (Terreno.azar(si, 9, 2, 0x79) * 12);
                    for (int y = Y - 2; y > Math.max(suelo + 7, Y - 2 - largo); y--) p.en(x, y, z, HIEDRA, ap);
                }
            }
        }
        if (o > 3 && o <= 7 && !rio) {
            // los contrafuertes (cada 15, de 3 de ancho; salen 4 y acaban en talud) y el talud de tres escalones
            boolean cf = Math.floorMod(si, 15) < 3 && rot == 0;
            if (cf) {
                int t = Y - 6 - (int) Math.floor((o - 3) * 2.5);
                for (int y = suelo + 1; y < t; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
                p.en(x, t, z, ESC_PIEDRA, dentro);
            } else {
                int h = o <= 4 ? 6 : (o <= 5 ? 4 : (o <= 6 ? 2 : 0));
                for (int y = suelo + 1; y < suelo + h; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
                if (h > 0) p.en(x, suelo + h, z, ESC_PIEDRA, dentro);
            }
        }
        escombros(x, z, s, o, suelo, p);
    }

    /** Los escombros de los tramos rotos, a los dos lados: lomas de piedra con losas encima (se sube por ellas). */
    private void escombros(int x, int z, double s, double o, int suelo, Poner p) {
        double rot = roto(s);
        if (rot <= 0) return;
        double d = o > 3 ? o - 3 : (o <= -5 ? -5 - o : 0);
        if (d > 12) return;
        double nn = Terreno.azar((int) Math.floor(s), 7, (int) Math.floor(o), 0x31);
        double h = rot * (7.0 - d * 0.62) + 1.6 * (nn - 0.5);
        if (h < 0.5) return;
        int k = (int) Math.floor(h);
        for (int y = suelo + 1; y <= suelo + k; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
        if (h - k > 0.45) p.en(x, suelo + k + 1, z, LOSA_LABRADA, -1);
    }

    // ------------------------------------------------------------------ las torres

    private boolean torre(Torre w, int x, int z, int suelo, Poner p) {
        double[] q = ab(w, x, z);
        double a = q[0], b = q[1];
        double r = r(w, a, b);
        double R0 = w.radio + 0.5;
        if (r > R0 + 1.6) return false;
        int Y = ya(w.s);
        int top = Y + w.alto;
        double dx = x + 0.5 - w.cx, dz = z + 0.5 - w.cz;
        int fuera = w.redonda ? dir(dx, dz)
                : Math.abs(a) > Math.abs(b) ? dir(w.ux * Math.signum(a), w.uz * Math.signum(a)) : dir(w.nx * Math.signum(b), w.nz * Math.signum(b));
        if (r > R0) {
            // el talud de alrededor (dos escalones) y, arriba, los matacanes; la columna sigue siendo de lo que haya (el
            // lienzo que llega a la torre, la puerta): false
            int h = r <= R0 + 0.8 ? 4 : 2;
            for (int y = suelo + 1; y < suelo + h; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
            p.en(x, suelo + h, z, ESC_PIEDRA, opuesto(fuera));
            if (r <= R0 + 0.8) p.en(x, top - 1, z, CORNISA, fuera);
            return false;
        }
        boolean anillo = r > R0 - 1.6;
        boolean escala = x == w.lx && z == w.lz;
        int finEscala = w.conica ? top - 1 : top;
        double ow = b + w.oc;
        boolean paso = anillo && ow > -4 && ow <= 2 && Math.abs(a) > 0.5 * R0;
        for (int y = suelo + 1; y <= top; y++) {
            int mat;
            if (y < Y) mat = piedra(x, y, z, suelo);
            else if (anillo) {
                int dy = y - Y;
                if (paso && dy >= 1 && dy <= 3) mat = AIRE;
                else if ((dy % 7 == 4 || dy % 7 == 5) && y < top - 1 && saetera(w, a, b, R0)) mat = BARROTES;
                else mat = y == top ? LABRADA : piedra(x, y, z, suelo);
            } else if (escala && y > Y && y <= finEscala) mat = ESCALA;
            else {
                int dy = y - Y;
                mat = dy == 0 ? LOSAS : dy % 7 == 0 ? MADERA : AIRE;
            }
            p.en(x, y, z, mat, mat == ESCALA ? w.ldir : -1);
        }
        if (w.conica) {
            // el tejado conico de pizarra azul (en anillos que suben hacia dentro)
            double rc = R0 + 0.6;
            int hc = (int) Math.floor((rc - r) * 2.2);
            for (int y = top + 1; y < top + 1 + hc; y++) p.en(x, y, z, PIZARRA, -1);
            p.en(x, top + 1 + hc, z, ESC_PIZARRA, opuesto(fuera));
            return true;
        }
        if (anillo) {
            // las almenas (y las garitas de las esquinas de las cuadradas)
            p.en(x, top + 1, z, piedra(x, top + 1, z, suelo), -1);
            boolean merlon;
            if (w.redonda) {
                int nm = Math.max(12, (int) Math.round(2 * Math.PI * R0 / 3)) * 3;
                int idx = (int) Math.floor((Math.atan2(b, a) + Math.PI) / (2 * Math.PI) * nm);
                merlon = idx % 3 != 2;
            } else merlon = Math.floorMod((int) Math.floor((Math.abs(a) > Math.abs(b) ? b : a) + 100), 3) != 2;
            if (!w.redonda && Math.abs(a) > R0 - 2.1 && Math.abs(b) > R0 - 2.1) {
                for (int y = top + 2; y <= top + 4; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
                p.en(x, top + 5, z, LOSA_LABRADA, -1);
            } else if (merlon) {
                p.en(x, top + 2, z, piedra(x, top + 2, z, suelo), -1);
                p.en(x, top + 3, z, LOSA_LABRADA, -1);
            }
        } else {
            if (!escala) p.en(x, top, z, LOSAS, -1);
            if (Math.abs(a) < 0.5 && Math.abs(b) < 0.5) p.en(x, top + 1, z, BRASERO, -1);
        }
        return true;
    }

    /** Las saeteras: cuatro, a 45 grados de la muralla en las redondas; dos por cara, en las de fuera y dentro de las cuadradas. */
    private static boolean saetera(Torre w, double a, double b, double R0) {
        if (w.redonda) {
            double th = Math.atan2(b, a) - Math.PI / 4;
            double d = Math.abs(th - Math.round(th / (Math.PI / 2)) * (Math.PI / 2));
            return d * R0 < 0.55;
        }
        return Math.abs(b) > R0 - 1.6 && Math.abs(Math.abs(a) - R0 * 0.45) < 0.55;
    }

    // ------------------------------------------------------------------ las puertas

    /** Lo de la puerta {@code g} en la columna (x, z): true si es suyo (el cuerpo, sus torres, las rampas). */
    private boolean puerta(Puerta g, int x, int z, int suelo, Poner p) {
        for (Torre w : g.lados) if (torre(w, x, z, suelo, p)) return true;
        double dx = x + 0.5 - g.cx, dz = z + 0.5 - g.cz;
        double a = dx * g.ux + dz * g.uz, b = dx * g.nx + dz * g.nz;
        double ad = Math.abs(a);
        if (ad > 15.5) return false;
        int fuera = dir(g.nx, g.nz);
        int Y = ya(g.s), gY = gY(g), top = Y + 9;
        if (b >= -11 && b <= 12) {
            // el paso: 11 de ancho y el arco apuntado de dos arcos de radio 9 (con el centro a 3,5 del otro lado), que arranca a
            // 9 y llega a 17; la rosca, de 2 por fuera de el
            boolean enPaso = ad <= 5.5;
            int alto = enPaso ? 9 + (int) Math.floor(Math.sqrt(Math.max(0, 81 - (ad + 3.5) * (ad + 3.5)))) : 0;
            double rosca = 9 + Math.sqrt(Math.max(0, 121 - (ad + 3.5) * (ad + 3.5)));
            boolean cara = b > 10 || b <= -9;
            boolean sala = ad <= 13 && b > -9 && b <= 10;
            for (int y = Math.min(suelo, gY - 1) + 1; y <= top + 3; y++) {
                int mat = -2;
                if (y < gY) mat = piedra(x, y, z, Math.min(suelo, gY));
                else if (y == gY) mat = enPaso ? ADOQUIN : piedra(x, y, z, gY);
                else if (enPaso && y <= gY + alto) {
                    mat = AIRE;
                    // el rastrillo levantado, cerca de la boca de fuera, y las hojas abiertas contra los lados
                    if (b > 7 && b <= 8 && y >= gY + alto - 2) mat = BARROTES;
                    else if (ad > 4.5 && b > 1.5 && b <= 7 && y <= gY + 9) mat = MADERA;
                } else if (y < Y) {
                    // la rosca del arco y las jambas, de piedra labrada, en las dos caras
                    mat = cara && ad <= 7.5 && y <= gY + rosca ? LABRADA : piedra(x, y, z, gY);
                } else if (y == Y) mat = sala ? LOSAS : piedra(x, y, z, gY);
                else if (y <= Y + 6) {
                    // la sala de encima del paso, con sus puertas al adarve y sus saeteras
                    boolean puertaSala = ad > 13 && b > -4 && b <= 2 && y <= Y + 3;
                    boolean ventana = cara && y >= Y + 2 && y <= Y + 4 && (Math.abs(ad - 3.5) < 0.5 || Math.abs(ad - 9.5) < 0.5);
                    mat = sala || puertaSala ? AIRE : ventana ? BARROTES : piedra(x, y, z, gY);
                } else if (y < top) mat = piedra(x, y, z, gY);
                else if (y == top) mat = LOSAS;
                else {
                    // las almenas de lo alto
                    boolean borde = ad > 14.5 || b > 11 || b <= -10;
                    if (borde) {
                        int idx = Math.floorMod((int) Math.floor((ad > 14.5 ? b : a) + 100), 3);
                        if (y == top + 1) mat = piedra(x, y, z, gY);
                        else if (idx != 2) mat = y == top + 2 ? piedra(x, y, z, gY) : LOSA_LABRADA;
                    }
                }
                if (mat != -2) p.en(x, y, z, mat, -1);
            }
            return true;
        }
        // por fuera, pegado a la cara: los matacanes bajo las almenas y los estandartes a los lados del arco
        if (b > 12 && b <= 13) {
            p.en(x, top - 1, z, CORNISA, fuera);
            if (Math.abs(ad - 9.5) < 0.5) p.en(x, Y + 5, z, ESTANDARTE, fuera);
        }
        // las rampas de adoquines hasta el suelo del paso, a los dos lados: a 1 por bloque como mucho (con su escalon), hasta
        // que llegan al suelo; tajadas en lo alto y sobre su relleno, con su pretil, en lo bajo. A la boca del paso, braseros.
        double db = b > 12 ? b - 12 : -11 - b;
        if (db > 0 && db <= 1 && ad > 6.5 && ad <= 7.5) {
            p.en(x, gY + 1, z, LABRADA, -1);
            p.en(x, gY + 2, z, BRASERO, -1);
            for (int y = gY + 3; y <= suelo; y++) p.en(x, y, z, AIRE, -1);
            return true;
        }
        if (db > 0 && db <= 26 && ad <= 7.5) {
            int k = (int) Math.ceil(db);
            int obj = rampa(gY, suelo, k);
            int haciaPuerta = b > 0 ? opuesto(fuera) : fuera;
            if (ad > 6.5) {
                // el pretil del relleno
                if (obj > suelo + 1) {
                    for (int y = suelo + 1; y <= obj; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
                    p.en(x, obj + 1, z, LOSA_LABRADA, -1);
                }
                return obj != suelo || b > 12 && b <= 13;
            }
            for (int y = suelo + 1; y < obj; y++) p.en(x, y, z, piedra(x, y, z, suelo), -1);
            for (int y = obj + 1; y <= suelo; y++) p.en(x, y, z, AIRE, -1);
            p.en(x, obj, z, ADOQUIN, -1);
            if (rampa(gY, suelo, k + 1) > obj) p.en(x, obj + 1, z, ESC_ADOQUIN, opuesto(haciaPuerta));
            else if (rampa(gY, suelo, k - 1) > obj) p.en(x, obj + 1, z, ESC_ADOQUIN, haciaPuerta);
            return true;
        }
        return b > 12 && b <= 13;
    }

    /** La rampa de una puerta a k de su cara: el suelo del paso, y hacia fuera, 1 por bloque hasta el suelo. */
    private static int rampa(int gY, int suelo, int k) {
        return gY + Math.max(-k, Math.min(k, suelo - gY));
    }

    // ------------------------------------------------------------------ la lejania

    /**
     * Lo de la muralla en una columna de la lejania de {@code w} bloques de lado (centro en x, z), por tramos con los
     * materiales del terreno: de cerca (w hasta 2), bloque a bloque; hasta 16, el cuerpo y las torres algo mas gordos (asi no
     * se pierden entre columnas); mas lejos, nada.
     */
    public void tramos(double x, double z, int w, Terreno.Columna c, Lejanos.Tramos t) {
        if (x < minX - w || x > maxX + w || z < minZ - w || z > maxZ + w) return;
        if (w <= 2) {
            int[] lo = {Integer.MAX_VALUE, Integer.MIN_VALUE}, pz = {Integer.MAX_VALUE, Integer.MIN_VALUE};
            columna((int) Math.floor(x), (int) Math.floor(z), c, (px, py, qz, mat, d) -> {
                if (mat == AIRE || mat == HIEDRA || mat == ESTANDARTE || mat == BRASERO || mat == BARROTES || mat == BARROTES_AGUA
                        || mat == ESCALA) return;
                int[] v = mat == PIZARRA || mat == ESC_PIZARRA ? pz : lo;
                v[0] = Math.min(v[0], py);
                v[1] = Math.max(v[1], py);
            });
            if (lo[1] >= lo[0]) t.poner(lo[0], lo[1], Terreno.ROCA_GRIS, true);
            if (pz[1] >= pz[0]) t.poner(pz[0], pz[1], Terreno.ROCA_PIZARRA, true);
            return;
        }
        if (w > 16) return;
        double[] l = lugar(x, z);
        if (l == null) return;
        double s = l[0], o = l[1], h = w * 0.5;
        int suelo = c.yTop;
        if (suelo < Terreno.MAR - 1) return;
        for (Puerta g : puertas) {
            if (Math.abs(s - g.s) > 34 + h) continue;
            double dx = x - g.cx, dz = z - g.cz;
            double a = dx * g.ux + dz * g.uz, b = dx * g.nx + dz * g.nz;
            if (Math.abs(a) <= 15.5 + h && b >= -11 - h && b <= 12 + h) {
                t.poner(suelo + 1, ya(g.s) + 11, Terreno.ROCA_GRIS, true);
                return;
            }
            for (Torre q : g.lados) if (torreLejos(q, x, z, h, suelo, t)) return;
        }
        for (Torre q : torres)
            if (Math.abs(s - q.s) <= q.radio + 4 + h && torreLejos(q, x, z, h, suelo, t)) return;
        if (o == 1e9 || o <= -5 - h || o > 3 + h) return;
        int Y = ya(s);
        double rot = roto(s);
        int tope = rot > 0 ? (int) Math.round(Y - (Y - suelo - 3) * rot) : Y + 2;
        if (tope > suelo) t.poner(suelo + 1, tope, Terreno.ROCA_GRIS, true);
    }

    private boolean torreLejos(Torre q, double x, double z, double h, int suelo, Lejanos.Tramos t) {
        double dx = x - q.cx, dz = z - q.cz;
        double a = dx * q.ux + dz * q.uz, b = dx * q.nx + dz * q.nz;
        double r = r(q, a, b), R0 = q.radio + 0.5;
        if (r > R0 + h) return false;
        int top = ya(q.s) + q.alto;
        t.poner(suelo + 1, top + (q.conica ? 0 : 2), Terreno.ROCA_GRIS, true);
        if (q.conica) {
            int hc = (int) Math.floor((R0 + 0.6 - Math.max(0, r - h)) * 2.2);
            if (hc > 0) t.poner(top + 1, top + 1 + hc, Terreno.ROCA_PIZARRA, true);
        }
        return true;
    }

    // ------------------------------------------------------------------ para las pruebas

    /** Lo largo de la muralla. */
    public double largo() {
        return total;
    }

    /** El punto de la linea en s: {x, z, nx, nz} (n, hacia fuera). */
    public double[] punto(double s) {
        int i = tramo(s);
        double t = s - s0[i];
        return new double[]{ax[i] + ux[i] * t, az[i] + uz[i] * t, nx[i], nz[i]};
    }

    /** Las puertas: s de cada una. */
    public double[] puertas() {
        double[] v = new double[puertas.length];
        for (int k = 0; k < v.length; k++) v[k] = puertas[k].s;
        return v;
    }

    /** El suelo del paso de la puerta k. */
    public int sueloPuerta(int k) {
        return gY(puertas[k]);
    }

    /** Las subidas al adarve: {s del pie, s del rellano, y del pie} de cada una, seguidas. */
    public double[] subidas() {
        ya(0);
        return subidas.clone();
    }

    /** Las torres: s de cada una. */
    public double[] torres() {
        double[] v = new double[torres.length];
        for (int k = 0; k < v.length; k++) v[k] = torres[k].s;
        return v;
    }

    /** El centro (x, z), el radio y lo alto (la y de lo alto del anillo) de la torre k. */
    public double[] torre(int k) {
        Torre w = torres[k];
        return new double[]{w.cx, w.cz, w.radio, ya(w.s) + w.alto};
    }
}
