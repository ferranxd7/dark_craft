package com.darkcraft.client.enemigos;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.enemigos.Enemigos;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Los enemigos en el cliente (parte 13b): como se dibuja cada uno. */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteEnemigos {
    private ClienteEnemigos() {}

    @SubscribeEvent
    public static void alRegistrarDibujos(EntityRenderersEvent.RegisterRenderers e) {
        e.registerEntityRenderer(Enemigos.SOLDADO_HUECO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.CABALLERO_ACORAZADO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.ALDEANO_ENLOQUECIDO.get(), DibujoHueco::new);
    }
}
