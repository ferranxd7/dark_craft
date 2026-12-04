package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Particulas;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * El soldado hueco (parte 13b1; el formulario de los enemigos de la Ciudad Portuaria: "soldados huecos del castillo", hechos
 * en Blender con proporciones de verdad, ojos que brillan, capas y ropa que se mueven y que al morir "caen y se deshacen en
 * ceniza"): un soldado del castillo que se ha quedado hueco y sigue de guardia. Su cuerpo, su armadura y sus animaciones salen
 * de {@code tools/enemigos/hueco.py} y {@code hueco_mov.py}; lo dibuja {@code client/enemigos/DibujoHueco}.
 *
 * <p>Lleva una de cuatro cosas ({@link #variante}): la espada larga y el escudo con el capacete, la lanza y el escudo con el
 * yelmo de nasal, el hacha (sin escudo) con el capacete o la maza y el escudo con el yelmo de nasal. Hace la ronda despacio
 * alrededor de donde aparecio, se para, mira; al ver a alguien da un respingo ("alerta": se endereza y sube el escudo y el arma)
 * y se queda en guardia mirandole hasta que se va. De momento no ataca (la pelea, sus golpes, sus voces y lo que suelta van en
 * la parte que viene). Al morir cae de rodillas, se derrumba de cara al suelo y se deshace en ceniza.
 */
public class SoldadoHueco extends Monster {
    public static final int ESPADA = 0, LANZA = 1, HACHA = 2, MAZA = 3;
    public static final int CALMA = 0, ALERTA = 1;
    /** Lo que dura caer (la animacion "muerte") y lo que tarda en deshacerse en ceniza (ticks). */
    public static final int CAE = 34, CENIZA = 42, MUERTE = CAE + CENIZA;

    private static final EntityDataAccessor<Byte> VARIANTE = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> ESTADO = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<String> ACCION = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> ACCION_T = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.INT);

    /** Donde aparecio (la ronda va por alli). */
    private BlockPos hogar;
    /** Para las animaciones (en el cliente): un desfase propio, asi no respiran todos a la vez. */
    public final float desfase;

    public SoldadoHueco(EntityType<? extends SoldadoHueco> t, Level l) {
        super(t, l);
        desfase = random.nextFloat() * 60F;
        setMaxUpStep(1.0F);
        xpReward = 6;
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 26.0).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 6.0).add(Attributes.FOLLOW_RANGE, 24.0).add(Attributes.ARMOR, 2.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.25);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(VARIANTE, (byte) ESPADA);
        entityData.define(ESTADO, (byte) CALMA);
        entityData.define(ACCION, "");
        entityData.define(ACCION_T, 0);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new Vigilar());
        goalSelector.addGoal(5, new Ronda());
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8F));
        goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    // ------------------------------------------------------------------ lo que lleva

    public int variante() {
        return entityData.get(VARIANTE);
    }

    /** El casco que lleva ("capacete" o "nasal": el grupo de las partes de su malla). */
    public String casco() {
        int v = variante();
        return v == LANZA || v == MAZA ? "nasal" : "capacete";
    }

    public void ponerVariante(int v) {
        entityData.set(VARIANTE, (byte) v);
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(switch (v) {
            case LANZA -> Armas.LANZA.get();
            case HACHA -> Armas.HACHA.get();
            case MAZA -> Armas.MAZA.get();
            default -> Armas.ESPADA_LARGA.get();
        }));
        setItemSlot(EquipmentSlot.OFFHAND, v == HACHA ? ItemStack.EMPTY : new ItemStack(Armas.ESCUDO.get()));
        // (de momento no suelta lo que lleva: lo que suelta va con la pelea)
        setDropChance(EquipmentSlot.MAINHAND, 0F);
        setDropChance(EquipmentSlot.OFFHAND, 0F);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        float r = random.nextFloat();
        ponerVariante(r < 0.45F ? ESPADA : r < 0.7F ? LANZA : r < 0.85F ? HACHA : MAZA);
        hogar = blockPosition();
        return out;
    }

    @Override
    protected void populateDefaultEquipmentSlots(net.minecraft.util.RandomSource r, DifficultyInstance d) {
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Variante", (byte) variante());
        if (hogar != null) tag.putLong("Hogar", hogar.asLong());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(VARIANTE, tag.getByte("Variante"));
        if (tag.contains("Hogar")) hogar = BlockPos.of(tag.getLong("Hogar"));
    }

    // ------------------------------------------------------------------ lo que hace

    public int estado() {
        return entityData.get(ESTADO);
    }

    /** Lo ultimo que ha hecho de una vez (la animacion: "alerta") y cuando empezo (la hora del mundo). */
    public String accion() {
        return entityData.get(ACCION);
    }

    public int accionDesde() {
        return entityData.get(ACCION_T);
    }

    private void hacer(String accion) {
        entityData.set(ACCION, accion);
        entityData.set(ACCION_T, (int) level().getGameTime());
    }

    /** Ve a alguien: el respingo y en guardia. */
    public void alertar() {
        if (estado() == ALERTA) return;
        entityData.set(ESTADO, (byte) ALERTA);
        hacer("alerta");
    }

    public void calmar() {
        entityData.set(ESTADO, (byte) CALMA);
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return false;
    }

    /** Si ve a ese jugador (para ponerse alerta): vivo, no espectador ni en creativo, a la vista. */
    private boolean loVe(Player p, double lejos) {
        return p.isAlive() && !p.isSpectator() && !p.isCreative() && distanceToSqr(p) < lejos * lejos && hasLineOfSight(p);
    }

    /** Vigila: si ve a alguien, se pone alerta y le mira (en guardia, sin moverse); si se va lejos o deja de verle, se calma. */
    final class Vigilar extends Goal {
        private Player quien;
        private int sinVerle;

        Vigilar() {
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            Player p = level().getNearestPlayer(SoldadoHueco.this, 14.0);
            if (p == null || !loVe(p, 14.0)) return false;
            quien = p;
            return true;
        }

        @Override
        public boolean canContinueToUse() {
            return quien != null && quien.isAlive() && !quien.isSpectator() && !quien.isCreative()
                    && distanceToSqr(quien) < 20 * 20 && sinVerle < 60;
        }

        @Override
        public void start() {
            sinVerle = 0;
            getNavigation().stop();
            alertar();
        }

        @Override
        public void stop() {
            quien = null;
            calmar();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void tick() {
            if (quien == null) return;
            sinVerle = hasLineOfSight(quien) ? 0 : sinVerle + 1;
            getLookControl().setLookAt(quien, 30F, 30F);
            // el cuerpo, hacia el (despacio)
            double dx = quien.getX() - getX(), dz = quien.getZ() - getZ();
            float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90F;
            setYRot(Mth.approachDegrees(getYRot(), yaw, 6F));
            yBodyRot = getYRot();
        }
    }

    /** La ronda: de vez en cuando, despacio, a un sitio de alrededor de donde aparecio; se para y mira. */
    final class Ronda extends Goal {
        private double x, y, z;

        Ronda() {
            setFlags(EnumSet.of(Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            if (estado() != CALMA || random.nextInt(140) != 0) return false;
            BlockPos h = hogar != null ? hogar : blockPosition();
            for (int k = 0; k < 10; k++) {
                BlockPos p = h.offset(random.nextInt(17) - 8, random.nextInt(5) - 2, random.nextInt(17) - 8);
                if (getNavigation().createPath(p, 0) != null) {
                    x = p.getX() + 0.5;
                    y = p.getY();
                    z = p.getZ() + 0.5;
                    return true;
                }
            }
            return false;
        }

        @Override
        public boolean canContinueToUse() {
            return estado() == CALMA && !getNavigation().isDone();
        }

        @Override
        public void start() {
            getNavigation().moveTo(x, y, z, ANDAR);
        }
    }

    /** Lo que se multiplica la velocidad para la ronda (a unos 1,15 bloques por segundo, lo de su animacion de andar). */
    public static final double ANDAR = 0.56;

    // ------------------------------------------------------------------ morir: cae y se deshace en ceniza

    @Override
    protected void tickDeath() {
        ++deathTime;
        if (level().isClientSide) {
            cenizas();
        } else {
            if (deathTime == CAE - 4)
                level().playSound(null, getX(), getY() + 0.5, getZ(), Enemigos.CENIZA.get(), SoundSource.HOSTILE, 0.9F,
                        0.9F + random.nextFloat() * 0.2F);
            if (deathTime >= MUERTE && !isRemoved()) remove(RemovalReason.KILLED);
        }
    }

    /** La ceniza que suelta mientras se deshace (y alguna brasa): por donde esta tendido (hacia delante de donde cayo). */
    private void cenizas() {
        if (deathTime < CAE - 6) return;
        float f = (deathTime - (CAE - 6)) / (float) (CENIZA + 6);
        if (f > 1F) return;
        double yaw = Math.toRadians(yBodyRot);
        double fx = -Math.sin(yaw), fz = Math.cos(yaw);
        int n = (int) (7 * (1F - Math.abs(f - 0.45F)));
        for (int k = 0; k < n; k++) {
            // a lo largo del cuerpo tendido: de los pies (algo detras) a la cabeza (unos 1,3 por delante)
            double u = -0.5 + random.nextDouble() * 1.9 - f * 0.6;
            double lado = (random.nextDouble() - 0.5) * 0.55;
            double x = getX() + fx * u - fz * lado, z = getZ() + fz * u + fx * lado, y = getY() + 0.05 + random.nextDouble() * 0.3;
            level().addParticle(Particulas.CENIZA_HUECO.get(), x, y, z, (random.nextDouble() - 0.5) * 0.02, 0.02 + random.nextDouble()
                    * 0.04, (random.nextDouble() - 0.5) * 0.02);
            if (random.nextInt(5) == 0)
                level().addParticle(Particulas.BRASA_HUECO.get(), x, y, z, (random.nextDouble() - 0.5) * 0.03, 0.04 + random.nextDouble()
                        * 0.05, (random.nextDouble() - 0.5) * 0.03);
        }
    }

    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() {
        // (tendido en el suelo, el cuerpo va mas alla de su caja)
        return deathTime > 0 ? getBoundingBox().inflate(1.7, 0.2, 1.7) : super.getBoundingBoxForCulling();
    }

    @Override
    public void die(DamageSource fuente) {
        super.die(fuente);
        calmar();
    }

    // ------------------------------------------------------------------ los sonidos (los suyos, con la pelea)

    @Override
    protected SoundEvent getAmbientSound() {
        return null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource d) {
        return null;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return null;
    }

    /** Lo de delante del cuerpo (para la prueba). */
    public Vec3 delante() {
        double yaw = Math.toRadians(yBodyRot);
        return new Vec3(-Math.sin(yaw), 0, Math.cos(yaw));
    }

    @Override
    public boolean checkSpawnRules(net.minecraft.world.level.LevelAccessor l, MobSpawnType t) {
        return true;
    }

    /** Para ponerlo a mano (la prueba y el objeto de invocar): la variante y su sitio de ronda. */
    public void preparar(int v) {
        ponerVariante(v);
        hogar = blockPosition();
    }

    @Override
    public boolean isPersistenceRequired() {
        return true;
    }
}
