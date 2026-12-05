package com.darkcraft.client.enemigos;

import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Huesos;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.SoldadoHueco;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Vector3f;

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
 *
 * <p>Vale tambien para los que salen del soldado (el caballero acorazado, parte 13c1): sus animaciones ({@link SoldadoHueco#cuerpo}),
 * las de su estilo si las tiene ({@link SoldadoHueco#estilo}: "dos_quieto", "dos_andar"... con el mandoble) y, si su cuerpo los
 * tiene, la capa y el penacho: la capa, una cadena de cuatro trozos que cuelgan a plomo (salvo que el pecho se incline hacia
 * delante: entonces va pegada a la espalda), se van hacia atras con lo que anda (mas los de abajo) y al arrancar, se mecen y no
 * se meten en el cuerpo (el culete, los muslos y las pantorrillas: los trozos se echan atras lo que haga falta y el de encima
 * sigue al de abajo; con los giros, un poco de lado); el penacho, dos trozos de crines que se quedan algo atras y se mecen.
 */
public final class AnimadorHueco {
    private static final Map<SoldadoHueco, AnimadorHueco> TODOS = new WeakHashMap<>();

    public static AnimadorHueco de(SoldadoHueco e) {
        return TODOS.computeIfAbsent(e, AnimadorHueco::new);
    }

    final Animaciones an;
    final DatosCuerpo.Variante var;
    final int n;
    public final Pose pose;
    private final Pose a, b, antes;
    private Animaciones.Clip quieto, andar, correr, guardia, muerte, bloquear;
    /** Andar en guardia: adelante, a la izquierda, atras y a la derecha. */
    private final Animaciones.Clip[] gAndar = new Animaciones.Clip[4];
    /** El estilo con el que se eligieron las de llevar el arma (null: todavia no). */
    private String estilo;
    private final int cadera, cuello, cabeza, musloD, musloI, pecho, piernaD, piernaI;
    private final int[] faldonD = new int[3], faldonA = new int[3];
    /** La capa (cuatro trozos, de arriba abajo) y el penacho (dos), si los tiene (-1: no). */
    private final int[] capa = new int[4], penacho = new int[2];
    private final boolean conCapa, conPenacho;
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
    /**
     * Lo del arco (parte 13e2, el arquero): lo que hace de una vez (su animacion, desde cuando y su peso), si segun las animaciones
     * la mano derecha tiene la cuerda, lo que se inclina para apuntar y lo que esta tensado el arco (la propiedad
     * {@code darkcraft:tension} de su objeto: la pone el que lo dibuja).
     */
    public String clipHaciendo = "";
    public float tHaciendo, pesoHaciendo, tension;
    public boolean cuerdaDatos;
    private float wApunta;
    /**
     * El arma suelta de las manos (parte 13e2b: la ballesta al armarla): donde va segun la animacion (agarre x, y, z en pixeles y
     * el giro w, x, y, z, en los ejes del cuerpo) y su peso (0: en la mano). Lo de antes se va como la pose de antes.
     */
    public final float[] arma = new float[7];
    public float armaPeso;
    private float armaPesoAntes;
    /** El dibujo de la ballesta del ballestero (la propiedad {@code darkcraft:armada}; la pone el que lo dibuja; -1: la suya). */
    public float armada = -1F;
    /** Lo que hace ahora (para la prueba): las animaciones y sus pesos, y los faldones. */
    public String resumen = "";
    /**
     * Los pasos y los golpes contra el suelo (parte 13h1, el caballero gigante: lo dicen sus animaciones, {@code pisadas} e
     * {@code impactos}): cuantos lleva (los cuenta quien hace temblar el suelo, {@code PasosGigante}), lo fuerte del ultimo (de 0 a
     * 1: andando, menos; corriendo, mas) y que pie (0 el derecho, 1 el izquierdo).
     */
    public int pasos, golpes, pasoPie;
    public float pasoFuerza, golpeFuerza;
    /**
     * Los pisotones (parte 13h2: lo dicen sus animaciones, {@code pisotones}: cuando, que pie y lo fuerte) y los golpes del arma
     * contra el suelo (su {@code suelo}: el golpe de arriba abajo que se clava): cuantos lleva, el pie y lo fuerte del ultimo.
     */
    public int pisotones, pisotonPie, armazos;
    public float pisotonFuerza;
    private float taAntes = -1F, tmAntes = -1F;
    /**
     * Lo que mide el cuerpo respecto a uno de los normales (1; el caballero gigante, 2): la capa de algo tan grande se mece mas
     * despacio y lo que anda se le nota menos.
     */
    private final float tamano;

    private AnimadorHueco(SoldadoHueco e) {
        an = Animaciones.de(e.cuerpo());
        var = DatosCuerpo.de(e.cuerpo()).variantes.get("base");
        n = an.huesos.length;
        pose = new Pose(n);
        a = new Pose(n);
        b = new Pose(n);
        antes = new Pose(n);
        cadera = h("cadera");
        cuello = h("cuello");
        cabeza = h("cabeza");
        pecho = h("pecho");
        musloD = h("muslo_d");
        musloI = h("muslo_i");
        piernaD = h("pierna_d");
        piernaI = h("pierna_i");
        for (int k = 0; k < 3; k++) {
            faldonD[k] = h("faldon_d" + (k + 1));
            faldonA[k] = h("faldon_a" + (k + 1));
        }
        for (int k = 0; k < 4; k++) capa[k] = hSi("capa_" + (k + 1));
        for (int k = 0; k < 2; k++) penacho[k] = hSi("penacho_" + (k + 1));
        conCapa = capa[3] >= 0;
        conPenacho = penacho[1] >= 0;
        tamano = DatosCuerpo.de(e.cuerpo()).escala * 16F;
        mArriba = new boolean[n];
        for (String s : new String[]{"cintura", "pecho", "cuello", "cabeza", "brazo_d", "antebrazo_d", "mano_d", "brazo_i",
                "antebrazo_i", "mano_i"}) mArriba[h(s)] = true;
        muerte = an.clip("muerte");
        bloquear = an.clip("bloquear");
        elegir(e.estilo());
        if (conCapa) restoCapa();
    }

    /**
     * Donde esta un punto de un hueso con la pose de ahora (parte 13h1: el pie que pisa, para el polvo): {@code x, y, z} en los
     * pixeles del cuerpo en reposo; {@code out}, en bloques desde los pies del ser (girado hacia donde mira y a su escala).
     */
    public org.joml.Vector3f punto(String hueso, float x, float y, float z, float escala, org.joml.Vector3f out) {
        int i = hSi(hueso);
        if (i < 0) return out.set(0F, 0F, 0F);
        mats = Huesos.calcular(var, pose, mats);
        mats[i].transformPosition(x, y, z, out);
        out.mul(escala);
        double r = Math.toRadians(Float.isNaN(yaw) ? 0F : yaw);
        float c = (float) Math.cos(r), sn = (float) Math.sin(r);
        // (como la PoseStack del dibujo: girada -yaw alrededor de y)
        return out.set(out.x * c - out.z * sn, out.y, out.x * sn + out.z * c);
    }

    /**
     * Donde esta un punto del arma de la mano derecha con la pose de ahora (parte 13h2: la hoja clavada en el suelo, para el
     * polvo): a {@code largo} pixeles del agarre a lo largo del arma; {@code out}, en bloques desde los pies del ser.
     */
    public org.joml.Vector3f puntoArma(float largo, float escala, org.joml.Vector3f out) {
        float[] g = var.agarres().get("d");
        if (g == null) return out.set(0F, 0F, 0F);
        return punto("mano_d", g[0], g[1], g[2] + largo, escala, out);
    }

    /** El pivote de un hueso (pixeles del cuerpo en reposo); null si no lo tiene. */
    public float[] pivote(String hueso) {
        int i = hSi(hueso);
        if (i < 0) return null;
        return new float[]{var.pivotes()[i * 3], var.pivotes()[i * 3 + 1], var.pivotes()[i * 3 + 2]};
    }

    /** Si con lo andado ha pisado un pie de esa marcha (la que manda: su peso, mas de la mitad). */
    private void pisar(Animaciones.Clip c, float antes, float ahora, float peso, float fuerza) {
        if (c == null || c.pisadas == null || peso < 0.5F || ahora <= antes) return;
        for (int k = 0; k < c.pisadas.length; k++) {
            float p = c.pisadas[k];
            if (Math.floor(ahora - p) > Math.floor(antes - p)) {
                pasos++;
                pasoPie = k;
                pasoFuerza = fuerza * Math.min(1F, peso);
            }
        }
    }

    /** Si entre antes y ahora (segundos) ha pisado con todo su peso (de tres en tres: cuando, que pie y lo fuerte). */
    private void pisotear(float[] p, float antes, float ahora) {
        for (int k = 0; k + 2 < p.length; k += 3) {
            if (antes < p[k] && ahora >= p[k]) {
                pisotones++;
                pisotonPie = (int) p[k + 1];
                pisotonFuerza = p[k + 2];
            }
        }
    }

    /** Si entre antes y ahora (segundos) ha dado contra el suelo; el ultimo de la lista, con todo. */
    private void golpear(float[] impactos, float antes, float ahora, float fuerza) {
        for (int k = 0; k < impactos.length; k++) {
            if (antes < impactos[k] && ahora >= impactos[k]) {
                golpes++;
                golpeFuerza = k == impactos.length - 1 ? fuerza : fuerza * 0.6F;
            }
        }
    }

    /** Las animaciones de llevar el arma con ese estilo (las suyas si las tiene; si no, las de siempre). */
    private void elegir(String est) {
        estilo = est;
        quieto = clip(est, "quieto");
        andar = clip(est, "andar");
        correr = clip(est, "correr");
        guardia = clip(est, "guardia");
        String[] g = {"guardia_andar", "guardia_andar_i", "guardia_andar_a", "guardia_andar_d"};
        for (int k = 0; k < 4; k++) gAndar[k] = clip(est, g[k]);
    }

    private Animaciones.Clip clip(String est, String nombre) {
        return an.tiene(est + nombre) ? an.clip(est + nombre) : an.clip(nombre);
    }

    private int h(String nombre) {
        int i = hSi(nombre);
        if (i < 0) throw new IllegalStateException("no hay el hueso " + nombre);
        return i;
    }

    private int hSi(String nombre) {
        for (int i = 0; i < an.huesos.length; i++) if (an.huesos[i].equals(nombre)) return i;
        return -1;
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
        if (!e.estilo().equals(estilo)) elegir(e.estilo());
        float ahora = e.level().getGameTime() + pt;
        // lo que hace de una vez (con su estilo, si lo tiene)
        String acc = e.accion();
        int desde = e.accionDesde();
        String accClip = acc.isEmpty() ? acc : e.clipDe(acc);
        Animaciones.Clip clipAcc = !acc.isEmpty() && an.tiene(accClip) ? an.clip(accClip) : null;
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
        float faseAndarAntes = faseAndar, faseCorrerAntes = faseCorrer, faseGuardiaAntes = faseGuardia;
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
        // los pasos (los de la marcha que manda, si sus animaciones dicen cuando pisa cada pie)
        if (e.deathTime <= 0) {
            pisar(andar, faseAndarAntes, faseAndar, wAndar, 0.6F);
            pisar(correr, faseCorrerAntes, faseCorrer, wCorrer, 1F);
            pisar(gAndar[0], faseGuardiaAntes, faseGuardia, wGuardiaAndar, 0.5F);
        }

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
            taAntes = -1F;
            armaPesoAntes = armaPeso;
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
            // (lo que da contra el suelo: el cuerpo, un pisoton, el arma)
            if (clipAcc.impactos != null) golpear(clipAcc.impactos, taAntes, ta, 0.8F);
            if (clipAcc.pisotones != null) pisotear(clipAcc.pisotones, taAntes, ta);
            if (clipAcc.suelo != null && taAntes < clipAcc.suelo[0] && ta >= clipAcc.suelo[0]) armazos++;
            taAntes = ta;
        }
        // (la pose que se queda si empieza otra cosa: la de ahora entera)
        if (wAccion > 0.01F) antes.copiar(pose);
        // el arma suelta (parte 13e2b): la de lo que hace; si no, la de antes que se va (muerto, se queda donde estaba)
        if (haciendo && clipAcc.armaEn(Math.min(ta, clipAcc.largo), arma)) armaPeso = wAccion;
        else if (e.deathTime <= 0) armaPeso = armaPesoAntes * wAntes;
        // lo del arco (parte 13e2): si la mano tiene la cuerda (lo que hace de una vez o, si no, en guardia) y, tensando, de la
        // cintura para arriba hacia donde apunta (arriba o abajo)
        clipHaciendo = haciendo ? accClip : "";
        tHaciendo = haciendo ? Math.min(ta, clipAcc.largo) : 0F;
        pesoHaciendo = wAccion;
        cuerdaDatos = haciendo && wAccion >= 0.5F ? clipAcc.cuerda != null && clipAcc.enCuerda(tHaciendo)
                : wGuardia >= 0.5F && guardia.cuerda != null;
        float apunta = 0F;
        if (haciendo && (accClip.endsWith("tensar") || accClip.equals("apuntar"))) apunta = wAccion;
        else if (haciendo && accClip.endsWith("soltar")) apunta = wAccion * (1F - suave((ta - 0.25F) / 0.3F));
        // (el ballestero, parte 13e2b: al disparar sigue apuntando y despues se va)
        else if (haciendo && accClip.equals("disparo")) apunta = wAccion * (1F - suave((ta - 0.3F) / 0.25F));
        wApunta = hacia(wApunta, e.deathTime > 0 ? 0F : apunta, dt, 0.05F);
        if (wApunta > 0.001F) {
            float pitch = Mth.clamp(Mth.lerp(pt, e.xRotO, e.getXRot()), -60F, 60F);
            inclinarArriba(pitch * wApunta);
        }
        // la muerte (la de un critico ya va en lo que hace)
        if (e.deathTime > 0 && !critMuerto) {
            float tm = (e.deathTime - 1 + pt) / 20F;
            muerte.muestra(tm, a);
            pose.mezclar(a, Math.min(1F, tm / 0.12F), null);
            // (al caer: las rodillas y el cuerpo contra el suelo; el ultimo, con todo)
            if (muerte.impactos != null) golpear(muerte.impactos, tmAntes, tm, 1F);
            tmAntes = tm;
        } else if (e.deathTime <= 0) {
            tmAntes = -1F;
            // la cabeza y el cuello, hacia donde mira (lo que haya de la cabeza al cuerpo)
            float yc = Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - yaw);
            yc = Mth.clamp(yc, -70F, 70F) * (1F - wAccion);
            float pitch = Mth.clamp(Mth.lerp(pt, e.xRotO, e.getXRot()), -40F, 50F) * (1F - wApunta);
            pose.girarEje(cuello, 0F, 1F, 0F, -yc * 0.4F * Mth.DEG_TO_RAD);
            pose.girarEje(cuello, 1F, 0F, 0F, pitch * 0.3F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 0F, 1F, 0F, -yc * 0.6F * Mth.DEG_TO_RAD);
            pose.girarEje(cabeza, 1F, 0F, 0F, pitch * 0.5F * Mth.DEG_TO_RAD);
        }
        telas(e, dt, acel, t);
        // la capa y el penacho (con lo que anda hacia delante, lo que acelera y lo que gira)
        float yawVel = dt > 0 && !Float.isNaN(yawAntes) ? Mth.wrapDegrees(yaw - yawAntes) / dt : 0F;
        yawAntes = yaw;
        float adelante = vel * dirZ;
        if (conCapa) capa(e, dt, adelante, acel, yawVel, t);
        if (conPenacho) penacho(e, dt, adelante, yawVel, t);
        resumen = String.format(java.util.Locale.ROOT, "vel %.2f andar %.2f correr %.2f guardia %.2f en guardia %.2f (%.0f) cubierto %.2f"
                        + " faldones %.1f/%.1f%s%s%s%s", vel, wAndar, wCorrer, wGuardia, wGuardiaAndar,
                Math.toDegrees(Math.atan2(dirX, dirZ)), wCubierto, telaD, telaA,
                conCapa ? String.format(java.util.Locale.ROOT, " capa %.0f/%.0f/%.0f/%.0f (empuja %.0f)", capaAng[0], capaAng[1],
                        capaAng[2], capaAng[3], capaEmpuje) : "",
                conPenacho ? String.format(java.util.Locale.ROOT, " penacho %.0f/%.0f", penAng[0], penAng[1]) : "",
                haciendo ? String.format(java.util.Locale.ROOT, " %s %.2f (%.2f)", accClip, ta, wAccion) : "",
                e.deathTime > 0 ? " muerte " + e.deathTime : "");
        return pose;
    }

    /**
     * Lleva el agarre y el giro de lo que tiene en la mano derecha ({@code ag}, {@code giro}: los de la mano, en los ejes del
     * cuerpo) hacia los del arma suelta, con su peso (parte 13e2b).
     */
    public void armaSuelta(org.joml.Vector4f ag, org.joml.Quaternionf giro) {
        if (armaPeso <= 0.001F) return;
        float w = Math.min(1F, armaPeso);
        ag.set(Mth.lerp(w, ag.x, arma[0]), Mth.lerp(w, ag.y, arma[1]), Mth.lerp(w, ag.z, arma[2]), 1F);
        giro.slerp(new org.joml.Quaternionf(arma[4], arma[5], arma[6], arma[3]), w);
    }

    /**
     * Inclina el cuerpo de la cintura para arriba alrededor del eje x del cuerpo (positivo, hacia abajo): el arquero apuntando
     * arriba o abajo (el arco y los brazos con el pecho). Lo mismo cuenta el servidor para la salida de la flecha
     * ({@code ArqueroHueco.salida}).
     */
    private void inclinarArriba(float grados) {
        int r = h("raiz") * 4, c = cadera * 4;
        float[] q = pose.q;
        org.joml.Quaternionf qr = new org.joml.Quaternionf(q[r + 1], q[r + 2], q[r + 3], q[r]);
        org.joml.Quaternionf qc = new org.joml.Quaternionf(q[c + 1], q[c + 2], q[c + 3], q[c]);
        org.joml.Quaternionf qw = qr.mul(qc);
        Vector3f eje = qw.conjugate().transform(new Vector3f(1F, 0F, 0F));
        pose.girarEje(h("cintura"), eje.x, eje.y, eje.z, grados * Mth.DEG_TO_RAD);
    }

    // ------------------------------------------------------------------ la capa y el penacho

    /** La capa en reposo: donde empieza cada trozo (y, z), lo que mide y su angulo (de la vertical, positivo hacia atras). */
    private final float[] capaY = new float[5], capaZ = new float[5], capaL = new float[4], capaRest = new float[4];
    /** Lo que esta girado cada trozo de la capa desde su reposo, en el mundo (grados) y su velocidad; y lo de lado. */
    private final float[] capaAng = new float[4], capaVel = new float[4];
    private float capaLado, capaLadoVel, capaEmpuje;
    private final float[] penAng = new float[2], penVel = new float[2];
    private float penLado, penLadoVel, yawAntes = Float.NaN;
    private boolean capaLista;
    private Matrix4f[] mats;
    private final Vector3f tmp = new Vector3f();
    /** Lo que no atraviesa la capa (en los ejes del cuerpo: y, z del centro y su radio). */
    private final float[] obsY = new float[24], obsZ = new float[24], obsR = new float[24];
    private int obs;
    /** El fondo de la capa (en reposo: la y de su borde de abajo). */
    private static final float CAPA_ABAJO = 5.6F;

    private void restoCapa() {
        for (int k = 0; k < 4; k++) {
            int i = var.indice("capa_" + (k + 1));
            capaY[k] = var.pivotes()[i * 3 + 1];
            capaZ[k] = var.pivotes()[i * 3 + 2];
        }
        capaY[4] = CAPA_ABAJO;
        capaZ[4] = capaZ[3];
        for (int k = 0; k < 4; k++) {
            float dy = capaY[k] - capaY[k + 1], dz = capaZ[k] - capaZ[k + 1];
            capaL[k] = (float) Math.sqrt(dy * dy + dz * dz);
            capaRest[k] = (float) Math.toDegrees(Math.atan2(dz, dy));
        }
    }

    /** La inclinacion hacia delante de un hueso en los ejes del cuerpo (grados): lo que su "arriba" se va hacia +z. */
    private float inclinacionMundo(int i) {
        Matrix4f m = mats[i];
        return (float) Math.toDegrees(Math.atan2(m.m12(), m.m11()));
    }

    private void punto(int hueso, float x, float y, float z, float r) {
        if (obs >= obsY.length) return;
        mats[hueso].transformPosition(x, y, z, tmp);
        obsY[obs] = tmp.y;
        obsZ[obs] = tmp.z;
        obsR[obs] = r;
        obs++;
    }

    /** Lo que no atraviesa la capa, en la pose de ahora: el culete, y los muslos y las pantorrillas (circulos en el plano y, z). */
    private void obstaculos() {
        obs = 0;
        punto(cadera, 0F, 15.6F, -0.45F, 2.75F);
        punto(cadera, 0F, 13.6F, -0.3F, 2.2F);
        for (int lado = 0; lado < 2; lado++) {
            float x = lado == 0 ? -1.8F : 1.8F;
            int muslo = lado == 0 ? musloD : musloI, pierna = lado == 0 ? piernaD : piernaI;
            for (int k = 0; k <= 3; k++) {
                float s = k / 3F;
                punto(muslo, x, 14.6F - 6.3F * s, 0.17F, 1.35F);
            }
            for (int k = 0; k <= 3; k++) {
                float s = k / 3F;
                punto(pierna, x, 8.0F - 5.6F * s, 0.05F - 0.25F * s, 1.45F);
            }
        }
    }

    /**
     * El angulo (en el mundo: de la vertical, positivo hacia atras) que necesita un trozo de la capa que empieza en (y0, z0) y mide
     * L para quedar detras de lo que no atraviesa (con un poco de holgura).
     */
    private float minimo(float y0, float z0, float L, float ang) {
        float min = -90F;
        double r0 = Math.toRadians(ang);
        double dy = -Math.cos(r0), dz = -Math.sin(r0);
        for (int i = 0; i < obs; i++) {
            float cy = obsY[i] - y0, cz = obsZ[i] - z0;
            // (lo que queda a lo largo del trozo: solo lo que esta a su altura)
            double along = cy * dy + cz * dz;
            if (along < -0.5 || along > L + 0.6) continue;
            double rr = obsR[i] + 0.3;
            double R = Math.sqrt(cy * cy + cz * cz);
            if (R <= rr + 1e-3) continue;
            double psi = Math.atan2(cz, -cy);
            double phi = Math.asin(rr / R) - psi;
            min = Math.max(min, (float) Math.toDegrees(phi));
        }
        return min;
    }

    private void capa(SoldadoHueco e, float dt, float adelante, float acel, float yawVel, double t) {
        mats = Huesos.calcular(var, pose, mats);
        boolean muerto = e.deathTime > 0;
        float inc = inclinacionMundo(pecho);
        if (!capaLista) {
            for (int k = 0; k < 4; k++) capaAng[k] = Math.max(0F, inc);
            capaLista = true;
        }
        float pasos = Math.max(1F, (float) Math.ceil(dt / (1F / 60F)));
        float h = dt / pasos;
        // (lo grande: lo que anda y acelera se le nota menos y se mece mas despacio)
        adelante /= tamano;
        float a = Mth.clamp(acel / tamano * 1.4F, -12F, 12F);
        float lento = (float) Math.sqrt(tamano);
        for (int k = 0; k < 4; k++) {
            // lo que quiere: el aire de lo que anda (mas abajo, mas), lo que acelera y lo que se mece
            float libre = adelante * (4.0F + 2.0F * k) + a * (0.6F + 0.25F * k)
                    + (1.2F + 0.9F * k) * (float) Math.sin(t / lento * (1.7 + 0.3 * k) + e.desfase + k * 0.9);
            libre = Mth.clamp(libre, -10F, 70F);
            if (muerto) libre = inc;
            float kk = (48F - 6F * k) / tamano, c = (8F - 0.8F * k) / lento;
            for (int s = 0; s < pasos; s++) {
                capaVel[k] += ((libre - capaAng[k]) * kk - capaVel[k] * c) * h;
                capaAng[k] += capaVel[k] * h;
            }
        }
        float lado = muerto ? 0F : Mth.clamp(-yawVel * 0.05F, -9F, 9F);
        for (int s = 0; s < pasos; s++) {
            capaLadoVel += ((lado - capaLado) * 30F - capaLadoVel * 6F) * h;
            capaLado += capaLadoVel * h;
        }
        // que no se meta en el cuerpo: el de arriba, no hacia el pecho (con el pecho inclinado hacia delante va pegado a la
        // espalda); los de abajo, detras del culete y de las piernas; y el de encima sigue al de abajo (sin doblarse mas de 20)
        capaEmpuje = 0F;
        if (!muerto) {
            obstaculos();
            if (capaAng[0] < inc - 0.5F) {
                capaAng[0] = inc - 0.5F;
                capaVel[0] = Math.max(capaVel[0], 0F);
            }
            for (int vuelta = 0; vuelta < 2; vuelta++) {
                mats[pecho].transformPosition(0F, capaY[0], capaZ[0], tmp);
                float y = tmp.y, z = tmp.z;
                for (int k = 0; k < 4; k++) {
                    float ang = capaRest[k] + capaAng[k];
                    float min = minimo(y, z, capaL[k], ang);
                    if (ang < min) {
                        capaEmpuje = Math.max(capaEmpuje, min - ang);
                        capaAng[k] = min - capaRest[k];
                        capaVel[k] = Math.max(capaVel[k], 0F);
                        ang = min;
                    }
                    double r = Math.toRadians(ang);
                    y -= (float) (capaL[k] * Math.cos(r));
                    z -= (float) (capaL[k] * Math.sin(r));
                }
                for (int k = 3; k > 0; k--) {
                    float tope = capaAng[k] - 20F;
                    if (capaAng[k - 1] < tope) {
                        capaAng[k - 1] = tope;
                        capaVel[k - 1] = Math.max(capaVel[k - 1], 0F);
                    }
                }
            }
        }
        // los giros de los huesos: el primero, desde el pecho; los demas, desde el de encima
        float antes = inc;
        for (int k = 0; k < 4; k++) {
            float local = capaAng[k] - (k == 0 ? antes : capaAng[k - 1]);
            if (muerto) local = 0F;
            ponerXZ(capa[k], local, k == 0 ? capaLado * 0.5F : capaLado * 0.25F);
        }
    }

    private void penacho(SoldadoHueco e, float dt, float adelante, float yawVel, double t) {
        if (mats == null || !conCapa) mats = Huesos.calcular(var, pose, mats);
        boolean muerto = e.deathTime > 0;
        float inc = inclinacionMundo(cabeza);
        float pasos = Math.max(1F, (float) Math.ceil(dt / (1F / 60F)));
        float h = dt / pasos;
        for (int k = 0; k < 2; k++) {
            // las crines (cada trozo desde el de encima): algo de lo que se inclina la cabeza no lo siguen (cuelgan), se van atras
            // con lo que anda y se mecen
            float libre = -inc * (k == 0 ? 0.4F : 0.15F) + adelante * (4F + 3F * k)
                    + (1.5F + 1.5F * k) * (float) Math.sin(t * (2.1 + 0.5 * k) + e.desfase * 1.3 + k);
            libre = Mth.clamp(libre, -20F, 45F);
            if (muerto) libre = 0F;
            for (int s = 0; s < pasos; s++) {
                penVel[k] += ((libre - penAng[k]) * (60F - 10F * k) - penVel[k] * (6F - k)) * h;
                penAng[k] += penVel[k] * h;
            }
            penAng[k] = Mth.clamp(penAng[k], -20F, 45F);
        }
        float lado = muerto ? 0F : Mth.clamp(-yawVel * 0.09F, -22F, 22F);
        for (int s = 0; s < pasos; s++) {
            penLadoVel += ((lado - penLado) * 40F - penLadoVel * 5F) * h;
            penLado += penLadoVel * h;
        }
        ponerXZ(penacho[0], penAng[0], penLado * 0.6F);
        ponerXZ(penacho[1], penAng[1], penLado * 0.5F);
    }

    /** El giro de un hueso: x grados alrededor de su x (positivo: lo que cuelga, hacia atras) y luego z grados de lado. */
    private void ponerXZ(int i, float x, float z) {
        double hx = Math.toRadians(x) / 2, hz = Math.toRadians(z) / 2;
        float ca = (float) Math.cos(hx), sa = (float) Math.sin(hx), cc = (float) Math.cos(hz), sc = (float) Math.sin(hz);
        int k = i * 4;
        pose.q[k] = ca * cc;
        pose.q[k + 1] = sa * cc;
        pose.q[k + 2] = -sa * sc;
        pose.q[k + 3] = ca * sc;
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
