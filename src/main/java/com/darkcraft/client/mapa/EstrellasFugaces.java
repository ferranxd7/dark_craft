package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Las estrellas fugaces (parte 10e, 30-11-2026; el formulario de 40 preguntas, 11 a 13): muy de vez en cuando (una cada uno a
 * tres minutos) en el cielo de los Prados de Velmora, de la nieve (las Cumbres de Nevermar, los Campos de Escarcha y los
 * Dientes del Mundo) y de la Penumbra de Vael, del color de cada sitio: doradas en los Prados, azules en la nieve y violetas
 * en Vael. Aqui se decide cuando y por donde cruzan: un arco de 25 a 45 grados del cielo, hacia abajo, en un segundo mas o
 * menos, con la cabeza brillante y una estela que se apaga. Las pinta Luz Áurea (se lo pasa {@link CieloVelo} a Velo en cada
 * fotograma: {@code velo_datos_c.z} el brillo, {@code velo_datos_c.w} el color y {@code velo_datos_d} la cabeza y la cola, en
 * acimut y altura; en los Prados, con el cielo cubierto, se ven a traves de las nubes) y, sin shaders, {@link Cielo}.
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class EstrellasFugaces {
    private EstrellasFugaces() {}

    /** Para la prueba: de 0 a 1, una quieta en ese punto de su camino, delante de la camara (para la captura); -1, nada. */
    public static float prueba = -1;

    /** Dorada (los Prados), azul (la nieve) y violeta (Vael). */
    private static final float[][] COLORES = {{1.00F, 0.84F, 0.48F}, {0.64F, 0.82F, 1.00F}, {0.86F, 0.60F, 1.00F}};
    /** Lo que se queda atras la cola (en partes del arco). */
    private static final float ESTELA = 0.5F;

    private static final RandomSource AZAR = RandomSource.create();
    private static int color = -1;               // el de la region de la camara (-1: alli no hay)
    private static int espera = 200 + AZAR.nextInt(400);
    private static int edad = -1, dura = 20;      // ticks (-1: ninguna cruzando)
    private static int suColor;
    private static final Vector3f S = new Vector3f(1, 0, 0), E = new Vector3f(1, 0, 0);
    private static long ultimaMuestra = Long.MIN_VALUE;
    private static int cruzadas;
    private static boolean roto;

    // lo de este fotograma
    private static float brillo;
    private static final Vector3f cabeza = new Vector3f(1, 0, 0), cola = new Vector3f(1, 0, 0);

    /** El color de las de esa region (0 dorada, 1 azul, 2 violeta) o -1 si alli no hay. */
    static int colorDe(String region) {
        if (region == null) return -1;
        return switch (region) {
            case "prados" -> 0;
            case "cumbres", "escarcha", "dientes" -> 1;
            case "vael" -> 2;
            default -> -1;
        };
    }

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END || roto) return;
        try {
            Minecraft mc = Minecraft.getInstance();
            ClientLevel nivel = mc.level;
            if (nivel == null || mc.isPaused()) return;
            if (!(nivel.effects() instanceof EfectosTierras)) {
                color = -1;
                edad = -1;
                return;
            }
            long t = nivel.getGameTime();
            if (ultimaMuestra == Long.MIN_VALUE || t - ultimaMuestra >= 20) {
                ultimaMuestra = t;
                Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
                color = colorDe(AireRegiones.regionEn(nivel, BlockPos.containing(cam.x, Math.min(cam.y, 300), cam.z)));
            }
            if (edad >= 0) {
                if (++edad > dura) edad = -1;
            } else if (color >= 0 && --espera <= 0) {
                empezar();
            }
        } catch (Throwable t) {
            roto = true;
            DarkCraftMod.LOGGER.warn("[cielos] las estrellas fugaces fallan: se quitan", t);
        }
    }

    /** En cada fotograma: donde esta la de ahora (con la fraccion de tick: se mueve suave) y se lo pasa a Velo. */
    @SubscribeEvent
    public static void alDibujar(TickEvent.RenderTickEvent e) {
        if (e.phase != TickEvent.Phase.START || roto) return;
        try {
            Minecraft mc = Minecraft.getInstance();
            float b = 0;
            if (mc.level != null && mc.level.effects() instanceof EfectosTierras) {
                if (prueba >= 0) {
                    enPrueba(mc);
                    b = colocar(Mth.clamp(prueba, 0, 1));
                } else if (edad >= 0) {
                    b = colocar(Mth.clamp((edad + e.renderTickTime) / dura, 0, 1));
                }
            }
            brillo = b;
            CieloVelo.fugaz(brillo, suColor, cabeza, cola);
        } catch (Throwable t) {
            roto = true;
            brillo = 0;
            DarkCraftMod.LOGGER.warn("[cielos] las estrellas fugaces fallan: se quitan", t);
        }
    }

    private static void empezar() {
        double az = AZAR.nextDouble() * Math.PI * 2, el = Math.toRadians(28 + AZAR.nextDouble() * 42);
        dir(az, el, S);
        fin(S, Math.toRadians(25 + AZAR.nextDouble() * 20), Math.toRadians(-150 + AZAR.nextDouble() * 120), E);
        dura = 16 + AZAR.nextInt(16);
        edad = 0;
        suColor = color;
        espera = 1200 + AZAR.nextInt(2400);
        cruzadas++;
    }

    /** La de la prueba: arriba y un poco a la izquierda de donde mira la camara, bajando hacia la derecha. */
    private static void enPrueba(Minecraft mc) {
        Vector3f mira = mc.gameRenderer.getMainCamera().getLookVector();
        double az = Math.atan2(mira.z(), mira.x()), el = Math.asin(Mth.clamp(mira.y(), -1, 1));
        dir(az - Math.toRadians(14), Mth.clamp(el + Math.toRadians(12), Math.toRadians(18), Math.toRadians(70)), S);
        fin(S, Math.toRadians(32), Math.toRadians(-125), E);
        suColor = Math.max(0, color);
    }

    /** La cabeza y la cola cuando ha hecho p (0 a 1) de su camino; devuelve el brillo (entra deprisa y se apaga al final). */
    private static float colocar(float p) {
        slerp(S, E, p, cabeza);
        slerp(S, E, Math.max(0, p - ESTELA), cola);
        float b = Math.min(1, p / 0.1F) * Math.min(1, (1 - p) / 0.28F);
        float d = (p - 0.8F) / 0.07F;
        return b * (1 + 0.5F * (float) Math.exp(-d * d));
    }

    static void dir(double az, double el, Vector3f out) {
        out.set((float) (Math.cos(el) * Math.cos(az)), (float) Math.sin(el), (float) (Math.cos(el) * Math.sin(az)));
    }

    /** El final de un arco que sale de s: en el plano del cielo, el angulo phi (0 de lado, 90 hacia arriba, -90 hacia abajo). */
    static void fin(Vector3f s, double arco, double phi, Vector3f out) {
        Vector3f lado = new Vector3f(0, 1, 0).cross(s);
        if (lado.lengthSquared() < 1e-6F) lado.set(1, 0, 0);
        lado.normalize();
        Vector3f arriba = new Vector3f(s).cross(lado).normalize();
        Vector3f v = lado.mul((float) Math.cos(phi)).add(arriba.mul((float) Math.sin(phi)));
        out.set(s).mul((float) Math.cos(arco)).add(v.mul((float) Math.sin(arco))).normalize();
    }

    static void slerp(Vector3f a, Vector3f b, float t, Vector3f out) {
        float c = Mth.clamp(a.dot(b), -1, 1);
        float om = (float) Math.acos(c);
        if (om < 1e-4F) {
            out.set(a);
            return;
        }
        float so = Mth.sin(om), ka = Mth.sin((1 - t) * om) / so, kb = Mth.sin(t * om) / so;
        out.set(a.x * ka + b.x * kb, a.y * ka + b.y * kb, a.z * ka + b.z * kb).normalize();
    }

    /**
     * Sin shaders ({@link Cielo}, con la mezcla que suma): la estela, una tira que engorda y brilla hacia la cabeza, y el
     * resplandor de la cabeza. {@code visible}: cuanto se ve en ese cielo (de dia, poco).
     */
    static void dibujar(BufferBuilder bb, Matrix4f m, float visible) {
        float b = brillo * visible;
        if (b < 0.004F) return;
        float[] c = COLORES[Mth.clamp(suColor, 0, 2)];
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        final int n = 24;
        Vector3f p0 = new Vector3f(), p1 = new Vector3f(), q0 = new Vector3f(), q1 = new Vector3f(), tg = new Vector3f();
        for (int i = 0; i < n; i++) {
            float s0 = (float) i / n, s1 = (float) (i + 1) / n;
            slerp(cola, cabeza, s0, p0);
            slerp(cola, cabeza, s1, p1);
            tg.set(p1).sub(p0);
            if (tg.lengthSquared() < 1e-12F) continue;
            new Vector3f(p0).cross(tg, q0).normalize();
            new Vector3f(p1).cross(tg, q1).normalize();
            float w0 = 0.05F + 0.40F * s0 * s0, w1 = 0.05F + 0.40F * s1 * s1;
            float a0 = b * (float) Math.pow(s0, 1.6), a1 = b * (float) Math.pow(s1, 1.6);
            bb.vertex(m, p0.x * 100 - q0.x * w0, p0.y * 100 - q0.y * w0, p0.z * 100 - q0.z * w0).color(c[0], c[1], c[2], a0).endVertex();
            bb.vertex(m, p0.x * 100 + q0.x * w0, p0.y * 100 + q0.y * w0, p0.z * 100 + q0.z * w0).color(c[0], c[1], c[2], a0).endVertex();
            bb.vertex(m, p1.x * 100 + q1.x * w1, p1.y * 100 + q1.y * w1, p1.z * 100 + q1.z * w1).color(c[0], c[1], c[2], a1).endVertex();
            bb.vertex(m, p1.x * 100 - q1.x * w1, p1.y * 100 - q1.y * w1, p1.z * 100 - q1.z * w1).color(c[0], c[1], c[2], a1).endVertex();
        }
        // la cabeza: un resplandor redondo, blanco en el centro y del color de la estrella hacia fuera
        Vector3f u = new Vector3f(0, 1, 0).cross(cabeza);
        if (u.lengthSquared() < 1e-6F) u.set(1, 0, 0);
        u.normalize();
        Vector3f v = new Vector3f(cabeza).cross(u).normalize();
        float hx = cabeza.x * 100, hy = cabeza.y * 100, hz = cabeza.z * 100, radio = 1.1F;
        float cr = (1 + c[0]) / 2, cg = (1 + c[1]) / 2, cb = (1 + c[2]) / 2;
        for (int k = 0; k < 12; k++) {
            double a = k * Math.PI * 2 / 12, a2 = (k + 1) * Math.PI * 2 / 12;
            float ox = (float) (Math.cos(a) * u.x + Math.sin(a) * v.x) * radio, oy = (float) (Math.cos(a) * u.y + Math.sin(a) * v.y) * radio,
                    oz = (float) (Math.cos(a) * u.z + Math.sin(a) * v.z) * radio;
            float ox2 = (float) (Math.cos(a2) * u.x + Math.sin(a2) * v.x) * radio, oy2 = (float) (Math.cos(a2) * u.y + Math.sin(a2) * v.y) * radio,
                    oz2 = (float) (Math.cos(a2) * u.z + Math.sin(a2) * v.z) * radio;
            bb.vertex(m, hx, hy, hz).color(cr, cg, cb, Math.min(1, b)).endVertex();
            bb.vertex(m, hx, hy, hz).color(cr, cg, cb, Math.min(1, b)).endVertex();
            bb.vertex(m, hx + ox, hy + oy, hz + oz).color(c[0], c[1], c[2], 0).endVertex();
            bb.vertex(m, hx + ox2, hy + oy2, hz + oz2).color(c[0], c[1], c[2], 0).endVertex();
        }
        BufferUploader.drawWithShader(bb.end());
    }

    /** Para la prueba. */
    public static String estado() {
        return String.format(java.util.Locale.ROOT, "estrellas fugaces: color %d, cruzadas %d, ahora %.2f%s", color, cruzadas, brillo,
                roto ? " (rotas)" : "");
    }
}
