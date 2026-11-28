package com.darkcraft.mapa;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.zip.GZIPInputStream;

/**
 * Los mapas del continente que saca {@code tools/mapa/exportar.py} ({@code /darkcraft/mapa/continente.bin}): la altura
 * cada 10 bloques, lo que es tierra, los Dientes, los cantiles, los lagos, la distancia a la costa y el desvio de los
 * bordes de las regiones; y como lineas, los rios y los rios de lava. Se lee una vez (unos 25 MB en memoria) y no cambia:
 * se puede leer desde varios hilos a la vez. Solo Java (sin Minecraft).
 */
public final class Mapa {
    public static final String RECURSO = "/darkcraft/mapa/continente.bin";
    public static final int MITAD = DatosContinente.LADO / 2;

    public final int n, nw;
    public final double esc, escW;
    private final short[] alt;
    private final byte[] fl, costa;
    private final short[] dx, dz;
    public final Linea[] rios, lavas;

    /** Un rio (o uno de lava): sus puntos, el ancho y el nivel del agua en cada uno. */
    public static final class Linea {
        public final String nombre;
        public final float[] x, z, ancho, nivel;
        public float minX = Float.MAX_VALUE, maxX = -Float.MAX_VALUE, minZ = Float.MAX_VALUE, maxZ = -Float.MAX_VALUE, anchoMax;

        Linea(String nombre, float[] x, float[] z, float[] ancho, float[] nivel) {
            this.nombre = nombre;
            this.x = x;
            this.z = z;
            this.ancho = ancho;
            this.nivel = nivel;
            for (int i = 0; i < x.length; i++) {
                minX = Math.min(minX, x[i]);
                maxX = Math.max(maxX, x[i]);
                minZ = Math.min(minZ, z[i]);
                maxZ = Math.max(maxZ, z[i]);
                anchoMax = Math.max(anchoMax, ancho[i]);
            }
        }
    }

    private static volatile Mapa unico;

    /** El mapa (se lee la primera vez). */
    public static Mapa get() {
        Mapa m = unico;
        if (m == null) {
            synchronized (Mapa.class) {
                m = unico;
                if (m == null) {
                    try (InputStream in = Mapa.class.getResourceAsStream(RECURSO)) {
                        if (in == null) throw new IllegalStateException("falta " + RECURSO);
                        m = new Mapa(in);
                    } catch (IOException e) {
                        throw new IllegalStateException("no se puede leer " + RECURSO, e);
                    }
                    unico = m;
                }
            }
        }
        return m;
    }

    /** Para las pruebas fuera del juego. */
    public static void usar(Mapa m) {
        unico = m;
    }

    public Mapa(InputStream crudo) throws IOException {
        DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(crudo, 1 << 16), 1 << 16));
        byte[] magia = new byte[8];
        in.readFully(magia);
        if (!"DCMAPA01".equals(new String(magia, StandardCharsets.US_ASCII))) throw new IOException("no es un mapa de Dark Craft");
        n = in.readInt();
        int lado = in.readInt();
        nw = in.readInt();
        esc = (double) lado / n;
        escW = (double) lado / nw;
        alt = filas16(in, n);
        fl = new byte[n * n];
        in.readFully(fl);
        costa = new byte[n * n];
        in.readFully(costa);
        dx = filas16(in, nw);
        dz = filas16(in, nw);
        rios = new Linea[in.readInt()];
        for (int k = 0; k < rios.length; k++) {
            String nombre = in.readUTF();
            int p = in.readInt();
            rios[k] = new Linea(nombre, floats(in, p), floats(in, p), floats(in, p), floats(in, p));
        }
        lavas = new Linea[in.readInt()];
        for (int k = 0; k < lavas.length; k++) {
            int p = in.readInt();
            float[] x = floats(in, p), z = floats(in, p), a = floats(in, p);
            lavas[k] = new Linea("lava " + k, x, z, a, new float[p]);
        }
    }

    /** Filas de uint16 escritas como diferencias con el de la izquierda. */
    private static short[] filas16(DataInputStream in, int m) throws IOException {
        byte[] b = new byte[m * m * 2];
        in.readFully(b);
        short[] out = new short[m * m];
        for (int f = 0; f < m; f++) {
            int v = 0;
            for (int c = 0; c < m; c++) {
                int i = f * m + c;
                v = (v + (((b[2 * i] & 0xFF) << 8) | (b[2 * i + 1] & 0xFF))) & 0xFFFF;
                out[i] = (short) v;
            }
        }
        return out;
    }

    private static float[] floats(DataInputStream in, int p) throws IOException {
        float[] f = new float[p];
        for (int i = 0; i < p; i++) f[i] = in.readFloat();
        return f;
    }

    // ------------------------------------------------------------------ lo que hay en cada sitio

    private double altPx(int i, int j) {
        if (i < 0) i = 0;
        else if (i >= n) i = n - 1;
        if (j < 0) j = 0;
        else if (j >= n) j = n - 1;
        return (alt[i * n + j] & 0xFFFF) / 16.0 + DatosContinente.MIN_Y;
    }

    /**
     * La altura del diseno en (x, z), con una cubica (Catmull-Rom) entre los pixeles; fuera del continente baja poco a poco
     * al fondo del mar.
     */
    public double altura(double x, double z) {
        double fuera = Math.max(Math.max(Math.abs(x), Math.abs(z)) - MITAD, 0);
        double cx = Math.max(-MITAD, Math.min(MITAD, x)), cz = Math.max(-MITAD, Math.min(MITAD, z));
        double u = (cx + MITAD) / esc - 0.5, v = (cz + MITAD) / esc - 0.5;
        int j = (int) Math.floor(u), i = (int) Math.floor(v);
        double fu = u - j, fv = v - i;
        double[] wu = pesos(fu), wv = pesos(fv);
        double h = 0;
        for (int a = 0; a < 4; a++) {
            double fila = 0;
            for (int b = 0; b < 4; b++) fila += wu[b] * altPx(i - 1 + a, j - 1 + b);
            h += wv[a] * fila;
        }
        if (fuera > 0) {
            double t = Math.min(1, fuera / 1500.0);
            t = t * t * (3 - 2 * t);
            h = h * (1 - t) + (DatosContinente.MAR - 70) * t;
        }
        return h;
    }

    private static double[] pesos(double t) {
        double t2 = t * t, t3 = t2 * t;
        return new double[]{-0.5 * t3 + t2 - 0.5 * t, 1.5 * t3 - 2.5 * t2 + 1, -1.5 * t3 + 2 * t2 + 0.5 * t, 0.5 * t3 - 0.5 * t2};
    }

    /** Las banderas del pixel de (x, z): ver {@code exportar.py}. Fuera del continente, 0 (mar). */
    public int banderas(double x, double z) {
        if (Math.abs(x) >= MITAD || Math.abs(z) >= MITAD) return 0;
        int j = (int) ((x + MITAD) / esc), i = (int) ((z + MITAD) / esc);
        return fl[i * n + j] & 0xFF;
    }

    public static final int TIERRA = 1, DIENTES = 2, CANTIL = 4, LAVA = 8, RIO = 128;

    /** El lago de (x, z) (1..; 0 = ninguno). */
    public static int lago(int banderas) {
        return (banderas >> 4) & 7;
    }

    /** La distancia a la costa en bloques (+ en tierra), suave (cada 8 bloques). */
    public double costa(double x, double z) {
        if (Math.abs(x) >= MITAD || Math.abs(z) >= MITAD) return -1016;
        double u = (x + MITAD) / esc - 0.5, v = (z + MITAD) / esc - 0.5;
        int j = (int) Math.floor(u), i = (int) Math.floor(v);
        double fu = u - j, fv = v - i;
        double a = costaPx(i, j), b = costaPx(i, j + 1), c = costaPx(i + 1, j), d = costaPx(i + 1, j + 1);
        return ((a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv) * 8;
    }

    private int costaPx(int i, int j) {
        i = Math.max(0, Math.min(n - 1, i));
        j = Math.max(0, Math.min(n - 1, j));
        return costa[i * n + j];
    }

    /** El desvio de los bordes de las regiones en (x, z): {dx, dz} en bloques. */
    public void desvio(double x, double z, double[] out) {
        double u = (Math.max(-MITAD, Math.min(MITAD, x)) + MITAD) / escW - 0.5;
        double v = (Math.max(-MITAD, Math.min(MITAD, z)) + MITAD) / escW - 0.5;
        int j = (int) Math.floor(u), i = (int) Math.floor(v);
        double fu = u - j, fv = v - i;
        out[0] = bil(dx, i, j, fu, fv) / 8.0;
        out[1] = bil(dz, i, j, fu, fv) / 8.0;
    }

    private double bil(short[] a, int i, int j, double fu, double fv) {
        int i0 = Math.max(0, Math.min(nw - 1, i)), i1 = Math.max(0, Math.min(nw - 1, i + 1));
        int j0 = Math.max(0, Math.min(nw - 1, j)), j1 = Math.max(0, Math.min(nw - 1, j + 1));
        double p = a[i0 * nw + j0], q = a[i0 * nw + j1], r = a[i1 * nw + j0], s = a[i1 * nw + j1];
        return (p * (1 - fu) + q * fu) * (1 - fv) + (r * (1 - fu) + s * fu) * fv;
    }
}
