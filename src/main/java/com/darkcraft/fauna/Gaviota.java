package com.darkcraft.fauna;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/**
 * La gaviota (parte 11h): vuela en circulos de 7 a 20 de radio sobre el mar, el puerto y los acantilados (de 6 a 22 por encima
 * de lo que tenga debajo), planeando casi siempre; se posa en lo alto (tejados, muros, mastiles, norays: prefiere lo mas alto) o
 * en el agua, donde flota, y alli grazna, picotea, mira y anda un poco. De noche se posa casi siempre. Se va volando si se
 * acerca alguien (a 6; corriendo, a 10), un aguila (a 16) o un jabali (a 3), o si le hacen dano. Grazna a ratos (el sonido y
 * la cabeza arriba con el pico abierto). Muere de un par de golpes y suelta plumas.
 */
public class Gaviota extends Ave {
    public Gaviota(EntityType<? extends Gaviota> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 4.0).add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.FOLLOW_RANGE, 16.0);
    }

    @Override
    protected double distanciaDibujo() {
        return 96;
    }

    @Override
    protected double velocidad() {
        return 0.31;
    }

    @Override
    protected double giro() {
        return 0.08;
    }

    @Override
    protected double minimoSobreSuelo() {
        return 5;
    }

    @Override
    protected double altoNuevo() {
        return 6 + random.nextDouble() * 16;
    }

    @Override
    protected double radioNuevo() {
        return 7 + random.nextDouble() * 13;
    }

    @Override
    protected int tiempoPosada() {
        return level().isDay() ? 400 + random.nextInt(1200) : 2400 + random.nextInt(3600);
    }

    /** Lo mas alto (tejados, muros, mastiles) y, a veces, el agua; nunca los arboles. */
    @Override
    protected double valorPosadero(BlockState st, int y, boolean agua) {
        return agua ? y + 6 + random.nextDouble() * 10 : y + random.nextDouble() * 5;
    }

    @Override
    protected void pensarEnVuelo() {
        double r = random.nextDouble();
        if (r < (level().isDay() ? 0.42 : 0.9) && buscarPosadero(22)) return;
        nuevoCirculo(position(), random.nextDouble() < 0.35);
        espera = 200 + random.nextInt(400);
    }

    @Override
    protected Entity susto() {
        Player p = level().getNearestPlayer(this, 10);
        if (p != null && !p.isSpectator()) {
            double d = distanceTo(p);
            if (d < 6 && !(p.isCrouching() && d > 3) || p.isSprinting() && d < 10) return p;
        }
        for (Aguila a : level().getEntitiesOfClass(Aguila.class, getBoundingBox().inflate(16)))
            if (a.isAlive()) return a;
        for (Jabali j : level().getEntitiesOfClass(Jabali.class, getBoundingBox().inflate(3)))
            if (j.isAlive()) return j;
        return null;
    }

    @Override
    protected void enTierra() {
        super.enTierra();
        // picotea el suelo a ratos
        if (isAlive() && estado() == POSADA && onGround() && random.nextInt(240) == 0)
            level().broadcastEntityEvent(this, EV_OTRO);
    }

    @Override
    public int getAmbientSoundInterval() {
        return 400;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return Fauna.GAVIOTA_GRITO.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource fuente) {
        return Fauna.GAVIOTA_DANO.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return Fauna.GAVIOTA_MUERTE.get();
    }

    @Override
    public float getVoicePitch() {
        return 0.92F + random.nextFloat() * 0.16F;
    }
}
