package com.darkcraft.client.enemigos;

import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.SoldadoHueco;
import net.minecraft.util.Mth;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Lo que hace el cuerpo de cada soldado hueco en cada fotograma (partes 13b1 y 13b2): de lo que se ve de el en el cliente (lo que
 * se mueve y hacia donde, si esta alerta o cubierto con el escudo, lo que hace de una vez y si se esta muriendo) sale su pose
 * mezclando sus animaciones ({@code tools/enemigos/hueco_mov.py} y {@code hueco_pelea.py}): quieto o en guardia; andar o correr
 * (la fase con lo andado: los pies no resbalan); alerta, andar en guardia hacia donde va (adelante, a los lados o atras: se mezclan
 * las dos de al lado) y cubierto con el escudo; lo que hace de una vez (la alerta, los golpes y lo que le pasa: entra deprisa y,
 * al acabar, vuelve; si empieza otra cosa, lo de antes se queda un momento y se va); la muerte; encima, la cabeza (y el cuello)
 * hacia donde mira. Y hacia donde mira el cuerpo ({@link #yaw}): en un golpe, el del golpe; alerta, hacia el enemigo.
 *
 * <p>Y los faldones de la sobreveste, que se mueven como una tela: cada uno es un pendulo con muelle (cuelga a plomo aunque el
 * cuerpo se incline, se va hacia atras al andar y al arrancar, se mece con el aire) que no deja que los muslos lo atraviesen (el
 * de delante va por delante del muslo que avanza; el de atras, por detras del que va atras); cuando se muere, se queda pegado al
 * cuerpo. El tiempo es el del soldado (sus ticks y la fraccion del fotograma): si se dibuja dos veces en un fotograma (la sombra
 * de los shaders) no corre dos veces.
 */
public final class AnimadorHueco {
    private static final Map<SoldadoHueco, AnimadorHueco> TODOS = new WeakHashMap<>();

    public static AnimadorHueco de(SoldadoHueco e) {
        return TODOS.computeIfAbsent(e, k -> new AnimadorHueco());
    }

    final Animaciones an = Animaciones.de("soldado_hueco");
    final int n = an.huesos.length;
    public final Pose pose = new Pose(n);
    private final Pose a = new Pose(n), b = new Pose(n), antes = new Pose(n);
    private final Animaciones.Clip quieto, andar, correr, guardia, muerte, bloquear;
    /** Andar en guardia: adelante, a la izquierda, atras y a la derecha. */
    private final Animaciones.Clip[] gAndar = new Animaciones.Clip[4];
    private final int cadera, cuello, cabeza, musloD, musloI;
    private final int[] faldonD = new int[3], faldonA = new int[3];
    private final boolean[] mArriba;

    private double ultimoT = Double.NaN;
    private float tiempo, faseAndar, faseCorrer, faseGuardia, vel, wAndar, wCorrer, wGuardiaAndar, wGuardia = -1F, wCubierto;
    /** La direccion de lo que anda (en los ejes del cuerpo: 0 adelante, 90 a la izquierda), suavizada. */
    private float dirX, dirZ = 1F;
    private float telaD, velTelaD, telaA, velTelaA;
    /** Lo que hace de una vez: lo de ahora (nombre y desde cuando) y lo de antes, que se va (su pose, quieta, y su peso). */
    private String accion = "";
    private int accionDesde = Integer.MIN_VALUE;
    private float wAccion, wAntes;
    /** Hacia donde mira el cuerpo (yaw; lo usa el que lo dibuja). */
    public float yaw = Float.NaN;
    /** Lo que hace ahora (para la prueba): las animaciones y sus pesos, y los faldones. */
    public String resumen = "";

    private AnimadorHueco() {
        cadera = h("cadera");
        cuello = h("cuello");
        cabeza = h("cabeza");
        musloD = h("muslo_d");
        musloI = h("muslo_i");
        for (int k = 0; k < 3; k++) {
            faldonD[k] = h("faldon_d" + (k + 1));
            faldonA[k] = h("faldon_a" + (k + 1));
        }
        mArriba = new boolean[n];
        for (String s : new String[]{"cintura", "pecho", "cuello", "cabeza", "brazo_d", "antebrazo_d", "mano_d", "brazo_i",
                "antebrazo_i", "mano_i"}) mArriba[h(s)] = true;
        quieto = an.clip("quieto");
        andar = an.clip("andar");
        correr = an.clip("correr");
        guardia = an.clip("guardia");
        muerte = an.clip("muerte");
        bloquear = an.clip("bloquear");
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

    public Pose actualizar(SoldadoHueco e, float pt) {
        double t = (e.tickCount + pt) / 20.0;
        boolean primera = Double.isNaN(ultimoT);
        float dt = primera ? 0F : (float) Mth.clamp(t - ultimoT, 0.0, 0.25);
        if (!primera && dt <= 0F && t >= ultimoT) return pose;
        ultimoT = t;
        tiempo += dt;
        float ahora = e.level().getGameTime() + pt;
        // lo que hace de una vez
        String acc = e.accion();
        int desde = e.accionDesde();
        Animaciones.Clip clipAcc = !acc.isEmpty() && an.tiene(acc) ? an.clip(acc) : null;
        float ta = (ahora - desde) / 20F;
        // (muerto recibiendo un critico: sigue con su animacion hasta quedar tendido y se queda asi; parte 13b3)
        boolean critMuerto = e.deathTime > 0 && clipAcc != null && e.tCriticoAlMorir() >= 0F;
        if (critMuerto) ta = Math.min(ta, (clipAcc.tendido != null ? clipAcc.tendido[0] : clipAcc.largo) + 0.4F);
        boolean haciendo = clipAcc != null && ta >= 0F && ta < clipAcc.largo + 0.25F && (e.deathTime <= 0 || critMuerto);
        // hacia donde mira el cuerpo: en lo que hace de una vez, lo suyo; alerta, hacia el enemigo (la cabeza); si no, el del juego
        float yawJuego = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot);
        float objetivoYaw = e.deathTime > 0 && !critMuerto ? yawJuego : haciendo ? e.accionYaw()
                : e.estado() == SoldadoHueco.ALERTA ? Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) : yawJuego;
        if (Float.isNaN(yaw) || e.deathTime > 0) yaw = objetivoYaw;
        else yaw = haciaAng(yaw, objetivoYaw, dt, haciendo ? 0.05F : 0.09F);
        // lo que anda (bloques por segundo) y hacia donde, en los ejes del cuerpo
        double dx = e.getX() - e.xo, dz = e.getZ() - e.zo;
        float v = (float) Math.sqrt(dx * dx + dz * dz) * 20F;
        if (e.deathTime > 0) v = 0F;
        float velPrev = vel;
        vel = hacia(vel, v, dt, 0.12F);
        float acel = dt > 0 ? (vel - velPrev) / dt : 0F;
        if (v > 0.05F) {
            double r = Math.toRadians(yaw);
            float fx = (float) -Math.sin(r), fz = (float) Math.cos(r);
            float adelante = (float) (dx * fx + dz * fz), izquierda = (float) (dx * -fz + dz * fx);
            float l = (float) Math.sqrt(adelante * adelante + izquierda * izquierda);
            dirZ = hacia(dirZ, adelante / l, dt, 0.1F);
            dirX = hacia(dirX, izquierda / l, dt, 0.1F);
        }
        faseAndar += v * dt / Math.max(0.1F, andar.zancada);
        faseCorrer += v * dt / Math.max(0.1F, correr.zancada);
        faseGuardia += v * dt / Math.max(0.1F, gAndar[0].zancada);
        boolean alerta = e.estado() == SoldadoHueco.ALERTA;
        float g = alerta ? 1F : 0F;
        if (wGuardia < 0F) wGuardia = g;
        wGuardia = hacia(wGuardia, g, dt, 0.3F);
        wCorrer = hacia(wCorrer, suave((vel - 2.0F) / 1.3F), dt, 0.15F);
        float anda = suave((vel - 0.08F) / 0.35F) * (1F - wCorrer);
        wAndar = hacia(wAndar, alerta ? 0F : anda, dt, 0.12F);
        wGuardiaAndar = hacia(wGuardiaAndar, alerta ? anda : 0F, dt, 0.12F);
        wCubierto = hacia(wCubierto, e.cubierto() && e.deathTime <= 0 ? 1F : 0F, dt, 0.08F);

        // quieto (o en guardia)
        quieto.muestra(tiempo + e.desfase, pose);
        if (wGuardia > 0.001F) {
            guardia.muestra(tiempo + e.desfase, a);
            pose.mezclar(a, wGuardia, null);
        }
        // la ronda y correr (en guardia, de cintura para arriba sigue en guardia)
        if (wAndar > 0.001F) {
            andar.muestra(faseAndar * andar.largo, a);
            pose.mezclar(a, wAndar, null);
        }
        if (wCorrer > 0.001F) {
            correr.muestra(faseCorrer * correr.largo, a);
            pose.mezclar(a, wCorrer, null);
        }
        if (wGuardia > 0.001F && wAndar + wCorrer > 0.001F) {
            guardia.muestra(tiempo + e.desfase, a);
            pose.mezclar(a, wGuardia * Math.min(1F, wAndar + wCorrer), mArriba);
        }
        // andar en guardia: las dos de al lado de hacia donde va (adelante, izquierda, atras, derecha)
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
        // cubierto con el escudo (andando, de cintura para arriba)
        if (wCubierto > 0.001F) {
            bloquear.muestra(tiempo + e.desfase, a);
            float mov = Math.max(wAndar, Math.max(wGuardiaAndar, wCorrer));
            pose.mezclar(a, wCubierto * (1F - mov), null);
            if (mov > 0.001F) pose.mezclar(a, wCubierto * mov, mArriba);
        }
        // lo que hace de una vez: lo de antes se va; lo de ahora entra deprisa y, al acabar, vuelve
        if (!acc.equals(accion) || desde != accionDesde) {
            // (lo de antes: la pose entera del fotograma de antes, que se guardo al acabar)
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
            float w = ta < clipAcc.largo ? Math.min(1F, ta / 0.08F) : 1F - (ta - clipAcc.largo) / 0.25F;
            wAccion = Mth.clamp(w, 0F, 1F);
            clipAcc.muestra(Math.min(ta, clipAcc.largo), a);
            pose.mezclar(a, wAccion, null);
        }
        // (la pose que se queda si empieza otra cosa: la de ahora entera)
        if (wAccion > 0.01F) antes.copiar(pose);
        // la muerte (la de un critico ya va en lo que hace)
        if (e.deathTime > 0 && !critMuerto) {
            float tm = (e.deathTime - 1 + pt) / 20F;
            muerte.muestra(tm, a);
            pose.mezclar(a, Math.min(1F, tm / 0.12F), null);
        } else if (e.deathTime <= 0) {
            // la cabeza y el cuello, hacia donde mira (lo que haya de la cabeza al cuerpo)
            float yc = Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - yaw);
            yc = Mth.clamp(yc, -70F, 70F) * (1F - wAccion);
            float pitch = Mth.clamp(Mth.lerp(pt, e.xRotO, e.getXRot()), -40F, 50F);
            pose.girarEje(cuello, 0F, 1F, 0F, -yc * 0.4F * Mth.DEG_TO_RAD);
            pose.girarEje(cuello, 1F, 0F, 0F, pitch * 0.3F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 0F, 1F, 0F, -yc * 0.6F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 1F, 0F, 0F, pitch * 0.5F * Mth.DEG_TO_RAD);
        }
        telas(e, dt, acel, t);
        resumen = String.format(java.util.Locale.ROOT, "vel %.2f andar %.2f correr %.2f guardia %.2f en guardia %.2f (%.0f) cubierto %.2f"
                        + " faldones %.1f/%.1f%s%s", vel, wAndar, wCorrer, wGuardia, wGuardiaAndar,
                Math.toDegrees(Math.atan2(dirX, dirZ)), wCubierto, telaD, telaA,
                haciendo ? String.format(java.util.Locale.ROOT, " %s %.2f (%.2f)", acc, ta, wAccion) : "",
                e.deathTime > 0 ? " muerte " + e.deathTime : "");
        return pose;
    }

    /** La inclinacion hacia delante de un hueso (grados; en los ejes de su padre): lo que su "arriba" se va hacia +z. */
    private float inclinacion(int i) {
        float w = pose.q[i * 4], x = pose.q[i * 4 + 1], y = pose.q[i * 4 + 2], z = pose.q[i * 4 + 3];
        // (0, 1, 0) girado
        float uy = 1 - 2 * (x * x + z * z), uz = 2 * (y * z + w * x);
        return (float) Math.toDegrees(Math.atan2(uz, uy));
    }

    /** Hacia donde va un muslo (grados en los ejes de la cadera; positivo: la rodilla hacia atras). */
    private float muslo(int i) {
        float w = pose.q[i * 4], x = pose.q[i * 4 + 1], y = pose.q[i * 4 + 2], z = pose.q[i * 4 + 3];
        // (0, -1, 0) girado
        float dy = -(1 - 2 * (x * x + z * z)), dz = -(2 * (y * z + w * x));
        return (float) Math.toDegrees(Math.atan2(-dz, -dy));
    }

    private void telas(SoldadoHueco e, float dt, float acel, double t) {
        boolean muerto = e.deathTime > 0;
        float inc = inclinacion(cadera);
        float libre = -inc + 5F * Math.min(vel, 5F) + Mth.clamp(acel * 1.6F, -14F, 14F)
                + 2.2F * (float) Math.sin(t * 2.3 + e.desfase) + 1.2F * (float) Math.sin(t * 5.1);
        if (muerto) libre = 0F;
        float pasos = Math.max(1F, (float) Math.ceil(dt / (1F / 60F)));
        float h = dt / pasos;
        float k = 70F, c = 9F;
        for (int s = 0; s < pasos; s++) {
            velTelaD += ((libre - telaD) * k - velTelaD * c) * h;
            telaD += velTelaD * h;
            velTelaA += ((libre * 0.85F - telaA) * k - velTelaA * c) * h;
            telaA += velTelaA * h;
        }
        // los muslos no atraviesan la tela: el de delante por delante del muslo que avanza, el de atras por detras
        float md = muslo(musloD), mi = muslo(musloI);
        float limD = Math.min(md, mi) * 0.92F + 3F, limA = Math.max(md, mi) * 0.92F - 3F;
        if (!muerto) {
            if (telaD > limD) {
                telaD = limD;
                velTelaD = Math.min(velTelaD, 0F);
            }
            if (telaA < limA) {
                telaA = limA;
                velTelaA = Math.max(velTelaA, 0F);
            }
        } else {
            telaD = Mth.clamp(telaD, -20F, 20F);
            telaA = Mth.clamp(telaA, -20F, 20F);
        }
        poner(faldonD, telaD);
        poner(faldonA, telaA);
    }

    private static final float[] REPARTO = {0.15F, 0.45F, 0.4F};

    private void poner(int[] huesos, float grados) {
        for (int k = 0; k < 3; k++) {
            float ang = grados * REPARTO[k] * Mth.DEG_TO_RAD;
            int i = huesos[k] * 4;
            pose.q[i] = (float) Math.cos(ang / 2);
            pose.q[i + 1] = (float) Math.sin(ang / 2);
            pose.q[i + 2] = 0F;
            pose.q[i + 3] = 0F;
        }
    }
}
