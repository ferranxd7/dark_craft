package com.darkcraft;

import com.mojang.logging.LogUtils;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;

/**
 * Dark Craft, empezado de cero el 28-11-2026: los bloques propios ({@link com.darkcraft.bloques.Bloques}, con su pestana del
 * creativo), el mapa (fase 2: {@link com.darkcraft.mapa.RegistroMapa}, el continente de las Tierras Veladas) y los animales de
 * la Ciudad Portuaria (parte 11h: {@link com.darkcraft.fauna.Fauna}). Los personajes y lo demas se iran haciendo por partes.
 */
@Mod(DarkCraftMod.MODID)
public final class DarkCraftMod {
    public static final String MODID = "darkcraft";
    public static final Logger LOGGER = LogUtils.getLogger();

    public DarkCraftMod() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        com.darkcraft.bloques.Bloques.registrar(modBus);
        com.darkcraft.mapa.RegistroMapa.registrar(modBus);
        com.darkcraft.fauna.Fauna.registrar(modBus);
        com.darkcraft.combate.Armas.registrar(modBus);
        com.darkcraft.enemigos.Enemigos.registrar(modBus);
        com.darkcraft.runas.Runas.registrar();
        MinecraftForge.EVENT_BUS.addListener(DarkCraftMod::alArrancarServidor);
    }

    /** La prueba automatica del servidor (solo en la CI, con -Ddarkcraft.ciTest=true). */
    private static void alArrancarServidor(ServerStartedEvent e) {
        if (Boolean.getBoolean("darkcraft.ciTest")) com.darkcraft.test.CiTest.run(e.getServer());
    }
}
