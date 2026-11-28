package com.darkcraft.mapa.dh;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.DatosContinente;
import com.darkcraft.mapa.FuenteRegiones;
import com.darkcraft.mapa.Lejanos;
import com.darkcraft.mapa.Terreno;
import com.seibel.distanthorizons.api.DhApi;
import com.seibel.distanthorizons.api.enums.worldGeneration.EDhApiDistantGeneratorMode;
import com.seibel.distanthorizons.api.enums.worldGeneration.EDhApiWorldGenerationStep;
import com.seibel.distanthorizons.api.enums.worldGeneration.EDhApiWorldGeneratorReturnType;
import com.seibel.distanthorizons.api.interfaces.block.IDhApiBiomeWrapper;
import com.seibel.distanthorizons.api.interfaces.block.IDhApiBlockStateWrapper;
import com.seibel.distanthorizons.api.interfaces.factories.IDhApiWrapperFactory;
import com.seibel.distanthorizons.api.interfaces.override.worldGenerator.IDhApiWorldGenerator;
import com.seibel.distanthorizons.api.interfaces.world.IDhApiLevelWrapper;
import com.seibel.distanthorizons.api.objects.data.DhApiTerrainDataPoint;
import com.seibel.distanthorizons.api.objects.data.IDhApiFullDataSource;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Consumer;

/**
 * El generador de la lejania de Distant Horizons para las Tierras Veladas (fase 2, parte 9d). Sin el, DH tiene que generar
 * los chunks de verdad para verlos de lejos (la "superficie aproximada" de DH sale del ruido de los generadores de
 * Minecraft, y el nuestro no lo tiene): lentisimo, y el arbol aureo no salia nunca. Con el, cada seccion de la lejania (64 x
 * 64 columnas de 1, 2, 4... bloques) sale directamente de {@link Lejanos} (el mismo terreno, los arboles y el arbol aureo)
 * en unas decenas de milisegundos, al detalle que pida DH: de lejos, columnas de muchos bloques sin pasar por los de cerca.
 *
 * <p>Solo se carga si esta Distant Horizons ({@link LejaniaDH}); usa su API (7.2): {@code generateLod} con datos de la API
 * ({@link EDhApiWorldGeneratorReturnType#API_DATA_SOURCES}). Lo que sale se marca como generado del todo (el paso
 * {@code LIGHT}): asi DH no lo vuelve a pedir. Cuando el jugador se acerca y se generan los chunks de verdad, DH los pone
 * encima (con los arboles de verdad).</p>
 */
public final class GeneradorLejano implements IDhApiWorldGenerator {
    /** Lo que lleva hecho (para la prueba y la pantalla de depurar). */
    public static final AtomicLong SECCIONES = new AtomicLong(), NANOS = new AtomicLong();
    private static final AtomicInteger FALLOS = new AtomicInteger();

    private final IDhApiBlockStateWrapper[] bloques;
    private final IDhApiBlockStateWrapper aire;
    private final IDhApiBiomeWrapper[] biomas;
    private final int[] luz;
    private final boolean[] deja;
    private final int minY, techo;

    public GeneradorLejano(IDhApiLevelWrapper nivel) {
        IDhApiWrapperFactory f = DhApi.Delayed.wrapperFactory;
        String[] ids = Lejanos.MATERIALES;
        bloques = new IDhApiBlockStateWrapper[ids.length];
        luz = new int[ids.length];
        deja = new boolean[ids.length];
        aire = f.getAirBlockStateWrapper();
        IDhApiBlockStateWrapper roca = null;
        for (int i = 0; i < ids.length; i++) {
            Block b = BuiltInRegistries.BLOCK.get(new ResourceLocation(ids[i]));
            BlockState s = b.defaultBlockState();
            luz[i] = s.getLightEmission();
            // lo que deja pasar la luz del cielo (el aire, el agua, las hojas, el hielo...) y lo que no (la roca, la tierra)
            deja[i] = b == Blocks.AIR || !s.canOcclude();
            if (i == Terreno.AIRE) {
                bloques[i] = aire;
                continue;
            }
            try {
                bloques[i] = f.getDefaultBlockStateWrapper(ids[i], nivel);
            } catch (Exception e) {
                DarkCraftMod.LOGGER.error("[lejania] Distant Horizons no conoce el bloque {}: se pone roca gris", ids[i], e);
            }
        }
        for (int i = 0; i < ids.length; i++)
            if (bloques[i] == null) {
                if (roca == null) roca = bloques[Terreno.ROCA_GRIS];
                bloques[i] = roca != null ? roca : aire;
            }
        biomas = new IDhApiBiomeWrapper[Terreno.BIOMAS];
        for (int i = 0; i < biomas.length; i++) {
            try {
                biomas[i] = f.getBiomeWrapper("darkcraft:" + FuenteRegiones.id(i), nivel);
            } catch (Exception e) {
                DarkCraftMod.LOGGER.error("[lejania] Distant Horizons no conoce el bioma darkcraft:{}", FuenteRegiones.id(i), e);
            }
        }
        for (int i = 0; i < biomas.length; i++) if (biomas[i] == null) biomas[i] = biomas[Terreno.BIOMA_MAR];
        minY = nivel.getMinHeight();
        techo = DatosContinente.MIN_Y + DatosContinente.ALTO;
    }

    @Override
    public byte getSmallestDataDetailLevel() {
        return 0;
    }

    @Override
    public byte getLargestDataDetailLevel() {
        return 12;
    }

    @Override
    public EDhApiWorldGeneratorReturnType getReturnType() {
        return EDhApiWorldGeneratorReturnType.API_DATA_SOURCES;
    }

    @Override
    public boolean runApiValidation() {
        return true;
    }

    @Override
    public CompletableFuture<Void> generateLod(int chunkX, int chunkZ, int lodX, int lodZ, byte detalle,
                                              IDhApiFullDataSource datos, EDhApiDistantGeneratorMode modo,
                                              ExecutorService hilos, Consumer<IDhApiFullDataSource> listo) {
        return CompletableFuture.runAsync(() -> {
            long t0 = System.nanoTime();
            try {
                llenar(chunkX * 16, chunkZ * 16, detalle, datos);
            } catch (RuntimeException e) {
                if (FALLOS.getAndIncrement() < 5)
                    DarkCraftMod.LOGGER.error("[lejania] la seccion {},{} (detalle {}) ha fallado", lodX, lodZ, detalle, e);
                throw e;
            }
            NANOS.addAndGet(System.nanoTime() - t0);
            SECCIONES.incrementAndGet();
            listo.accept(datos);
        }, hilos);
    }

    /** Llena la seccion de la esquina (x0, z0): las columnas de {@link Lejanos} pasadas a los datos de DH. */
    public void llenar(int x0, int z0, int detalle, IDhApiFullDataSource datos) {
        if (datos.getWidthInDataColumns() != Lejanos.LADO)
            throw new IllegalStateException("Distant Horizons pide secciones de " + datos.getWidthInDataColumns() + " columnas");
        List<DhApiTerrainDataPoint> lista = new ArrayList<>(32);
        Lejanos.get().seccion(x0, z0, detalle, (i, j, t, bioma) -> {
            lista.clear();
            IDhApiBiomeWrapper b = biomas[bioma];
            // de arriba abajo: el aire de encima, cada tramo y el aire de entre ellos
            int arriba = techo;
            for (int k = t.n - 1; k >= 0; k--) {
                int a = Math.max(Terreno.MIN_Y, t.y0[k]), z = Math.min(techo, t.y1[k] + 1);
                if (z <= a) continue;
                if (z < arriba) lista.add(DhApiTerrainDataPoint.create((byte) 0, 0, 15, z - minY, arriba - minY, aire, b));
                int m = t.mat[k];
                lista.add(DhApiTerrainDataPoint.create((byte) 0, luz[m], deja[m] ? 15 : 0, a - minY, Math.min(z, arriba) - minY,
                        bloques[m], b));
                arriba = a;
            }
            if (arriba > Terreno.MIN_Y)
                lista.add(DhApiTerrainDataPoint.create((byte) 0, 0, 0, Terreno.MIN_Y - minY, arriba - minY, aire, b));
            datos.setApiDataPointColumn(i, j, EDhApiWorldGenerationStep.LIGHT, lista);
        });
    }

    @Override
    public void preGeneratorTaskStart() {
    }

    @Override
    public void close() {
    }

    /** Para la prueba: lo que lleva hecho en esta partida. */
    public static String resumen() {
        long n = SECCIONES.get();
        return n + " secciones" + (n > 0 ? String.format(java.util.Locale.ROOT, " (%.1f ms cada una)", NANOS.get() / 1e6 / n) : "")
                + (FALLOS.get() > 0 ? ", " + FALLOS.get() + " fallos" : "");
    }
}
