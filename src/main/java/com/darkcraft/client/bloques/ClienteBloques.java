package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Bloques;
import com.darkcraft.bloques.CatalogoBloques;
import com.darkcraft.bloques.Contenedores;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.renderer.BiomeColors;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterColorHandlersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

import java.util.ArrayList;
import java.util.List;

/**
 * Lo de los bloques que solo existe en el cliente: la pantalla de los arcones (parte 8l) y el tinte de la lamina de agua del
 * suelo encharcado (parte 9k: el color del agua del bioma, como el agua de verdad).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteBloques {
    private ClienteBloques() {}

    /** El color de la lamina en el inventario (no hay bioma): el agua de la cienaga, algo mas clara. */
    private static final int AGUA_OBJETO = 0x5a6e48;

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

    @SubscribeEvent
    public static void alColorearBloques(RegisterColorHandlersEvent.Block e) {
        e.register((st, nivel, pos, tinte) -> tinte != 0 ? -1
                : nivel != null && pos != null ? BiomeColors.getAverageWaterColor(nivel, pos) : AGUA_OBJETO, encharcados());
    }

    @SubscribeEvent
    public static void alColorearObjetos(RegisterColorHandlersEvent.Item e) {
        e.register((pila, tinte) -> tinte == 0 ? AGUA_OBJETO : -1, encharcados());
    }
}
