package com.darkcraft.client.combate;

import com.darkcraft.combate.Arma;
import com.darkcraft.combate.Combate;
import com.darkcraft.combate.RedCombate;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.Input;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * Lo que hace el jugador en el combate desde el cliente (partes 13a3 y 13a4). <b>Los golpes</b>: el boton de golpear (el izquierdo
 * del raton) con un arma de Dark Craft en la mano ya no hace lo del juego: si se suelta enseguida, golpe ligero (corriendo, el de
 * correr); si se deja pulsado, se carga el fuerte y se suelta al soltarlo (o solo, cargado del todo). Al empezar, el jugador se
 * vuelve hacia el enemigo fijado, hacia donde se pulsa para andar o hacia donde mira la camara. <b>Rodar</b> (su tecla, Alt
 * izquierdo): hacia donde se pulsa para andar (desde la camara); sin pulsar nada, el paso atras. Lo que pide se ve al momento (se
 * decide aqui igual que en el servidor) y se le manda. Mientras golpea, rueda o se tambalea no anda (salvo el paso de cada
 * animacion: su {@code avance}, que se para al topar con alguien). En guardia (el boton derecho) anda mas despacio.
 */
public final class EntradaCombate {
    private EntradaCombate() {}

    private static boolean pulsado, cargando;
    private static long pulsadoDesde;
    private static int ticksPulsado;
    /**
     * Para la prueba de la CI: el boton se deja pulsado tantos ticks (y lo cargado se cuenta en ticks, no con el reloj: con el juego
     * por software los ticks van a rafagas); -1, el boton de verdad.
     */
    public static int pruebaTicks = -1;
    /** Para la prueba de la CI: hacia donde golpea, rueda o mira en guardia (null: lo de siempre). */
    public static Float pruebaHacia;

    /** El boton de golpear se ha pulsado (en lugar de lo del juego): con un arma, si. */
    public static boolean alPulsar() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || Arma.de(p) == null || p.isSpectator()) return false;
        if (!pulsado) {
            pulsado = true;
            pulsadoDesde = System.currentTimeMillis();
            ticksPulsado = 0;
            cargando = false;
        }
        return true;
    }

    /** La tecla de rodar: hacia donde se pulsa para andar; sin nada, el paso atras (mirando hacia donde mira). */
    public static void rodar() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || p.isSpectator() || mc.screen != null) return;
        Float dir = pruebaHacia != null ? pruebaHacia : pulsada(p);
        if (dir != null) pedir(p, Combate.Peticion.RODAR, dir);
        else pedir(p, Combate.Peticion.PASO_ATRAS, mirando(p));
    }

    /** Para la prueba de la CI: el paso atras (como la tecla de rodar sin pulsar nada). */
    public static void pruebaPasoAtras() {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p != null) pedir(p, Combate.Peticion.PASO_ATRAS, mirando(p));
    }

    /** Cada tick (al empezar): lo pulsado o soltado, lo guardado y el paso de lo que hace. */
    public static void tick(LocalPlayer p) {
        Minecraft mc = Minecraft.getInstance();
        if (Arma.de(p) == null) {
            pulsado = cargando = false;
        } else {
            boolean abajo = pruebaTicks >= 0 ? ticksPulsado < pruebaTicks : mc.options.keyAttack.isDown() && mc.screen == null;
            if (pulsado) {
                ticksPulsado++;
                float lleva = pruebaTicks >= 0 ? ticksPulsado / 20F : (System.currentTimeMillis() - pulsadoDesde) / 1000F;
                if (abajo && !cargando && lleva >= Combate.CARGA_DESDE) {
                    cargando = true;
                    pedir(p, Combate.Peticion.CARGAR, hacia(p));
                } else if (!abajo) {
                    Combate.Peticion pide = cargando ? Combate.Peticion.SOLTAR : p.isSprinting() ? Combate.Peticion.CORRIENDO
                            : Combate.Peticion.LIGERO;
                    pedir(p, pide, hacia(p));
                    pulsado = cargando = false;
                    pruebaTicks = -1;
                }
            }
        }
        // lo guardado (en cuanto se pueda) y el aguante que se recupera, como en el servidor
        Combate.Estado e = Combate.de(p);
        Animaciones.Clip c = Combate.clipActual(p, e);
        double ahora = p.level().getGameTime();
        Combate.recuperar(p, e, ahora);
        if (e.guardada != null) {
            Combate.Peticion g = e.guardada;
            e.guardada = null;
            boolean rueda = g == Combate.Peticion.RODAR || g == Combate.Peticion.PASO_ATRAS;
            float y = rueda ? e.guardadaYaw : hacia(p);
            String clip = Combate.decidir(p, e, g, ahora, p.isSprinting(), y);
            if (clip != null) {
                empezar(p, e, clip, ahora, y);
                c = Combate.clipActual(p, e);
            }
        }
        // el paso de lo que hace (hasta topar con alguien: no se le pasa por encima)
        if (c != null && c.avance != null) {
            float t = Combate.tiempo(p, e, 0F);
            double v = c.avanceAhora(t, 0F);
            if (v != 0) {
                double r = Math.toRadians(e.yaw);
                Vec3 dir = new Vec3(-Math.sin(r), 0, Math.cos(r)).scale(Math.signum(v));
                v = Math.abs(v);
                if (topa(p, dir, v)) v = 0;
                Vec3 dm = p.getDeltaMovement();
                p.setDeltaMovement(dir.x * v, dm.y, dir.z * v);
            }
        }
        if (c != null) p.setSprinting(false);
    }

    /**
     * Si al dar el paso ({@code v} bloques hacia {@code dir}) toparia con alguien de delante: un ser vivo (no el jugador) cuya
     * caja, a ras de suelo, quedaria a menos de 0,2 de la suya.
     */
    static boolean topa(LocalPlayer p, Vec3 dir, double v) {
        double mio = p.getBbWidth() / 2;
        for (var otro : p.level().getEntities(p, p.getBoundingBox().inflate(2.0), x -> x instanceof net.minecraft.world.entity.LivingEntity
                && x.isAlive() && !x.isSpectator() && !(x instanceof net.minecraft.world.entity.decoration.ArmorStand))) {
            Vec3 d = otro.position().subtract(p.position());
            double h = Math.hypot(d.x, d.z);
            if (h < 1e-4 || Math.abs(d.y) > 1.6) continue;
            double delante = (d.x * dir.x + d.z * dir.z) / h;
            if (delante < 0.5) continue;
            double hueco = h - mio - otro.getBbWidth() / 2;
            if (hueco - v * delante < 0.2) return true;
        }
        return false;
    }

    /** Hacia donde golpea: al fijado, hacia donde se pulsa para andar (desde la camara) o hacia donde mira la camara. */
    static float hacia(LocalPlayer p) {
        if (pruebaHacia != null) return pruebaHacia;
        float[] fijo = Fijar.haciaObjetivo(p);
        if (fijo != null) return fijo[0];
        Float d = Camara.activa() ? pulsada(p) : null;
        if (d != null) return d;
        return Camara.activa() ? Camara.yaw : p.getYRot();
    }

    /** Hacia donde mira el jugador (al fijado, si lo hay). */
    static float mirando(LocalPlayer p) {
        if (pruebaHacia != null) return pruebaHacia;
        float[] fijo = Fijar.haciaObjetivo(p);
        return fijo != null ? fijo[0] : p.getYRot();
    }

    /** Hacia donde se pulsa para andar (el yaw en el mundo, desde la camara o desde el jugador en primera persona); null: nada. */
    static Float pulsada(LocalPlayer p) {
        Minecraft mc = Minecraft.getInstance();
        float f = (mc.options.keyUp.isDown() ? 1 : 0) - (mc.options.keyDown.isDown() ? 1 : 0);
        float l = (mc.options.keyLeft.isDown() ? 1 : 0) - (mc.options.keyRight.isDown() ? 1 : 0);
        if (f * f + l * l == 0) return null;
        float base = Camara.activa() ? Camara.yaw : p.getYRot();
        double s = Math.sin(Math.toRadians(base)), c = Math.cos(Math.toRadians(base));
        double mx = l * c - f * s, mz = f * c + l * s;
        return (float) Math.toDegrees(Math.atan2(-mx, mz));
    }

    private static void pedir(LocalPlayer p, Combate.Peticion pide, float yaw) {
        yaw = Mth.wrapDegrees(yaw);
        Combate.Estado e = Combate.de(p);
        double ahora = p.level().getGameTime();
        String clip = Combate.decidir(p, e, pide, ahora, p.isSprinting(), yaw);
        if (clip != null) {
            // (lo cargado y el soltar, con el yaw del golpe de antes: se carga mirando hacia un sitio; el critico, hacia el
            // enemigo: lo pone empezar)
            if (pide == Combate.Peticion.SOLTAR) yaw = e.yaw;
            empezar(p, e, clip, ahora, yaw);
        } else if (e.guardada == pide) {
            e.guardadaYaw = yaw;
        }
        // al servidor siempre (si aqui se guardo, alli tambien se guardara)
        RedCombate.CANAL.sendToServer(new RedCombate.Pide(pide, yaw, p.isSprinting()));
    }

    /** Empieza lo decidido en el cliente: deja la guardia, mira hacia alli y, en primera persona, mueve el brazo del juego. */
    private static void empezar(LocalPlayer p, Combate.Estado e, String clip, double ahora, float yaw) {
        Minecraft mc = Minecraft.getInstance();
        if (p.isUsingItem() && mc.gameMode != null) mc.gameMode.releaseUsingItem(p);
        boolean rueda = clip.equals("rodar") || clip.equals("paso_atras");
        // (el critico, mirando al enemigo; parte 13b3)
        if (com.darkcraft.combate.Critico.es(clip) && e.objetivo != null) yaw = e.objetivo.yaw();
        e.objetivo = null;
        Combate.empezar(e, clip, ahora, yaw);
        Combate.gastar(e, Combate.coste(p, clip), ahora);
        if (!rueda) p.setYRot(yaw);
        else if (clip.equals("rodar") && !primera() && Fijar.objetivo() == null) p.setYRot(yaw);
        // en primera persona, el brazo del juego (el cuerpo no se ve)
        if (primera() && !rueda && !clip.endsWith("_pesado_carga")) p.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
    }

    /** Mientras golpea, rueda o se tambalea: no anda (lo que se pulsa no cuenta) ni salta. */
    public static boolean parado(LocalPlayer p, Input in) {
        if (!Combate.quieto(p)) return false;
        in.forwardImpulse = 0F;
        in.leftImpulse = 0F;
        in.jumping = false;
        return true;
    }

    /** En guardia: el juego frena a un 20 % al usar algo; con la guardia, a un 45 %. */
    public static void enGuardia(LocalPlayer p, Input in) {
        if (!Arma.enGuardia(p)) return;
        in.forwardImpulse *= 2.25F;
        in.leftImpulse *= 2.25F;
    }

    /** Si va en primera persona (los golpes se ven con el brazo del juego). */
    static boolean primera() {
        return Minecraft.getInstance().options.getCameraType() == CameraType.FIRST_PERSON;
    }
}
