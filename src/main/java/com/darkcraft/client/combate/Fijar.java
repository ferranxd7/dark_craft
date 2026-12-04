package com.darkcraft.client.combate;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * Fijar al enemigo (parte 13a; como en Elden Ring): con su tecla (el boton central del raton) se fija al que mejor se ve —el mas
 * cerca del centro de la pantalla, a menos de {@link #ALCANCE} y a la vista— y se suelta con la misma tecla; si no hay nadie, la
 * camara vuelve detras del jugador. Fijado: la camara y el jugador miran hacia el (el jugador anda de lado a su alrededor), un
 * golpe de raton hacia un lado pasa al siguiente por ese lado y se suelta solo si muere, se va lejos ({@link #SUELTA}) o se
 * pierde de vista un rato. Vale en las dos vistas: en primera persona el jugador lo sigue con la mirada ({@link #primeraPersona}).
 * La marca, en {@link Hud}.
 */
public final class Fijar {
    private Fijar() {}

    static final double ALCANCE = 24, SUELTA = 34;
    /** Ticks sin verlo antes de soltarlo (2 s). */
    private static final int SIN_VER = 40;
    /** Lo que hay que mover el raton de golpe para pasar al siguiente (unidades de {@code Entity.turn}, ~pixeles). */
    private static final double GOLPE = 150;

    private static LivingEntity objetivo;
    private static int sinVer;
    /** Lo movido de lado desde el ultimo cambio (se va olvidando: solo cuenta un golpe rapido). */
    private static double empuje;
    private static long ultimoCambio, ultimoFotograma;

    /** El enemigo fijado (null: ninguno). */
    public static LivingEntity objetivo() {
        if (objetivo != null && (!objetivo.isAlive() || objetivo.isRemoved())) objetivo = null;
        return objetivo;
    }

    public static void soltar() {
        objetivo = null;
        empuje = 0;
    }

    /** La tecla: fija al que mejor se ve o, si ya hay uno, lo suelta; si no hay nadie, la camara vuelve detras del jugador. */
    public static void pulsar() {
        if (objetivo() != null) {
            soltar();
            return;
        }
        LivingEntity e = mejor(null, 0);
        if (e == null) {
            Camara.recentrar();
            return;
        }
        fijar(e);
    }

    /** Fija a este (tambien para la prueba de la CI). */
    public static void fijar(LivingEntity e) {
        objetivo = e;
        sinVer = 0;
        empuje = 0;
        ultimoCambio = System.currentTimeMillis();
    }

    /** Si se le puede fijar: vivo, no el jugador ni los suyos, que se vea. */
    static boolean vale(LocalPlayer p, Entity e) {
        if (!(e instanceof LivingEntity le) || e == p || !le.isAlive() || le.isRemoved() || e.isSpectator() || !e.isPickable())
            return false;
        if (e instanceof ArmorStand || e.isInvisibleTo(p) || p.isAlliedTo(e)) return false;
        if (e instanceof OwnableEntity o && p.getUUID().equals(o.getOwnerUUID())) return false;
        return true;
    }

    /** El punto al que se mira de un ser (el pecho). */
    static Vec3 punto(Entity e, float pt) {
        return e.getPosition(pt).add(0, e.getBbHeight() * 0.58, 0);
    }

    /** Desde donde se mira: la camara de tercera persona o los ojos. */
    private static Vec3[] vista(LocalPlayer p) {
        Minecraft mc = Minecraft.getInstance();
        var cam = mc.gameRenderer.getMainCamera();
        Vec3 desde = cam.isInitialized() ? cam.getPosition() : p.getEyePosition();
        float y = cam.isInitialized() ? cam.getYRot() : p.getYRot(), x = cam.isInitialized() ? cam.getXRot() : p.getXRot();
        return new Vec3[]{desde, Vec3.directionFromRotation(x, y)};
    }

    /**
     * El que mejor se ve: el mas cerca del centro de la pantalla (y un poco el mas cerca). Con {@code lado} distinto de 0, el
     * siguiente a ese lado de {@code desde} (+1 a la derecha, -1 a la izquierda): el mas cercano por ese lado en la pantalla.
     */
    private static LivingEntity mejor(LivingEntity desde, int lado) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null) return null;
        Vec3[] v = vista(p);
        Vec3 ojo = p.getEyePosition();
        List<Entity> todos = mc.level.getEntities(p, p.getBoundingBox().inflate(ALCANCE), e -> vale(p, e));
        LivingEntity elegido = null;
        double mejor = Double.MAX_VALUE;
        float yawDesde = desde == null ? 0 : Camara.angulos(v[0], punto(desde, 1F))[0];
        for (Entity e : todos) {
            if (e == desde) continue;
            Vec3 pe = punto(e, 1F);
            double d = pe.distanceTo(ojo);
            if (d > ALCANCE || !p.hasLineOfSight(e)) continue;
            Vec3 hacia = pe.subtract(v[0]);
            double l = hacia.length();
            if (l < 1e-3) continue;
            double ang = Math.toDegrees(Math.acos(Mth.clamp(hacia.dot(v[1]) / l, -1, 1)));
            double nota;
            if (lado == 0) {
                if (ang > 55) continue;
                nota = ang + d * 1.2;
            } else {
                if (ang > 80) continue;
                float dy = Mth.wrapDegrees(Camara.angulos(v[0], pe)[0] - yawDesde);
                if (dy * lado <= 1F) continue;
                nota = Math.abs(dy) + d * 0.4;
            }
            if (nota < mejor) {
                mejor = nota;
                elegido = (LivingEntity) e;
            }
        }
        return elegido;
    }

    /** El raton, fijado: un golpe rapido hacia un lado pasa al siguiente por ese lado. */
    public static void empujon(double dx) {
        long ahora = System.currentTimeMillis();
        // se olvida deprisa (un golpe de raton, no ir moviendolo poco a poco)
        empuje *= Math.exp(-(ahora - ultimoFotograma) / 120.0);
        ultimoFotograma = ahora;
        if (ahora - ultimoCambio < 300) {
            empuje = 0;
            return;
        }
        empuje += dx;
        if (Math.abs(empuje) < GOLPE || objetivo == null) return;
        LivingEntity otro = mejor(objetivo, empuje > 0 ? 1 : -1);
        empuje = 0;
        if (otro != null) fijar(otro);
    }

    /** Cada tick: se suelta si muere, se va lejos o lleva un rato sin verse. */
    public static void tick(LocalPlayer p) {
        LivingEntity e = objetivo();
        if (e == null) return;
        if (!p.isAlive() || e.level() != p.level() || e.distanceTo(p) > SUELTA || !vale(p, e)) {
            soltar();
            return;
        }
        sinVer = p.hasLineOfSight(e) ? 0 : sinVer + 1;
        if (sinVer > SIN_VER) soltar();
    }

    /** Hacia donde mirar desde el punto de giro de la camara para tener al fijado delante (null: ninguno). */
    static float[] angulos(Vec3 piv, float pt) {
        LivingEntity e = objetivo();
        if (e == null) return null;
        float[] a = Camara.angulos(piv, punto(e, pt));
        // un poco mas hacia abajo que el (asi se ve tambien al jugador), y no tanto si esta muy cerca y es alto
        a[1] = Mth.clamp(a[1] + 9F, -60F, 70F);
        return a;
    }

    /** Hacia donde tiene que mirar el jugador para mirar al fijado (null: ninguno). */
    public static float[] haciaObjetivo(LocalPlayer p) {
        LivingEntity e = objetivo();
        if (e == null) return null;
        return Camara.angulos(p.getEyePosition(), punto(e, 1F));
    }

    /**
     * En primera persona, fijado: el jugador lo sigue con la mirada en cada fotograma (como haria el raton). Devuelve el yaw y el
     * pitch de la camara (null: nada que hacer).
     */
    public static float[] primeraPersona(Entity cam, float pt) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        LivingEntity e = objetivo();
        if (e == null || p == null || cam != p || p.isPassenger()) return null;
        long ahora = System.nanoTime();
        double dt = ultimoGiro == 0 ? 0.05 : Mth.clamp((ahora - ultimoGiro) / 1e9, 0, 0.1);
        ultimoGiro = ahora;
        float[] a = Camara.angulos(p.getEyePosition(pt), punto(e, pt));
        float k = (float) (1 - Math.exp(-dt / 0.09));
        float dy = Mth.wrapDegrees(a[0] - p.getYRot()) * k, dp = (Mth.clamp(a[1], -80F, 80F) - p.getXRot()) * k;
        p.setYRot(p.getYRot() + dy);
        p.setXRot(Mth.clamp(p.getXRot() + dp, -90F, 90F));
        p.yRotO += dy;
        p.xRotO += dp;
        return new float[]{p.getYRot(), p.getXRot()};
    }

    private static long ultimoGiro;
}
