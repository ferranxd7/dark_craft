package com.darkcraft.enemigos;

import com.darkcraft.combate.Arma;
import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Estados;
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

/**
 * El verdugo (parte 13f1; el formulario de los enemigos de la Ciudad Portuaria: "verdugos y carceleros", "los verdugos hacen
 * sangrar"): el de las mazmorras del castillo (la sala del verdugo, con su picota). Hueco como los soldados, pero grande y pesado:
 * el pecho y los brazos desnudos, la capucha de verdugo en punta con los ojos que arden por los agujeros, las correas cruzadas, el
 * mandil lleno de sangre y la soga a la espalda. Su cuerpo sale de {@code tools/enemigos/verdugo.py} (el esqueleto del soldado:
 * valen sus reacciones, su muerte en ceniza y los criticos que recibe), sus animaciones de {@code verdugo_mov.py} (apoyado en el
 * arma, anda arrastrandola por el suelo, la levanta al ver a alguien; las reacciones a dos manos son las del caballero con el
 * mandoble: el estilo "dos_") y lo dibuja {@code client/enemigos/DibujoHueco}.
 *
 * <p>Lleva una de dos armas a dos manos ({@link #variante}): el hacha de verdugo o la espada de verdugo; la capucha negra o roja
 * ({@link #capucha}). Mucha vida, poca armadura (el pecho desnudo), casi no se le empuja y aguanta algun golpe sin tambalearse.
 *
 * <p>Su pelea (parte 13f2a; sus golpes, de {@code tools/enemigos/verdugo_pelea.py}): lento y pesadisimo, cada golpe con la
 * preparacion larga y el cuerpo entero detras, y en lo fuerte de cada uno no se le tambalea. De cerca, el hachazo (y a veces el
 * reves), el golpe del verdugo (sube el arma por encima de la cabeza, la aguanta arriba y la baja de arriba abajo: el que mas
 * quita; se queda clavada en el suelo, el hueco para castigarle) o el barrido (bajo, aparta); desde lejos, el arrastre (corre hacia
 * el arrastrando el arma por el suelo, con chispas, y la sube de abajo arriba). Sus armas hacen sangrar ("los verdugos hacen
 * sangrar": lo de su arma, {@link Estados#golpe}).
 */
public class Verdugo extends SoldadoHueco {
    public static final int HACHA_V = 0, ESPADA_V = 1;
    public static final int NEGRA = 0, ROJA = 1;
    /** Lo que se multiplica la velocidad: la ronda (~0,9 bloques por segundo), en guardia (~0,75) y corriendo (~3,4). */
    public static final double ANDAR_K = 0.57, GUARDIA_K = 0.52, CORRER_K = 1.11;
    public static final double VIDA = 60.0;
    public static final int RUNAS_K = 90, RUNAS_K_MAS = 30;
    /** Lo que aguanta de golpes seguidos sin tambalearse. */
    public static final float POSTURA_K = 12F;
    /** Las rojas (de cada 100). */
    public static final float ROJAS = 0.35F;
    /** En lo fuerte de sus golpes aguanta esto mas de golpes seguidos (lo que aguanta quieto, por esto). */
    public static final float POSTURA_HIPER = 2.2F;
    /** El arrastre: desde donde lo empieza (de centro a centro; llega a unos 5,3) y la tirada (cada 1,5 s, de cada 100). */
    public static final double ARRASTRE_DESDE = 3.4, ARRASTRE_HASTA = 5.6;
    public static final float ARRASTRE_TIRADA = 0.3F;
    /** El barrido, solo de cerca (llega a 2,3). */
    public static final double BARRIDO_HASTA = 2.2;

    /** La tirada del arrastre (una cada 1,5 s mientras esta listo y lejos). */
    private long tiradaEn;
    private float tirada = 1F;

    private static final EntityDataAccessor<Byte> CAPUCHA = SynchedEntityData.defineId(Verdugo.class, EntityDataSerializers.BYTE);

    public Verdugo(EntityType<? extends Verdugo> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 10.0).add(Attributes.FOLLOW_RANGE, 32.0).add(Attributes.ARMOR, 2.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(CAPUCHA, (byte) NEGRA);
    }

    /** El color de la capucha ({@link #NEGRA} o {@link #ROJA}). */
    public int capucha() {
        return entityData.get(CAPUCHA);
    }

    public void ponerCapucha(int c) {
        entityData.set(CAPUCHA, (byte) c);
    }

    @Override
    public String cuerpo() {
        return "verdugo";
    }

    @Override
    public String textura() {
        return capucha() == ROJA ? "darkcraft:entity/verdugo_rojo" : "darkcraft:entity/verdugo";
    }

    /** No lleva nada aparte de su malla (la capucha es parte del cuerpo). */
    @Override
    public boolean lleva(String grupo) {
        return false;
    }

    @Override
    public String casco() {
        return "capucha";
    }

    /** Siempre a dos manos: el estilo del caballero con el mandoble (asi valen sus reacciones). */
    @Override
    public String estilo() {
        return "dos_";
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

    @Override
    protected float posturaFirme() {
        return POSTURA_K;
    }

    @Override
    protected float posturaHiper() {
        return POSTURA_K * POSTURA_HIPER;
    }

    @Override
    protected float apartarse() {
        return 0.15F;
    }

    /**
     * Hasta donde ataca (de centro a centro; lo que llega cada golpe sin moverse el otro, de {@code verdugo_pelea.py --alcance}: el
     * hachazo 2,57, el reves 2,7, el golpe del verdugo 2,62, el barrido 2,32 y el arrastre, echandose adelante, 5,34).
     */
    @Override
    protected double alcance() {
        return 2.45;
    }

    // ------------------------------------------------------------------ sus golpes (parte 13f2a)

    @Override
    protected void atacar(LivingEntity obj, double d) {
        float r = random.nextFloat(), s = random.nextFloat();
        String g = d <= BARRIDO_HASTA && r < 0.24F ? "barrido" : r < 0.56F ? "ejecucion" : "tajo";
        golpear(g, "tajo".equals(g) && s < 0.5F ? "reves" : null, obj);
    }

    /** Desde lejos, el arrastre (con una tirada cada 1,5 s). */
    @Override
    protected String deLejos(double d) {
        long ahora = level().getGameTime();
        if (ahora >= tiradaEn) {
            tiradaEn = ahora + 30;
            tirada = random.nextFloat();
        }
        return d >= ARRASTRE_DESDE && d <= ARRASTRE_HASTA && tirada < ARRASTRE_TIRADA ? "arrastre" : null;
    }

    /** El dano de sus golpes (antes de la dificultad): mucho; con la espada, algo menos. */
    @Override
    protected float danoDe(String a) {
        float base = switch (a) {
            case "reves" -> 8F;
            case "ejecucion" -> 14F;
            case "barrido" -> 8.5F;
            case "arrastre" -> 11F;
            default -> 10F;
        };
        return variante() == ESPADA_V ? base * 0.92F : base;
    }

    /** Lo que empuja: el golpe del verdugo, el barrido (aparta) y el arrastre. */
    @Override
    protected double empujon(String a) {
        return switch (a) {
            case "ejecucion" -> 0.5;
            case "barrido" -> 0.95;
            case "arrastre" -> 0.75;
            default -> 0.0;
        };
    }

    @Override
    protected SoundEvent sonidoDe(String a) {
        return "reves".equals(a) ? Armas.TAJO.get() : Armas.TAJO_FUERTE.get();
    }

    @Override
    protected float tonoGolpe() {
        return variante() == ESPADA_V ? 0.86F : 0.74F;
    }

    /** Sus armas hacen sangrar (lo de su arma: la sangre que se acumula). */
    @Override
    protected void alDar(ServerLevel sl, LivingEntity s, String a, float dano, boolean dio, boolean parado) {
        if (!dio || parado || !s.isAlive()) return;
        if (getMainHandItem().getItem() instanceof Arma arma) Estados.golpe(sl, s, arma, dano, this);
    }

    /** Despues de cada golpe, un respiro (pesado): de 1,2 a 2,4 s. */
    @Override
    protected int esperaTras() {
        return 24 + random.nextInt(24);
    }

    @Override
    protected float giroEntreGolpes() {
        return 4F;
    }

    @Override
    protected int elegirVariante() {
        return random.nextFloat() < 0.6F ? HACHA_V : ESPADA_V;
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(v == ESPADA_V ? Armas.ESPADA_VERDUGO.get() : Armas.HACHA_VERDUGO.get()));
        setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
    }

    @Override
    protected int runas() {
        return RUNAS_K + random.nextInt(RUNAS_K_MAS + 1);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        ponerCapucha(random.nextFloat() < ROJAS ? ROJA : NEGRA);
        return out;
    }

    /** Para ponerlo a mano (la prueba): el arma, la capucha y su sitio de ronda. */
    public void preparar(int v, int capucha) {
        preparar(v);
        ponerCapucha(capucha);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Capucha", entityData.get(CAPUCHA));
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(CAPUCHA, tag.getByte("Capucha"));
    }

    /** Los pasos: pesados (el golpe sordo del pie grande y el del suelo, grave). */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.3F, s.getPitch() * 0.8F);
        playSound(Enemigos.PASOS_PESADOS.get(), 0.4F, 0.85F + random.nextFloat() * 0.2F);
    }
}
