package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * El combate en el servidor (parte 13a3): lo que pide cada jugador ({@link #pide}: si se puede, empieza y se cuenta a todos; si
 * aun no, se guarda), y cada tick lo guardado (en cuanto se pueda), el fuerte que se suelta solo al cargarlo del todo, el sonido
 * del tajo al empezar a cortar y el barrido de la hoja ({@link Combate#barrer}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class CombateServidor {
    private CombateServidor() {}

    /** Golpes empezados en el servidor (para la prueba). */
    public static int empezados;

    public static void pide(ServerPlayer p, RedCombate.Pide m) {
        if (!p.isAlive() || p.isSpectator()) return;
        Combate.Estado e = Combate.de(p);
        double ahora = p.level().getGameTime();
        String clip = Combate.decidir(p, e, m.peticion(), ahora, m.corriendo());
        if (clip == null) return;
        float yaw = Mth.wrapDegrees(m.yaw());
        p.setYRot(yaw);
        p.setYHeadRot(yaw);
        Combate.empezar(e, clip, ahora, yaw);
        empezados++;
        RedCombate.contar(p, e);
    }

    @SubscribeEvent
    public static void alTick(TickEvent.PlayerTickEvent ev) {
        if (ev.phase != TickEvent.Phase.END || !(ev.player instanceof ServerPlayer p)) return;
        Combate.Estado e = Combate.de(p);
        Animaciones.Clip c = Combate.clipActual(p, e);
        if (c == null && e.guardada == null) return;
        double ahora = p.level().getGameTime();
        // lo guardado, en cuanto se pueda
        if (e.guardada != null && (c == null || c.combo == null || (ahora - e.inicio) / 20.0 >= c.combo[1])) {
            Combate.Peticion g = e.guardada;
            e.guardada = null;
            String clip = Combate.decidir(p, e, g, ahora, p.isSprinting());
            if (clip != null) {
                Combate.empezar(e, clip, ahora, e.yaw);
                empezados++;
                RedCombate.contar(p, e);
                c = Combate.clipActual(p, e);
            }
        }
        if (c == null) return;
        // el fuerte, cargado del todo: se suelta solo
        if (c.nombre.endsWith("_pesado_carga") && (ahora - e.cargaInicio) / 20.0 >= Combate.CARGA_MAX) {
            String clip = Combate.decidir(p, e, Combate.Peticion.SOLTAR, ahora, false);
            if (clip != null) {
                Combate.empezar(e, clip, ahora, e.yaw);
                RedCombate.contar(p, e);
                c = Combate.clipActual(p, e);
            }
        }
        if (c == null) return;
        // el sonido del tajo al empezar a cortar
        if (c.corta != null) {
            double corta = e.inicio + c.corta[0] * 20.0;
            if (ahora >= corta && ahora - 1 < corta) Combate.tajo(p, e, c);
        }
        Combate.barrer(p);
    }
}
