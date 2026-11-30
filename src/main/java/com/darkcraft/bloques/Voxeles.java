package com.darkcraft.bloques;

import java.io.DataInputStream;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * Los voxeles de las tallas (fase 3: la piedra tallada pixel a pixel de las obras, {@link Talla}): cada familia
 * ({@code talla_carcava}...) tiene sus piezas en {@code darkcraft/tallas/<familia>.bin} (las escribe
 * {@code tools/estructuras/talla.py}): "DCT1", cuantas piezas y cada una como tramos (largo en 2 bytes y material en 1) de
 * sus 4096 voxeles (indice = (x * 16 + y) * 16 + z; 0 vacio, 1.. la ranura de textura). Lo leen el servidor (la forma de
 * cada pieza, {@link Talla}), el cliente (su modelo, {@code client/bloques/ModeloTalla}) y la lejania (de que esta hecha
 * cada pieza: {@code mapa/Lejanos}). Sin nada del juego (se prueba fuera de el).
 */
public final class Voxeles {
    private Voxeles() {}

    private static final Map<String, byte[][]> FAMILIAS = new HashMap<>();

    /** Las piezas de una familia (cada una, 4096 voxeles); vacio si no esta el fichero. */
    public static synchronized byte[][] de(String familia) {
        return FAMILIAS.computeIfAbsent(familia, Voxeles::leer);
    }

    private static byte[][] leer(String familia) {
        String ruta = "/darkcraft/tallas/" + familia + ".bin";
        try (InputStream in = Voxeles.class.getResourceAsStream(ruta)) {
            if (in == null) {
                System.err.println("[tallas] no esta " + ruta);
                return new byte[0][];
            }
            DataInputStream d = new DataInputStream(new GZIPInputStream(in, 1 << 16));
            byte[] magia = new byte[4];
            d.readFully(magia);
            if (magia[0] != 'D' || magia[1] != 'C' || magia[2] != 'T' || magia[3] != '1') throw new IllegalStateException("no es DCT1");
            int n = d.readInt();
            byte[][] out = new byte[n][];
            for (int p = 0; p < n; p++) {
                byte[] v = new byte[4096];
                int tramos = d.readUnsignedShort();
                int i = 0;
                for (int t = 0; t < tramos; t++) {
                    int largo = d.readUnsignedShort();
                    byte m = d.readByte();
                    for (int k = 0; k < largo && i < 4096; k++) v[i++] = m;
                }
                out[p] = v;
            }
            return out;
        } catch (Exception e) {
            System.err.println("[tallas] no se puede leer " + ruta + ": " + e);
            return new byte[0][];
        }
    }

    /** El material del voxel (x, y, z) de una pieza (0 vacio). */
    public static int en(byte[] v, int x, int y, int z) {
        return v[(x * 16 + y) * 16 + z] & 0xFF;
    }

    /** El material que mas hay en una pieza y si esta llena al menos en {@code parte} (de 0 a 1); 0 si no llega. */
    public static int mayoria(byte[] v, double parte) {
        int[] c = new int[256];
        int llenos = 0;
        for (byte b : v) {
            int m = b & 0xFF;
            if (m != 0) {
                c[m]++;
                llenos++;
            }
        }
        if (llenos < parte * 4096) return 0;
        int mejor = 0;
        for (int m = 1; m < 256; m++) if (c[m] > c[mejor]) mejor = m;
        return mejor;
    }

    private static final Map<String, String[]> RANURAS = new HashMap<>();

    /** El bloque entero de cada ranura de textura de una familia ({@code darkcraft/tallas/<familia>.ranuras}: "1 carcava_lisa"
     *  en cada linea): para la lejania. */
    public static synchronized String[] ranuras(String familia) {
        return RANURAS.computeIfAbsent(familia, f -> {
            String[] out = new String[256];
            try (InputStream in = Voxeles.class.getResourceAsStream("/darkcraft/tallas/" + f + ".ranuras")) {
                if (in == null) return out;
                for (String linea : new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8).split("\n")) {
                    String[] p = linea.trim().split("\\s+");
                    if (p.length == 2) out[Integer.parseInt(p[0])] = p[1];
                }
            } catch (Exception e) {
                System.err.println("[tallas] no se pueden leer las ranuras de " + f + ": " + e);
            }
            return out;
        });
    }
}
