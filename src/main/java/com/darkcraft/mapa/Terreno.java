package com.darkcraft.mapa;

/**
 * El terreno de las Tierras Veladas bloque a bloque (fase 2, parte 9a): la altura del diseno ({@link Mapa}, cada 10
 * bloques) con el detalle de cada region encima (ruido que no se ve en el dibujo: lomas, crestas, dunas, las terrazas de
 * los cantiles), los cauces de los rios y de la lava tallados bloque a bloque, el agua (mar, lagos y
 * rios) y lo que hay en cada columna: la hierba, la tierra, la roca de la region, la roca de debajo y el fondo.
 *
 * <p>Solo Java (sin Minecraft): los bloques son numeros de {@link #MATERIALES} (ids de Dark Craft); el generador del juego
 * ({@code GeneradorContinente}) los convierte. Asi se puede probar y dibujar fuera del juego ({@code tools/mapa/java}).
 * Todo sale de semillas fijas: el continente es el mismo en todos los mundos. Se puede usar desde varios hilos.</p>
 */
public final class Terreno {
    public static final int MIN_Y = DatosContinente.MIN_Y, MAX_Y = DatosContinente.MIN_Y + DatosContinente.ALTO - 1;
    public static final int MAR = DatosContinente.MAR;

    // ------------------------------------------------------------------ los materiales
    /** Los bloques que salen (el 0 es el aire; agua y lava son las del juego). */
    public static final String[] MATERIALES = {
            "minecraft:air", "minecraft:water", "minecraft:lava",
            "darkcraft:roca_fondo", "darkcraft:roca_oscura", "darkcraft:roca_gris", "darkcraft:roca_musgosa",
            "darkcraft:roca_caliza", "darkcraft:roca_arenisca", "darkcraft:roca_pizarra", "darkcraft:roca_toba",
            "darkcraft:pedregal", "darkcraft:roca_marina", "darkcraft:estrato_rojo", "darkcraft:estrato_ocre",
            "darkcraft:estrato_crema", "darkcraft:escoria", "darkcraft:obsidiana", "darkcraft:roca_ferrosa",
            "darkcraft:roca_helada", "darkcraft:roca_blanca", "darkcraft:roca_carmesi", "darkcraft:roca_umbria",
            "darkcraft:roca_liquen", "darkcraft:hielo_glaciar", "darkcraft:roca_lava",
            "darkcraft:tierra", "darkcraft:tierra_seca", "darkcraft:barro", "darkcraft:turba", "darkcraft:ceniza",
            "darkcraft:grava", "darkcraft:arena_palida", "darkcraft:arena_gris", "darkcraft:arena_negra",
            "darkcraft:nieve", "darkcraft:musgo", "darkcraft:hielo",
            "darkcraft:hierba_palida", "darkcraft:hierba_verde", "darkcraft:hierba_marchita", "darkcraft:hierba_pantano",
            "darkcraft:hierba_nevada", "darkcraft:hierba_dorada", "darkcraft:hierba_roja", "darkcraft:hierba_penumbra",
            "darkcraft:hierba_brezal", "darkcraft:hierba_tundra", "darkcraft:hierba_salina",
            "darkcraft:tierra_roja", "darkcraft:arcilla_ocre", "darkcraft:arena_blanca", "darkcraft:arena_roja",
            "darkcraft:lodo", "darkcraft:ceniza_volcanica", "darkcraft:neviza", "darkcraft:tierra_helada",
            "darkcraft:tierra_umbria", "darkcraft:nieve_capa", "darkcraft:ceniza_capa", "darkcraft:roca_cristal",
            "darkcraft:lodo_encharcado", "darkcraft:barro_encharcado", "darkcraft:turba_encharcada",
            "darkcraft:hierba_pantano_encharcada", "darkcraft:carambanos", "darkcraft:arena_dorada",
            "darkcraft:arena_dorada_lisa", "darkcraft:arenisca_dorada",
            // (parte 10n) el agua que cae de las cascadas de la Cienaga de Morvos: el agua del juego que cae (nivel 8; lo pone
            // GeneradorContinente)
            "minecraft:water",
            // (parte 10o) la caliza de los acantilados de la Ciudad Portuaria: la clara, la de las vetas de pedernal, la verde y
            // la gris (por donde baja el agua)
            "darkcraft:caliza_acantilado", "darkcraft:caliza_acantilado_veta", "darkcraft:caliza_acantilado_verde",
            "darkcraft:caliza_acantilado_gris",
    };
    public static final int AIRE = 0, AGUA = 1, LAVA = 2, ROCA_FONDO = 3, ROCA_OSCURA = 4, ROCA_GRIS = 5, ROCA_MUSGOSA = 6,
            ROCA_CALIZA = 7, ROCA_ARENISCA = 8, ROCA_PIZARRA = 9, ROCA_TOBA = 10, PEDREGAL = 11, ROCA_MARINA = 12,
            ESTRATO_ROJO = 13, ESTRATO_OCRE = 14, ESTRATO_CREMA = 15, ESCORIA = 16, OBSIDIANA = 17, ROCA_FERROSA = 18,
            ROCA_HELADA = 19, ROCA_BLANCA = 20, ROCA_CARMESI = 21, ROCA_UMBRIA = 22, ROCA_LIQUEN = 23, HIELO_GLACIAR = 24,
            ROCA_LAVA = 25, TIERRA = 26, TIERRA_SECA = 27, BARRO = 28, TURBA = 29, CENIZA = 30, GRAVA = 31,
            ARENA_PALIDA = 32, ARENA_GRIS = 33, ARENA_NEGRA = 34, NIEVE = 35, MUSGO = 36, HIELO = 37,
            HIERBA_PALIDA = 38, HIERBA_VERDE = 39, HIERBA_MARCHITA = 40, HIERBA_PANTANO = 41, HIERBA_NEVADA = 42,
            HIERBA_DORADA = 43, HIERBA_ROJA = 44, HIERBA_PENUMBRA = 45, HIERBA_BREZAL = 46, HIERBA_TUNDRA = 47,
            HIERBA_SALINA = 48, TIERRA_ROJA = 49, ARCILLA_OCRE = 50, ARENA_BLANCA = 51, ARENA_ROJA = 52, LODO = 53,
            CENIZA_VOLCANICA = 54, NEVIZA = 55, TIERRA_HELADA = 56, TIERRA_UMBRIA = 57, NIEVE_CAPA = 58,
            CENIZA_CAPA = 59, ROCA_CRISTAL = 60, LODO_ENCHARCADO = 61, BARRO_ENCHARCADO = 62, TURBA_ENCHARCADA = 63,
            HIERBA_PANTANO_ENCHARCADA = 64, CARAMBANO = 65, ARENA_DORADA = 66, ARENA_DORADA_LISA = 67, ARENISCA_DORADA = 68, AGUA_CAE = 69,
            CALIZA_ACANTILADO = 70, CALIZA_VETA = 71, CALIZA_VERDE = 72, CALIZA_GRIS = 73;

    /** Si el material es suelo encharcado (la cienaga, parte 9k: el suelo con una lamina de agua de un pixel encima). */
    public static boolean encharcado(int m) {
        return m >= LODO_ENCHARCADO && m <= HIERBA_PANTANO_ENCHARCADA;
    }

    // ------------------------------------------------------------------ las regiones
    public static final int REGIONES = DatosContinente.REGIONES.length;
    /**
     * Los biomas: uno por region y estos: el mar, los Dientes, las cuevas de las Simas, el pantano de sangre (parte 10j) y el
     * aire de alrededor de las cascadas de la Cienaga de Morvos (parte 10n: el agua que cae, blanca).
     */
    public static final int BIOMA_MAR = REGIONES, BIOMA_DIENTES = REGIONES + 1, BIOMA_SIMAS = REGIONES + 2,
            BIOMA_SANGRE = REGIONES + 3, BIOMA_CASCADA = REGIONES + 4, BIOMA_BAHIA = REGIONES + 5, BIOMA_ALTAMAR = REGIONES + 6,
            BIOMA_CASCADA_PUERTO = REGIONES + 7, BIOMAS = REGIONES + 8;
    /** (parte 10o) Hasta donde llega la bahia de la Ciudad Portuaria (el agua turquesa) desde la costa; mas afuera, su mar. */
    public static final double BAHIA_HASTA = -230;

    static final int COLINAS = 0, BREZAL = 1, VALLE = 2, LAGO = 3, MESETA = 4, MESETA_ALTA = 5, OTERO = 6, VOLCAN = 7,
            DUNAS = 8, PUERTO = 9, TUNDRA = 10, AGUJAS = 11, CIENAGA = 12, MONTANAS = 13;
    private static final String[] RELIEVES = {"colinas", "brezal", "valle", "lago", "meseta", "meseta_alta", "otero",
            "volcan", "dunas", "puerto", "tundra", "agujas", "cienaga", "montanas"};
    /** El detalle de cada relieve: ruido (bloques) y crestas (bloques por unidad de pendiente). */
    private static final double[] RUGOSO = {3.0, 2.5, 3.0, 2.2, 3.2, 4.0, 2.2, 3.5, 1.2, 2.4, 2.2, 3.0, 1.0, 6.0};
    private static final double[] CRESTA = {4, 3, 6, 3, 8, 8, 3, 16, 2, 3, 4, 22, 1, 20};

    private final Mapa m;
    private final Lineas rios, lavas, caminos;
    /** Los caminos con un margen ancho (parte 10j: el Paramo deja el terreno del diseno a 110 de ellos). */
    private final Lineas caminosLejos;
    private final int[] relieve = new int[REGIONES];
    private final double[] sx, sz, sr;      // las semillas, todas seguidas
    private final int[] sReg;
    private final int[] id;                 // el numero de cada region por su nombre (para los casos especiales)
    private final Ruido rDet = new Ruido(9101), rCr = new Ruido(9102), rMic = new Ruido(9103), rBx = new Ruido(9104),
            rBz = new Ruido(9105), rPar = new Ruido(9106), rPar2 = new Ruido(9107), rDuna = new Ruido(9108),
            rCapa = new Ruido(9109), rNieve = new Ruido(9110), rTer = new Ruido(9111), rRoca = new Ruido(9112),
            rCueva = new Ruido(9113), rCharco = new Ruido(9114);
    private final int iPrados, iHondaraiz, iEcos, iAurelia, iSauceluto, iCefiro, iAltiplano, iCorazon, iLithar, iFragua,
            iYermo, iFerrogris, iCumbres, iEscarcha, iParamo, iPuerto, iVael, iCienaga, iBrezales;
    /** La lava del crater: su centro, radio y nivel. */
    private final double craterX, craterZ;
    private final int nivelCrater;
    /**
     * El oasis del Yermo de Arena (parte 10i; respuestas 25 y 26 del formulario de 40 preguntas: "una charca enorme estilo
     * pantano pero no muy grande", de unos 80 x 80, "con algunas palmeras" altas e inclinadas): la charca (de 1 a 3 de hondo,
     * con el borde desigual), la orilla de barro con juncos, un anillo de hierba y las palmeras; alrededor, un llano entre las
     * dunas. El nivel del agua, el del diseno en el centro menos 3.
     */
    public static final int OASIS_X = -9900, OASIS_Z = -7900;
    private final int nivelOasis;
    private final Ruido rOasis = new Ruido(9131);
    /**
     * El pantano de sangre del Paramo Carmesi (parte 10j; respuestas 31 a 33 del formulario de 40 preguntas: "aguas de sangre,
     * solo en los pantanos de sangre", "uno grande", "que haga dano, un poco"): una elipse girada con el borde desigual
     * ({@code DatosContinente.SANGRE}); el agua, roja por el color del agua de su bioma ({@code darkcraft:pantano_sangre}), a 4
     * bloques por debajo del diseno en el centro; de 1 a 3 de hondo, con islotes de barro y una orilla de lodo; alrededor, el
     * terreno baja hasta ella. El dano lo hace {@code bloques/Sangre}.
     */
    public static final double SANGRE_X = DatosContinente.SANGRE[0], SANGRE_Z = DatosContinente.SANGRE[1];
    private static final double SANGRE_A = DatosContinente.SANGRE[2], SANGRE_B = DatosContinente.SANGRE[3],
            SANGRE_COS = Math.cos(Math.toRadians(DatosContinente.SANGRE[4])), SANGRE_SIN = Math.sin(Math.toRadians(DatosContinente.SANGRE[4]));
    /** Hasta donde llega su bioma (en lo de {@link #sangre}: 1 es el borde del agua). */
    public static final double BIOMA_SANGRE_HASTA = 1.3;
    private final int nivelSangre;
    private final Ruido rSangre = new Ruido(9511);
    // el Paramo Carmesi (parte 10j): el sitio torcido, las lomas, los montes cortados y los canones
    private final Ruido rPaTuerce = new Ruido(9501), rPaLomas = new Ruido(9502), rPaMonte = new Ruido(9503),
            rPaCanon = new Ruido(9504), rPaVaria = new Ruido(9505);

    private static volatile Terreno unico;

    public static Terreno get() {
        Terreno t = unico;
        if (t == null) {
            synchronized (Terreno.class) {
                t = unico;
                if (t == null) unico = t = new Terreno(Mapa.get());
            }
        }
        return t;
    }

    public Terreno(Mapa m) {
        this.m = m;
        rios = new Lineas(m.rios, 140);
        puerto = new Puerto(m.rios.length - 1);
        lavas = new Lineas(m.lavas, 40);
        caminos = new Lineas(caminos(), 12);
        caminosLejos = new Lineas(caminos(), 120);
        int ns = 0;
        for (DatosContinente.Region r : DatosContinente.REGIONES) ns += r.semillas().length;
        sx = new double[ns];
        sz = new double[ns];
        sr = new double[ns];
        sReg = new int[ns];
        id = new int[REGIONES];
        int k = 0;
        for (int i = 0; i < REGIONES; i++) {
            DatosContinente.Region r = DatosContinente.REGIONES[i];
            relieve[i] = java.util.Arrays.asList(RELIEVES).indexOf(r.relieve());
            if (relieve[i] < 0) throw new IllegalStateException("relieve desconocido " + r.relieve());
            for (int[] s : r.semillas()) {
                sx[k] = s[0];
                sz[k] = s[1];
                sr[k] = s[2];
                sReg[k++] = i;
            }
        }
        iPrados = reg("prados");
        iHondaraiz = reg("hondaraiz");
        iEcos = reg("ecos");
        iAurelia = reg("aurelia");
        iSauceluto = reg("sauceluto");
        iCefiro = reg("cefiro");
        iAltiplano = reg("altiplano");
        iCorazon = reg("corazon");
        iLithar = reg("lithar");
        iFragua = reg("fragua");
        iYermo = reg("yermo");
        iFerrogris = reg("ferrogris");
        iCumbres = reg("cumbres");
        iEscarcha = reg("escarcha");
        iParamo = reg("paramo");
        iPuerto = reg("puerto");
        iVael = reg("vael");
        iCienaga = reg("cienaga");
        iBrezales = reg("brezales");
        // el crater: el sitio mas alto de lo que tiene lava cerca de la semilla del volcan; su nivel, algo por encima del fondo
        // el crater: un lago de lava en el centro del volcan (la semilla), un poco por encima de lo mas hondo
        int[] s = DatosContinente.REGIONES[iFragua].semillas()[0];
        craterX = s[0];
        craterZ = s[1];
        double minimo = Double.MAX_VALUE;
        for (int dz = -240; dz <= 240; dz += 8)
            for (int dx = -240; dx <= 240; dx += 8)
                if (dx * dx + dz * dz <= 240 * 240) minimo = Math.min(minimo, m.altura(s[0] + dx, s[1] + dz));
        nivelCrater = (int) Math.round(minimo + 4);
        nivelOasis = (int) Math.round(m.altura(OASIS_X, OASIS_Z)) - 3;
        nivelSangre = (int) Math.round(m.altura(SANGRE_X, SANGRE_Z)) - 4;
    }

    /**
     * Donde los caminos no hacen vaiven (parte 11g): por el medio de las puertas de la muralla de la Ciudad Portuaria (pasan
     * rectos por el paso), en los cruces de sus caminos y donde acababa el camino del Paramo antes de seguir hasta la muralla.
     */
    private static double[][] caminosFijos() {
        MuroRegion M = MuroRegion.get();
        double[] ps = M.puertas();
        double[][] f = new double[ps.length + 3][];
        for (int i = 0; i < ps.length; i++) f[i] = M.punto(ps[i]);
        f[ps.length] = new double[]{9750, -2620};
        f[ps.length + 1] = new double[]{8800, -3150};
        f[ps.length + 2] = new double[]{8400, 1600};
        return f;
    }

    /** Los caminos del diseno, suaves (Catmull-Rom) y con algo de vaiven: lineas de 4 de ancho. */
    private static Mapa.Linea[] caminos() {
        Ruido vaiven = new Ruido(9301);
        double[][] fijos = caminosFijos();
        Mapa.Linea[] out = new Mapa.Linea[DatosContinente.CAMINOS.length];
        for (int k = 0; k < out.length; k++) {
            int[] c = DatosContinente.CAMINOS[k];
            int n = c.length / 2;
            java.util.List<double[]> pts = new java.util.ArrayList<>();
            for (int i = 0; i < n - 1; i++) {
                double[] p0 = punto(c, Math.max(0, i - 1)), p1 = punto(c, i), p2 = punto(c, i + 1), p3 = punto(c, Math.min(n - 1, i + 2));
                double largo = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]);
                int pasos = Math.max(4, (int) (largo / 24));
                for (int j = 0; j < pasos; j++) {
                    double t = (double) j / pasos, t2 = t * t, t3 = t2 * t;
                    double x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                            + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3);
                    double z = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                            + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3);
                    pts.add(new double[]{x, z});
                }
            }
            pts.add(punto(c, n - 1));
            int p = pts.size();
            float[] xs = new float[p], zs = new float[p], an = new float[p], ni = new float[p];
            for (int i = 0; i < p; i++) {
                // el vaiven, de lado (perpendicular al camino)
                double[] a0 = pts.get(Math.max(0, i - 1)), a1 = pts.get(Math.min(p - 1, i + 1));
                double tx = a1[0] - a0[0], tz = a1[1] - a0[1], l = Math.max(1e-6, Math.hypot(tx, tz));
                double v = 26 * vaiven.fbm(pts.get(i)[0], pts.get(i)[1], 380, 2) * Math.min(1, Math.min(i, p - 1 - i) / 6.0);
                for (double[] q : fijos)
                    v *= Math.max(0, Math.min(1, (Math.hypot(pts.get(i)[0] - q[0], pts.get(i)[1] - q[1]) - 40) / 150));
                xs[i] = (float) (pts.get(i)[0] - tz / l * v);
                zs[i] = (float) (pts.get(i)[1] + tx / l * v);
                an[i] = 4;
            }
            out[k] = new Mapa.Linea("camino " + (k + 1), xs, zs, an, ni);
        }
        return out;
    }

    private static double[] punto(int[] c, int i) {
        return new double[]{c[2 * i], c[2 * i + 1]};
    }

    private static int reg(String nombre) {
        for (int i = 0; i < REGIONES; i++) if (DatosContinente.REGIONES[i].id().equals(nombre)) return i;
        throw new IllegalStateException("no hay region " + nombre);
    }

    public Mapa mapa() {
        return m;
    }

    // ------------------------------------------------------------------ utilidades

    static double suave(double a, double b, double x) {
        double t = (x - a) / (b - a);
        if (t <= 0) return 0;
        if (t >= 1) return 1;
        return t * t * (3 - 2 * t);
    }

    private static final Ruido CLARITOS = new Ruido(9203);

    /**
     * Los claros pequenos de los bosques espesos (Hondaraiz y Vael, parte 9k): manchas de 20 a 40 bloques sin arboles, con
     * hierba y flores. Los mira la vegetacion y la lejania (los mismos claros de cerca y de lejos). La cienaga ya no tiene
     * sus lagunas sin arboles (parte 10c: los cipreses son muy pocos y sueltos).
     */
    public static boolean claro(double x, double z, int region) {
        String id = DatosContinente.REGIONES[region].id();
        if (!id.equals("hondaraiz") && !id.equals("vael")) return false;
        return CLARITOS.fbm(x, z, 72, 2) > 0.34;
    }

    /** Los charcos de la cienaga (parte 10c): como mucho uno (de uno o dos lobulos) en cada casilla de este lado. */
    private static final int CASILLA_CHARCO = 24;

    /**
     * Los charcos de agua de verdad de la cienaga (parte 10c: "sueltos, poco hondos", pocos): en cada casilla de 24 x 24, con
     * una probabilidad que cambia despacio (zonas con muchos y zonas sin ninguno), un charco en cualquier sitio de la casilla:
     * una elipse girada de 2 a 8 bloques de radio (casi todos pequenos), a veces con un segundo lobulo, y el borde desigual.
     * Devuelve la distancia al centro medida con su forma: menos de 1 dentro (menos de 0,45, lo hondo: 2 bloques; si no, 1),
     * de 1 a 1,45 la orilla mojada; 9 si no hay ninguno cerca.
     */
    public double charco(double x, double z) {
        int bx = (int) Math.floor(x), bz = (int) Math.floor(z);
        int i0 = Math.floorDiv(bx, CASILLA_CHARCO), j0 = Math.floorDiv(bz, CASILLA_CHARCO);
        double px = bx + 0.5, pz = bz + 0.5, mejor = 9;
        for (int j = j0 - 1; j <= j0 + 1; j++)
            for (int i = i0 - 1; i <= i0 + 1; i++) {
                double t = azar(i, 54, j, 17);
                double rx = 2.5 + 6.0 * t * t * t, rz = rx * (0.5 + 0.5 * azar(i, 55, j, 17));
                double ccx = (i + 0.1 + 0.8 * azar(i, 52, j, 17)) * CASILLA_CHARCO;
                double ccz = (j + 0.1 + 0.8 * azar(i, 53, j, 17)) * CASILLA_CHARCO;
                double ext = 2.3 * rx + 0.8;
                if (Math.abs(px - ccx) > ext || Math.abs(pz - ccz) > ext) continue;
                // si la casilla tiene charco (lo de antes no gasta ruido: casi todas quedan fuera)
                double h = azar(i, 51, j, 17);
                if (h >= 0.95 || h >= 0.2 + 0.75 * suave(-0.3, 0.45, rCharco.en(i / 5.0 + 17, j / 5.0 - 9))) continue;
                double ang = Math.PI * azar(i, 56, j, 17);
                double d = elipse(px - ccx, pz - ccz, rx, rz, ang);
                // el segundo lobulo (charcos en forma de rinon o de ocho)
                if (azar(i, 57, j, 17) < 0.45) {
                    double a2 = 2 * Math.PI * azar(i, 58, j, 17), k = 0.5 + 0.3 * azar(i, 59, j, 17);
                    d = Math.min(d, elipse(px - ccx - Math.cos(a2) * rx * 0.85, pz - ccz - Math.sin(a2) * rx * 0.85, rx * k, rz * k,
                            ang + 0.8));
                }
                d *= 1 + 0.3 * rCharco.fbm(px, pz, 4.5, 2);
                if (d < mejor) mejor = d;
            }
        return mejor;
    }

    private static double elipse(double dx, double dz, double rx, double rz, double ang) {
        double ca = Math.cos(ang), sa = Math.sin(ang);
        double u = (dx * ca + dz * sa) / rx, v = (-dx * sa + dz * ca) / rz;
        return Math.sqrt(u * u + v * v);
    }

    /** Un numero de 0 a 1 que solo depende de la posicion (para lo que va bloque a bloque). */
    static double azar(int x, int y, int z, int sal) {
        long h = x * 0x9E3779B97F4A7C15L ^ (long) y * 0xC2B2AE3D27D4EB4FL ^ (long) z * 0x165667B19E3779F9L ^ sal * 0x27D4EB2F165667C5L;
        h ^= h >>> 31;
        h *= 0x7FB5D329728EA185L;
        h ^= h >>> 27;
        h *= 0x81DADEF4BC2DD44DL;
        h ^= h >>> 33;
        return (h >>> 11) * 0x1.0p-53;
    }

    // ------------------------------------------------------------------ las regiones de cada sitio

    /**
     * La region de (x, z) y el peso de cada una (como en el diseno: cada sitio es de la semilla mas cercana restando su
     * radio, con los bordes desviados; el peso baja con lo que le falta a cada una para ganar). {@code pesos} puede ser
     * null. {@code fino}: con el borde desigual bloque a bloque (para lo que se ve: la hierba, el bioma).
     */
    public int region(double x, double z, double[] pesos, boolean fino) {
        double[] d = new double[2];
        m.desvio(x, z, d);
        double wx = x + d[0], wz = z + d[1];
        if (fino) {
            wx += 14 * rBx.fbm(x, z, 36, 2);
            wz += 14 * rBz.fbm(x, z, 36, 2);
        }
        double[] P = new double[REGIONES];
        java.util.Arrays.fill(P, Double.MAX_VALUE);
        for (int k = 0; k < sx.length; k++) {
            double ex = wx - sx[k], ez = wz - sz[k];
            double v = Math.sqrt(ex * ex + ez * ez) - sr[k];
            if (v < P[sReg[k]]) P[sReg[k]] = v;
        }
        int mejor = 0;
        for (int k = 1; k < REGIONES; k++) if (P[k] < P[mejor]) mejor = k;
        if (pesos != null) {
            double suma = 0;
            for (int k = 0; k < REGIONES; k++) {
                double w = Math.exp(-(P[k] - P[mejor]) / 240.0);
                if (w < 1e-3) w = 0;
                pesos[k] = w;
                suma += w;
            }
            for (int k = 0; k < REGIONES; k++) pesos[k] /= suma;
        }
        return mejor;
    }

    /**
     * Lo lejos que esta (x, z) del borde de la region k hacia dentro (+ dentro, - fuera): la mitad de lo que le sobra frente
     * a la siguiente (como en {@link #region}, sin el borde fino); cerca del borde, la distancia (mas o menos).
     */
    double margen(double x, double z, int k) {
        double[] d = DESVIO.get();
        m.desvio(x, z, d);
        double wx = x + d[0], wz = z + d[1], mio = Double.MAX_VALUE, otro = Double.MAX_VALUE;
        for (int s = 0; s < sx.length; s++) {
            double ex = wx - sx[s], ez = wz - sz[s], v = Math.sqrt(ex * ex + ez * ez) - sr[s];
            if (sReg[s] == k) {
                if (v < mio) mio = v;
            } else if (v < otro) otro = v;
        }
        return (otro - mio) / 2;
    }

    private static final ThreadLocal<double[]> DESVIO = ThreadLocal.withInitial(() -> new double[2]);

    /** El bioma de (x, z): el de su region, el mar (lejos de la costa) o los Dientes. */
    public int bioma(double x, double z) {
        int b = m.banderas(x, z);
        if ((b & Mapa.DIENTES) != 0) return BIOMA_DIENTES;
        double costa = m.costa(x, z);
        if (costa < -40) return mar(x, z, costa, region(x, z, null, true));
        if (sangre(x, z) < BIOMA_SANGRE_HASTA) return BIOMA_SANGRE;
        return region(x, z, null, true);
    }

    /**
     * El bioma del mar (parte 10o): delante de la Ciudad Portuaria, la bahia (el agua turquesa) y, mas afuera, su mar (azul,
     * sin la bruma: los dos, para el cielo, son de la ciudad); el resto, el Mar de la Bruma.
     */
    private int mar(double x, double z, double costa, int region) {
        if (region == iPuerto && Puerto.cerca(x, z)) return costa > BAHIA_HASTA ? BIOMA_BAHIA : BIOMA_ALTAMAR;
        return BIOMA_MAR;
    }

    // ------------------------------------------------------------------ la altura

    /** Lo que se sabe de una columna. */
    public static final class Columna {
        public int x, z;
        public int region, bioma;
        public double base, alto, pendiente;
        public int yTop;
        /** El agua llega hasta agua - 1 (por encima de yTop); MIN_Y si no hay. */
        public int agua = MIN_Y;
        public boolean helada;
        /** La lava llega hasta lava - 1. */
        public int lava = MIN_Y;
        public int arriba, suelo, hondo, roca, rocaHasta, nucleo, yOscura, fondoHasta;
        /**
         * 0: la roca de la region; 1: los de los acantilados de la Ciudad Portuaria (eran los de las Gargantas de Hiel); 2: los
         * del cantil de la meseta; 3: los del Paramo; 4: los de las paredes de la Cienaga de Morvos.
         */
        public int estratos;
        public double estratoDesvio;
        /** Lo que hay encima del suelo (una capa de nieve o de ceniza) y cuantas capas. */
        public int encima, capas;
        /** Cosas para despues (la vegetacion): cuanto bosque, si es orilla, la distancia al agua. */
        public double bosque;
        public boolean orilla, cauce, camino;
        /** Si es uno de los charcos de la cienaga (parte 10c). */
        public boolean charco;
        /**
         * Los campos de la Ciudad Portuaria (parte 10z): el cultivo de la parcela ({@link Campos#NADA}: la columna no es de un
         * campo), lo que es en ella ({@link Campos#DENTRO}, {@link Campos#LINDERO} o {@link Campos#CANCELA}), la cerca del
         * lindero, si las hileras van de oeste a este, si el lindero va de norte a sur, lo lejos del lindero y de la esquina y
         * la semilla de la parcela.
         */
        public int campo, lindero, cerca;
        public boolean filasX, muroEnZ;
        public double campoBorde, campoEsquina, campoSx, campoSz;
        /** El oasis del Yermo de Arena (parte 10i): 0 nada, 1 la orilla y la hierba de alrededor, 2 el agua. */
        public int oasis;
        /**
         * El Paramo Carmesi (parte 10j): lo que la columna esta en el fondo de un canon (0 fuera, 1 en el suelo) y si esta en
         * una pared (de un canon o de un monte cortado: lleva los estratos).
         */
        public double canon;
        public boolean paredParamo;
        /** El pantano de sangre (parte 10j): lo lejos del borde del agua (0 en medio, 1 en el borde) y si es su agua. */
        public double sangreQ = 99;
        public boolean sangre;
        /** La grieta de la columna (su numero en {@link Grieta#todas}; -1 si ninguna). */
        public int gI = -1;
        /**
         * La Cienaga de Morvos amurallada (parte 10n): 0 nada; 1 el muro de montanas; 2 un pilar; 3 el talud al pie de una
         * pared. {@code repisa}: en una repisa de una pared; {@code cimaPilar}: en lo alto de un pilar.
         */
        public int morvos;
        public boolean repisa, cimaPilar;
        /**
         * Las cascadas (parte 10n): el agua cae (de pie) hasta {@code cae} (incluido; arriba, la que sale de la pared;
         * {@link Simas#SIN} si no hay: no MIN_Y, que es una altura de verdad, la del fondo del mundo); {@code fuente}: la y del
         * agujero de la pared por el que sale ({@link Simas#SIN} si no hay); {@code poza}: es de la poza del pie.
         */
        public int cae = Simas.SIN, fuente = Simas.SIN;
        public boolean poza;
        /** Los tuneles del muro (parte 10n): hueco de tunelSuelo + 1 a tunelTecho - 1 ({@link Simas#SIN}: no hay). */
        public int tunelSuelo = Simas.SIN, tunelTecho = Simas.SIN;
        /**
         * La Ciudad Portuaria (parte 10o): lo que es la columna ({@link Puerto#P_TIRA}, {@link Puerto#P_GRADA}...; 0 nada), su
         * grada (0 la tira, 1 a 5 las gradas, 6 lo alto; -1 ninguna) y lo lejos del frente (NaN si no se ha mirado).
         */
        public int puerto, grada = -1;
        public double puertoD = Double.NaN;
        /** La z del punto del frente mas cercano (NaN si no se ha mirado): dice el tramo de la costa (parte 10o). */
        public double puertoZf = Double.NaN;
        /**
         * La cueva de las Simas (parte 9f): hueca de {@code cuevaSuelo} + 1 a {@code cuevaTecho} - 1, con agua hasta
         * {@code cuevaAgua} - 1 ({@link Simas#SIN}: no hay); {@code pozo}: una de las simas (la superficie es su fondo).
         */
        public int cuevaSuelo = Simas.SIN, cuevaTecho = Simas.SIN, cuevaAgua = Simas.SIN;
        public boolean pozo;
        /**
         * La Grieta de Nevermar (parte 10g): los tramos de hueco (pares: abajo y arriba de cada uno, de arriba abajo; null si
         * no hay), lo que esta junto a una pared (de {@code paredMin} a {@code paredMax}: las capas de roca; vacio si
         * paredMin > paredMax), si la superficie ha bajado (la columna cae dentro), la superficie de antes y el sitio (a lo
         * largo, de lado y la referencia).
         */
        public int[] grieta;
        public int paredMin = Integer.MAX_VALUE, paredMax = Integer.MIN_VALUE, gSup;
        public boolean grietaBaja;
        public double gS, gD, gRef;
        /** Cada cuantos bloques es la columna (la lejania: de lejos, la grieta sin lo aspero de las paredes). */
        int pasoGrieta = 1;
        /** El agua que habria sin los rios (el mar o el nivel del lago; MIN_Y si ninguna) y la distancia a la costa (+ en tierra). */
        public int nivelAgua0 = MIN_Y;
        public double costa;
        // de trabajo
        double rioD = Double.MAX_VALUE, rioAncho, rioNivel;
        int banderas;
        final double[] pesos = new double[REGIONES];
    }

    /** La altura del suelo en (x, z) (para lo que solo necesita eso: el punto de aparicion, las estructuras...). */
    public double altura(double x, double z) {
        Columna c = new Columna();
        double s = pendienteBase(x, z);
        alturaDe(x, z, s, c);
        return c.alto;
    }

    private double pendienteBase(double x, double z) {
        double gx = (m.altura(x + 2, z) - m.altura(x - 2, z)) / 4, gz = (m.altura(x, z + 2) - m.altura(x, z - 2)) / 4;
        return Math.sqrt(gx * gx + gz * gz);
    }

    /** La altura (con el detalle, los cauces y el agua) de la columna; no decide los materiales. */
    void alturaDe(double x, double z, double sBase, Columna c) {
        c.x = (int) Math.floor(x);
        c.z = (int) Math.floor(z);
        c.rioD = Double.MAX_VALUE;
        c.rioAncho = 0;
        c.rioNivel = 0;
        c.cauce = false;
        c.orilla = false;
        double hb = m.altura(x, z);
        c.base = hb;
        c.banderas = m.banderas(x, z);
        c.costa = m.costa(x, z);
        c.region = region(x, z, c.pesos, false);
        double rug = 0, cresta = 0, wAlto = 0, wDunas = 0, wCienaga = 0, bosque = 0;
        for (int k = 0; k < REGIONES; k++) {
            double w = c.pesos[k];
            if (w == 0) continue;
            int t = relieve[k];
            rug += w * RUGOSO[t];
            cresta += w * CRESTA[t];
            if (t == MESETA || t == MESETA_ALTA || t == OTERO) wAlto += w;
            if (t == DUNAS) wDunas += w;
            if (t == CIENAGA) wCienaga += w;
            bosque += w * DatosContinente.REGIONES[k].bosque();
        }
        // los Dientes: montanas
        if ((c.banderas & Mapa.DIENTES) != 0) {
            rug = Math.max(rug, 6);
            cresta = Math.max(cresta, 40);
        }
        c.bosque = bosque;
        // el agua que hay sin los rios: el mar (todo lo que queda por debajo) y los lagos
        int lago = Mapa.lago(c.banderas);
        int w0 = MIN_Y;
        if (lago > 0) {
            DatosContinente.Lago L = DatosContinente.LAGOS[lago - 1];
            if (hb < L.nivel() + 1) w0 = L.nivel();
        }
        if (hb < MAR + 1) w0 = Math.max(w0, MAR);
        c.nivelAgua0 = w0;
        // el detalle (menos cerca del agua: las orillas y los fondos, suaves)
        double k = 1;
        if (w0 > MIN_Y) k = 0.35 + 0.65 * suave(w0 - 1, w0 + 6, hb);
        Lineas.Cerca rc = new Lineas.Cerca();
        if (rios.cerca(x, z, rc)) {
            c.rioD = rc.d;
            c.rioAncho = rc.ancho;
            // el nivel del agua: el de arriba del tramo hasta que el terreno baja (el borde de una cascada), luego sigue al
            // terreno hasta el de abajo (asi el agua cae por la pared, no en escalones por todo el tramo)
            c.rioNivel = Math.max(rc.abajo, Math.min(rc.arriba, hb - 2));
            k *= suave(rc.ancho / 2 - 2, rc.ancho / 2 + 28, rc.d);
        }
        k *= subidas(x, z);
        double s = Math.min(sBase, 1.8);
        // (parte 10h: en las dunas, lisas: casi sin el detalle de cerca)
        double liso = 1 - 0.85 * wDunas;
        double d = rug * liso * rDet.fbm(x, z, 56, 3) + cresta * liso * s * (rCr.lomos(x, z, 150, 3) - 0.4)
                + 0.7 * liso * rMic.en(x / 9.0, z / 9.0);
        // las cimas mas altas (el diseno las aplasta hacia 1.880): picos encima, para que no queden planas
        if (hb > 1400) d += suave(1400, 1800, hb) * 60 * (rCr.lomos(x + 911, z - 377, 260, 2) - 0.45);
        if (wDunas > 0) d += wDunas * duna(x, z);
        double h = hb + d * k;
        // la cienaga, un poco mas baja que en el diseno
        if (wCienaga > 0) h -= 0.7 * wCienaga;
        // el oasis del Yermo de Arena (parte 10i): un llano entre las dunas con la charca en medio
        c.oasis = 0;
        double dOasis = Math.hypot(x - OASIS_X, z - OASIS_Z);
        double bordeOasis = 0;
        if (dOasis < 160) {
            bordeOasis = bordeOasis(x, z);
            double llano = suave(bordeOasis + 22, bordeOasis + 78, dOasis);
            double hLlano = nivelOasis + 1 + 1.4 * suave(bordeOasis, bordeOasis + 34, dOasis);
            h = hLlano + (h - hLlano) * llano;
            if (dOasis < bordeOasis) {
                h = nivelOasis + 0.5 - (1 + 2.2 * Math.pow(1 - dOasis / bordeOasis, 0.7))
                        - 0.6 * rOasis.en(x / 9.0, z / 9.0);
                c.oasis = 2;
            } else if (dOasis < bordeOasis + 30) c.oasis = 1;
        }
        // y sin agua quieta tierra adentro (parte 9k): lo que quedaba por debajo del mar (las charcas) sube hasta su nivel, llano;
        // el mar de la costa (la marisma), los lagos y el rio siguen con su agua; encima van los charcos (parte 10c, abajo). Desde
        // la 10c tambien los hoyos secos (el diseno por encima del mar y el detalle por debajo): al lado de un charco, el agua se
        // saldria por ellos
        if (wCienaga > 0 && lago == 0 && w0 <= MAR && h < MAR + 0.3) h += (MAR + 0.3 - h) * wCienaga * suave(14, 40, c.costa);
        // el Paramo Carmesi (parte 10j): muy roto, con canones, montanitas y montes cortados
        c.canon = 0;
        c.paredParamo = false;
        double wParamo = c.pesos[iParamo];
        c.sangreQ = sangre(x, z);
        c.sangre = false;
        if (wParamo > 0.3) h = paramo(x, z, h, hb, wParamo, k, c);
        // el pantano de sangre: alrededor, el terreno baja hasta la orilla; dentro, el fondo con islotes
        if (c.sangreQ < 1.9) {
            double qs = c.sangreQ;
            double orilla = nivelSangre + 1.3 + 0.9 * rSangre.en(x / 23.0, z / 23.0) + 2.5 * suave(1.0, 1.6, qs);
            h += (orilla - h) * suave(1.9, 1.1, qs);
            if (qs < 1) {
                double isla = rSangre.fbm(x + 512, z - 311, 64, 3) + 0.24 * rSangre.en(x / 240.0 + 9, z / 240.0)
                        + 0.25 * suave(0.78, 1.0, qs);
                if (isla > 0.3) h = nivelSangre + 1.1 + 1.2 * suave(0.3, 0.6, isla);
                else {
                    h = nivelSangre + 0.5 - (1 + 1.4 * Math.pow(1 - qs, 0.8)) * suave(0.3, 0.12, isla)
                            - 0.5 * rSangre.en(x / 9.0, z / 9.0);
                    if (h < nivelSangre + 0.5) c.sangre = true;
                }
            }
        }
        // la Cienaga de Morvos amurallada (parte 10n): el muro de montanas de alrededor y los pilares de dentro
        c.morvos = 0;
        c.repisa = false;
        c.cimaPilar = false;
        c.poza = false;
        c.cae = Simas.SIN;
        c.fuente = Simas.SIN;
        c.tunelSuelo = c.tunelTecho = Simas.SIN;
        boolean morvos = c.pesos[iCienaga] > 0.004 && !sinMorvos;
        if (morvos) {
            Morvos.Sitio ms = SITIO_M.get();
            h = this.morvos.aplicar(x, z, h, margen(x, z, iCienaga), c.costa, c.rioD,
                    c.rioD < Double.MAX_VALUE ? c.rioAncho / 2 : 0, ms);
            c.morvos = ms.que;
            c.repisa = ms.repisa;
            c.cimaPilar = ms.cimaPilar;
        }
        // la Ciudad Portuaria (parte 10o): los acantilados, la tira del puerto, las gradas, lo alto, la darsena y el Rio de Hiel
        // (la garganta, la muesca de la cascada y el canal)
        c.puerto = Puerto.NADA;
        c.grada = -1;
        c.puertoD = Double.NaN;
        c.puertoZf = Double.NaN;
        Puerto.Sitio ps = null;
        if (c.pesos[iPuerto] > 0.004 && Puerto.cerca(x, z)) {
            ps = SITIO_PUERTO.get();
            h = this.puerto.aplicar(x, z, h, c.costa, c.pesos[iPuerto], rc.linea, c.rioD,
                    c.rioD < Double.MAX_VALUE ? c.rioAncho / 2 : 0, ps);
            c.puerto = ps.que;
            c.grada = ps.grada;
            c.puertoD = ps.d;
            c.puertoZf = ps.zf;
            if (ps.repisa) c.repisa = true;
            if (ps.mar && w0 < MAR) {
                w0 = MAR;
                c.nivelAgua0 = MAR;
            }
            if (!Double.isNaN(ps.rioNivel) && c.rioD < Double.MAX_VALUE) c.rioNivel = ps.rioNivel;
        }
        // las terrazas de los cantiles de la meseta (las de las Gargantas de Hiel se fueron con ellas en la parte 10o)
        if (wAlto > 0.02 && sBase > 0.6) {
            double f = suave(0.6, 1.4, sBase) * Math.min(1, wAlto * 2.2);
            double esc = 15 + 5 * rTer.en(x / 400.0, z / 400.0);
            double t = terraza(h + 5 * rTer.en(x / 45.0, z / 45.0), esc, 0.55);
            h += (t - h) * f * k;
        }
        // el cauce de los rios (y sus orillas, que no dejan salir el agua)
        c.cauce = false;
        if (c.rioD < Double.MAX_VALUE) {
            double mitad = c.rioAncho / 2;
            if (c.rioD < mitad) {
                double u = c.rioD / mitad;
                double hondo = c.rioNivel - 2 - Math.min(6, 1 + c.rioAncho / 14) * Math.max(0, 1 - u * u);
                if (hondo < h) h = hondo;
                c.cauce = true;
            } else if (c.rioD < mitad + 4 && w0 < c.rioNivel) {
                h = Math.max(h, c.rioNivel + 1);
            }
        }
        // la lava: el lago del crater y los rios de lava (cauces que bajan por la ladera)
        c.lava = MIN_Y;
        if ((c.banderas & Mapa.LAVA) != 0 || Math.abs(x - craterX) < 700 && Math.abs(z - craterZ) < 700) {
            double dc = Math.hypot(x - craterX, z - craterZ);
            double rad = 170 + 25 * rTer.en(x / 60.0, z / 60.0);
            if (dc < rad) {
                double fondo = nivelCrater - 2 - 6 * suave(rad, rad * 0.4, dc);
                h = Math.min(h, fondo);
                c.lava = nivelCrater;
            } else if (dc < rad + 160) {
                // las paredes del crater: suben empinadas desde la orilla de la lava hasta el borde
                h = Math.min(h, nivelCrater + 2 + (dc - rad) * 1.5 + 5 * rTer.en(x / 25.0, z / 25.0));
            }
        }
        if (c.lava == MIN_Y) {
            Lineas.Cerca lc = new Lineas.Cerca();
            if (lavas.cerca(x, z, lc) && lc.d < lc.ancho * 0.3 && lc.t > 0.08) {
                double mitad = lc.ancho * 0.3;
                h -= 2 + 2 * Math.max(0, 1 - (lc.d / mitad) * (lc.d / mitad));
                c.lava = (int) Math.round(h) + 2;
            }
        }
        c.alto = h;
        c.yTop = Math.max(MIN_Y + 1, Math.min(MAX_Y - 2, (int) Math.round(h) - 1));
        // el agua de esta columna
        int agua = MIN_Y;
        if (c.yTop + 1 < w0) agua = w0;
        if (c.oasis == 2) agua = Math.max(agua, nivelOasis + 1);
        if (c.sangre) agua = Math.max(agua, nivelSangre + 1);
        if (c.cauce && c.yTop + 1 < Math.round(c.rioNivel)) agua = Math.max(agua, (int) Math.round(c.rioNivel));
        if (c.lava > MIN_Y) {
            if (c.lava <= c.yTop + 1) c.lava = MIN_Y;
            agua = MIN_Y;
        }
        c.agua = agua;
        // los charcos de la cienaga (parte 10c): agua de verdad, de 1 o 2 de hondo, en lo bajo y llano (el suelo a la altura del
        // mar: dos tercios de la cienaga); el agua llega justo al nivel del mar, a ras del suelo de al lado, asi nunca queda mas
        // alta que el y no se sale (en lo mas alto no hay: ahi el agua quedaba hundida un bloque); lejos de la costa, del rio, de
        // los lagos y de los caminos. c.alto no cambia: la orilla sigue llana (sin piedras)
        c.charco = false;
        if (wCienaga > 0.7 && lago == 0 && agua == MIN_Y && c.lava == MIN_Y && !c.cauce
                && c.yTop == MAR - 1 && c.costa > 45 && c.rioD > c.rioAncho / 2 + 6) {
            double ch = charco(x, z);
            if (ch < 1) {
                Lineas.Cerca cc = new Lineas.Cerca();
                if (!caminos.cerca(x, z, cc) || cc.d > 4.5) {
                    c.yTop = MAR - 1 - (ch < 0.45 ? 2 : 1);
                    c.agua = MAR;
                    c.charco = true;
                }
            }
        }
        // las cascadas de la Cienaga de Morvos (parte 10n) y de la Ciudad Portuaria (parte 10o): la columna por la que cae el
        // agua (con su poza), el agujero de la pared por el que sale y la poza del pie (el agua a ras del suelo de alrededor; el
        // borde, por lo menos a esa altura)
        if (morvos && Morvos.CASCADAS.length > 0) cascadas(c, Morvos.CASCADAS, false);
        if (ps != null) {
            cascadas(c, Puerto.CASCADAS, true);
            // y la del Rio de Hiel: el agua que cae justo delante del borde de la muesca (la de arriba sigue el rio)
            if (ps.cae != Simas.SIN && c.cauce && c.cae == Simas.SIN) c.cae = ps.cae;
        }
        // los tuneles del muro (parte 10n): donde el techo quedaria muy fino, una zanja abierta
        if (morvos && Morvos.TUNELES.length > 0) {
            int[] tu = TUNEL.get();
            if (this.morvos.tunel(x, z, tu)) {
                if (c.yTop < tu[1] + 3) {
                    // (y donde el suelo de fuera queda por debajo del camino, se rellena hasta el: sin escalones)
                    if (c.agua <= c.yTop + 1) {
                        c.yTop = tu[0];
                        c.alto = tu[0] + 1;
                    }
                } else {
                    c.tunelSuelo = tu[0];
                    c.tunelTecho = tu[1];
                }
            }
        }
        // las Simas de Umbria (parte 9f): la cueva de debajo y, en las simas, la superficie baja hasta su fondo
        if (simas.cerca(x, z)) {
            Simas.Hueco hu = HUECO.get();
            simas.hueco(x, z, c.yTop, hu);
            if (hu.hundir > 0) {
                c.yTop -= hu.hundir;
                c.alto -= hu.hundir;
            }
            if (hu.pozo) {
                c.pozo = true;
                c.yTop = hu.suelo;
                c.alto = hu.suelo + 1;
                c.agua = hu.agua == Simas.SIN ? MIN_Y : hu.agua;
                c.lava = MIN_Y;
                c.cauce = false;
            } else if (hu.hay()) {
                c.cuevaSuelo = hu.suelo;
                c.cuevaTecho = hu.techo;
                c.cuevaAgua = hu.agua;
            }
        }
        // la Grieta de Nevermar (parte 10g): los tramos de hueco y, si la superficie cae dentro, baja hasta lo primero macizo
        c.grieta = null;
        c.paredMin = Integer.MAX_VALUE;
        c.paredMax = Integer.MIN_VALUE;
        c.grietaBaja = false;
        c.gI = -1;
        Grieta.Sitio gs = SITIO.get();
        for (Grieta grieta : grietas) {
            if (!grieta.cerca(x, z, gs)) continue;
            int[] pr = PARED.get();
            int[] t = grieta.tramos(gs, c.yTop, c.pasoGrieta >= 8 ? 2 : 1, c.pasoGrieta <= 1, pr);
            if (t != null || pr[0] <= pr[1]) {
                c.gI = grieta.indice;
                c.grieta = t;
                c.paredMin = pr[0];
                c.paredMax = pr[1];
                c.gSup = c.yTop;
                c.gS = gs.s;
                c.gD = gs.d;
                c.gRef = gs.ref;
                if (t != null && t[0] <= c.yTop && t[1] >= c.yTop) {
                    c.yTop = t[0] - 1;
                    c.alto = c.yTop + 1;
                    c.agua = MIN_Y;
                    c.lava = MIN_Y;
                    c.cauce = false;
                    c.charco = false;
                    c.sangre = false;
                    c.grietaBaja = true;
                }
                break;
            }
        }
    }

    /**
     * Las cascadas de una tabla (las de la Cienaga de Morvos o las de la Ciudad Portuaria; {@code puerto}: las de la ciudad)
     * en la columna: la columna del agua (con su poza o el pie en el mar), la del agujero de la fuente y la poza del pie.
     */
    private void cascadas(Columna c, int[][] tabla, boolean puerto) {
        int w = Morvos.cascada(tabla, c.x, c.z, false);
        if (w >= 0) {
            int[] cd = tabla[w];
            if (cd[5] != MIN_Y) {
                c.yTop = cd[5] - 2;
                c.alto = c.yTop + 1;
                c.agua = cd[5] + 1;
                c.poza = true;
                c.charco = false;
            } else {
                // (las que caen al mar: el pie, en el agua)
                if (c.yTop > MAR - 2) {
                    c.yTop = MAR - 2;
                    c.alto = c.yTop + 1;
                }
                c.agua = Math.max(c.agua, MAR);
            }
            c.cae = cd[4];
            c.morvos = 0;
            c.repisa = false;
            if (puerto) c.puerto = Puerto.P_MAR;
            return;
        }
        int f = Morvos.cascada(tabla, c.x, c.z, true);
        if (f >= 0) {
            c.fuente = tabla[f][4];
            // la pared de detras del agua, por lo menos hasta 4 por encima de la fuente
            if (c.yTop < c.fuente + 4) {
                c.yTop = c.fuente + 4;
                c.alto = c.yTop + 1;
                c.agua = MIN_Y;
                c.charco = false;
                if (puerto) c.puerto = Puerto.P_PARED;
                else c.morvos = Math.max(c.morvos, 1);
            }
            return;
        }
        double[] dp = POZA.get();
        int pz = Morvos.poza(tabla, c.x, c.z, dp);
        if (pz >= 0) {
            int nivel = tabla[pz][5];
            if (c.yTop <= nivel + 1) {
                if (dp[0] < Morvos.RADIO_POZA) {
                    c.yTop = nivel - (dp[0] < 1.9 ? 2 : 1);
                    c.alto = c.yTop + 1;
                    c.agua = nivel + 1;
                    c.poza = true;
                    c.charco = false;
                } else if (c.yTop < nivel) {
                    c.yTop = nivel;
                    c.alto = nivel + 1;
                    c.agua = MIN_Y;
                }
            }
        }
    }

    /** Las grietas: la de Nevermar (0) y la Herida del Paramo (1). */
    private final Grieta[] grietas = Grieta.todas();
    private static final ThreadLocal<Grieta.Sitio> SITIO = ThreadLocal.withInitial(Grieta.Sitio::new),
            SITIO_P = ThreadLocal.withInitial(Grieta.Sitio::new);
    private static final ThreadLocal<int[]> PARED = ThreadLocal.withInitial(() -> new int[2]);
    /** La Cienaga de Morvos amurallada (parte 10n). */
    final Morvos morvos = new Morvos();
    /** La Ciudad Portuaria (parte 10o): los acantilados, la tira del puerto, las gradas y el Rio de Hiel (el ultimo rio). */
    private final Puerto puerto;
    private static final ThreadLocal<Puerto.Sitio> SITIO_PUERTO = ThreadLocal.withInitial(Puerto.Sitio::new);
    /** Para las herramientas (buscar sitios fuera del juego): el terreno sin el muro ni los pilares. */
    static boolean sinMorvos;
    private static final ThreadLocal<Morvos.Sitio> SITIO_M = ThreadLocal.withInitial(Morvos.Sitio::new);
    private static final ThreadLocal<double[]> POZA = ThreadLocal.withInitial(() -> new double[1]);
    private static final ThreadLocal<int[]> TUNEL = ThreadLocal.withInitial(() -> new int[2]);

    /** Si y es hueco de la grieta en la columna (los tramos, de arriba abajo). */
    static boolean huecoGrieta(Columna c, int y) {
        int[] t = c.grieta;
        if (t == null) return false;
        for (int i = 0; i < t.length; i += 2) {
            if (y > t[i + 1]) return false;
            if (y >= t[i]) return true;
        }
        return false;
    }

    /** Lo de encima de una repisa de la grieta (o de su suelo): nieve arriba; mas abajo, escarcha y piedras; abajo del todo, roca. */
    static int repisa(Columna c, int y) {
        double h = c.gRef - y;
        double a = azar(c.x, y, c.z, 41);
        if (c.gI == 1) {
            // la Herida del Paramo: tierra y arena rojas y piedras; abajo, grava y roca oscura
            if (h < 60) return a < 0.4 ? TIERRA_ROJA : (a < 0.7 ? ARENA_ROJA : PEDREGAL);
            if (h < 160) return a < 0.35 ? ARENA_ROJA : (a < 0.7 ? GRAVA : PEDREGAL);
            return a < 0.5 ? GRAVA : (a < 0.8 ? PEDREGAL : ROCA_OSCURA);
        }
        if (h < 150) return a < 0.85 ? NIEVE : ROCA_HELADA;
        if (h < 260) return a < 0.45 ? NIEVE : (a < 0.8 ? ROCA_HELADA : GRAVA);
        if (h < 520) return a < 0.5 ? ROCA_HELADA : (a < 0.8 ? GRAVA : PEDREGAL);
        return a < 0.45 ? GRAVA : (a < 0.75 ? PEDREGAL : ROCA_OSCURA);
    }

    private final Simas simas = Simas.get();
    private static final ThreadLocal<Simas.Hueco> HUECO = ThreadLocal.withInitial(Simas.Hueco::new);

    /** El borde de la charca del oasis en la direccion de (x, z): de 33 a 47 (con lobulos). */
    double bordeOasis(double x, double z) {
        double a = Math.atan2(z - OASIS_Z, x - OASIS_X);
        return 40 + 4.5 * Math.sin(3 * a + 0.7) + 3.0 * Math.sin(5 * a + 2.1) + 2.5 * rOasis.en(Math.cos(a) * 1.7, Math.sin(a) * 1.7);
    }

    /** El nivel del agua del oasis (el agua llega hasta ahi: un bloque de agua en esa y). */
    public int nivelOasis() {
        return nivelOasis;
    }

    /**
     * Las palmeras del oasis (parte 10i): x, z, alto, lo que se inclinan (de lo alto) y hacia donde (radianes): unas doce en
     * el anillo de hierba de la orilla, inclinadas hacia el agua. Cada una, en el chunk de su pie, entre 5 y 10 de su borde
     * (asi la copa, que llega a 15 del pie, cabe en lo que puede pintar la vegetacion).
     */
    public double[][] palmeras() {
        java.util.SplittableRandom r = new java.util.SplittableRandom(0x0A515L);
        java.util.List<double[]> l = new java.util.ArrayList<>();
        int n = 12;
        for (int intento = 0; intento < 600 && l.size() < n; intento++) {
            double a = r.nextDouble() * 2 * Math.PI;
            double d = bordeOasis(OASIS_X + Math.cos(a) * 40, OASIS_Z + Math.sin(a) * 40) + 3 + r.nextDouble() * 13;
            int x = (int) Math.round(OASIS_X + Math.cos(a) * d), z = (int) Math.round(OASIS_Z + Math.sin(a) * d);
            // (el pie, entre 4 y 11 del borde de su chunk; y a 9 o mas de las otras)
            if (Math.floorMod(x, 16) < 4 || Math.floorMod(x, 16) > 11 || Math.floorMod(z, 16) < 4 || Math.floorMod(z, 16) > 11) continue;
            boolean junto = false;
            for (double[] q : l) junto |= Math.hypot(q[0] - x, q[1] - z) < 9;
            if (junto) continue;
            double alto = 16 + r.nextInt(9) + Lejanos.MAS_ALTO;
            double hacia = Math.atan2(OASIS_Z - z, OASIS_X - x) + (r.nextDouble() - 0.5) * 0.9;
            double inclina = (0.14 + 0.2 * r.nextDouble()) * alto;
            l.add(new double[]{x, z, alto, Math.min(7.5, inclina), hacia, r.nextLong()});
        }
        return l.toArray(new double[0][]);
    }

    /** Escalones: de cada {@code esc} bloques, la parte {@code llano} casi llana y el resto, pared. */
    /** Lo lejos que esta (x, z) del medio del pantano de sangre: 1 en el borde del agua (con su borde desigual). */
    public double sangre(double x, double z) {
        double dx = x - SANGRE_X, dz = z - SANGRE_Z;
        double u = (dx * SANGRE_COS + dz * SANGRE_SIN) / SANGRE_A, v = (-dx * SANGRE_SIN + dz * SANGRE_COS) / SANGRE_B;
        double r = Math.sqrt(u * u + v * v);
        if (r > 2.6) return r;
        double a = Math.atan2(v, u);
        double borde = 1 + 0.16 * Math.sin(3 * a + 1.1) + 0.09 * Math.sin(5 * a + 2.3) + 0.1 * rSangre.fbm(x, z, 170, 2);
        return r / borde;
    }

    /** Lo lejos que esta (x, z) del camino mas cercano (si hay uno a menos de 120; si no, Double.MAX_VALUE). */
    public double distanciaCamino(double x, double z) {
        Lineas.Cerca cc = new Lineas.Cerca();
        return caminosLejos.cerca(x, z, cc) ? cc.d : Double.MAX_VALUE;
    }

    /** El nivel del agua del pantano de sangre (el agua llega hasta ahi: un bloque de agua en esa y). */
    public int nivelSangre() {
        return nivelSangre;
    }

    /**
     * El Paramo Carmesi (parte 10j; respuestas 27 a 33 del formulario de 40 preguntas: "muy roto, con canones", "algunas
     * montanitas, tambien montanas que se cortan"). Sobre la altura h (hb, la del diseno; w, el peso de la region; k, el
     * detalle, menos cerca del agua): lomas redondeadas de 380 bloques (montanitas de -12 a +18); montes cortados (donde un ruido
     * pasa de 0,2 la tierra sube de 40 a 80 bloques con un borde de cantil, abombada encima); y una red de canones (donde otro
     * ruido pasa por cero: de unos 40 a 110 de ancho y de 30 a 60 de hondo, con el suelo llano a la altura del diseno menos lo
     * hondo, asi cortan los montes) y barrancos mas pequenos que bajan a ellos. Las paredes, en escalones (cantiles de 7 a 10)
     * con los estratos. Nada cerca del rio, de los caminos, de la costa, del borde de la region, del pantano de sangre ni de la
     * grieta (ahi el terreno sigue como en el diseno).
     */
    double paramo(double x, double z, double h, double hb, double w, double k, Columna c) {
        double f = suave(0.3, 0.85, w) * k;
        if (f <= 0) return h;
        // (los rios se miran hasta 140 de su orilla y los caminos lejanos hasta 120: lo de suave() llega a 1 antes)
        if (c.rioD < Double.MAX_VALUE) f *= suave(c.rioAncho / 2 + 25, c.rioAncho / 2 + 135, c.rioD);
        f *= suave(120, 420, c.costa);
        if (f <= 0) return h;
        Lineas.Cerca cc = new Lineas.Cerca();
        if (caminosLejos.cerca(x, z, cc)) f *= suave(10, 110, cc.d);
        if (f <= 0) return h;
        // el pantano de sangre y la Herida, con el terreno del diseno alrededor
        f *= suave(1.35, 2.1, c.sangreQ);
        Grieta.Sitio gp = SITIO_P.get();
        if (grietas[1].cerca(x, z, gp)) f *= suave(gp.mitad + 15, gp.mitad + 95, Math.abs(gp.d));
        if (f <= 0) return h;
        // el sitio torcido: asi los canones serpentean
        double wx = x + 150 * rPaTuerce.fbm(x + 913, z - 271, 600, 2), wz = z + 150 * rPaTuerce.fbm(x - 517, z + 833, 600, 2);
        // las montanitas
        double lomas = 26 * rPaLomas.fbm(wx, wz, 430, 3);
        // los montes cortados: la distancia (con signo, + dentro) al borde de donde un ruido pasa de 0,24; el borde, un cantil de
        // unos 14 bloques con un talud al pie; encima, abombado
        double m = rPaMonte.fbm(wx - 3001, wz + 1777, 900, 2);
        double gm = Math.hypot(rPaMonte.fbm(wx - 2999, wz + 1777, 900, 2) - m, rPaMonte.fbm(wx - 3001, wz + 1779, 900, 2) - m) / 2;
        double dm = (m - 0.24) / Math.max(gm, 1e-5) + 5 * rTer.en(x / 23.0 + 50, z / 23.0) + 2.5 * rMic.en(x / 7.0, z / 7.0 + 30);
        double altoMonte = 40 + 40 * (0.5 + 0.5 * rPaVaria.en(x / 1300.0, z / 1300.0));
        double monte = altoMonte * (0.85 * suave(-4, 10, dm) + 0.15 * suave(-28, -4, dm)) + Math.min(30, 0.09 * Math.max(0, dm));
        double paredMonte = suave(-6, -2, dm) * suave(13, 8, dm);
        double arriba = h + f * (lomas + monte);
        // los canones: la distancia a la linea donde otro ruido pasa por cero; el suelo llano (de 30 a 90 de ancho), las paredes
        // (de 12 a 26) y lo hondo (de 30 a 60); en unas zonas no hay (asi acaban en un circo, no son una red sin fin)
        double n = rPaCanon.fbm(wx, wz, 1250, 2);
        double gn = Math.hypot(rPaCanon.fbm(wx + 2, wz, 1250, 2) - n, rPaCanon.fbm(wx, wz + 2, 1250, 2) - n) / 2;
        double dc = Math.abs(n) / Math.max(gn, 1e-5);
        double mitadSuelo = 15 + 30 * (0.5 + 0.5 * rPaVaria.en(x / 900.0 + 3, z / 900.0));
        double paredAncho = 12 + 14 * (0.5 + 0.5 * rPaVaria.en(x / 600.0 - 13, z / 600.0 + 5));
        double hay = suave(-0.25, 0.2, rPaVaria.en(x / 1700.0 - 5, z / 1700.0 + 9));
        double hondo = (30 + 30 * (0.5 + 0.5 * rPaVaria.en(x / 1500.0 + 7, z / 1500.0))) * hay;
        double prof = hondo > 0.5 ? 1 - suave(mitadSuelo, mitadSuelo + paredAncho, dc) : 0;
        double suelo = hb + 0.3 * f * lomas - hondo;
        double nuevo = arriba;
        if (prof > 0 && suelo < nuevo) nuevo += (suelo - nuevo) * prof * f;
        double paredCanon = prof > 0 ? suave(mitadSuelo - 2, mitadSuelo + 3, dc) * suave(mitadSuelo + paredAncho + 3,
                mitadSuelo + paredAncho - 2, dc) * suave(4, 14, hondo) : 0;
        // los canones grandes (dos o tres que cruzan la region): de 70 a 120 de suelo, paredes de 30 a 45 y de 70 a 100 de hondo
        // (sin bajar de 72)
        double ng = rPaCanon.fbm(wx * 0.9 + 7777, wz * 0.9 - 5555, 3200, 2);
        double gg = Math.hypot(rPaCanon.fbm((wx + 2) * 0.9 + 7777, wz * 0.9 - 5555, 3200, 2) - ng,
                rPaCanon.fbm(wx * 0.9 + 7777, (wz + 2) * 0.9 - 5555, 3200, 2) - ng) / 2;
        double dg = Math.abs(ng) / Math.max(gg, 1e-5);
        double mitadG = 35 + 25 * (0.5 + 0.5 * rPaVaria.en(x / 1200.0 - 21, z / 1200.0));
        double paredG = 30 + 15 * (0.5 + 0.5 * rPaVaria.en(x / 800.0, z / 800.0 - 17));
        double profG = 1 - suave(mitadG, mitadG + paredG, dg);
        if (profG > 0) {
            double sueloG = Math.max(72, hb + 0.3 * f * lomas - (70 + 30 * (0.5 + 0.5 * rPaVaria.en(x / 2000.0 + 3, z / 2000.0 - 3))));
            if (sueloG < nuevo) nuevo += (sueloG - nuevo) * profG * f;
            prof = Math.max(prof, profG);
            paredCanon = Math.max(paredCanon, suave(mitadG - 2, mitadG + 4, dg) * suave(mitadG + paredG + 4, mitadG + paredG - 2, dg));
        }
        // las paredes en escalones: de los canones (entre el suelo y el borde) y de los montes cortados
        double pared = Math.max(paredCanon, paredMonte) * f;
        if (pared > 0.01) {
            double esc = 8 + 2.5 * rPaVaria.en(x / 300.0 + 11, z / 300.0);
            double t = terraza(nuevo + 3 * rTer.en(x / 40.0, z / 40.0), esc, 0.6);
            nuevo += (t - nuevo) * Math.min(1, pared * 1.6);
            if (pared > 0.25) c.paredParamo = true;
        }
        c.canon = prof * f * Math.max(suave(4, 14, hondo), profG);
        return nuevo;
    }

    static double terraza(double v, double esc, double llano) {
        double k = Math.floor(v / esc), f = v / esc - k;
        double g = f < llano ? f * (0.22 / llano) : 0.22 + (f - llano) / (1 - llano) * 0.78;
        return (k + g) * esc;
    }

    /**
     * Las dunas del Yermo de Arena (parte 10h: "dunas grandes"): transversales, a unos 170 bloques una de otra y de 14 a
     * 28 de alto; el viento viene del oeste-suroeste, asi que suben suaves por ese lado y caen por el otro en la cara de
     * avalancha (unos 30 grados); las crestas, sinuosas y mas altas en unos tramos que en otros; encima, dunas pequenas que
     * cruzan. Devuelve lo que se suma a la altura (de media, cero).
     */
    public double duna(double x, double z) {
        double ux = 0.94, uz = 0.34;                                   // hacia donde sopla (al este-nordeste)
        // (la onda fija: si cambiara con el sitio, lejos del centro del mundo la fase correria muchisimo y saldrian dunas de 30)
        double onda = 170;
        // (lo que se tuercen las crestas, poco: con mas, el ruido manda sobre la onda y salen anillos)
        double torcer = 0.30 * rDuna.fbm(x + 311, z - 207, 1100, 2) + 0.07 * rDuna.en(x / 190.0 + 9, z / 190.0);
        double u = (x * ux + z * uz) / onda + torcer;
        double t = u - Math.floor(u);
        double f = t < 0.76 ? Math.pow(Math.sin(t / 0.76 * Math.PI / 2), 1.6) : Math.pow(Math.cos((t - 0.76) / 0.24 * Math.PI / 2), 1.7);
        double alto = 14 + 14 * (0.5 + 0.5 * rDuna.fbm(x - 977, z + 431, 330, 2));
        double chicas = 1.5 * Math.sin(2 * Math.PI * ((x * 0.17 + z * 0.985) / 58.0 + 0.5 * rDuna.en(x / 130.0, z / 130.0)))
                * (0.4 + 0.6 * f);
        return alto * (f - 0.42) + chicas;
    }

    /** 1 lejos de las subidas a la meseta; menos encima (las rampas, lisas). */
    private double subidas(double x, double z) {
        double k = 1;
        for (DatosContinente.Subida s : DatosContinente.SUBIDAS) {
            double vx = s.x1() - s.x0(), vz = s.z1() - s.z0();
            double l2 = vx * vx + vz * vz;
            double t = Math.max(0, Math.min(1, ((x - s.x0()) * vx + (z - s.z0()) * vz) / l2));
            double d = Math.hypot(x - (s.x0() + t * vx), z - (s.z0() + t * vz));
            k = Math.min(k, suave(s.ancho() * 0.35, s.ancho() * 0.9, d));
        }
        return k;
    }

    // ------------------------------------------------------------------ un chunk entero

    /**
     * Las 16 x 16 columnas del chunk (cx, cz), en {@code out[x + 16 * z]}: la altura (con un borde de un bloque para la
     * pendiente) y lo que hay en cada una.
     */
    public void chunk(int cx, int cz, Columna[] out) {
        int x0 = cx * 16, z0 = cz * 16;
        // la altura del diseno con 2 de borde (para su pendiente), y la final con 1 (para la pendiente final)
        double[] hb = new double[20 * 20];
        for (int a = 0; a < 20; a++)
            for (int b = 0; b < 20; b++) hb[a * 20 + b] = m.altura(x0 - 2 + b, z0 - 2 + a);
        Columna[] g = new Columna[18 * 18];
        for (int a = 0; a < 18; a++)
            for (int b = 0; b < 18; b++) {
                int i = (a + 1) * 20 + (b + 1);
                double gx = (hb[i + 1] - hb[i - 1]) / 2, gz = (hb[i + 20] - hb[i - 20]) / 2;
                Columna c;
                if (a >= 1 && a <= 16 && b >= 1 && b <= 16) {
                    c = out[(b - 1) + 16 * (a - 1)];
                    if (c == null) c = out[(b - 1) + 16 * (a - 1)] = new Columna();
                } else c = new Columna();
                alturaDe(x0 - 1 + b, z0 - 1 + a, Math.sqrt(gx * gx + gz * gz), c);
                g[a * 18 + b] = c;
            }
        for (int a = 1; a <= 16; a++)
            for (int b = 1; b <= 16; b++) {
                Columna c = g[a * 18 + b];
                Columna e = g[a * 18 + b + 1], o = g[a * 18 + b - 1], s = g[(a + 1) * 18 + b], n = g[(a - 1) * 18 + b];
                double gx = (e.alto - o.alto) / 2, gz = (s.alto - n.alto) / 2;
                double pend = Math.sqrt(gx * gx + gz * gz);
                int minVecino = Math.min(Math.min(e.yTop, o.yTop), Math.min(s.yTop, n.yTop));
                materiales(c, pend, minVecino);
            }
    }

    /**
     * Una rejilla de n x n columnas separadas {@code paso} bloques (la lejania, parte 9d): {@code out[i + n * j]} es la de
     * (x0 + i * paso, z0 + j * paso). Como {@link #chunk} (con paso 1 sale lo mismo), pero la pendiente y las columnas de al
     * lado se miran a {@code paso} bloques: lo que se ve desde lejos (una ladera empinada de 64 bloques, de roca). Las
     * columnas de {@code out} tienen que venir vacias (null).
     */
    public void rejilla(int x0, int z0, int paso, int n, Columna[] out) {
        int n2 = n + 4, n1 = n + 2;
        double[] hb = new double[n2 * n2];
        for (int a = 0; a < n2; a++)
            for (int b = 0; b < n2; b++) hb[a * n2 + b] = m.altura(x0 + (b - 2) * paso, z0 + (a - 2) * paso);
        Columna[] g = new Columna[n1 * n1];
        for (int a = 0; a < n1; a++)
            for (int b = 0; b < n1; b++) {
                int i = (a + 1) * n2 + (b + 1);
                double gx = (hb[i + 1] - hb[i - 1]) / (2.0 * paso), gz = (hb[i + n2] - hb[i - n2]) / (2.0 * paso);
                Columna c;
                if (a >= 1 && a <= n && b >= 1 && b <= n) c = out[(b - 1) + n * (a - 1)] = new Columna();
                else c = new Columna();
                c.pasoGrieta = paso;
                alturaDe(x0 + (b - 1) * paso, z0 + (a - 1) * paso, Math.sqrt(gx * gx + gz * gz), c);
                g[a * n1 + b] = c;
            }
        for (int a = 1; a <= n; a++)
            for (int b = 1; b <= n; b++) {
                Columna c = g[a * n1 + b];
                Columna e = g[a * n1 + b + 1], o = g[a * n1 + b - 1], s = g[(a + 1) * n1 + b], nn = g[(a - 1) * n1 + b];
                double gx = (e.alto - o.alto) / (2.0 * paso), gz = (s.alto - nn.alto) / (2.0 * paso);
                int minVecino = Math.min(Math.min(e.yTop, o.yTop), Math.min(s.yTop, nn.yTop));
                materiales(c, Math.sqrt(gx * gx + gz * gz), minVecino);
            }
    }

    /** Una columna suelta (con su pendiente), para lo que pide una sola (la columna de las estructuras...). */
    public Columna columna(int x, int z) {
        Columna[] v = new Columna[5];
        int[][] d = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int i = 0; i < 5; i++) {
            v[i] = new Columna();
            alturaDe(x + d[i][0], z + d[i][1], pendienteBase(x + d[i][0], z + d[i][1]), v[i]);
        }
        double gx = (v[1].alto - v[2].alto) / 2, gz = (v[3].alto - v[4].alto) / 2;
        int minVecino = Math.min(Math.min(v[1].yTop, v[2].yTop), Math.min(v[3].yTop, v[4].yTop));
        materiales(v[0], Math.sqrt(gx * gx + gz * gz), minVecino);
        return v[0];
    }

    // ------------------------------------------------------------------ los materiales

    /** hierba, hierba2 (manchas), suelo, roca, roca2 (manchas), arena (playa), fondo (bajo el agua). */
    private int[] paleta(int r) {
        if (r == iPrados) return new int[]{HIERBA_VERDE, HIERBA_PALIDA, TIERRA, ROCA_GRIS, ROCA_MUSGOSA, ARENA_PALIDA, GRAVA};
        if (r == iHondaraiz) return new int[]{HIERBA_VERDE, MUSGO, TIERRA, ROCA_MUSGOSA, ROCA_GRIS, ARENA_GRIS, BARRO};
        if (r == iEcos) return new int[]{HIERBA_PALIDA, HIERBA_MARCHITA, TIERRA, ROCA_GRIS, PEDREGAL, ARENA_GRIS, GRAVA};
        if (r == iAurelia) return new int[]{HIERBA_VERDE, HIERBA_PALIDA, TIERRA, ROCA_CALIZA, ROCA_GRIS, ARENA_PALIDA, ARENA_PALIDA};
        if (r == iSauceluto) return new int[]{HIERBA_VERDE, HIERBA_PANTANO, TIERRA, ROCA_CALIZA, ROCA_MUSGOSA, ARENA_GRIS, BARRO};
        if (r == iCefiro) return new int[]{HIERBA_SALINA, HIERBA_PALIDA, ARENA_BLANCA, ROCA_MARINA, ROCA_GRIS, ARENA_BLANCA, ARENA_BLANCA};
        if (r == iAltiplano) return new int[]{HIERBA_DORADA, HIERBA_PALIDA, TIERRA, ROCA_CALIZA, ROCA_ARENISCA, ARENA_PALIDA, GRAVA};
        if (r == iCorazon) return new int[]{HIERBA_DORADA, HIERBA_DORADA, TIERRA, ROCA_CALIZA, ROCA_BLANCA, ARENA_PALIDA, GRAVA};
        if (r == iLithar) return new int[]{HIERBA_PALIDA, PEDREGAL, GRAVA, ROCA_BLANCA, ROCA_GRIS, ARENA_PALIDA, GRAVA};
        if (r == iFragua) return new int[]{CENIZA_VOLCANICA, ESCORIA, CENIZA_VOLCANICA, ESCORIA, ROCA_OSCURA, ARENA_NEGRA, ARENA_NEGRA};
        if (r == iYermo) return new int[]{ARENA_DORADA, ARENA_DORADA_LISA, ARENA_DORADA, ARENISCA_DORADA, ROCA_ARENISCA,
                ARENA_DORADA, ARENA_DORADA};
        if (r == iFerrogris) return new int[]{HIERBA_MARCHITA, PEDREGAL, GRAVA, ROCA_FERROSA, ROCA_GRIS, ARENA_GRIS, GRAVA};
        if (r == iCumbres) return new int[]{HIERBA_TUNDRA, PEDREGAL, GRAVA, ROCA_GRIS, ROCA_HELADA, ARENA_GRIS, GRAVA};
        if (r == iEscarcha) return new int[]{HIERBA_NEVADA, HIERBA_TUNDRA, TIERRA_HELADA, ROCA_HELADA, ROCA_GRIS, ARENA_GRIS, GRAVA};
        if (r == iParamo) return new int[]{HIERBA_ROJA, TIERRA_ROJA, TIERRA_ROJA, ROCA_CARMESI, ROCA_ARENISCA, ARENA_ROJA, TIERRA_ROJA};
        // (parte 10o) la Ciudad Portuaria: campos verdes y roca caliza clara
        if (r == iPuerto) return new int[]{HIERBA_VERDE, HIERBA_PALIDA, TIERRA, CALIZA_ACANTILADO, CALIZA_GRIS, ARENA_PALIDA, GRAVA};
        if (r == iVael) return new int[]{HIERBA_PENUMBRA, MUSGO, TIERRA_UMBRIA, ROCA_UMBRIA, ROCA_MUSGOSA, ARENA_GRIS, BARRO};
        if (r == iCienaga) return new int[]{HIERBA_PANTANO, LODO, BARRO, ROCA_MUSGOSA, ROCA_TOBA, BARRO, LODO};
        if (r == iBrezales) return new int[]{HIERBA_BREZAL, TURBA, TIERRA, ROCA_LIQUEN, ROCA_GRIS, ARENA_GRIS, TURBA};
        return new int[]{HIERBA_VERDE, HIERBA_PALIDA, TIERRA, ROCA_GRIS, ROCA_MUSGOSA, ARENA_PALIDA, GRAVA};
    }

    private static final int[] ESTRATOS_MESETA = {ROCA_CALIZA, ESTRATO_CREMA, ROCA_CALIZA, ROCA_ARENISCA, ESTRATO_CREMA,
            ESTRATO_OCRE, ROCA_CALIZA, ROCA_ARENISCA};
    /** Los del Paramo Carmesi (parte 10j): las paredes de los canones y de los montes cortados, de roca carmesi y roja. */
    private static final int[] ESTRATOS_PARAMO = {ROCA_CARMESI, ESTRATO_ROJO, ROCA_CARMESI, ESTRATO_OCRE, ROCA_CARMESI,
            ESTRATO_ROJO, ROCA_ARENISCA, ESTRATO_ROJO, ROCA_CARMESI, ROCA_OSCURA};

    /**
     * Los de las paredes de la Cienaga de Morvos (parte 10n): capas de caliza clara, crema y gris con bandas de roca musgosa
     * y de liquen (como las agujas de Zhangjiajie).
     */
    private static final int[] ESTRATOS_CIENAGA = {ROCA_CALIZA, ESTRATO_CREMA, ROCA_CALIZA, ROCA_LIQUEN, ROCA_CALIZA,
            ROCA_MUSGOSA, ESTRATO_CREMA, ROCA_GRIS, ROCA_CALIZA, ROCA_BLANCA, ROCA_LIQUEN, ROCA_MUSGOSA};

    /** El estrato que toca a la altura y (bandas horizontales de 4 a 9 bloques). */
    public int estrato(Columna c, int y) {
        // (parte 10o) los acantilados de la Ciudad Portuaria: la caliza clara con capas finas de pedernal, chorreras grises y
        // manchas de musgo
        if (c.estratos == 1) return acantilado(c, y);
        double v = y + c.estratoDesvio;
        int banda = (int) Math.floor(v / 6.5);
        int[] t = c.estratos == 3 ? ESTRATOS_PARAMO
                : c.estratos == 4 ? ESTRATOS_CIENAGA : ESTRATOS_MESETA;
        return t[Math.floorMod(banda * 5 + (banda >> 3), t.length)];
    }

    private final Ruido rAcant = new Ruido(9115);

    /**
     * La roca de los acantilados de la Ciudad Portuaria a la altura y (parte 10o): la caliza clara; filas finas de pedernal
     * cada 9 a 16 bloques, a trozos (de lejos, las lineas del acantilado); franjas grises por donde baja el agua (chorreras de
     * unos 3 a 6 de ancho y muy altas); y manchas de musgo de varios bloques (muchas en el acantilado verde del puerto, al sur
     * del rio, como en la imagen). Todo con ruido a lo largo de la pared (la costa va de norte a sur: {@code z + 0,4 x}) y en
     * alto: las manchas siguen de una columna a la de al lado.
     */
    int acantilado(Columna c, int y) {
        double a = c.z + 0.4 * c.x;
        double v = y + c.estratoDesvio * 1.6;
        double paso = 12.5 + 3.5 * rAcant.en(c.x / 300.0, c.z / 300.0);
        if (Math.floorMod((int) Math.floor(v), (int) Math.round(paso)) == 0
                && rAcant.en(a / 70.0 + 11.3, v / 50.0) > -0.3) return CALIZA_VETA;
        double ch = rAcant.en(a / 13.0 + 5.7, y / 160.0) + 0.3 * rAcant.en(a / 5.0 + 1.9, y / 25.0);
        if (ch > 0.8) return CALIZA_GRIS;
        double verde = Double.isNaN(c.puertoZf) ? 0 : suave(-3925, -3885, c.puertoZf) * suave(-3300, -3360, c.puertoZf);
        double mv = rAcant.en(a / 24.0 + 21.1, y / 34.0) + 0.35 * rAcant.en(a / 7.0 + 3.3, y / 9.0 + 7.7);
        if (mv > 0.74 - 0.6 * verde) return CALIZA_VERDE;
        return CALIZA_ACANTILADO;
    }

    /** Decide lo que hay en la columna (ya con su altura): la pendiente final y la cima mas baja de las de al lado. */
    void materiales(Columna c, double pend, int minVecino) {
        double x = c.x, z = c.z;
        c.pendiente = pend;
        int r = region(x, z, null, true);
        c.region = r;
        c.bioma = (c.banderas & Mapa.DIENTES) != 0 ? BIOMA_DIENTES : (c.costa < -40 ? mar(x, z, c.costa, r)
                : (c.sangreQ < BIOMA_SANGRE_HASTA ? BIOMA_SANGRE : r));
        int[] p = paleta(r);
        int yTop = c.yTop;
        double alto = c.alto;
        double par = rPar.fbm(x, z, 22, 2), par2 = rPar2.fbm(x, z, 70, 2);
        boolean dientes = (c.banderas & Mapa.DIENTES) != 0;
        c.encima = AIRE;
        c.capas = 0;
        c.helada = false;
        c.camino = false;
        c.campo = Campos.NADA;
        c.lindero = Campos.DENTRO;
        c.estratos = 0;
        c.estratoDesvio = 2.5 * rTer.en(x / 90.0, z / 90.0);
        // lo de debajo: el fondo del mundo, la roca oscura y la roca gris
        c.fondoHasta = MIN_Y + (azar(c.x, 0, c.z, 1) < 0.8 ? 1 : 0) + (azar(c.x, 1, c.z, 1) < 0.5 ? 1 : 0)
                + (azar(c.x, 2, c.z, 1) < 0.2 ? 1 : 0);
        c.yOscura = (int) Math.round(-6 + 5 * rRoca.en(x / 70.0, z / 70.0));
        c.nucleo = ROCA_GRIS;
        int grosor = 14 + (int) Math.round(10 * (0.5 + 0.5 * rRoca.en(x / 50.0 + 31, z / 50.0)));
        int expuesto = yTop - minVecino;
        int roca = (par2 > 0.35 && p[4] != p[3]) ? p[4] : p[3];
        int arriba, suelo;
        int hondo;
        boolean bajoAgua = c.agua > yTop + 1;
        boolean frio = r == iEscarcha || r == iCumbres || dientes || alto > 1150;
        // la nieve: la linea de las nieves de cada region (con ruido)
        double lineaNieve = 99999;
        if (r == iCumbres || dientes) lineaNieve = 980;
        else if (r == iFerrogris) lineaNieve = 960;
        else if (r == iEscarcha) lineaNieve = 0;
        else if (r == iLithar || r == iAltiplano || r == iPuerto || r == iParamo) lineaNieve = 1250;
        if (r != iFragua) lineaNieve = Math.min(lineaNieve, 1350);
        lineaNieve += 70 * rNieve.fbm(x, z, 300, 2);
        if (bajoAgua) {
            // el fondo: arena o grava (y el de cada region)
            int prof = c.agua - (yTop + 1);
            boolean mar = c.costa < 0 && c.nivelAgua0 == MAR;
            if (mar) arriba = prof < 4 ? p[5] : (par > 0.15 ? GRAVA : (prof > 18 ? ARENA_GRIS : p[5]));
            // (parte 10o) delante de la Ciudad Portuaria, arena blanca (el agua turquesa) con manchas de grava y de roca
            if (c.puerto == Puerto.P_MAR || mar && r == iPuerto)
                arriba = par2 > 0.42 && prof > 6 ? ROCA_MARINA : (par > 0.32 && prof > 9 ? GRAVA : ARENA_BLANCA);
            else if (c.cauce) arriba = par > 0.3 ? p[5] : (r == iCienaga ? LODO : GRAVA);
            else arriba = prof < 3 ? (par > 0 ? p[5] : p[6]) : p[6];
            if (r == iCienaga && !mar) arriba = par > 0.2 ? BARRO : LODO;
            if (c.sangre) arriba = par > 0.3 ? LODO : (par > -0.2 ? TIERRA_ROJA : BARRO);
            if (c.poza) arriba = par > 0.2 ? GRAVA : (par > -0.25 ? PEDREGAL : ROCA_MUSGOSA);
            suelo = arriba == GRAVA || arriba == ARENA_GRIS ? arriba : (arriba == LODO ? BARRO : arriba);
            hondo = 3 + (int) (2 * azar(c.x, 3, c.z, 2));
            if (frio && c.agua > MAR + 40 || Mapa.lago(c.banderas) > 0
                    && DatosContinente.LAGOS[Mapa.lago(c.banderas) - 1].helado()) c.helada = true;
            c.orilla = prof <= 1;
        } else {
            boolean playa = false;
            double wPlaya = 0;
            if (c.puerto == Puerto.NADA && c.costa < 90 && c.costa > -40 && yTop <= MAR + 2 + (int) (2 * par)) {
                // los pesos de la costa: playa o acantilado
                for (int k = 0; k < REGIONES; k++)
                    if (c.pesos[k] > 0 && !DatosContinente.REGIONES[k].costa().equals("acantilado")) wPlaya += c.pesos[k];
                playa = wPlaya > 0.35 || pend < 0.6;
            }
            boolean orillaLago = c.nivelAgua0 > MAR && yTop <= c.nivelAgua0 + 1;
            boolean orillaRio = c.rioD < c.rioAncho / 2 + 3 + 3 * (par + 1) && yTop <= c.rioNivel + 2;
            c.orilla = playa || orillaLago || orillaRio;
            if (r == iYermo && (pend > 1.25 || expuesto > 6) && pend < 2.4 && expuesto < 16) {
                // (parte 10h) en el Yermo de Arena, lo empinado de las dunas sigue siendo arena (lisa), no roca
                arriba = ARENA_DORADA_LISA;
                suelo = ARENA_DORADA_LISA;
                hondo = 6;
            } else if (pend > 1.25 || expuesto > 6) {
                // roca: las paredes y lo empinado
                arriba = roca;
                suelo = roca;
                hondo = 1;
                if (r == iCefiro && yTop < MAR + 50) arriba = suelo = ROCA_MARINA;
            } else if (playa) {
                arriba = p[5];
                suelo = p[5];
                hondo = 3 + (int) (2 * (par + 1));
            } else if (orillaRio || orillaLago) {
                arriba = par > 0.25 ? GRAVA : (r == iCienaga || r == iSauceluto || r == iHondaraiz ? BARRO : p[5]);
                if (r == iEscarcha || frio) arriba = par > 0 ? GRAVA : TIERRA_HELADA;
                suelo = arriba;
                hondo = 3;
            } else if (pend > 0.8) {
                // ladera fuerte: piedras sueltas y algo de hierba
                boolean piedra = par + 0.6 * (pend - 0.8) > 0.15;
                arriba = piedra ? (par2 > 0.2 ? roca : PEDREGAL) : p[0];
                suelo = piedra ? arriba : p[2];
                hondo = piedra ? 2 : 3;
            } else {
                // la hierba de la region con manchas de la otra (el borde de cada mancha, salpicado)
                double mancha = par2 + 0.12 * (azar(c.x, 7, c.z, 5) - 0.5);
                arriba = mancha > 0.42 ? p[1] : p[0];
                if (par > 0.66 && p[1] != p[0]) arriba = p[1];
                suelo = p[2];
                hondo = 3 + (int) Math.round(2 * (0.5 + 0.5 * par2) + (pend < 0.2 ? 1 : 0));
            }
            // casos de cada region
            if (r == iFragua) {
                double dc = Math.hypot(x - craterX, z - craterZ);
                if (dc < 520 + 40 * par) {
                    arriba = suelo = par > 0.42 ? OBSIDIANA : (par2 > 0.3 ? ROCA_LAVA : ESCORIA);
                    hondo = 2;
                } else if (pend <= 1.25 && expuesto <= 6) {
                    arriba = par > 0.45 ? ESCORIA : CENIZA_VOLCANICA;
                    suelo = CENIZA_VOLCANICA;
                    if (pend < 0.5 && rCapa.en(x / 20.0, z / 20.0) > 0.2) {
                        c.encima = CENIZA_CAPA;
                        c.capas = 1 + (int) (2 * azar(c.x, 4, c.z, 3));
                    }
                }
            } else if (r == iYermo && pend <= 1.25 && !playa) {
                // el Yermo de Arena (parte 10h): arena dorada con las ondas del viento; en las laderas empinadas de las dunas
                // (la cara de avalancha), la lisa
                arriba = pend > 0.5 + 0.08 * par ? ARENA_DORADA_LISA : ARENA_DORADA;
                suelo = ARENA_DORADA_LISA;
                hondo = 9;
            } else if (r == iParamo && c.canon > 0.55 && pend <= 1.25 && !c.orilla) {
                // (parte 10j) el suelo de los canones del Paramo: tierra y arena rojas y grava, con alguna mata de hierba
                arriba = par2 > 0.45 ? HIERBA_ROJA : (par > 0.2 ? ARENA_ROJA : (par > -0.3 ? TIERRA_ROJA : GRAVA));
                suelo = arriba == GRAVA ? GRAVA : TIERRA_ROJA;
            } else if (r == iParamo && arriba == HIERBA_ROJA && par > 0.55) {
                arriba = TIERRA_ROJA;
            } else if (r == iCienaga && arriba == HIERBA_PANTANO && par2 < -0.4) {
                arriba = TURBA;
            }
            // la Cienaga de Morvos amurallada (parte 10n): las repisas de las paredes con musgo y hierba, el talud de piedras del
            // pie y lo alto del muro y de los pilares verde (las paredes llevan sus capas: abajo, los estratos)
            if (c.morvos != 0) {
                boolean empinado = pend > 0.9 || expuesto > 4;
                if (c.repisa) {
                    arriba = par > 0.05 ? MUSGO : HIERBA_VERDE;
                    suelo = ROCA_MUSGOSA;
                    hondo = 1;
                } else if (c.morvos == 3) {
                    arriba = par2 > 0.3 ? ROCA_MUSGOSA : (par > 0.0 ? PEDREGAL : (par > -0.35 ? GRAVA : MUSGO));
                    suelo = PEDREGAL;
                    hondo = 2;
                } else if (!empinado && yTop > MAR + 24) {
                    arriba = par2 > 0.3 ? MUSGO : (par > 0.55 ? ROCA_MUSGOSA : HIERBA_VERDE);
                    suelo = TIERRA;
                    hondo = 2;
                }
            }
            // la Ciudad Portuaria (parte 10o): las repisas de los acantilados con hierba y musgo, el pie de rocas y la muesca de
            // la cascada del rio y el fondo de su garganta, de piedras, grava y musgo (la tira y las gradas, de hierba: llanas)
            if (c.puerto != Puerto.NADA) {
                if (c.repisa) {
                    arriba = par > 0.15 ? HIERBA_VERDE : (par > -0.3 ? MUSGO : CALIZA_VERDE);
                    suelo = CALIZA_ACANTILADO;
                    hondo = 1;
                } else if (c.puerto == Puerto.P_PIE) {
                    arriba = par > 0.3 ? ROCA_MARINA : (par > -0.15 ? PEDREGAL : (par2 > 0.2 ? ARENA_BLANCA : CALIZA_ACANTILADO));
                    suelo = CALIZA_ACANTILADO;
                    hondo = 2;
                } else if ((c.puerto == Puerto.P_MUESCA || c.puerto == Puerto.P_GARGANTA) && pend <= 1.25 && expuesto <= 6) {
                    arriba = par > 0.35 ? MUSGO : (par > -0.05 ? PEDREGAL : (par2 > 0 ? GRAVA : CALIZA_VERDE));
                    suelo = arriba == GRAVA ? GRAVA : CALIZA_ACANTILADO;
                    hondo = 2;
                }
            }
            // los caminos: tierra pisada con grava (piedras sueltas en las cuestas); la nieve los tapa
            if (!playa && pend < 1.25 && expuesto <= 6) {
                Lineas.Cerca cc = new Lineas.Cerca();
                if (caminos.cerca(x, z, cc) && cc.d < 2.1 + 0.9 * rTer.en(x / 7.0, z / 7.0)) {
                    double g = azar(c.x, 8, c.z, 6);
                    arriba = pend > 0.7 ? (g < 0.6 ? PEDREGAL : GRAVA) : (g < 0.22 ? GRAVA : (r == iParamo ? TIERRA_ROJA : TIERRA));
                    if (r == iFragua) arriba = g < 0.5 ? GRAVA : ARENA_NEGRA;
                    else if (r == iYermo) arriba = g < 0.3 ? GRAVA : ARENA_DORADA_LISA;
                    suelo = TIERRA;
                    c.camino = true;
                }
            }
            // (parte 10z) los campos de la Ciudad Portuaria: tierra adentro, el mosaico de parcelas de Campos (no en la ciudad, los
            // acantilados, los caminos, las orillas, lo empinado, cerca de los rios, en las obras ni junto al arbol aureo pequeno);
            // lo labrado, de tierra (asi el mosaico se ve tambien de lejos); las cercas y lo que crece los pone la vegetacion
            c.campo = Campos.NADA;
            if (r == iPuerto && !playa && !c.camino && !c.orilla && pend < 0.55 && expuesto <= 3 && (arriba == p[0] || arriba == p[1])
                    && c.pesos[iPuerto] > 0.7 && (c.puerto == Puerto.NADA || c.puerto == Puerto.P_ALTO) && yTop > MAR + 6
                    && c.rioD > c.rioAncho / 2 + 10 && !ObrasDatos.enCaja(c.x, c.z, 6) && !ArbolesAureos.get().cerca(c.x, c.z, 45)
                    && !MuroRegion.get().cerca(c.x + 0.5, c.z + 0.5, 18)) {
                Campos.Parcela q = new Campos.Parcela();
                Campos.en(c.x, c.z, q);
                // las sendas entre los campos (tierra pisada con algo de grava; sin cerca ni nada encima)
                double ds = Campos.senda(c.x + 0.5, c.z + 0.5);
                if (ds < 1.35) {
                    q.tipo = Campos.NADA;
                    arriba = azar(c.x, 13, c.z, 10) < 0.22 ? GRAVA : TIERRA;
                    suelo = TIERRA;
                }
                c.campo = q.tipo;
                c.lindero = q.tipo == Campos.NADA ? Campos.DENTRO : q.lugar;
                c.cerca = q.cerca;
                c.filasX = q.filasX;
                c.muroEnZ = q.muroEnZ;
                c.campoBorde = q.borde;
                c.campoEsquina = q.esquina;
                c.campoSx = q.sx;
                c.campoSz = q.sz;
                if (q.lugar == Campos.DENTRO) {
                    int fila = q.filasX ? Math.floorMod(c.z, 60) : Math.floorMod(c.x, 60);
                    switch (q.tipo) {
                        case Campos.TRIGO, Campos.CEBADA, Campos.LINO, Campos.FLORES -> arriba = TIERRA;
                        case Campos.HUERTA -> arriba = fila % 4 == 3 ? TIERRA_SECA : TIERRA;
                        case Campos.VINA -> arriba = fila % 3 == 1 ? TIERRA : TIERRA_SECA;
                        case Campos.ARADO -> arriba = fila % 2 == 0 ? TIERRA : TIERRA_SECA;
                        case Campos.BARBECHO -> arriba = par + 0.25 * (azar(c.x, 12, c.z, 10) - 0.5) > -0.12 ? TIERRA_SECA : TIERRA;
                        default -> { }
                    }
                    if (arriba == TIERRA || arriba == TIERRA_SECA) suelo = TIERRA;
                }
            }
            // la cienaga (parte 10c): ya no hay suelo encharcado (la lamina de agua de la parte 9k); alrededor de los charcos, la
            // orilla mojada de barro y lodo (con juncos y eneas: es orilla)
            if (r == iCienaga && !c.camino && pend < 0.5 && expuesto <= 2
                    && (arriba == HIERBA_PANTANO || arriba == LODO || arriba == BARRO || arriba == TURBA)) {
                double ch = charco(x, z);
                if (ch < 1.45 && (ch < 1.2 || azar(c.x, 9, c.z, 7) < 0.55)) {
                    arriba = par > 0.1 ? BARRO : LODO;
                    suelo = BARRO;
                    c.orilla = true;
                }
            }
            // los estratos: los acantilados de la Ciudad Portuaria, las paredes del Paramo y los cantiles de la meseta
            if (r == iPuerto && (pend > 1.2 || expuesto > 5)) c.estratos = 1;
            else if (r == iParamo && (pend > 0.9 || expuesto > 4)) c.estratos = 3;
            else if (c.morvos != 0 && c.morvos != 3 && (c.repisa || pend > 1.3 || expuesto > 5)) c.estratos = 4;
            else if ((r == iAltiplano || r == iLithar || r == iCorazon || (c.banderas & Mapa.CANTIL) != 0)
                    && alto > 120 && (pend > 0.9 || expuesto > 4) && (c.banderas & Mapa.CANTIL) != 0) c.estratos = 2;
            if (c.estratos != 0 && (arriba == roca || arriba == PEDREGAL)) arriba = estrato(c, yTop);
            // la nieve
            double sobre = alto - lineaNieve;
            if (sobre > 0) {
                if (pend > 1.25 || expuesto > 6) {
                    // lo empinado: la nieve se queda donde no es muy empinado (y mas cuanto mas arriba)
                    double queda = 0.5 * par + (2.4 - pend) + Math.min(1, sobre / 300.0) * 0.5 - 0.7;
                    if (pend < 2.6 && expuesto < 14 && queda > 0) arriba = queda > 0.35 ? NIEVE : NEVIZA;
                    else arriba = r == iEscarcha ? ROCA_HELADA : (par > 0.2 ? ROCA_HELADA : roca);
                } else if (r == iEscarcha && sobre < 99999) {
                    arriba = par2 > 0.25 ? NEVIZA : (par > 0.4 ? HIERBA_TUNDRA : HIERBA_NEVADA);
                    suelo = TIERRA_HELADA;
                } else {
                    boolean glaciar = sobre > 160 && pend < 0.35 && rNieve.en(x / 140.0, z / 140.0) > 0.15;
                    arriba = glaciar ? HIELO_GLACIAR : (sobre > 60 || par > -0.2 ? NIEVE : NEVIZA);
                    suelo = glaciar ? HIELO_GLACIAR : (sobre > 60 ? NIEVE : TIERRA_HELADA);
                    hondo = glaciar ? 7 : 3;
                }
            } else if (sobre > -60 && pend <= 1.25 && r != iEscarcha) {
                // por debajo de la linea, unas capas de nieve sobre la hierba
                double f = (sobre + 60) / 60.0;
                if (azar(c.x, 5, c.z, 4) < f) {
                    c.encima = NIEVE_CAPA;
                    c.capas = 1 + (int) (f * 2.5 * azar(c.x, 6, c.z, 4));
                }
            }
        }
        // el oasis del Yermo de Arena (parte 10i): el fondo de barro y lodo ("estilo pantano"), la orilla de barro (con juncos:
        // es orilla), un anillo de hierba verde y de pantano y, mas afuera, la hierba que se pierde en la arena
        if (c.oasis == 2) {
            arriba = par > 0.15 ? BARRO : LODO;
            suelo = BARRO;
            hondo = 3;
        } else if (c.oasis == 1) {
            double d = Math.hypot(x - OASIS_X, z - OASIS_Z) - bordeOasis(x, z);
            double borde = d + 4 * par;
            if (borde < 3.5) {
                arriba = par2 > 0.2 ? BARRO : LODO;
                suelo = BARRO;
                c.orilla = true;
            } else if (borde < 17) {
                arriba = par2 > 0.35 ? HIERBA_PANTANO : HIERBA_VERDE;
                suelo = TIERRA;
            } else if (borde < 28 && azar(c.x, 10, c.z, 8) < (28 - borde) / 11.0) {
                arriba = par2 > 0.1 ? HIERBA_VERDE : HIERBA_PALIDA;
                suelo = TIERRA;
            }
            hondo = 3;
        }
        // el pantano de sangre (parte 10j): la orilla y los islotes de barro y lodo (con juncos: es orilla) y, mas afuera, hierba
        // roja con barro
        if (!bajoAgua && c.sangreQ < 1.3) {
            double borde = c.sangreQ + 0.06 * par;
            if (borde < 1.1) {
                // (sin tanto lodo: con la luz roja del Paramo se veia negro)
                arriba = c.sangreQ < 0.97 && par2 > 0.4 ? HIERBA_ROJA : (par2 > 0.15 ? TIERRA_ROJA : (par > 0.35 ? LODO : BARRO));
                suelo = BARRO;
                hondo = 3;
                c.orilla = arriba != HIERBA_ROJA;
                c.encima = AIRE;
            } else if (azar(c.x, 11, c.z, 9) < (1.3 - borde) / 0.2) {
                arriba = par > 0.1 ? BARRO : TIERRA_ROJA;
                suelo = TIERRA_ROJA;
            }
        }
        // la Grieta de Nevermar (parte 10g): lo que ha caido dentro, una repisa (nieve, escarcha o piedras) sobre la roca
        if (c.grietaBaja) {
            arriba = repisa(c, yTop);
            suelo = arriba == NIEVE ? NIEVE : (c.gI == 1 ? ROCA_CARMESI : roca);
            hondo = 1;
            c.encima = AIRE;
            c.capas = 0;
            c.estratos = 0;
            c.camino = false;
            c.orilla = false;
        }
        c.arriba = arriba;
        c.suelo = suelo;
        c.hondo = Math.max(1, hondo);
        c.roca = roca;
        int bajo = yTop - c.hondo;
        int hastaRoca = bajo - Math.max(grosor, expuesto + 4);
        if (c.estratos != 0) hastaRoca = Math.min(hastaRoca, c.estratos == 2 ? 80 : 60);
        c.rocaHasta = Math.max(hastaRoca, c.yOscura);
    }

    /** El material de la columna a la altura y. */
    public int en(Columna c, int y) {
        if (y > c.yTop) {
            if (y < c.lava) return LAVA;
            if (y < c.agua) return c.helada && y == c.agua - 1 ? HIELO : AGUA;
            // (parte 10n) las cascadas de la Cienaga de Morvos: el agua que cae y, arriba, la que sale de la pared
            if (y <= c.cae) return y == c.cae ? AGUA : AGUA_CAE;
            if (y == c.yTop + 1 && c.encima != AIRE && c.agua <= y) return c.encima;
            return AIRE;
        }
        // (parte 10n) el agujero de la pared por el que sale el agua de una cascada
        if (y == c.fuente) return AGUA;
        // (parte 10n) los tuneles del muro de la Cienaga de Morvos: el hueco y el suelo de grava y piedras
        if (c.tunelSuelo != Simas.SIN && y >= c.tunelSuelo && y < c.tunelTecho) {
            if (y > c.tunelSuelo) return AIRE;
            double a = azar(c.x, y, c.z, 51);
            return a < 0.45 ? GRAVA : a < 0.8 ? PEDREGAL : ROCA_MUSGOSA;
        }
        // la Grieta de Nevermar (parte 10g): el hueco (con carambanos colgando de lo que sale), las repisas y las capas de roca
        if (c.grieta != null || c.paredMin <= c.paredMax) {
            if (huecoGrieta(c, y)) {
                if (c.gI == 0 && y + 1 <= c.yTop && !huecoGrieta(c, y + 1) && c.gRef - y < 650 && azar(c.x, y, c.z, 42) < 0.075)
                    return CARAMBANO;
                return AIRE;
            }
            if (y == c.yTop) return c.arriba;
            if (y >= c.paredMin && y <= c.paredMax) {
                // las repisas de verdad (con tres de hueco encima; la mitad): nieve arriba, piedras abajo; lo demas, la pared
                if (huecoGrieta(c, y + 1) && huecoGrieta(c, y + 3) && huecoGrieta(c, y + 2) && azar(c.x, y, c.z, 43) < 0.55)
                    return repisa(c, y);
                if (c.grietaBaja || y < c.gSup - 3) return grietas[c.gI].pared(c.gS, c.gRef, c.x, y, c.z);
            }
        }
        if (c.cuevaSuelo != Simas.SIN && y > c.cuevaSuelo - 3 && y < c.cuevaTecho + 3) {
            if (y > c.cuevaSuelo && y < c.cuevaTecho) return y < c.cuevaAgua ? AGUA : AIRE;
            if (y >= c.cuevaTecho) {
                // el techo: roca umbria y, a manchas (una de cada siete, mas o menos), las vetas de cristal que relucen;
                // fuera de las manchas, alguna suelta (con mas, el techo era una alfombra de rayas que brillaban)
                if (y != c.cuevaTecho) return ROCA_UMBRIA;
                double a = azar(c.x, y, c.z, 31);
                return (rCueva.fbm(c.x, c.z, 36, 2) > 0.42 ? a < 0.4 : a < 0.01) ? ROCA_CRISTAL : ROCA_UMBRIA;
            }
            if (y < c.cuevaSuelo) return ROCA_UMBRIA;
            // el suelo: bajo el agua grava; si no, musgo, tierra umbria, grava o la roca
            if (c.cuevaAgua > y + 1) return azar(c.x, y, c.z, 32) < 0.5 ? GRAVA : ARENA_GRIS;
            double v = rCueva.fbm(c.x + 311, c.z - 97, 30, 2);
            return v > 0.25 ? MUSGO : v > -0.05 ? TIERRA_UMBRIA : v > -0.3 ? GRAVA : ROCA_UMBRIA;
        }
        if (y <= c.fondoHasta) return ROCA_FONDO;
        if (y == c.yTop) return c.arriba;
        if (y > c.yTop - c.hondo) return c.suelo;
        if (y > c.rocaHasta) return c.estratos != 0 ? estrato(c, y) : c.roca;
        if (y < c.yOscura) return ROCA_OSCURA;
        return c.nucleo;
    }

    /** Lo alto que llega algo en la columna (el suelo, el agua o la lava, lo que este mas arriba). */
    public static int cima(Columna c) {
        int y = c.yTop;
        if (c.agua - 1 > y) y = c.agua - 1;
        if (c.lava - 1 > y) y = c.lava - 1;
        if (c.cae > y) y = c.cae;
        if (c.encima != AIRE && c.agua <= c.yTop + 1) y = Math.max(y, c.yTop + 1);
        return y;
    }

    /** Para la pantalla de depurar (F3). */
    public String describir(int x, int z) {
        Columna c = columna(x, z);
        return DatosContinente.REGIONES[c.region].nombre() + " | suelo " + (c.yTop + 1) + " (diseno " + Math.round(c.base)
                + ") | pendiente " + String.format(java.util.Locale.ROOT, "%.2f", c.pendiente)
                + (c.agua > MIN_Y ? " | agua " + c.agua : "") + (c.lava > MIN_Y ? " | lava " + c.lava : "")
                + " | " + MATERIALES[c.arriba];
    }
}
