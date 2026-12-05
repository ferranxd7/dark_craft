package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Proyectil;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * El ballestero hueco (parte 13e1; ver {@link TiradorHueco}): el gambeson acolchado y, encima, la brigantina (el pano azul de la
 * guarnicion sobre las placas remachadas), la cofia de malla con el bacinete en punta y la aljaba de los virotes a la cadera; la
 * ballesta de acero en las manos (la derecha en la llave, la izquierda debajo del tablero). Apunta con la culata en la mejilla.
 * Si tiene la ballesta armada ({@link #cargada}: la cuerda en la nuez y el virote encima) lo dice al cliente, que la dibuja asi
 * (la propiedad {@code darkcraft:armada} del objeto).
 *
 * <p>Sus disparos (parte 13e2b; {@code tools/enemigos/ballestero_tiro.py}): con la ballesta armada, si le ve y esta a tiro,
 * <b>apunta</b> ("apuntar": quieto, la culata en la mejilla), le sigue con la ballesta (hacia donde estara cuando le llegue el
 * virote, algo por encima) y, al cabo de un rato al azar, <b>dispara</b> ("disparo": el virote, un {@link Proyectil}, sale del
 * tablero, casi sin fallar: el virote va mas deprisa y mas derecho que la flecha y hace mas dano). Despues la <b>arma</b>
 * ("armar", 2,8 s): la pone de punta en el suelo, mete el pie en el estribo, tira de la cuerda con las dos manos hasta la nuez,
 * coge un virote de la aljaba y lo pone en el tablero; mientras, no se mueve ni dispara (es cuando hay que ir a por el). Si le
 * cortan (un golpe que le tambalea), vuelve a empezar.
 */
public class BallesteroHueco extends TiradorHueco {
    private static final EntityDataAccessor<Boolean> CARGADA = SynchedEntityData.defineId(BallesteroHueco.class,
            EntityDataSerializers.BOOLEAN);
    /** Desde donde sale el virote (su centro en el tablero, apuntando; pixeles, en los ejes del cuerpo). */
    public static final float[] SALIDA = {-1.63F, 26.03F, 13.62F};
    /** Lo que se inclina el cuerpo para apuntar arriba o abajo: de la cintura (su pivote) para arriba. */
    public static final float PIVOTE_Y = 17.8F, PIVOTE_Z = -0.1F;
    /** Hasta donde tira (de centro a centro): ni a menos de 2,5 ni a mas de 28. */
    public static final double TIRA_CERCA = 2.5, TIRA_LEJOS = 28.0;
    /** Lo que falla (radianes de media, al azar): menos que el arquero. */
    public static final double FALLA = 0.007;

    /** Cuando dispara (apuntando: los segundos desde que empezo a apuntar) y lo que le adelanta el virote a su enemigo (0 a 1). */
    private float disparaA, adelanta;
    private long proximoTiro;
    /** Para la prueba: los que ha disparado. */
    public int disparados;
    /** Para la prueba: que dispare en cuanto pueda (sin esperar al azar). */
    public static boolean disparaEnseguida;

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

    // ------------------------------------------------------------------ los disparos (parte 13e2b)

    @Override
    protected boolean tirar(LivingEntity obj, double d, boolean veo) {
        long ahora = level().getGameTime();
        if (ahora < proximoTiro) return false;
        if (!cargada()) {
            hacer("armar", getYRot());
            return true;
        }
        if (!veo || d < TIRA_CERCA || d > TIRA_LEJOS) return false;
        Vec3 desde = salida(yawHacia(obj), 0F);
        if (aliadoEnMedio(desde, obj.position().add(0, obj.getBbHeight() * 0.6, 0), obj)) return false;
        hacer("apuntar", yawHacia(obj));
        Animaciones.Clip c = Animaciones.de(cuerpo()).clip(clipDe("apuntar"));
        float desdeT = c.suelta != null ? c.suelta[0] : 0.3F;
        disparaA = disparaEnseguida ? desdeT : desdeT + 0.2F + random.nextFloat() * 1.2F;
        adelanta = 0.6F + random.nextFloat() * 0.4F;
        return true;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide || !isAlive()) return;
        Animaciones.Clip c = clipAccion();
        if (c == null) return;
        String a = accion();
        float t = tAccion(0F), antes = t - 0.05F;
        LivingEntity obj = getTarget();
        if ("armar".equals(a)) {
            // armandola: quieto (agachado, con el pie en el estribo); al bajarla y al subirla se vuelve despacio hacia su enemigo
            if (obj != null && obj.isAlive() && (t < 0.3F || t > 1.85F))
                yawAccion(Mth.approachDegrees(accionYaw(), yawHacia(obj), 4F));
            setXRot(Mth.approach(getXRot(), 0F, 6F));
            if (c.cuerda != null && cruza(antes, t, c.cuerda[0])) sonar(Armas.BALLESTA_TENSAR.get(), 0.8F, 1F);
            if (c.cebada != null && cruza(antes, t, c.cebada[0])) sonar(Armas.BALLESTA_NUEZ.get(), 0.9F, 1F);
            // (el virote en el tablero: un clic mas flojo)
            if (c.flecha != null && cruza(antes, t, c.flecha[1])) {
                sonar(Armas.BALLESTA_NUEZ.get(), 0.35F, 1.45F);
                if (!cargada()) cargar(true);
            }
            return;
        }
        if (!"apuntar".equals(a) || !cargada() || obj == null || !obj.isAlive()) return;
        // le sigue con la ballesta: hacia donde estara cuando le llegue el virote, y algo por encima
        Vec3 dir = apuntar(obj, accionYaw(), getXRot());
        float yaw = (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
        float pitch = (float) -Math.toDegrees(Math.asin(Mth.clamp(dir.y, -1.0, 1.0)));
        yawAccion(Mth.approachDegrees(accionYaw(), yaw, 9F));
        setXRot(Mth.approach(getXRot(), Mth.clamp(pitch, -60F, 60F), 5F));
        // dispara (si le ve y no hay uno de los suyos en medio; si no, aguanta)
        if (t >= disparaA && hasLineOfSight(obj)) {
            Vec3 desde = salida(accionYaw(), getXRot());
            if (aliadoEnMedio(desde, obj.position().add(0, obj.getBbHeight() * 0.6, 0), obj)) return;
            disparar(obj);
        }
    }

    private static boolean cruza(float antes, float t, float x) {
        return antes < x && t >= x;
    }

    private void sonar(SoundEvent s, float vol, float tono) {
        level().playSound(null, getX(), getY() + 0.8, getZ(), s, SoundSource.HOSTILE, vol, tono * (0.95F + random.nextFloat() * 0.1F));
    }

    /** La direccion para dar a su enemigo desde donde sale el virote (con la ballesta hacia `yaw` y `pitch`). */
    private Vec3 apuntar(LivingEntity obj, float yaw, float pitch) {
        Vec3 desde = salida(yaw, pitch);
        return Proyectil.apuntar(desde, dondeEstara(obj, desde, Proyectil.VEL_VIROTE, adelanta), Proyectil.VEL_VIROTE);
    }

    private void disparar(LivingEntity obj) {
        Vec3 desde = salida(accionYaw(), getXRot());
        Vec3 dir = desviar(apuntar(obj, accionYaw(), getXRot()), FALLA);
        float dano = Armas.BALLESTA.get().dano;
        level().addFreshEntity(Proyectil.de(level(), this, Proyectil.VIROTE, dano, desde, dir));
        level().playSound(null, desde.x, desde.y, desde.z, Armas.BALLESTA_DISPARO.get(), SoundSource.HOSTILE, 1.1F,
                0.95F + random.nextFloat() * 0.1F);
        cargar(false);
        disparados++;
        hacer("disparo", accionYaw());
        // (lo que espera hasta armarla: lo que dura el disparo y algo mas)
        proximoTiro = level().getGameTime() + 11 + 3 + random.nextInt(10);
    }

    /** Desde donde sale el virote con el cuerpo hacia `yaw` y lo de arriba inclinado `pitch` (positivo, hacia abajo). */
    public Vec3 salida(float yaw, float pitch) {
        double p = Math.toRadians(pitch);
        double y = SALIDA[1] - PIVOTE_Y, z = SALIDA[2] - PIVOTE_Z;
        double y2 = y * Math.cos(p) - z * Math.sin(p), z2 = y * Math.sin(p) + z * Math.cos(p);
        double bx = SALIDA[0] / 16.0, by = (y2 + PIVOTE_Y) / 16.0, bz = (z2 + PIVOTE_Z) / 16.0;
        double r = Math.toRadians(yaw);
        return position().add(bx * Math.cos(r) - bz * Math.sin(r), by, bx * Math.sin(r) + bz * Math.cos(r));
    }

    /** Para la prueba: que apunte ya hacia su enemigo (si la tiene armada). */
    public boolean apuntarPrueba(LivingEntity obj) {
        setTarget(obj);
        return cargada() && tirar(obj, distanciaA(obj), true);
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
