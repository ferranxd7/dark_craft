package com.darkcraft.fauna;

import com.darkcraft.mapa.Puerto;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * La gaviota (parte 11h): vuela en circulos de 7 a 20 de radio (de 6 a 22 por encima de lo que tenga debajo), planeando casi
 * siempre; desde la parte 12d (respuestas 52 y 54: "en la orilla y las playas, en los muelles y los barcos"; "solo las gaviotas
 * se posan, en los muelles y los barcos"), solo sobre el mar de delante de la costa y los muelles ({@link #zona}: nunca sobre la
 * ciudad ni el castillo), y se posa solo en los barcos y en los muelles (norays, el borde y el paseo, los pantalanes, cajas,
 * barriles y toldos de los puestos; {@link #valorPosadero}), donde grazna, picotea, mira y anda un poco. De noche se posa casi
 * siempre (si hay muelles o barcos cerca). Se va volando si se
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

    /** Lo de los muelles en lo que se posa (con lo de los barcos, {@code casco*}). */
    private static final java.util.regex.Pattern MUELLE = java.util.regex.Pattern.compile(
            "noray|losas_puerto.*|adoquin_puerto.*|madera_gris.*|sillar_puerto(_musgoso)?|caja_pescado|rollo_cuerda|red_.*|"
                    + "barril.*|caja|caja_vieja|toldo_.*");

    /** Lo lejos que llega tierra adentro (desde el frente de la costa) en el tramo {@code zf}: en el puerto, el cabo y el
     * astillero, hasta el paseo del muelle (12; las casas empiezan a 16); delante de los acantilados, solo el mar (-3). */
    public static double tope(double zf) {
        return zf > -4950 && zf < -3330 ? 12 : -3;
    }

    /** (parte 12d) Si un sitio es de las gaviotas: el mar de delante de la costa (hasta 140) y los muelles. */
    public static boolean zona(double x, double z) {
        double[] o = new double[6];
        return Puerto.frente(x, z, 400, o) && o[0] >= -140 && o[0] <= tope(o[2]);
    }

    /** El circulo, entero sobre el mar de delante o los muelles: el centro se mueve hacia el mar lo que haga falta. */
    @Override
    protected Vec3 ajustarCentro(Vec3 c, double radio) {
        double[] o = new double[6];
        if (!Puerto.frente(c.x, c.z, 600, o)) return casa;
        double max = Math.max(-130, tope(o[2]) - radio), d = o[0], dn = Mth.clamp(d, -130, max);
        if (dn == d) return c;
        return new Vec3(c.x + o[4] * (dn - d), c.y, c.z + o[5] * (dn - d));
    }

    @Override
    protected int muestrasPosadero() {
        return 48;
    }

    /** Solo en los barcos (lo que mas le gusta) y en los muelles (norays y lo demas): nunca en el agua, los tejados ni los
     * arboles. */
    @Override
    protected double valorPosadero(BlockPos donde, BlockState st, int y, boolean agua) {
        if (agua) return Double.NaN;
        double[] o = new double[6];
        if (!Puerto.frente(donde.getX() + 0.5, donde.getZ() + 0.5, 400, o) || o[0] > Math.min(12, tope(o[2]) + 2)) return Double.NaN;
        String id = BuiltInRegistries.BLOCK.getKey(st.getBlock()).getPath();
        if (id.startsWith("casco")) return 40 + y + random.nextDouble() * 6;
        if (id.equals("noray")) return 30 + y + random.nextDouble() * 6;
        if (MUELLE.matcher(id).matches()) return 10 + y + random.nextDouble() * 8;
        return Double.NaN;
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
