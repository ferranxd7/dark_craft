package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * El combate en el servidor (partes 13a3 y 13a4): lo que pide cada jugador ({@link #pide}: si se puede, empieza y se cuenta a
 * todos; si aun no, se guarda), y cada tick el aguante que se recupera, lo guardado (en cuanto se pueda), el fuerte que se suelta
 * solo al cargarlo del todo, el sonido del tajo al empezar a cortar y el barrido de la hoja ({@link Combate#barrer}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class CombateServidor {
    private CombateServidor() {}

    /** Golpes (y rodadas) empezados en el servidor (para la prueba). */
    public static int empezados;

    public static void pide(ServerPlayer p, RedCombate.Pide m) {
        if (!p.isAlive() || p.isSpectator()) return;
        Combate.Estado e = Combate.de(p);
        double ahora = p.level().getGameTime();
        String clip = Combate.decidir(p, e, m.peticion(), ahora, m.corriendo(), Mth.wrapDegrees(m.yaw()));
        if (clip == null) {
            if (e.guardada == m.peticion()) e.guardadaYaw = Mth.wrapDegrees(m.yaw());
            return;
        }
        empezar(p, e, clip, ahora, Mth.wrapDegrees(m.yaw()));
    }

    /** Empieza lo decidido: deja la guardia, mira hacia alli, gasta el aguante, suena (rodar) y se cuenta a todos. */
    static void empezar(ServerPlayer p, Combate.Estado e, String clip, double ahora, float yaw) {
        if (p.isUsingItem()) p.stopUsingItem();
        boolean rueda = clip.equals("rodar") || clip.equals("paso_atras");
        // el critico: mirando al enemigo, que se pone en su sitio (parte 13b3)
        Critico.Objetivo o = Critico.es(clip) ? e.objetivo : null;
        e.objetivo = null;
        if (o != null) yaw = o.yaw();
        if (!rueda) {
            p.setYRot(yaw);
            p.setYHeadRot(yaw);
        }
        Combate.empezar(e, clip, ahora, yaw);
        if (o != null) Critico.empezar(p, e, o);
        Combate.gastar(e, Combate.coste(p, clip), ahora);
        empezados++;
        if (rueda)
            p.level().playSound(null, p.getX(), p.getY() + 0.4, p.getZ(), clip.equals("rodar") ? Armas.RODAR.get() : Armas.PASO_ATRAS.get(),
                    SoundSource.PLAYERS, 0.8F, 0.94F + p.getRandom().nextFloat() * 0.12F);
        RedCombate.contar(p, e);
    }

    @SubscribeEvent
    public static void alTick(TickEvent.PlayerTickEvent ev) {
        if (ev.phase != TickEvent.Phase.END || !(ev.player instanceof ServerPlayer p)) return;
        Combate.Estado e = Combate.de(p);
        double ahora = p.level().getGameTime();
        // el aguante se recupera (con la guardia, menos)
        Combate.recuperar(p, e, ahora);
        Animaciones.Clip c = Combate.clipActual(p, e);
        if (c == null && e.guardada == null) return;
        // lo guardado, en cuanto se pueda (si aun no, decidir lo vuelve a guardar)
        if (e.guardada != null) {
            Combate.Peticion g = e.guardada;
            e.guardada = null;
            boolean rueda = g == Combate.Peticion.RODAR || g == Combate.Peticion.PASO_ATRAS;
            String clip = Combate.decidir(p, e, g, ahora, p.isSprinting(), rueda ? e.guardadaYaw : e.yaw);
            if (clip != null) {
                empezar(p, e, clip, ahora, rueda ? e.guardadaYaw : e.yaw);
                c = Combate.clipActual(p, e);
            }
        }
        if (c == null) return;
        // el fuerte, cargado del todo: se suelta solo
        if (c.nombre.endsWith("_pesado_carga") && (ahora - e.cargaInicio) / 20.0 >= Combate.CARGA_MAX) {
            String clip = Combate.decidir(p, e, Combate.Peticion.SOLTAR, ahora, false);
            if (clip != null) {
                empezar(p, e, clip, ahora, e.yaw);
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
        Critico.tick(p, e, c);
    }
}
