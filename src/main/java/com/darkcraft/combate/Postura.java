package com.darkcraft.combate;

import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * La postura de los que pelean (parte 13a4): quien esta aturdido (con el golpe desviado; despues, con la guardia rota o la postura
 * rota) y hasta cuando. Aturdido no anda ni hace dano (sin que se vea nada del juego: los efectos van escondidos); los enemigos
 * de Dark Craft (parte 13b) tendran ademas su animacion y el golpe critico.
 */
public final class Postura {
    private Postura() {}

    private static final Map<LivingEntity, Long> ATURDIDOS = new WeakHashMap<>();

    public static synchronized void aturdir(LivingEntity e, int ticks) {
        ATURDIDOS.put(e, e.level().getGameTime() + ticks);
        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ticks, 9, false, false, false));
        e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, ticks, 9, false, false, false));
        if (e instanceof Mob m) m.getNavigation().stop();
    }

    public static synchronized boolean aturdido(LivingEntity e) {
        Long hasta = ATURDIDOS.get(e);
        return hasta != null && e.level().getGameTime() < hasta;
    }
}
