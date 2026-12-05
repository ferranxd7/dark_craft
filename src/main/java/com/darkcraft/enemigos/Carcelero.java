package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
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
 * El carcelero (parte 13f1; el formulario de los enemigos de la Ciudad Portuaria: "verdugos y carceleros"): el que guarda las
 * mazmorras del castillo, hueco como los soldados y gordo, con el farol en la mano: el jubon de cuero tachonado, la camisa
 * remangada, la cofia de cuero, las llaves y los grilletes colgados del cinturon. Su cuerpo sale de
 * {@code tools/enemigos/carcelero.py} (el esqueleto del soldado: valen sus reacciones, su muerte en ceniza y los criticos que
 * recibe), sus animaciones de {@code carcelero_mov.py} (la porra al hombro y el farol colgando; al ver a alguien levanta el farol
 * para ver) y lo dibuja {@code client/enemigos/DibujoHueco} (el farol, colgado y meciendose: {@code client/enemigos/FarolCarcelero}).
 *
 * <p>Lleva la porra herrada (aturde) o el bracamarte (sangra) en la derecha ({@link #variante}) y el farol en la izquierda; el cuero
 * pardo o negro ({@link #cuero}). Sus pasos, con las llaves que tintinean. Su pelea, en la parte 13f2 (hasta entonces se acerca y
 * se pone en guardia, pero no ataca).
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

    /** Su pelea, en la parte 13f2. */
    @Override
    protected boolean ataca() {
        return false;
    }

    @Override
    protected double alcance() {
        return 2.3;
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
