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
import net.minecraft.world.damagesource.DamageSource;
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
 * <p>Su pelea (parte 13d2; sus animaciones, de {@code tools/enemigos/aldeano_pelea.py}): a lo loco, deprisa y casi sin esperar
 * entre un ataque y otro. Con una mano, el hachazo (y a veces el reves), el frenesi (tres hachazos seguidos, un paso con cada uno:
 * tres tramos de `corta`), el antorchazo (con la antorcha de la otra mano: quema, {@link Estados#quemar}) y, desde algo lejos, se
 * abalanza de un salto; con la horca, el pinchazo (a veces dos), la clava de arriba abajo, el barrido (de cerca: le aparta) y,
 * desde lejos, la embestida. Sus armas hacen lo suyo (la cuchilla y la hoz, sangre; el garrote, aturdir). Flojo: le tambalea
 * cualquier golpe salvo en lo fuerte del suyo ({@link #posturaHiper}).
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
    /** El dano de cada golpe (antes de la dificultad; con una mano, por lo que pega cada arma: {@link #fuerza}). */
    public static final float TAJO_A = 4.5F, REVES_A = 4F, FRENESI = 3F, ANTORCHAZO = 3F, ABALANZA = 6F, PINCHAZO = 5F, CLAVA = 7F,
            BARRIDO = 4F, EMBESTIDA = 7F;
    /** Lo que quema la antorcha (ticks). */
    public static final int QUEMA = 60;
    /** Desde donde se abalanza (con una mano) y embiste (con la horca), de centro a centro (lo que llegan: 4,3 a 4,7 y 5,1). */
    public static final double ABALANZA_DESDE = 3.0, ABALANZA_HASTA = 4.2, EMBESTIDA_DESDE = 3.4, EMBESTIDA_HASTA = 4.9;
    /** Su postura en lo fuerte de su golpe (mas flojo que el soldado). */
    public static final float POSTURA_A = 8F;

    // (en el servidor) la tirada de los golpes desde lejos (cada 1,5 s)
    private long tiradaEn;
    private float tirada;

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

    @Override
    protected float apartarse() {
        return 0.35F;
    }

    /**
     * Hasta donde ataca (de centro a centro; lo que llega cada golpe si el otro no se mueve: el hachazo con la cuchilla 2,29, con la
     * hoz 2,07 y con el garrote 2,47; el pinchazo con la horca 3,08).
     */
    @Override
    protected double alcance() {
        return switch (variante()) {
            case HORCA -> 2.9;
            case GARROTE -> 2.35;
            case HOZ -> 2.0;
            default -> 2.2;
        };
    }

    // ------------------------------------------------------------------ sus golpes (parte 13d2)

    /** Lo que pega de mas o de menos lo que lleva en la mano (con una mano). */
    private float fuerza() {
        return switch (variante()) {
            case GARROTE -> 1.1F;
            case HOZ -> 0.95F;
            default -> 1F;
        };
    }

    @Override
    protected void atacar(LivingEntity obj, double d) {
        float r = random.nextFloat(), s = random.nextFloat();
        if (variante() == HORCA) {
            // de cerca, el barrido (le aparta) o la clava; si no, el pinchazo (a veces dos)
            String g = d < 2.3 && r < 0.4F ? "barrido" : r < 0.3F ? "clavar" : "estocada";
            golpear(g, "estocada".equals(g) && s < 0.4F ? "estocada" : null, obj);
            return;
        }
        // con una mano: el antorchazo (de cerca), el frenesi o el hachazo (y a veces el reves)
        String g = llevaAntorcha() && d < 2.2 && r < 0.28F ? "antorcha" : r < 0.55F ? "frenesi" : "tajo";
        golpear(g, "tajo".equals(g) && s < 0.5F ? "reves" : null, obj);
    }

    /** Desde lejos: con una mano se abalanza; con la horca, la embestida. */
    @Override
    protected String deLejos(double d) {
        long ahora = level().getGameTime();
        if (ahora >= tiradaEn) {
            tiradaEn = ahora + 30;
            tirada = random.nextFloat();
        }
        if (variante() == HORCA) return d >= EMBESTIDA_DESDE && d <= EMBESTIDA_HASTA && tirada < 0.35F ? "embestida" : null;
        return d >= ABALANZA_DESDE && d <= ABALANZA_HASTA && tirada < 0.3F ? "abalanza" : null;
    }

    @Override
    protected float danoDe(String a) {
        return switch (a) {
            case "reves" -> REVES_A * fuerza();
            case "frenesi" -> FRENESI * fuerza();
            case "antorcha" -> ANTORCHAZO;
            case "abalanza" -> ABALANZA * fuerza();
            case "estocada" -> PINCHAZO;
            case "clavar" -> CLAVA;
            case "barrido" -> BARRIDO;
            case "embestida" -> EMBESTIDA;
            default -> TAJO_A * fuerza();
        };
    }

    /** Lo que empuja: el barrido (le aparta), la embestida, se abalanza y la clava. */
    @Override
    protected double empujon(String a) {
        return switch (a) {
            case "barrido" -> 0.9;
            case "embestida" -> 0.6;
            case "abalanza" -> 0.5;
            case "clavar" -> 0.3;
            default -> 0.0;
        };
    }

    @Override
    protected float tonoGolpe() {
        return switch (variante()) {
            case HORCA -> 0.95F;
            case HOZ -> 1.12F;
            case GARROTE -> 0.82F;
            default -> 1.05F;
        };
    }

    /** El antorchazo, la llama que corta el aire; se abalanza, la clava y la embestida, el silbido fuerte. */
    @Override
    protected SoundEvent sonidoDe(String a) {
        return switch (a) {
            case "antorcha" -> Armas.LLAMARADA.get();
            case "abalanza", "clavar", "embestida" -> Armas.TAJO_FUERTE.get();
            default -> super.sonidoDe(a);
        };
    }

    /** El antorchazo da con la antorcha (la cabeza de trapos y la llama: de la otra mano). */
    @Override
    protected Vec3[] golpea(String a, Animaciones.Clip c, float t) {
        if ("antorcha".equals(a))
            return getOffhandItem().getItem() instanceof Arma ant ? HojaHueco.otra(this, c, t, accionYaw(), ant) : null;
        return super.golpea(a, c, t);
    }

    /** La llama es ancha. */
    @Override
    protected double grosor(String a) {
        return "antorcha".equals(a) ? 0.35 : super.grosor(a);
    }

    @Override
    protected boolean sangra(String a) {
        return !"antorcha".equals(a);
    }

    /** Lo de sus golpes: la antorcha quema; las armas, lo suyo (la cuchilla y la hoz, sangre; el garrote, aturdir). */
    @Override
    protected void alDar(ServerLevel sl, LivingEntity s, String a, float dano, boolean dio, boolean parado) {
        if (!dio || parado || !s.isAlive()) return;
        if ("antorcha".equals(a)) {
            Estados.quemar(sl, s, QUEMA, this);
            return;
        }
        if (getMainHandItem().getItem() instanceof Arma arma) Estados.golpe(sl, s, arma, dano, this);
    }

    /** A lo loco: casi no espera entre un ataque y otro. */
    @Override
    protected int esperaTras() {
        return 12 + random.nextInt(26);
    }

    @Override
    protected float giroEntreGolpes() {
        return 7F;
    }

    @Override
    protected float posturaHiper() {
        return POSTURA_A;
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
