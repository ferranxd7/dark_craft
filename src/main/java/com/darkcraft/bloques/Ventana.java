package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * La ventana de las casas de la ciudad baja (parte 10q; respuesta 36 del formulario de 50: "ventanas encendidas de noche"): un
 * {@link Adorno} con la propiedad {@code encendida}. De noche se enciende sola (el vidrio ambar a plena luz y da luz 10) y de
 * dia se apaga; cada una a su rato (con los ticks al azar: al anochecer se van encendiendo una a una en un par de minutos).
 * No todas: segun su sitio, unas no se encienden nunca (cuartos vacios), otras se apagan pasada la medianoche y las demas
 * siguen encendidas hasta el alba.
 */
public class Ventana extends Adorno {
    public static final BooleanProperty ENCENDIDA = BooleanProperty.create("encendida");

    public Ventana(Properties p, VoxelShape norte, String opciones) {
        super(p.randomTicks().lightLevel(st -> st.hasProperty(ENCENDIDA) && st.getValue(ENCENDIDA) ? 10 : 0), norte, opciones);
        registerDefaultState(defaultBlockState().setValue(ENCENDIDA, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(ENCENDIDA);
    }

    /** Si la ventana de este sitio tiene que estar encendida a esta hora del dia (0-24000). */
    public static boolean toca(BlockPos pos, long hora) {
        long t = Math.floorMod(hora, 24000L);
        boolean noche = t >= 12700 && t < 23100;
        if (!noche) return false;
        // (parte 12h: las del castillo, que esta abandonado —respuesta 32—, nunca)
        if (delCastillo(pos)) return false;
        // el mismo numero para las dos ventanas de una ventana alta (la de abajo y la de arriba) y las de al lado
        int h = (int) (net.minecraft.util.Mth.getSeed(pos.getX() >> 1, pos.getY() >> 2, pos.getZ() >> 1) >>> 33) & 1023;
        if (h < 260) return false;                     // cuartos vacios: nunca
        if (h < 560) return t < 18000 + (h - 260) * 6; // se apagan pasada la medianoche, cada una a su hora
        return true;
    }

    private static volatile com.darkcraft.mapa.ObrasDatos.Obra castillo;
    private static final ThreadLocal<int[]> TRAMOS = ThreadLocal.withInitial(() -> new int[2 * 4096]);

    /** Si en este sitio la ventana es del castillo (la puso su obra, {@code puerto_castillo}). */
    static boolean delCastillo(BlockPos p) {
        com.darkcraft.mapa.ObrasDatos.Obra o = castillo;
        if (o == null) {
            for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
                if (ob.nombre.equals("puerto_castillo")) o = ob;
            if (o == null) return false;
            castillo = o;
        }
        int x = p.getX(), y = p.getY(), z = p.getZ();
        if (x < o.x0 || x >= o.x0 + o.sx || z < o.z0 || z >= o.z0 + o.sz || y < o.y0 || y >= o.y0 + o.sy) return false;
        int[] t = TRAMOS.get();
        int n = o.tramos(x, z, t);
        int yy = o.y0;
        for (int k = 0; k < n; k++) {
            if (y < yy + t[2 * k]) return t[2 * k + 1] > 1;
            yy += t[2 * k];
        }
        return false;
    }

    /**
     * Todas las ventanas de los chunks cargados a {@code radio} chunks de {@code c}, como tocan a la hora de ahora (para las
     * capturas de la prueba: con los ticks al azar tardan un par de minutos). Devuelve cuantas hay y cuantas encendidas.
     */
    public static int[] actualizarAlrededor(ServerLevel nivel, BlockPos c, int radio) {
        int hay = 0, encendidas = 0;
        long hora = nivel.getDayTime();
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int cx = (c.getX() >> 4) - radio; cx <= (c.getX() >> 4) + radio; cx++)
            for (int cz = (c.getZ() >> 4) - radio; cz <= (c.getZ() >> 4) + radio; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = nivel.getChunkSource().getChunkNow(cx, cz);
                if (ch == null) continue;
                net.minecraft.world.level.chunk.LevelChunkSection[] secs = ch.getSections();
                for (int s = 0; s < secs.length; s++) {
                    net.minecraft.world.level.chunk.LevelChunkSection sec = secs[s];
                    if (sec == null || sec.hasOnlyAir() || !sec.maybeHas(b -> b.getBlock() instanceof Ventana)) continue;
                    int y0 = nivel.getSectionYFromSectionIndex(s) << 4;
                    for (int lx = 0; lx < 16; lx++)
                        for (int ly = 0; ly < 16; ly++)
                            for (int lz = 0; lz < 16; lz++) {
                                BlockState st = sec.getBlockState(lx, ly, lz);
                                if (!(st.getBlock() instanceof Ventana)) continue;
                                q.set(cx * 16 + lx, y0 + ly, cz * 16 + lz);
                                boolean quiere = toca(q, hora);
                                hay++;
                                if (quiere) encendidas++;
                                if (quiere != st.getValue(ENCENDIDA))
                                    nivel.setBlock(q.immutable(), st.setValue(ENCENDIDA, quiere), Block.UPDATE_CLIENTS);
                            }
                }
            }
        return new int[]{hay, encendidas};
    }

    @Override
    public void randomTick(BlockState st, ServerLevel nivel, BlockPos pos, RandomSource r) {
        boolean quiere = toca(pos, nivel.getDayTime());
        // (sin avisar a los vecinos: las jardineras y los cuadros colgados delante no se miran otra vez)
        if (quiere != st.getValue(ENCENDIDA)) nivel.setBlock(pos, st.setValue(ENCENDIDA, quiere), Block.UPDATE_CLIENTS);
    }
}
