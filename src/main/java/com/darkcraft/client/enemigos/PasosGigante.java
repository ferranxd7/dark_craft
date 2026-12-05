package com.darkcraft.client.enemigos;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.enemigos.CaballeroGigante;
import com.darkcraft.enemigos.Enemigos;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Vector3f;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Los pasos del caballero gigante (parte 13h1): cuando su animacion pisa ({@link AnimadorHueco#pasos}: lo dicen sus animaciones de
 * andar, en {@code pisadas}) suena el paso en el pie que pisa, sale el polvo del suelo de debajo (sus particulas: las del bloque)
 * y el suelo tiembla: la camara de quien esta cerca se sacude un poco (mas cuanto mas cerca y corriendo, mas); y cuando da contra
 * el suelo con todo el cuerpo ({@link AnimadorHueco#golpes}: al caer de rodillas y al derrumbarse al morir, el pisoton de la
 * alerta), el golpe, mucho polvo y la sacudida grande. Lo hace el cliente con la animacion de cada uno (asi va con los pies, y
 * cada uno lo ve y lo oye con lo suyo); los gigantes de cerca se animan cada tick aunque no se vean (detras de la camara tambien
 * tiembla el suelo). Desde la parte 13h2, su pelea: los pisotones ({@link AnimadorHueco#pisotones}: el golpe sordo, la onda de
 * polvo alrededor del pie y una sacudida grande) y la alabarda que se clava en el suelo ({@link AnimadorHueco#armazos}: el polvo
 * donde muerde y la sacudida).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, value = Dist.CLIENT)
public final class PasosGigante {
    private PasosGigante() {}

    /** Hasta donde se notan sus pasos (bloques). */
    public static final double LEJOS = 64.0;
    /** Hasta donde tiembla el suelo con un paso y con un golpe del cuerpo entero (bloques). */
    public static final float TIEMBLA_PASO = 26F, TIEMBLA_GOLPE = 40F;
    /** Lo que se sacude la camara con el temblor entero (grados: arriba y abajo, de lado y lo que se ladea). */
    public static final float MAX_PITCH = 3.0F, MAX_YAW = 1.4F, MAX_ROLL = 2.4F;

    private static final Map<CaballeroGigante, int[]> VISTOS = new WeakHashMap<>();
    private static final Vector3f TMP = new Vector3f();
    /** Lo que tiembla ahora (de 0 a 1; se va en unos 0,7 s). */
    public static float temblor;
    /** Para la prueba: lo mas que ha temblado, los pasos y los golpes que ha visto y el polvo que ha levantado. */
    public static float temblorMax;
    public static int pasosVistos, golpesVistos, polvo, pisotonesVistos, armazosVistos;
    private static long ticks;

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || mc.isPaused()) return;
        ticks++;
        temblor = Math.max(0F, temblor - 0.075F);
        for (CaballeroGigante g : mc.level.getEntitiesOfClass(CaballeroGigante.class, mc.player.getBoundingBox().inflate(LEJOS))) {
            AnimadorHueco an = AnimadorHueco.de(g);
            // (aunque no se dibuje: sus pasos van con su animacion)
            an.actualizar(g, 0F);
            int[] v = VISTOS.computeIfAbsent(g, k -> new int[]{an.pasos, an.golpes, an.pisotones, an.armazos});
            while (v[0] < an.pasos) {
                v[0]++;
                pisa(mc, g, an);
            }
            while (v[1] < an.golpes) {
                v[1]++;
                golpe(mc, g, an);
            }
            while (v[2] < an.pisotones) {
                v[2]++;
                pisoton(mc, g, an);
            }
            while (v[3] < an.armazos) {
                v[3]++;
                armazo(mc, g, an);
            }
        }
    }

    /** Un paso: el sonido en el pie, su polvo y el temblor. */
    private static void pisa(Minecraft mc, CaballeroGigante g, AnimadorHueco an) {
        pasosVistos++;
        float esc = DatosCuerpo.de(g.cuerpo()).escala;
        String pie = an.pasoPie == 0 ? "pie_d" : "pie_i";
        float[] pv = an.pivote(pie);
        Vector3f p = pv == null ? TMP.set(0F, 0F, 0F) : an.punto(pie, pv[0], 0.2F, pv[2] + 0.6F, esc, TMP);
        double x = g.getX() + p.x, y = g.getY(), z = g.getZ() + p.z;
        float f = an.pasoFuerza;
        mc.level.playLocalSound(x, y, z, Enemigos.GIGANTE_PASO.get(), SoundSource.HOSTILE, 0.9F + 0.6F * f,
                0.88F + mc.level.random.nextFloat() * 0.14F, false);
        polvo(mc, x, y, z, 0.35, 6 + (int) (10 * f), 0.12 + 0.1 * f);
        temblar(mc, x, y, z, 0.32F + 0.3F * f, TIEMBLA_PASO);
    }

    /** Da contra el suelo con todo el cuerpo: el golpe, mucho polvo a lo largo del cuerpo y la sacudida grande. */
    private static void golpe(Minecraft mc, CaballeroGigante g, AnimadorHueco an) {
        golpesVistos++;
        float esc = DatosCuerpo.de(g.cuerpo()).escala;
        float f = an.golpeFuerza;
        float[] pc = an.pivote("cabeza");
        Vector3f cab = pc == null ? new Vector3f() : an.punto("cabeza", pc[0], pc[1], pc[2], esc, new Vector3f());
        mc.level.playLocalSound(g.getX() + cab.x * 0.5, g.getY(), g.getZ() + cab.z * 0.5,
                f >= 0.99F ? Enemigos.GIGANTE_CAIDA.get() : Enemigos.GIGANTE_PASO.get(), SoundSource.HOSTILE,
                f >= 0.99F ? 2.2F : 1.8F, f >= 0.99F ? 0.95F : 0.78F, false);
        // (a lo largo del cuerpo: de los pies a la cabeza)
        int n = 5;
        for (int k = 0; k <= n; k++) {
            double u = k / (double) n;
            polvo(mc, g.getX() + cab.x * u, g.getY(), g.getZ() + cab.z * u, 0.6, (int) (6 + 8 * f), 0.18 + 0.16 * f);
        }
        temblar(mc, g.getX(), g.getY(), g.getZ(), 0.55F + 0.5F * f, TIEMBLA_GOLPE);
    }

    /** Un pisoton (parte 13h2): el golpe sordo, la onda de polvo alrededor del pie y la sacudida grande. */
    private static void pisoton(Minecraft mc, CaballeroGigante g, AnimadorHueco an) {
        pisotonesVistos++;
        float esc = DatosCuerpo.de(g.cuerpo()).escala;
        String pie = an.pisotonPie == 0 ? "pie_d" : "pie_i";
        float[] pv = an.pivote(pie);
        Vector3f p = pv == null ? TMP.set(0F, 0F, 0F) : an.punto(pie, pv[0], 0.2F, pv[2] + 0.8F, esc, TMP);
        double x = g.getX() + p.x, y = g.getY(), z = g.getZ() + p.z;
        float f = an.pisotonFuerza;
        mc.level.playLocalSound(x, y, z, Enemigos.GIGANTE_PISOTON.get(), SoundSource.HOSTILE, 1.4F + 1.2F * f,
                0.9F + mc.level.random.nextFloat() * 0.1F, false);
        // (la onda: dos anillos de polvo que salen deprisa a ras de suelo)
        polvo(mc, x, y, z, 0.5, 12 + (int) (22 * f), 0.3 + 0.25 * f);
        polvo(mc, x, y, z, 1.4 * f + 0.4, 10 + (int) (24 * f), 0.18 + 0.2 * f);
        temblar(mc, x, y, z, 0.5F + 0.55F * f, TIEMBLA_GOLPE);
    }

    /** La alabarda que se clava en el suelo (parte 13h2): el polvo donde muerde y la sacudida (el golpe lo pone el servidor). */
    private static void armazo(Minecraft mc, CaballeroGigante g, AnimadorHueco an) {
        armazosVistos++;
        float esc = DatosCuerpo.de(g.cuerpo()).escala;
        Vector3f p = an.puntoArma(15F, esc, TMP);
        double x = g.getX() + p.x, y = g.getY(), z = g.getZ() + p.z;
        mc.level.playLocalSound(x, y, z, Enemigos.GIGANTE_PASO.get(), SoundSource.HOSTILE, 1.6F, 0.72F, false);
        polvo(mc, x, y, z, 0.6, 18, 0.24);
        temblar(mc, x, y, z, 0.7F, TIEMBLA_GOLPE);
    }

    /** El polvo del suelo de debajo (las particulas de ese bloque) que sale hacia fuera a ras de suelo. */
    private static void polvo(Minecraft mc, double x, double y, double z, double radio, int n, double vel) {
        BlockPos b = BlockPos.containing(x, y - 0.2, z);
        BlockState st = mc.level.getBlockState(b);
        if (st.isAir()) {
            b = b.below();
            st = mc.level.getBlockState(b);
        }
        if (st.isAir() || st.getRenderShape() == net.minecraft.world.level.block.RenderShape.INVISIBLE) return;
        BlockParticleOption op = new BlockParticleOption(ParticleTypes.BLOCK, st);
        double suelo = b.getY() + 1.02;
        var r = mc.level.random;
        for (int k = 0; k < n; k++) {
            double a = r.nextDouble() * Math.PI * 2, d = radio * (0.3 + 0.7 * r.nextDouble());
            double cx = Math.cos(a), cz = Math.sin(a);
            mc.level.addParticle(op, x + cx * d, suelo, z + cz * d, cx * vel * (0.5 + r.nextDouble()), 0.06 + r.nextDouble() * 0.12,
                    cz * vel * (0.5 + r.nextDouble()));
            polvo++;
        }
    }

    /** El suelo tiembla: lo nota la camara (mas cuanto mas cerca). */
    private static void temblar(Minecraft mc, double x, double y, double z, float fuerza, float lejos) {
        var cam = mc.gameRenderer.getMainCamera().getPosition();
        double d = Math.sqrt(cam.distanceToSqr(x, y, z));
        float k = (float) Math.pow(Mth.clamp(1.0 - d / lejos, 0.0, 1.0), 1.5);
        temblor = Math.min(1F, temblor + fuerza * k);
        temblorMax = Math.max(temblorMax, temblor);
    }

    @SubscribeEvent
    public static void alGirarCamara(ViewportEvent.ComputeCameraAngles e) {
        if (temblor <= 0.001F) return;
        double t = (ticks + e.getPartialTick()) / 20.0;
        float a = temblor * temblor;
        e.setPitch(e.getPitch() + a * MAX_PITCH * ruido(t, 0));
        e.setYaw(e.getYaw() + a * MAX_YAW * ruido(t, 1));
        e.setRoll(e.getRoll() + a * MAX_ROLL * ruido(t, 2));
    }

    /** Un vaiven rapido y desigual (de -1 a 1). */
    private static float ruido(double t, int k) {
        return (float) (Math.sin(t * 23.0 + k * 1.7) * 0.6 + Math.sin(t * 37.0 + k * 4.1) * 0.4);
    }
}
