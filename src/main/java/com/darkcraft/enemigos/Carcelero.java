package com.darkcraft.enemigos;

import com.darkcraft.combate.Arma;
import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Estados;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * El carcelero (parte 13f1; el formulario de los enemigos de la Ciudad Portuaria: "verdugos y carceleros"): el que guarda las
 * mazmorras del castillo, hueco como los soldados y gordo, con el farol en la mano: el jubon de cuero tachonado, la camisa
 * remangada, la cofia de cuero, las llaves y los grilletes colgados del cinturon. Su cuerpo sale de
 * {@code tools/enemigos/carcelero.py} (el esqueleto del soldado: valen sus reacciones, su muerte en ceniza y los criticos que
 * recibe), sus animaciones de {@code carcelero_mov.py} (la porra al hombro y el farol colgando; al ver a alguien levanta el farol
 * para ver) y lo dibuja {@code client/enemigos/DibujoHueco} (el farol, colgado y meciendose: {@code client/enemigos/FarolCarcelero}).
 *
 * <p>Lleva la porra herrada (aturde) o el bracamarte (sangra) en la derecha ({@link #variante}) y el farol en la izquierda; el cuero
 * pardo o negro ({@link #cuero}). Sus pasos, con las llaves que tintinean.
 *
 * <p>Su pelea (parte 13f2b; sus golpes, de {@code tools/enemigos/carcelero_pelea.py}): bruto y pesado. El porrazo (y a veces el
 * reves), el golpe de arriba abajo hasta el suelo, el farolazo (de cerca: el farol de lado a lado a la altura de la cara, quema) y
 * el barrigazo (se echa encima con la tripa por delante y aparta; tambien desde algo lejos). Lo de su arma: la porra aturde, el
 * bracamarte sangra.
 */
public class Carcelero extends SoldadoHueco {
    public static final int PORRA = 0, BRACAMARTE = 1;
    public static final int PARDO = 0, NEGRO = 1;
    /** Lo que se multiplica la velocidad: la ronda (~1 bloque por segundo), en guardia (~0,8) y corriendo (~3,8). */
    public static final double ANDAR_K = 0.6, GUARDIA_K = 0.54, CORRER_K = 1.17;
    public static final double VIDA = 34.0;
    public static final int RUNAS_K = 44, RUNAS_K_MAS = 16;
    /** Los de cuero negro (de cada 100). */
    public static final float NEGROS = 0.4F;
    /** Lo que quema el farolazo (ticks) y hasta donde lo usa; hasta donde se echa encima con el barrigazo desde lejos. */
    public static final int QUEMA = 60;
    public static final double FAROLAZO_HASTA = 1.7, BARRIGAZO_HASTA = 2.8;
    /** En lo fuerte de sus golpes aguanta esto mas de golpes seguidos. */
    public static final float POSTURA_HIPER = 1.6F;

    /** La tirada del barrigazo desde lejos (una cada 1,5 s). */
    private long tiradaEn;
    private float tirada = 1F;

    private static final EntityDataAccessor<Byte> CUERO = SynchedEntityData.defineId(Carcelero.class, EntityDataSerializers.BYTE);

    public Carcelero(EntityType<? extends Carcelero> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 7.0).add(Attributes.FOLLOW_RANGE, 32.0).add(Attributes.ARMOR, 4.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.4);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(CUERO, (byte) PARDO);
    }

    /** El color del cuero ({@link #PARDO} o {@link #NEGRO}). */
    public int cuero() {
        return entityData.get(CUERO);
    }

    public void ponerCuero(int c) {
        entityData.set(CUERO, (byte) c);
    }

    @Override
    public String cuerpo() {
        return "carcelero";
    }

    @Override
    public String textura() {
        return cuero() == NEGRO ? "darkcraft:entity/carcelero_negro" : "darkcraft:entity/carcelero";
    }

    @Override
    public boolean lleva(String grupo) {
        return false;
    }

    @Override
    public String casco() {
        return "cofia";
    }

    @Override
    protected double velAndar() {
        return ANDAR_K;
    }

    @Override
    protected double velGuardia() {
        return GUARDIA_K;
    }

    @Override
    protected double velCorrer() {
        return CORRER_K;
    }

    /**
     * Hasta donde ataca (de centro a centro; lo que llega cada golpe sin moverse el otro, de {@code carcelero_pelea.py --alcance}:
     * con la porra el porrazo 2,39, el reves 2,33 y el de arriba abajo 2,44; con el bracamarte, algo menos; el farolazo 1,78 y el
     * barrigazo, echandose encima, 2,46).
     */
    @Override
    protected double alcance() {
        return 2.25;
    }

    // ------------------------------------------------------------------ sus golpes (parte 13f2b)

    @Override
    protected void atacar(LivingEntity obj, double d) {
        float r = random.nextFloat(), s = random.nextFloat();
        String g = d < FAROLAZO_HASTA && r < 0.3F ? "farolazo" : r < 0.28F ? "golpe" : r < 0.42F ? "barrigazo" : "tajo";
        golpear(g, "tajo".equals(g) && s < 0.5F ? "reves" : null, obj);
    }

    /** Desde algo lejos, el barrigazo (se echa encima: llega a 2,46), con una tirada cada 1,5 s. */
    @Override
    protected String deLejos(double d) {
        long ahora = level().getGameTime();
        if (ahora >= tiradaEn) {
            tiradaEn = ahora + 30;
            tirada = random.nextFloat();
        }
        return d <= BARRIGAZO_HASTA && tirada < 0.3F ? "barrigazo" : null;
    }

    @Override
    protected float danoDe(String a) {
        float base = switch (a) {
            case "reves" -> 5.5F;
            case "golpe" -> 9F;
            case "farolazo" -> 3F;
            case "barrigazo" -> 3F;
            default -> 6.5F;
        };
        return variante() == BRACAMARTE && !"farolazo".equals(a) && !"barrigazo".equals(a) ? base * 0.95F : base;
    }

    /** Lo que empuja: el barrigazo (aparta, mucho) y el de arriba abajo. */
    @Override
    protected double empujon(String a) {
        return switch (a) {
            case "barrigazo" -> 1.3;
            case "golpe" -> 0.4;
            default -> 0.0;
        };
    }

    /** El farolazo da con el farol (lo que cuelga de la izquierda) y el barrigazo con la tripa. */
    @Override
    protected Vec3[] golpea(String a, Animaciones.Clip c, float t) {
        if ("farolazo".equals(a)) return HojaHueco.colgado(this, c, t, accionYaw());
        if ("barrigazo".equals(a)) return HojaHueco.tripa(this, c, t, accionYaw());
        return super.golpea(a, c, t);
    }

    @Override
    protected double grosor(String a) {
        return switch (a) {
            case "farolazo" -> 0.3;
            case "barrigazo" -> 0.35;
            default -> super.grosor(a);
        };
    }

    /** El farolazo y el barrigazo no hacen sangrar. */
    @Override
    protected boolean sangra(String a) {
        return !"farolazo".equals(a) && !"barrigazo".equals(a);
    }

    @Override
    protected SoundEvent sonidoDe(String a) {
        return switch (a) {
            case "farolazo" -> Armas.LLAMARADA.get();
            case "golpe", "barrigazo" -> Armas.TAJO_FUERTE.get();
            default -> Armas.TAJO.get();
        };
    }

    @Override
    protected float tonoGolpe() {
        return variante() == BRACAMARTE ? 0.95F : 0.8F;
    }

    /** El farol quema; lo demas, lo de su arma (la porra aturde, el bracamarte sangra). */
    @Override
    protected void alDar(ServerLevel sl, LivingEntity s, String a, float dano, boolean dio, boolean parado) {
        if (!dio || parado || !s.isAlive()) return;
        if ("farolazo".equals(a)) {
            Estados.quemar(sl, s, QUEMA, this);
            return;
        }
        if ("barrigazo".equals(a)) return;
        if (getMainHandItem().getItem() instanceof Arma arma) Estados.golpe(sl, s, arma, dano, this);
    }

    @Override
    protected float posturaHiper() {
        return POSTURA * POSTURA_HIPER;
    }

    @Override
    protected int esperaTras() {
        return 20 + random.nextInt(26);
    }

    @Override
    protected int elegirVariante() {
        return random.nextFloat() < 0.6F ? PORRA : BRACAMARTE;
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(v == BRACAMARTE ? Armas.BRACAMARTE.get() : Armas.PORRA.get()));
        setItemSlot(EquipmentSlot.OFFHAND, new ItemStack(Armas.FAROL_CARCELERO.get()));
    }

    /** Si lleva el farol (en la otra mano). */
    public boolean llevaFarol() {
        return getOffhandItem().is(Armas.FAROL_CARCELERO.get());
    }

    @Override
    protected int runas() {
        return RUNAS_K + random.nextInt(RUNAS_K_MAS + 1);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        ponerCuero(random.nextFloat() < NEGROS ? NEGRO : PARDO);
        return out;
    }

    /** Para ponerlo a mano (la prueba): el arma, el cuero y su sitio de ronda. */
    public void preparar(int v, int cuero) {
        preparar(v);
        ponerCuero(cuero);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Cuero", entityData.get(CUERO));
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(CUERO, tag.getByte("Cuero"));
    }

    /** Los pasos: los del suelo, pesados, y las llaves que tintinean. */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.22F, s.getPitch() * 0.9F);
        playSound(Enemigos.LLAVES.get(), 0.28F, 0.92F + random.nextFloat() * 0.16F);
    }
}
