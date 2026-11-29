package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.Heightmap;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.GZIPInputStream;

/**
 * Las obras hechas a mano (fase 3: la Prision de Carcava y lo que venga), puestas por el generador encima del terreno
 * ({@link GeneradorContinente}, despues del terreno y del arbol aureo; la vegetacion no pone nada en ellas). Cada una es
 * {@code darkcraft/estructuras/<nombre>.bin} (la escriben {@code tools/estructuras/obra.py} y sus obras): "DCE1", el nombre,
 * la esquina de abajo y el tamano, la paleta (estados como texto; el 0, "#nada": se deja lo que haya; el 1, el aire) y, columna
 * a columna (x de oeste a este y dentro z de norte a sur), los tramos de abajo arriba (largo y estado).
 */
public final class Estructuras {
    private Estructuras() {}

    /** Las obras que hay (por su nombre de fichero). */
    public static final String[] NOMBRES = {"prision_carcava"};

    /** Una obra: su caja, su paleta y sus columnas. */
    public static final class Obra {
        public final String nombre;
        public final int x0, y0, z0, sx, sy, sz;
        public final String[] paleta;
        private volatile BlockState[] estados;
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
            this.datos = datos;
            this.columna = columna;
        }

        public boolean dentro(int x, int z) {
            return x >= x0 && x < x0 + sx && z >= z0 && z < z0 + sz;
        }

        public boolean toca(int cx, int cz) {
            return cx * 16 + 15 >= x0 && cx * 16 < x0 + sx && cz * 16 + 15 >= z0 && cz * 16 < z0 + sz;
        }

        /** Los tramos de la columna (x, z) como pares (largo, indice de la paleta) de abajo arriba (desde y0). */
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

        /** Los estados de la paleta (la primera vez se leen: hacen falta los bloques ya registrados). */
        public BlockState[] estados() {
            BlockState[] e = estados;
            if (e == null) {
                e = new BlockState[paleta.length];
                for (int i = 0; i < paleta.length; i++) {
                    if (i == 0) continue;
                    try {
                        e[i] = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), paleta[i], false).blockState();
                    } catch (Exception ex) {
                        DarkCraftMod.LOGGER.error("[obras] {}: no se entiende el estado {}", nombre, paleta[i]);
                        e[i] = Blocks.AIR.defaultBlockState();
                    }
                }
                estados = e;
            }
            return e;
        }
    }

    private static volatile List<Obra> obras;

    /** Todas las obras (se leen la primera vez). */
    public static List<Obra> todas() {
        List<Obra> o = obras;
        if (o == null) {
            synchronized (Estructuras.class) {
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
        String ruta = "/darkcraft/estructuras/" + nombre + ".bin";
        try (InputStream in = Estructuras.class.getResourceAsStream(ruta)) {
            if (in == null) {
                DarkCraftMod.LOGGER.warn("[obras] no esta {}", ruta);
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
            DarkCraftMod.LOGGER.info("[obras] {}: {} x {} x {} en {}, {}, {} ({} estados)", n, sx, sy, sz, x0, y0, z0, paleta.length);
            return new Obra(n, x0, y0, z0, sx, sy, sz, paleta, d, columna);
        } catch (Exception e) {
            DarkCraftMod.LOGGER.error("[obras] no se puede leer {}", ruta, e);
            return null;
        }
    }

    private static String cadena(ByteBuffer d) {
        int n = d.getShort() & 0xFFFF;
        byte[] b = new byte[n];
        d.get(b);
        return new String(b, StandardCharsets.UTF_8);
    }

    /** Si (x, z) esta en alguna obra (con un margen): ahi la vegetacion no pone nada. */
    public static boolean ocupa(int x, int z, int margen) {
        for (Obra o : todas())
            if (x >= o.x0 - margen && x < o.x0 + o.sx + margen && z >= o.z0 - margen && z < o.z0 + o.sz + margen) return true;
        return false;
    }

    /** Lo de las obras que cae en este chunk (lo pisa todo menos lo "#nada"); si ha puesto algo, las alturas otra vez. */
    public static void pintar(ChunkAccess chunk) {
        int cx = chunk.getPos().x, cz = chunk.getPos().z;
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        LevelChunkSection[] secs = chunk.getSections();
        int[] t = new int[2 * 4096];
        boolean puesto = false;
        for (Obra o : todas()) {
            if (!o.toca(cx, cz)) continue;
            puesto = true;
            BlockState[] e = o.estados();
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++) {
                    int x = cx * 16 + lx, z = cz * 16 + lz;
                    if (!o.dentro(x, z)) continue;
                    int n = o.tramos(x, z, t);
                    int y = o.y0;
                    for (int k = 0; k < n; k++) {
                        int largo = t[2 * k], idx = t[2 * k + 1];
                        if (idx != 0) {
                            BlockState s = e[idx];
                            for (int yy = y; yy < y + largo; yy++) {
                                if (yy < minY || yy > maxY) continue;
                                secs[(yy - minY) >> 4].setBlockState(lx, (yy - minY) & 15, lz, s, false);
                            }
                        }
                        y += largo;
                    }
                }
        }
        if (puesto) Heightmap.primeHeightmaps(chunk, java.util.EnumSet.of(Heightmap.Types.OCEAN_FLOOR_WG,
                Heightmap.Types.WORLD_SURFACE_WG));
    }
}
