package com.darkcraft.mapa;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.GZIPInputStream;

/**
 * Los datos de las obras hechas a mano (fase 3), sin nada del juego (los usan el generador, {@link Estructuras}, y la
 * lejania, {@link Lejanos}; se pueden probar fuera del juego): {@code darkcraft/estructuras/<nombre>.bin} (los escriben
 * {@code tools/estructuras/obra.py} y sus obras): "DCE1", el nombre, la esquina de abajo y el tamano, la paleta (estados como
 * texto; el 0, "#nada": se deja lo que haya; el 1, el aire) y, columna a columna (x de oeste a este y dentro z de norte a sur),
 * los tramos de abajo arriba (largo y estado).
 */
public final class ObrasDatos {
    private ObrasDatos() {}

    /** Las obras que hay (por su nombre de fichero). */
    public static final String[] NOMBRES = {"prision_carcava", "puente_carcava", "puerto_muelles", "puerto_ciudad", "puerto_gradas",
            "puerto_alta", "puerto_catedral",
            "puerto_castillo", "puerto_murallas", "puerto_barcos",
            "puerto_astillero", "puerto_campos_oeste", "puerto_campos_molinos", "puerto_campos_norte",
            "puerto_campos_aldea_vado", "puerto_campos_aldea_oeste", "puerto_campos_aldea_sur", "puerto_campos_aldea_alta"};

    /** Una obra: su caja, su paleta y sus columnas. */
    public static final class Obra {
        public final String nombre;
        public final int x0, y0, z0, sx, sy, sz;
        public final String[] paleta;
        /**
         * Lo lejos de lo que pone donde la vegetacion del mundo no pone nada: 24, salvo en los campos (parte 10y), que ponen
         * sus propias plantas y arboles hasta el borde de su caja (con 24 quedaba alrededor una franja pelada).
         */
        public final int margen;
        private final ByteBuffer datos;
        private final int[] columna;   // donde empieza cada columna en los datos

        Obra(String nombre, int x0, int y0, int z0, int sx, int sy, int sz, String[] paleta, ByteBuffer datos, int[] columna) {
            this.nombre = nombre;
            this.x0 = x0;
            this.y0 = y0;
            this.z0 = z0;
            this.sx = sx;
            this.sy = sy;
            this.sz = sz;
            this.paleta = paleta;
            this.margen = nombre.startsWith("puerto_campos") ? 4 : 24;
            this.datos = datos;
            this.columna = columna;
            // los chunks donde la obra pone algo (para no quitar la vegetacion de toda su caja)
            for (int i = 0; i < sx; i++)
                for (int k = 0; k < sz; k++) {
                    int p = columna[i * sz + k];
                    int n = datos.getShort(p) & 0xFFFF;
                    for (int t = 0; t < n; t++) {
                        if ((datos.getShort(p + 2 + 4 * t + 2) & 0xFFFF) != 0) {
                            chunks.add(clave((x0 + i) >> 4, (z0 + k) >> 4));
                            break;
                        }
                    }
                }
        }

        private final java.util.Set<Long> chunks = new java.util.HashSet<>();

        private static long clave(int cx, int cz) {
            return ((long) cx << 32) ^ (cz & 0xFFFFFFFFL);
        }

        /** Si la obra pone algo en el chunk (cx, cz). */
        public boolean ponEn(int cx, int cz) {
            return chunks.contains(clave(cx, cz));
        }

        public boolean dentro(int x, int z) {
            return x >= x0 && x < x0 + sx && z >= z0 && z < z0 + sz;
        }

        public boolean toca(int cx, int cz) {
            return cx * 16 + 15 >= x0 && cx * 16 < x0 + sx && cz * 16 + 15 >= z0 && cz * 16 < z0 + sz;
        }

        /** Los tramos de la columna (x, z) como pares (largo, indice de la paleta) de abajo arriba (desde y0); cuantos. */
        public int tramos(int x, int z, int[] salida) {
            int i = (x - x0) * sz + (z - z0);
            int p = columna[i];
            int n = datos.getShort(p) & 0xFFFF;
            p += 2;
            for (int k = 0; k < n; k++) {
                salida[2 * k] = datos.getShort(p) & 0xFFFF;
                salida[2 * k + 1] = datos.getShort(p + 2) & 0xFFFF;
                p += 4;
            }
            return n;
        }
    }

    private static volatile List<Obra> obras;

    /** Todas las obras (se leen la primera vez). */
    public static List<Obra> todas() {
        List<Obra> o = obras;
        if (o == null) {
            synchronized (ObrasDatos.class) {
                o = obras;
                if (o == null) {
                    o = new ArrayList<>();
                    for (String n : NOMBRES) {
                        Obra ob = leer(n);
                        if (ob != null) o.add(ob);
                    }
                    obras = o;
                }
            }
        }
        return o;
    }

    private static Obra leer(String nombre) {
        return leerRuta("/darkcraft/estructuras/" + nombre + ".bin");
    }

    /** Una obra de cualquier sitio de los recursos (tambien los disenos de los barcos, {@code darkcraft/barcos}). */
    public static Obra leerRuta(String ruta) {
        try (InputStream in = ObrasDatos.class.getResourceAsStream(ruta)) {
            if (in == null) {
                System.err.println("[obras] no esta " + ruta);
                return null;
            }
            ByteArrayOutputStream out = new ByteArrayOutputStream(1 << 20);
            try (GZIPInputStream g = new GZIPInputStream(in, 1 << 16)) {
                g.transferTo(out);
            }
            ByteBuffer d = ByteBuffer.wrap(out.toByteArray());
            byte[] magia = new byte[4];
            d.get(magia);
            if (!new String(magia, StandardCharsets.US_ASCII).equals("DCE1")) throw new IllegalStateException("no es DCE1");
            String n = cadena(d);
            int x0 = d.getInt(), y0 = d.getInt(), z0 = d.getInt(), sx = d.getInt(), sy = d.getInt(), sz = d.getInt();
            String[] paleta = new String[d.getInt()];
            for (int i = 0; i < paleta.length; i++) paleta[i] = cadena(d);
            int[] columna = new int[sx * sz];
            for (int i = 0; i < columna.length; i++) {
                columna[i] = d.position();
                int t = d.getShort() & 0xFFFF;
                d.position(d.position() + 4 * t);
            }
            return new Obra(n, x0, y0, z0, sx, sy, sz, paleta, d, columna);
        } catch (Exception e) {
            System.err.println("[obras] no se puede leer " + ruta + ": " + e);
            return null;
        }
    }

    private static String cadena(ByteBuffer d) {
        int n = d.getShort() & 0xFFFF;
        byte[] b = new byte[n];
        d.get(b);
        return new String(b, StandardCharsets.UTF_8);
    }

    /** Si (x, z) cae en la caja de alguna obra (con un margen), ponga algo ahi o no (para los campos de la parte 10z). */
    public static boolean enCaja(int x, int z, int margen) {
        for (Obra o : todas())
            if (x >= o.x0 - margen && x < o.x0 + o.sx + margen && z >= o.z0 - margen && z < o.z0 + o.sz + margen) return true;
        return false;
    }

    /**
     * Si (x, z) esta en alguna obra (con un margen): ahi la vegetacion no pone nada. Cuenta solo los chunks donde la obra pone
     * algo (no toda su caja: la del puente es larga y casi toda "#nada").
     */
    public static boolean ocupa(int x, int z, int margen) {
        for (Obra o : todas()) {
            int m = Math.min(margen, o.margen);
            if (x < o.x0 - m || x >= o.x0 + o.sx + m || z < o.z0 - m || z >= o.z0 + o.sz + m) continue;
            for (int cx = (x - m) >> 4; cx <= (x + m) >> 4; cx++)
                for (int cz = (z - m) >> 4; cz <= (z + m) >> 4; cz++)
                    if (o.ponEn(cx, cz)) return true;
        }
        return false;
    }
}
