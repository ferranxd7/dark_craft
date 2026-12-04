package com.darkcraft.client.cuerpo;

import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.Pose;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.UseAnim;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Lo que hace el cuerpo de cada jugador en cada fotograma (parte 13a2): de lo que se ve de el en el cliente (lo que se mueve,
 * si esta en el suelo, agachado, corriendo, montado, lo que lleva en las manos, si golpea o usa algo y hacia donde mira) sale su
 * pose mezclando las animaciones ({@link Animaciones}): quieto o andando (trotar en ocho direcciones contadas desde hacia donde
 * mira el cuerpo, correr, agachado; la fase con lo andado, asi los pies no resbalan), saltando, en el aire, cayendo y al
 * aterrizar; encima, lo de los brazos (sostener algo, el golpe, el arco, el escudo, comer), la cabeza hacia donde mira y el
 * cuerpo que se ladea en las curvas. El tiempo es el del jugador (sus ticks y la fraccion del fotograma): si se dibuja dos veces
 * en un fotograma (la sombra de los shaders) no corre dos veces.
 */
public final class Animador {
    private static final Map<LivingEntity, Animador> TODOS = new WeakHashMap<>();

    public static Animador de(LivingEntity e) {
        return TODOS.computeIfAbsent(e, k -> new Animador());
    }

    static final String[] DIRS = {"", "_di", "_i", "_ai", "_a", "_ad", "_d", "_dd"};

    final Animaciones an = Animaciones.de("jugador");
    final int n = an.huesos.length;
    final int raiz, cadera, cintura, pecho, cabeza, brazoD, antebrazoD, manoD, brazoI, antebrazoI, manoI;
    final boolean[] mArriba, mBrazoD, mBrazoI, mBrazos, mCabezaBrazoD, mEscudo, mSinBrazoD;
    public final Pose pose = new Pose(n);
    private final Pose a = new Pose(n), b = new Pose(n), c = new Pose(n), mov = new Pose(n);
    private final Animaciones.Clip quieto, agachado, correr, saltar, aire, caer, aterrizar, sentado, sostenerD, sostenerI, golpe,
            arco, escudo, comer;
    private final Animaciones.Clip[] trotar = new Animaciones.Clip[8], agachadoAndar = new Animaciones.Clip[8];

    private double ultimoT = Double.NaN;
    private float tiempo, fase, vel, dir, wMov, wCorrer, wAgachado, wAire, tAire, wCaer, tSalto = 9F, tAterrizar = 9F,
            wAterrizar, ladeo, yawAntes = Float.NaN;
    private float wSostD, wSostI, wArco, wEscudo, wComer, wArma, wBloq, wLlevaEscudo, wBloqEscudo;
    private boolean enSueloAntes = true, saltando;
    private float yawPropio = Float.NaN;

    /** Hacia donde mira el cuerpo ahora (el yaw del juego). */
    public float yawCuerpo() {
        return yawPropio;
    }

    private Animador() {
        raiz = h("raiz");
        cadera = h("cadera");
        cintura = h("cintura");
        pecho = h("pecho");
        cabeza = h("cabeza");
        brazoD = h("brazo_d");
        antebrazoD = h("antebrazo_d");
        manoD = h("mano_d");
        brazoI = h("brazo_i");
        antebrazoI = h("antebrazo_i");
        manoI = h("mano_i");
        mBrazoD = mascara(brazoD, antebrazoD, manoD);
        mBrazoI = mascara(brazoI, antebrazoI, manoI);
        mBrazos = mascara(brazoD, antebrazoD, manoD, brazoI, antebrazoI, manoI);
        mArriba = mascara(cintura, pecho, cabeza, brazoD, antebrazoD, manoD, brazoI, antebrazoI, manoI);
        mCabezaBrazoD = mascara(cabeza, brazoD, antebrazoD, manoD);
        // el escudo (parte 13a5c): el brazo izquierdo (y, en guardia, algo el cuerpo); y lo del combate con el escudo, todo menos
        // el brazo derecho (que sigue con su arma)
        mEscudo = mascara(cintura, pecho, brazoI, antebrazoI, manoI);
        mSinBrazoD = new boolean[n];
        for (int i = 0; i < n; i++) mSinBrazoD[i] = i != brazoD && i != antebrazoD && i != manoD;
        quieto = an.clip("quieto");
        agachado = an.clip("agachado");
        correr = an.clip("correr");
        saltar = an.clip("saltar");
        aire = an.clip("aire");
        caer = an.clip("caer");
        aterrizar = an.clip("aterrizar");
        sentado = an.clip("sentado");
        sostenerD = an.clip("sostener_d");
        sostenerI = an.clip("sostener_i");
        golpe = an.clip("golpe");
        arco = an.clip("arco");
        escudo = an.clip("escudo");
        comer = an.clip("comer");
        for (int i = 0; i < 8; i++) {
            trotar[i] = an.clip("trotar" + DIRS[i]);
            agachadoAndar[i] = an.clip("agachado_andar" + DIRS[i]);
        }
    }

    private int h(String nombre) {
        for (int i = 0; i < an.huesos.length; i++) if (an.huesos[i].equals(nombre)) return i;
        throw new IllegalStateException("no hay el hueso " + nombre);
    }

    private boolean[] mascara(int... hs) {
        boolean[] m = new boolean[n];
        for (int i : hs) m[i] = true;
        return m;
    }

    private static float hacia(float v, float objetivo, float dt, float tau) {
        return v + (objetivo - v) * (float) (1 - Math.exp(-dt / tau));
    }

    private static float suave(float s) {
        s = Mth.clamp(s, 0F, 1F);
        return s * s * (3 - 2 * s);
    }

    /** La pose de ahora (en {@link #pose}). */
    public Pose actualizar(LivingEntity e, float pt) {
        double t = (e.tickCount + pt) / 20.0;
        float dt = Double.isNaN(ultimoT) ? 0F : (float) Mth.clamp(t - ultimoT, 0, 0.1);
        ultimoT = t;
        tiempo += dt;
        // hacia donde mira el cuerpo: el del juego se vuelve hacia donde se anda (y entonces, andando de lado fijado a un enemigo,
        // el cuerpo no le miraba: build 150); aqui, andando, hacia donde mira la cabeza (deprisa), y quieto se queda hasta que la
        // cabeza se va mas de 50 grados (como el del juego)
        float yawCabezaMundo = Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot);
        double mx = e.getX() - e.xo, mz = e.getZ() - e.zo;
        boolean seMueve = mx * mx + mz * mz > 0.0004 || e.isPassenger();
        if (Float.isNaN(yawPropio)) yawPropio = yawCabezaMundo;
        float dif = Mth.wrapDegrees(yawCabezaMundo - yawPropio);
        com.darkcraft.combate.Combate.Estado ce = e instanceof net.minecraft.world.entity.player.Player pl
                ? com.darkcraft.combate.Combate.de(pl) : null;
        Animaciones.Clip cc = ce != null ? com.darkcraft.combate.Combate.clipActual((net.minecraft.world.entity.player.Player) e, ce) : null;
        if (cc != null) yawPropio += Mth.wrapDegrees(ce.yaw - yawPropio) * (float) (1 - Math.exp(-dt / 0.03));
        else if (e.isPassenger()) yawPropio = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot);   // (montado, el de la montura)
        else if (seMueve || e.isUsingItem() || e.getAttackAnim(pt) > 0F) yawPropio += dif * (float) (1 - Math.exp(-dt / 0.07));
        else if (Math.abs(dif) > 50F) yawPropio += (dif - Math.copySign(50F, dif));
        yawPropio = Mth.wrapDegrees(yawPropio);
        float yawCuerpo = yawPropio;

        // lo que se mueve (bloques por segundo, de un tick al siguiente) y hacia donde, contado desde el cuerpo
        double dx = e.getX() - e.xo, dz = e.getZ() - e.zo, dy = e.getY() - e.yo;
        float v = (float) Math.sqrt(dx * dx + dz * dz) * 20F;
        boolean trepa = e.onClimbable() && !e.onGround();
        if (trepa) v = (float) Math.abs(dy) * 20F;
        vel = hacia(vel, v, dt, 0.08F);
        if (v > 0.3F && !trepa) {
            // (el yaw del juego crece hacia la derecha; en las animaciones, +90 es a la izquierda)
            float d = -Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-dx, dz)) - yawCuerpo);
            dir = dir + Mth.wrapDegrees(d - dir) * (float) (1 - Math.exp(-dt / 0.1));
        } else if (trepa) {
            dir = hacia(dir, 0F, dt, 0.1F);
        }
        boolean agach = e.isCrouching();
        boolean corre = e.isSprinting() && !agach;
        wAgachado = hacia(wAgachado, agach ? 1F : 0F, dt, 0.09F);
        wCorrer = hacia(wCorrer, corre ? 1F : 0F, dt, 0.15F);
        wMov = hacia(wMov, suave((vel - 0.25F) / 1.0F), dt, 0.06F);

        // la fase de andar: con lo andado (los pies quietos en el suelo)
        float zancada = Mth.lerp(wCorrer, trotar[0].zancada, correr.zancada);
        zancada = Mth.lerp(wAgachado, zancada, agachadoAndar[0].zancada);
        fase = (fase + v * dt / Math.max(0.2F, zancada)) % 1F;

        // en el aire: saltando, en el aire o cayendo
        boolean enSuelo = e.onGround() || e.isInWater() || e.isPassenger() || trepa;
        float vy = (float) dy * 20F;
        if (!enSuelo) {
            if (enSueloAntes && vy > 1.5F) {
                saltando = true;
                tSalto = 0F;
            }
            tAire += dt;
        } else {
            if (!enSueloAntes && tAire > 0.32F) {
                tAterrizar = 0F;
                wAterrizar = Mth.clamp((tAire - 0.2F) * 1.6F, 0.35F, 1F);
            }
            tAire = 0F;
            saltando = false;
        }
        enSueloAntes = enSuelo;
        tSalto += dt;
        tAterrizar += dt;
        boolean volando = e instanceof Player p && p.getAbilities().flying;
        wAire = hacia(wAire, !enSuelo && (tAire > 0.12F || saltando || volando) ? 1F : 0F, dt, 0.05F);
        wCaer = hacia(wCaer, !enSuelo && vy < -9F && tAire > 0.45F ? 1F : 0F, dt, 0.25F);

        // ---- el cuerpo de abajo: quieto o andando
        if (e.isPassenger()) {
            sentado.muestra(tiempo, pose);
        } else {
            (wAgachado > 0.5F ? agachado : quieto).muestra(tiempo, pose);
            if (wAgachado > 0.02F && wAgachado < 0.98F) {
                (wAgachado > 0.5F ? quieto : agachado).muestra(tiempo, a);
                pose.mezclar(a, wAgachado > 0.5F ? 1 - wAgachado : wAgachado, null);
            }
            if (wMov > 0.01F) {
                andar(agach ? agachadoAndar : trotar, mov);
                if (wCorrer > 0.01F && !agach) {
                    float adelante = Mth.clamp((float) Math.cos(Math.toRadians(dir)) * 1.4F, 0F, 1F);
                    correr.muestra(fase * correr.largo, a);
                    mov.mezclar(a, wCorrer * adelante, null);
                }
                pose.mezclar(mov, wMov, null);
            }
            // en el aire
            if (wAire > 0.01F) {
                if (saltando && tSalto < saltar.largo) {
                    saltar.muestra(tSalto, a);
                } else {
                    aire.muestra(tiempo, a);
                    if (wCaer > 0.01F) {
                        caer.muestra(tiempo, b);
                        a.mezclar(b, wCaer, null);
                    }
                }
                pose.mezclar(a, wAire, null);
            }
            // al aterrizar
            if (tAterrizar < aterrizar.largo) {
                aterrizar.muestra(tAterrizar, a);
                float w = wAterrizar * (1 - suave((tAterrizar - aterrizar.largo * 0.55F) / (aterrizar.largo * 0.45F))) * (1 - 0.6F * wMov);
                pose.mezclar(a, w, null);
            }
        }

        // ---- el arma de Dark Craft en la mano: en guardia (quieto) y llevandola (andando); y el golpe, que manda en todo
        com.darkcraft.combate.Arma arma = e.getMainHandItem().getItem() instanceof com.darkcraft.combate.Arma ar ? ar : null;
        wArma = hacia(wArma, arma != null ? 1F : 0F, dt, 0.15F);
        if (arma != null && wArma > 0.01F && !e.isPassenger()) {
            String g = arma.tipo + "_guardia", l = arma.tipo + "_llevar";
            if (an.tiene(g)) {
                an.clip(g).muestra(tiempo, a);
                pose.mezclar(a, wArma * (1 - wMov) * (1 - wAire), null);
            }
            if (an.tiene(l)) {
                // (las de dos manos, en los dos brazos y del todo: si no, el vaiven de andar sacaba las manos del puno)
                an.clip(l).muestra(0F, a);
                pose.mezclar(a, wArma * Math.max(wMov, wAire) * (arma.dosManos ? 1F : 0.85F), arma.dosManos ? mBrazos : mBrazoD);
            }
        }
        // el escudo en el brazo izquierdo (parte 13a5c): llevandolo y, en guardia, delante del pecho
        boolean conEscudo = e.getOffhandItem().getItem() instanceof com.darkcraft.combate.Escudo && !(arma != null && arma.dosManos)
                && !e.isPassenger();
        boolean bloqueaEscudo = conEscudo && e.isUsingItem() && e.getUseItem().getItem() instanceof com.darkcraft.combate.Escudo;
        wLlevaEscudo = hacia(wLlevaEscudo, conEscudo ? 1F : 0F, dt, 0.12F);
        wBloqEscudo = hacia(wBloqEscudo, bloqueaEscudo ? 1F : 0F, dt, 0.06F);
        if (wLlevaEscudo > 0.01F && an.tiene("escudo_llevar")) {
            an.clip("escudo_llevar").muestra(0F, a);
            pose.mezclar(a, wLlevaEscudo, mBrazoI);
        }
        if (wBloqEscudo > 0.01F && an.tiene("escudo_bloquear")) {
            an.clip("escudo_bloquear").muestra(tiempo, a);
            pose.mezclar(a, wBloqEscudo, mEscudo);
        }
        // en guardia (parte 13a4): el cuerpo de arriba con el arma cruzada delante, encima de quieto o andando
        boolean bloquea = arma != null && e.isUsingItem() && e.getUseItem().getItem() instanceof com.darkcraft.combate.Arma;
        wBloq = hacia(wBloq, bloquea ? 1F : 0F, dt, 0.06F);
        if (arma != null && wBloq > 0.01F && an.tiene(arma.tipo + "_bloquear")) {
            an.clip(arma.tipo + "_bloquear").muestra(tiempo, a);
            pose.mezclar(a, wBloq, mArriba);
        }
        // lo del combate (golpes, rodar, tambalearse), que manda en todo
        float wClip = 0F;
        if (cc != null) {
            float tc = com.darkcraft.combate.Combate.tiempo((net.minecraft.world.entity.player.Player) e, ce, pt);
            cc.muestra(tc, a);
            float w = suave(tc / 0.07F) * (cc.bucle ? 1F : 1F - suave((tc - (cc.largo - 0.14F)) / 0.14F));
            pose.mezclar(a, w, cc.nombre.startsWith("escudo_") ? mSinBrazoD : null);
            // (golpeando con el escudo en el otro brazo, el escudo sigue delante; rodando o tambaleandose, no)
            if (wLlevaEscudo > 0.01F && cc.corta != null && an.tiene("escudo_llevar")) {
                an.clip("escudo_llevar").muestra(0F, a);
                pose.mezclar(a, wLlevaEscudo * w * 0.9F, mBrazoI);
            }
            // (rodando o tambaleandose, la cabeza no mira hacia donde mira el jugador)
            if (cc.corta == null && !cc.nombre.endsWith("_pesado_carga") && !cc.nombre.endsWith("_bloquear_golpe")) wClip = w;
        }

        // ---- los brazos
        ItemStack principal = e.getMainHandItem(), otra = e.getOffhandItem();
        boolean derechaPrincipal = !(e instanceof Player p) || p.getMainArm() == HumanoidArm.RIGHT;
        ItemStack enD = derechaPrincipal ? principal : otra, enI = derechaPrincipal ? otra : principal;
        wSostD = hacia(wSostD, enD.isEmpty() || (arma != null && derechaPrincipal) ? 0F : 1F, dt, 0.12F);
        wSostI = hacia(wSostI, enI.isEmpty() || (arma != null && arma.dosManos) || enI.getItem() instanceof com.darkcraft.combate.Escudo
                ? 0F : 1F, dt, 0.12F);
        float conMov = 1F - 0.55F * wMov * (1 - wAgachado);
        if (wSostD > 0.01F) {
            sostenerD.muestra(0F, a);
            pose.mezclarHueso(antebrazoD, a, wSostD);
            pose.mezclarHueso(brazoD, a, wSostD * conMov);
        }
        if (wSostI > 0.01F) {
            sostenerI.muestra(0F, a);
            pose.mezclarHueso(antebrazoI, a, wSostI);
            pose.mezclarHueso(brazoI, a, wSostI * conMov);
        }
        // usar algo (el arco, la ballesta cargada, el escudo, comer o beber)
        UseAnim uso = e.isUsingItem() ? e.getUseItem().getUseAnimation() : UseAnim.NONE;
        boolean ballesta = principal.getItem() instanceof CrossbowItem && CrossbowItem.isCharged(principal);
        wArco = hacia(wArco, uso == UseAnim.BOW || uso == UseAnim.SPEAR || uso == UseAnim.CROSSBOW || ballesta ? 1F : 0F, dt, 0.1F);
        wEscudo = hacia(wEscudo, uso == UseAnim.BLOCK ? 1F : 0F, dt, 0.08F);
        wComer = hacia(wComer, uso == UseAnim.EAT || uso == UseAnim.DRINK || uso == UseAnim.SPYGLASS || uso == UseAnim.TOOT_HORN
                ? 1F : 0F, dt, 0.12F);
        if (wArco > 0.01F) {
            arco.muestra(0F, a);
            pose.mezclar(a, wArco, mArriba);
        }
        if (wEscudo > 0.01F) {
            escudo.muestra(0F, a);
            pose.mezclar(a, wEscudo, mBrazoI);
            pose.mezclarHueso(pecho, a, wEscudo * 0.6F);
        }
        if (wComer > 0.01F) {
            comer.muestra(tiempo, a);
            pose.mezclar(a, wComer, mCabezaBrazoD);
        }
        // el golpe de siempre (lo que dura el del juego)
        float g = arma != null || cc != null ? 0F : e.getAttackAnim(pt);
        if (g > 0F) {
            golpe.muestra(g * golpe.largo, a);
            float w = suave(g / 0.12F) * (1 - suave((g - 0.75F) / 0.25F));
            pose.mezclar(a, w, mArriba);
        }

        // ---- la cabeza hacia donde mira (como el juego: de lado hasta 75 grados) y el cuerpo ladeado en las curvas
        float yawCabeza = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - yawCuerpo), -75F, 75F) * (1 - wClip);
        float pitch = Mth.clamp(e.getViewXRot(pt), -80F, 80F) * (1 - wClip);
        if (!e.isPassenger()) {
            pose.girarEje(cabeza, 1F, 0F, 0F, (float) Math.toRadians(pitch * (1 - 0.35F * wAgachado)));
            pose.girarEje(cabeza, 0F, 1F, 0F, (float) Math.toRadians(-yawCabeza));
        } else {
            pose.girarEje(cabeza, 1F, 0F, 0F, (float) Math.toRadians(pitch));
            pose.girarEje(cabeza, 0F, 1F, 0F, (float) Math.toRadians(-yawCabeza));
        }
        if (Float.isNaN(yawAntes)) yawAntes = yawCuerpo;
        float giro = dt > 0 ? Mth.wrapDegrees(yawCuerpo - yawAntes) / dt : 0F;
        yawAntes = yawCuerpo;
        float quiere = Mth.clamp(giro * vel * 0.0035F, -13F, 13F) * wMov * (1 - wAire);
        ladeo = hacia(ladeo, quiere, dt, 0.12F);
        if (Math.abs(ladeo) > 0.05F) pose.girarEje(cadera, 0F, 0F, 1F, (float) Math.toRadians(ladeo));
        return pose;
    }

    /** Andar hacia {@link #dir}: las dos animaciones de las direcciones de al lado, mezcladas. */
    private void andar(Animaciones.Clip[] clips, Pose out) {
        float d = (dir % 360F + 360F) % 360F;
        int i = (int) (d / 45F) % 8;
        float f = (d - i * 45F) / 45F;
        Animaciones.Clip ca = clips[i], cb = clips[(i + 1) % 8];
        ca.muestra(fase * ca.largo, out);
        if (f > 0.001F) {
            cb.muestra(fase * cb.largo, c);
            out.mezclar(c, f, null);
        }
    }

    /** La mano que golpea con el golpe de siempre (para quien lo quiera). */
    public static boolean golpeaDerecha(LivingEntity e) {
        return e.swingingArm != InteractionHand.OFF_HAND;
    }

    /** Lo que se ve del estado (para la prueba). */
    public String estado() {
        return String.format(java.util.Locale.ROOT, "vel %.2f dir %.0f fase %.2f mov %.2f correr %.2f agachado %.2f aire %.2f caer %.2f",
                vel, dir, fase, wMov, wCorrer, wAgachado, wAire, wCaer);
    }
}
