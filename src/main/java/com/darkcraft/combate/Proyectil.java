package com.darkcraft.combate;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;

import java.util.function.Consumer;

/**
 * Lo que tiran los tiradores (parte 13e2): la flecha del arco largo y el virote de la ballesta. Vuelan como las flechas del juego
 * (con su peso: caen un poco y el aire las frena) y se clavan en lo que dan (se quedan 30 s); no se pueden coger.
 * <ul>
 * <li>Al que da le hacen su dano (el tipo {@code darkcraft:disparo}: escala con la dificultad, "fue abatido por..."), con lo del
 * jugador ({@link Defensa}): en guardia de delante lo para (con el escudo, todo) y la flecha rebota; rodando, en su ventana
 * {@code inmune}, <b>le atraviesa</b> (sigue su camino); si no, se tambalea.</li>
 * <li>A los suyos (los que salen del soldado hueco) no les hacen nada: rebotan en su armadura (el tirador no tira si hay uno en
 * medio).</li>
 * <li>Suena al clavarse (en carne, en madera o en piedra) y al pasar cerca (lo pone el cliente: {@link #alVolarCliente}).</li>
 * </ul>
 * Lo dibuja {@code client/combate/DibujoProyectil} (el dibujo de su objeto: {@link Armas#FLECHA} o {@link Armas#VIROTE}).
 */
public class Proyectil extends AbstractArrow {
    public static final ResourceKey<DamageType> DISPARO = ResourceKey.create(Registries.DAMAGE_TYPE,
            new ResourceLocation("darkcraft", "disparo"));
    public static final int FLECHA = 0, VIROTE = 1;
    /** Lo rapido que salen (bloques por tick): la flecha, 2,2 (44 m/s); el virote, 2,9. */
    public static final float VEL_FLECHA = 2.2F, VEL_VIROTE = 2.9F;
    /** Lo que se quedan clavadas (ticks). */
    public static final int CLAVADA = 600;
    /** Lo del aire (como las flechas del juego): lo que frena cada tick y lo que cae. */
    public static final double FRENA = 0.99, CAE = 0.05;

    private static final EntityDataAccessor<Byte> TIPO = SynchedEntityData.defineId(Proyectil.class, EntityDataSerializers.BYTE);

    /** Lo que hace en el cliente cada tick mientras vuela (el silbido al pasar cerca; lo pone el cliente). */
    public static Consumer<Proyectil> alVolarCliente = p -> {};
    /** (en el cliente) si ya ha silbado al pasar cerca. */
    public boolean silbo;

    /** Para la prueba: los que han salido, los que han dado, los que han atravesado a uno rodando y los que han rebotado. */
    public static int disparados, impactos, atravesados, rebotados;
    public static float ultimoDano = -1F;
    public static String ultimoImpacto = "";

    private float dano = 6.5F;
    private boolean rebotado, atraveso;
    private int clavada;

    public Proyectil(EntityType<? extends Proyectil> t, Level l) {
        super(t, l);
        pickup = Pickup.DISALLOWED;
    }

    /** Uno nuevo de `tirador`, en `donde`, hacia `dir` (normalizado) a su velocidad. */
    public static Proyectil de(Level l, LivingEntity tirador, int tipo, float dano, Vec3 donde, Vec3 dir) {
        Proyectil p = new Proyectil(Armas.PROYECTIL.get(), l);
        p.setOwner(tirador);
        p.entityData.set(TIPO, (byte) tipo);
        p.dano = dano;
        p.setPos(donde.x, donde.y, donde.z);
        float v = tipo == VIROTE ? VEL_VIROTE : VEL_FLECHA;
        p.setDeltaMovement(dir.scale(v));
        double h = dir.horizontalDistance();
        p.setYRot((float) Math.toDegrees(Math.atan2(dir.x, dir.z)));
        p.setXRot((float) Math.toDegrees(Math.atan2(dir.y, h)));
        p.yRotO = p.getYRot();
        p.xRotO = p.getXRot();
        disparados++;
        return p;
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(TIPO, (byte) FLECHA);
    }

    public int tipo() {
        return entityData.get(TIPO);
    }

    /** Si esta clavado (en el cliente, lo que ve el cliente). */
    public boolean clavado() {
        return inGround;
    }

    @Override
    protected ItemStack getPickupItem() {
        return ItemStack.EMPTY;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && !inGround) alVolarCliente.accept(this);
    }

    /** Clavada, se va a los {@link #CLAVADA} ticks (las del juego, al minuto). */
    @Override
    protected void tickDespawn() {
        if (++clavada >= CLAVADA) discard();
    }

    /** A uno que rueda (en su ventana inmune) le atraviesa; las que han rebotado ya no dan a nadie. */
    @Override
    protected boolean canHitEntity(Entity e) {
        if (rebotado || !super.canHitEntity(e)) return false;
        if (e instanceof Player p && !level().isClientSide && Combate.inmune(p, Combate.de(p))) {
            if (!atraveso) atravesados++;
            atraveso = true;
            return false;
        }
        return true;
    }

    /** Si `e` es de los suyos (los enemigos de Dark Craft no se hacen dano entre ellos). */
    private boolean deLosSuyos(Entity e) {
        Entity d = getOwner();
        return d instanceof Criticable && e instanceof Criticable;
    }

    @Override
    protected void onHitEntity(EntityHitResult r) {
        if (level().isClientSide) return;
        Entity e = r.getEntity();
        Vec3 dir = getDeltaMovement().normalize();
        ServerLevel sl = (ServerLevel) level();
        if (deLosSuyos(e) || !(e instanceof LivingEntity s)) {
            rebotar(sl, Armas.FLECHA_ESCUDO.get());
            return;
        }
        Entity dueno = getOwner();
        DamageSource fuente = new DamageSource(level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DISPARO),
                this, dueno != null ? dueno : this);
        s.invulnerableTime = 0;
        boolean dio = Efectos.herir(s, fuente, dano);
        boolean parado = s instanceof Player p && Combate.de(p).bloqueadoEn == level().getGameTime();
        if (dio && !parado) {
            impactos++;
            ultimoDano = dano;
            ultimoImpacto = s.getName().getString();
            Vec3 donde = s.getBoundingBox().clip(position(), position().add(getDeltaMovement())).orElse(s.getBoundingBox().getCenter());
            sl.playSound(null, donde.x, donde.y, donde.z, Armas.FLECHA_CARNE.get(), SoundSource.HOSTILE, 1.0F,
                    0.92F + random.nextFloat() * 0.16F);
            Efectos.sangre(sl, donde, dir, 7 + (int) dano);
            discard();
            return;
        }
        // parado (en guardia, o con el escudo) o no le hizo nada: rebota y cae
        rebotar(sl, parado ? Armas.FLECHA_ESCUDO.get() : Armas.FLECHA_PIEDRA.get());
    }

    /** Rebota (hacia atras, flojo, y cae): ya no da a nadie. */
    private void rebotar(ServerLevel sl, SoundEvent sonido) {
        rebotados++;
        rebotado = true;
        Vec3 v = getDeltaMovement();
        setDeltaMovement(v.scale(-0.12).add((random.nextDouble() - 0.5) * 0.12, 0.12, (random.nextDouble() - 0.5) * 0.12));
        setYRot(getYRot() + 180F + (random.nextFloat() - 0.5F) * 60F);
        yRotO = getYRot();
        sl.playSound(null, getX(), getY(), getZ(), sonido, SoundSource.HOSTILE, 0.9F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected void onHitBlock(BlockHitResult r) {
        BlockState st = level().getBlockState(r.getBlockPos());
        setSoundEvent(sonidoDe(st, r.getBlockPos()));
        super.onHitBlock(r);
    }

    /** El sonido de clavarse en un bloque: en madera, hojas o lo blando, la madera; en lo demas, la piedra. */
    private SoundEvent sonidoDe(BlockState st, BlockPos b) {
        SoundType t = st.getSoundType(level(), b, this);
        boolean madera = t == SoundType.WOOD || t == SoundType.BAMBOO_WOOD || t == SoundType.CHERRY_WOOD || t == SoundType.NETHER_WOOD
                || t == SoundType.GRASS || t == SoundType.GRAVEL || t == SoundType.SAND || t == SoundType.WOOL
                || t == SoundType.ROOTED_DIRT || t == SoundType.MOSS || t == SoundType.AZALEA_LEAVES || t == SoundType.SNOW;
        return madera ? Armas.FLECHA_MADERA.get() : Armas.FLECHA_PIEDRA.get();
    }

    @Override
    protected SoundEvent getDefaultHitGroundSoundEvent() {
        return Armas.FLECHA_MADERA.get();
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Tipo", (byte) tipo());
        tag.putFloat("Dano", dano);
        tag.putInt("Clavada", clavada);
        tag.putBoolean("Rebotado", rebotado);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(TIPO, tag.getByte("Tipo"));
        if (tag.contains("Dano")) dano = tag.getFloat("Dano");
        clavada = tag.getInt("Clavada");
        rebotado = tag.getBoolean("Rebotado");
    }

    /**
     * Donde da (y cuando) uno que sale de `desde` hacia `dir` a la velocidad `v`, al llegar a lo lejos que esta `hasta` (lo de lado):
     * la altura a la que pasa por ahi y los ticks; con el mismo aire que en el juego (cada tick: se mueve, frena y cae).
     */
    public static double[] alcanza(Vec3 desde, Vec3 dir, float v, Vec3 hasta) {
        double lejos = Math.hypot(hasta.x - desde.x, hasta.z - desde.z);
        double x = 0, y = desde.y;
        double vh = Math.hypot(dir.x, dir.z) * v, vy = dir.y * v;
        for (int n = 1; n <= 120; n++) {
            double nx = x + vh, ny = y + vy;
            if (nx >= lejos) {
                double f = vh > 1e-6 ? (lejos - x) / vh : 0;
                return new double[]{y + vy * f, n - 1 + f};
            }
            x = nx;
            y = ny;
            vh *= FRENA;
            vy = vy * FRENA - CAE;
        }
        return new double[]{y, 120};
    }

    /**
     * La direccion para dar en `a` desde `desde` a la velocidad `v` (con lo que cae: se apunta algo por encima). Tres pasadas: se
     * mira a que altura pasaria y se corrige.
     */
    public static Vec3 apuntar(Vec3 desde, Vec3 a, float v) {
        Vec3 punto = a;
        Vec3 dir = a.subtract(desde).normalize();
        for (int k = 0; k < 4; k++) {
            double[] r = alcanza(desde, dir, v, a);
            double falta = a.y - r[0];
            punto = punto.add(0, falta, 0);
            dir = punto.subtract(desde).normalize();
        }
        return dir;
    }

    /** Los ticks que tarda en llegar a lo que esta a `lejos` bloques (de lado) a la velocidad v. */
    public static double ticksHasta(double lejos, float v) {
        double s = 1 - lejos * (1 - FRENA) / v;
        if (s <= 0.05) return 120;
        return Math.log(s) / Math.log(FRENA);
    }
}
