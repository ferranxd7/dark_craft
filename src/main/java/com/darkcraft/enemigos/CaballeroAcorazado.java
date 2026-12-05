package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.state.BlockState;

/**
 * El caballero acorazado (parte 13c1; el formulario de los enemigos de la Ciudad Portuaria: "caballeros de armadura pesada", con
 * "proporciones de verdad (armaduras de placas, cotas de malla, capas y cascos)", "mucha" variedad "cada soldado con su arma y su
 * armadura; capitanes mas fuertes", ojos que brillan, capas que se mueven y "caen y se deshacen en ceniza"): un caballero del
 * castillo en armadura completa de placas que se ha quedado hueco, como los soldados. Su cuerpo y su armadura salen de
 * {@code tools/enemigos/caballero.py} y sus animaciones de {@code caballero_mov.py} (y las del soldado que valen tal cual: su
 * guardia, lo que le pasa, la muerte y los criticos que recibe); lo dibuja {@code client/enemigos/DibujoHueco} como al soldado.
 *
 * <p>Lleva una de tres cosas ({@link #variante}): el mandoble a dos manos (el almete y la capa), la espada larga y el escudo (la
 * celada de cimera, sin capa) o la maza y el escudo (la celada y la capa); y uno de cada diez es capitan ({@link #capitan}: el
 * almete con su penacho de crines, la capa con el arbol aureo, los filos dorados de sus placas, mas vida y mas runas). Mas lento
 * y mas pesado que el soldado (la ronda despacio, derecho; corre como puede), con mucha armadura y su postura: aguanta unos
 * cuantos golpes seguidos sin tambalearse. Todavia no ataca: sus golpes, su escudo y su pelea van en la parte 13c2.
 */
public class CaballeroAcorazado extends SoldadoHueco {
    public static final int MANDOBLE = 0, ESPADA_ESCUDO = 1, MAZA_ESCUDO = 2;
    /**
     * Lo que se multiplica la velocidad: la ronda (~0,95 bloques por segundo), en guardia (~0,8) y corriendo (~3,6). (Los seres
     * del juego van a unos 44 v² bloques por segundo, con v la velocidad de su atributo por esto.)
     */
    public static final double ANDAR_K = 0.58, GUARDIA_K = 0.54, CORRER_K = 1.14;
    /** La vida (el capitan, mas) y las runas (el capitan, mas). */
    public static final double VIDA = 54.0, VIDA_CAPITAN = 84.0;
    public static final int RUNAS_K = 120, RUNAS_K_MAS = 40;
    public static final float RUNAS_CAPITAN = 2.4F;
    /** Uno de cada tantos es capitan. */
    public static final float CAPITANES = 0.1F;
    /** Su postura: lo que aguanta de golpes seguidos sin tambalearse (el capitan, mas). */
    public static final float POSTURA_K = 18F, POSTURA_CAPITAN = 26F;

    private static final EntityDataAccessor<Boolean> CAPITAN = SynchedEntityData.defineId(CaballeroAcorazado.class,
            EntityDataSerializers.BOOLEAN);

    public CaballeroAcorazado(EntityType<? extends CaballeroAcorazado> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 8.0).add(Attributes.FOLLOW_RANGE, 32.0).add(Attributes.ARMOR, 10.0)
                .add(Attributes.ARMOR_TOUGHNESS, 4.0).add(Attributes.KNOCKBACK_RESISTANCE, 0.7);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(CAPITAN, false);
    }

    // ------------------------------------------------------------------ lo que lleva

    public boolean capitan() {
        return entityData.get(CAPITAN);
    }

    /** Le hace capitan (o no): su vida (entera). */
    public void ponerCapitan(boolean si) {
        entityData.set(CAPITAN, si);
        AttributeInstance vida = getAttribute(Attributes.MAX_HEALTH);
        if (vida != null) vida.setBaseValue(si ? VIDA_CAPITAN : VIDA);
        setHealth(getMaxHealth());
    }

    @Override
    public String cuerpo() {
        return "caballero_acorazado";
    }

    @Override
    public String textura() {
        return capitan() ? "darkcraft:entity/caballero_acorazado_capitan" : "darkcraft:entity/caballero_acorazado";
    }

    /** Lo que lleva de su malla: el almete (con el mandoble y los capitanes) o la celada de cimera, la capa y el penacho. */
    @Override
    public boolean lleva(String grupo) {
        int v = variante();
        boolean cap = capitan();
        return switch (grupo) {
            case "almete" -> cap || v == MANDOBLE;
            case "cimera" -> !cap && v != MANDOBLE;
            case "capa" -> cap || v != ESPADA_ESCUDO;
            case "penacho" -> cap;
            default -> false;
        };
    }

    @Override
    public String casco() {
        return lleva("almete") ? "almete" : "cimera";
    }

    @Override
    public String estilo() {
        return variante() == MANDOBLE ? "dos_" : "";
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
    protected boolean ataca() {
        return false;
    }

    @Override
    protected float posturaFirme() {
        return capitan() ? POSTURA_CAPITAN : POSTURA_K;
    }

    @Override
    protected double alcance() {
        return variante() == MANDOBLE ? 3.2 : 2.6;
    }

    @Override
    protected int elegirVariante() {
        float r = random.nextFloat();
        return r < 0.4F ? MANDOBLE : r < 0.75F ? ESPADA_ESCUDO : MAZA_ESCUDO;
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(switch (v) {
            case MANDOBLE -> Armas.MANDOBLE.get();
            case MAZA_ESCUDO -> Armas.MAZA.get();
            default -> Armas.ESPADA_LARGA.get();
        }));
        setItemSlot(EquipmentSlot.OFFHAND, v == MANDOBLE ? ItemStack.EMPTY : new ItemStack(Armas.ESCUDO.get()));
    }

    @Override
    protected int runas() {
        int n = RUNAS_K + random.nextInt(RUNAS_K_MAS + 1);
        return capitan() ? Math.round(n * RUNAS_CAPITAN) : n;
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        ponerCapitan(random.nextFloat() < CAPITANES);
        return out;
    }

    /** Para ponerlo a mano (la prueba): la variante, si es capitan y su sitio de ronda. */
    public void preparar(int v, boolean capitan) {
        preparar(v);
        ponerCapitan(capitan);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("Capitan", capitan());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(CAPITAN, tag.getBoolean("Capitan"));
    }

    /** El capitan tiene su nombre (el de su mensaje de muerte: "cayo ante Capitan de los caballeros"). */
    @Override
    protected Component getTypeName() {
        return capitan() ? Component.translatable("entity.darkcraft.caballero_acorazado.capitan") : super.getTypeName();
    }

    /** Los pasos: el del suelo y las placas que chocan (y la cota de malla de debajo, flojo). */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.2F, s.getPitch() * 0.85F);
        playSound(Enemigos.PASOS_PLACAS.get(), 0.5F, 0.88F + random.nextFloat() * 0.18F);
    }
}
