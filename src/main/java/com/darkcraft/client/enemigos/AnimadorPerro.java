package com.darkcraft.client.enemigos;

import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.PerroGuerra;
import com.darkcraft.enemigos.SoldadoHueco;
import net.minecraft.util.Mth;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Lo que hace el cuerpo de cada perro de guerra en cada fotograma (parte 13g1): como {@link AnimadorHueco}, pero de cuatro patas
 * (sus animaciones, de {@code tools/enemigos/perro_mov.py}). De lo que se ve de el en el cliente (lo que anda y hacia donde, si
 * esta alerta, lo que hace de una vez y si se esta muriendo) sale su pose: quieto o en guardia; segun lo deprisa que va, al paso,
 * al trote o al galope (la fase de cada una con lo andado: las patas no resbalan; entre una y otra, las dos mezcladas); alerta y
 * despacio, andar en guardia hacia donde va (rodeando: adelante, a los lados o atras); lo que hace de una vez (entra deprisa y, al
 * acabar, vuelve; si empieza otra cosa, lo de antes se queda un momento); la muerte; encima, el cuello y la cabeza hacia donde
 * mira y la cola, que se va al lado contrario al girar y se mece.
 */
public final class AnimadorPerro {
    private static final Map<PerroGuerra, AnimadorPerro> TODOS = new WeakHashMap<>();

    public static AnimadorPerro de(PerroGuerra e) {
        return TODOS.computeIfAbsent(e, AnimadorPerro::new);
    }

    final Animaciones an;
    final int n;
    public final Pose pose;
    private final Pose a, b, antes;
    private final Animaciones.Clip quieto, andar, trotar, correr, guardia, muerte;
    /** Andar en guardia: adelante, a la izquierda, atras y a la derecha. */
    private final Animaciones.Clip[] gAndar = new Animaciones.Clip[4];
    private final int cuello, cabeza;
    private final int[] cola = new int[4];

    private double ultimoT = Double.NaN;
    private float tiempo, faseAndar, faseTrotar, faseCorrer, faseGuardia, vel, wAndar, wTrotar, wCorrer, wGuardiaAndar,
            wGuardia = -1F;
    private float dirX, dirZ = 1F;
    private String accion = "";
    private int accionDesde = Integer.MIN_VALUE;
    private float wAccion, wAntes;
    /** La cola: lo que se va de lado (grados) y su velocidad. */
    private float colaLado, colaVel, yawAntes = Float.NaN;
    /** Hacia donde mira el cuerpo (yaw; lo usa el que lo dibuja). */
    public float yaw = Float.NaN;
    /** Lo que hace ahora (para la prueba). */
    public String resumen = "";

    private AnimadorPerro(PerroGuerra e) {
        an = Animaciones.de(e.cuerpo());
        n = an.huesos.length;
        pose = new Pose(n);
        a = new Pose(n);
        b = new Pose(n);
        antes = new Pose(n);
        cuello = h("cuello");
        cabeza = h("cabeza");
        for (int k = 0; k < 4; k++) cola[k] = h("cola" + (k + 1));
        quieto = an.clip("quieto");
        andar = an.clip("andar");
        trotar = an.clip("trotar");
        correr = an.clip("correr");
        guardia = an.clip("guardia");
        muerte = an.clip("muerte");
        String[] g = {"guardia_andar", "guardia_andar_i", "guardia_andar_a", "guardia_andar_d"};
        for (int k = 0; k < 4; k++) gAndar[k] = an.clip(g[k]);
    }

    private int h(String nombre) {
        for (int i = 0; i < an.huesos.length; i++) if (an.huesos[i].equals(nombre)) return i;
        throw new IllegalStateException("no hay el hueso " + nombre);
    }

    private static float hacia(float v, float objetivo, float dt, float tau) {
        return v + (objetivo - v) * (float) (1 - Math.exp(-dt / tau));
    }

    private static float haciaAng(float v, float objetivo, float dt, float tau) {
        return v + Mth.wrapDegrees(objetivo - v) * (float) (1 - Math.exp(-dt / tau));
    }

    private static float suave(float s) {
        s = Mth.clamp(s, 0F, 1F);
        return s * s * (3 - 2 * s);
    }

    /** Lo que anda ahora (bloques por segundo, suavizado: para la prueba). */
    public float velocidad() {
        return vel;
    }

    public Pose actualizar(PerroGuerra e, float pt) {
        double t = (e.tickCount + pt) / 20.0;
        boolean primera = Double.isNaN(ultimoT);
        float dt = primera ? 0F : (float) Mth.clamp(t - ultimoT, 0.0, 0.25);
        if (!primera && dt <= 0F && t >= ultimoT) return pose;
        ultimoT = t;
        tiempo += dt;
        float ahora = e.level().getGameTime() + pt;
        String acc = e.accion();
        int desde = e.accionDesde();
        Animaciones.Clip clipAcc = !acc.isEmpty() && an.tiene(acc) ? an.clip(acc) : null;
        float ta = (ahora - desde) / 20F;
        boolean haciendo = clipAcc != null && ta >= 0F && ta < clipAcc.largo + 0.25F && e.deathTime <= 0;
        // hacia donde mira el cuerpo: en lo que hace de una vez, lo suyo; alerta, hacia el enemigo; si no, el del juego
        float yawJuego = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot);
        float objetivoYaw = e.deathTime > 0 ? yawJuego : haciendo ? e.accionYaw()
                : e.estado() == SoldadoHueco.ALERTA ? Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) : yawJuego;
        if (Float.isNaN(yaw) || e.deathTime > 0) yaw = objetivoYaw;
        else yaw = haciaAng(yaw, objetivoYaw, dt, haciendo ? 0.04F : 0.08F);
        // lo que anda y hacia donde (en los ejes del cuerpo)
        double dx = e.getX() - e.xo, dz = e.getZ() - e.zo;
        float v = (float) Math.sqrt(dx * dx + dz * dz) * 20F;
        if (e.deathTime > 0) v = 0F;
        vel = hacia(vel, v, dt, 0.1F);
        if (v > 0.05F) {
            double r = Math.toRadians(yaw);
            float fx = (float) -Math.sin(r), fz = (float) Math.cos(r);
            float adelante = (float) (dx * fx + dz * fz), izquierda = (float) (dx * -fz + dz * fx);
            float l = (float) Math.sqrt(adelante * adelante + izquierda * izquierda);
            dirZ = hacia(dirZ, adelante / l, dt, 0.1F);
            dirX = hacia(dirX, izquierda / l, dt, 0.1F);
        }
        faseAndar += v * dt / Math.max(0.1F, andar.zancada);
        faseTrotar += v * dt / Math.max(0.1F, trotar.zancada);
        faseCorrer += v * dt / Math.max(0.1F, correr.zancada);
        faseGuardia += v * dt / Math.max(0.1F, gAndar[0].zancada);
        boolean alerta = e.estado() == SoldadoHueco.ALERTA;
        float g = alerta ? 1F : 0F;
        if (wGuardia < 0F) wGuardia = g;
        wGuardia = hacia(wGuardia, g, dt, 0.25F);
        // al paso, al trote y al galope (alerta y despacio: andar en guardia)
        float cor = suave((vel - 4.0F) / 1.8F);
        float tro = suave((vel - 1.9F) / 0.9F) * (1F - cor);
        float anda = suave((vel - 0.08F) / 0.35F);
        float paso = anda * (1F - tro - cor);
        wCorrer = hacia(wCorrer, cor, dt, 0.12F);
        wTrotar = hacia(wTrotar, tro, dt, 0.12F);
        wAndar = hacia(wAndar, alerta ? 0F : paso, dt, 0.12F);
        wGuardiaAndar = hacia(wGuardiaAndar, alerta ? paso : 0F, dt, 0.12F);

        quieto.muestra(tiempo + e.desfase, pose);
        if (wGuardia > 0.001F) {
            guardia.muestra(tiempo + e.desfase, a);
            pose.mezclar(a, wGuardia, null);
        }
        if (wAndar > 0.001F) {
            andar.muestra(faseAndar * andar.largo, a);
            pose.mezclar(a, wAndar, null);
        }
        if (wTrotar > 0.001F) {
            trotar.muestra(faseTrotar * trotar.largo, a);
            pose.mezclar(a, wTrotar, null);
        }
        if (wCorrer > 0.001F) {
            correr.muestra(faseCorrer * correr.largo, a);
            pose.mezclar(a, wCorrer, null);
        }
        if (wGuardiaAndar > 0.001F) {
            float ang = (float) Math.toDegrees(Math.atan2(dirX, dirZ));
            float cuarto = (ang + 360F) % 360F / 90F;
            int k0 = (int) cuarto % 4, k1 = (k0 + 1) % 4;
            float s = suave(cuarto - (int) cuarto);
            gAndar[k0].muestra(faseGuardia * gAndar[k0].largo, a);
            if (s > 0.001F) {
                gAndar[k1].muestra(faseGuardia * gAndar[k1].largo, b);
                a.mezclar(b, s, null);
            }
            pose.mezclar(a, wGuardiaAndar, null);
        }
        // lo que hace de una vez: lo de antes se va; lo de ahora entra deprisa y, al acabar, vuelve
        if (!acc.equals(accion) || desde != accionDesde) {
            wAntes = wAccion > 0.01F ? 1F : 0F;
            accion = acc;
            accionDesde = desde;
        }
        if (wAntes > 0.001F) {
            pose.mezclar(antes, wAntes, null);
            wAntes = Math.max(0F, wAntes - dt / 0.12F);
        }
        wAccion = 0F;
        if (haciendo) {
            float w = ta < clipAcc.largo ? Math.min(1F, ta / 0.06F) : 1F - (ta - clipAcc.largo) / 0.25F;
            wAccion = Mth.clamp(w, 0F, 1F);
            clipAcc.muestra(Math.min(ta, clipAcc.largo), a);
            pose.mezclar(a, wAccion, null);
        }
        if (wAccion > 0.01F) antes.copiar(pose);
        // la muerte
        if (e.deathTime > 0) {
            float tm = (e.deathTime - 1 + pt) / 20F;
            muerte.muestra(tm, a);
            pose.mezclar(a, Math.min(1F, tm / 0.1F), null);
        } else {
            // el cuello y la cabeza, hacia donde mira
            float yc = Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - yaw);
            yc = Mth.clamp(yc, -65F, 65F) * (1F - wAccion);
            float pitch = Mth.clamp(Mth.lerp(pt, e.xRotO, e.getXRot()), -35F, 40F) * (1F - wAccion);
            pose.girarEje(cuello, 0F, 1F, 0F, -yc * 0.45F * Mth.DEG_TO_RAD);
            pose.girarEje(cuello, 1F, 0F, 0F, pitch * 0.35F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 0F, 1F, 0F, -yc * 0.55F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 1F, 0F, 0F, pitch * 0.45F * Mth.DEG_TO_RAD);
            // la cola: al girar se va al lado contrario (un muelle con lo que gira) y se mece un poco
            float yawVel = dt > 0 && !Float.isNaN(yawAntes) ? Mth.wrapDegrees(yaw - yawAntes) / dt : 0F;
            float objetivo = Mth.clamp(-yawVel * 0.12F, -35F, 35F);
            colaVel += ((objetivo - colaLado) * 60F - colaVel * 9F) * dt;
            colaLado += colaVel * dt;
            for (int k = 0; k < 3; k++)
                pose.girarEje(cola[k], 0F, 1F, 0F, colaLado * (0.45F + 0.25F * k) * Mth.DEG_TO_RAD);
        }
        yawAntes = yaw;
        resumen = String.format(java.util.Locale.ROOT, "vel %.2f paso %.2f trote %.2f galope %.2f guardia %.2f en guardia %.2f (%.0f) cola"
                        + " %.0f%s%s", vel, wAndar, wTrotar, wCorrer, wGuardia, wGuardiaAndar, Math.toDegrees(Math.atan2(dirX, dirZ)),
                colaLado, haciendo ? String.format(java.util.Locale.ROOT, " %s %.2f (%.2f)", acc, ta, wAccion) : "",
                e.deathTime > 0 ? " muerte " + e.deathTime : "");
        return pose;
    }
}
