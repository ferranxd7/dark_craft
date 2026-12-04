package com.darkcraft.client.combate;

import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.Input;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ItemFrame;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * La camara en tercera persona de Dark Craft (parte 13a; el formulario de los enemigos, respuestas 1 y 5: "como Elden Ring y
 * ademas en tercera persona", "detras y un poco a un lado"). La camara va suelta del jugador: el raton la gira alrededor de el
 * ({@link #girar}, desde {@code GiroMixin}) y el jugador se vuelve hacia donde anda, con lo que se pulsa contado desde la camara
 * ({@link #mover}, en {@code MovementInputUpdateEvent}); fijado a un enemigo ({@link Fijar}), mira hacia el y anda de lado. La
 * camara se pone detras del hombro (el de los ajustes), un poco por encima y a la distancia de los ajustes, sin atravesar
 * paredes ({@link #calcular}, desde {@code CamaraMixin}); el punto donde se mira (lo que se abre, lo que se golpea) sale de la
 * camara ({@link #apuntar}, desde {@code ApuntarMixin}).
 */
public final class Camara {
    private Camara() {}

    /** Lo que se le pone a la camara del juego en cada fotograma. */
    public record Vista(Vec3 pos, float yaw, float pitch) {}

    /** Los angulos de la camara (grados, como los del juego: el yaw 0 mira al sur, el pitch positivo mira abajo). */
    static float yaw, pitch;
    private static boolean lista;
    /** El punto de giro (los ojos) con la altura suavizada (los escalones no dan saltos), y la distancia de ahora. */
    private static double pivY, dist;
    private static long ultimo;
    /** Lo del ultimo fotograma: donde quedo la camara y hacia donde miraba (para el punto de mira). */
    private static Vec3 ultimaPos, ultimoFwd;
    /** Volver detras del jugador (la tecla de fijar sin nadie a quien fijar), poco a poco: hasta que llega. */
    private static boolean recentrando;
    /** En la prueba de la CI: la camara de tercera persona, aunque la CI vaya en primera. */
    public static boolean pruebaCI;

    static final boolean CI = Boolean.getBoolean("darkcraft.ciClient");

    /** Si la camara de Dark Craft esta puesta (tercera persona, la de detras, siguiendo al jugador, a pie). */
    public static boolean activa() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return false;
        if (CI ? !pruebaCI : !Ajustes.tercera) return false;
        if (mc.player.isPassenger() || mc.player.isSleeping() || mc.player.isSpectator()) return false;
        return mc.options.getCameraType() == CameraType.THIRD_PERSON_BACK && mc.getCameraEntity() == mc.player;
    }

    /** Que la camara empiece otra vez detras del jugador (al entrar, al cambiar de vista). */
    public static void reiniciar() {
        lista = false;
        recentrando = false;
    }

    public static float yaw() {
        return yaw;
    }

    public static float pitch() {
        return pitch;
    }

    /** La distancia de ahora de la camara al hombro (menos que la de los ajustes si hay una pared detras). */
    public static double distancia() {
        return dist;
    }

    /** Para la prueba de la CI: pone la camara mirando hacia ahi. */
    public static void poner(float y, float p) {
        yaw = Mth.wrapDegrees(y);
        pitch = p;
        lista = true;
        recentrando = false;
    }

    /** La tecla de fijar sin nadie delante: la camara vuelve detras del jugador. */
    static void recentrar() {
        recentrando = true;
    }

    private static void empezar(Entity e) {
        yaw = e.getYRot();
        pitch = 12F;
        pivY = e.getEyeY();
        dist = Ajustes.distancia;
        lista = true;
        recentrando = false;
    }

    /** El raton (lo que el juego le daria al jugador, {@code Entity.turn}): gira la camara alrededor del jugador. */
    public static void girar(double dx, double dy) {
        float y = (float) (dx * 0.15), p = (float) (dy * 0.15);
        if (Math.abs(y) + Math.abs(p) > 0.5F) recentrando = false;
        yaw = Mth.wrapDegrees(yaw + y);
        pitch = Mth.clamp(pitch + p, -70F, 75F);
    }

    /** Donde va la camara en este fotograma. */
    public static Vista calcular(BlockGetter level, Entity e, float pt) {
        if (!lista) empezar(e);
        long ahora = System.nanoTime();
        double dt = ultimo == 0 ? 0.05 : Mth.clamp((ahora - ultimo) / 1e9, 0, 0.1);
        ultimo = ahora;
        Vec3 ojo = e.getEyePosition(pt);
        // el punto de giro: los ojos, con lo alto suavizado (al subir un escalon o agacharse la camara no da un salto)
        if (Math.abs(ojo.y - pivY) > 2.5) pivY = ojo.y;
        else pivY += (ojo.y - pivY) * (1 - Math.exp(-dt / 0.08));
        Vec3 piv = new Vec3(ojo.x, pivY, ojo.z);
        // fijado a un enemigo: la camara se va volviendo hacia el; sin nadie, si se pidio, otra vez detras del jugador
        float[] hacia = Fijar.angulos(piv, pt);
        if (hacia != null) {
            recentrando = false;
            float k = (float) (1 - Math.exp(-dt / 0.10));
            yaw = Mth.wrapDegrees(yaw + Mth.wrapDegrees(hacia[0] - yaw) * k);
            pitch += (hacia[1] - pitch) * k;
        } else if (recentrando) {
            float k = (float) (1 - Math.exp(-dt / 0.08));
            float dy = Mth.wrapDegrees(e.getViewYRot(pt) - yaw), dp = 12F - pitch;
            yaw = Mth.wrapDegrees(yaw + dy * k);
            pitch += dp * k;
            if (Math.abs(dy) < 0.5F && Math.abs(dp) < 0.5F) recentrando = false;
        }
        double yr = Math.toRadians(yaw), pr = Math.toRadians(pitch);
        Vec3 fwd = new Vec3(-Math.sin(yr) * Math.cos(pr), -Math.sin(pr), Math.cos(yr) * Math.cos(pr));
        Vec3 der = new Vec3(-Math.cos(yr), 0, -Math.sin(yr));
        // el hombro: a un lado y algo por encima (sin meterse en la pared de al lado)
        Vec3 hombro = piv.add(der.scale(Ajustes.hombro * 0.72)).add(0, 0.22, 0);
        hombro = libre(level, e, piv, hombro, 0.2);
        // hacia atras, hasta donde deje la pared (se acerca de golpe y se aleja despacio)
        double quiero = Math.max(0.8, Ajustes.distancia), cabe = hueco(level, e, hombro, fwd, quiero);
        if (cabe < dist) dist = cabe;
        else dist += (cabe - dist) * (1 - Math.exp(-dt / 0.25));
        Vec3 pos = hombro.subtract(fwd.scale(dist));
        ultimaPos = pos;
        ultimoFwd = fwd;
        return new Vista(pos, yaw, pitch);
    }

    /** Si la camara esta tan cerca del jugador que se meteria en el (entonces no se le dibuja). */
    public static boolean muyCerca(Entity e, float pt) {
        return ultimaPos != null && ultimaPos.distanceToSqr(e.getEyePosition(pt)) < 0.85 * 0.85;
    }

    /**
     * Lo lejos que se puede ir de {@code desde} a {@code hasta} sin entrar en un bloque (con un margen). Las colisiones de la
     * camara, con la forma con la que se choca (no con la que se ve, como hace el juego: con esa el vidrio no para la camara y en
     * la build 146 se metio por una ventana): las hierbas y las flores no la paran; el vidrio y las rejas, si.
     */
    private static Vec3 libre(BlockGetter level, Entity e, Vec3 desde, Vec3 hasta, double margen) {
        BlockHitResult r = level.clip(new ClipContext(desde, hasta, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, e));
        if (r.getType() == HitResult.Type.MISS) return hasta;
        Vec3 d = hasta.subtract(desde);
        double l = d.length();
        if (l < 1e-6) return desde;
        double t = Math.max(0, r.getLocation().distanceTo(desde) - margen);
        return desde.add(d.scale(t / l));
    }

    /** Como {@code Camera.getMaxZoom}: lo lejos que cabe la camara hacia atras (ocho rayos alrededor). */
    private static double hueco(BlockGetter level, Entity e, Vec3 p, Vec3 fwd, double max) {
        double d = max;
        for (int i = 0; i < 8; i++) {
            double fx = ((i & 1) * 2 - 1) * 0.1, fy = ((i >> 1 & 1) * 2 - 1) * 0.1, fz = ((i >> 2 & 1) * 2 - 1) * 0.1;
            Vec3 a = p.add(fx, fy, fz);
            Vec3 b = new Vec3(p.x - fwd.x * max + fx + fz, p.y - fwd.y * max + fy, p.z - fwd.z * max + fz);
            BlockHitResult r = level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, e));
            if (r.getType() != HitResult.Type.MISS) d = Math.min(d, r.getLocation().distanceTo(p));
        }
        return Math.max(0.3, d - 0.05);
    }

    /**
     * El punto de mira: lo que hay en el centro de la pantalla, desde la camara, al alcance del jugador (lo que hay entre la
     * camara y el jugador no cuenta). Fijado a un enemigo que esta al alcance, el enemigo: los golpes van a el.
     */
    public static void apuntar(float pt) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null || ultimaPos == null || ultimoFwd == null) return;
        Vec3 ojo = p.getEyePosition(pt);
        double alcance = p.getBlockReach(), alcanceSeres = p.getEntityReach();
        LivingEntity fijo = Fijar.objetivo();
        if (fijo != null && fijo.getBoundingBox().distanceToSqr(ojo) <= alcanceSeres * alcanceSeres && p.hasLineOfSight(fijo)) {
            AABB c = fijo.getBoundingBox();
            Vec3 punto = new Vec3(Mth.clamp(ojo.x, c.minX, c.maxX), Mth.clamp(ojo.y, c.minY, c.maxY), Mth.clamp(ojo.z, c.minZ, c.maxZ));
            mc.hitResult = new EntityHitResult(fijo, punto);
            mc.crosshairPickEntity = fijo;
            return;
        }
        Vec3 fwd = ultimoFwd;
        double t = ojo.subtract(ultimaPos).dot(fwd);
        Vec3 ini = ultimaPos.add(fwd.scale(Math.max(0, t)));
        Vec3 fin = ini.add(fwd.scale(Math.max(alcance, alcanceSeres) + 1.5));
        HitResult res = mc.level.clip(new ClipContext(ini, fin, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
        if (res.getType() != HitResult.Type.MISS && res.getLocation().distanceToSqr(ojo) > alcance * alcance)
            res = BlockHitResult.miss(res.getLocation(), Direction.getNearest(fwd.x, fwd.y, fwd.z), BlockPos.containing(res.getLocation()));
        double hasta = res.getType() != HitResult.Type.MISS ? res.getLocation().distanceTo(ini) : ini.distanceTo(fin);
        Vec3 finSer = ini.add(fwd.scale(hasta));
        AABB caja = new AABB(ini, finSer).inflate(1.0);
        EntityHitResult ser = ProjectileUtil.getEntityHitResult(p, ini, finSer, caja,
                x -> !x.isSpectator() && x.isPickable() && x != p && !p.isPassengerOfSameVehicle(x), hasta * hasta);
        mc.crosshairPickEntity = null;
        if (ser != null && ser.getLocation().distanceToSqr(ojo) <= alcanceSeres * alcanceSeres) {
            mc.hitResult = ser;
            if (ser.getEntity() instanceof LivingEntity || ser.getEntity() instanceof ItemFrame) mc.crosshairPickEntity = ser.getEntity();
        } else {
            mc.hitResult = res.getType() == HitResult.Type.MISS
                    ? BlockHitResult.miss(fin, Direction.getNearest(fwd.x, fwd.y, fwd.z), BlockPos.containing(fin)) : res;
        }
    }

    /** Hacia donde mira la camara desde los ojos del jugador (al punto de mira): para disparar, usar o golpear hacia alli. */
    public static float[] apuntado(LocalPlayer p) {
        Minecraft mc = Minecraft.getInstance();
        // (en la prueba de la CI, hacia donde se le dice: asi la camara puede estar de lado mientras se pone en guardia)
        if (EntradaCombate.pruebaHacia != null) return new float[]{EntradaCombate.pruebaHacia, 6F};
        Vec3 ojo = p.getEyePosition();
        Vec3 obj;
        if (mc.hitResult != null && mc.hitResult.getType() != HitResult.Type.MISS) obj = mc.hitResult.getLocation();
        else if (ultimaPos != null && ultimoFwd != null) obj = ultimaPos.add(ultimoFwd.scale(64));
        else return new float[]{yaw, pitch};
        return angulos(ojo, obj);
    }

    /** El yaw y el pitch (los del juego) de {@code desde} hacia {@code hasta}. */
    static float[] angulos(Vec3 desde, Vec3 hasta) {
        Vec3 d = hasta.subtract(desde);
        float y = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
        float x = (float) -Math.toDegrees(Math.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z)));
        return new float[]{Mth.wrapDegrees(y), Mth.clamp(x, -90F, 90F)};
    }

    /** Gira un angulo hacia otro, como mucho {@code max} grados. */
    static float hacia(float desde, float a, float max) {
        float d = Mth.wrapDegrees(a - desde);
        return desde + Mth.clamp(d, -max, max);
    }

    /** Si el jugador esta apuntando (pulsa golpear o usar, o usa algo: un arco, comer...). */
    static boolean apuntando(LocalPlayer p) {
        Minecraft mc = Minecraft.getInstance();
        // (con un arma de Dark Craft, golpear no es apuntar: el golpe ya mira hacia donde toca)
        if (com.darkcraft.combate.Arma.de(p) != null) return p.isUsingItem() || mc.screen == null && mc.options.keyUse.isDown();
        return p.isUsingItem() || mc.screen == null && (mc.options.keyAttack.isDown() || mc.options.keyUse.isDown());
    }

    /** Si el jugador va como el ve (nadando a toda prisa o con las alas): ahi manda hacia donde mira, y mira donde la camara. */
    private static boolean comoMira(LocalPlayer p) {
        return p.isFallFlying() || p.isSwimming();
    }

    /**
     * Lo que se pulsa para andar, contado desde la camara: el jugador se vuelve hacia alli (deprisa, como en Elden Ring) y va en
     * esa direccion aunque no haya acabado de volverse. Fijado a un enemigo (sin correr) o apuntando, mira hacia el (o hacia el
     * punto de mira) y anda de lado o hacia atras.
     */
    public static void mover(LocalPlayer p, Input in) {
        if (!activa()) return;
        if (comoMira(p)) {
            p.setYRot(hacia(p.getYRot(), yaw, 25F));
            p.setXRot(hacia(p.getXRot(), pitch, 15F));
            return;
        }
        float f = in.forwardImpulse, l = in.leftImpulse;
        double s = Math.sin(Math.toRadians(yaw)), c = Math.cos(Math.toRadians(yaw));
        // lo que se quiere, en el mundo (como Entity.getInputVector con el yaw de la camara)
        double mx = l * c - f * s, mz = f * c + l * s;
        double m = Math.sqrt(mx * mx + mz * mz);
        if (m > 1) {
            mx /= m;
            mz /= m;
            m = 1;
        }
        float[] fijo = Fijar.haciaObjetivo(p);
        boolean corre = p.isSprinting() || Minecraft.getInstance().options.keySprint.isDown();
        if (fijo != null && !(corre && m > 1e-3)) {
            p.setYRot(hacia(p.getYRot(), fijo[0], 30F));
            p.setXRot(hacia(p.getXRot(), Mth.clamp(fijo[1], -40F, 40F), 10F));
        } else if (apuntando(p)) {
            float[] a = apuntado(p);
            p.setYRot(hacia(p.getYRot(), a[0], 45F));
        } else if (m > 1e-3) {
            float quiere = (float) Math.toDegrees(Math.atan2(-mx, mz));
            p.setYRot(hacia(p.getYRot(), quiere, 45F));
        } else {
            return;
        }
        // lo que se quiere, contado desde hacia donde mira ahora el jugador
        double ys = Math.sin(Math.toRadians(p.getYRot())), yc = Math.cos(Math.toRadians(p.getYRot()));
        in.leftImpulse = (float) (mx * yc + mz * ys);
        in.forwardImpulse = (float) (-mx * ys + mz * yc);
    }

    /**
     * Cada tick: apuntando (sin enemigo fijado), el jugador mira hacia el punto de mira; si no, la cabeza va algo hacia donde
     * mira la camara (arriba y abajo).
     */
    public static void tick(LocalPlayer p) {
        if (!activa()) return;
        if (!lista) empezar(p);
        if (Fijar.objetivo() != null || comoMira(p)) return;
        if (apuntando(p)) {
            float[] a = apuntado(p);
            p.setYRot(hacia(p.getYRot(), a[0], 60F));
            p.setXRot(a[1]);
        } else {
            p.setXRot(hacia(p.getXRot(), Mth.clamp(pitch, -35F, 35F) * 0.6F, 8F));
        }
    }

    /**
     * Al golpear o usar algo (justo antes de que el juego lo haga): el jugador mira hacia el punto de mira (o hacia el enemigo
     * fijado) y, si es usar, el servidor lo sabe antes (asi el bloque que se pone o la flecha van hacia alli).
     */
    public static void alGolpearOUsar(boolean usar) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || !activa() || comoMira(p)) return;
        float[] a = Fijar.objetivo() != null ? Fijar.haciaObjetivo(p) : apuntado(p);
        if (a == null) return;
        p.setYRot(a[0]);
        p.setXRot(a[1]);
        if (usar && mc.getConnection() != null)
            mc.getConnection().send(new ServerboundMovePlayerPacket.Rot(p.getYRot(), p.getXRot(), p.onGround()));
    }
}
