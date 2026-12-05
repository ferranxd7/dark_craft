package com.darkcraft.client.enemigos;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Proyectil;
import com.darkcraft.enemigos.ArqueroHueco;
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
        e.registerEntityRenderer(Enemigos.VERDUGO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.CARCELERO.get(), DibujoHueco::new);
        e.registerEntityRenderer(Enemigos.PERRO_GUERRA.get(), DibujoPerro::new);
        e.registerEntityRenderer(Enemigos.CABALLERO_GIGANTE.get(), c -> new DibujoHueco(c, 1.05F));
        e.registerEntityRenderer(Enemigos.SEGADOR.get(), c -> new DibujoHueco(c, 0.48F));
        e.registerEntityRenderer(Armas.PROYECTIL.get(), com.darkcraft.client.combate.DibujoProyectil::new);
    }

    /**
     * La ballesta armada (parte 13e1): la propiedad {@code darkcraft:armada} del objeto (su otro dibujo, con la cuerda en la nuez y
     * el virote): la del ballestero que la lleva si la tiene cargada; si no la lleva un ballestero, la del objeto (lo que tenga
     * apuntado: el jugador, mas adelante).
     */
    @SubscribeEvent
    public static void alPreparar(FMLClientSetupEvent e) {
        e.enqueueWork(() -> {
            // (parte 13e2b: al armarla y al disparar, lo que diga su animacion —{@link BallestaBallestero}—: en reposo, tensando,
            // con la cuerda en la nuez o armada)
            ItemProperties.register(Armas.BALLESTA.get(), new ResourceLocation(DarkCraftMod.MODID, "armada"),
                    (cosa, nivel, quien, semilla) -> quien instanceof BallesteroHueco b
                            ? (AnimadorHueco.de(b).armada >= 0F ? AnimadorHueco.de(b).armada : b.cargada() ? 1F : 0F)
                            : cosa.hasTag() && cosa.getTag().getBoolean("Armada") ? 1F : 0F);
            // (parte 13e2) el arco del arquero: 0 si la mano no tiene la cuerda (el dibujo con su cuerda); si no, lo tensado (el
            // dibujo sin cuerda: la pone {@link ArcoArquero})
            ItemProperties.register(Armas.ARCO_LARGO.get(), new ResourceLocation(DarkCraftMod.MODID, "tension"),
                    (cosa, nivel, quien, semilla) -> quien instanceof ArqueroHueco a ? AnimadorHueco.de(a).tension : 0F);
        });
        // el silbido de una flecha que pasa cerca (una vez cada una; no las de uno mismo)
        Proyectil.alVolarCliente = p -> {
            var mc = net.minecraft.client.Minecraft.getInstance();
            if (p.silbo || mc.level == null || p.getOwner() == mc.player) return;
            var cam = mc.gameRenderer.getMainCamera().getPosition();
            if (p.position().distanceToSqr(cam) > 4.5 * 4.5) return;
            p.silbo = true;
            mc.level.playLocalSound(p.getX(), p.getY(), p.getZ(), Armas.FLECHA_VUELO.get(), net.minecraft.sounds.SoundSource.HOSTILE,
                    1.0F, 0.9F + mc.level.random.nextFloat() * 0.2F, false);
        };
    }
}
