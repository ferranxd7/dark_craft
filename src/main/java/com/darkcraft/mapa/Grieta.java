package com.darkcraft.mapa;

import java.util.SplittableRandom;

/**
 * La Grieta de Nevermar (parte 10g): una grieta de unos 100 bloques de ancho que cruza las Cumbres de Nevermar de oeste a
 * este (unos 2.800 de largo), con dos paredes de roca frente a frente que bajan hasta casi el fondo del mundo. El camino del
 * valle llega a su borde: alli ira el puente del castillo. "Que no se vea el fondo": al bajar, la grieta se estrecha y se
 * tuerce de un lado al otro (las paredes hacen vientre), asi que desde arriba se ven las paredes perderse en la oscuridad (la
 * luz del cielo no llega abajo); Luz Aurea le pone ademas una bruma honda ({@code include/velo/grieta.glsl}).
 *
 * <p>Las paredes, de capas de roca (gris, pizarra, oscura, cuarcita y, arriba, roca helada y vetas de hielo) que siguen de
 * una pared a la otra; las duras salen un poco y las blandas se meten (cornisas y repisas), con nieve encima de las repisas
 * de arriba y carambanos debajo de lo que sale. En las dos puntas la grieta se cierra.</p>
 *
 * <p>Para cada columna cerca del eje, {@link #columna} mira bloque a bloque (de arriba abajo) que es hueco y que esta junto a
 * una pared, y lo apunta en la columna ({@code Terreno.Columna.grieta}: tramos de hueco). Solo Java: se prueba fuera del juego
 * ({@code ProbarTerreno grieta}). Se puede usar desde varios hilos.</p>
 */
public final class Grieta {
    /** El suelo de lo mas hondo (el fondo del mundo esta en -64). */
    public static final int FONDO = -46;
    /** Lo que se puede saltar desde y sin mirar (la pared se mueve como mucho un bloque de lado por cada bloque que baja). */
    private static final double PENDIENTE = 1.15;

    /**
     * Lo de cada grieta: el eje (x, z, x, z...), la mitad del ancho de arriba, lo que se cierra en cada punta, lo que baja recta
     * antes de torcerse, lo que se tuerce (de un lado al otro) y lo largo de la onda, las capas de roca (0: las de Nevermar,
     * con hielo; 1: las del Paramo, rojas) y la semilla de sus ruidos.
     */
    public record Def(int[] eje, double mitad, double punta, double recta, double amp, double onda, int capas, long semilla) {}

    /** La Grieta de Nevermar (parte 10g): donde ira el puente del castillo. */
    public static final Def NEVERMAR = new Def(DatosContinente.GRIETA, 50, 430, 150, 33, 140, 0, 9400);
    /** La Herida del Paramo Carmesi (parte 10j): "precipicios como el de la nieve, de decoracion"; mas estrecha y menos honda. */
    public static final Def HERIDA = new Def(DatosContinente.GRIETA_PARAMO, 34, 320, 70, 20, 95, 1, 9600);

    public final Def def;
    /** Su numero en {@link #todas} (0 Nevermar, 1 la Herida). */
    public final int indice;
    /** La mitad del ancho de arriba y lo mas lejos del eje que puede llegar (con el vientre de las paredes y las capas). */
    private final double mitadArriba, alcance;

    // el eje, suave, cada PASO bloques: el punto, la tangente, lo que lleva recorrido y lo de cada sitio (ver Sitio)
    static final double PASO = 4;
    private final double[] ex, ez, tx, tz, es;
    private final double[] mitad, asim, amp, onda, fase, cierre, ref, fondo;
    private final double largo;
    private final double minX, maxX, minZ, maxZ;
    // los tramos del eje por casilla de 64 (con el alcance)
    private static final int CASILLA = 64;
    private final int c0x, c0z, cnx, cnz;
    private final int[][] casillas;
    private final Ruido rAncho, rForma, rPared, rCapa, rHielo;

    // las capas de roca de las paredes (de abajo arriba, por la altura "v": la y con la ondulacion de las capas)
    private static final int V0 = -400, V1 = 2500;
    private final short[] capaDe = new short[V1 - V0];       // la capa de cada v
    private int[] capaMat;
    private double[] capaSale;

    private static volatile Grieta[] todas;

    /** Las grietas del mapa: Nevermar y la Herida. */
    public static Grieta[] todas() {
        Grieta[] g = todas;
        if (g == null) {
            synchronized (Grieta.class) {
                g = todas;
                if (g == null) todas = g = new Grieta[]{new Grieta(Mapa.get(), NEVERMAR, 0), new Grieta(Mapa.get(), HERIDA, 1)};
            }
        }
        return g;
    }

    /** La Grieta de Nevermar. */
    public static Grieta get() {
        return todas()[0];
    }

    /** Lo de un sitio de la columna: a lo largo del eje (desde el oeste), de lado (+ al sur) y lo del eje en ese punto. */
    public static final class Sitio {
        public double s, d;
        double mitad, asim, amp, onda, fase, cierre, ref, fondo;
        int capa = Integer.MIN_VALUE;     // la ultima capa mirada (para no volver a sacar su ruido)
        double sale;
    }

    Grieta(Mapa m, Def def, int indice) {
        this.def = def;
        this.indice = indice;
        mitadArriba = def.mitad();
        alcance = def.mitad() * 1.12 + 2 * def.amp() + 22;
        long se = def.semilla();
        rAncho = new Ruido(se + 1);
        rForma = new Ruido(se + 2);
        rPared = new Ruido(se + 3);
        rCapa = new Ruido(se + 4);
        rHielo = new Ruido(se + 5);
        int[] c = def.eje();
        int n = c.length / 2;
        // Catmull-Rom (como suavizar() de continente.py), muy fino, y luego repartido cada PASO bloques
        java.util.List<double[]> fino = new java.util.ArrayList<>();
        for (int i = 0; i < n - 1; i++) {
            double[] p0 = pt(c, Math.max(0, i - 1)), p1 = pt(c, i), p2 = pt(c, i + 1), p3 = pt(c, Math.min(n - 1, i + 2));
            for (int j = 0; j < 200; j++) {
                double t = j / 200.0, t2 = t * t, t3 = t2 * t;
                double x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                        + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3);
                double z = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                        + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3);
                fino.add(new double[]{x, z});
            }
        }
        fino.add(pt(c, n - 1));
        double total = 0;
        double[] acum = new double[fino.size()];
        for (int i = 1; i < fino.size(); i++) {
            total += Math.hypot(fino.get(i)[0] - fino.get(i - 1)[0], fino.get(i)[1] - fino.get(i - 1)[1]);
            acum[i] = total;
        }
        largo = total;
        int k = (int) Math.ceil(total / PASO) + 1;
        ex = new double[k];
        ez = new double[k];
        es = new double[k];
        int j = 0;
        for (int i = 0; i < k; i++) {
            double s = Math.min(total, i * PASO);
            while (j + 1 < fino.size() - 1 && acum[j + 1] < s) j++;
            double f = acum[j + 1] > acum[j] ? (s - acum[j]) / (acum[j + 1] - acum[j]) : 0;
            ex[i] = fino.get(j)[0] + (fino.get(j + 1)[0] - fino.get(j)[0]) * f;
            ez[i] = fino.get(j)[1] + (fino.get(j + 1)[1] - fino.get(j)[1]) * f;
            es[i] = s;
        }
        tx = new double[k];
        tz = new double[k];
        for (int i = 0; i < k; i++) {
            int a = Math.max(0, i - 2), b = Math.min(k - 1, i + 2);
            double vx = ex[b] - ex[a], vz = ez[b] - ez[a], l = Math.max(1e-9, Math.hypot(vx, vz));
            tx[i] = vx / l;
            tz[i] = vz / l;
        }
        // lo de cada sitio del eje
        mitad = new double[k];
        asim = new double[k];
        amp = new double[k];
        onda = new double[k];
        fase = new double[k];
        cierre = new double[k];
        ref = new double[k];
        fondo = new double[k];
        double[] bajo = new double[k];
        for (int i = 0; i < k; i++) {
            double s = es[i];
            double ci = Terreno.suave(0, def.punta(), s) * Terreno.suave(largo, largo - def.punta(), s);
            cierre[i] = ci;
            double k0 = def.mitad() / 50;
            mitad[i] = (def.mitad() + k0 * (5.5 * rAncho.fbm(s, 0.5, 190, 2) + 2.2 * rAncho.en(s / 23.0, 7.7))) * Math.pow(ci, 0.65);
            asim[i] = 0.10 * rAncho.en(s / 310.0, 3.3);
            amp[i] = (def.amp() + 6 * (def.amp() / 33) * rForma.en(s / 640.0, 0.5)) * ci;
            onda[i] = def.onda() + 30 * (def.onda() / 140) * rForma.en(s / 900.0, 3.1);
            fase[i] = 2.6 * rForma.en(s / 1150.0, 5.7);
            // el borde mas bajo de los dos (el diseno a algo mas de la mitad del ancho del eje, a cada lado)
            double nx = -tz[i], nz = tx[i], fuera = def.mitad() + 12;
            bajo[i] = Math.min(m.altura(ex[i] + nx * fuera, ez[i] + nz * fuera), m.altura(ex[i] - nx * fuera, ez[i] - nz * fuera));
        }
        // la referencia: el borde mas bajo, suavizado (unos 120 bloques a cada lado)
        int r = (int) Math.round(120 / PASO);
        for (int i = 0; i < k; i++) {
            double sum = 0, w = 0;
            for (int q = Math.max(0, i - r); q <= Math.min(k - 1, i + r); q++) {
                double p = 1 - Math.abs(q - i) / (double) (r + 1);
                sum += bajo[q] * p;
                w += p;
            }
            ref[i] = sum / w;
            // el suelo: lo mas hondo en medio y, hacia las puntas, cada vez menos hondo (se cierra)
            fondo[i] = ref[i] - (ref[i] - FONDO) * Math.pow(cierre[i], 0.55);
        }
        double a = Double.MAX_VALUE, b = -Double.MAX_VALUE, e = Double.MAX_VALUE, f = -Double.MAX_VALUE;
        for (int i = 0; i < k; i++) {
            a = Math.min(a, ex[i]);
            b = Math.max(b, ex[i]);
            e = Math.min(e, ez[i]);
            f = Math.max(f, ez[i]);
        }
        minX = a - alcance;
        maxX = b + alcance;
        minZ = e - alcance;
        maxZ = f + alcance;
        c0x = (int) Math.floor(minX / CASILLA);
        c0z = (int) Math.floor(minZ / CASILLA);
        cnx = (int) Math.floor(maxX / CASILLA) - c0x + 1;
        cnz = (int) Math.floor(maxZ / CASILLA) - c0z + 1;
        java.util.List<java.util.List<Integer>> l = new java.util.ArrayList<>();
        for (int i = 0; i < cnx * cnz; i++) l.add(new java.util.ArrayList<>());
        for (int i = 0; i + 1 < k; i++) {
            int x0 = (int) Math.floor((Math.min(ex[i], ex[i + 1]) - alcance) / CASILLA) - c0x;
            int x1 = (int) Math.floor((Math.max(ex[i], ex[i + 1]) + alcance) / CASILLA) - c0x;
            int z0 = (int) Math.floor((Math.min(ez[i], ez[i + 1]) - alcance) / CASILLA) - c0z;
            int z1 = (int) Math.floor((Math.max(ez[i], ez[i + 1]) + alcance) / CASILLA) - c0z;
            for (int zz = Math.max(0, z0); zz <= Math.min(cnz - 1, z1); zz++)
                for (int xx = Math.max(0, x0); xx <= Math.min(cnx - 1, x1); xx++) l.get(zz * cnx + xx).add(i);
        }
        casillas = new int[cnx * cnz][];
        for (int i = 0; i < casillas.length; i++)
            casillas[i] = l.get(i).isEmpty() ? null : l.get(i).stream().mapToInt(Integer::intValue).toArray();
        capas(def.capas(), def.semilla());
    }

    private static double[] pt(int[] c, int i) {
        return new double[]{c[2 * i], c[2 * i + 1]};
    }

    public double largo() {
        return largo;
    }

    /** El punto del eje a s bloques del oeste (x, z) y su altura de referencia (el borde mas bajo). */
    public double[] eje(double s) {
        int i = (int) Math.max(0, Math.min(ex.length - 1, Math.round(s / PASO)));
        return new double[]{ex[i], ez[i], ref[i]};
    }

    // ------------------------------------------------------------------ las capas de roca

    private void capas(int tipo, long semilla) {
        SplittableRandom r = new SplittableRandom(tipo == 0 ? 0x6E1E7A : 0x6E1E7A + semilla);
        java.util.List<Integer> mats = new java.util.ArrayList<>();
        java.util.List<Double> sale = new java.util.ArrayList<>();
        int v = V0;
        while (v < V1) {
            double u = r.nextDouble();
            int m, alto;
            double s;
            if (tipo == 1) {
                // la Herida del Paramo: roca carmesi, estratos rojos y ocres (blandos: se meten), arenisca (dura: sale) y, abajo,
                // mas roca oscura
                double abajo = Terreno.suave(90, -20, v);
                if (u < 0.30) {
                    m = r.nextDouble() < abajo * 0.6 ? Terreno.ROCA_OSCURA : Terreno.ROCA_CARMESI;
                    alto = 5 + r.nextInt(10);
                    s = 1.2;
                } else if (u < 0.48) {
                    m = Terreno.ESTRATO_ROJO;
                    alto = 2 + r.nextInt(6);
                    s = -1.9;
                } else if (u < 0.62) {
                    m = Terreno.ROCA_OSCURA;
                    alto = 3 + r.nextInt(8);
                    s = 0.3;
                } else if (u < 0.72) {
                    m = Terreno.ROCA_ARENISCA;
                    alto = 2 + r.nextInt(4);
                    s = 2.3;
                } else if (u < 0.86) {
                    m = Terreno.ESTRATO_OCRE;
                    alto = 2 + r.nextInt(5);
                    s = -1.3;
                } else {
                    m = Terreno.ROCA_CARMESI;
                    alto = 4 + r.nextInt(9);
                    s = 0.8;
                }
            } else {
                // de abajo arriba: abajo, mas roca oscura; arriba, roca helada y alguna veta de hielo
                double arriba = Terreno.suave(500, 1100, v);
                if (u < 0.34) {
                    m = Terreno.ROCA_GRIS;
                    alto = 5 + r.nextInt(10);
                    s = 1.2;
                } else if (u < 0.54) {
                    m = Terreno.ROCA_PIZARRA;
                    alto = 2 + r.nextInt(6);
                    s = -2.2;
                } else if (u < 0.70) {
                    m = v < 300 || r.nextDouble() > arriba ? Terreno.ROCA_OSCURA : Terreno.ROCA_HELADA;
                    alto = 3 + r.nextInt(8);
                    s = 0.2;
                } else if (u < 0.80) {
                    m = Terreno.ROCA_BLANCA;
                    alto = 2 + r.nextInt(3);
                    s = 2.6;
                } else if (u < 0.96 || v < 700) {
                    m = r.nextDouble() < arriba ? Terreno.ROCA_HELADA : Terreno.ROCA_GRIS;
                    alto = 4 + r.nextInt(9);
                    s = 0.8;
                } else {
                    m = Terreno.HIELO_GLACIAR;
                    alto = 1 + r.nextInt(3);
                    s = -1.4;
                }
            }
            int k = mats.size();
            for (int q = 0; q < alto && v < V1; q++, v++) capaDe[v - V0] = (short) k;
            mats.add(m);
            sale.add(s);
        }
        capaSale = sale.stream().mapToDouble(Double::doubleValue).toArray();
        capaMat = mats.stream().mapToInt(Integer::intValue).toArray();
    }

    /** La capa de roca en (s, y): las capas ondulan un poco a lo largo de la grieta. */
    private int capa(double s, int y) {
        int v = (int) Math.floor(y + 4 * Math.sin(s / 230.0) + 3 * rCapa.en(s / 170.0, 0.3)) - V0;
        return capaDe[Math.max(0, Math.min(capaDe.length - 1, v))];
    }

    /** El material de la pared en (x, y, z), a s del oeste y con la referencia ref: su capa de roca; arriba, escarcha. */
    public int pared(double s, double ref, int x, int y, int z) {
        int m = capaMat[capa(s, y)];
        if (def.capas() != 0) return m;
        double hondo = ref - y;
        if (hondo < 45 && m != Terreno.HIELO_GLACIAR && m != Terreno.ROCA_BLANCA
                && rHielo.en(x / 9.0 + y / 23.0, z / 9.0 - y / 31.0) > 0.15 + hondo / 60.0) m = Terreno.ROCA_HELADA;
        return m;
    }

    /** Lo que sale la capa de y en este sitio (+ hacia dentro de la grieta). */
    private double sale(Sitio p, int y) {
        int k = capa(p.s, y);
        if (k != p.capa) {
            p.capa = k;
            p.sale = capaSale[k] * (0.55 + 0.45 * rCapa.en(p.s / 85.0, k * 1.7 + 11));
        }
        return p.sale;
    }

    // ------------------------------------------------------------------ donde esta cada columna

    /** Si (x, z) esta cerca de la grieta (rellena {@code p}). */
    public boolean cerca(double x, double z, Sitio p) {
        if (x < minX || x > maxX || z < minZ || z > maxZ) return false;
        int cx = (int) Math.floor(x / CASILLA) - c0x, cz = (int) Math.floor(z / CASILLA) - c0z;
        if (cx < 0 || cz < 0 || cx >= cnx || cz >= cnz) return false;
        int[] t = casillas[cz * cnx + cx];
        if (t == null) return false;
        double mejor = Double.MAX_VALUE;
        int iMejor = -1;
        double uMejor = 0, dMejor = 0;
        for (int i : t) {
            double ax = ex[i], az = ez[i], vx = ex[i + 1] - ax, vz = ez[i + 1] - az;
            double l2 = vx * vx + vz * vz;
            double u = l2 > 0 ? ((x - ax) * vx + (z - az) * vz) / l2 : 0;
            u = Math.max(0, Math.min(1, u));
            double qx = ax + u * vx - x, qz = az + u * vz - z;
            double d2 = qx * qx + qz * qz;
            if (d2 < mejor) {
                mejor = d2;
                iMejor = i;
                uMejor = u;
                // de lado: + a la derecha del eje (que va de oeste a este: al sur)
                dMejor = ((x - ax) * (-vz) + (z - az) * vx) / Math.sqrt(Math.max(l2, 1e-12));
            }
        }
        if (iMejor < 0 || mejor > alcance * alcance) return false;
        int i = iMejor;
        double u = uMejor;
        p.s = es[i] + (es[i + 1] - es[i]) * u;
        p.d = dMejor;
        if (p.s <= 0.5 || p.s >= largo - 0.5) return false;
        p.mitad = mitad[i] + (mitad[i + 1] - mitad[i]) * u;
        p.asim = asim[i] + (asim[i + 1] - asim[i]) * u;
        p.amp = amp[i] + (amp[i + 1] - amp[i]) * u;
        p.onda = onda[i] + (onda[i + 1] - onda[i]) * u;
        p.fase = fase[i] + (fase[i + 1] - fase[i]) * u;
        p.cierre = cierre[i] + (cierre[i + 1] - cierre[i]) * u;
        p.ref = ref[i] + (ref[i + 1] - ref[i]) * u;
        p.fondo = fondo[i] + (fondo[i + 1] - fondo[i]) * u;
        p.capa = Integer.MIN_VALUE;
        return p.mitad > 0.5;
    }

    /**
     * El centro de la grieta a la hondura h (bajo la referencia): lo de arriba ({@code recta}: 150 en Nevermar), recto; mas
     * abajo se tuerce de un lado al otro (las paredes hacen vientre: desde arriba no se ve el fondo).
     */
    private double centro(Sitio p, double h) {
        double recta = def.recta();
        if (h <= recta) return 0;
        double k = h - recta;
        return p.amp * (Math.sin(k / p.onda + p.fase) - Math.sin(p.fase)) * Terreno.suave(recta, recta + 180, h);
    }

    /** La mitad del ancho a la hondura h (sin lo de las capas ni lo aspero): lo de arriba, entera; luego se estrecha. */
    private double ancho(Sitio p, double h) {
        return p.mitad * (0.38 + 0.62 * Math.exp(-Math.max(0, h - 0.8 * def.recta()) / 430.0));
    }

    /**
     * Lo de la columna en y: 1 hueco, 0 macizo, 2 macizo junto a la pared (a 3 o menos: se ve; lleva las capas de roca).
     * {@code fino}: con lo aspero de las paredes (de lejos, sin).
     */
    public int en(Sitio p, int y, boolean fino) {
        if (y <= p.fondo) return 0;
        double h = p.ref - y;
        double c = centro(p, h), w = ancho(p, h);
        double a = p.d - c;
        // lejos de las dos paredes: sin mirar el ruido
        double cerca = Math.abs(Math.abs(a) - w);
        if (cerca > 12) return Math.abs(a) < w ? 1 : 0;
        int lado = a >= 0 ? 1 : -1;
        double mw = w * (1 + lado * p.asim) - sale(p, y);
        if (fino) mw += 1.7 * rPared.en(p.s / 17.0, y / 11.0 + lado * 100) + 0.45 * rPared.en(p.s / 6.0, y / 5.0 - lado * 100);
        // el borde: un poco redondeado en lo alto (los 4 de arriba del todo, hacia fuera)
        double resto = Math.abs(a) - mw;
        if (resto < 0) return 1;
        return resto <= 3 ? 2 : 0;
    }

    /** Lo hondo que esta y bajo el borde (para la nieve y la escarcha). */
    public static double hondura(Sitio p, int y) {
        return p.ref - y;
    }

    /**
     * Mira la columna de arriba ({@code arriba}, la superficie de antes) abajo, cada {@code paso} bloques (de lejos de las
     * paredes, a saltos), y devuelve los tramos de hueco (pares: el de abajo y el de arriba de cada tramo, de arriba abajo;
     * null si no hay); en {@code pared[0..1]}, lo de mas abajo y lo de mas arriba que esta junto a una pared
     * (Integer.MAX_VALUE y MIN_VALUE si nada).
     */
    public int[] tramos(Sitio p, int arriba, int paso, boolean fino, int[] pared) {
        pared[0] = Integer.MAX_VALUE;
        pared[1] = Integer.MIN_VALUE;
        // lejos del todo: ni hueco ni pared en ninguna y
        if (Math.abs(p.d) > p.mitad * (1 + Math.abs(p.asim)) + 2 * p.amp + 16) return null;
        int[] out = new int[8];
        int n = 0;
        int fondoY = (int) Math.floor(p.fondo);
        int alto = Math.max(arriba, (int) Math.ceil(p.ref) + 2);
        int dentroDesde = Integer.MIN_VALUE;       // el tramo de hueco abierto (su y de arriba)
        int y = alto;
        while (y > fondoY) {
            double h = p.ref - y;
            double a = p.d - centro(p, h), w = ancho(p, h);
            double cerca = Math.abs(Math.abs(a) - w);
            int e, salto;
            if (cerca > 12) {
                e = Math.abs(a) < w ? 1 : 0;
                salto = Math.max(1, (int) ((cerca - 12) / PENDIENTE));
            } else {
                e = en(p, y, fino);
                salto = paso;
            }
            salto = Math.min(salto, y - fondoY);
            if (e == 2) {
                pared[0] = Math.min(pared[0], y - salto + 1);
                pared[1] = Math.max(pared[1], y + paso);
            }
            if (e == 1) {
                if (dentroDesde == Integer.MIN_VALUE) dentroDesde = y;
            } else if (dentroDesde != Integer.MIN_VALUE) {
                if (n + 2 > out.length) out = java.util.Arrays.copyOf(out, out.length * 2);
                out[n++] = y + 1;
                out[n++] = dentroDesde;
                dentroDesde = Integer.MIN_VALUE;
            }
            y -= salto;
        }
        if (dentroDesde != Integer.MIN_VALUE) {
            if (n + 2 > out.length) out = java.util.Arrays.copyOf(out, out.length * 2);
            out[n++] = fondoY + 1;
            out[n++] = dentroDesde;
        }
        if (pared[0] != Integer.MAX_VALUE) pared[0] = Math.max(pared[0], fondoY);
        return n == 0 ? null : java.util.Arrays.copyOf(out, n);
    }
}
