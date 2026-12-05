package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * El ballestero hueco (parte 13e1; ver {@link TiradorHueco}): el gambeson acolchado y, encima, la brigantina (el pano azul de la
 * guarnicion sobre las placas remachadas), la cofia de malla con el bacinete en punta y la aljaba de los virotes a la cadera; la
 * ballesta de acero en las manos (la derecha en la llave, la izquierda debajo del tablero). Apunta con la culata en la mejilla.
 * Si tiene la ballesta armada ({@link #cargada}: la cuerda en la nuez y el virote encima) lo dice al cliente, que la dibuja asi
 * (la propiedad {@code darkcraft:armada} del objeto).
 */
public class BallesteroHueco extends TiradorHueco {
    private static final EntityDataAccessor<Boolean> CARGADA = SynchedEntityData.defineId(BallesteroHueco.class,
            EntityDataSerializers.BOOLEAN);

    public BallesteroHueco(EntityType<? extends BallesteroHueco> t, Level l) {
        super(t, l);
    }

    public static net.minecraft.world.entity.ai.attributes.AttributeSupplier.Builder atributos() {
        return TiradorHueco.atributos(4.0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(CARGADA, true);
    }

    /** Si tiene la ballesta armada (con el virote). */
    public boolean cargada() {
        return entityData.get(CARGADA);
    }

    public void cargar(boolean si) {
        entityData.set(CARGADA, si);
    }

    @Override
    public String textura() {
        return "darkcraft:entity/tirador_hueco_ballestero";
    }

    @Override
    public boolean lleva(String grupo) {
        return switch (grupo) {
            case "cofia", "bacinete", "brigantina", "aljaba_virotes" -> true;
            default -> false;
        };
    }

    @Override
    public String casco() {
        return "bacinete";
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Armas.BALLESTA.get()));
        setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("Cargada", cargada());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("Cargada")) cargar(tag.getBoolean("Cargada"));
    }
}
