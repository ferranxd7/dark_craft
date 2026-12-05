package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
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
 * El aldeano enloquecido (parte 13d1; el formulario de los enemigos de la Ciudad Portuaria: "gente del pueblo enloquecida", "los
 * del pueblo queman"): la gente de la ciudad y de las aldeas que ha perdido la cabeza y sale con antorchas, horcas, cuchillas de
 * carnicero, hoces y garrotes. Vivo, pero consumido (los ojos que brillan como una llama, la boca abierta gritando), sin armadura:
 * el sayo de lana remendado y chamuscado, la capucha, los calzones con las espinillas vendadas y los zapatos gastados; y, segun
 * quien, el sombrero de fieltro y el mandil de carnicero. Su cuerpo sale de {@code tools/enemigos/aldeano.py} (con el esqueleto del
 * soldado: valen sus reacciones, su muerte en ceniza y los criticos que recibe), sus animaciones de {@code aldeano_mov.py}
 * (encorvado, jadeando, la cabeza que da tirones; corre como un loco y al ver a alguien grita con los brazos abiertos) y lo dibuja
 * {@code client/enemigos/DibujoHueco} como al soldado (con el fuego de la antorcha).
 *
 * <p>Lleva una de cuatro cosas ({@link #variante}): la cuchilla, la hoz o el garrote y la antorcha en la otra mano, o la horca a dos
 * manos; la ropa de uno de tres colores ({@link #ropa}: pardo, gris o rojo) y, a veces, el sombrero y el mandil (casi siempre el
 * del carnicero, el de la cuchilla). Mas flojo que el soldado (menos vida, sin armadura, se le empuja), pero corre mas.
 *
 * <p>Su pelea va en la parte 13d2 (sus golpes, a lo loco, la antorcha que quema y la horca): de momento no ataca (se acerca en
 * guardia y le rodea).
 */
public class AldeanoEnloquecido extends SoldadoHueco {
    public static final int CUCHILLA = 0, HORCA = 1, HOZ = 2, GARROTE = 3;
    public static final int PARDO = 0, GRIS = 1, ROJO = 2;
    /** Lo que se multiplica la velocidad: la ronda (~1,2 bloques por segundo), en guardia (~0,95) y corriendo (~4,8). */
    public static final double ANDAR_K = 0.66, GUARDIA_K = 0.59, CORRER_K = 1.32;
    public static final double VIDA = 20.0;
    public static final int RUNAS_K = 22, RUNAS_K_MAS = 12;
    /** Los que llevan sombrero y mandil (de cada 100; el de la cuchilla, casi siempre el mandil). */
    public static final float SOMBREROS = 0.45F, MANDILES = 0.15F, MANDILES_CUCHILLA = 0.85F;
    public static final float SUELTA_ANTORCHA = 0.1F;

    /** La ropa: el color (bits 0 y 1), el sombrero (bit 2) y el mandil (bit 3). */
    private static final EntityDataAccessor<Byte> ROPA = SynchedEntityData.defineId(AldeanoEnloquecido.class, EntityDataSerializers.BYTE);

    public AldeanoEnloquecido(EntityType<? extends AldeanoEnloquecido> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 5.0).add(Attributes.FOLLOW_RANGE, 32.0).add(Attributes.ARMOR, 0.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ROPA, (byte) 0);
    }

    // ------------------------------------------------------------------ lo que lleva

    /** El color de la ropa ({@link #PARDO}, {@link #GRIS} o {@link #ROJO}). */
    public int ropa() {
        return entityData.get(ROPA) & 3;
    }

    /** Le pone la ropa: el color, el sombrero y el mandil. */
    public void ponerRopa(int color, boolean sombrero, boolean mandil) {
        entityData.set(ROPA, (byte) ((color & 3) | (sombrero ? 4 : 0) | (mandil ? 8 : 0)));
    }

    @Override
    public String cuerpo() {
        return "aldeano_enloquecido";
    }

    @Override
    public String textura() {
        return switch (ropa()) {
            case GRIS -> "darkcraft:entity/aldeano_enloquecido_gris";
            case ROJO -> "darkcraft:entity/aldeano_enloquecido_rojo";
            default -> "darkcraft:entity/aldeano_enloquecido";
        };
    }

    /** Lo que lleva de su malla: el sombrero y el mandil. */
    @Override
    public boolean lleva(String grupo) {
        int r = entityData.get(ROPA);
        return switch (grupo) {
            case "sombrero" -> (r & 4) != 0;
            case "mandil" -> (r & 8) != 0;
            default -> false;
        };
    }

    @Override
    public String casco() {
        return lleva("sombrero") ? "sombrero" : "capucha";
    }

    @Override
    public String estilo() {
        return variante() == HORCA ? "dos_" : "";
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

    /** De momento no ataca (su pelea, en la parte 13d2): se acerca en guardia y le rodea. */
    @Override
    protected boolean ataca() {
        return false;
    }

    @Override
    protected float apartarse() {
        return 0.35F;
    }

    /** Hasta donde atacara (de centro a centro): la horca, mas lejos. */
    @Override
    protected double alcance() {
        return switch (variante()) {
            case HORCA -> 3.4;
            case GARROTE -> 2.4;
            case HOZ -> 2.2;
            default -> 2.3;
        };
    }

    @Override
    protected int elegirVariante() {
        float r = random.nextFloat();
        return r < 0.3F ? CUCHILLA : r < 0.55F ? HORCA : r < 0.8F ? HOZ : GARROTE;
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(switch (v) {
            case HORCA -> Armas.HORCA.get();
            case HOZ -> Armas.HOZ.get();
            case GARROTE -> Armas.GARROTE.get();
            default -> Armas.CUCHILLA.get();
        }));
        setItemSlot(EquipmentSlot.OFFHAND, v == HORCA ? ItemStack.EMPTY : new ItemStack(Armas.ANTORCHA.get()));
    }

    /** Si lleva la antorcha (en la otra mano). */
    public boolean llevaAntorcha() {
        return getOffhandItem().is(Armas.ANTORCHA.get());
    }

    @Override
    protected int runas() {
        return RUNAS_K + random.nextInt(RUNAS_K_MAS + 1);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        ponerRopa(random.nextInt(3), random.nextFloat() < SOMBREROS,
                random.nextFloat() < (variante() == CUCHILLA ? MANDILES_CUCHILLA : MANDILES));
        return out;
    }

    /** Para ponerlo a mano (la prueba): la variante, la ropa y su sitio de ronda. */
    public void preparar(int v, int color, boolean sombrero, boolean mandil) {
        preparar(v);
        ponerRopa(color, sombrero, mandil);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Ropa", entityData.get(ROPA));
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(ROPA, tag.getByte("Ropa"));
    }

    /** Lo que suelta: su arma, a veces (como el soldado), y a veces la antorcha. */
    @Override
    protected void dropCustomDeathLoot(DamageSource fuente, int saqueo, boolean jugador) {
        super.dropCustomDeathLoot(fuente, saqueo, jugador);
        if (llevaAntorcha() && (sueltaSiempre || (jugador && random.nextFloat() < SUELTA_ANTORCHA + saqueo * 0.02F)))
            spawnAtLocation(getOffhandItem().copy());
    }

    /** Los pasos: el del suelo (sin cota de malla: la ropa no suena). */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.2F, s.getPitch());
    }
}
