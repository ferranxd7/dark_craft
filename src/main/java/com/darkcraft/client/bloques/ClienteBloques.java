package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Bloques;
import com.darkcraft.bloques.CatalogoBloques;
import com.darkcraft.bloques.Contenedores;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.world.level.ColorResolver;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.event.RegisterColorHandlersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

import java.util.ArrayList;
import java.util.List;

/**
 * Lo de los bloques que solo existe en el cliente: la pantalla de los arcones (parte 8l) y el tinte de la lamina de agua del
 * suelo encharcado (parte 9k: el color del agua del bioma mezclado con el de su niebla).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteBloques {
    private ClienteBloques() {}

    /** El color de la lamina en el inventario (no hay bioma): el agua de la cienaga, algo mas clara. */
    private static final int AGUA_OBJETO = 0x5a6e48;

    /** Los cargadores de los modelos de las rampas (parte 10a: {@code "loader": "darkcraft:rampa"}) y de las tallas (fase 3:
     * {@code "loader": "darkcraft:talla"}). */
    @SubscribeEvent
    public static void alRegistrarCargadores(ModelEvent.RegisterGeometryLoaders e) {
        e.register("rampa", ModeloRampa.CARGADOR);
        e.register("talla", ModeloTalla.CARGADOR);
        e.register("poligonos", ModeloPoligonos.CARGADOR);
    }

    /** Los barcos (parte 10w): su ancla dibuja el barco entero. */
    @SubscribeEvent
    public static void alRegistrarDibujos(net.minecraftforge.client.event.EntityRenderersEvent.RegisterRenderers e) {
        e.registerBlockEntityRenderer(com.darkcraft.bloques.Barcos.ENTIDAD.get(), RenderBarco::new);
        e.registerEntityRenderer(com.darkcraft.bloques.Barcos.NAVEGANTE.get(), ClienteBarcos.Dibujo::new);
    }

    /** Tras recargar los modelos, las mallas de los barcos se vuelven a hacer. */
    @SubscribeEvent
    public static void alHornear(ModelEvent.BakingCompleted e) {
        RenderBarco.olvidar();
    }

    @SubscribeEvent
    public static void alPreparar(FMLClientSetupEvent e) {
        e.enqueueWork(() -> MenuScreens.register(Contenedores.MENU_ARCON.get(), PantallaArcon::new));
    }

    /** Los bloques encharcados (forma @). */
    private static Block[] encharcados() {
        List<Block> l = new ArrayList<>();
        for (CatalogoBloques.Material m : CatalogoBloques.MATERIALES)
            if (m.formas().equals("@")) l.add(Bloques.de(m.id()));
        return l.toArray(new Block[0]);
    }

    /**
     * El tinte de la lamina: el agua del bioma mezclada con el color de su niebla (el cielo que se refleja). Con el agua sola
     * (la de la cienaga es oliva oscuro) la lamina no se veia sobre el barro.
     */
    private static final ColorResolver LAMINA = (bioma, x, z) -> mezcla(bioma.getWaterColor(), bioma.getFogColor(), 0.55);

    private static int mezcla(int a, int b, double t) {
        int r = (int) Math.round(((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int g = (int) Math.round(((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = (int) Math.round((a & 255) * (1 - t) + (b & 255) * t);
        return r << 16 | g << 8 | bl;
    }

    /**
     * El tinte de la lamina tambien se pide fuera del dibujo del terreno (las particulas del suelo al correr por encima): el
     * juego solo guarda tintes de los {@code ColorResolver} registrados y, sin registrar el nuestro, se cerraba
     * (NullPointerException en {@code ClientLevel.getBlockTint} al correr por la cienaga; informe del 29-11-2026).
     */
    @SubscribeEvent
    public static void alRegistrarTintes(RegisterColorHandlersEvent.ColorResolvers e) {
        e.register(LAMINA);
    }

    @SubscribeEvent
    public static void alColorearBloques(RegisterColorHandlersEvent.Block e) {
        e.register((st, nivel, pos, tinte) -> {
            if (tinte != 0) return -1;
            if (nivel == null || pos == null) return AGUA_OBJETO;
            try {
                return nivel.getBlockTint(pos, LAMINA);
            } catch (RuntimeException ex) {
                return AGUA_OBJETO;     // por si acaso: nunca cerrar el juego por un color
            }
        }, encharcados());
    }

    @SubscribeEvent
    public static void alColorearObjetos(RegisterColorHandlersEvent.Item e) {
        e.register((pila, tinte) -> tinte == 0 ? AGUA_OBJETO : -1, encharcados());
    }
}
