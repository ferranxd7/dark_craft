package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Bloques;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Lo que se ve y se oye al dar un golpe (parte 13a3; el formulario de los enemigos: "particulas de sangre y manchas"): el sonido
 * (carne o, en el maniqui, madera y paja), la sangre que salta en la direccion del tajo y cae dejando manchas en el suelo
 * ({@link Particulas}), o la paja del maniqui; y el empujon, flojo (en Elden Ring un golpe casi no mueve).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class Efectos {
    private Efectos() {}

    /** Mientras da un golpe del combate (el empujon del juego se queda en un 30 %) o un critico (sin empujon: parte 13b3). */
    static boolean empujonFlojo, sinEmpujon;

    @SubscribeEvent
    public static void alEmpujar(LivingKnockBackEvent e) {
        if (sinEmpujon) e.setCanceled(true);
        else if (empujonFlojo) e.setStrength(e.getStrength() * 0.3F);
    }

    /**
     * Le hiere con el empujon del juego flojo (al 30 %, como los golpes del jugador): los golpes de los enemigos (parte 13d2; con el
     * del juego entero, cada golpe echaba al jugador a bloque y medio de un salto y el frenesi de los aldeanos no le llegaba).
     */
    public static boolean herir(LivingEntity s, net.minecraft.world.damagesource.DamageSource fuente, float dano) {
        empujonFlojo = true;
        try {
            return s.hurt(fuente, dano);
        } finally {
            empujonFlojo = false;
        }
    }

    public static void golpe(ServerLevel sl, LivingEntity s, Vec3 donde, Vec3 dir, float dano) {
        boolean maniqui = s instanceof Maniqui;
        sl.playSound(null, donde.x, donde.y, donde.z, maniqui ? Armas.GOLPE_MADERA.get() : Armas.GOLPE_CARNE.get(),
                SoundSource.PLAYERS, 1.0F, 0.9F + sl.random.nextFloat() * 0.2F);
        if (maniqui) {
            var paja = new BlockParticleOption(ParticleTypes.BLOCK, Bloques.de("fardo_paja").defaultBlockState());
            sl.sendParticles(paja, donde.x, donde.y, donde.z, 14, 0.15, 0.15, 0.15, 0.08);
            return;
        }
        // la sangre: gotas que salen hacia donde iba la hoja (y algo hacia fuera), mas cuanto mas fuerte el golpe
        sangre(sl, donde, dir, 8 + (int) Math.min(24, dano * 1.6F));
    }

    /** La sangre sola (sin el sonido): n gotas que salen hacia `dir` (y algo hacia fuera); las flechas, parte 13e2. */
    public static void sangre(ServerLevel sl, Vec3 donde, Vec3 dir, int n) {
        for (int i = 0; i < n; i++) {
            double vx = dir.x * 0.18 + (sl.random.nextDouble() - 0.5) * 0.22;
            double vy = 0.08 + sl.random.nextDouble() * 0.16;
            double vz = dir.z * 0.18 + (sl.random.nextDouble() - 0.5) * 0.22;
            sl.sendParticles(Particulas.SANGRE.get(), donde.x, donde.y, donde.z, 0, vx, vy, vz, 1.0);
        }
    }
}
