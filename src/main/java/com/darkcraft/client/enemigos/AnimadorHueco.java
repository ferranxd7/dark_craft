package com.darkcraft.client.enemigos;

import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.SoldadoHueco;
import net.minecraft.util.Mth;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Lo que hace el cuerpo de cada soldado hueco en cada fotograma (parte 13b1): de lo que se ve de el en el cliente (lo que se
 * mueve, si esta alerta, lo ultimo que ha hecho de una vez y si se esta muriendo) sale su pose mezclando sus animaciones
 * ({@code tools/enemigos/hueco_mov.py}): quieto o en guardia, andar o correr (la fase con lo andado: los pies no resbalan; en
 * guardia, de cintura para arriba sigue en guardia), la alerta, la muerte; encima, la cabeza (y el cuello) hacia donde mira.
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
    private final Pose a = new Pose(n);
    private final Animaciones.Clip quieto, andar, correr, guardia, alerta, muerte;
    private final int cadera, cuello, cabeza, musloD, musloI;
    private final int[] faldonD = new int[3], faldonA = new int[3];
    private final boolean[] mArriba;

    private double ultimoT = Double.NaN;
    private float tiempo, faseAndar, faseCorrer, vel, velAntes, wAndar, wCorrer, wGuardia = -1F;
    private float telaD, velTelaD, telaA, velTelaA;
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
        alerta = an.clip("alerta");
        muerte = an.clip("muerte");
    }

    private int h(String nombre) {
        for (int i = 0; i < an.huesos.length; i++) if (an.huesos[i].equals(nombre)) return i;
        throw new IllegalStateException("no hay el hueso " + nombre);
    }

    private static float hacia(float v, float objetivo, float dt, float tau) {
        return v + (objetivo - v) * (float) (1 - Math.exp(-dt / tau));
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
        // lo que anda (bloques por segundo)
        double dx = e.getX() - e.xo, dz = e.getZ() - e.zo;
        float v = (float) Math.sqrt(dx * dx + dz * dz) * 20F;
        if (e.deathTime > 0) v = 0F;
        float velPrev = vel;
        vel = hacia(vel, v, dt, 0.12F);
        float acel = dt > 0 ? (vel - velPrev) / dt : 0F;
        faseAndar += v * dt / Math.max(0.1F, andar.zancada);
        faseCorrer += v * dt / Math.max(0.1F, correr.zancada);
        float g = e.estado() == SoldadoHueco.ALERTA ? 1F : 0F;
        if (wGuardia < 0F) wGuardia = g;
        wGuardia = hacia(wGuardia, g, dt, 0.3F);
        wCorrer = hacia(wCorrer, suave((vel - 2.0F) / 1.3F), dt, 0.15F);
        wAndar = hacia(wAndar, suave((vel - 0.1F) / 0.45F) * (1F - wCorrer), dt, 0.12F);

        // quieto (o en guardia)
        quieto.muestra(tiempo + e.desfase, pose);
        if (wGuardia > 0.001F) {
            guardia.muestra(tiempo + e.desfase, a);
            pose.mezclar(a, wGuardia, null);
        }
        // andar y correr (en guardia, de cintura para arriba sigue en guardia)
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
        // lo que hace de una vez: la alerta (acaba en la guardia)
        String accion = e.accion();
        if ("alerta".equals(accion)) {
            float ta = (e.level().getGameTime() - e.accionDesde() + pt) / 20F;
            if (ta >= 0F && ta < alerta.largo + 0.3F) {
                alerta.muestra(ta, a);
                pose.mezclar(a, ta < alerta.largo ? 1F : 1F - (ta - alerta.largo) / 0.3F, null);
            }
        }
        // la muerte
        if (e.deathTime > 0) {
            float tm = (e.deathTime - 1 + pt) / 20F;
            muerte.muestra(tm, a);
            pose.mezclar(a, Math.min(1F, tm / 0.12F), null);
        } else {
            // la cabeza y el cuello, hacia donde mira
            float yaw = Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot));
            yaw = Mth.clamp(yaw, -70F, 70F);
            float pitch = Mth.clamp(Mth.lerp(pt, e.xRotO, e.getXRot()), -40F, 50F);
            pose.girarEje(cuello, 0F, 1F, 0F, -yaw * 0.4F * Mth.DEG_TO_RAD);
            pose.girarEje(cuello, 1F, 0F, 0F, pitch * 0.3F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 0F, 1F, 0F, -yaw * 0.6F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 1F, 0F, 0F, pitch * 0.5F * Mth.DEG_TO_RAD);
        }
        telas(e, dt, acel, t);
        resumen = String.format(java.util.Locale.ROOT, "vel %.2f andar %.2f correr %.2f guardia %.2f faldones %.1f/%.1f%s", vel, wAndar,
                wCorrer, wGuardia, telaD, telaA, e.deathTime > 0 ? " muerte " + e.deathTime : "");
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
