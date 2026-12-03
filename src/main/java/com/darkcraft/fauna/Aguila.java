package com.darkcraft.fauna;

import com.darkcraft.mapa.Puerto;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * El aguila (parte 11h: "que vuelen en circulos y cacen"): da vueltas en circulos anchos (de 14 a 30), planeando y aleteando
 * solo al subir; desde la parte 12d (respuestas 53 y 54: "las aguilas en los acantilados", "solo las gaviotas se posan"), solo
 * delante de los acantilados del norte y del sur de la Ciudad Portuaria ({@link #acantilado}), sobre el mar, entre 50 y 190 por
 * encima del agua (a lo largo de la pared, por debajo de lo alto), y no se posa nunca. A ratos busca una gaviota por debajo (a
 * menos de 48 de lado) y se tira a por ella en picado (la alcanza y la mata con las garras) y despues vuelve a subir. Grita de
 * vez en cuando. Si un jugador le hace dano, se tira a por el tres veces (garras) y se va; si esta muy herida, huye.
 */
public class Aguila extends Ave {
    /** La gaviota que caza, los ticks que lleva y el jugador al que ataca (con los ataques que le quedan y lo que descansa). */
    private Gaviota presa;
    private int caza;
    private LivingEntity enemigo;
    private int ataques, descanso;
    /** Las gaviotas cazadas (para la prueba). */
    public static int capturas;

    public Aguila(EntityType<? extends Aguila> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 14.0).add(Attributes.MOVEMENT_SPEED, 0.2)
                .add(Attributes.ATTACK_DAMAGE, 4.0).add(Attributes.FOLLOW_RANGE, 48.0);
    }

    @Override
    protected double distanciaDibujo() {
        return 176;
    }

    @Override
    protected double velocidad() {
        return 0.3;
    }

    @Override
    protected double giro() {
        return 0.05;
    }

    @Override
    protected double minimoSobreSuelo() {
        return 14;
    }

    /** Sobre el mar de delante de los acantilados (el suelo es el agua): de 50 a 190 por encima. */
    @Override
    protected double altoNuevo() {
        return 50 + random.nextDouble() * 140;
    }

    @Override
    protected double radioNuevo() {
        return 14 + random.nextDouble() * 16;
    }

    /** (parte 12d) Si el tramo {@code zf} del frente es de los acantilados (los del norte, hasta el astillero, y los del sur, desde
     * el puerto). */
    public static boolean acantilado(double zf) {
        return zf <= -4960 || zf >= -3320;
    }

    /** El circulo, entero sobre el mar de delante de un acantilado (de 6 a 100 del pie): el centro se mueve lo que haga falta; si
     * no queda delante de un acantilado, vuelve a casa. */
    @Override
    protected Vec3 ajustarCentro(Vec3 c, double radio) {
        double[] o = new double[6];
        if (!Puerto.frente(c.x, c.z, 900, o) || !acantilado(o[2])) return casa;
        double d = o[0], dn = Mth.clamp(d, -100, -(radio + 6));
        if (dn == d) return c;
        return new Vec3(c.x + o[4] * (dn - d), c.y, c.z + o[5] * (dn - d));
    }

    @Override
    protected int tiempoPosada() {
        return level().isDay() ? 600 + random.nextInt(1800) : 3000 + random.nextInt(4000);
    }

    /** No se posa nunca (parte 12d: "solo las gaviotas se posan"). */
    @Override
    protected double valorPosadero(BlockPos donde, BlockState st, int y, boolean agua) {
        return Double.NaN;
    }

    @Override
    protected void pensarEnVuelo() {
        double r = random.nextDouble();
        espera = 300 + random.nextInt(500);
        if (r < 0.45 && level().isDay() && buscarPresa()) return;
        nuevoCirculo(position(), false);
    }

    /** Una gaviota por debajo, a menos de 48 de lado (y hasta 200 mas abajo: vuela alto, delante de los acantilados). */
    public boolean buscarPresa() {
        Gaviota mejor = null;
        double mejorD = Double.MAX_VALUE;
        for (Gaviota g : level().getEntitiesOfClass(Gaviota.class, getBoundingBox().inflate(48, 200, 48))) {
            if (!g.isAlive() || g.getY() > getY() + 2) continue;
            double d = g.distanceToSqr(this);
            if (d < mejorD) {
                mejorD = d;
                mejor = g;
            }
        }
        if (mejor == null) return false;
        presa = mejor;
        caza = 0;
        gritar();
        return true;
    }

    /** Para la prueba: cazar esta gaviota ya. */
    public void cazar(Gaviota g) {
        presa = g;
        caza = 0;
        posadero = null;
        if (posada()) despegar(null);
    }

    public boolean cazando() {
        return presa != null;
    }

    @Override
    protected void customServerAiStep() {
        if (casa == null) casa = position();
        if (enemigo != null && volando()) {
            atacar();
            return;
        }
        if (presa != null && volando()) {
            perseguir();
            return;
        }
        super.customServerAiStep();
    }

    /** La caza: a por la gaviota (un poco por delante de donde va), en picado si baja; al llegar, las garras. */
    private void perseguir() {
        setNoGravity(true);
        if (!presa.isAlive() || presa.isRemoved() || ++caza > 240 || presa.distanceToSqr(this) > 80 * 80) {
            presa = null;
            subir();
            return;
        }
        Vec3 obj = presa.position().add(presa.getDeltaMovement().scale(5)).add(0, 0.25, 0);
        volarHacia(obj, 0.72, 0.2);
        ponerEstado(vel.y < -0.22 ? PICADO : VUELA);
        if (presa.distanceToSqr(this) < 1.7 * 1.7) {
            if (presa.hurt(damageSources().mobAttack(this), 10F) && !presa.isAlive()) capturas++;
            level().broadcastEntityEvent(this, EV_OTRO);
            presa = null;
            subir();
        }
    }

    /** Contra el jugador que le ha hecho dano: tres pasadas con las garras (entre una y otra sube un poco) y se va. */
    private void atacar() {
        setNoGravity(true);
        if (!enemigo.isAlive() || enemigo.isRemoved() || ataques <= 0 || enemigo.distanceToSqr(this) > 56 * 56
                || enemigo instanceof Player p && (p.isCreative() || p.isSpectator())) {
            enemigo = null;
            subir();
            return;
        }
        if (descanso > 0) {
            descanso--;
            Vec3 lejos = position().subtract(enemigo.position()).multiply(1, 0, 1).normalize();
            volarHacia(position().add(lejos.scale(3)).add(0, 2.5, 0), 0.4, 0.12);
            ponerEstado(VUELA);
            return;
        }
        volarHacia(enemigo.getEyePosition(), 0.62, 0.2);
        ponerEstado(vel.y < -0.22 ? PICADO : VUELA);
        if (distanceTo(enemigo) < 2.0) {
            doHurtTarget(enemigo);
            level().broadcastEntityEvent(this, EV_OTRO);
            ataques--;
            descanso = 45;
        }
    }

    /** Vuelve a lo alto despues de cazar o de atacar. */
    private void subir() {
        nuevoCirculo(position(), true);
        aleteos = 40;
        espera = 300 + random.nextInt(400);
    }

    @Override
    protected void alHerir(Entity quien) {
        if (quien instanceof Player p && !p.isCreative() && !p.isSpectator() && getHealth() > getMaxHealth() * 0.35F) {
            enemigo = p;
            ataques = 3;
            descanso = 10;
            presa = null;
            posadero = null;
            if (!volando()) despegar(p);
            gritar();
        } else {
            enemigo = null;
            despegar(quien);
            // muy herida: lejos de alli
            if (quien != null) {
                Vec3 lejos = position().subtract(quien.position()).multiply(1, 0, 1).normalize();
                nuevoCirculo(position().add(lejos.scale(40)), true);
            }
        }
    }

    @Override
    protected Entity susto() {
        Player p = level().getNearestPlayer(this, 14);
        if (p != null && !p.isSpectator() && !(p.isCrouching() && distanceTo(p) > 7)) return p;
        return null;
    }

    @Override
    public void playAmbientSound() {
        // grita volando, no posada
        if (volando()) super.playAmbientSound();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 700;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return Fauna.AGUILA_GRITO.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource fuente) {
        return Fauna.AGUILA_DANO.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return Fauna.AGUILA_MUERTE.get();
    }

    @Override
    public float getVoicePitch() {
        return 0.95F + random.nextFloat() * 0.1F;
    }
}
