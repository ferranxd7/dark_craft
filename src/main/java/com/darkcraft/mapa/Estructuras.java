package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.Heightmap;

import java.util.EnumSet;
import java.util.IdentityHashMap;
import java.util.Map;

/**
 * Las obras hechas a mano (fase 3: la Prision de Carcava y lo que venga) en el juego: el generador las pone encima del
 * terreno ({@link GeneradorContinente}, despues del terreno y del arbol aureo; la vegetacion no pone nada en ellas). Los datos
 * de cada obra los lee {@link ObrasDatos} (sin nada del juego: tambien los usa la lejania, {@link Lejanos}); aqui se pasan
 * sus estados a los del juego y se ponen.
 */
public final class Estructuras {
    private Estructuras() {}

    private static final Map<ObrasDatos.Obra, BlockState[]> ESTADOS = new IdentityHashMap<>();

    /** Los estados de la paleta de una obra (la primera vez se leen: hacen falta los bloques ya registrados). */
    private static synchronized BlockState[] estados(ObrasDatos.Obra o) {
        BlockState[] e = ESTADOS.get(o);
        if (e == null) {
            e = new BlockState[o.paleta.length];
            int malos = 0;
            for (int i = 1; i < o.paleta.length; i++) {
                try {
                    e[i] = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), o.paleta[i], false).blockState();
                } catch (Exception ex) {
                    if (malos++ < 10) DarkCraftMod.LOGGER.error("[obras] {}: no se entiende el estado {}", o.nombre, o.paleta[i]);
                    e[i] = Blocks.AIR.defaultBlockState();
                }
            }
            DarkCraftMod.LOGGER.info("[obras] {}: {} x {} x {} en {}, {}, {} ({} estados, {} que no se entienden)", o.nombre,
                    o.sx, o.sy, o.sz, o.x0, o.y0, o.z0, o.paleta.length, malos);
            ESTADOS.put(o, e);
        }
        return e;
    }

    /** Si (x, z) esta en alguna obra (con un margen): ahi la vegetacion no pone nada. */
    public static boolean ocupa(int x, int z, int margen) {
        return ObrasDatos.ocupa(x, z, margen);
    }

    /** Lo de las obras que cae en este chunk (lo pisa todo menos lo "#nada"); si ha puesto algo, las alturas otra vez. */
    public static void pintar(ChunkAccess chunk) {
        int cx = chunk.getPos().x, cz = chunk.getPos().z;
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        LevelChunkSection[] secs = chunk.getSections();
        int[] t = null;
        boolean puesto = false;
        for (ObrasDatos.Obra o : ObrasDatos.todas()) {
            if (!o.toca(cx, cz)) continue;
            if (t == null) t = new int[2 * 4096];
            puesto = true;
            BlockState[] e = estados(o);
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
                            for (int yy = Math.max(y, minY); yy < Math.min(y + largo, maxY + 1); yy++) {
                                secs[(yy - minY) >> 4].setBlockState(lx, (yy - minY) & 15, lz, s, false);
                                // (el ancla de un barco: su entidad ya, para que el cliente la tenga y dibuje el barco;
                                // las demas, como los arcones, se hacen solas la primera vez que hacen falta)
                                if (s.getBlock() instanceof com.darkcraft.bloques.Barco b)
                                    chunk.setBlockEntity(b.newBlockEntity(new net.minecraft.core.BlockPos(x, yy, z), s));
                            }
                        }
                        y += largo;
                    }
                }
        }
        if (puesto) Heightmap.primeHeightmaps(chunk, EnumSet.of(Heightmap.Types.OCEAN_FLOOR_WG, Heightmap.Types.WORLD_SURFACE_WG));
    }
}
