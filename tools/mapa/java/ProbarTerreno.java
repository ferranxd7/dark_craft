import com.darkcraft.mapa.ArbolAureo;
import com.darkcraft.mapa.DatosContinente;
import com.darkcraft.mapa.DibujoMapa;
import com.darkcraft.mapa.Lejanos;
import com.darkcraft.mapa.Mapa;
import com.darkcraft.mapa.Terreno;

import javax.imageio.ImageIO;
import java.io.BufferedOutputStream;
import java.io.DataOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.Locale;

/**
 * Prueba del terreno FUERA del juego (fase 2): usa las mismas clases que el generador ({@code com.darkcraft.mapa}, solo
 * Java). Desde la raiz del repositorio:
 *
 * <pre>
 *   javac -d /tmp/pt src/main/java/com/darkcraft/mapa/{Ruido,Mapa,Lineas,Terreno,DatosContinente,DibujoMapa,ArbolAureo,Lejanos,Simas}.java tools/mapa/java/ProbarTerreno.java
 *   java -cp /tmp/pt ProbarTerreno general salida.png [pixeles_por_bloque]   el continente entero desde arriba (0,05)
 *   java -cp /tmp/pt ProbarTerreno trozo salida.png x z lado                 un trozo bloque a bloque
 *   java -cp /tmp/pt ProbarTerreno alturas salida.bin x z lado [paso]        alturas y colores (para vista_juego.py)
 *   java -cp /tmp/pt ProbarTerreno tiempo                                    lo que tarda un chunk
 *   java -cp /tmp/pt ProbarTerreno corte salida.png x z detalle secciones y0 y1  un corte de la lejania (de oeste a este por el
 *                                                                            centro de las secciones), de y0 a y1
 *   java -cp /tmp/pt ProbarTerreno silueta salida.png ancho                  el arbol aureo de lado (la silueta del cielo)
 *   java -cp /tmp/pt ProbarTerreno grieta carpeta [s]                       la Grieta de Nevermar (parte 10g): cortes de lado
 *                                                                            (cada 300 bloques, o solo en s), desde arriba y
 *                                                                            lo que tarda un chunk
 *   java -cp /tmp/pt ProbarTerreno lejos salida.bin x z detalle secciones    la lejania de DH (Lejanos): alturas y colores
 *                                                                            de lo de arriba de cada columna (vista_juego.py)
 *   java -cp /tmp/pt ProbarTerreno puerto salida.bin.gz x0 x1 z0 z1          el terreno de la Ciudad Portuaria para sus obras
 *                                                                            (parte 10p): por columna, la cima, el agua, lo que
 *                                                                            es, la grada, las banderas, d y zf (lo lee
 *                                                                            tools/estructuras/puerto.py)
 * </pre>
 */
public final class ProbarTerreno {
    static Terreno T;
    static DibujoMapa D;

    public static void main(String[] a) throws Exception {
        Locale.setDefault(Locale.ROOT);
        long t0 = System.currentTimeMillis();
        Mapa m = new Mapa(new FileInputStream("src/main/resources/darkcraft/mapa/continente.bin"));
        Mapa.usar(m);
        T = new Terreno(m);
        D = new DibujoMapa(T, "src/main/resources/assets/darkcraft/textures/block");
        System.out.println("mapa leido en " + (System.currentTimeMillis() - t0) + " ms");
        t0 = System.currentTimeMillis();
        switch (a[0]) {
            case "general" -> ImageIO.write(D.general(a.length > 2 ? Double.parseDouble(a[2]) : 0.05), "png", new File(a[1]));
            case "trozo" -> ImageIO.write(D.trozo(Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4])), "png",
                    new File(a[1]));
            case "alturas" -> alturas(a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]),
                    a.length > 5 ? Integer.parseInt(a[5]) : 1);
            case "tiempo" -> tiempo();
            case "corte" -> corte(a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]),
                    Integer.parseInt(a[5]), Integer.parseInt(a[6]), Integer.parseInt(a[7]));
            case "silueta" -> silueta(a[1], Integer.parseInt(a[2]));
            case "lejos" -> lejos(a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]),
                    Integer.parseInt(a[5]));
            case "region" -> region(a[1], Integer.parseInt(a[2]));
            case "grieta" -> grieta(a[1], a.length > 2 ? Double.parseDouble(a[2]) : -1);
            case "grieta_eje" -> {
                // el eje de la grieta cada 150 bloques (x, z y la altura de referencia), para el shader (velo/grieta.glsl)
                com.darkcraft.mapa.Grieta G = com.darkcraft.mapa.Grieta.todas()[a.length > 1 ? Integer.parseInt(a[1]) : 0];
                int n = (int) Math.ceil(G.largo() / 150.0) + 1;
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < n; i++) {
                    double[] e = G.eje(Math.min(G.largo(), i * 150.0));
                    sb.append(String.format("    vec3(%.1f, %.1f, %.1f)%s%n", e[0], e[1], e[2], i + 1 < n ? "," : ""));
                }
                System.out.print("const int VELO_GRIETA_N = " + n + ";\n" + sb);
            }
            case "muro" -> muroDatos();
            case "volumen" -> volumen(a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]),
                    Integer.parseInt(a[5]), Integer.parseInt(a[6]), Integer.parseInt(a[7]));
            case "puerto" -> puerto(a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]),
                    Integer.parseInt(a[5]));
            default -> System.out.println("?");
        }
        System.out.println(a[0] + ": " + (System.currentTimeMillis() - t0) + " ms");
    }

    /**
     * El terreno de la Ciudad Portuaria para sus obras (parte 10p; lo lee {@code tools/estructuras/puerto.py}): con gzip, x0,
     * z0, ancho y largo (int) y por cada columna (z por fuera, x por dentro) la cima y el agua (short), lo que es y la grada
     * (byte), las banderas (byte: 1 cauce, 2 cae, 4 poza, 8 fuente, 16 repisa, 32 orilla) y d y zf (float; -9999 si nada).
     */
    static void puerto(String salida, int x0, int x1, int z0, int z1) throws Exception {
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new java.util.zip.GZIPOutputStream(
                new FileOutputStream(salida)), 1 << 16))) {
            o.writeInt(x0);
            o.writeInt(z0);
            o.writeInt(x1 - x0);
            o.writeInt(z1 - z0);
            for (int z = z0; z < z1; z++)
                for (int x = x0; x < x1; x++) {
                    Terreno.Columna c = T.columna(x, z);
                    int fl = (c.cauce ? 1 : 0) | (c.cae != com.darkcraft.mapa.Simas.SIN ? 2 : 0) | (c.poza ? 4 : 0)
                            | (c.fuente != com.darkcraft.mapa.Simas.SIN ? 8 : 0)
                            | (c.repisa ? 16 : 0) | (c.orilla ? 32 : 0);
                    o.writeShort(c.yTop);
                    o.writeShort(c.agua);
                    o.writeByte(c.puerto);
                    o.writeByte(c.grada);
                    o.writeByte(fl);
                    o.writeFloat((float) (Double.isNaN(c.puertoD) ? -9999 : c.puertoD));
                    o.writeFloat((float) (Double.isNaN(c.puertoZf) ? -9999 : c.puertoZf));
                }
        }
    }

    /** Alturas (float) y colores (int RGB) de un trozo para dibujarlo en perspectiva: int n, x0, z0, paso y n*n pares. */
    static void alturas(String salida, int x0, int z0, int lado, int paso) throws Exception {
        int n = lado / paso;
        if (paso > 1) {
            // fila a fila (sin guardar las columnas: no caben)
            try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(salida), 1 << 16))) {
                o.writeInt(n);
                o.writeInt(x0);
                o.writeInt(z0);
                o.writeInt(paso);
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++) {
                        Terreno.Columna c = T.columna(x0 + j * paso, z0 + i * paso);
                        o.writeFloat(Terreno.cima(c) + 1);
                        o.writeInt(D.pixel(c, 1.0));
                    }
            }
            return;
        }
        Terreno.Columna[] todo = new Terreno.Columna[n * n];
        if (paso == 1) {
            for (int cz = Math.floorDiv(z0, 16); cz <= Math.floorDiv(z0 + n - 1, 16); cz++)
                for (int cx = Math.floorDiv(x0, 16); cx <= Math.floorDiv(x0 + n - 1, 16); cx++) {
                    Terreno.Columna[] buf = new Terreno.Columna[256];
                    T.chunk(cx, cz, buf);
                    for (int k = 0; k < 256; k++) {
                        int x = cx * 16 + (k & 15) - x0, z = cz * 16 + (k >> 4) - z0;
                        if (x >= 0 && z >= 0 && x < n && z < n) todo[z * n + x] = buf[k];
                    }
                }
        } else {
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++) todo[i * n + j] = T.columna(x0 + j * paso, z0 + i * paso);
        }
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(salida), 1 << 16))) {
            o.writeInt(n);
            o.writeInt(x0);
            o.writeInt(z0);
            o.writeInt(paso);
            for (Terreno.Columna c : todo) {
                o.writeFloat(Terreno.cima(c) + 1);
                o.writeInt(D.pixel(c, 1.0));
            }
        }
    }

    /** Lo que hay arriba en una region (una columna cada {@code paso} bloques): cuanto es agua (del rio, de un lago o del
     *  mar), suelo encharcado (parte 9k) o lo demas, y los materiales de arriba que mas salen. */
    static void region(String id, int paso) {
        int lado = DatosContinente.LADO / 2;
        long total = 0, rio = 0, lago = 0, mar = 0, charco = 0;
        java.util.Map<String, Integer> mats = new java.util.TreeMap<>();
        java.util.Map<Integer, Integer> alturas = new java.util.TreeMap<>();
        for (int z = -lado; z < lado; z += paso)
            for (int x = -lado; x < lado; x += paso) {
                Terreno.Columna c = T.columna(x, z);
                if (!DatosContinente.REGIONES[c.region].id().equals(id) || c.costa < 0) continue;
                total++;
                if (c.agua > c.yTop + 1) {
                    if (c.cauce) rio++;
                    else if (c.nivelAgua0 > Terreno.MAR) lago++;
                    else mar++;
                    continue;
                }
                if (Terreno.encharcado(c.arriba)) charco++;
                mats.merge(Terreno.MATERIALES[c.arriba], 1, Integer::sum);
                alturas.merge(Math.min(c.yTop, Terreno.MAR + 12), 1, Integer::sum);
            }
        System.out.printf("%s: %d columnas | rio %.1f%% | lago %.1f%% | mar %.1f%% | encharcado %.1f%%%n", id, total,
                100.0 * rio / total, 100.0 * lago / total, 100.0 * mar / total, 100.0 * charco / total);
        final long tot = Math.max(1, total);
        mats.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(12)
                .forEach(e -> System.out.printf("  %-40s %5.1f%%%n", e.getKey(), 100.0 * e.getValue() / tot));
        // la altura de lo seco (lo de arriba del todo: esa o mas)
        System.out.print("  seco por alturas (yTop):");
        alturas.forEach((y, n) -> System.out.printf(" %d:%.1f%%", y, 100.0 * n / tot));
        System.out.println();
    }

    static void tiempo() {
        int[][] sitios = {{-7600, 7600}, {2600, -7400}, {-6000, -7600}, {7600, -3600}, {-4600, -2200}, {7400, 6800}};
        for (int[] s : sitios) {
            int cx = s[0] >> 4, cz = s[1] >> 4;
            Terreno.Columna[] buf = new Terreno.Columna[256];
            for (int k = 0; k < 5; k++) T.chunk(cx + k, cz, buf);
            long t0 = System.nanoTime();
            int n = 40;
            for (int k = 0; k < n; k++) T.chunk(cx + 10 + k, cz + 3, buf);
            System.out.printf("%s: %.2f ms por chunk%n", T.describir(s[0], s[1]), (System.nanoTime() - t0) / 1e6 / n);
        }
    }

    /** Secciones x secciones de la lejania desde la esquina (x0, z0): lo de arriba de cada columna (y lo que tarda). */
    static void lejos(String salida, int x0, int z0, int detalle, int secciones) throws Exception {
        Mapa.usar(T.mapa());
        Lejanos L = new Lejanos(T, new ArbolAureo(T.mapa()));
        int[] color = new int[Lejanos.MATERIALES.length];
        for (int i = 0; i < color.length; i++)
            color[i] = i < Lejanos.BASE ? D.color(i) : DibujoMapa.colorDe(Lejanos.MATERIALES[i], "src/main/resources/assets/darkcraft/textures/block");
        int lado = Lejanos.LADO * secciones, w = 1 << detalle;
        float[] alto = new float[lado * lado];
        int[] col = new int[lado * lado];
        long[] tramos = new long[1];
        int[] max = new int[1];
        long t0 = System.nanoTime();
        for (int sj = 0; sj < secciones; sj++)
            for (int si = 0; si < secciones; si++) {
                int bx = si * Lejanos.LADO, bz = sj * Lejanos.LADO;
                L.seccion(x0 + bx * w, z0 + bz * w, detalle, (i, j, t, bioma) -> {
                    // los tramos tienen que ir de abajo arriba sin pisarse
                    for (int k = 0; k < t.n; k++) {
                        if (t.y1[k] < t.y0[k] || (k > 0 && t.y0[k] <= t.y1[k - 1]))
                            throw new IllegalStateException("tramos mal en " + i + "," + j + ": " + k);
                    }
                    if (t.y0[0] != Terreno.MIN_Y) throw new IllegalStateException("no empieza abajo");
                    tramos[0] += t.n;
                    max[0] = Math.max(max[0], t.n);
                    alto[(bz + j) * lado + bx + i] = t.cima() + 1;
                    col[(bz + j) * lado + bx + i] = color[t.arriba()];
                });
            }
        double ms = (System.nanoTime() - t0) / 1e6;
        System.out.printf("lejos: %d secciones de detalle %d en %.0f ms (%.1f ms cada una); %.1f tramos por columna (max %d)%n",
                secciones * secciones, detalle, ms, ms / (secciones * secciones), tramos[0] / (double) (lado * lado), max[0]);
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(salida), 1 << 16))) {
            o.writeInt(lado);
            o.writeInt(x0);
            o.writeInt(z0);
            o.writeInt(w);
            for (int k = 0; k < lado * lado; k++) {
                o.writeFloat(alto[k]);
                o.writeInt(col[k]);
            }
        }
    }

    /** Un corte vertical de la lejania por el centro (en z) de una fila de secciones: cada columna con sus tramos. */
    static void corte(String salida, int x0, int z0, int detalle, int secciones, int ya, int yb) throws Exception {
        Mapa.usar(T.mapa());
        Lejanos L = new Lejanos(T, new ArbolAureo(T.mapa()));
        int[] color = new int[Lejanos.MATERIALES.length];
        for (int i = 0; i < color.length; i++)
            color[i] = i < Lejanos.BASE ? D.color(i) : DibujoMapa.colorDe(Lejanos.MATERIALES[i], "src/main/resources/assets/darkcraft/textures/block");
        int lado = Lejanos.LADO * secciones, w = 1 << detalle, alto = yb - ya + 1;
        int esc = Math.max(1, Math.min(4, 1600 / lado));
        java.awt.image.BufferedImage im = new java.awt.image.BufferedImage(lado * esc, Math.max(1, alto * esc / w / Math.max(1, 4 / esc)), java.awt.image.BufferedImage.TYPE_INT_RGB);
        double py = (double) im.getHeight() / alto;
        for (int x = 0; x < im.getWidth(); x++)
            for (int y = 0; y < im.getHeight(); y++) im.setRGB(x, y, 0x9ec3e6);
        int fila = Lejanos.LADO / 2;
        for (int si = 0; si < secciones; si++) {
            int bx = si * Lejanos.LADO;
            L.seccion(x0 + bx * w, z0, detalle, (i, j, t, bioma) -> {
                if (j != fila) return;
                for (int k = 0; k < t.n; k++) {
                    int a = Math.max(ya, t.y0[k]), b = Math.min(yb, t.y1[k]);
                    if (a > b) continue;
                    int pa = (int) ((yb - b) * py), pb = (int) Math.ceil((yb - a + 1) * py);
                    for (int x = (bx + i) * esc; x < (bx + i + 1) * esc; x++)
                        for (int y = pa; y < Math.min(im.getHeight(), pb); y++) im.setRGB(x, y, color[t.mat[k]]);
                }
            });
        }
        ImageIO.write(im, "png", new File(salida));
    }

    /**
     * La silueta del arbol aureo para el cielo (parte 9e): se dibuja al doble y se reduce (los bordes suaves), con los
     * colores medios de sus texturas.
     */
    static void silueta(String salida, int ancho) throws Exception {
        String tex = "src/main/resources/assets/darkcraft/textures/block";
        ArbolAureo A = new ArbolAureo(T.mapa());
        ArbolAureo.Silueta s = A.silueta(ancho * 2, DibujoMapa.colorDe("darkcraft:hojas_aureo_copa", tex),
                DibujoMapa.colorDe("darkcraft:corteza_aureo", tex));
        int w = s.ancho() / 2, h = s.alto() / 2;
        java.awt.image.BufferedImage im = new java.awt.image.BufferedImage(w, h, java.awt.image.BufferedImage.TYPE_INT_ARGB);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++) {
                int a = 0, r = 0, g = 0, b = 0;
                for (int k = 0; k < 4; k++) {
                    int p = s.argb()[(2 * y + k / 2) * s.ancho() + 2 * x + k % 2];
                    if ((p >>> 24) == 0) continue;
                    a += 255;
                    r += (p >> 16) & 255;
                    g += (p >> 8) & 255;
                    b += p & 255;
                }
                int n = a / 255;
                im.setRGB(x, y, n == 0 ? 0 : (a / 4) << 24 | (r / n) << 16 | (g / n) << 8 | (b / n));
            }
        ImageIO.write(im, "png", new File(salida));
        System.out.printf("silueta: %d x %d (%.2f bloques por pixel, de %.0f a %.0f de alto)%n", w, h, s.bloquesPorPixel() * 2,
                s.y0(), s.y0() + h * s.bloquesPorPixel() * 2);
    }

    /** La Grieta de Nevermar (parte 10g): cortes de lado a lado (cada 300 bloques del eje), la vista de arriba y el tiempo. */
    static void grieta(String carpeta, double solo) throws Exception {
        new File(carpeta).mkdirs();
        com.darkcraft.mapa.Grieta G = com.darkcraft.mapa.Grieta.get();
        double largo = G.largo();
        System.out.printf("largo %.0f%n", largo);
        // los cortes: de lado (perpendicular al eje), de -150 a 150, de y -64 a la cima; 1 pixel por bloque
        java.util.List<Double> ss = new java.util.ArrayList<>();
        if (solo >= 0) ss.add(solo);
        else for (double q = 150; q < largo; q += 300) ss.add(q);
        for (double s0 : ss) {
            double[] e0 = G.eje(s0 - 4), e1 = G.eje(s0 + 4), e = G.eje(s0);
            double tx = e1[0] - e0[0], tz = e1[1] - e0[1], l = Math.hypot(tx, tz);
            double nx = -tz / l, nz = tx / l;
            int W = 301, ya = -64, yb = (int) e[2] + 420;
            java.awt.image.BufferedImage im = new java.awt.image.BufferedImage(W, yb - ya + 1, java.awt.image.BufferedImage.TYPE_INT_RGB);
            int huecos = 0, carambanos = 0, venFondo = 0;
            for (int i = 0; i < W; i++) {
                int x = (int) Math.round(e[0] + nx * (i - 150)), z = (int) Math.round(e[1] + nz * (i - 150));
                Terreno.Columna c = T.columna(x, z);
                if (c.grietaBaja && c.yTop < 0) venFondo++;
                for (int y = ya; y <= yb; y++) {
                    int m = T.en(c, y);
                    int col;
                    if (m == Terreno.AIRE) col = y < c.yTop ? 0x101018 : 0x9ec3e6;
                    else col = D.color(m);
                    if (m == Terreno.AIRE && y < c.yTop) huecos++;
                    if (m == Terreno.CARAMBANO) {
                        carambanos++;
                        col = 0xc8f0ff;
                    }
                    im.setRGB(i, yb - y, col);
                }
            }
            String n = String.format("%s/corte_%04d.png", carpeta, (int) s0);
            ImageIO.write(im, "png", new File(n));
            System.out.printf("corte s=%.0f en (%.0f, %.0f) ref %.0f: %s (huecos bajo techo %d, carambanos %d, ven el fondo %d)%n",
                    s0, e[0], e[1], e[2], n, huecos, carambanos, venFondo);
        }
        if (solo >= 0) return;
        // desde arriba: la altura de cada columna (cada 2 bloques) con sombra
        double[] a = G.eje(0), b = G.eje(largo);
        int x0 = (int) Math.min(a[0], b[0]) - 200, x1 = (int) Math.max(a[0], b[0]) + 200;
        int z0 = -9700, z1 = -9050, paso = 2;
        int w = (x1 - x0) / paso, h = (z1 - z0) / paso;
        int[] alt = new int[w * h], mat = new int[w * h];
        long t0 = System.nanoTime();
        Terreno.Columna[] cols = new Terreno.Columna[16 * 16];
        for (int cz = Math.floorDiv(z0, 16); cz <= Math.floorDiv(z1, 16); cz++)
            for (int cx = Math.floorDiv(x0, 16); cx <= Math.floorDiv(x1, 16); cx++) {
                if (Math.floorMod(cx, 2) != 0 && Math.floorMod(cz, 2) != 0) continue;
                java.util.Arrays.fill(cols, null);
                T.chunk(cx, cz, cols);
                for (int k = 0; k < 256; k++) {
                    Terreno.Columna c = cols[k];
                    int i = (c.x - x0) / paso, j = (c.z - z0) / paso;
                    if (Math.floorMod(c.x, paso) != 0 || Math.floorMod(c.z, paso) != 0 || i < 0 || j < 0 || i >= w || j >= h) continue;
                    alt[j * w + i] = c.yTop;
                    mat[j * w + i] = c.arriba;
                }
            }
        System.out.printf("desde arriba: %.1f s%n", (System.nanoTime() - t0) / 1e9);
        java.awt.image.BufferedImage im = new java.awt.image.BufferedImage(w, h, java.awt.image.BufferedImage.TYPE_INT_RGB);
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++) {
                int y = alt[j * w + i];
                if (y == 0 && mat[j * w + i] == 0) continue;
                int yl = i > 0 ? alt[j * w + i - 1] : y, yu = j > 0 ? alt[(j - 1) * w + i] : y;
                double sh = Math.max(0.25, Math.min(1.4, 1 + 0.08 * ((y - yl) + (y - yu))));
                int col = D.color(mat[j * w + i]);
                if (y < 600) sh *= Math.max(0.05, (y + 64) / 664.0);
                int r = (int) Math.min(255, ((col >> 16) & 255) * sh), g = (int) Math.min(255, ((col >> 8) & 255) * sh),
                        bb = (int) Math.min(255, (col & 255) * sh);
                im.setRGB(i, j, r << 16 | g << 8 | bb);
            }
        ImageIO.write(im, "png", new File(carpeta + "/arriba.png"));
        // lo que tarda un chunk dentro de la grieta (y uno de la lejania)
        double[] e = G.eje(largo / 2);
        int cx = Math.floorDiv((int) e[0], 16), cz = Math.floorDiv((int) e[1], 16);
        long t1 = System.nanoTime();
        int veces = 20;
        for (int k = 0; k < veces; k++) {
            java.util.Arrays.fill(cols, null);
            T.chunk(cx + k, cz, cols);
            for (Terreno.Columna c : cols) for (int y = -64; y <= Terreno.cima(c); y++) T.en(c, y);
        }
        System.out.printf("un chunk de la grieta (con todos sus bloques): %.1f ms%n", (System.nanoTime() - t1) / 1e6 / veces);
        Lejanos L = new Lejanos(T, new ArbolAureo(T.mapa()));
        for (int det = 0; det <= 3; det++) {
            long t2 = System.nanoTime();
            int dd = det;
            L.seccion((int) e[0] - 32 * (1 << det), (int) e[1] - 32 * (1 << det), det, (i, j, t, bioma) -> {});
            System.out.printf("una seccion de la lejania (detalle %d): %.0f ms%n", dd, (System.nanoTime() - t2) / 1e6);
        }
    }

    private static com.darkcraft.mapa.Huesos huesos;

    static com.darkcraft.mapa.Huesos huesos() {
        if (huesos == null) huesos = new com.darkcraft.mapa.Huesos(T);
        return huesos;
    }

    /** Los bloques de un trozo (x0..x1, y0..y1, z0..z1): un byte por bloque (el material de Terreno), x, luego y, luego z. */
    private static com.darkcraft.mapa.ArbolesAureos arbolitos;

    static com.darkcraft.mapa.ArbolesAureos arbolitos() {
        if (arbolitos == null) arbolitos = new com.darkcraft.mapa.ArbolesAureos(T);
        return arbolitos;
    }

    private static final StringBuilder rocasVol = new StringBuilder(), muroVol = new StringBuilder();
    private static com.darkcraft.mapa.MuroRegion muro;

    static com.darkcraft.mapa.MuroRegion muro() {
        if (muro == null) muro = new com.darkcraft.mapa.MuroRegion(T);
        return muro;
    }
    private static com.darkcraft.mapa.Rocas rocas;

    static com.darkcraft.mapa.Rocas rocas() {
        if (rocas == null) rocas = new com.darkcraft.mapa.Rocas(T);
        return rocas;
    }

    /** La muralla de la Ciudad Portuaria (parte 11f): lo que tarda el adarve, las puertas y las torres. */
    static void muroDatos() {
        com.darkcraft.mapa.MuroRegion M = muro();
        long t0 = System.nanoTime();
        M.ya(0);
        System.out.printf("el adarve: %.0f ms (largo %.0f)%n", (System.nanoTime() - t0) / 1e6, M.largo());
        double[] ps = M.puertas();
        for (int k = 0; k < ps.length; k++) {
            double[] q = M.punto(ps[k]);
            System.out.printf("puerta %d: s %.0f en (%.0f, %.0f), suelo del paso %d, adarve %d%n", k, ps[k], q[0], q[1],
                    M.sueloPuerta(k), M.ya(ps[k]));
        }
        double[] ts = M.torres();
        for (int k = 0; k < ts.length; k++) {
            double[] w = M.torre(k);
            System.out.printf("torre %d: s %.0f en (%.0f, %.0f) radio %.0f, lo alto a %.0f%n", k, ts[k], w[0], w[1], w[2], w[3]);
        }
        for (double s = 0; s < M.largo(); s += 500) {
            double[] q = M.punto(s);
            System.out.printf("s %.0f: (%.0f, %.0f) adarve %d, suelo %.0f%n", s, q[0], q[1], M.ya(s), T.altura(q[0], q[1]));
        }
        // lo que tarda la muralla en los chunks que toca
        Terreno.Columna[] cols = new Terreno.Columna[256];
        int chunks = 0;
        long bloques = 0, t1 = System.nanoTime();
        long[] n = {0};
        for (double s = 0; s < M.largo(); s += 97) {
            double[] q = M.punto(s);
            int cx = Math.floorDiv((int) q[0], 16), cz = Math.floorDiv((int) q[1], 16);
            if (!M.toca(cx, cz)) continue;
            java.util.Arrays.fill(cols, null);
            T.chunk(cx, cz, cols);
            long t2 = System.nanoTime();
            for (Terreno.Columna c : cols) M.columna(c.x, c.z, c, (x, y, z, mat, d) -> n[0]++);
            bloques += System.nanoTime() - t2;
            chunks++;
        }
        System.out.printf("%d chunks: %.2f ms por chunk de la muralla (%.1f bloques por chunk)%n", chunks, bloques / 1e6 / chunks,
                n[0] / (double) chunks);
    }

    static void volumen(String salida, int x0, int z0, int x1, int z1, int y0, int y1) throws Exception {
        int sx = x1 - x0 + 1, sy = y1 - y0 + 1, sz = z1 - z0 + 1;
        byte[] v = new byte[sx * sy * sz];
        Terreno.Columna[] cols = new Terreno.Columna[256];
        for (int cz = Math.floorDiv(z0, 16); cz <= Math.floorDiv(z1, 16); cz++)
            for (int cx = Math.floorDiv(x0, 16); cx <= Math.floorDiv(x1, 16); cx++) {
                java.util.Arrays.fill(cols, null);
                T.chunk(cx, cz, cols);
                for (Terreno.Columna c : cols) {
                    if (c.x < x0 || c.x > x1 || c.z < z0 || c.z > z1) continue;
                    for (int y = y0; y <= y1; y++) {
                        int m = T.en(c, y);
                        if (m == Terreno.AIRE) continue;
                        v[((c.x - x0) * sy + (y - y0)) * sz + (c.z - z0)] = (byte) m;
                    }
                }
                // los huesos gigantes (parte 10i): el material 120 + eje
                int[] suelo = new int[256];
                for (int k = 0; k < 256; k++) suelo[k] = cols[k].yTop;
                final int fcx = cx, fcz = cz;
                huesos().pintar(cx, cz, suelo, (x, y, z, eje) -> {
                    if (x < x0 || x > x1 || z < z0 || z > z1 || y < y0 || y > y1) return;
                    v[((x - x0) * sy + (y - y0)) * sz + (z - z0)] = (byte) (120 + eje);
                });
                // los arboles aureos pequenos (parte 10l): el material 140 + el suyo (solo en el aire)
                arbolitos().pintar(cx, cz, (x, y, z, mat) -> {
                    if (x < x0 || x > x1 || z < z0 || z > z1 || y < y0 || y > y1) return;
                    int i = ((x - x0) * sy + (y - y0)) * sz + (z - z0);
                    if (v[i] != 0 && !(mat == com.darkcraft.mapa.ArbolesAureos.CORTEZA && (v[i] & 0xFF) >= 143)) return;
                    v[i] = (byte) (140 + mat);
                });
                // las piedras del Paramo (parte 10k): el material 130 y, aparte (<salida>.rocas), x y z ranura esquinas
                rocas().pintar(cx, cz, suelo, (x, y, z, ranura, esquinas) -> {
                    if (x < x0 || x > x1 || z < z0 || z > z1 || y < y0 || y > y1) return;
                    int i = ((x - x0) * sy + (y - y0)) * sz + (z - z0);
                    if (v[i] != 0) return;
                    v[i] = (byte) 130;
                    rocasVol.append(x).append(' ').append(y).append(' ').append(z).append(' ').append(ranura).append(' ')
                            .append(esquinas).append('\n');
                });
                // la muralla de la Ciudad Portuaria (parte 11f): el material 160 + el suyo y, aparte (<salida>.muro), x y z
                // material direccion
                com.darkcraft.mapa.MuroRegion M = muro();
                if (M.toca(cx, cz))
                    for (Terreno.Columna c : cols)
                        M.columna(c.x, c.z, c, (x, y, z, mat, d) -> {
                            if (x < x0 || x > x1 || z < z0 || z > z1 || y < y0 || y > y1) return;
                            v[((x - x0) * sy + (y - y0)) * sz + (z - z0)] = (byte) (mat == 0 ? 0 : 160 + mat);
                            muroVol.append(x).append(' ').append(y).append(' ').append(z).append(' ').append(mat).append(' ')
                                    .append(d).append('\n');
                        });
            }
        java.nio.file.Files.writeString(java.nio.file.Path.of(salida + ".rocas"), rocasVol.toString());
        java.nio.file.Files.writeString(java.nio.file.Path.of(salida + ".muro"), muroVol.toString());
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(salida)))) {
            o.writeInt(x0);
            o.writeInt(y0);
            o.writeInt(z0);
            o.writeInt(sx);
            o.writeInt(sy);
            o.writeInt(sz);
            o.write(v);
        }
        StringBuilder sb = new StringBuilder();
        for (String m : Terreno.MATERIALES) sb.append(m).append('\n');
        java.nio.file.Files.writeString(java.nio.file.Path.of(salida + ".txt"), sb.toString());
        System.out.println("volumen " + sx + " x " + sy + " x " + sz);
    }
}
