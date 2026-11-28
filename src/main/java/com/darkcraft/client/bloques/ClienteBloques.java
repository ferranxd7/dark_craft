package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Contenedores;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/** Lo de los bloques que solo existe en el cliente: la pantalla de los arcones (parte 8l). */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteBloques {
    private ClienteBloques() {}

    @SubscribeEvent
    public static void alPreparar(FMLClientSetupEvent e) {
        e.enqueueWork(() -> MenuScreens.register(Contenedores.MENU_ARCON.get(), PantallaArcon::new));
    }
}
