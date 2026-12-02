package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.PalettedContainer;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.structure.StructureSet;

import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.stream.Stream;

/**
 * El generador del terreno de las Tierras Veladas (fase 2, parte 9a): {@code "type": "darkcraft:continente"} en el mundo
 * por defecto ({@code data/minecraft/worldgen/world_preset/normal.json}). Cada columna sale de {@link Terreno} (el diseno a
 * mano de {@code tools/mapa/continente.py} con el detalle encima); aqui solo se ponen los bloques. Las secciones de 16 x 16 x
 * 16 que son todas de la misma roca (el corazon de las montanas) se ponen de una vez. Sin estructuras ni cuevas de
 * Minecraft (las nuestras iran aparte).
 */
public final class GeneradorContinente extends ChunkGenerator {
    public static final Codec<GeneradorContinente> CODEC = RecordCodecBuilder.create(i -> i.group(
            BiomeSource.CODEC.fieldOf("biome_source").forGetter(g -> g.biomeSource)
    ).apply(i, i.stable(GeneradorContinente::new)));

    private static volatile BlockState[] estados;
    private static volatile BlockState[][] capas;

    public GeneradorContinente(BiomeSource fuente) {
        super(fuente);
    }

    @Override
    protected Codec<? extends ChunkGenerator> codec() {
        return CODEC;
    }

    /** El bloque de cada material de {@link Terreno#MATERIALES} (se buscan una vez). */
    static BlockState[] estados() {
        BlockState[] e = estados;
        if (e == null) {
            synchronized (GeneradorContinente.class) {
                e = estados;
                if (e == null) {
                    e = new BlockState[Terreno.MATERIALES.length];
                    BlockState[][] c = new BlockState[Terreno.MATERIALES.length][];
                    for (int i = 0; i < e.length; i++) {
                        ResourceLocation id = new ResourceLocation(Terreno.MATERIALES[i]);
                        Block b = BuiltInRegistries.BLOCK.get(id);
                        if (b == Blocks.AIR && i != Terreno.AIRE) {
                            DarkCraftMod.LOGGER.error("[mapa] falta el bloque {}: se pone roca gris", id);
                            b = BuiltInRegistries.BLOCK.get(new ResourceLocation("darkcraft:roca_gris"));
                        }
                        e[i] = b.defaultBlockState();
                        // (parte 10n) el agua que cae de las cascadas: la del juego que cae (nivel 8)
                        if (i == Terreno.AGUA_CAE) e[i] = Blocks.WATER.defaultBlockState().setValue(LiquidBlock.LEVEL, 8);
                        if (e[i].hasProperty(SnowLayerBlock.LAYERS)) {
                            c[i] = new BlockState[9];
                            for (int k = 1; k <= 8; k++) c[i][k] = e[i].setValue(SnowLayerBlock.LAYERS, k);
                        }
                    }
                    capas = c;
                    estados = e;
                }
            }
        }
        return e;
    }

    private static BlockState estado(BlockState[] e, int mat, Terreno.Columna c) {
        if (mat == c.encima && c.capas > 0) {
            BlockState[] k = capas[mat];
            if (k != null) return k[Math.max(1, Math.min(8, c.capas))];
        }
        return e[mat];
    }

    // ------------------------------------------------------------------ el terreno

    @Override
    public CompletableFuture<ChunkAccess> fillFromNoise(Executor executor, Blender blender, RandomState randomState,
                                                        StructureManager structures, ChunkAccess chunk) {
        return CompletableFuture.supplyAsync(Util.wrapThreadWithTaskName("darkcraft_continente", () -> llenar(chunk)),
                Util.backgroundExecutor());
    }

    private ChunkAccess llenar(ChunkAccess chunk) {
        Terreno T = Terreno.get();
        BlockState[] E = estados();
        int cx = chunk.getPos().x, cz = chunk.getPos().z;
        Terreno.Columna[] cols = new Terreno.Columna[256];
        T.chunk(cx, cz, cols);
        int minY = chunk.getMinBuildHeight();
        int maxCima = minY;
        for (Terreno.Columna c : cols) maxCima = Math.max(maxCima, Terreno.cima(c));
        LevelChunkSection[] secs = chunk.getSections();
        for (int si = 0; si < secs.length; si++) {
            int y0 = minY + si * 16, y1 = y0 + 15;
            if (y0 > maxCima) break;
            int unico = uniforme(cols, y0, y1);
            LevelChunkSection sec = secs[si];
            if (unico >= 0) {
                // toda de la misma roca: de una vez (y sin paleta)
                secs[si] = new LevelChunkSection(new PalettedContainer<>(Block.BLOCK_STATE_REGISTRY, E[unico],
                        PalettedContainer.Strategy.SECTION_STATES), sec.getBiomes());
                continue;
            }
            sec.acquire();
            try {
                for (int k = 0; k < 256; k++) {
                    Terreno.Columna c = cols[k];
                    int lx = k & 15, lz = k >> 4;
                    int top = Math.min(y1, Terreno.cima(c));
                    for (int y = y0; y <= top; y++) {
                        int mat = T.en(c, y);
                        if (mat == Terreno.AIRE) continue;
                        sec.setBlockState(lx, y - y0, lz, estado(E, mat, c), false);
                    }
                }
            } finally {
                sec.release();
            }
        }
        Heightmap fondo = chunk.getOrCreateHeightmapUnprimed(Heightmap.Types.OCEAN_FLOOR_WG);
        Heightmap arriba = chunk.getOrCreateHeightmapUnprimed(Heightmap.Types.WORLD_SURFACE_WG);
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            int lx = k & 15, lz = k >> 4;
            fondo.update(lx, c.yTop, lz, E[c.arriba]);
            int cima = Terreno.cima(c);
            arriba.update(lx, cima, lz, estado(E, T.en(c, cima), c));
        }
        // el arbol aureo (parte 9c), encima del terreno
        ArbolAureo A = ArbolAureo.get();
        if (A.toca(cx, cz)) arbol(A, chunk, cx, cz, fondo, arriba);
        // los arboles aureos pequenos (parte 10l)
        ArbolesAureos AP = ArbolesAureos.get();
        if (AP.toca(cx, cz)) arbolitos(AP, chunk, cx, cz, fondo, arriba);
        // los huesos gigantes del Yermo de Arena (parte 10i), medio enterrados
        Huesos H = Huesos.get();
        if (H.toca(cx, cz)) huesos(H, chunk, cx, cz, cols, fondo, arriba);
        // las piedras del Paramo Carmesi (parte 10k), medio enterradas
        Rocas R = Rocas.get();
        if (R.toca(cx, cz)) rocas(R, chunk, cx, cz, cols, fondo, arriba);
        // la muralla de la Ciudad Portuaria (parte 11f), por todo el borde de tierra de la region
        MuroRegion M = MuroRegion.get();
        if (M.toca(cx, cz)) muro(M, chunk, cx, cz, cols, fondo, arriba);
        // las obras hechas a mano (fase 3: la Prision de Carcava...)
        try {
            Estructuras.pintar(chunk);
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.error("[obras] el chunk {} ha fallado", chunk.getPos(), t);
        }
        return chunk;
    }

    private static volatile BlockState[] arbolEstados;

    private static BlockState[] arbolEstados() {
        BlockState[] e = arbolEstados;
        if (e == null) {
            e = new BlockState[6];
            e[ArbolAureo.CORTEZA] = bloque("darkcraft:corteza_aureo");
            e[ArbolAureo.TRONCO] = bloque("darkcraft:tronco_aureo");
            e[ArbolAureo.COPA] = hoja(bloque("darkcraft:hojas_aureo_copa"));
            e[ArbolAureo.LUZ] = hoja(bloque("darkcraft:hojas_aureo"));
            e[ArbolAureo.RACIMO] = bloque("darkcraft:racimo_aureo");
            arbolEstados = e;
        }
        return e;
    }

    private static BlockState bloque(String id) {
        Block b = BuiltInRegistries.BLOCK.get(new ResourceLocation(id));
        if (b == Blocks.AIR) DarkCraftMod.LOGGER.error("[mapa] falta el bloque {}", id);
        return b.defaultBlockState();
    }

    private static BlockState hoja(BlockState s) {
        return s.hasProperty(net.minecraft.world.level.block.LeavesBlock.PERSISTENT)
                ? s.setValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT, true) : s;
    }

    /** Lo del arbol aureo que cae en este chunk: la madera pisa lo que haya; las hojas, solo el aire. */
    private static void arbol(ArbolAureo A, ChunkAccess chunk, int cx, int cz, Heightmap fondo, Heightmap arriba) {
        BlockState[] e = arbolEstados();
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        int[] alto = new int[256];
        java.util.Arrays.fill(alto, Integer.MIN_VALUE);
        LevelChunkSection[] secs = chunk.getSections();
        A.pintar(cx, cz, (x, y, z, mat) -> {
            if (y < minY || y > maxY) return;
            int lx = x - cx * 16, lz = z - cz * 16;
            if (lx < 0 || lx > 15 || lz < 0 || lz > 15) return;
            LevelChunkSection sec = secs[(y - minY) >> 4];
            boolean madera = mat == ArbolAureo.CORTEZA || mat == ArbolAureo.TRONCO;
            if (!madera && !sec.getBlockState(lx, (y - minY) & 15, lz).isAir()) return;
            sec.setBlockState(lx, (y - minY) & 15, lz, e[mat], false);
            int k = lx + 16 * lz;
            if (y > alto[k]) alto[k] = y;
        });
        for (int k = 0; k < 256; k++) {
            if (alto[k] == Integer.MIN_VALUE) continue;
            int lx = k & 15, lz = k >> 4;
            BlockState s = secs[(alto[k] - minY) >> 4].getBlockState(lx, (alto[k] - minY) & 15, lz);
            fondo.update(lx, alto[k], lz, s);
            arriba.update(lx, alto[k], lz, s);
        }
    }

    private static volatile BlockState[] arbolitoEstados;

    /** Lo de los arboles aureos pequenos que cae en este chunk: la corteza y las hojas, solo en el aire. */
    private static void arbolitos(ArbolesAureos A, ChunkAccess chunk, int cx, int cz, Heightmap fondo, Heightmap arriba) {
        BlockState[] e = arbolitoEstados;
        if (e == null) {
            e = new BlockState[7];
            e[ArbolesAureos.CORTEZA] = bloque("darkcraft:corteza_aureo");
            e[ArbolesAureos.COPA] = hoja(bloque("darkcraft:hojas_aureo_copa"));
            e[ArbolesAureos.LUZ] = hoja(bloque("darkcraft:hojas_aureo"));
            e[ArbolesAureos.RACIMO] = bloque("darkcraft:racimo_aureo");
            e[ArbolesAureos.VELO] = bloque("darkcraft:hojas_aureo_velo");
            arbolitoEstados = e;
        }
        final BlockState[] est = e;
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        int[] alto = new int[256];
        java.util.Arrays.fill(alto, Integer.MIN_VALUE);
        LevelChunkSection[] secs = chunk.getSections();
        A.pintar(cx, cz, (x, y, z, mat) -> {
            if (y < minY || y > maxY) return;
            int lx = x - cx * 16, lz = z - cz * 16;
            if (lx < 0 || lx > 15 || lz < 0 || lz > 15) return;
            LevelChunkSection sec = secs[(y - minY) >> 4];
            BlockState antes = sec.getBlockState(lx, (y - minY) & 15, lz);
            // la corteza pisa las hojas (las de sus masas); todo, solo en el aire o en el agua de poco
            if (!antes.isAir() && !(mat == ArbolesAureos.CORTEZA && antes.getBlock() instanceof net.minecraft.world.level.block.LeavesBlock))
                return;
            sec.setBlockState(lx, (y - minY) & 15, lz, est[mat], false);
            int k = lx + 16 * lz;
            if (y > alto[k]) alto[k] = y;
        });
        for (int k = 0; k < 256; k++) {
            if (alto[k] == Integer.MIN_VALUE) continue;
            int lx = k & 15, lz = k >> 4;
            BlockState s = secs[(alto[k] - minY) >> 4].getBlockState(lx, (alto[k] - minY) & 15, lz);
            fondo.update(lx, alto[k], lz, s);
            arriba.update(lx, alto[k], lz, s);
        }
    }

    private static volatile BlockState[] rocaEstados;

    /**
     * Lo de las formaciones de piedras que cae en este chunk (por encima del suelo y solo en el aire): cada bloque, la pieza de
     * la talla de su roca que toca por sus esquinas (la 255, todas dentro: el bloque entero de la roca).
     */
    private static void rocas(Rocas R, ChunkAccess chunk, int cx, int cz, Terreno.Columna[] cols, Heightmap fondo, Heightmap arriba) {
        BlockState[] e = rocaEstados;
        if (e == null) {
            e = new BlockState[3 * 256];
            Block t = BuiltInRegistries.BLOCK.get(new ResourceLocation("darkcraft:talla_roca"));
            if (!(t instanceof com.darkcraft.bloques.Talla talla)) {
                DarkCraftMod.LOGGER.error("[mapa] falta la talla de las piedras (darkcraft:talla_roca)");
                return;
            }
            net.minecraft.world.level.block.state.properties.IntegerProperty pz = talla.pieza();
            int maxPieza = pz.getPossibleValues().stream().mapToInt(Integer::intValue).max().orElse(0);
            for (int ran = 1; ran <= 2; ran++) {
                for (int q = 1; q < 255; q++) {
                    int n = (ran - 1) * 254 + q - 1;
                    if (n <= maxPieza) e[ran * 256 + q] = t.defaultBlockState().setValue(pz, n);
                }
                e[ran * 256 + 255] = bloque(ran == 1 ? "darkcraft:roca_carmesi" : "darkcraft:roca_arenisca");
            }
            rocaEstados = e;
        }
        final BlockState[] est = e;
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        int[] suelo = new int[256], alto = new int[256];
        for (int k = 0; k < 256; k++) suelo[k] = cols[k].yTop;
        java.util.Arrays.fill(alto, Integer.MIN_VALUE);
        LevelChunkSection[] secs = chunk.getSections();
        R.pintar(cx, cz, suelo, (x, y, z, ranura, esquinas) -> {
            if (y < minY || y > maxY) return;
            int lx = x - cx * 16, lz = z - cz * 16;
            if (lx < 0 || lx > 15 || lz < 0 || lz > 15) return;
            BlockState s = est[ranura * 256 + esquinas];
            if (s == null) return;
            LevelChunkSection sec = secs[(y - minY) >> 4];
            if (!sec.getBlockState(lx, (y - minY) & 15, lz).isAir()) return;
            sec.setBlockState(lx, (y - minY) & 15, lz, s, false);
            int k = lx + 16 * lz;
            if (y > alto[k]) alto[k] = y;
        });
        for (int k = 0; k < 256; k++) {
            if (alto[k] == Integer.MIN_VALUE) continue;
            int lx = k & 15, lz = k >> 4;
            BlockState s = secs[(alto[k] - minY) >> 4].getBlockState(lx, (alto[k] - minY) & 15, lz);
            fondo.update(lx, alto[k], lz, s);
            arriba.update(lx, alto[k], lz, s);
        }
    }

    private static volatile BlockState[] huesoEstados;

    /** Lo de los esqueletos que cae en este chunk (por encima de la arena: lo enterrado no se ve). */
    private static void huesos(Huesos H, ChunkAccess chunk, int cx, int cz, Terreno.Columna[] cols, Heightmap fondo, Heightmap arriba) {
        BlockState[] e = huesoEstados;
        if (e == null) {
            BlockState b = bloque("darkcraft:hueso");
            e = new BlockState[3];
            for (int i = 0; i < 3; i++)
                e[i] = b.hasProperty(net.minecraft.world.level.block.RotatedPillarBlock.AXIS)
                        ? b.setValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS, net.minecraft.core.Direction.Axis.values()[i]) : b;
            huesoEstados = e;
        }
        final BlockState[] est = e;
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        int[] suelo = new int[256], alto = new int[256];
        for (int k = 0; k < 256; k++) suelo[k] = cols[k].yTop;
        java.util.Arrays.fill(alto, Integer.MIN_VALUE);
        LevelChunkSection[] secs = chunk.getSections();
        H.pintar(cx, cz, suelo, (x, y, z, eje) -> {
            if (y < minY || y > maxY) return;
            int lx = x - cx * 16, lz = z - cz * 16;
            if (lx < 0 || lx > 15 || lz < 0 || lz > 15) return;
            secs[(y - minY) >> 4].setBlockState(lx, (y - minY) & 15, lz, est[eje], false);
            int k = lx + 16 * lz;
            if (y > alto[k]) alto[k] = y;
        });
        for (int k = 0; k < 256; k++) {
            if (alto[k] == Integer.MIN_VALUE) continue;
            int lx = k & 15, lz = k >> 4;
            BlockState s = secs[(alto[k] - minY) >> 4].getBlockState(lx, (alto[k] - minY) & 15, lz);
            fondo.update(lx, alto[k], lz, s);
            arriba.update(lx, alto[k], lz, s);
        }
    }

    private static volatile BlockState[][] muroEstados;

    /** Los estados de la muralla: por material, uno por direccion (0 norte, 1 este, 2 sur, 3 oeste) y el de sin direccion. */
    private static BlockState[][] muroEstados() {
        BlockState[][] e = muroEstados;
        if (e == null) {
            net.minecraft.core.Direction[] dirs = {net.minecraft.core.Direction.NORTH, net.minecraft.core.Direction.EAST,
                    net.minecraft.core.Direction.SOUTH, net.minecraft.core.Direction.WEST};
            e = new BlockState[MuroRegion.BLOQUES.length][5];
            for (int m = 0; m < MuroRegion.BLOQUES.length; m++) {
                BlockState b = m == MuroRegion.AIRE ? Blocks.AIR.defaultBlockState() : bloque(MuroRegion.BLOQUES[m]);
                if (m == MuroRegion.BARROTES_AGUA && b.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED))
                    b = b.setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED, true);
                e[m][4] = b;
                for (int d = 0; d < 4; d++) {
                    BlockState t = b;
                    if (m == MuroRegion.HIEDRA && b.getBlock() instanceof net.minecraft.world.level.block.VineBlock)
                        t = b.setValue(net.minecraft.world.level.block.VineBlock.getPropertyForFace(dirs[d]), true);
                    else if (b.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING))
                        t = b.setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING, dirs[d]);
                    e[m][d] = t;
                }
            }
            muroEstados = e;
        }
        return e;
    }

    /** Lo de la muralla de la region que cae en este chunk (pisa lo que haya: el aire de los pasos tambien). */
    private static void muro(MuroRegion M, ChunkAccess chunk, int cx, int cz, Terreno.Columna[] cols, Heightmap fondo, Heightmap arriba) {
        BlockState[][] e = muroEstados();
        int minY = chunk.getMinBuildHeight(), maxY = chunk.getMaxBuildHeight() - 1;
        LevelChunkSection[] secs = chunk.getSections();
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4);
            M.columna(x, z, c, (px, py, pz, mat, d) -> {
                if (py < minY || py > maxY) return;
                int lx = px - cx * 16, lz = pz - cz * 16;
                if (lx < 0 || lx > 15 || lz < 0 || lz > 15) return;
                BlockState s = e[mat][d < 0 ? 4 : d];
                secs[(py - minY) >> 4].setBlockState(lx, (py - minY) & 15, lz, s, false);
                fondo.update(lx, py, lz, s);
                arriba.update(lx, py, lz, s);
            });
        }
    }

    /** Si todas las columnas tienen la misma roca de y0 a y1 (el corazon de la montana o la roca oscura): cual; si no, -1. */
    private static int uniforme(Terreno.Columna[] cols, int y0, int y1) {
        int mat = -1;
        for (Terreno.Columna c : cols) {
            // una cueva de las Simas que pase por la seccion: no es toda igual
            if (c.cuevaSuelo != Simas.SIN && c.cuevaSuelo - 3 < y1 && c.cuevaTecho + 3 > y0) return -1;
            // los tuneles del muro de la Cienaga de Morvos y el agujero de las cascadas (parte 10n)
            if (c.tunelSuelo != Simas.SIN && c.tunelSuelo - 2 < y1 && c.tunelTecho + 2 > y0) return -1;
            if (c.fuente >= y0 && c.fuente <= y1) return -1;
            // la Grieta de Nevermar (parte 10g): sus huecos y sus paredes (las capas de roca)
            if (c.paredMin <= c.paredMax && c.paredMin - 2 < y1 && c.paredMax + 2 > y0) return -1;
            if (c.grieta != null && c.grieta[c.grieta.length - 2] - 2 < y1 && c.grieta[1] + 2 > y0) return -1;
            int tope = Math.min(c.rocaHasta, c.yTop - c.hondo);
            int m;
            if (y0 > c.fondoHasta && y0 >= c.yOscura && y1 <= tope) m = c.nucleo;
            else if (y0 > c.fondoHasta && y1 < c.yOscura && y1 <= tope) m = Terreno.ROCA_OSCURA;
            else return -1;
            if (mat == -1) mat = m;
            else if (m != mat) return -1;
        }
        return mat;
    }

    @Override
    public int getBaseHeight(int x, int z, Heightmap.Types tipo, LevelHeightAccessor nivel, RandomState randomState) {
        Terreno.Columna c = Terreno.get().columna(x, z);
        if (tipo == Heightmap.Types.OCEAN_FLOOR || tipo == Heightmap.Types.OCEAN_FLOOR_WG) return c.yTop + 1;
        return Terreno.cima(c) + 1;
    }

    @Override
    public NoiseColumn getBaseColumn(int x, int z, LevelHeightAccessor nivel, RandomState randomState) {
        Terreno T = Terreno.get();
        Terreno.Columna c = T.columna(x, z);
        BlockState[] E = estados();
        int min = nivel.getMinBuildHeight();
        BlockState[] col = new BlockState[nivel.getHeight()];
        for (int i = 0; i < col.length; i++) col[i] = estado(E, T.en(c, min + i), c);
        return new NoiseColumn(min, col);
    }

    // ------------------------------------------------------------------ lo demas

    @Override
    public ChunkGeneratorStructureState createState(HolderLookup<StructureSet> conjuntos, RandomState randomState, long semilla) {
        // ninguna estructura de Minecraft (ni aldeas ni fortalezas): las nuestras iran aparte
        return ChunkGeneratorStructureState.createForFlat(randomState, semilla, biomeSource, Stream.empty());
    }

    /** La vegetacion (parte 9b): los arboles y las plantas de cada region ({@link Vegetacion}). */
    @Override
    public void applyBiomeDecoration(WorldGenLevel nivel, ChunkAccess chunk, StructureManager structures) {
        try {
            Vegetacion.decorar(nivel, chunk);
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.error("[mapa] la vegetacion del chunk {} ha fallado", chunk.getPos(), t);
        }
    }

    @Override
    public void applyCarvers(WorldGenRegion region, long semilla, RandomState randomState, BiomeManager biomas,
                             StructureManager structures, ChunkAccess chunk, GenerationStep.Carving paso) {
    }

    @Override
    public void buildSurface(WorldGenRegion region, StructureManager structures, RandomState randomState, ChunkAccess chunk) {
    }

    @Override
    public void spawnOriginalMobs(WorldGenRegion region) {
    }

    @Override
    public int getGenDepth() {
        return DatosContinente.ALTO;
    }

    @Override
    public int getSeaLevel() {
        return DatosContinente.MAR;
    }

    @Override
    public int getMinY() {
        return DatosContinente.MIN_Y;
    }

    @Override
    public int getSpawnHeight(LevelHeightAccessor nivel) {
        return 100;
    }

    @Override
    public void addDebugScreenInfo(List<String> info, RandomState randomState, BlockPos pos) {
        info.add("Tierras Veladas: " + Terreno.get().describir(pos.getX(), pos.getZ()));
    }
}
