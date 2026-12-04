package com.darkcraft.mapa;

import java.util.Arrays;
import java.util.SplittableRandom;
import java.util.concurrent.ConcurrentHashMap;

/**
 * La lejania (fase 2, parte 9d): lo que se ve de lejos con Distant Horizons sin tener que generar los chunks. Cada columna
 * de la lejania (de 1, 2, 4... bloques de lado: el detalle de DH) son tramos de bloques: el terreno de {@link Terreno} (el
 * mismo del juego, mirado a la escala de la columna: {@link Terreno#rejilla}), los arboles (de cerca uno a uno, como los de
 * {@code Vegetacion}; de lejos, la copa que cubriria el bosque en cada columna), los robles gigantes de Hondaraiz (en el
 * mismo sitio que los de verdad: salen de la misma semilla), las setas gigantes y el arbol aureo entero
 * ({@link ArbolAureo#tramos}).
 *
 * <p>Solo Java: el generador de DH ({@code mapa.dh.GeneradorLejano}) pasa los tramos a sus datos, y se puede probar fuera del
 * juego ({@code tools/mapa/java/ProbarTerreno lejos}). Se puede usar desde varios hilos.</p>
 */
public final class Lejanos {
    /** Los bloques de la lejania que no son del terreno (los del terreno son {@link Terreno#MATERIALES}). */
    public static final String[] EXTRA = {
            "darkcraft:hojas_roble", "darkcraft:hojas_otono", "darkcraft:hojas_ceniza", "darkcraft:hojas_pantano",
            "darkcraft:hojas_sangre", "darkcraft:hojas_pino", "darkcraft:hojas_pino_nevado", "darkcraft:hojas_sauce",
            "darkcraft:hojas_alamo", "darkcraft:hojas_penumbra", "darkcraft:hojas_anciano",
            "darkcraft:tronco_roble", "darkcraft:tronco_ceniza", "darkcraft:tronco_muerto", "darkcraft:tronco_pantano",
            "darkcraft:tronco_sangre", "darkcraft:tronco_pino", "darkcraft:tronco_sauce", "darkcraft:tronco_alamo",
            "darkcraft:tronco_penumbra", "darkcraft:tronco_petrificado", "darkcraft:corteza_anciano",
            "darkcraft:corteza_aureo", "darkcraft:hojas_aureo_copa", "darkcraft:hojas_aureo",
            "darkcraft:sombrero_seta", "darkcraft:pie_seta",
            // (parte 10i: los huesos gigantes y las palmeras del oasis del Yermo de Arena)
            "darkcraft:hueso", "darkcraft:hojas_palmera", "darkcraft:tronco_palmera",
    };
    public static final int BASE = Terreno.MATERIALES.length;
    /**
     * Lo que se suma a la altura de todos los arboles (parte 10e, 30-11-2026: "los arboles de todo el mapa, unos 3 bloques
     * mas de altitud"; tambien los gigantes de Hondaraiz). Lo usan {@code Vegetacion} (los de verdad) y la lejania.
     */
    public static final int MAS_ALTO = 3;
    /**
     * Los arboles del Paramo Carmesi (parte 10k, los de Caelid): con la tirada u de cada arbol, hasta aqui los de paraguas;
     * hasta CAELID_VIVO, los retorcidos con hojas; luego, los muertos (lo usan {@code Vegetacion} y la lejania).
     */
    public static final double CAELID_PARAGUAS = 0.13, CAELID_VIVO = 0.58;

    public static final int H_ROBLE = BASE, H_OTONO = BASE + 1, H_CENIZA = BASE + 2, H_PANTANO = BASE + 3,
            H_SANGRE = BASE + 4, H_PINO = BASE + 5, H_PINO_NEVADO = BASE + 6, H_SAUCE = BASE + 7, H_ALAMO = BASE + 8,
            H_PENUMBRA = BASE + 9, H_ANCIANO = BASE + 10, T_ROBLE = BASE + 11, T_CENIZA = BASE + 12, T_MUERTO = BASE + 13,
            T_PANTANO = BASE + 14, T_SANGRE = BASE + 15, T_PINO = BASE + 16, T_SAUCE = BASE + 17, T_ALAMO = BASE + 18,
            T_PENUMBRA = BASE + 19, T_PETRIFICADO = BASE + 20, C_ANCIANO = BASE + 21, A_CORTEZA = BASE + 22,
            A_COPA = BASE + 23, A_LUZ = BASE + 24, SETA = BASE + 25, PIE_SETA = BASE + 26, HUESO = BASE + 27,
            H_PALMERA = BASE + 28, T_PALMERA = BASE + 29;
    /** Todos: los del terreno y los de arriba, por su numero. */
    public static final String[] MATERIALES;

    /** Las obras hechas a mano (fase 3) en la lejania: de cada una, el material de la lejania de cada estado de su paleta
     *  (-1: se deja lo que haya; {@link Terreno#AIRE}: aire). */
    private static final int[][] OBRA_MAT;

    static {
        java.util.List<String> todos = new java.util.ArrayList<>(Arrays.asList(Terreno.MATERIALES));
        todos.addAll(Arrays.asList(EXTRA));
        java.util.Map<String, Integer> numero = new java.util.HashMap<>();
        for (int i = 0; i < todos.size(); i++) numero.putIfAbsent(todos.get(i), i);
        java.util.List<ObrasDatos.Obra> obras = ObrasDatos.todas();
        OBRA_MAT = new int[obras.size()][];
        for (int k = 0; k < obras.size(); k++) {
            String[] pal = obras.get(k).paleta;
            int[] m = new int[pal.length];
            for (int i = 0; i < pal.length; i++) {
                String n = lejano(pal[i]);
                if (n == null) m[i] = -1;
                else if (n.equals("minecraft:air")) m[i] = Terreno.AIRE;
                else {
                    Integer j = numero.get(n);
                    if (j == null) {
                        j = todos.size();
                        todos.add(n);
                        numero.put(n, j);
                    }
                    m[i] = j;
                }
            }
            OBRA_MAT[k] = m;
        }
        MATERIALES = todos.toArray(new String[0]);
    }

    /**
     * Lo que es en la lejania un estado de una obra: lo "#nada", nada (null); las tallas, el bloque entero de lo que mas hay
     * en la pieza (si esta medio llena; si no, aire); las escaleras, losas, muros, rampas, cornisas y arcos, su material; las
     * plantas, la hiedra, las luces, las cadenas, las rejas y lo pequeno, aire; los racimos, sus hojas; lo demas, ese bloque.
     */
    static String lejano(String estado) {
        if (estado.equals("#nada")) return null;
        int c = estado.indexOf('[');
        String b = c < 0 ? estado : estado.substring(0, c);
        if (b.equals("minecraft:air")) return b;
        int dp = b.indexOf(':');
        String ns = b.substring(0, dp + 1), id = b.substring(dp + 1);
        if (id.startsWith("talla_")) {
            int p = estado.indexOf("pieza=");
            if (p < 0) return "minecraft:air";
            int e = p + 6;
            while (e < estado.length() && Character.isDigit(estado.charAt(e))) e++;
            int pieza = Integer.parseInt(estado.substring(p + 6, e));
            byte[][] piezas = com.darkcraft.bloques.Voxeles.de(id);
            if (pieza >= piezas.length) return "minecraft:air";
            int m = com.darkcraft.bloques.Voxeles.mayoria(piezas[pieza], 0.45);
            String r = m > 0 ? com.darkcraft.bloques.Voxeles.ranuras(id)[m] : null;
            return r != null ? ns + r : "minecraft:air";
        }
        // (los barcos, parte 10w: el ancla y la luz no se ven; el casco invisible, de lejos, como la madera del casco)
        if (id.equals("barco") || id.equals("casco_luz")) return "minecraft:air";
        if (id.startsWith("casco")) return ns + "madera_negra";
        for (String pre : new String[]{"hierba_alta", "espigas", "cardo", "hiedra", "liana", "antorcha", "vela", "cadena",
                "telarana", "alfombra", "barrotes", "reja", "puerta", "candelabro", "aplique", "arana", "jaula", "brasero",
                "calavera", "monton_huesos", "estatua_", "tapiz", "estandarte", "banco", "altar", "jergon", "flores", "helecho"})
            if (id.startsWith(pre)) return "minecraft:air";
        // (los tejados lisos, parte 11b: con relleno, el muro de debajo; si no, la pizarra)
        if (id.endsWith("_tejado") || id.endsWith("_chapitel")) {
            for (String[] r : new String[][]{{"relleno=carcava", "carcava"}, {"relleno=sillar", "sillar_puerto"},
                    {"relleno=cal", "enlucido_puerto"}, {"relleno=madera", "madera_negra"}})
                if (estado.contains(r[0])) return ns + r[1];
            return ns + id.substring(0, id.lastIndexOf('_'));
        }
        for (String suf : new String[]{"_escalera", "_losa", "_muro", "_rampa", "_cornisa", "_arco"})
            if (id.endsWith(suf)) return ns + id.substring(0, id.length() - suf.length());
        if (id.startsWith("racimo_")) return ns + "hojas_" + id.substring(7);
        // (parte 12h4: la pared ilusoria, de lejos, su piedra)
        if (id.startsWith("pared_ilusoria_")) return ns + id.substring(15);
        return b;
    }

    private static final ThreadLocal<int[]> TRAMOS_OBRA = ThreadLocal.withInitial(() -> new int[2 * 4096]);

    /** Lo de las obras en la columna (x, z): encima de lo que haya (lo "#nada" deja lo de antes). */
    static void obras(double px, double pz, Tramos t) {
        int x = (int) Math.floor(px), z = (int) Math.floor(pz);
        java.util.List<ObrasDatos.Obra> obras = ObrasDatos.todas();
        for (int k = 0; k < obras.size(); k++) {
            ObrasDatos.Obra o = obras.get(k);
            if (!o.dentro(x, z)) continue;
            int[] tr = TRAMOS_OBRA.get();
            int n = o.tramos(x, z, tr);
            int y = o.y0;
            int[] mm = OBRA_MAT[k];
            for (int i = 0; i < n; i++) {
                int largo = tr[2 * i], m = mm[tr[2 * i + 1]];
                if (m >= 0) t.poner(y, y + largo - 1, m, true);
                y += largo;
            }
        }
    }

    /** Columnas por lado de una seccion de la lejania (las de Distant Horizons). */
    public static final int LADO = 64;
    /** El lado de las celdas de los arboles de cerca (uno como mucho en cada una). */
    private static final int CELDA = 5;

    // ------------------------------------------------------------------ los tramos de una columna

    /** Lo que hay en una columna: tramos [y0, y1] (los dos dentro) de abajo arriba; entre ellos, aire. */
    public static final class Tramos {
        public int n;
        public int[] y0 = new int[48], y1 = new int[48], mat = new int[48];
        private int[] b0 = new int[48], b1 = new int[48], bm = new int[48];
        private int k;

        public void limpiar() {
            n = 0;
        }

        /** Lo mas alto que hay (o MIN_Y - 1 si nada). */
        public int cima() {
            return n == 0 ? Terreno.MIN_Y - 1 : y1[n - 1];
        }

        /** Lo que hay en lo mas alto. */
        public int arriba() {
            return n == 0 ? Terreno.AIRE : mat[n - 1];
        }

        /** Encima de todo lo que hay (el terreno, de abajo arriba); junta los iguales seguidos. */
        void apilar(int a, int b, int m) {
            if (b < a) return;
            if (n > 0 && mat[n - 1] == m && y1[n - 1] == a - 1) {
                y1[n - 1] = b;
                return;
            }
            if (n == y0.length) {
                y0 = Arrays.copyOf(y0, n * 2);
                y1 = Arrays.copyOf(y1, n * 2);
                mat = Arrays.copyOf(mat, n * 2);
            }
            y0[n] = a;
            y1[n] = b;
            mat[n] = m;
            n++;
        }

        private void otro(int a, int b, int m) {
            if (b < a) return;
            if (k == b0.length) {
                b0 = Arrays.copyOf(b0, k * 2);
                b1 = Arrays.copyOf(b1, k * 2);
                bm = Arrays.copyOf(bm, k * 2);
            }
            b0[k] = a;
            b1[k] = b;
            bm[k] = m;
            k++;
        }

        /** Pone [a, b] de m: si {@code pisa}, encima de lo que haya; si no, solo en el aire (los huecos). */
        public void poner(int a, int b, int m, boolean pisa) {
            if (b < a) return;
            k = 0;
            if (pisa) {
                boolean puesto = false;
                for (int i = 0; i < n; i++) {
                    int p = y0[i], q = y1[i];
                    if (q < a) {
                        otro(p, q, mat[i]);
                        continue;
                    }
                    if (p > b) {
                        if (!puesto) {
                            otro(a, b, m);
                            puesto = true;
                        }
                        otro(p, q, mat[i]);
                        continue;
                    }
                    if (p < a) otro(p, a - 1, mat[i]);
                    if (!puesto) {
                        otro(a, b, m);
                        puesto = true;
                    }
                    if (q > b) otro(b + 1, q, mat[i]);
                }
                if (!puesto) otro(a, b, m);
            } else {
                int libre = a;          // lo primero de [a, b] que todavia no se ha mirado
                for (int i = 0; i < n; i++) {
                    int p = y0[i], q = y1[i];
                    if (p > libre && libre <= b) otro(libre, Math.min(b, p - 1), m);
                    otro(p, q, mat[i]);
                    if (q + 1 > libre) libre = q + 1;
                }
                if (libre <= b) otro(libre, b, m);
            }
            int[] t = y0;
            y0 = b0;
            b0 = t;
            t = y1;
            y1 = b1;
            b1 = t;
            t = mat;
            mat = bm;
            bm = t;
            n = k;
        }
    }

    /** Lo que sale de una seccion, columna a columna (i y j de 0 a {@link #LADO} - 1). */
    public interface Salida {
        void columna(int i, int j, Tramos t, int bioma);
    }

    // ------------------------------------------------------------------ el todo

    private final Terreno T;
    private final ArbolAureo A;
    private Huesos huesos;
    private final Ruido claros = new Ruido(9201);       // los mismos claros que Vegetacion
    /** Los gigantes de Hondaraiz y las setas de cada chunk (null = ninguno): se calculan una vez. */
    private final ConcurrentHashMap<Long, Arbol> gigantes = new ConcurrentHashMap<>(), setas = new ConcurrentHashMap<>();
    private static final Arbol NADA = new Arbol(0, 0, 0, 0, -1, -1, -1, false, 0, 0, 0, 0);

    private static volatile Lejanos unico;

    public static Lejanos get() {
        Lejanos l = unico;
        if (l == null) {
            synchronized (Lejanos.class) {
                l = unico;
                if (l == null) unico = l = new Lejanos(Terreno.get(), ArbolAureo.get());
            }
        }
        return l;
    }

    private volatile double[][] palmeras;

    /** Las palmeras del oasis del Yermo de Arena (parte 10i) en la lejania: el tronco y la copa, un disco. */
    private void palmeras(double px, double pz, int w, Tramos t) {
        if (Math.abs(px - Terreno.OASIS_X) > 110 || Math.abs(pz - Terreno.OASIS_Z) > 110) return;
        double[][] ps = palmeras;
        if (ps == null) {
            double[][] l = T.palmeras();
            ps = new double[l.length][];
            for (int i = 0; i < l.length; i++) {
                Terreno.Columna c = T.columna((int) l[i][0], (int) l[i][1]);
                ps[i] = new double[]{l[i][0], l[i][1], c.yTop + 1, l[i][2], l[i][3], l[i][4]};
            }
            palmeras = ps;
        }
        double medio = Math.max(0.6, w * 0.5);
        for (double[] p : ps) {
            double tx = p[0] + 0.5 + Math.cos(p[5]) * p[4], tz = p[1] + 0.5 + Math.sin(p[5]) * p[4];
            int y0 = (int) p[2], cy = y0 + (int) p[3];
            double dc = Math.hypot(px - tx, pz - tz);
            if (dc < 5.5 + medio) t.poner(cy - (dc < 2.5 ? 1 : 2), cy + (dc < 3 ? 1 : 0), H_PALMERA, false);
            // el tronco (recto de lejos, del pie a la copa)
            double mx = p[0] + 0.5 + Math.cos(p[5]) * p[4] * 0.35, mz = p[1] + 0.5 + Math.sin(p[5]) * p[4] * 0.35;
            if (Math.hypot(px - mx, pz - mz) < 0.8 + medio) t.poner(y0, cy - 1, T_PALMERA, true);
        }
    }

    /** Los huesos gigantes (con el terreno de esta lejania: en la prueba fuera del juego, el suyo). */
    private ArbolesAureos arbolitos;

    private ArbolesAureos arbolitos() {
        ArbolesAureos a = arbolitos;
        if (a == null) arbolitos = a = T == Terreno.get() ? ArbolesAureos.get() : new ArbolesAureos(T);
        return a;
    }

    private Rocas rocas;

    private Rocas rocas() {
        Rocas r = rocas;
        if (r == null) rocas = r = T == Terreno.get() ? Rocas.get() : new Rocas(T);
        return r;
    }

    private MuroRegion muro;

    private MuroRegion muro() {
        MuroRegion m = muro;
        if (m == null) muro = m = T == Terreno.get() ? MuroRegion.get() : new MuroRegion(T);
        return m;
    }

    private Huesos huesos() {
        Huesos h = huesos;
        if (h == null) huesos = h = T == Terreno.get() ? Huesos.get() : new Huesos(T);
        return h;
    }

    public Lejanos(Terreno t, ArbolAureo a) {
        T = t;
        A = a;
    }

    /**
     * Una seccion de la lejania: {@link #LADO} x {@link #LADO} columnas de 2^detalle bloques de lado desde la esquina
     * (x0, z0). Cada columna se mira en su centro.
     */
    public void seccion(int x0, int z0, int detalle, Salida salida) {
        int w = 1 << detalle;
        // de cerca los arboles uno a uno: hace falta el suelo de un poco mas alla del borde (las copas que entran)
        int margen = detalle == 0 ? 12 : detalle == 1 ? 6 : 0;
        int n = LADO + 2 * margen;
        int ox = x0 + w / 2 - margen * w, oz = z0 + w / 2 - margen * w;
        Terreno.Columna[] cols = new Terreno.Columna[n * n];
        T.rejilla(ox, oz, w, n, cols);
        Arbol[] celdas = null;
        int ci0 = 0, cj0 = 0, cn = 0;
        if (detalle <= 1) {
            ci0 = Math.floorDiv(x0 - 12, CELDA);
            cj0 = Math.floorDiv(z0 - 12, CELDA);
            cn = Math.floorDiv(x0 + LADO * w + 12, CELDA) - ci0 + 1;
            celdas = new Arbol[cn * cn];
            for (int cj = 0; cj < cn; cj++)
                for (int ci = 0; ci < cn; ci++) {
                    int gi = ci0 + ci, gj = cj0 + cj;
                    int tx = gi * CELDA + (int) (Terreno.azar(gi, 32, gj, 9) * CELDA);
                    int tz = gj * CELDA + (int) (Terreno.azar(gi, 33, gj, 9) * CELDA);
                    int a = Math.max(0, Math.min(n - 1, Math.round((tx - ox) / (float) w)));
                    int b = Math.max(0, Math.min(n - 1, Math.round((tz - oz) / (float) w)));
                    Terreno.Columna c = cols[b * n + a];
                    if (!sirve(c, 0.7) || Terreno.claro(tx, tz, c.region) || muro().cerca(tx, tz, 22)) continue;
                    double bosque = bosqueDe(c) * claros(tx, tz);
                    if (Terreno.azar(gi, 31, gj, 9) >= 0.68 * bosque) continue;
                    celdas[cj * cn + ci] = arbol(DatosContinente.REGIONES[c.region].id(), c, tx, tz, c.yTop + 1,
                            new SplittableRandom(gi * 73856093L ^ gj * 19349663L ^ 0x7EE5L));
                }
        }
        Tramos t = new Tramos();
        for (int j = 0; j < LADO; j++)
            for (int i = 0; i < LADO; i++) {
                Terreno.Columna c = cols[(j + margen) * n + (i + margen)];
                double px = c.x + (detalle == 0 ? 0.5 : 0), pz = c.z + (detalle == 0 ? 0.5 : 0);
                terreno(c, t);
                if (celdas != null) {
                    // las copas de los arboles de las celdas de alrededor y despues los troncos (lo de dentro de la copa)
                    int ki = Math.floorDiv((int) Math.floor(px), CELDA) - ci0, kj = Math.floorDiv((int) Math.floor(pz), CELDA) - cj0;
                    for (int pasada = 0; pasada < 2; pasada++)
                        for (int dj = -3; dj <= 3; dj++)
                            for (int di = -3; di <= 3; di++) {
                                int a = ki + di, b = kj + dj;
                                if (a < 0 || b < 0 || a >= cn || b >= cn) continue;
                                Arbol ar = celdas[b * cn + a];
                                if (ar == null) continue;
                                if (pasada == 0) copa(ar, px, pz, t);
                                else tronco(ar, c.x, c.z, w, t);
                            }
                } else bosque(c, px, pz, detalle, t);
                // los gigantes de Hondaraiz y las setas gigantes
                gigantes(c, px, pz, t);
                if (detalle <= 2) setas(c, px, pz, t);
                // el arbol aureo
                if (A.cerca(px, pz)) A.tramos(px, pz, t);
                // los arboles aureos pequenos (parte 10l)
                arbolitos().tramos(px, pz, t);
                // los huesos gigantes del Yermo de Arena (parte 10i)
                Huesos H = huesos();
                if (H.cerca(px, pz)) H.tramos(px, pz, HUESO, t);
                // las palmeras del oasis (parte 10i)
                palmeras(px, pz, w, t);
                // las piedras del Paramo Carmesi (parte 10k): de cerca (de lejos son poca cosa)
                if (detalle <= 1) {
                    int[] rk = rocas().columna((int) Math.floor(px), (int) Math.floor(pz), c.yTop);
                    if (rk != null)
                        for (int q = 0; q + 2 < rk.length; q += 3)
                            t.poner(rk[q], rk[q + 1], rk[q + 2] == 1 ? Terreno.ROCA_CARMESI : Terreno.ROCA_ARENISCA, true);
                }
                // las obras hechas a mano (fase 3)
                obras(px, pz, t);
                // la muralla de la Ciudad Portuaria (parte 11f)
                muro().tramos(px, pz, w, c, t);
                salida.columna(i, j, t, c.bioma);
            }
    }

    /** Lo que hay en la columna del terreno, de abajo arriba (lo mismo que {@link Terreno#en}, por tramos). */
    void terreno(Terreno.Columna c, Tramos t) {
        t.limpiar();
        int min = Terreno.MIN_Y;
        // por debajo de Y0 solo hay el fondo, la roca oscura y el nucleo: de una vez
        int y0 = Math.min(c.rocaHasta, c.yTop - Math.max(1, c.hondo));
        // la Grieta de Nevermar (parte 10g): sus huecos y sus paredes, bloque a bloque
        if (c.paredMin <= c.paredMax) y0 = Math.min(y0, c.paredMin - 2);
        if (c.grieta != null) y0 = Math.min(y0, c.grieta[c.grieta.length - 2] - 2);
        if (y0 >= min) {
            int f = Math.min(c.fondoHasta, y0);
            t.apilar(min, f, Terreno.ROCA_FONDO);
            int o = Math.min(c.yOscura - 1, y0);
            t.apilar(f + 1, o, Terreno.ROCA_OSCURA);
            t.apilar(Math.max(o, f) + 1, y0, c.nucleo);
        } else y0 = min - 1;
        int cima = Terreno.cima(c);
        for (int y = y0 + 1; y <= cima; y++) {
            int m = T.en(c, y);
            if (m == Terreno.AIRE || m == Terreno.CARAMBANO) continue;
            if (m == Terreno.NIEVE_CAPA) m = Terreno.NIEVE;
            else if (m == Terreno.CENIZA_CAPA) m = Terreno.CENIZA;
            t.apilar(y, y, m);
        }
    }

    private double claros(double x, double z) {
        return 0.35 + 0.65 * Terreno.suave(-0.35, 0.25, claros.fbm(x, z, 260, 2));
    }

    /** Si en la columna puede crecer un arbol (lo mismo que en {@code Vegetacion}). */
    static boolean sirve(Terreno.Columna c, double pendiente) {
        int m = c.arriba;
        return !c.grietaBaja && c.grieta == null && c.agua <= c.yTop + 1 && c.lava <= c.yTop + 1 && c.encima == Terreno.AIRE && c.pendiente < pendiente
                && (hierba(m) || m == Terreno.TIERRA || m == Terreno.PEDREGAL || m == Terreno.CENIZA
                || m == Terreno.CENIZA_VOLCANICA || m == Terreno.NIEVE || m == Terreno.NEVIZA || m == Terreno.BARRO
                || m == Terreno.LODO || m == Terreno.TURBA || m == Terreno.GRAVA || m == Terreno.ARCILLA_OCRE
                || m == Terreno.TIERRA_ROJA || Terreno.encharcado(m));
    }

    /** De cada 3 x 3 chunks de Hondaraiz, la parte que tiene su roble gigante (la misma tirada que en {@code Vegetacion}; en
     *  la parte 9k, de 0,75 a 0,45: el bosque se veia demasiado espeso; el 30-11-2026, a 0,36: "bastantes menos arboles"). */
    public static final double GIGANTES = 0.36;

    private static boolean hierba(int m) {
        return m >= Terreno.HIERBA_PALIDA && m <= Terreno.HIERBA_SALINA || m == Terreno.MUSGO || m == Terreno.TIERRA_UMBRIA;
    }

    // ------------------------------------------------------------------ los arboles

    static final int REDONDO = 0, PINO = 1, SECO = 2;

    /** Un arbol de la lejania: el tronco en (x, z) desde y; la copa de lo a hi con su radio (los pinos, un cono). */
    record Arbol(int x, int z, int y, int alto, int forma, int hojas, int tronco, boolean doble, double rh, double lo,
                 double hi, int fuste) {
        double cx() {
            return x + (doble ? 1.0 : 0.5);
        }

        double cz() {
            return z + (doble ? 1.0 : 0.5);
        }
    }

    /**
     * El bosque de la columna: el de su region; en lo alto del muro y de los pilares de la Cienaga de Morvos (parte 10n), el
     * pinar que pone {@code Vegetacion.morvos}; en la Ciudad Portuaria (parte 10o), nada fuera de lo alto.
     */
    static double bosqueDe(Terreno.Columna c) {
        // (parte 10o) en la Ciudad Portuaria, solo en lo alto (como en Vegetacion)
        if (c.puerto != Puerto.NADA && c.puerto != Puerto.P_ALTO) return 0;
        // (parte 10z) en los campos, solo en los prados (como en Vegetacion) y, mas, en los bosquetes
        if (c.campo == Campos.BOSQUE) return 0.5;
        if (c.campo != Campos.NADA && c.campo != Campos.PRADO) return 0;
        return (c.morvos == 1 || c.morvos == 2) && !c.repisa && c.yTop > Terreno.MAR + 24 ? 0.45 : c.bosque;
    }

    /** El arbol que toca en la region (las mismas especies y tamanos que en {@code Vegetacion}). */
    static Arbol arbol(String id, Terreno.Columna c, int x, int z, int y, SplittableRandom r) {
        double u = r.nextDouble();
        boolean grande = u < 0.12;
        int normal = 8 + r.nextInt(8), alto = grande ? 20 + r.nextInt(16) : normal;
        final int M = MAS_ALTO;
        // (parte 10n) en lo alto del muro y de los pilares de la Cienaga de Morvos, pinos
        if (c.morvos == 1 || c.morvos == 2) return pino(H_PINO, x, z, y, 7 + r.nextInt(9) + M);
        return switch (id) {
            case "prados" -> u < 0.7 ? redondo(H_ROBLE, T_ROBLE, x, z, y, alto + M, 1.0, 1.0)
                    : redondo(H_CENIZA, T_CENIZA, x, z, y, alto + M, 1.0, 1.0);
            case "hondaraiz" -> u < 0.25 ? redondo(H_ANCIANO, C_ANCIANO, x, z, y, (grande ? alto + 6 : alto + 2) + M, 1.0, 1.1)
                    : redondo(H_ROBLE, T_ROBLE, x, z, y, (grande ? alto + 6 : alto + 2) + M, 1.0, 1.1);
            case "ecos", "brezales" -> u < 0.5 ? seco(T_MUERTO, x, z, y, normal + M)
                    : redondo(H_ROBLE, T_ROBLE, x, z, y, normal + M, 0.9, 1.0);
            // (parte 10o) la Ciudad Portuaria: robles y fresnos sueltos por los campos
            case "puerto" -> u < 0.7 ? redondo(H_ROBLE, T_ROBLE, x, z, y, normal + 2 + M, 1.05, 1.0)
                    : redondo(H_CENIZA, T_CENIZA, x, z, y, normal + M, 1.0, 1.0);
            case "aurelia" -> c.orilla || u < 0.25 ? sauce(x, z, y, 7 + r.nextInt(5) + M)
                    : redondo(H_CENIZA, T_CENIZA, x, z, y, alto + M, 1.0, 1.0);
            case "sauceluto" -> u < 0.65 ? sauce(x, z, y, 7 + r.nextInt(6) + M) : redondo(H_ROBLE, T_ROBLE, x, z, y, normal + M, 1.0, 1.0);
            case "cefiro", "ferrogris" -> pino(c.yTop > 950 ? H_PINO_NEVADO : H_PINO, x, z, y, 10 + r.nextInt(12) + M);
            case "cumbres", "escarcha", "dientes" -> pino(H_PINO_NEVADO, x, z, y, 9 + r.nextInt(10) + M);
            case "altiplano" -> u < 0.55 ? redondo(H_ALAMO, T_ALAMO, x, z, y, 14 + r.nextInt(9) + M, 0.55, 1.6)
                    : redondo(H_OTONO, T_ROBLE, x, z, y, alto + 2 + M, 1.0, 1.0);
            case "lithar" -> seco(T_PETRIFICADO, x, z, y, 3 + r.nextInt(7) + M);
            case "fragua" -> seco(T_MUERTO, x, z, y, 6 + r.nextInt(6) + M);
            // (parte 10k: los de Caelid; de lejos, la copa rala se ve como una copa mas pequena)
            case "paramo" -> u < CAELID_PARAGUAS ? redondo(H_SANGRE, T_SANGRE, x, z, y, Math.min(alto, 24) + M, 1.5, 0.45)
                    : u < CAELID_VIVO ? redondo(H_SANGRE, T_SANGRE, x, z, y, normal + M, 0.8, 0.8)
                    : seco(T_MUERTO, x, z, y, normal + 2 + M);
            case "vael" -> redondo(H_PENUMBRA, T_PENUMBRA, x, z, y, (grande ? alto : normal + 2) + M, 1.0, 1.1);
            case "cienaga" -> cipres(x, z, y, (grande ? 22 + r.nextInt(14) : 10 + r.nextInt(6)) + M);
            default -> null;
        };
    }

    private static Arbol redondo(int hojas, int tronco, int x, int z, int y, int alto, double ancho, double estrecho) {
        double radio = Math.max(2.5, alto * 0.22 * ancho), copaAlto = Math.max(2.2, alto * 0.17 * estrecho);
        return new Arbol(x, z, y, alto, REDONDO, hojas, tronco, alto >= 18, 1.3 * radio + 0.5, y + alto * 0.45,
                y + alto + 0.3 * copaAlto, (int) Math.round(alto * 0.52));
    }

    private static Arbol sauce(int x, int z, int y, int alto) {
        double radio = Math.max(2.5, alto * 0.22 * 1.35);
        // las ramas lloronas bajan hasta casi el suelo
        return new Arbol(x, z, y, alto, REDONDO, H_SAUCE, T_SAUCE, false, 1.3 * radio + 1.0, y + alto * 0.3, y + alto + 0.6,
                (int) Math.round(alto * 0.5));
    }

    private static Arbol cipres(int x, int z, int y, int alto) {
        double radio = Math.max(4, alto * 0.38);
        return new Arbol(x, z, y, alto, REDONDO, H_PANTANO, T_PANTANO, true, 1.15 * radio, y + alto * 0.55 + 1,
                y + alto + 1.6, alto - 2);
    }

    private static Arbol pino(int hojas, int x, int z, int y, int alto) {
        return new Arbol(x, z, y, alto, PINO, hojas, T_PINO, false, Math.max(2, alto * 0.24), y + Math.max(2, alto / 4),
                y + alto + 1, alto - 1);
    }

    private static Arbol seco(int tronco, int x, int z, int y, int alto) {
        return new Arbol(x, z, y, alto, SECO, -1, tronco, false, 0, 0, 0, (int) Math.round(alto * 0.8));
    }

    /** Lo que la columna (px, pz) atraviesa de la copa (solo en el aire). */
    private static void copa(Arbol a, double px, double pz, Tramos t) {
        if (a.forma == SECO || a.hojas < 0) return;
        double d = Math.hypot(px - a.cx(), pz - a.cz());
        if (a.forma == PINO) {
            if (d > a.rh + 0.6) return;
            double alto = a.hi - 1 - a.lo;
            double sube = d < 0.7 ? a.hi - a.lo : alto * (1 - Math.max(0, d - 0.6) / a.rh);
            t.poner((int) Math.floor(a.lo), (int) Math.floor(a.lo + sube), a.hojas, false);
            return;
        }
        if (d >= a.rh) return;
        double q = Math.sqrt(1 - (d / a.rh) * (d / a.rh)), mitad = (a.hi - a.lo) / 2, centro = (a.hi + a.lo) / 2;
        t.poner((int) Math.floor(centro - mitad * q), (int) Math.floor(centro + mitad * q), a.hojas, false);
    }

    /** El tronco, si cae en la columna de la esquina (x, z) y w de lado. */
    private static void tronco(Arbol a, int x, int z, int w, Tramos t) {
        int ancho = a.doble ? 2 : 1;
        int bx = w == 1 ? x : x - w / 2, bz = w == 1 ? z : z - w / 2;      // la esquina de la columna
        if (a.x + ancho <= bx || a.x >= bx + w || a.z + ancho <= bz || a.z >= bz + w) return;
        t.poner(a.y, a.y + a.fuste, a.tronco, false);
    }

    /** De lejos: la copa que cubriria el bosque en la columna (o el suelo, si cae en un claro). */
    private void bosque(Terreno.Columna c, double px, double pz, int detalle, Tramos t) {
        if (bosqueDe(c) <= 0 || !sirve(c, 0.7) || Terreno.claro(px, pz, c.region) || muro().cerca(px, pz, 14)) return;
        double b = bosqueDe(c) * claros(px, pz);
        double cubre = 1 - Math.exp(-1.75 * b);
        if (Terreno.azar(c.x, 41 + detalle, c.z, 13) >= cubre) return;
        Arbol a = arbol(DatosContinente.REGIONES[c.region].id(), c, c.x, c.z, c.yTop + 1,
                new SplittableRandom(c.x * 73856093L ^ c.z * 19349663L ^ detalle));
        if (a == null || a.hojas < 0) return;
        t.poner((int) Math.floor(a.forma == PINO ? a.lo : (a.lo + a.hi) / 2 - (a.hi - a.lo) * 0.4), (int) Math.floor(a.hi),
                a.hojas, false);
    }

    // ------------------------------------------------------------------ los gigantes y las setas

    private static long clave(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xFFFFFFFFL);
    }

    /**
     * El roble gigante del chunk (cx, cz) si lo tiene: el mismo que pone {@code Vegetacion} (la misma semilla y las mismas
     * tiradas: uno de cada 3 x 3 chunks de Hondaraiz).
     */
    private Arbol gigante(int cx, int cz) {
        long k = clave(cx, cz);
        Arbol g = gigantes.get(k);
        if (g != null) return g == NADA ? null : g;
        g = NADA;
        if (DatosContinente.REGIONES[T.region(cx * 16 + 8, cz * 16 + 8, null, true)].id().equals("hondaraiz")) {
            SplittableRandom r = new SplittableRandom(cx * 341873128712L + cz * 132897987541L + 0x5EEDL);
            if (r.nextDouble() < GIGANTES) {
                int lx = 6 + r.nextInt(4), lz = 6 + r.nextInt(4);
                Terreno.Columna c = T.columna(cx * 16 + lx, cz * 16 + lz);
                if (sirve(c, 0.5)) {
                    int alto = 60 + r.nextInt(36) + MAS_ALTO;
                    double radio = Math.min(14, alto * 0.18);
                    int y = c.yTop + 1;
                    g = new Arbol(cx * 16 + lx, cz * 16 + lz, y, alto, REDONDO, H_ANCIANO, C_ANCIANO, false,
                            radio + 8, y + alto * 0.45, y + alto + 1, (int) (alto * 0.55));
                }
            }
        }
        gigantes.put(k, g);
        return g == NADA ? null : g;
    }

    private static final int HONDARAIZ = indice("hondaraiz");

    private static int indice(String id) {
        for (int i = 0; i < DatosContinente.REGIONES.length; i++) if (DatosContinente.REGIONES[i].id().equals(id)) return i;
        return -1;
    }

    private void gigantes(Terreno.Columna c, double px, double pz, Tramos t) {
        // lejos de Hondaraiz (su peso en la columna, casi nada) no hay gigantes que mirar
        if (HONDARAIZ < 0 || c.pesos[HONDARAIZ] < 0.01) return;
        if (gigantes.size() > 200_000) gigantes.clear();
        int kx = Math.floorDiv((int) Math.floor(px), 16), kz = Math.floorDiv((int) Math.floor(pz), 16);
        for (int a = kx - 2; a <= kx + 2; a++) {
            if (Math.floorMod(a, 3) != 1) continue;
            for (int b = kz - 2; b <= kz + 2; b++) {
                if (Math.floorMod(b, 3) != 1) continue;
                Arbol g = gigante(a, b);
                if (g == null) continue;
                copa(g, px, pz, t);
                // el tronco: redondo y gordo (y mas ancho abajo)
                double r0 = 3 + g.alto / 40.0, d = Math.hypot(px - (g.x + 0.5), pz - (g.z + 0.5));
                if (d <= r0 + 1.5) t.poner(g.y - 3, d <= r0 ? g.y + g.fuste : g.y + 2, C_ANCIANO, false);
            }
        }
    }

    /** La seta gigante del chunk (cx, cz) si la tiene (en la cienaga y alguna en Vael; no en el mismo sitio que las del juego). */
    private Arbol seta(int cx, int cz, String region) {
        long k = clave(cx, cz);
        Arbol s = setas.get(k);
        if (s != null) return s == NADA ? null : s;
        s = NADA;
        double p = region.equals("cienaga") ? 0.02 : region.equals("vael") ? 0.05 : 0;
        if (p > 0 && Terreno.azar(cx, 51, cz, 17) < p) {
            int lx = 3 + (int) (Terreno.azar(cx, 52, cz, 17) * 10), lz = 3 + (int) (Terreno.azar(cx, 53, cz, 17) * 10);
            Terreno.Columna c = T.columna(cx * 16 + lx, cz * 16 + lz);
            if (sirve(c, 0.5)) {
                int alto = 6 + (int) (Terreno.azar(cx, 54, cz, 17) * 9);
                int y = c.yTop + 1;
                s = new Arbol(cx * 16 + lx, cz * 16 + lz, y, alto, REDONDO, SETA, PIE_SETA, false, 3 + alto / 4, y + alto - 1,
                        y + alto + (3 + alto / 4) * 0.55, alto - 1);
            }
        }
        setas.put(k, s);
        return s == NADA ? null : s;
    }

    private void setas(Terreno.Columna c, double px, double pz, Tramos t) {
        String id = DatosContinente.REGIONES[c.region].id();
        if (!id.equals("cienaga") && !id.equals("vael")) return;
        if (setas.size() > 200_000) setas.clear();
        int kx = Math.floorDiv((int) Math.floor(px), 16), kz = Math.floorDiv((int) Math.floor(pz), 16);
        for (int a = kx - 1; a <= kx + 1; a++)
            for (int b = kz - 1; b <= kz + 1; b++) {
                Arbol s = seta(a, b, id);
                if (s == null) continue;
                double d = Math.hypot(px - (s.x + 0.5), pz - (s.z + 0.5)) / s.rh;
                if (d <= 1.05) t.poner((int) s.lo, (int) Math.floor(s.lo + 1 + (1 - Math.min(1, d * d)) * s.rh * 0.55), SETA, false);
                if (d * s.rh < 0.7) t.poner(s.y, s.y + s.fuste, PIE_SETA, false);
            }
    }
}
