package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.client.Lejania;
import com.darkcraft.mapa.DatosContinente;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.math.Axis;
import net.minecraft.Util;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

import java.util.HashMap;
import java.util.Map;
import java.util.SplittableRandom;

/**
 * El cielo pintado de las Tierras Veladas (fase 2, parte 9e; la segunda capa de los cielos, ver PLAN.md): sin shaders, cada
 * region su cielo, como en Elden Ring. Encima del color de cielo y de niebla de cada bioma (la primera capa, la que llega a
 * cualquier shader): un degradado de verdad del horizonte al cenit (con bruma que sube en las regiones brumosas), el
 * resplandor del ocaso hacia el sol, estrellas propias (muchas en las cumbres, pocas con humo), el sol y la luna del tamano y
 * color de cada region (la luna grande y fria de Aurelia, la roja del Paramo), auroras en los Campos de Escarcha y las
 * cumbres, el remolino de nubes rojas del Paramo, el anochecer eterno de Vael y, desde todo el mapa, el arbol aureo: su
 * resplandor y su silueta en el cielo cuando queda mas lejos de lo que se ve (con Distant Horizons, el de verdad de cerca).
 *
 * <p>Las regiones se mezclan alrededor del jugador y se cambia despacio al cruzar. Con un pack de shaders no se pinta (el
 * shader hace su cielo; lo dibujado a mano salia roto): queda la primera capa.</p>
 */
public final class Cielo {
    private Cielo() {}

    private static final ResourceLocation SOL = tex("sol"), LUNA = tex("luna"), RESPLANDOR = tex("resplandor"),
            REMOLINO = tex("remolino"), ARBOL = tex("arbol_lejos");

    private static ResourceLocation tex(String n) {
        return new ResourceLocation(DarkCraftMod.MODID, "textures/environment/" + n + ".png");
    }

    /** La silueta del arbol (lo que dice {@code ProbarTerreno silueta}): de x - 860 a x + 860 y de 489 a 2028 de alto. */
    private static final double ARBOL_X = DatosContinente.ARBOL_X + 0.5, ARBOL_Z = DatosContinente.ARBOL_Z + 0.5,
            ARBOL_MEDIO_ANCHO = 860, ARBOL_ABAJO = 489, ARBOL_ARRIBA = 2028, ARBOL_COPA = 1700;

    /**
     * Lo de cada region: aurora, remolino, anochecer (0 a 1), estrellas (cuantas, 1 normal), bruma (cuanto sube el color del
     * horizonte), el tamano y el color del sol y de la luna.
     */
    private record Region(float aurora, float remolino, float anochecer, float estrellas, float bruma, float sol, int colorSol,
                          float luna, int colorLuna) {}

    private static final Region NORMAL = new Region(0, 0, 0, 1, 0.3F, 1, 0xFFF4D8, 1, 0xF0F2FF);
    private static final Map<String, Region> REGIONES = new HashMap<>();

    static {
        REGIONES.put("prados", new Region(0, 0, 0, 1.0F, 0.25F, 1.1F, 0xFFE2A8, 1.0F, 0xF4F2FF));
        REGIONES.put("hondaraiz", new Region(0, 0, 0, 0.6F, 0.55F, 1.0F, 0xFFF0C8, 1.0F, 0xE8F0E8));
        REGIONES.put("ecos", new Region(0, 0, 0, 0.8F, 0.5F, 0.95F, 0xFFFFF4, 1.0F, 0xF0F0F0));
        REGIONES.put("aurelia", new Region(0, 0, 0, 1.2F, 0.35F, 1.0F, 0xFFF4E0, 2.3F, 0xC8DCFF));
        REGIONES.put("sauceluto", new Region(0, 0, 0, 0.5F, 0.65F, 0.9F, 0xF4F0E8, 1.1F, 0xD8E0E8));
        REGIONES.put("cefiro", new Region(0, 0, 0, 1.0F, 0.35F, 1.0F, 0xFFFFF0, 1.2F, 0xF0F8FF));
        REGIONES.put("altiplano", new Region(0, 0, 0, 1.0F, 0.15F, 1.2F, 0xFFF0C0, 1.0F, 0xFFF4E0));
        REGIONES.put("corazon", new Region(0, 0, 0, 0.8F, 0.2F, 1.3F, 0xFFD878, 1.2F, 0xFFE8B0));
        REGIONES.put("lithar", new Region(0, 0, 0, 1.1F, 0.3F, 0.9F, 0xFFFFFF, 1.0F, 0xF4F8FF));
        REGIONES.put("fragua", new Region(0, 0, 0, 0.2F, 0.85F, 0.9F, 0xFF7848, 1.3F, 0xFF9070));
        // (parte 10h: el Yermo de Arena, "con mucha luz sin pasarse": un sol grande y blanco dorado, la bruma de la calima
        // abajo y, de noche, muchas estrellas)
        REGIONES.put("yermo", new Region(0, 0, 0, 1.5F, 0.55F, 1.35F, 0xFFF2CC, 1.1F, 0xFFF4E4));
        REGIONES.put("ferrogris", new Region(0, 0, 0, 0.8F, 0.45F, 0.95F, 0xF0F0F0, 1.0F, 0xE8ECF0));
        REGIONES.put("cumbres", new Region(0.35F, 0, 0, 1.8F, 0.2F, 0.9F, 0xFFFFFF, 1.1F, 0xF4F8FF));
        REGIONES.put("escarcha", new Region(1.0F, 0, 0, 1.6F, 0.25F, 0.9F, 0xF8FCFF, 1.4F, 0xE0ECFF));
        REGIONES.put("dientes", new Region(0.5F, 0, 0, 2.0F, 0.15F, 0.85F, 0xFFFFFF, 1.2F, 0xF4F8FF));
        REGIONES.put("paramo", new Region(0, 1.0F, 0, 0.5F, 0.45F, 1.1F, 0xFF6848, 1.5F, 0xFF5A48));
        // (parte 12e, 3-12-2026: la Ciudad Portuaria, "nubes gris oscuro de tormenta": cubierto del todo, sin sol, luna ni
        // estrellas, y el gris del horizonte que sube; antes, despejado)
        REGIONES.put("puerto", new Region(0, 0, 0, 0F, 0.5F, 0F, 0xFFFAEC, 0F, 0xF2F6FF));
        REGIONES.put("vael", new Region(0, 0, 1.0F, 1.4F, 0.3F, 0.9F, 0xFFB0C8, 1.9F, 0xE8D8FF));
        REGIONES.put("cienaga", new Region(0, 0, 0, 0.5F, 0.55F, 1.0F, 0xF4F8E0, 1.1F, 0xD8F0D0));
        REGIONES.put("brezales", new Region(0, 0, 0, 0.9F, 0.6F, 0.95F, 0xFFE8F0, 1.1F, 0xF0E8FF));
        REGIONES.put("mar", new Region(0, 0, 0, 1.0F, 0.4F, 1.0F, 0xFFF4E0, 1.1F, 0xF0F4FF));
    }

    /** Las regiones que estan siempre a mediodia, tambien sin shaders (parte 10m, 1-12-2026: el Paramo, "nada de noche"). */
    private static final java.util.Set<String> MEDIODIA = java.util.Set.of("paramo");

    // lo de ahora (mezclado y cambiando despacio) y a lo que va: aurora, remolino, anochecer, estrellas, bruma, sol (tamano,
    // r, g, b), luna (tamano, r, g, b) y lo de siempre a mediodia
    private static final int P = 14;
    private static final float[] ahora = new float[P], objetivo = new float[P];
    private static boolean empezado;
    private static long ultimaMuestra = Long.MIN_VALUE, ultimoMs;
    private static double vista = 256;      // hasta donde se ve el terreno de verdad (con la lejania de DH si dibuja)
    private static long ultimaVista = Long.MIN_VALUE;
    private static boolean roto;

    private static void vector(Region r, float[] v) {
        v[0] = r.aurora;
        v[1] = r.remolino;
        v[2] = r.anochecer;
        v[3] = r.estrellas;
        v[4] = r.bruma;
        v[5] = r.sol;
        v[6] = ((r.colorSol >> 16) & 255) / 255F;
        v[7] = ((r.colorSol >> 8) & 255) / 255F;
        v[8] = (r.colorSol & 255) / 255F;
        v[9] = r.luna;
        v[10] = ((r.colorLuna >> 16) & 255) / 255F;
        v[11] = ((r.colorLuna >> 8) & 255) / 255F;
        v[12] = (r.colorLuna & 255) / 255F;
    }

    /** Las regiones de alrededor (cada 10 ticks): el sitio del jugador cuenta doble que los ocho de alrededor (a 120). */
    private static void muestrear(ClientLevel nivel, Vec3 cam) {
        long t = nivel.getGameTime();
        if (t - ultimaMuestra < 10 && empezado) return;
        ultimaMuestra = t;
        float[] v = new float[P];
        java.util.Arrays.fill(objetivo, 0);
        float suma = 0;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int i = -1; i < 8; i++) {
            double x = cam.x, z = cam.z;
            if (i >= 0) {
                x += Math.cos(i * Math.PI / 4) * 120;
                z += Math.sin(i * Math.PI / 4) * 120;
            }
            p.set(x, cam.y, z);
            String id = nivel.getBiome(p).unwrapKey().map(k -> k.location().getPath()).orElse("");
            id = AireRegiones.deRegion(id);
            vector(REGIONES.getOrDefault(id, NORMAL), v);
            v[13] = MEDIODIA.contains(id) ? 1 : 0;
            float w = i < 0 ? 2 : 1;
            for (int k = 0; k < P; k++) objetivo[k] += v[k] * w;
            suma += w;
        }
        for (int k = 0; k < P; k++) objetivo[k] /= suma;
        if (!empezado) {
            System.arraycopy(objetivo, 0, ahora, 0, P);
            empezado = true;
        }
        if (t - ultimaVista > 100 || ultimaVista == Long.MIN_VALUE) {
            ultimaVista = t;
            double v0 = Minecraft.getInstance().options.getEffectiveRenderDistance() * 16.0;
            if (Lejania.hayDH() && Boolean.TRUE.equals(Lejania.dh("graphics", "renderingEnabled"))) {
                Object r = Lejania.dh("graphics", "chunkRenderDistance");
                if (r instanceof Number n) v0 = Math.max(v0, n.doubleValue() * 16);
            }
            vista = v0;
        }
    }

    /**
     * La hora del cielo (como {@code getTimeOfDay}: 0 mediodia, 0,5 medianoche) movida hacia mediodia con el peso de lo que
     * esta siempre a mediodia alrededor (por el camino corto, como Velo).
     */
    static float horaDelCielo(float real, float mediodia) {
        if (!(mediodia > 0)) return real;
        float d = -real;
        d -= Math.round(d);
        float a = real + d * Math.min(mediodia, 1);
        return a - (float) Math.floor(a);
    }

    /** Lo que se esta ahora siempre a mediodia alrededor de la camara (0 a 1; para {@link Tiempo}). */
    public static float mediodiaAhora() {
        return empezado ? ahora[13] : 0;
    }

    /** El color del cielo a mediodia en el sitio de la camara (el del bioma, a plena luz). */
    static Vec3 colorMediodia(ClientLevel nivel, Vec3 cam) {
        return Vec3.fromRGB24(nivel.getBiome(BlockPos.containing(cam)).value().getSkyColor());
    }

    /** Pinta el cielo; false si no (con shaders, con niebla espesa, dentro de la lava...): entonces lo pinta el juego. */
    public static boolean pintar(ClientLevel nivel, float parcial, PoseStack pose, Camera camara, Matrix4f proyeccion,
                                 boolean nieblaEspesa, Runnable ponerNiebla) {
        if (roto || nieblaEspesa || Lejania.shadersEnUso()) return false;
        FogType fluido = camara.getFluidInCamera();
        if (fluido == FogType.POWDER_SNOW || fluido == FogType.LAVA) return false;
        if (camara.getEntity() instanceof LivingEntity le && (le.hasEffect(MobEffects.BLINDNESS) || le.hasEffect(MobEffects.DARKNESS)))
            return false;
        try {
            dibujar(nivel, parcial, pose, camara, ponerNiebla);
            return true;
        } catch (Throwable t) {
            roto = true;
            DarkCraftMod.LOGGER.error("[cielo] el cielo pintado ha fallado: se pinta el del juego", t);
            RenderSystem.depthMask(true);
            RenderSystem.enableCull();
            RenderSystem.disableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.setShaderColor(1, 1, 1, 1);
            return false;
        }
    }

    private static void dibujar(ClientLevel nivel, float parcial, PoseStack pose, Camera camara, Runnable ponerNiebla) {
        Vec3 cam = camara.getPosition();
        muestrear(nivel, cam);
        long ms = Util.getMillis();
        float k = ultimoMs == 0 ? 1 : (float) (1 - Math.exp(-(ms - ultimoMs) / 2500.0));
        ultimoMs = ms;
        for (int i = 0; i < P; i++) ahora[i] += (objetivo[i] - ahora[i]) * Mth.clamp(k, 0, 1);
        float aurora = ahora[0], remolino = ahora[1], anochecer = ahora[2], nEstrellas = ahora[3], bruma = ahora[4];

        ponerNiebla.run();
        FogRenderer.levelFogColor();
        float[] fog = RenderSystem.getShaderFogColor();
        Vec3 c = nivel.getSkyColor(cam, parcial);
        float lluvia = nivel.getRainLevel(parcial);
        // la hora del cielo: la del mundo o, en lo que esta siempre a mediodia (el Paramo), mediodia (como Velo con los shaders)
        float mediodia = ahora[13];
        float tiempo = horaDelCielo(nivel.getTimeOfDay(parcial), mediodia);
        if (mediodia > 0.001F) c = c.lerp(colorMediodia(nivel, cam), mediodia);
        float dia = Mth.clamp(Mth.cos(tiempo * Mth.TWO_PI) * 2 + 0.5F, 0, 1);
        // (las estrellas, con la cuenta del juego sobre esa hora)
        float brilloEstrellas = Mth.clamp(1.0F - (Mth.cos(tiempo * Mth.TWO_PI) * 2.0F + 0.25F), 0, 1);
        float estrellas = brilloEstrellas * brilloEstrellas * 0.5F * (1 - lluvia);
        // el cenit (el color de cielo del bioma, con la hora y la lluvia) y el horizonte (la niebla)
        float zr = (float) c.x, zg = (float) c.y, zb = (float) c.z, hr = fog[0], hg = fog[1], hb = fog[2];
        if (anochecer > 0.01F) {
            // Vael: siempre anocheciendo (aunque la luz del suelo siga la hora)
            float a = anochecer;
            zr = Mth.lerp(a, zr, 0.17F);
            zg = Mth.lerp(a, zg, 0.10F);
            zb = Mth.lerp(a, zb, 0.32F);
            hr = Mth.lerp(a, hr, 0.66F);
            hg = Mth.lerp(a, hg, 0.36F);
            hb = Mth.lerp(a, hb, 0.44F);
            estrellas = Math.max(estrellas, 0.32F * a * (1 - lluvia));
        }
        float[] ocaso = nivel.effects().getSunriseColor(tiempo, parcial);

        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        FogRenderer.setupNoFog();
        Tesselator tes = Tesselator.getInstance();
        BufferBuilder bb = tes.getBuilder();
        Matrix4f m = pose.last().pose();
        // el sol, en el plano del cielo (como lo pone el juego): para el resplandor del ocaso
        float sa = tiempo * Mth.TWO_PI;
        float solX = -Mth.sin(sa), solY = Mth.cos(sa);

        // 1) la boveda: anillos del horizonte (y un poco por debajo) al cenit
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        RenderSystem.disableBlend();
        // (hasta abajo del todo, parte 10g: mirando hacia abajo en las grietas, por donde no se llega a dibujar el fondo, por
        // debajo de -40 grados se veia el color de la niebla, un circulo blanco; ahora, cada vez mas oscuro: una sima)
        float[] alturas = {-90, -65, -40, -8, 0, 3, 8, 15, 25, 38, 55, 72, 90};
        int lados = 48;
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        float potencia = 0.55F + 1.6F * bruma;
        for (int a = 0; a + 1 < alturas.length; a++)
            for (int s = 0; s < lados; s++)
                for (int q = 0; q < 4; q++) {
                    int ai = a + (q == 1 || q == 2 ? 1 : 0), si = s + (q >= 2 ? 1 : 0);
                    float el = alturas[ai] * Mth.DEG_TO_RAD, az = si * Mth.TWO_PI / lados;
                    float cy = Mth.sin(el), ch = Mth.cos(el), dx = ch * Mth.cos(az), dz = ch * Mth.sin(az);
                    float t = Mth.clamp(cy / 0.55F, 0, 1);
                    t = (float) Math.pow(t, potencia);
                    float r = Mth.lerp(t, hr, zr), g = Mth.lerp(t, hg, zg), b = Mth.lerp(t, hb, zb);
                    if (cy < 0) {
                        float o = Mth.clamp(-cy * 2.5F, 0, 0.55F) + 0.33F * Mth.clamp((-cy - 0.45F) * 2, 0, 1);
                        r *= 1 - o;
                        g *= 1 - o;
                        b *= 1 - o;
                    }
                    if (ocaso != null && cy > -0.15F) {
                        // el resplandor del amanecer y del atardecer, hacia el sol y cerca del horizonte
                        float hacia = Math.max(0, dx * Math.signum(solX)), bajo = 1 - Mth.clamp(cy / 0.5F, 0, 1);
                        float f = ocaso[3] * hacia * hacia * bajo * bajo;
                        r = Mth.lerp(f, r, ocaso[0]);
                        g = Mth.lerp(f, g, ocaso[1]);
                        b = Mth.lerp(f, b, ocaso[2]);
                    }
                    bb.vertex(m, dx * 100, cy * 100, dz * 100).color(r, g, b, 1).endVertex();
                }
        BufferUploader.drawWithShader(bb.end());

        RenderSystem.enableBlend();
        RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE,
                GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ZERO);

        // 2) el remolino del Paramo: nubes rojas que giran sobre la cabeza (de dia oscurecen, de noche relucen un poco)
        if (remolino > 0.02F) {
            RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
            pose.pushPose();
            pose.mulPose(Axis.YP.rotation((nivel.getGameTime() + parcial) * 0.0009F));
            Matrix4f mr = pose.last().pose();
            RenderSystem.setShader(GameRenderer::getPositionTexShader);
            RenderSystem.setShaderTexture(0, REMOLINO);
            float br = 0.55F + 0.45F * dia;
            RenderSystem.setShaderColor(br, br * 0.9F, br * 0.9F, Math.min(1, remolino) * (0.55F + 0.35F * (1 - lluvia)));
            cuadro(bb, mr, 0, 55, 0, 150);
            pose.popPose();
            RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE,
                    GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ZERO);
        }

        // 3) las estrellas y las auroras (giran con el cielo las estrellas; las auroras, quietas)
        if (estrellas * nEstrellas > 0.005F) estrellas(bb, pose, tiempo, Math.min(1, estrellas * nEstrellas * 1.6F), nEstrellas);
        if (aurora > 0.02F && estrellas > 0.03F) aurora(bb, m, nivel.getGameTime() + parcial, aurora * Mth.clamp(estrellas * 2.2F, 0, 1));
        // las estrellas fugaces (parte 10e: los Prados, la nieve y Vael; de dia se ven poco)
        EstrellasFugaces.dibujar(bb, m, Math.max(Math.min(1, estrellas * 1.6F), 0.3F) * (1 - 0.6F * lluvia));

        // 4) el sol (con su resplandor) y la luna; por debajo del horizonte no se pintan (parte 10g: mirando hacia abajo en la
        // Grieta de Nevermar, por donde no llega a dibujarse el fondo, se veia el sol de la noche)
        float claro = 1 - lluvia;
        float solArriba = Mth.clamp((solY + 0.07F) / 0.09F, 0, 1), lunaArriba = Mth.clamp((0.07F - solY) / 0.09F, 0, 1);
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-90.0F));
        pose.mulPose(Axis.XP.rotationDegrees(tiempo * 360.0F));
        Matrix4f ms2 = pose.last().pose();
        RenderSystem.setShader(GameRenderer::getPositionTexShader);
        RenderSystem.setShaderTexture(0, RESPLANDOR);
        RenderSystem.setShaderColor(ahora[6], ahora[7] * 0.95F, ahora[8] * 0.85F, 0.28F * claro * solArriba);
        cuadroArriba(bb, ms2, 100, 95 * ahora[5]);
        RenderSystem.setShaderTexture(0, SOL);
        RenderSystem.setShaderColor(ahora[6], ahora[7], ahora[8], claro * solArriba);
        cuadroArriba(bb, ms2, 100, 34 * ahora[5]);
        RenderSystem.setShaderTexture(0, LUNA);
        RenderSystem.setShaderColor(ahora[10], ahora[11], ahora[12], claro * lunaArriba);
        int fase = nivel.getMoonPhase(), u = fase % 4, v = fase / 4 % 2;
        float tam = 22 * ahora[9];
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        bb.vertex(ms2, -tam, -100, tam).uv((u + 1) / 4F, (v + 1) / 2F).endVertex();
        bb.vertex(ms2, tam, -100, tam).uv(u / 4F, (v + 1) / 2F).endVertex();
        bb.vertex(ms2, tam, -100, -tam).uv(u / 4F, v / 2F).endVertex();
        bb.vertex(ms2, -tam, -100, -tam).uv((u + 1) / 4F, v / 2F).endVertex();
        BufferUploader.drawWithShader(bb.end());
        pose.popPose();

        // 5) el arbol aureo: su resplandor siempre y su silueta cuando queda mas lejos de lo que se ve
        arbol(bb, m, cam, dia, claro, hr, hg, hb);

        RenderSystem.setShaderColor(1, 1, 1, 1);
        RenderSystem.disableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        ponerNiebla.run();
    }

    /** Un cuadro horizontal de lado 2 * medio a la altura y, centrado en (x, z). */
    private static void cuadro(BufferBuilder bb, Matrix4f m, float x, float y, float z, float medio) {
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        bb.vertex(m, x - medio, y, z - medio).uv(0, 0).endVertex();
        bb.vertex(m, x + medio, y, z - medio).uv(1, 0).endVertex();
        bb.vertex(m, x + medio, y, z + medio).uv(1, 1).endVertex();
        bb.vertex(m, x - medio, y, z + medio).uv(0, 1).endVertex();
        BufferUploader.drawWithShader(bb.end());
    }

    private static void cuadroArriba(BufferBuilder bb, Matrix4f m, float y, float medio) {
        cuadro(bb, m, 0, y, 0, medio);
    }

    // ------------------------------------------------------------------ las estrellas

    private static float[] estrellas;

    private static void estrellas(BufferBuilder bb, PoseStack pose, float tiempo, float brillo, float cuantas) {
        if (estrellas == null) {
            // 2.400 estrellas al azar en la esfera: direccion, tamano, color y brillo
            SplittableRandom r = new SplittableRandom(20261128L);
            estrellas = new float[2400 * 7];
            for (int i = 0; i < 2400; i++) {
                double u = r.nextDouble() * 2 - 1, a = r.nextDouble() * Math.PI * 2, s = Math.sqrt(1 - u * u);
                float tono = (float) r.nextDouble(), luz = (float) Math.pow(r.nextDouble(), 2.2);
                estrellas[i * 7] = (float) (s * Math.cos(a));
                estrellas[i * 7 + 1] = (float) u;
                estrellas[i * 7 + 2] = (float) (s * Math.sin(a));
                estrellas[i * 7 + 3] = 0.12F + 0.28F * luz;
                estrellas[i * 7 + 4] = tono < 0.15F ? 0.75F : tono > 0.85F ? 1.0F : 0.92F;
                estrellas[i * 7 + 5] = tono < 0.15F ? 0.85F : tono > 0.85F ? 0.9F : 0.95F;
                estrellas[i * 7 + 6] = 0.35F + 0.65F * luz;
            }
        }
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(-90.0F));
        pose.mulPose(Axis.XP.rotationDegrees(tiempo * 360.0F));
        Matrix4f m = pose.last().pose();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        int n = (int) Math.min(2400, 1100 * cuantas);
        for (int i = 0; i < n; i++) {
            float x = estrellas[i * 7], y = estrellas[i * 7 + 1], z = estrellas[i * 7 + 2], t = estrellas[i * 7 + 3];
            float r = estrellas[i * 7 + 4], g = estrellas[i * 7 + 5], b = 1.0F, a = estrellas[i * 7 + 6] * brillo;
            // dos ejes perpendiculares a la direccion
            float ux, uy, uz;
            if (Math.abs(y) < 0.9F) {
                ux = z;
                uy = 0;
                uz = -x;
            } else {
                ux = 0;
                uy = -z;
                uz = y;
            }
            float l = Mth.sqrt(ux * ux + uy * uy + uz * uz);
            ux *= t / l;
            uy *= t / l;
            uz *= t / l;
            float vx = y * uz - z * uy, vy = z * ux - x * uz, vz = x * uy - y * ux;
            float cx = x * 100, cy = y * 100, cz = z * 100;
            bb.vertex(m, cx - ux - vx, cy - uy - vy, cz - uz - vz).color(r, g, b, a).endVertex();
            bb.vertex(m, cx + ux - vx, cy + uy - vy, cz + uz - vz).color(r, g, b, a).endVertex();
            bb.vertex(m, cx + ux + vx, cy + uy + vy, cz + uz + vz).color(r, g, b, a).endVertex();
            bb.vertex(m, cx - ux + vx, cy - uy + vy, cz - uz + vz).color(r, g, b, a).endVertex();
        }
        BufferUploader.drawWithShader(bb.end());
        pose.popPose();
    }

    // ------------------------------------------------------------------ las auroras

    private static void aurora(BufferBuilder bb, Matrix4f m, float t, float fuerza) {
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        float[][] bandas = {{0.35F, 1.9F, 0}, {2.4F, 1.7F, 1.7F}, {4.3F, 1.5F, 3.1F}};
        int pasos = 36;
        for (float[] bd : bandas) {
            for (int i = 0; i < pasos; i++)
                for (int q = 0; q < 4; q++) {
                    int j = i + (q == 1 || q == 2 ? 1 : 0);
                    boolean arriba = q >= 2;
                    float s = (float) j / pasos, az = bd[0] + (s - 0.5F) * bd[1];
                    float ola = Mth.sin(az * 5 + t * 0.011F + bd[2]) * 0.5F + Mth.sin(az * 11 - t * 0.017F) * 0.25F;
                    float base = (14 + 5 * ola) * Mth.DEG_TO_RAD, alto = base + (22 + 10 * Mth.sin(az * 3 + t * 0.006F + bd[2])) * Mth.DEG_TO_RAD;
                    float el = arriba ? alto : base;
                    float bordes = Mth.sin(s * Mth.PI);
                    float a = fuerza * bordes * (0.45F + 0.35F * (Mth.sin(az * 9 + t * 0.02F + bd[2] * 2) * 0.5F + 0.5F));
                    float r = arriba ? 0.55F : 0.15F, g = arriba ? 0.25F : 1.0F, b = arriba ? 0.95F : 0.55F;
                    float ch = Mth.cos(el);
                    bb.vertex(m, ch * Mth.cos(az) * 100, Mth.sin(el) * 100, ch * Mth.sin(az) * 100)
                            .color(r, g, b, arriba ? 0 : a).endVertex();
                }
        }
        BufferUploader.drawWithShader(bb.end());
    }

    // ------------------------------------------------------------------ el arbol aureo

    private static void arbol(BufferBuilder bb, Matrix4f m, Vec3 cam, float dia, float claro, float hr, float hg, float hb) {
        double dx = ARBOL_X - cam.x, dz = ARBOL_Z - cam.z, d = Math.sqrt(dx * dx + dz * dz);
        if (d < 300) return;
        float fx = (float) (dx / d), fz = (float) (dz / d), rx = -fz, rz = fx;
        // el resplandor de la copa: de dia flojo, de noche se ve de lejos
        float copa = (float) Math.atan2(ARBOL_COPA - cam.y, d), radio = (float) Math.atan2(900, d);
        float halo = (0.16F + 0.42F * (1 - dia)) * Mth.clamp((float) (d - 300) / 900F, 0, 1);
        RenderSystem.setShader(GameRenderer::getPositionTexShader);
        RenderSystem.setShaderTexture(0, RESPLANDOR);
        RenderSystem.setShaderColor(1.0F, 0.80F, 0.38F, halo);
        float R = 95, ce = Mth.cos(copa), se = Mth.sin(copa), tr = (float) Math.tan(Math.min(radio * 1.9F, 1.2F)) * R;
        float px = fx * ce * R, py = se * R, pz = fz * ce * R;
        // un cuadro perpendicular a la mirada hacia el arbol
        float ux = -fx * se, uy = ce, uz = -fz * se;
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        bb.vertex(m, px - rx * tr - ux * tr, py - uy * tr, pz - rz * tr - uz * tr).uv(0, 1).endVertex();
        bb.vertex(m, px + rx * tr - ux * tr, py - uy * tr, pz + rz * tr - uz * tr).uv(1, 1).endVertex();
        bb.vertex(m, px + rx * tr + ux * tr, py + uy * tr, pz + rz * tr + uz * tr).uv(1, 0).endVertex();
        bb.vertex(m, px - rx * tr + ux * tr, py + uy * tr, pz - rz * tr + uz * tr).uv(0, 0).endVertex();
        BufferUploader.drawWithShader(bb.end());

        // la silueta: entra cuando el arbol de verdad deja de verse
        float silueta = Mth.clamp((float) ((d - vista * 0.75) / (vista * 0.2)), 0, 1);
        if (silueta <= 0.01F) return;
        float lado = (float) (ARBOL_MEDIO_ANCHO / d) * R;
        float abajo = (float) ((ARBOL_ABAJO - cam.y) / d) * R, arriba = (float) ((ARBOL_ARRIBA - cam.y) / d) * R;
        float cx = fx * R, cz = fz * R;
        RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        RenderSystem.setShaderTexture(0, ARBOL);
        // de dia con su color; de noche oscuro pero con el oro que reluce
        float luz = 0.35F + 0.65F * dia;
        RenderSystem.setShaderColor(luz, luz * 0.97F, luz * 0.9F, silueta);
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        bb.vertex(m, cx - rx * lado, abajo, cz - rz * lado).uv(0, 1).endVertex();
        bb.vertex(m, cx + rx * lado, abajo, cz + rz * lado).uv(1, 1).endVertex();
        bb.vertex(m, cx + rx * lado, arriba, cz + rz * lado).uv(1, 0).endVertex();
        bb.vertex(m, cx - rx * lado, arriba, cz - rz * lado).uv(0, 0).endVertex();
        BufferUploader.drawWithShader(bb.end());
        // la bruma de la distancia: se le suma el color del horizonte (de lejos se aclara y se funde con el cielo)
        float bruma = (float) Mth.clamp((d - 2500) / 14000, 0, 0.65);
        if (bruma > 0.01F) {
            RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
            RenderSystem.setShaderColor(hr, hg, hb, bruma * silueta);
            bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
            bb.vertex(m, cx - rx * lado, abajo, cz - rz * lado).uv(0, 1).endVertex();
            bb.vertex(m, cx + rx * lado, abajo, cz + rz * lado).uv(1, 1).endVertex();
            bb.vertex(m, cx + rx * lado, arriba, cz + rz * lado).uv(1, 0).endVertex();
            bb.vertex(m, cx - rx * lado, arriba, cz - rz * lado).uv(0, 0).endVertex();
            BufferUploader.drawWithShader(bb.end());
        }
    }
}
