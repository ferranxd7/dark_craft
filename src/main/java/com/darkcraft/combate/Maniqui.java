package com.darkcraft.combate;

import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

import java.util.List;

/**
 * El maniqui de practicas (parte 13a3): un poste con un cuerpo de paja y brazos de palo para probar los golpes. No se mueve, no
 * se le empuja y no se rompe (se cura del todo despues de cada golpe); se sacude al recibir uno (en el cliente,
 * {@code client/combate/DibujoManiqui}) y lleva la cuenta de lo que le han hecho ({@link #recibido}). Lo pone su objeto
 * ({@link ObjetoManiqui}) y se quita con la mano vacia: en el creativo, de un golpe; si no, agachado (y se recoge).
 */
public class Maniqui extends LivingEntity {
    /** El dano que ha recibido en total y el ultimo golpe (para la prueba). */
    public float recibido, ultimo;
    public int golpes;

    public Maniqui(EntityType<? extends Maniqui> tipo, Level nivel) {
        super(tipo, nivel);
    }

    public static AttributeSupplier.Builder atributos() {
        return LivingEntity.createLivingAttributes().add(Attributes.MAX_HEALTH, 200.0).add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    public boolean hurt(DamageSource fuente, float dano) {
        if (isInvulnerableTo(fuente)) return false;
        // con la mano vacia, en el creativo o agachado: se quita (y, si no es en el creativo, se recoge)
        if (fuente.getEntity() instanceof net.minecraft.world.entity.player.Player p && p.getMainHandItem().isEmpty()
                && (p.isCreative() || p.isShiftKeyDown()) && !level().isClientSide) {
            if (level() instanceof net.minecraft.server.level.ServerLevel sl) {
                sl.sendParticles(new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK,
                        com.darkcraft.bloques.Bloques.de("fardo_paja").defaultBlockState()), getX(), getY() + 1.0, getZ(), 30, 0.25, 0.5, 0.25, 0.05);
                sl.playSound(null, getX(), getY() + 1, getZ(), Armas.GOLPE_MADERA.get(), net.minecraft.sounds.SoundSource.NEUTRAL, 0.8F, 0.7F);
            }
            if (!p.isCreative()) spawnAtLocation(new ItemStack(Armas.OBJETO_MANIQUI.get()), 0.5F);
            discard();
            return true;
        }
        boolean ok = super.hurt(fuente, dano);
        if (ok && !level().isClientSide) {
            recibido += dano;
            ultimo = dano;
            golpes++;
            setHealth(getMaxHealth());
        }
        return ok;
    }

    @Override
    public void knockback(double fuerza, double x, double z) {
    }

    /** Sin los sonidos del juego (el golpe suena a madera y paja: {@link Efectos}). */
    @Override
    protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource fuente) {
        return null;
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return null;
    }

    @Override
    public Fallsounds getFallSounds() {
        return new Fallsounds(Armas.GOLPE_MADERA.get(), Armas.GOLPE_MADERA.get());
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(Armas.OBJETO_MANIQUI.get());
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected void doPush(net.minecraft.world.entity.Entity e) {
    }

    @Override
    public Iterable<ItemStack> getArmorSlots() {
        return List.of();
    }

    @Override
    public ItemStack getItemBySlot(EquipmentSlot slot) {
        return ItemStack.EMPTY;
    }

    @Override
    public void setItemSlot(EquipmentSlot slot, ItemStack cosa) {
    }

    @Override
    public HumanoidArm getMainArm() {
        return HumanoidArm.RIGHT;
    }

    @Override
    public boolean isAffectedByPotions() {
        return false;
    }
}
