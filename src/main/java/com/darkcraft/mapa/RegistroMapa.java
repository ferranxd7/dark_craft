package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;

/**
 * El mapa en el juego (fase 2): registra el generador ({@code darkcraft:continente}) y los biomas
 * ({@code darkcraft:regiones}); al crear un mundo nuevo pone el punto de aparicion (al principio del primer camino, en los
 * Prados de Velmora) y el borde del mundo (el continente: 24.000 x 24.000); y cambia la nieve y el hielo que pone el tiempo
 * (los de Minecraft) por los nuestros.
 */
public final class RegistroMapa {
    private RegistroMapa() {}

    private static final DeferredRegister<Codec<? extends ChunkGenerator>> GENERADORES =
            DeferredRegister.create(Registries.CHUNK_GENERATOR, DarkCraftMod.MODID);
    private static final DeferredRegister<Codec<? extends BiomeSource>> FUENTES =
            DeferredRegister.create(Registries.BIOME_SOURCE, DarkCraftMod.MODID);

    static {
        GENERADORES.register("continente", () -> GeneradorContinente.CODEC);
        FUENTES.register("regiones", () -> FuenteRegiones.CODEC);
    }

    public static void registrar(IEventBus modBus) {
        GENERADORES.register(modBus);
        FUENTES.register(modBus);
        Aire.registrar(modBus);
        MinecraftForge.EVENT_BUS.addListener(RegistroMapa::alCrearElMundo);
        MinecraftForge.EVENT_BUS.addListener(RegistroMapa::alArrancar);
        MinecraftForge.EVENT_BUS.addListener(RegistroMapa::alCambiarUnBloque);
        MinecraftForge.EVENT_BUS.addListener(Tormentas::alTick);
        MinecraftForge.EVENT_BUS.addListener(PantanoSangre::alTick);
        modBus.addListener(RegistroMapa::alPreparar);
    }

    /** La lejania (parte 9d): si esta Distant Horizons, nuestro generador de lo de lejos ({@code mapa.dh}). */
    private static void alPreparar(net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent e) {
        if (!net.minecraftforge.fml.ModList.get().isLoaded("distanthorizons")) return;
        try {
            com.darkcraft.mapa.dh.LejaniaDH.registrar();
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.error("[lejania] no se ha podido enganchar a Distant Horizons", t);
        }
    }

    /**
     * El sitio donde se aparece en un mundo nuevo: el primer punto del primer camino que esta en tierra firme y casi llano,
     * mirando hacia el arbol aureo (como al empezar en Elden Ring).
     */
    public static BlockPos aparicion(float[] mirada) {
        Terreno T = Terreno.get();
        int[] c = DatosContinente.CAMINOS[0];
        for (int i = 0; i + 3 < c.length; i += 2) {
            double ax = c[i], az = c[i + 1], bx = c[i + 2], bz = c[i + 3];
            double largo = Math.hypot(bx - ax, bz - az);
            for (double d = 0; d < largo; d += 8) {
                int x = (int) Math.round(ax + (bx - ax) * d / largo), z = (int) Math.round(az + (bz - az) * d / largo);
                Terreno.Columna col = T.columna(x, z);
                if (col.agua <= col.yTop + 1 && col.yTop >= DatosContinente.MAR + 3 && col.pendiente < 0.3) {
                    if (mirada != null) mirada[0] = (float) Math.toDegrees(Math.atan2(-(DatosContinente.ARBOL_X - x),
                            DatosContinente.ARBOL_Z - z));
                    return new BlockPos(x, col.yTop + 1, z);
                }
            }
        }
        return new BlockPos(c[0], 120, c[1]);
    }

    private static void alCrearElMundo(LevelEvent.CreateSpawnPosition e) {
        if (!(e.getLevel() instanceof ServerLevel nivel)) return;
        if (!(nivel.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
        float[] mirada = {0};
        BlockPos p = aparicion(mirada);
        e.getSettings().setSpawn(p, mirada[0]);
        nivel.getWorldBorder().setCenter(0, 0);
        nivel.getWorldBorder().setSize(DatosContinente.LADO);
        DarkCraftMod.LOGGER.info("[mapa] mundo nuevo de las Tierras Veladas: aparicion en {} (mirando a {}), borde de {}",
                p, mirada[0], DatosContinente.LADO);
        e.setCanceled(true);
    }

    /**
     * El borde del mundo: el continente (24.000 x 24.000). Al crear el mundo el juego lo vuelve a poner como estaba despues
     * del aviso de crear el punto de aparicion, asi que se pone al arrancar (solo si sigue el de siempre: si alguien lo
     * cambia, se respeta).
     */
    private static void alArrancar(net.minecraftforge.event.server.ServerStartedEvent e) {
        ServerLevel nivel = e.getServer().overworld();
        if (!(nivel.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
        net.minecraft.world.level.border.WorldBorder borde = nivel.getWorldBorder();
        if (borde.getSize() > 1_000_000) {
            borde.setCenter(0, 0);
            borde.setSize(DatosContinente.LADO);
            DarkCraftMod.LOGGER.info("[mapa] el borde del mundo, el del continente: {}", DatosContinente.LADO);
        }
        // los chunks de alrededor de la aparicion: el juego los deja cargados siempre (unos 2.000 con los que se estan
        // haciendo); en un mundo de 2.096 de alto (131 secciones por chunk) son cientos de megas para nada (parte 9f: el
        // cliente de la prueba se quedaba sin memoria)
        nivel.getChunkSource().removeRegionTicket(net.minecraft.server.level.TicketType.START,
                new net.minecraft.world.level.ChunkPos(nivel.getSharedSpawnPos()), 11, net.minecraft.util.Unit.INSTANCE);
        DarkCraftMod.LOGGER.info("[mapa] sin los chunks de la aparicion cargados siempre");
    }

    private static BlockState hielo, nieve;

    /** La nieve y el hielo que pone el tiempo (los de Minecraft) se cambian por los nuestros. */
    private static void alCambiarUnBloque(BlockEvent.NeighborNotifyEvent e) {
        BlockState s = e.getState();
        if (!s.is(Blocks.ICE) && !s.is(Blocks.SNOW)) return;
        if (!(e.getLevel() instanceof ServerLevel nivel)) return;
        if (hielo == null) {
            hielo = bloque("darkcraft:hielo").defaultBlockState();
            nieve = bloque("darkcraft:nieve_capa").defaultBlockState();
        }
        BlockPos p = e.getPos().immutable();
        nivel.getServer().execute(() -> {
            BlockState ahora = nivel.getBlockState(p);
            if (ahora.is(Blocks.ICE)) nivel.setBlock(p, hielo, 3);
            else if (ahora.is(Blocks.SNOW) && nieve.hasProperty(SnowLayerBlock.LAYERS))
                nivel.setBlock(p, nieve.setValue(SnowLayerBlock.LAYERS, ahora.getValue(SnowLayerBlock.LAYERS)), 3);
        });
    }

    private static Block bloque(String id) {
        return BuiltInRegistries.BLOCK.get(new ResourceLocation(id));
    }
}
