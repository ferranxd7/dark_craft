package com.darkcraft.client.combate;

import com.darkcraft.combate.Combate;
import com.darkcraft.combate.RedCombate;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;

/** Lo que llega del servidor del combate (parte 13a3): lo que empieza un jugador (tambien el de uno mismo: la hora buena). */
public final class RedCliente {
    private RedCliente() {}

    public static void empieza(RedCombate.Empieza m) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        Entity en = mc.level.getEntity(m.entidad());
        if (!(en instanceof Player p)) return;
        Combate.Estado e = Combate.de(p);
        if (m.clip() == null) {
            e.clip = null;
            return;
        }
        // el de uno mismo: si ya lo habia empezado (lo predicho), solo la hora y lo cargado
        boolean mismo = m.clip().equals(e.clip) && Math.abs(e.inicio - m.inicio()) < 8;
        if (!mismo) Combate.empezar(e, m.clip(), m.inicio(), m.yaw());
        else e.inicio = m.inicio();
        e.carga = m.carga();
        e.yaw = m.yaw();
    }
}
