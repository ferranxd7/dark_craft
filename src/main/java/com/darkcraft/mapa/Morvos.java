package com.darkcraft.mapa;

/**
 * La Cienaga de Morvos amurallada (parte 10n, 1-12-2026; respuestas 7 a 20 del formulario de 50 preguntas: "muros estilo
 * montanas altas de 200-300 bloques alrededor de toda la region" y, dentro, "pilares estilo Avatar"). Solo Java (lo usa
 * {@link Terreno#alturaDe}; se prueba fuera del juego).
 *
 * <ul>
 * <li><b>El muro</b>: una cordillera de unos 300 bloques de ancho (de 220 a 360) por todo el borde de la region, tambien
 * sobre el mar (respuesta 9), con la cresta de 200 a 300 sobre el suelo de la cienaga (respuesta 7) y picos encima; por
 * dentro, una pared a pico (respuesta 8: "mezcla") con repisas de 1 o 2 bloques cada 16 a 34 de alto y un talud de piedras
 * al pie; por fuera, la ladera de la montana o, sobre el mar, otra pared. Se abre en gargantas donde pasan los rios y en los
 * pasos entre montanas ({@link #PASOS}), y la cruzan tuneles ({@link #TUNELES}) (respuesta 10).</li>
 * <li><b>Los pilares</b> ({@link #PILARES}): unos 26 en grupos, como los de Zhangjiajie (respuestas 12 a 15: "unos 20-30
 * grandes", "de 100 a 250", "medios (25-50)", "todos en el suelo"), de contorno irregular y con estrias, a pico con
 * repisas, algo mas estrechos arriba y con la cima redondeada (con arboles: {@code Vegetacion}).</li>
 * <li><b>Las cascadas</b> ({@link #CASCADAS}): el agua sale de un agujero de la pared cerca de lo alto y cae a pico hasta una
 * poza (o hasta el mar); alrededor, la pared lisa (sin repisas ni talud).</li>
 * </ul>
 *
 * <p>Todo lo que cambia la altura se suma a lo que ya habia (el terreno de la cienaga y el de las regiones de al lado): en
 * el borde de la region el muro empieza a la altura que hubiera.</p>
 */
public final class Morvos {
    /** Las cascadas que caen al agua que ya hay (el mar): sin poza. */
    public static final int SIN_POZA = Terreno.MIN_Y;
    /** El suelo de la cienaga (lo bajo y llano esta a la altura del mar). */
    static final double SUELO = Terreno.MAR;

    // ------------------------------------------------------------------ los datos (buscados fuera del juego)

    /**
     * Los pilares: x, z, radio de la base, alto sobre el suelo, el suelo (la altura del terreno en el centro) y la semilla de
     * su forma.
     */
    public static final double[][] PILARES = {
            // al este, junto al rio
            {9100, 5120, 16.6, 166, 64.3, 855},
            {9025, 4979, 22.5, 147, 64.3, 696},
            {9207, 5180, 19.5, 242, 64.3, 336},
            {8961, 4894, 14.5, 202, 64.3, 786},
            {9228, 5060, 19.2, 159, 64.3, 707},
            // al suroeste
            {4600, 9020, 15.7, 220, 65.9, 695},
            {4752, 8999, 21.2, 153, 64.3, 236},
            {4678, 8922, 24.9, 195, 64.5, 413},
            {4593, 8851, 18.0, 152, 68.0, 108},
            // al noroeste
            {5260, 5220, 14.5, 203, 66.2, 751},
            {5266, 5339, 20.5, 149, 67.6, 760},
            {5519, 5288, 23.9, 200, 64.3, 534},
            {5204, 5244, 14.9, 202, 69.2, 186},
            // al sur
            {8180, 8620, 13.7, 192, 64.3, 921},
            {8082, 8514, 22.1, 242, 65.2, 950},
            {8212, 8517, 19.3, 212, 64.3, 359},
            // en medio, al oeste
            {6220, 7340, 14.8, 188, 64.3, 386},
            {6156, 7463, 18.2, 230, 64.3, 608},
            {6297, 7171, 23.1, 230, 64.3, 905},
            {6459, 7293, 21.4, 200, 64.3, 742},
            // al nordeste
            {9920, 3060, 14.6, 119, 64.3, 946},
            {9791, 3046, 16.6, 188, 64.3, 758},
            {9817, 3118, 17.9, 149, 64.3, 574},
            // al norte, junto al rio
            {7200, 5640, 19.1, 239, 64.3, 161},
            {7134, 5415, 22.4, 175, 65.0, 150},
            {7160, 5764, 24.8, 132, 64.3, 854},
    };

    /**
     * Las cascadas: x, z de la primera columna por la que cae el agua; dx, dz hacia la pared (el agujero de la fuente esta en
     * x + dx, z + dz); la y del agujero (y de lo alto del agua que cae); la y de lo de arriba de la poza (el agua de la poza
     * llega hasta ahi, a ras del suelo de alrededor; {@link #SIN_POZA}: sin poza, cae al agua que ya hay); hacia que lado
     * siguen las demas columnas (+1 o -1 por (-dz, dx)); y cuantas son (el ancho: 4 en los muros, 3 en los pilares). Las
     * columnas del agua se tallan en la pared si hace falta (un canal recto) y las de detras se levantan hasta por encima de
     * la fuente (la pared lisa por detras del agua).
     */
    public static final int[][] CASCADAS = {
            // la pared de dentro del muro
            {7935, 8825, 0, 1, 245, 64, 1, 4},
            {8535, 3476, 1, 0, 294, 73, 1, 4},
            {10056, 2969, 1, 0, 254, 63, 1, 4},
            {4443, 9029, 0, 1, 285, 66, 1, 4},
            {5259, 5648, 1, 0, 248, 72, 1, 4},
            {5673, 4856, 0, -1, 254, 70, 1, 4},
            {7533, 4613, -1, 0, 274, 70, 1, 4},
            {10002, 5957, 0, 1, 251, 63, -1, 4},
            {9885, 6494, 1, 0, 241, 63, -1, 4},
            {9609, 2795, -1, 0, 228, 68, 1, 4},
            {5562, 6470, -1, 0, 253, 68, 1, 4},
            {10143, 4283, 1, 0, 278, 63, 1, 4},
            {4995, 9245, 0, 1, 227, 63, -1, 4},
            {10230, 4754, 1, 0, 285, 63, 1, 4},
            {6393, 9362, 1, 0, 259, 63, 1, 4},
            {6978, 9086, 0, 1, 264, 63, 1, 4},
            {9207, 7757, -1, 0, 249, 63, 1, 4},
            {4605, 8480, -1, 0, 235, 71, 1, 4},
            // los pilares
            {9114, 5129, 0, -1, 223, 63, 1, 3},
            {8971, 4884, -1, 0, 259, 63, -1, 3},
            {4753, 9019, 1, 0, 212, 63, 1, 3},
            {5250, 5231, 0, -1, 263, 67, 1, 3},
            {5210, 5257, 0, -1, 262, 67, 1, 3},
            {8229, 8510, -1, 0, 273, 63, 1, 3},
            {6298, 7193, 1, 0, 284, 63, 1, 3},
            {9789, 3030, 1, 0, 245, 63, 1, 3},
            {7111, 5425, 0, -1, 236, 64, 1, 3},
            // la pared del mar (las de SIN_POZA caen al mar)
            {6157, 9726, 0, -1, 330, SIN_POZA, 1, 4},
            {10057, 6597, -1, 0, 309, SIN_POZA, 1, 4},
            {8833, 8568, -1, 0, 272, SIN_POZA, 1, 4},
            {7282, 9240, 0, -1, 240, 64, 1, 4},
            {5059, 9573, 1, 0, 248, 64, 1, 4},
            {10654, 2550, 0, -1, 299, SIN_POZA, 1, 4},
            {8143, 9042, -1, 0, 261, 64, 1, 4},
    };

    /** Los tuneles: x, z de la boca de fuera, x, z de la de dentro, la y del suelo en cada boca y lo que se tuerce (bloques). */
    public static final int[][] TUNELES = {
            {5121, 6413, 5583, 6335, 130, 66, 14},      // al oeste, desde los Brezales
            {6242, 4320, 6235, 4626, 119, 72, -12},     // al norte, desde el Paramo
            {8005, 3448, 8185, 3812, 116, 69, 10},      // al nordeste, desde el Paramo
    };

    /** Los pasos entre montanas: x, z de fuera, x, z de dentro y la mitad del ancho del fondo. */
    public static final int[][] PASOS = {
            {4283, 8051, 4743, 8136, 26},       // al suroeste, desde los Brezales
            {9065, 2591, 9409, 3058, 26},       // al nordeste, desde el Paramo
    };

    // ------------------------------------------------------------------ el ruido

    private final Ruido rAncho = new Ruido(9601), rAlto = new Ruido(9602), rBorde = new Ruido(9603), rPico = new Ruido(9604),
            rPiso = new Ruido(9605), rRepisa = new Ruido(9606), rTalud = new Ruido(9607), rPil = new Ruido(9608),
            rCima = new Ruido(9609), rTunel = new Ruido(9610);

    /** Lo que se sabe de una columna (se rellena en {@link #aplicar}). */
    static final class Sitio {
        /** 0 nada; 1 el muro (la ladera, lo alto, la pared); 2 un pilar; 3 el talud del pie de una pared. */
        int que;
        /** Si esta en una repisa de una pared, en lo alto de un pilar o en lo alto del muro (ahi crece algo). */
        boolean repisa, cimaPilar;

        void limpiar() {
            que = 0;
            repisa = false;
            cimaPilar = false;
        }
    }

    // ------------------------------------------------------------------ la altura

    /**
     * La altura nueva de la columna (x, z) con el muro y los pilares, a partir de la que hay ({@code h}). {@code margen}: lo
     * lejos del borde de la region hacia dentro (+ dentro; ver {@link Terreno#margen}); {@code costa}: lo lejos de la costa (+
     * en tierra); {@code rioD} y {@code rioMitad}: lo lejos del eje del rio mas cercano y la mitad de su ancho (MAX_VALUE si
     * ninguno).
     */
    double aplicar(double x, double z, double h, double margen, double costa, double rioD, double rioMitad, Sitio s) {
        s.limpiar();
        double cerca = cascadaCerca(x, z);
        double hm = muro(x, z, h, margen, costa, rioD, rioMitad, cerca, s);
        Sitio sp = PILAR.get();
        sp.limpiar();
        double hp = pilares(x, z, h, cerca, sp);
        if (hp > hm) {
            s.que = sp.que;
            s.repisa = sp.repisa;
            s.cimaPilar = sp.cimaPilar;
            return hp;
        }
        return hm;
    }

    private static final ThreadLocal<Sitio> PILAR = ThreadLocal.withInitial(Sitio::new);

    /** Lo que abren los rios y los pasos (0 en el fondo de la garganta, 1 lejos). */
    private double abierto(double x, double z, double rioD, double rioMitad) {
        double g = 1;
        if (rioD < Double.MAX_VALUE) g = Terreno.suave(rioMitad + 14, rioMitad + 115, rioD);
        for (int[] p : PASOS) {
            double d = distSegmento(x, z, p[0], p[1], p[2], p[3]);
            g = Math.min(g, Terreno.suave(p[4], p[4] + 135, d));
        }
        return g;
    }

    /** El muro de montanas. */
    private double muro(double x, double z, double h, double margen, double costa, double rioD, double rioMitad, double cerca,
                        Sitio s) {
        double D = Math.min(margen, costa);
        if (D < -2) return h;
        // lo de cada sitio (cambia despacio a lo largo del muro)
        double W = ancho(x, z);
        if (D > W + 60) return h;
        double g = abierto(x, z, rioD, rioMitad);
        if (g <= 0) return h;
        double eIn = frente(x, z, W, D);
        // y la del mar: al borde del agua
        double eMar = frenteMar(x, z, costa);
        double M = montana(x, z, h, margen, costa, D, W);
        double repisas = Terreno.suave(3.5, 7.5, cerca);
        double hb;
        if (eMar < 0) {
            hb = h;
        } else if (eIn < 0) {
            // la cienaga, con el talud al pie de la pared
            hb = h + talud(x, z, eIn, repisas);
            if (hb > h + 0.5) s.que = 3;
        } else {
            double pIn = pared(eIn, x, z, SUELO, repisas, 0, 0), pMar = pared(eMar, x, z, SUELO - 2, repisas * 0.5, 0, 17);
            double p = Math.min(pIn, pMar);
            hb = Math.min(M, p);
            if (hb < h) hb = h;
            s.que = 1;
            s.repisa = p < M - 1 && p > SUELO + 2;
        }
        return h + (hb - h) * g;
    }

    /**
     * La montana del muro (sin las paredes): sube desde el borde de la region (o a pico desde el mar) hasta la cresta, con
     * picos y collados, y baja algo hasta lo alto de la pared de dentro (el borde: de 125 a 205 sobre el suelo, mas alto junto
     * a los picos; los picos, hasta unos 330).
     */
    double montana(double x, double z, double h, double margen, double costa, double D, double W) {
        double t = D / W;
        double mar = Terreno.suave(-30, 30, margen - costa);
        double sube = (1 - mar) * Terreno.suave(0, 0.45, t) + mar * Terreno.suave(-0.06, 0.03, t);
        double borde = 165 + 40 * rAlto.fbm(x + 500, z - 300, 1300, 2);
        double lomas = 34 * rPico.fbm(x - 1500, z + 700, 330, 3);
        double cresta = borde + 30 + 105 * rPico.crestas(x, z, 540, 3) + lomas + 14 * rPico.fbm(x + 77, z - 55, 140, 2);
        double tc = 0.45 - 0.15 * mar;
        // (hacia la pared de dentro baja la mitad de lo que sube: el borde de la pared, mas alto junto a los picos)
        double alBorde = borde + 0.5 * (cresta - borde) + 6 * rPico.fbm(x - 31, z + 9, 60, 2);
        double arriba = SUELO + (t < tc ? cresta : cresta + (alBorde - cresta) * Terreno.suave(tc, 0.97, t));
        return h + Math.max(0, arriba - h) * sube;
    }

    /** La pared del mar: lo que la columna esta dentro del muro (+) o fuera, en la orilla (-). */
    double frenteMar(double x, double z, double costa) {
        return costa - (6 + 3 * rBorde.en(x / 50.0 + 7, z / 50.0)) + 1.2 * rBorde.en(x / 11.0 - 9, z / 11.0);
    }

    /**
     * La pared de dentro del muro: lo que la columna esta dentro de el (+) o fuera, en la cienaga (-); con entrantes y salientes
     * grandes, algo ondulada, con estrias y con barrancos estrechos que la cortan de arriba abajo.
     */
    double frente(double x, double z, double W, double D) {
        double barranco = rBorde.crestas(x + 999, z - 555, 120, 1);
        barranco *= barranco * barranco;
        return W + 34 * rBorde.fbm(x + 4000, z, 560, 2) + 9 * rBorde.fbm(x, z, 150, 2) + 1.8 * rBorde.en(x / 13.0, z / 13.0)
                - 24 * barranco * barranco - D;
    }

    /** El ancho del muro en (x, z) (de fuera al pie de la pared de dentro). */
    double ancho(double x, double z) {
        return 290 + 70 * rAncho.fbm(x, z, 1700, 2);
    }

    /** El talud de piedras al pie de una pared (e: - fuera de la pared). */
    private double talud(double x, double z, double e, double repisas) {
        double ancho = 6 + 3 * rTalud.en(x / 70.0, z / 70.0);
        if (e < -ancho) return 0;
        double alto = ancho * (0.55 + 0.35 * rTalud.en(x / 23.0 + 5, z / 23.0)) * repisas;
        double u = (e + ancho) / ancho;
        return alto * u * u;
    }

    /**
     * La altura de una pared a pico con repisas a la distancia e de su pie (+ hacia dentro): pisos de 16 a 34 de alto; cada
     * uno se mete hacia dentro de 0 a 2 bloques (las repisas: {@code repisas} las quita) y {@code estrecha} mas (los pilares,
     * mas estrechos arriba). Por dentro de lo que se meten todos, sin limite (lo corta la montana o la cima del pilar).
     */
    double pared(double e, double x, double z, double suelo, double repisas, double estrecha, int sal) {
        if (e < 0) return Double.NEGATIVE_INFINITY;
        double y = suelo, dentro = 0;
        for (int k = 0; k < 16; k++) {
            y += 25 + 9 * rPiso.en(x / 170.0 + k * 3.1 + sal, z / 170.0 - k * 1.3);
            dentro += repisas * Math.max(0, 1.35 * rRepisa.en(x / 42.0 + k * 1.7 + sal, z / 42.0 - k * 2.3) + 0.35) + estrecha;
            if (e < dentro) return y;
        }
        return Double.POSITIVE_INFINITY;
    }

    // ------------------------------------------------------------------ los pilares

    private double pilares(double x, double z, double h, double cerca, Sitio s) {
        double mejor = h;
        double repisas = Terreno.suave(3.5, 7.5, cerca);
        for (double[] p : PILARES) {
            double dx = x - p[0], dz = z - p[1], rb = p[2];
            double lim = rb * 1.4 + 12;
            if (Math.abs(dx) > lim || Math.abs(dz) > lim) continue;
            double d = Math.sqrt(dx * dx + dz * dz);
            double e = contorno(p, dx, dz, d) - d;
            double suelo = p[4];
            double hp;
            boolean cima = false, repisa = false;
            if (e < 0) {
                hp = suelo + taludPilar(x, z, e, rb, repisas);
            } else {
                double estrecha = estrecha(p) * repisas;
                double pa = pared(e, x, z, suelo, repisas * 0.6, estrecha, (int) p[5]);
                double tope = tope(p, x, z, d, e + d, estrecha);
                hp = Math.min(pa, tope);
                cima = pa >= tope;
                repisa = !cima && pa > suelo + 4;
            }
            if (hp > mejor) {
                mejor = hp;
                s.que = e < 0 ? 3 : 2;
                s.cimaPilar = cima;
                s.repisa = repisa;
            }
        }
        return mejor;
    }

    /** El radio del pilar p hacia (dx, dz) (a d del centro): ruido sobre una circunferencia (sin costura), con estrias. */
    double contorno(double[] p, double dx, double dz, double d) {
        double ca = d > 1e-6 ? dx / d : 1, sa = d > 1e-6 ? dz / d : 0;
        double sem = p[5];
        return p[2] * (1 + 0.21 * rPil.en(sem + ca * 1.2, sem * 0.37 + sa * 1.2) + 0.10 * rPil.en(sem + 40 + ca * 3.2, sa * 3.2)
                + 0.045 * rPil.en(sem - 40 + ca * 8.5, sa * 8.5));
    }

    /** Lo que se mete cada piso del pilar p (mas estrecho arriba): de 0,1 a 0,3 bloques. */
    double estrecha(double[] p) {
        return 0.1 + 0.2 * (0.5 + 0.5 * rPil.en(p[5] * 1.7, 3.3));
    }

    /** La cima del pilar p en (x, z) (a d del centro; r: su radio hacia ahi): redondeada, con bultos. */
    double tope(double[] p, double x, double z, double d, double r, double estrecha) {
        double rTope = Math.max(3, r - alturaPisos(p[3]) * (0.3 + estrecha));
        double q = Math.min(1, d / rTope);
        return p[4] + p[3] + 4.5 * (1 - q * q) + 1.6 * rCima.en(x / 7.0, z / 7.0) + 1.2 * rCima.en(x / 3.0, z / 3.0);
    }

    /** Cuantos pisos de pared hay en una altura (para lo que se estrecha). */
    private static double alturaPisos(double alto) {
        return alto / 25.0;
    }

    private double taludPilar(double x, double z, double e, double rb, double repisas) {
        double ancho = 4 + 0.22 * rb;
        if (e < -ancho) return Double.NEGATIVE_INFINITY;
        double alto = ancho * (0.7 + 0.3 * rTalud.en(x / 13.0, z / 13.0 + 3)) * repisas;
        double u = (e + ancho) / ancho;
        return alto * u * u;
    }

    // ------------------------------------------------------------------ las cascadas

    /** Lo lejos de la columna del agua de la cascada mas cercana (99 si ninguna a menos de 12). */
    double cascadaCerca(double x, double z) {
        double mejor = 99;
        for (int[] c : CASCADAS) {
            double dx = x - c[0], dz = z - c[1];
            if (Math.abs(dx) > 12 || Math.abs(dz) > 12) continue;
            mejor = Math.min(mejor, Math.sqrt(dx * dx + dz * dz));
        }
        return mejor;
    }

    /** La cascada de la que (x, z) es una columna del agua o una de la fuente, o -1. */
    static int cascada(int x, int z, boolean fuente) {
        return cascada(CASCADAS, x, z, fuente);
    }

    /** Lo mismo en otra tabla de cascadas (parte 10o: tambien las de la Ciudad Portuaria, {@link Puerto#CASCADAS}). */
    static int cascada(int[][] tabla, int x, int z, boolean fuente) {
        for (int i = 0; i < tabla.length; i++) {
            int[] c = tabla[i];
            int bx = fuente ? c[0] + c[2] : c[0], bz = fuente ? c[1] + c[3] : c[1];
            // las columnas: (bx, bz) + k * s * (-dz, dx), k de 0 a ancho - 1
            int px = -c[3] * c[6], pz = c[2] * c[6];
            int ex = x - bx, ez = z - bz;
            for (int k = 0; k < c[7]; k++) if (ex == k * px && ez == k * pz) return i;
        }
        return -1;
    }

    /** El radio de la poza de cada cascada. */
    public static final double RADIO_POZA = 3.3;

    /**
     * La cascada de cuya poza es (x, z) (sin las columnas del agua), o -1; {@code d[0]}: lo lejos de la linea de las columnas
     * del agua.
     */
    static int poza(double x, double z, double[] d) {
        return poza(CASCADAS, x, z, d);
    }

    /** Lo mismo en otra tabla de cascadas. */
    static int poza(int[][] tabla, double x, double z, double[] d) {
        for (int i = 0; i < tabla.length; i++) {
            int[] c = tabla[i];
            if (c[5] == Terreno.MIN_Y) continue;
            int px = -c[3] * c[6] * (c[7] - 1), pz = c[2] * c[6] * (c[7] - 1);
            double lim = RADIO_POZA + 2 + Math.max(Math.abs(px), Math.abs(pz));
            if (Math.abs(x - c[0]) > lim || Math.abs(z - c[1]) > lim) continue;
            double r = distSegmento(x, z, c[0], c[1], c[0] + px, c[1] + pz);
            if (r < RADIO_POZA + 1.6) {
                d[0] = r;
                return i;
            }
        }
        return -1;
    }

    // ------------------------------------------------------------------ los tuneles

    /** El tunel que pasa por (x, z): {@code out} = {suelo, techo} (la y del suelo y la del primer bloque del techo), o false. */
    boolean tunel(double x, double z, int[] out) {
        for (int[] t : TUNELES) {
            double ax = t[0], az = t[1], bx = t[2], bz = t[3];
            double lim = 14 + Math.abs(t[6]);
            if (x < Math.min(ax, bx) - lim || x > Math.max(ax, bx) + lim || z < Math.min(az, bz) - lim || z > Math.max(az, bz) + lim)
                continue;
            double vx = bx - ax, vz = bz - az, L = Math.sqrt(vx * vx + vz * vz);
            double ux = vx / L, uz = vz / L;
            // a lo largo (s) y de lado (d), con lo que se tuerce (una S suave)
            double s = (x - ax) * ux + (z - az) * uz;
            if (s < -2 || s > L + 2) continue;
            double u = Math.max(0, Math.min(1, s / L));
            double eje = t[6] * Math.sin(Math.PI * u) * Math.sin(Math.PI * u * 2 + 0.6);
            double d = Math.abs((x - ax) * -uz + (z - az) * ux - eje);
            double mitad = 3.6 + 0.8 * rTunel.en(s / 23.0, t[0] * 0.01);
            if (d > mitad) continue;
            int suelo = (int) Math.round(t[4] + (t[5] - t[4]) * u);
            double q = d / mitad;
            int techo = suelo + 1 + (int) Math.round(5.5 + 3.5 * Math.sqrt(Math.max(0, 1 - q * q)) + 0.7 * rTunel.en(x / 5.0, z / 5.0));
            out[0] = suelo;
            out[1] = techo;
            return true;
        }
        return false;
    }

    /** Un punto del eje del tunel i (u de 0, la boca de fuera, a 1, la de dentro): x, z y la y del suelo. */
    public static double[] ejeTunel(int i, double u) {
        int[] t = TUNELES[i];
        double vx = t[2] - t[0], vz = t[3] - t[1], L = Math.sqrt(vx * vx + vz * vz);
        double eje = t[6] * Math.sin(Math.PI * u) * Math.sin(Math.PI * u * 2 + 0.6);
        return new double[]{t[0] + vx * u - vz / L * eje, t[1] + vz * u + vx / L * eje, Math.round(t[4] + (t[5] - t[4]) * u)};
    }

    // ------------------------------------------------------------------ ayudas

    static double distSegmento(double x, double z, double ax, double az, double bx, double bz) {
        double vx = bx - ax, vz = bz - az, l2 = vx * vx + vz * vz;
        double t = l2 > 0 ? Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / l2)) : 0;
        return Math.hypot(x - (ax + t * vx), z - (az + t * vz));
    }
}
