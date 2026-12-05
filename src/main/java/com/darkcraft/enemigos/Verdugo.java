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
 * Su pelea, en la parte 13f2 (hasta entonces se acerca y se pone en guardia, pero no ataca).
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

    /** Su pelea, en la parte 13f2. */
    @Override
    protected boolean ataca() {
        return false;
    }

    @Override
    protected float apartarse() {
        return 0.15F;
    }

    @Override
    protected double alcance() {
        return 2.8;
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
