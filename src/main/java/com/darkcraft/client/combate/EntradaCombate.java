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
 * Los golpes con un arma (parte 13a3): el boton de golpear (el izquierdo del raton) con un arma de Dark Craft en la mano ya no
 * hace lo del juego: si se suelta enseguida, golpe ligero (corriendo, el de correr); si se deja pulsado, se carga el fuerte y se
 * suelta al soltarlo (o solo, cargado del todo). Al empezar, el jugador se vuelve hacia el enemigo fijado, hacia donde se pulsa
 * para andar o hacia donde mira la camara; lo que pide se ve al momento (se decide aqui igual que en el servidor) y se le manda.
 * Mientras golpea no anda (salvo el paso del golpe: el {@code avance} de cada animacion).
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
    /** Para la prueba de la CI: hacia donde golpea (null: lo de siempre). */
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

    /** Cada tick (al empezar): lo pulsado o soltado y, si golpea, el paso del golpe. */
    public static void tick(LocalPlayer p) {
        Minecraft mc = Minecraft.getInstance();
        if (Arma.de(p) == null) {
            pulsado = cargando = false;
            return;
        }
        boolean abajo = pruebaTicks >= 0 ? ticksPulsado < pruebaTicks : mc.options.keyAttack.isDown() && mc.screen == null;
        if (pulsado) {
            ticksPulsado++;
            float lleva = pruebaTicks >= 0 ? ticksPulsado / 20F : (System.currentTimeMillis() - pulsadoDesde) / 1000F;
            if (abajo && !cargando && lleva >= Combate.CARGA_DESDE) {
                cargando = true;
                pedir(p, Combate.Peticion.CARGAR);
            } else if (!abajo) {
                pedir(p, cargando ? Combate.Peticion.SOLTAR : p.isSprinting() ? Combate.Peticion.CORRIENDO : Combate.Peticion.LIGERO);
                pulsado = cargando = false;
                pruebaTicks = -1;
            }
        }
        // lo guardado (en cuanto se pueda), como en el servidor
        Combate.Estado e = Combate.de(p);
        Animaciones.Clip c = Combate.clipActual(p, e);
        double ahora = p.level().getGameTime();
        if (e.guardada != null && (c == null || c.combo == null || (ahora - e.inicio) / 20.0 >= c.combo[1])) {
            Combate.Peticion g = e.guardada;
            e.guardada = null;
            String clip = Combate.decidir(p, e, g, ahora, p.isSprinting());
            if (clip != null) {
                Combate.empezar(e, clip, ahora, hacia(p));
                p.setYRot(e.yaw);
                c = Combate.clipActual(p, e);
            }
        }
        // el paso del golpe (hasta topar con alguien: no se le pasa por encima)
        if (c != null && c.avance != null) {
            float t = Combate.tiempo(p, e, 0F);
            if (t >= c.avance[0] && t < c.avance[1]) {
                double v = c.avance[2] / ((c.avance[1] - c.avance[0]) * 20.0);
                double r = Math.toRadians(e.yaw);
                Vec3 dir = new Vec3(-Math.sin(r), 0, Math.cos(r));
                if (topa(p, dir, v)) v = 0;
                Vec3 dm = p.getDeltaMovement();
                p.setDeltaMovement(dir.x * v, dm.y, dir.z * v);
            }
        }
        if (c != null) p.setSprinting(false);
    }

    /**
     * Si al dar el paso del golpe ({@code v} bloques hacia {@code dir}) toparia con alguien de delante: un ser vivo (no el jugador)
     * cuya caja, a ras de suelo, quedaria a menos de 0,2 de la suya.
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
        Minecraft mc = Minecraft.getInstance();
        boolean tercera = Camara.activa();
        float base = tercera ? Camara.yaw : p.getYRot();
        float f = (mc.options.keyUp.isDown() ? 1 : 0) - (mc.options.keyDown.isDown() ? 1 : 0);
        float l = (mc.options.keyLeft.isDown() ? 1 : 0) - (mc.options.keyRight.isDown() ? 1 : 0);
        if (tercera && f * f + l * l > 0) {
            double s = Math.sin(Math.toRadians(base)), c = Math.cos(Math.toRadians(base));
            double mx = l * c - f * s, mz = f * c + l * s;
            return (float) Math.toDegrees(Math.atan2(-mx, mz));
        }
        return base;
    }

    private static void pedir(LocalPlayer p, Combate.Peticion pide) {
        float yaw = Mth.wrapDegrees(hacia(p));
        Combate.Estado e = Combate.de(p);
        double ahora = p.level().getGameTime();
        String clip = Combate.decidir(p, e, pide, ahora, p.isSprinting());
        if (clip != null) {
            // (lo cargado y el soltar, con el yaw del golpe de antes: se carga mirando hacia un sitio)
            if (pide == Combate.Peticion.SOLTAR) yaw = e.yaw;
            Combate.empezar(e, clip, ahora, yaw);
            p.setYRot(yaw);
            // en primera persona, el brazo del juego (el cuerpo no se ve)
            if (primera() && !clip.endsWith("_pesado_carga")) p.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
        }
        // al servidor siempre (si aqui se guardo, alli tambien se guardara)
        RedCombate.CANAL.sendToServer(new RedCombate.Pide(pide, yaw, p.isSprinting()));
    }

    /** Mientras golpea: no anda (lo que se pulsa no cuenta) ni se vuelve. */
    public static boolean parado(LocalPlayer p, Input in) {
        if (!Combate.quieto(p)) return false;
        in.forwardImpulse = 0F;
        in.leftImpulse = 0F;
        in.jumping = false;
        return true;
    }

    /** Si va en primera persona (los golpes se ven con el brazo del juego). */
    static boolean primera() {
        return Minecraft.getInstance().options.getCameraType() == CameraType.FIRST_PERSON;
    }
}
