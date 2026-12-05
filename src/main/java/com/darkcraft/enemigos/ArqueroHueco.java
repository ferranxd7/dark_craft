package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Proyectil;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * El arquero hueco (parte 13e1; ver {@link TiradorHueco}): el gambeson acolchado, la capucha de lana verde con su esclavina a
 * picos y la aljaba de las flechas a la espalda (asoma sobre el hombro derecho, con su correa por el pecho); el arco largo de
 * tejo en la mano izquierda (la derecha, libre o en la cuerda). Sus animaciones llevan el prefijo "arco_".
 *
 * <p>Sus disparos (parte 13e2; {@code tools/enemigos/arquero_tiro.py}): sin flecha encocada ({@link #cargado}), la coge de la
 * aljaba y la encoca ("cargar"); con ella, si le ve y esta a tiro, <b>tensa</b> ("tensar": sube el arco, se pone de lado y tira de
 * la cuerda hasta la cara), le sigue con el arco (hacia donde estara cuando le llegue la flecha y algo por encima) y, al cabo de
 * un rato al azar (para que no se sepa cuando), <b>suelta</b> ("soltar"): la flecha ({@link Proyectil}) sale de donde estaba
 * encocada, algo desviada (lo que falla un arquero). Entre tiro y tiro se mueve de lado; no tira si hay uno de los suyos en medio.
 */
public class ArqueroHueco extends TiradorHueco {
    private static final EntityDataAccessor<Boolean> CARGADO = SynchedEntityData.defineId(ArqueroHueco.class,
            EntityDataSerializers.BOOLEAN);
    /** Desde donde sale la flecha (el centro de la flecha encocada, tensando del todo; pixeles, en los ejes del cuerpo). */
    public static final float[] SALIDA = {-1.53F, 24.86F, 8.33F};
    /** Lo que se inclina el cuerpo para apuntar arriba o abajo: de la cintura (su pivote) para arriba. */
    public static final float PIVOTE_Y = 17.8F, PIVOTE_Z = -0.1F;
    /** Hasta donde tira (de centro a centro): ni a menos de 2,5 ni a mas de 26. */
    public static final double TIRA_CERCA = 2.5, TIRA_LEJOS = 26.0;
    /** Lo que falla (radianes de media, al azar). */
    public static final double FALLA = 0.011;

    /** Cuando suelta (tensando: los segundos desde que empezo a tensar) y lo que le adelanta la flecha a su enemigo (0 a 1). */
    private float sueltaA, adelanta;
    private long proximoTiro;
    /** Para la prueba: las que ha soltado. */
    public int soltadas;
    /** Para la prueba: que suelte en cuanto pueda (sin esperar al azar). */
    public static boolean sueltaEnseguida;

    public ArqueroHueco(EntityType<? extends ArqueroHueco> t, Level l) {
        super(t, l);
    }

    public static net.minecraft.world.entity.ai.attributes.AttributeSupplier.Builder atributos() {
        return TiradorHueco.atributos(1.0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(CARGADO, false);
    }

    /** Si tiene una flecha encocada (o en la mano). */
    public boolean cargado() {
        return entityData.get(CARGADO);
    }

    public void cargar(boolean si) {
        entityData.set(CARGADO, si);
    }

    @Override
    public String textura() {
        return "darkcraft:entity/tirador_hueco_arquero";
    }

    @Override
    public boolean lleva(String grupo) {
        return switch (grupo) {
            case "capucha", "aljaba_flechas" -> true;
            default -> false;
        };
    }

    @Override
    public String casco() {
        return "capucha";
    }

    @Override
    public String estilo() {
        return "arco_";
    }

    /** El arco en la mano izquierda; la derecha, libre (para la cuerda). */
    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        setItemSlot(EquipmentSlot.OFFHAND, new ItemStack(Armas.ARCO_LARGO.get()));
    }

    // ------------------------------------------------------------------ los disparos (parte 13e2)

    @Override
    protected boolean tirar(LivingEntity obj, double d, boolean veo) {
        long ahora = level().getGameTime();
        if (ahora < proximoTiro) return false;
        if (!cargado()) {
            hacer("cargar", getYRot());
            level().playSound(null, getX(), getY() + 1.5, getZ(), Armas.ENCOCAR.get(), SoundSource.HOSTILE, 0.7F,
                    0.9F + random.nextFloat() * 0.2F);
            return true;
        }
        if (!veo || d < TIRA_CERCA || d > TIRA_LEJOS) return false;
        Vec3 desde = salida(yawHacia(obj), 0F);
        if (aliadoEnMedio(desde, obj.position().add(0, obj.getBbHeight() * 0.6, 0), obj)) return false;
        hacer("tensar", yawHacia(obj));
        Animaciones.Clip c = Animaciones.de(cuerpo()).clip(clipDe("tensar"));
        float desdeT = c.suelta != null ? c.suelta[0] : 0.8F;
        sueltaA = sueltaEnseguida ? desdeT : desdeT + 0.1F + random.nextFloat() * 1.1F;
        adelanta = 0.55F + random.nextFloat() * 0.45F;
        level().playSound(null, getX(), getY() + 1.5, getZ(), Armas.ARCO_TENSAR.get(), SoundSource.HOSTILE, 0.9F,
                0.92F + random.nextFloat() * 0.16F);
        return true;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide || !isAlive()) return;
        Animaciones.Clip c = clipAccion();
        if (c == null) return;
        String a = accion();
        float t = tAccion(0F);
        LivingEntity obj = getTarget();
        // encocando, se vuelve despacio hacia su enemigo; encocada, la tiene
        if ("cargar".equals(a)) {
            if (obj != null && obj.isAlive()) yawAccion(Mth.approachDegrees(accionYaw(), yawHacia(obj), 5F));
            if (c.flecha != null && t >= c.flecha[1] && !cargado()) cargar(true);
        }
        if (!"tensar".equals(a) || !cargado() || obj == null || !obj.isAlive()) return;
        // le sigue con el arco: hacia donde estara cuando le llegue la flecha, y algo por encima
        Vec3 dir = apuntar(obj, accionYaw(), getXRot());
        float yaw = (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
        float pitch = (float) -Math.toDegrees(Math.asin(Mth.clamp(dir.y, -1.0, 1.0)));
        yawAccion(Mth.approachDegrees(accionYaw(), yaw, 9F));
        setXRot(Mth.approach(getXRot(), Mth.clamp(pitch, -60F, 60F), 5F));
        // suelta (si le ve y no hay uno de los suyos en medio; si no, aguanta)
        if (t >= sueltaA && hasLineOfSight(obj)) {
            Vec3 desde = salida(accionYaw(), getXRot());
            if (aliadoEnMedio(desde, obj.position().add(0, obj.getBbHeight() * 0.6, 0), obj)) return;
            soltar(obj);
        }
    }

    /** La direccion para dar a su enemigo desde donde sale la flecha (con el arco hacia `yaw` y `pitch`). */
    private Vec3 apuntar(LivingEntity obj, float yaw, float pitch) {
        Vec3 desde = salida(yaw, pitch);
        return Proyectil.apuntar(desde, dondeEstara(obj, desde, Proyectil.VEL_FLECHA, adelanta), Proyectil.VEL_FLECHA);
    }

    private void soltar(LivingEntity obj) {
        Vec3 desde = salida(accionYaw(), getXRot());
        Vec3 dir = desviar(apuntar(obj, accionYaw(), getXRot()), FALLA);
        float dano = Armas.ARCO_LARGO.get().dano;
        level().addFreshEntity(Proyectil.de(level(), this, Proyectil.FLECHA, dano, desde, dir));
        level().playSound(null, desde.x, desde.y, desde.z, Armas.ARCO_SOLTAR.get(), SoundSource.HOSTILE, 1.0F,
                0.94F + random.nextFloat() * 0.12F);
        cargar(false);
        soltadas++;
        hacer("soltar", accionYaw());
        // (lo que espera hasta el siguiente: lo que dura soltar y algo mas)
        proximoTiro = level().getGameTime() + 14 + 8 + random.nextInt(28);
    }

    /** Desde donde sale la flecha con el cuerpo hacia `yaw` y lo de arriba inclinado `pitch` (positivo, hacia abajo). */
    public Vec3 salida(float yaw, float pitch) {
        double p = Math.toRadians(pitch);
        double y = SALIDA[1] - PIVOTE_Y, z = SALIDA[2] - PIVOTE_Z;
        double y2 = y * Math.cos(p) - z * Math.sin(p), z2 = y * Math.sin(p) + z * Math.cos(p);
        double bx = SALIDA[0] / 16.0, by = (y2 + PIVOTE_Y) / 16.0, bz = (z2 + PIVOTE_Z) / 16.0;
        double r = Math.toRadians(yaw);
        return position().add(bx * Math.cos(r) - bz * Math.sin(r), by, bx * Math.sin(r) + bz * Math.cos(r));
    }

    /** Para la prueba: que tense ya hacia su enemigo (si tiene flecha). */
    public boolean tensarPrueba(LivingEntity obj) {
        setTarget(obj);
        return cargado() && tirar(obj, distanciaA(obj), true);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("Cargado", cargado());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("Cargado")) cargar(tag.getBoolean("Cargado"));
    }
}
