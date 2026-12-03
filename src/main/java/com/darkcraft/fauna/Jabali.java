package com.darkcraft.fauna;

import com.darkcraft.DarkCraftMod;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.FollowParentGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

import java.util.EnumSet;

/**
 * El jabali (parte 11h: "que huyan y embistan si se les ataca; los machos viejos atacan siempre"): van en grupos (una hembra
 * con sus rayones, unos cuantos adultos, un macho solo o un viejo), pasean, hozan la tierra (la cabeza abajo, el hocico que
 * empuja), gruñen y huyen de la gente que se acerca (a 10; al que va agachado, a 5). Si se les hace dano: los rayones y las
 * hembras sin crias huyen chillando; los machos y las hembras con crias se dan la vuelta y embisten (a la carrera, el bufido,
 * la cabeza abajo y arriba de golpe con los colmillos y un buen empujon) dos o tres veces y despues se van; el grupo entero
 * acude. El macho viejo (canoso, los colmillos grandes) embiste a cualquiera que se le acerque a 12 y no para. Los rayones
 * (las crias, con rayas) crecen en 20 minutos. Sueltan carne y cuero.
 */
public class Jabali extends Animal {
    public static final int HEMBRA = 0, MACHO = 1, VIEJO = 2;
    private static final EntityDataAccessor<Byte> TIPO = SynchedEntityData.defineId(Jabali.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Boolean> HOZANDO = SynchedEntityData.defineId(Jabali.class, EntityDataSerializers.BOOLEAN);
    public static final byte EV_EMBESTIDA = 60;

    private int golpes;
    private LivingEntity objetivoAntes;

    // ---- en el cliente: las animaciones (0 quieto olfateando, 1 al paso, 2 a la carrera, 3 hozando)
    public final float[] pesos = new float[]{1, 0, 0, 0};
    public int inicioEmbestida = -10000;
    public final float fase;
    private float velocidadVista;

    public Jabali(EntityType<? extends Jabali> t, Level l) {
        super(t, l);
        fase = random.nextFloat() * 300F;
        setMaxUpStep(1.0F);
    }

    public static AttributeSupplier.Builder atributos() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 14.0).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 4.0).add(Attributes.ATTACK_KNOCKBACK, 1.1).add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                .add(Attributes.FOLLOW_RANGE, 20.0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(TIPO, (byte) HEMBRA);
        entityData.define(HOZANDO, false);
    }

    public int tipo() {
        return entityData.get(TIPO);
    }

    public boolean esViejo() {
        return tipo() == VIEJO && !isBaby();
    }

    /** Si lleva colmillos que se ven (los machos y los viejos, de adultos). */
    public boolean colmillos() {
        return tipo() != HEMBRA && !isBaby();
    }

    public boolean hozando() {
        return entityData.get(HOZANDO);
    }

    /** Hembra, macho o viejo: su vida, su golpe y su empujon. */
    public void ponerTipo(int t) {
        entityData.set(TIPO, (byte) t);
        double vida = t == VIEJO ? 26 : t == MACHO ? 18 : 14;
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(isBaby() ? 6 : vida);
        getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(t == VIEJO ? 7 : t == MACHO ? 5 : 4);
        getAttribute(Attributes.ATTACK_KNOCKBACK).setBaseValue(t == VIEJO ? 1.8 : 1.1);
        getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(t == VIEJO ? 0.24 : 0.25);
        setHealth(getMaxHealth());
    }

    @Override
    protected void ageBoundaryReached() {
        super.ageBoundaryReached();
        if (!level().isClientSide) ponerTipo(tipo());
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Tipo", (byte) tipo());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(TIPO, tag.getByte("Tipo"));
    }

    // ------------------------------------------------------------------ lo que hace

    /** Si hay crias suyas (rayones) cerca. */
    boolean hayCrias() {
        for (Jabali j : level().getEntitiesOfClass(Jabali.class, getBoundingBox().inflate(16)))
            if (j.isBaby() && j.isAlive()) return true;
        return false;
    }

    private boolean huyeDe(LivingEntity e) {
        if (esViejo() || getTarget() != null) return false;
        return !(e.isCrouching() && e.distanceTo(this) > 5);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new PanicGoal(this, 1.6) {
            @Override
            protected boolean shouldPanic() {
                boolean huye = isBaby() || tipo() == HEMBRA && !hayCrias() || !esViejo() && getHealth() < getMaxHealth() * 0.25F;
                return huye && super.shouldPanic();
            }
        });
        goalSelector.addGoal(2, new Carga());
        goalSelector.addGoal(3, new AvoidEntityGoal<>(this, Player.class, 10F, 1.15, 1.5, this::huyeDe));
        goalSelector.addGoal(4, new FollowParentGoal(this, 1.15));
        goalSelector.addGoal(5, new Hozar());
        goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8F));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        // (el grupo acude: los adultos de alrededor tambien; las crias no)
        targetSelector.addGoal(1, new HurtByTargetGoal(this) {
            @Override
            public boolean canUse() {
                return !isBaby() && (tipo() != HEMBRA || hayCrias()) && super.canUse();
            }

            @Override
            protected void alertOther(Mob otro, LivingEntity objetivo) {
                if (!otro.isBaby()) super.alertOther(otro, objetivo);
            }
        }.setAlertOthers());
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false,
                p -> esViejo() && p.distanceToSqr(this) < 12 * 12));
    }

    /** La carga: a la carrera hacia el que le ha hecho dano (o al que se acerca, si es viejo). */
    private class Carga extends MeleeAttackGoal {
        Carga() {
            super(Jabali.this, 1.7, true);
        }

        @Override
        public boolean canUse() {
            return !isBaby() && super.canUse();
        }

        @Override
        public boolean canContinueToUse() {
            return !isBaby() && super.canContinueToUse();
        }

        @Override
        public void start() {
            super.start();
            playSound(Fauna.JABALI_CARGA.get(), 1.0F, getVoicePitch());
        }
    }

    /** Hozar: quieto un rato, la cabeza abajo, el hocico en la tierra (solo sobre tierra o hierba). */
    private class Hozar extends Goal {
        private int tiempo;

        Hozar() {
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
        }

        @Override
        public boolean canUse() {
            if (getTarget() != null || getLastHurtByMob() != null || !onGround() || random.nextInt(420) != 0) return false;
            return level().getBlockState(blockPosition().below()).is(BlockTags.DIRT);
        }

        @Override
        public void start() {
            tiempo = 60 + random.nextInt(120);
            getNavigation().stop();
            entityData.set(HOZANDO, true);
        }

        @Override
        public boolean canContinueToUse() {
            return tiempo > 0 && getTarget() == null && getLastHurtByMob() == null;
        }

        @Override
        public void tick() {
            tiempo--;
        }

        @Override
        public void stop() {
            entityData.set(HOZANDO, false);
        }
    }

    /** Las embestidas (para la prueba). */
    public static int embestidas;

    @Override
    public boolean doHurtTarget(Entity e) {
        embestidas++;
        level().broadcastEntityEvent(this, EV_EMBESTIDA);
        boolean r = super.doHurtTarget(e);
        if (r && !esViejo() && ++golpes >= 2 + random.nextInt(2)) {
            // ya basta: se va
            golpes = 0;
            setTarget(null);
            setLastHurtByMob(null);
        }
        return r;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            animar();
            return;
        }
        // el viejo resopla al ver a alguien
        LivingEntity t = getTarget();
        if (t != null && t != objetivoAntes && esViejo()) playSound(Fauna.JABALI_CARGA.get(), 1.0F, getVoicePitch());
        objetivoAntes = t;
    }

    /** En el cliente: los pesos de las animaciones segun lo deprisa que va y si hoza. */
    private void animar() {
        double v = Math.sqrt((getX() - xo) * (getX() - xo) + (getZ() - zo) * (getZ() - zo));
        velocidadVista += ((float) v - velocidadVista) * 0.35F;
        float[] obj = new float[4];
        if (hozando()) obj[3] = 1;
        else {
            float corre = clamp01((velocidadVista - 0.13F) / 0.07F);
            float anda = clamp01(velocidadVista / 0.035F) * (1 - corre);
            obj[2] = corre;
            obj[1] = anda;
            obj[0] = 1 - corre - anda;
        }
        for (int i = 0; i < 4; i++) pesos[i] += (obj[i] - pesos[i]) * 0.25F;
    }

    private static float clamp01(float v) {
        return v < 0 ? 0 : v > 1 ? 1 : v;
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == EV_EMBESTIDA) inicioEmbestida = tickCount;
        else super.handleEntityEvent(id);
    }

    // ------------------------------------------------------------------ lo demas

    @Override
    public boolean isFood(ItemStack s) {
        return false;
    }

    @Override
    public AgeableMob getBreedOffspring(ServerLevel nivel, AgeableMob otro) {
        return null;
    }

    @Override
    public boolean removeWhenFarAway(double d2) {
        return d2 > 96 * 96;
    }

    @Override
    protected ResourceLocation getDefaultLootTable() {
        return esViejo() ? new ResourceLocation(DarkCraftMod.MODID, "entities/jabali_viejo") : super.getDefaultLootTable();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 260;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return isBaby() ? Fauna.JABALI_CRIA.get() : Fauna.JABALI_GRUNIDO.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource fuente) {
        return Fauna.JABALI_DANO.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return Fauna.JABALI_MUERTE.get();
    }

    @Override
    public float getVoicePitch() {
        if (isBaby()) return 0.95F + random.nextFloat() * 0.15F;
        return (esViejo() ? 0.82F : 0.94F) + random.nextFloat() * 0.1F;
    }
}
