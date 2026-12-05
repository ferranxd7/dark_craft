package com.darkcraft.client.enemigos;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.combate.Armas;
import com.darkcraft.enemigos.BallesteroHueco;
import com.darkcraft.enemigos.Enemigos;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/** Los enemigos en el cliente (parte 13b): como se dibuja cada uno (y lo de sus armas que se ve segun lo que hacen). */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteEnemigos {
    private ClienteEnemigos() {}

    @SubscribeEvent
    public static void alRegistrarDibujos(EntityRenderersEvent.RegisterRenderers e) {
        e.registerEntityRenderer(Enemigos.SOLDADO_HUECO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.CABALLERO_ACORAZADO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.ALDEANO_ENLOQUECIDO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.BALLESTERO_HUECO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.ARQUERO_HUECO.get(), DibujoHueco::new);
    }

    /**
     * La ballesta armada (parte 13e1): la propiedad {@code darkcraft:armada} del objeto (su otro dibujo, con la cuerda en la nuez y
     * el virote): la del ballestero que la lleva si la tiene cargada; si no la lleva un ballestero, la del objeto (lo que tenga
     * apuntado: el jugador, mas adelante).
     */
    @SubscribeEvent
    public static void alPreparar(FMLClientSetupEvent e) {
        e.enqueueWork(() -> ItemProperties.register(Armas.BALLESTA.get(), new ResourceLocation(DarkCraftMod.MODID, "armada"),
                (cosa, nivel, quien, semilla) -> quien instanceof BallesteroHueco b ? (b.cargada() ? 1F : 0F)
                        : cosa.hasTag() && cosa.getTag().getBoolean("Armada") ? 1F : 0F));
    }
}
