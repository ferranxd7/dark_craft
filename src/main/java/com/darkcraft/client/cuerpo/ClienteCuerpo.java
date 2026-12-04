package com.darkcraft.client.cuerpo;

import com.darkcraft.DarkCraftMod;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.Pose;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * El cuerpo de Dark Craft en lugar del modelo del juego (parte 13a2): cada jugador se dibuja con {@link DibujoCuerpo}. Dormido,
 * nadando a toda prisa, con las alas o girando con el tridente, todavia el del juego (esas poses vendran despues). Si algo falla
 * al dibujarlo, el del juego (y no se intenta mas: {@link #roto}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class ClienteCuerpo {
    private ClienteCuerpo() {}

    /** Si el cuerpo de Dark Craft ha fallado (entonces, el del juego). */
    public static boolean roto;
    /** Cuantos jugadores se han dibujado con el (para la prueba). */
    public static int dibujados;

    public static boolean propio(AbstractClientPlayer p) {
        if (roto || p.isSleeping() || p.isFallFlying() || p.isAutoSpinAttack() || p.isVisuallySwimming()) return false;
        Pose po = p.getPose();
        return po != Pose.SWIMMING && po != Pose.SLEEPING && po != Pose.FALL_FLYING && po != Pose.SPIN_ATTACK;
    }

    @SubscribeEvent
    public static void alDibujarJugador(RenderPlayerEvent.Pre e) {
        if (!(e.getEntity() instanceof AbstractClientPlayer p) || !propio(p)) return;
        try {
            DibujoCuerpo.dibujar(p, e.getPartialTick(), e.getPoseStack(), e.getMultiBufferSource(), e.getPackedLight(), e.getRenderer());
            dibujados++;
            e.setCanceled(true);
        } catch (Throwable ex) {
            roto = true;
            DarkCraftMod.LOGGER.error("[Dark Craft] el cuerpo del jugador ha fallado; se dibuja el del juego", ex);
        }
    }
}
