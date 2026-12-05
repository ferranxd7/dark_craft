package com.darkcraft.enemigos;

import net.minecraft.core.BlockPos;
import com.darkcraft.combate.Estados;
import com.darkcraft.cuerpo.Animaciones;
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
 * El perro de guerra (parte 13g1; el formulario de los enemigos de la Ciudad Portuaria: "bestias: perros de guerra", "los perros
 * envenenan"): los mastines de la guarnicion, huecos como sus amos. Grande, el pecho hondo y la tripa recogida, el pelo atigrado y
 * sarnoso con las costillas que se marcan, la cara negra de mastin, los ojos que brillan amarillo verdoso y la baba del mismo color;
 * el collar de cuero con pinchos y, a algunos, el jaco (la cota de cuero con placas de hierro sobre el lomo) y un trozo de cadena
 * colgando del collar. Su cuerpo sale de {@code tools/enemigos/perro.py} (un esqueleto de cuatro patas), sus animaciones de
 * {@code perro_mov.py} (al paso, al trote y al galope, la alerta gruñendo, la guardia agachado, rodear, lo que le pasa y la
 * muerte) y lo dibuja {@code client/enemigos/DibujoPerro}.
 *
 * <p>De {@link SoldadoHueco} se queda con la ronda, ver y avisar a los de cerca, la pelea (rodear, apartarse, lo que hace de una
 * vez, el tambaleo) y la muerte en ceniza; no lleva armas, no se le hacen criticos (es una bestia) y es rapido: corre mas que el
 * jugador. Gruñe al ver a alguien y, alerta, gruñe y ladra de vez en cuando.
 *
 * <p>Su pelea (parte 13g2; sus animaciones, de {@code perro_pelea.py}): viene corriendo hasta tenerle cerca y, a tiro, muerde (el
 * mordisco, a veces seguido de la dentellada) o se aferra y sacude la cabeza (la sacudida: dos veces); desde algo lejos, salta al
 * cuello. Lo que muerde es la boca ({@link HojaHueco#boca}); cada mordisco que no se para hace sangre y envenena (se acumula: al
 * tercero, el veneno). Muerde deprisa y espera poco entre uno y otro; casi cualquier golpe le tambalea, salvo en lo fuerte de la
 * sacudida y del salto.
 */
public class PerroGuerra extends SoldadoHueco {
    public static final int PARDO = 0, GRIS = 1, NEGRO = 2;
    /** Lo que se multiplica la velocidad: la ronda (~1,25 bloques por segundo), en guardia (~1,6) y corriendo (~7: mas que el jugador). */
    public static final double ANDAR_K = 0.47, GUARDIA_K = 0.53, CORRER_K = 1.11;
    public static final double VELOCIDAD = 0.36;
    public static final double VIDA = 24.0;
    public static final int RUNAS_P = 24, RUNAS_P_MAS = 12;
    /** El dano de cada golpe (antes de la dificultad) y lo que envenena (se acumula hasta 100). */
    public static final float MORDISCO = 4.5F, DENTELLADA = 3.5F, SACUDIDA = 3.0F, SALTO = 6.0F;
    public static final float VENENO_MORDISCO = 34F, VENENO_SACUDIDA = 24F, VENENO_SALTO = 40F;
    /** Desde donde salta (bloques, de centro a centro) y desde donde viene corriendo. */
    public static final double SALTO_DESDE = 2.9, SALTO_HASTA = 5.0, CORRE_DESDE = 4.5;
    /** Los que llevan el jaco y los que llevan la cadena (de cada 100). */
    public static final float CON_JACO = 0.4F, CON_CADENA = 0.3F;

    private static final EntityDataAccessor<Byte> PELO = SynchedEntityData.defineId(PerroGuerra.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> LLEVA = SynchedEntityData.defineId(PerroGuerra.class, EntityDataSerializers.BYTE);

    /** Para la prueba: los grunidos y ladridos que ha soltado. */
    public static int grunidos, ladridos;
    private int proximoRuido = 60;
    private long tiradaEn;
    private float tirada = 1F;

    public PerroGuerra(EntityType<? extends PerroGuerra> t, Level l) {
        super(t, l);
        setMaxUpStep(1.0F);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, VELOCIDAD)
                .add(Attributes.ATTACK_DAMAGE, 5.0).add(Attributes.FOLLOW_RANGE, 32.0).add(Attributes.ARMOR, 1.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(PELO, (byte) PARDO);
        entityData.define(LLEVA, (byte) 0);
    }

    /** El pelo ({@link #PARDO} atigrado, {@link #GRIS} o {@link #NEGRO}). */
    public int pelo() {
        return entityData.get(PELO);
    }

    public boolean conJaco() {
        return (entityData.get(LLEVA) & 1) != 0;
    }

    public boolean conCadena() {
        return (entityData.get(LLEVA) & 2) != 0;
    }

    public void ponerPelo(int p, boolean jaco, boolean cadena) {
        entityData.set(PELO, (byte) p);
        entityData.set(LLEVA, (byte) ((jaco ? 1 : 0) | (cadena ? 2 : 0)));
    }

    @Override
    public String cuerpo() {
        return "perro_guerra";
    }

    @Override
    public String textura() {
        return switch (pelo()) {
            case GRIS -> "darkcraft:entity/perro_guerra_gris";
            case NEGRO -> "darkcraft:entity/perro_guerra_negro";
            default -> "darkcraft:entity/perro_guerra";
        };
    }

    /** Lo de su malla que lleva: el jaco y la cadena. */
    @Override
    public boolean lleva(String grupo) {
        return "jaco".equals(grupo) ? conJaco() : "cadena".equals(grupo) && conCadena();
    }

    @Override
    public String casco() {
        return "";
    }

    /** Una bestia: no se le hacen criticos (ni por la espalda ni de frente). */
    @Override
    public boolean criticable() {
        return false;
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

    /** Hasta donde muerde (de centro a centro: el mordisco llega a 2,4 con lo que se lanza). */
    @Override
    protected double alcance() {
        return 1.7;
    }

    /** Viene corriendo hasta tenerle cerca (mas cerca, en guardia o salta). */
    @Override
    protected double distanciaCorrer() {
        return CORRE_DESDE;
    }

    /** A tiro: el mordisco (a veces seguido de la dentellada) o, de cerca, la sacudida. */
    @Override
    protected void atacar(LivingEntity obj, double d) {
        float r = random.nextFloat(), s = random.nextFloat();
        if (d < 1.9 && r < 0.24F) {
            golpear("sacudida", null, obj);
            return;
        }
        golpear("mordisco", s < 0.5F ? "dentellada" : null, obj);
    }

    /** Desde algo lejos, salta al cuello (una tirada cada 1,5 s). */
    @Override
    protected String deLejos(double d) {
        long ahora = level().getGameTime();
        if (ahora >= tiradaEn) {
            tiradaEn = ahora + 30;
            tirada = random.nextFloat();
        }
        return d >= SALTO_DESDE && d <= SALTO_HASTA && tirada < 0.4F ? "salto" : null;
    }

    @Override
    protected float danoDe(String a) {
        return switch (a) {
            case "dentellada" -> DENTELLADA;
            case "sacudida" -> SACUDIDA;
            case "salto" -> SALTO;
            default -> MORDISCO;
        };
    }

    /** El salto le echa atras; la sacudida, un poco. */
    @Override
    protected double empujon(String a) {
        return switch (a) {
            case "salto" -> 0.7;
            case "sacudida" -> 0.25;
            default -> 0.0;
        };
    }

    /** Lo que muerde: la boca. */
    @Override
    protected Vec3[] golpea(String a, Animaciones.Clip c, float t) {
        return HojaHueco.boca(this, c, t, accionYaw());
    }

    @Override
    protected double grosor(String a) {
        return 0.3;
    }

    /** Cada mordisco que no se para envenena (se acumula). */
    @Override
    protected void alDar(ServerLevel sl, LivingEntity s, String a, float dano, boolean dio, boolean parado) {
        if (!dio || parado) return;
        float v = switch (a) {
            case "sacudida" -> VENENO_SACUDIDA;
            case "salto" -> VENENO_SALTO;
            default -> VENENO_MORDISCO;
        };
        Estados.acumular(sl, s, Estados.Efecto.VENENO, v, this);
    }

    /** El chasquido de los dientes (al empezar a morder; en la sacudida, tambien al empezar a sacudir). */
    @Override
    protected SoundEvent sonidoDe(String a) {
        return Enemigos.PERRO_MORDISCO.get();
    }

    @Override
    protected float tonoGolpe() {
        return 1.0F;
    }

    /** Espera poco entre un ataque y otro (pero algo: si no, con cada mordisco el jugador se tambaleaba sin poder hacer nada). */
    @Override
    protected int esperaTras() {
        return 12 + random.nextInt(28);
    }

    /** Entre un mordisco y otro se vuelve deprisa hacia el. */
    @Override
    protected float giroEntreGolpes() {
        return 12F;
    }

    /** Al saltar, el rugido; al morder, a veces, un gruñido. */
    @Override
    public void hacer(String accion, float yaw) {
        super.hacer(accion, yaw);
        if (level().isClientSide) return;
        if ("salto".equals(accion)) playSound(Enemigos.PERRO_SALTO.get(), 1.2F, 0.92F + random.nextFloat() * 0.12F);
        else if (("mordisco".equals(accion) || "sacudida".equals(accion)) && random.nextFloat() < 0.5F)
            playSound(Enemigos.PERRO_GRUNIDO.get(), 0.9F, 1.0F + random.nextFloat() * 0.12F);
    }

    /** Se aparta de los golpes de un salto atras (a menudo: es rapido; recula 1,2: `perro_pelea.COMBATE`). */
    @Override
    protected float apartarse() {
        return 0.55F;
    }

    @Override
    protected int elegirVariante() {
        return 0;
    }

    /** No lleva nada en las manos. */
    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
    }

    @Override
    protected int runas() {
        return RUNAS_P + random.nextInt(RUNAS_P_MAS + 1);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        float r = random.nextFloat();
        ponerPelo(r < 0.55F ? PARDO : r < 0.8F ? GRIS : NEGRO, random.nextFloat() < CON_JACO, random.nextFloat() < CON_CADENA);
        return out;
    }

    /** Para ponerlo a mano (la prueba): el pelo, lo que lleva y su sitio de ronda. */
    public void preparar(int pelo, boolean jaco, boolean cadena) {
        preparar(0);
        ponerPelo(pelo, jaco, cadena);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Pelo", entityData.get(PELO));
        tag.putByte("Lleva", entityData.get(LLEVA));
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(PELO, tag.getByte("Pelo"));
        entityData.set(LLEVA, tag.getByte("Lleva"));
    }

    // ------------------------------------------------------------------ los ruidos

    /** Al ver a alguien: el gruñido (y, a veces, ladra). */
    @Override
    public void alertar(LivingEntity quien) {
        boolean antes = estado() == ALERTA;
        super.alertar(quien);
        if (!antes && estado() == ALERTA && !level().isClientSide) {
            playSound(Enemigos.PERRO_GRUNIDO.get(), 1.0F, 0.9F + random.nextFloat() * 0.15F);
            grunidos++;
            proximoRuido = 30 + random.nextInt(40);
        }
    }

    /** Alerta, gruñe y ladra de vez en cuando; en calma, alguna vez un gruñido bajo. */
    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide || !isAlive()) return;
        if (--proximoRuido > 0) return;
        if (estado() == ALERTA) {
            if (random.nextFloat() < 0.45F) {
                playSound(Enemigos.PERRO_LADRIDO.get(), 1.2F, 0.88F + random.nextFloat() * 0.15F);
                ladridos++;
            } else {
                playSound(Enemigos.PERRO_GRUNIDO.get(), 0.9F, 0.9F + random.nextFloat() * 0.15F);
                grunidos++;
            }
            proximoRuido = 40 + random.nextInt(60);
        } else {
            if (random.nextFloat() < 0.3F) playSound(Enemigos.PERRO_GRUNIDO.get(), 0.35F, 0.95F + random.nextFloat() * 0.1F);
            proximoRuido = 160 + random.nextInt(240);
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource d) {
        return Enemigos.PERRO_GANIDO.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return Enemigos.PERRO_MUERTE.get();
    }

    @Override
    protected float getSoundVolume() {
        return 1.0F;
    }

    /** Los pasos: las patas (y las unas en la piedra). */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.08F, s.getPitch() * 1.2F);
        playSound(Enemigos.PERRO_PASOS.get(), 0.35F, 0.9F + random.nextFloat() * 0.2F);
    }
}
