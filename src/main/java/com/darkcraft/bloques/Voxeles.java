package com.darkcraft.bloques;

import com.darkcraft.DarkCraftMod;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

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
 * cada pieza) y el cliente (su modelo, {@code client/bloques/ModeloTalla}).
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
                DarkCraftMod.LOGGER.warn("[tallas] no esta {}", ruta);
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
            DarkCraftMod.LOGGER.error("[tallas] no se puede leer {}", ruta, e);
            return new byte[0][];
        }
    }

    /** El material del voxel (x, y, z) de una pieza (0 vacio). */
    public static int en(byte[] v, int x, int y, int z) {
        return v[(x * 16 + y) * 16 + z] & 0xFF;
    }

    /**
     * La forma de una pieza: los voxeles llenos juntados en cajas (a lo largo de z, luego de x y luego de y), a la mitad de
     * resolucion (cajas de 2 voxeles: basta para chocar y apuntar, y son muchas menos).
     */
    public static VoxelShape forma(byte[] v) {
        final int n = 8;
        boolean[] lleno = new boolean[n * n * n];
        for (int x = 0; x < n; x++)
            for (int y = 0; y < n; y++)
                for (int z = 0; z < n; z++) {
                    int c = 0;
                    for (int dx = 0; dx < 2; dx++)
                        for (int dy = 0; dy < 2; dy++)
                            for (int dz = 0; dz < 2; dz++) if (en(v, 2 * x + dx, 2 * y + dy, 2 * z + dz) != 0) c++;
                    lleno[(x * n + y) * n + z] = c >= 4;
                }
        boolean[] usado = new boolean[n * n * n];
        VoxelShape forma = Shapes.empty();
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
                for (int z = 0; z < n; z++) {
                    int i = (x * n + y) * n + z;
                    if (!lleno[i] || usado[i]) continue;
                    int z1 = z;
                    while (z1 + 1 < n && lleno[(x * n + y) * n + z1 + 1] && !usado[(x * n + y) * n + z1 + 1]) z1++;
                    int x1 = x;
                    seguir:
                    while (x1 + 1 < n) {
                        for (int zz = z; zz <= z1; zz++) {
                            int j = ((x1 + 1) * n + y) * n + zz;
                            if (!lleno[j] || usado[j]) break seguir;
                        }
                        x1++;
                    }
                    int y1 = y;
                    subir:
                    while (y1 + 1 < n) {
                        for (int xx = x; xx <= x1; xx++)
                            for (int zz = z; zz <= z1; zz++) {
                                int j = (xx * n + y1 + 1) * n + zz;
                                if (!lleno[j] || usado[j]) break subir;
                            }
                        y1++;
                    }
                    for (int xx = x; xx <= x1; xx++)
                        for (int yy = y; yy <= y1; yy++)
                            for (int zz = z; zz <= z1; zz++) usado[(xx * n + yy) * n + zz] = true;
                    forma = Shapes.joinUnoptimized(forma, Shapes.box(x / 8.0, y / 8.0, z / 8.0, (x1 + 1) / 8.0, (y1 + 1) / 8.0,
                            (z1 + 1) / 8.0), BooleanOp.OR);
                }
        return forma.optimize();
    }
}
