package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Tormentas;
import com.darkcraft.client.Lejania;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Vector3f;

import java.util.IdentityHashMap;
import java.util.Map;

/**
 * El tiempo de cada region (parte 9g; ver PLAN.md, "Los cielos de cada region"):
 * <ul>
 * <li><b>Lo que cae</b> ({@link #pintar}, desde {@link EfectosTierras#renderSnowAndRain}): en vez de la lluvia del juego, la
 * de cada region, columna a columna como la del juego (asi la ven tambien los shaders: Oculus le pone su programa de la
 * lluvia): lluvia, llovizna (Sauceluto, los Brezales, la Cienaga y, desde la parte 12e, la Ciudad Portuaria: la mitad del rato,
 * con su hora propia, {@link Tormentas#llovizna}), la lluvia roja del Paramo, nieve, ventisca (Nevermar y
 * los Dientes), el polvo de las tormentas secas (el Yermo siempre que hay tormenta o lluvia; las Gargantas, con tormenta) y
 * la ceniza de Fragua. Inclinado con el viento ({@link AireRegiones#vientoX}).</li>
 * <li><b>La niebla</b> ({@link #niebla}, sin shaders): mas espesa en la Cienaga, Hondaraiz, los Brezales, Vael y Sauceluto,
 * y con la lluvia, la ventisca o el polvo.</li>
 * <li><b>La luz</b> ({@link #luz}, desde {@link EfectosTierras#adjustLightmapColors}, sin shaders): la luz del cielo tenida
 * en cada region (violeta en Vael, roja en el Paramo y en Fragua, verdosa en la Cienaga, fria en la nieve) y, de noche, la
 * luz dorada del arbol en el Corazon Aureo.</li>
 * <li><b>La hora del cielo</b> (parte 12f, sin shaders; con ellos la pone Velo): la de cada region, la misma que con Luz Áurea
 * ({@link CielosRegion}: la tarde dorada de los Prados, la manana de Hondaraiz, el mediodia del Paramo, la noche azul de la
 * nieve, el anochecer de Vael...; las demas, la del reloj), mezclada alrededor como el cielo: el cielo pintado
 * ({@link Cielo}), la luz ({@link #luz}) y el color de la niebla ({@link #colorNiebla}) van con ella.</li>
 * </ul>
 * Si algo falla, la lluvia del juego ({@code roto}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class Tiempo {
    private Tiempo() {}

    /**
     * Lo que cae: su textura, cuanto baja (bloques por tick), cuanto lo tumba el viento (bloques de lado por bloque de alto),
     * cuanto lo arrastra de lado (la textura, por el viento), cuanto se ve, si brilla como la nieve, hasta donde se ve
     * (bloques; la mitad con graficos rapidos) y cuanto espesa la niebla con todo (1 nada).
     */
    private record Tipo(int n, ResourceLocation tex, float baja, float inclina, float lado, float alfa, boolean claro, int radio,
                        float niebla) {}

    private static ResourceLocation tex(String n) {
        return new ResourceLocation(DarkCraftMod.MODID, "textures/environment/" + n + ".png");
    }

    private static final Tipo LLUVIA = new Tipo(0, tex("lluvia"), 0.62F, 0.10F, 0.0F, 1.0F, false, 10, 0.85F);
    private static final Tipo LLOVIZNA = new Tipo(1, tex("llovizna"), 0.30F, 0.30F, 0.0F, 0.75F, false, 10, 0.7F);
    private static final Tipo ROJA = new Tipo(2, tex("lluvia_roja"), 0.58F, 0.10F, 0.0F, 1.0F, false, 10, 0.75F);
    private static final Tipo NIEVE = new Tipo(3, tex("nieve"), 0.05F, 0.25F, 0.02F, 1.0F, true, 10, 0.7F);
    private static final Tipo VENTISCA = new Tipo(4, tex("ventisca"), 0.24F, 1.1F, 0.06F, 1.0F, true, 14, 0.32F);
    private static final Tipo POLVO = new Tipo(5, tex("polvo"), 0.02F, 0.0F, 0.32F, 0.8F, false, 14, 0.3F);
    private static final Tipo CENIZA = new Tipo(6, tex("ceniza"), 0.045F, 0.3F, 0.03F, 0.9F, false, 12, 0.55F);
    private static final Tipo[] TIPOS = {LLUVIA, LLOVIZNA, ROJA, NIEVE, VENTISCA, POLVO, CENIZA};
    private static final int R = 14;     // el radio mas grande

    /** Lo que cae alli (null: nada), segun lo que hace el tiempo en ese sitio (lluvia o nieve), la region y la tormenta. */
    private static Tipo tipo(String region, Biome.Precipitation pr, boolean tormenta) {
        if (pr == Biome.Precipitation.RAIN) return switch (region) {
            case "sauceluto", "brezales", "cienaga" -> LLOVIZNA;
            case "paramo" -> ROJA;
            default -> LLUVIA;
        };
        if (pr == Biome.Precipitation.SNOW) return switch (region) {
            case "cumbres", "dientes" -> VENTISCA;
            default -> NIEVE;
        };
        return switch (region) {
            // (parte 10h: en el Yermo de Arena, el polvo solo con la tormenta de arena, que va a ratos)
            case "yermo" -> TormentaArena.rato() > 0.3F ? POLVO : null;
            // (parte 12e: en la Ciudad Portuaria, la llovizna fina la mitad del rato, con su hora propia: no la lluvia del juego)
            case "puerto" -> llovizna > 0.003F ? LLOVIZNA : null;
            case "fragua" -> CENIZA;
            default -> null;
        };
    }

    // ------------------------------------------------------------------ las regiones

    private static final Map<Biome, String> REGION = new IdentityHashMap<>();
    private static ClientLevel nivelDeLasRegiones;

    /** El id de la region del bioma ("" si no es de las Tierras Veladas); por identidad (el mismo objeto Biome siempre). */
    private static String region(ClientLevel nivel, Holder<Biome> h) {
        if (nivel != nivelDeLasRegiones) {
            REGION.clear();
            nivelDeLasRegiones = nivel;
        }
        Biome b = h.value();
        String r = REGION.get(b);
        if (r == null) {
            r = h.unwrapKey().map(k -> k.location().getNamespace().equals(DarkCraftMod.MODID) ? k.location().getPath() : "")
                    .orElse("");
            // (el pantano de sangre es del Paramo, el aire de las cascadas de Morvos de la cienaga y el mar de delante de la
            // Ciudad Portuaria de la ciudad)
            r = AireRegiones.deRegion(r);
            REGION.put(b, r);
        }
        return r;
    }

    // ------------------------------------------------------------------ lo que cae

    private static boolean roto;
    private static final Tipo[] columnas = new Tipo[(2 * R + 1) * (2 * R + 1)];
    private static final int[] suelos = new int[columnas.length];
    /** Si lo que cae en la columna es la llovizna de la Ciudad Portuaria (con su fuerza, no la de la lluvia del juego). */
    private static final boolean[] delPuerto = new boolean[columnas.length];
    private static int cx0 = Integer.MIN_VALUE, cy0, cz0, ticks0 = Integer.MIN_VALUE;
    private static boolean tormenta0, llovizna0;
    /** (parte 12e) La llovizna de la Ciudad Portuaria ahora (0 a 1). */
    private static float llovizna;

    /** Pinta lo que cae; false si no (entonces, la lluvia del juego). */
    public static boolean pintar(ClientLevel nivel, int ticks, float parcial, LightTexture luz, double cx, double cy, double cz) {
        if (roto) return false;
        BufferBuilder bb = Tesselator.getInstance().getBuilder();
        try {
            dibujar(nivel, ticks, parcial, luz, cx, cy, cz);
            return true;
        } catch (Throwable t) {
            roto = true;
            DarkCraftMod.LOGGER.error("[tiempo] lo que cae en cada region ha fallado; se queda la lluvia del juego", t);
            try {
                if (bb.building()) bb.end().release();
            } catch (Throwable ignorar) {
                // nada
            }
            return false;
        }
    }

    private static void dibujar(ClientLevel nivel, int ticks, float parcial, LightTexture luz, double cx, double cy, double cz) {
        float lluvia = nivel.getRainLevel(parcial);
        llovizna = Tormentas.llovizna(nivel.getGameTime() + parcial);
        if (lluvia <= 0 && llovizna <= 0.003F) return;
        boolean tormenta = nivel.getThunderLevel(parcial) > 0.5F;
        boolean llov = llovizna > 0.003F;
        int ix = Mth.floor(cx), iy = Mth.floor(cy), iz = Mth.floor(cz);
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        int lado = 2 * R + 1;
        // lo de cada columna (se vuelve a mirar al moverse de bloque o cada 4 ticks)
        if (ix != cx0 || iy != cy0 || iz != cz0 || ticks - ticks0 >= 4 || ticks < ticks0 || tormenta != tormenta0
                || llov != llovizna0) {
            cx0 = ix;
            cy0 = iy;
            cz0 = iz;
            ticks0 = ticks;
            tormenta0 = tormenta;
            llovizna0 = llov;
            for (int dz = -R; dz <= R; dz++)
                for (int dx = -R; dx <= R; dx++) {
                    int i = (dz + R) * lado + dx + R, x = ix + dx, z = iz + dz;
                    p.set(x, iy, z);
                    Holder<Biome> h = nivel.getBiome(p);
                    String reg = region(nivel, h);
                    int suelo = nivel.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
                    p.set(x, Math.max(iy - R, suelo), z);
                    Biome.Precipitation pr = h.value().getPrecipitationAt(p);
                    Tipo t = tipo(reg, pr, tormenta);
                    columnas[i] = t;
                    suelos[i] = suelo;
                    delPuerto[i] = t != null && pr == Biome.Precipitation.NONE && "puerto".equals(reg);
                }
        }
        boolean[] hay = new boolean[TIPOS.length];
        for (Tipo t : columnas) if (t != null) hay[t.n] = true;
        boolean alguno = false;
        for (boolean b : hay) alguno |= b;
        if (!alguno) return;

        boolean rapidos = !Minecraft.useFancyGraphics();
        double tiempo = (ticks & 0xFFFFF) + parcial;
        float vx = (float) AireRegiones.vientoX(), vz = (float) AireRegiones.vientoZ();
        Tesselator tes = Tesselator.getInstance();
        BufferBuilder bb = tes.getBuilder();
        luz.turnOnLightLayer();
        RenderSystem.disableCull();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(Minecraft.useShaderTransparency());
        RenderSystem.setShader(GameRenderer::getParticleShader);
        for (Tipo t : TIPOS) {
            if (!hay[t.n]) continue;
            int r = rapidos ? Math.max(4, t.radio / 2) : t.radio;
            RenderSystem.setShaderTexture(0, t.tex);
            bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.PARTICLE);
            float sx = vx * t.inclina, sz = vz * t.inclina;
            for (int dz = -r; dz <= r; dz++)
                for (int dx = -r; dx <= r; dx++) {
                    int i = (dz + R) * lado + dx + R;
                    if (columnas[i] != t) continue;
                    int x = ix + dx, z = iz + dz, suelo = suelos[i];
                    // el polvo va pegado al suelo (hasta 4 por encima de los ojos: si no, mirando arriba era un techo)
                    int y0 = Math.max(iy - r, suelo), y1 = Math.max(iy + (t == POLVO ? 4 : r), suelo);
                    if (y0 >= y1) continue;
                    double bx = x + 0.5 - cx, bz = z + 0.5 - cz;
                    double d = Math.sqrt(bx * bx + bz * bz);
                    float f = (float) d / r;
                    float alfa = ((1 - f * f) * 0.5F + 0.5F) * (delPuerto[i] ? llovizna : lluvia) * t.alfa;
                    // el polvo, casi nada en las columnas de al lado (de cerca cada columna tapa medio cielo: era un techo)
                    if (t == POLVO) alfa *= Mth.clamp(((float) d - 1.5F) / 4.5F, 0.12F, 1F);
                    if (alfa <= 0.004F) continue;
                    // de cara a la camara (como la del juego): medio bloque a cada lado
                    float ax, az;
                    if (d < 1e-3) {
                        ax = 1;
                        az = 0;
                    } else {
                        ax = (float) (-bz / d);
                        az = (float) (bx / d);
                    }
                    float hx = ax * 0.5F, hz = az * 0.5F;
                    long s = (long) x * x * 3121L + x * 45238971L ^ (long) z * z * 418711L + z * 13761L;
                    s = s * 0x9E3779B97F4A7C15L;
                    float a1 = ((s >>> 40) & 0xFFFF) / 65536F, a2 = ((s >>> 20) & 0xFFFF) / 65536F;
                    // cae: la textura baja (un cuarto de textura por bloque) y el viento la arrastra de lado
                    double v = -(tiempo * t.baja * (0.85 + 0.3 * a1)) * 0.25 + a1 * 3;
                    v -= Math.floor(v);
                    double u = tiempo * (vx * ax + vz * az) * t.lado * (0.8 + 0.4 * a2) + a2;
                    u -= Math.floor(u);
                    // la luz de donde cae (la nieve, mas clara: como la del juego)
                    p.set(x, Math.max(suelo, iy), z);
                    int l = LevelRenderer.getLightColor(nivel, p);
                    if (t.claro) {
                        int cielo = (l >> 16) & 0xFFFF, bloque = l & 0xFFFF;
                        l = ((cielo * 3 + 240) / 4) << 16 | ((bloque * 3 + 240) / 4);
                    }
                    // tumbado con el viento: arriba se va hacia donde sopla (contando desde la altura de los ojos)
                    double ya = y1 - cy, yb = y0 - cy;
                    double tx = bx + sx * ya, tz = bz + sz * ya, px = bx + sx * yb, pz = bz + sz * yb;
                    float va = (float) (-y1 * 0.25 + v), vb = (float) (-y0 * 0.25 + v);
                    float u0 = (float) u, u1 = (float) u + 1;
                    bb.vertex(tx - hx, ya, tz - hz).uv(u0, va).color(1F, 1F, 1F, alfa).uv2(l).endVertex();
                    bb.vertex(tx + hx, ya, tz + hz).uv(u1, va).color(1F, 1F, 1F, alfa).uv2(l).endVertex();
                    bb.vertex(px + hx, yb, pz + hz).uv(u1, vb).color(1F, 1F, 1F, alfa).uv2(l).endVertex();
                    bb.vertex(px - hx, yb, pz - hz).uv(u0, vb).color(1F, 1F, 1F, alfa).uv2(l).endVertex();
                }
            tes.end();
        }
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        luz.turnOffLightLayer();
    }

    // ------------------------------------------------------------------ la niebla y la luz de cada region

    /** Lo espesa que es la niebla de cada region (1 la del juego; 0,5: hasta la mitad de lo que se ve; la cienaga, de 0,45 a
     *  0,7 el 30-11-2026: "menos espesa"). */
    private static float nieblaDe(String r) {
        return switch (r) {
            case "cienaga" -> 0.7F;
            // el mar (30-11-2026: "niebla espesa siempre sobre el mar"; con la lejania de DH, NieblaDH la pasa a la suya: asi
            // el mar acaba en la niebla y no en la raya del final)
            case "mar" -> 0.6F;
            case "brezales" -> 0.62F;
            case "hondaraiz" -> 0.72F;
            case "vael" -> 0.8F;
            case "sauceluto" -> 0.85F;
            // (parte 10h: la calima del Yermo de Arena, que se note: lo de lejos se pierde en una bruma dorada)
            case "yermo" -> 0.78F;
            default -> 1F;
        };
    }

    /**
     * El tinte de la luz del cielo de cada region (r, g, b) y la luz de noche (cuanto de la luz dorada del arbol).
     */
    private static float[] luzDe(String r) {
        return switch (r) {
            case "vael" -> new float[]{0.80F, 0.72F, 1.0F, 0};
            // (parte 12f: los Prados, la luz calida de la tarde dorada)
            case "prados" -> new float[]{1.06F, 1.0F, 0.86F, 0};
            // (parte 10m, 1-12-2026: "la luz roja mucho menos intensa"; "nada de noche": desde la parte 12f, con la hora del
            // cielo de cada region, CielosRegion)
            case "paramo" -> new float[]{1.04F, 0.95F, 0.91F, 0};
            case "fragua" -> new float[]{1.06F, 0.86F, 0.74F, 0};
            case "cienaga" -> new float[]{0.98F, 1.0F, 0.93F, 0};
            case "hondaraiz" -> new float[]{0.93F, 1.0F, 0.9F, 0};
            case "escarcha", "cumbres", "dientes" -> new float[]{0.92F, 0.98F, 1.08F, 0};
            case "corazon" -> new float[]{1.05F, 1.0F, 0.86F, 1};
            case "altiplano" -> new float[]{1.04F, 0.99F, 0.9F, 0.25F};
            // (parte 10h: el Yermo de Arena, con mucha luz y calida)
            case "yermo" -> new float[]{1.12F, 1.05F, 0.9F, 0};
            // (parte 12e, 3-12-2026: la Ciudad Portuaria, "nubes gris oscuro de tormenta": la luz apagada y fria de un dia
            // cubierto; antes, la de un dia de sol)
            case "puerto" -> new float[]{0.84F, 0.87F, 0.93F, 0};
            default -> new float[]{1, 1, 1, 0};
        };
    }

    // lo de ahora (cambia despacio): la niebla y el tinte (r, g, b, luz de noche)
    private static float niebla = 1, nieblaObjetivo = 1;
    private static final float[] tinte = {1, 1, 1, 0}, tinteObjetivo = {1, 1, 1, 0};
    private static boolean empezado;
    // (parte 12f) la hora del cielo de alrededor: el vector de la hora fija (coseno y seno, con lo que pesan las regiones de
    // hora fija), lo minimo de la luz y, de la hora fija, la luz del cielo (como getSkyDarken, con la lluvia)
    private static float horaX, horaZ, horaPeso, luzMinima;
    private static final float[] horaObjetivo = new float[4];
    private static float oscuroHora = 1;
    private static long ultimaHora = Long.MIN_VALUE;

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || !(nivel.effects() instanceof EfectosTierras)) {
            empezado = false;
            return;
        }
        if (mc.isPaused()) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        BlockPos p = BlockPos.containing(cam);
        Holder<Biome> h = nivel.getBiome(p);
        String reg = region(nivel, h);
        float lluvia = nivel.getRainLevel(1.0F);
        boolean tormenta = nivel.getThunderLevel(1.0F) > 0.5F;
        llovizna = Tormentas.llovizna(nivel.getGameTime());
        Tipo t = lluvia > 0 || llovizna > 0.003F ? tipo(reg, h.value().getPrecipitationAt(p), tormenta) : null;
        // (parte 12e: en la Ciudad Portuaria, "sin niebla": tampoco con la llovizna)
        nieblaObjetivo = nieblaDe(reg) * (t == null || "puerto".equals(reg) ? 1 : Mth.lerp(lluvia, 1, t.niebla))
                // la tormenta de arena del Yermo (30-11-2026): la niebla algo mas espesa ("que no sea muy densa")
                * (1 - 0.35F * TormentaArena.fuerza());
        float[] l = luzDe(reg);
        java.util.Arrays.fill(tinteObjetivo, 0);
        System.arraycopy(l, 0, tinteObjetivo, 0, l.length);
        // la isla de Carcava, con el cielo bastante mas oscuro (30-11-2026): sin shaders, la luz del cielo tambien (hasta la
        // parte 12f, tambien los Prados; desde entonces, su tarde dorada)
        float osc = "mar".equals(reg) ? CieloVelo.isla(cam.x, cam.z) : 0F;
        for (int k = 0; k < 3; k++) tinteObjetivo[k] *= 1 - 0.2F * osc;
        // (parte 12f) la hora del cielo de alrededor (cada 10 ticks)
        horaDeAlrededor(nivel, cam);
        if (!empezado) {
            niebla = nieblaObjetivo;
            System.arraycopy(tinteObjetivo, 0, tinte, 0, tinte.length);
            horaX = horaObjetivo[0];
            horaZ = horaObjetivo[1];
            horaPeso = horaObjetivo[2];
            luzMinima = horaObjetivo[3];
            empezado = true;
        }
        // unos tres segundos para cambiar
        niebla += (nieblaObjetivo - niebla) * 0.02F;
        for (int k = 0; k < tinte.length; k++) tinte[k] += (tinteObjetivo[k] - tinte[k]) * 0.02F;
        horaX += (horaObjetivo[0] - horaX) * 0.03F;
        horaZ += (horaObjetivo[1] - horaZ) * 0.03F;
        horaPeso += (horaObjetivo[2] - horaPeso) * 0.03F;
        luzMinima += (horaObjetivo[3] - luzMinima) * 0.03F;
        // la luz del cielo a la hora fija (como getSkyDarken del juego, con la lluvia), y lo minimo de la region
        float hf = horaFija();
        float f = Float.isNaN(hf) ? 1 : Mth.clamp(Mth.cos(hf * Mth.TWO_PI) * 2 + 0.2F, 0, 1);
        f *= 1 - nivel.getRainLevel(1.0F) * 5 / 16F;
        f *= 1 - nivel.getThunderLevel(1.0F) * 5 / 16F;
        oscuroHora = Math.max(f * 0.8F + 0.2F, luzMinima);
    }

    /**
     * La hora del cielo de alrededor (parte 12f; cada 10 ticks): el sitio de la camara (cuenta doble) y ocho a 120 bloques, como
     * {@link Cielo}; cada region con su hora ({@link CielosRegion#horaDe}: las de la del reloj no tiran) y su luz minima. Lo de
     * un chunk que el cliente no tiene no cuenta.
     */
    private static void horaDeAlrededor(ClientLevel nivel, Vec3 cam) {
        long t = nivel.getGameTime();
        if (t - ultimaHora < 10 && ultimaHora != Long.MIN_VALUE && empezado) return;
        ultimaHora = t;
        float x = 0, z = 0, fija = 0, minima = 0, suma = 0;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int i = -1; i < 8; i++) {
            double px = cam.x, pz = cam.z;
            if (i >= 0) {
                px += Math.cos(i * Math.PI / 4) * 120;
                pz += Math.sin(i * Math.PI / 4) * 120;
            }
            p.set(px, cam.y, pz);
            String id = region(nivel, nivel.getBiome(p));
            if (!CielosRegion.conocida(id)) continue;
            float w = i < 0 ? 2 : 1;
            suma += w;
            float h = CielosRegion.horaDe(id);
            if (!Float.isNaN(h)) {
                x += (float) Math.cos(h * Math.PI * 2) * w;
                z += (float) Math.sin(h * Math.PI * 2) * w;
                fija += w;
            }
            minima += CielosRegion.luzMinimaDe(id) * w;
        }
        if (suma <= 0) return;
        horaObjetivo[0] = x / suma;
        horaObjetivo[1] = z / suma;
        horaObjetivo[2] = fija / suma;
        horaObjetivo[3] = minima / suma;
    }

    /** La hora fija del cielo de alrededor (como getTimeOfDay; NaN si ninguna): sin shaders (parte 12f). */
    public static float horaFija() {
        if (!empezado || horaPeso < 0.001F || horaX * horaX + horaZ * horaZ < 1e-8F) return Float.NaN;
        float a = (float) (Math.atan2(horaZ, horaX) / (Math.PI * 2));
        return a - (float) Math.floor(a);
    }

    /** Lo que pesa la hora fija alrededor (0: la del reloj; 1: la fija). */
    public static float pesoHora() {
        return Float.isNaN(horaFija()) ? 0 : Mth.clamp(horaPeso, 0, 1);
    }

    /**
     * La hora del cielo (sin shaders; parte 12f): la del reloj movida hacia la fija de alrededor con su peso, por el camino corto
     * (como Velo con los shaders).
     */
    public static float horaCielo(float real) {
        float hf = horaFija(), w = pesoHora();
        if (Float.isNaN(hf) || w <= 0) return real;
        float d = hf - real;
        d -= Math.round(d);
        float a = real + d * w;
        return a - (float) Math.floor(a);
    }

    /** La niebla de cada region (sin shaders: con ellos manda la suya); la del juego dentro del agua, ciego, etc. */
    @SubscribeEvent
    public static void niebla(ViewportEvent.RenderFog e) {
        if (e.getMode() != FogRenderer.FogMode.FOG_TERRAIN || e.getType() != FogType.NONE) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || !(mc.level.effects() instanceof EfectosTierras) || !empezado || niebla > 0.995F) return;
        if (Lejania.shadersEnUso()) return;
        Entity ent = e.getCamera().getEntity();
        if (ent instanceof LivingEntity le && (le.hasEffect(MobEffects.BLINDNESS) || le.hasEffect(MobEffects.DARKNESS))) return;
        float lejos = e.getFarPlaneDistance(), cerca = e.getNearPlaneDistance();
        float lejos2 = lejos * niebla;
        float cerca2 = Math.min(cerca, lejos2 * Mth.lerp(Mth.clamp((1 - niebla) * 3, 0, 1), 1F, 0.12F));
        e.setFarPlaneDistance(lejos2);
        e.setNearPlaneDistance(cerca2);
        e.setCanceled(true);
    }

    /**
     * El tinte de la luz (cada pixel del mapa de luces: {@code cielo} es la luz del cielo de ese pixel, 0 a 1, y
     * {@code oscuro} lo de dia que es, 0,2 de noche a 1 a mediodia): solo la parte que viene del cielo; de noche, en el
     * Corazon Aureo, la luz dorada del arbol.
     */
    public static void luz(float oscuro, float cielo, int pixelCielo, Vector3f c) {
        if (!empezado) return;
        float ph = pesoHora();
        if (ph > 0.005F) {
            // (parte 12f; la 10m lo hacia solo con el mediodia del Paramo) la hora del cielo de la region: la luz del cielo de
            // este pixel, la de esa hora (el juego le ha sumado cielo * (0,65 oscuro + 0,35; lo mismo; 1) con cielo = brillo *
            // (0,95 oscuro + 0,05), y le quita el 4 %; a esa hora, lo mismo con su oscuro)
            float ot = oscuroHora;
            float f1 = oscuro * 0.95F + 0.05F, f1t = ot * 0.95F + 0.05F;
            float brillo = f1 > 1e-4F ? cielo / f1 : 0, cieloT = brillo * f1t;
            float base = 0.65F * oscuro + 0.35F, baseT = 0.65F * ot + 0.35F, k = 0.96F * ph;
            c.x += (cieloT * baseT - cielo * base) * k;
            c.y += (cieloT * baseT - cielo * base) * k;
            c.z += (cieloT - cielo) * k;
            cielo = Mth.lerp(ph, cielo, cieloT);
            oscuro = Mth.lerp(ph, oscuro, ot);
        }
        float tr = tinte[0], tg = tinte[1], tb = tinte[2], noche = tinte[3];
        if (Math.abs(tr - 1) + Math.abs(tg - 1) + Math.abs(tb - 1) + noche < 0.005F) return;
        // cuanto de este pixel es luz del cielo (el juego le suma cielo * (0,65 oscuro + 0,35; lo mismo; 1))
        float total = c.x + c.y + c.z;
        float delCielo = total <= 1e-4F ? 0 : Mth.clamp(cielo * (1.3F * oscuro + 1.7F) / total, 0, 1);
        c.x *= Mth.lerp(delCielo, 1, tr);
        c.y *= Mth.lerp(delCielo, 1, tg);
        c.z *= Mth.lerp(delCielo, 1, tb);
        if (noche > 0) {
            float n = Mth.clamp((0.75F - oscuro) / 0.55F, 0, 1) * noche * pixelCielo / 15F;
            c.x += 0.16F * n;
            c.y += 0.12F * n;
            c.z += 0.04F * n;
        }
    }

    /**
     * El color de la niebla (y del horizonte del cielo pintado) a la hora del cielo de la region (parte 12f; la 10m lo hacia
     * con el mediodia del Paramo): el que pondria el juego a esa hora (sin shaders; con ellos manda la suya).
     */
    @SubscribeEvent
    public static void colorNiebla(ViewportEvent.ComputeFogColor e) {
        float ph = empezado ? pesoHora() : 0;
        if (ph < 0.005F) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || !(nivel.effects() instanceof EfectosTierras) || Lejania.shadersEnUso()) return;
        if (e.getCamera().getFluidInCamera() != FogType.NONE) return;
        float[] n = colorNieblaEnHora(nivel, e.getCamera().getPosition(), horaFija(), (float) e.getPartialTick());
        e.setRed(Mth.lerp(ph, e.getRed(), n[0]));
        e.setGreen(Mth.lerp(ph, e.getGreen(), n[1]));
        e.setBlue(Mth.lerp(ph, e.getBlue(), n[2]));
    }

    /** Lo claro del cielo a una hora como lo cuenta el juego (0 de noche, 1 de dia), con lo minimo de la region (sin shaders). */
    static float brilloCielo(float hora) {
        float b = Mth.clamp(Mth.cos(hora * Mth.TWO_PI) * 2 + 0.5F, 0, 1);
        // (con la luz minima de la noche azul y de Vael, el cielo y la niebla algo mas claros: noche de luna)
        return Math.max(b, Mth.clamp((luzMinima - 0.2F) / 0.8F, 0, 1) * 0.35F);
    }

    /**
     * El color del cielo del bioma de la camara a una hora (como {@code ClientLevel.getSkyColor}: el del bioma por lo claro de
     * esa hora, y la lluvia y la tormenta lo agrisan).
     */
    static Vec3 colorCieloEnHora(ClientLevel nivel, Vec3 cam, float hora, float parcial) {
        Vec3 c = Vec3.fromRGB24(nivel.getBiome(BlockPos.containing(cam)).value().getSkyColor()).scale(brilloCielo(hora));
        float r = (float) c.x, g = (float) c.y, b = (float) c.z;
        float ll = nivel.getRainLevel(parcial);
        if (ll > 0) {
            float gris = (r * 0.3F + g * 0.59F + b * 0.11F) * 0.6F, k = 1 - ll * 0.75F;
            r = r * k + gris * (1 - k);
            g = g * k + gris * (1 - k);
            b = b * k + gris * (1 - k);
        }
        float tr = nivel.getThunderLevel(parcial);
        if (tr > 0) {
            float gris = (r * 0.3F + g * 0.59F + b * 0.11F) * 0.2F, k = 1 - tr * 0.75F;
            r = r * k + gris * (1 - k);
            g = g * k + gris * (1 - k);
            b = b * k + gris * (1 - k);
        }
        return new Vec3(r, g, b);
    }

    /**
     * El color de la niebla a una hora (como {@code FogRenderer.setupColor} sin el ocaso: la niebla del bioma por lo claro de
     * esa hora, con algo del cielo segun lo que se ve, y la lluvia y la tormenta la oscurecen).
     */
    static float[] colorNieblaEnHora(ClientLevel nivel, Vec3 cam, float hora, float parcial) {
        float brillo = brilloCielo(hora);
        Vec3 n = nivel.effects().getBrightnessDependentFogColor(
                Vec3.fromRGB24(nivel.getBiome(BlockPos.containing(cam)).value().getFogColor()), brillo);
        Vec3 c = colorCieloEnHora(nivel, cam, hora, parcial);
        float vista = Minecraft.getInstance().options.getEffectiveRenderDistance();
        float k = 1 - (float) Math.pow(0.25F + 0.75F * vista / 32F, 0.25);
        float r = (float) (n.x + (c.x - n.x) * k), g = (float) (n.y + (c.y - n.y) * k), b = (float) (n.z + (c.z - n.z) * k);
        float ll = nivel.getRainLevel(parcial);
        if (ll > 0) {
            r *= 1 - ll * 0.5F;
            g *= 1 - ll * 0.5F;
            b *= 1 - ll * 0.4F;
        }
        float tr = nivel.getThunderLevel(parcial);
        if (tr > 0) {
            r *= 1 - tr * 0.5F;
            g *= 1 - tr * 0.5F;
            b *= 1 - tr * 0.5F;
        }
        return new float[]{r, g, b};
    }

    /** Lo espesa que es ahora la niebla de la region (1 la de siempre); para la lejania de DH ({@link NieblaDH}). */
    public static float nieblaAhora() {
        return empezado && !Lejania.shadersEnUso() ? niebla : 1;
    }

    /** Para la prueba: lo que cae en el sitio de la camara y lo de ahora (niebla y tinte). */
    public static String estado() {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null) return "sin mundo";
        BlockPos p = BlockPos.containing(mc.gameRenderer.getMainCamera().getPosition());
        Holder<Biome> h = nivel.getBiome(p);
        String reg = region(nivel, h);
        Tipo t = tipo(reg, h.value().getPrecipitationAt(p), nivel.getThunderLevel(1.0F) > 0.5F);
        return String.format(java.util.Locale.ROOT, "%s: %s, lluvia %.2f, tormenta %.2f, llovizna del puerto %.2f, niebla %.2f, "
                        + "tinte %.2f/%.2f/%.2f/%.2f, hora del cielo %.3f (fija %.3f, peso %.2f, luz %.2f)%s",
                reg, t == null ? "nada" : t.tex.getPath().replace("textures/environment/", "").replace(".png", ""),
                nivel.getRainLevel(1.0F), nivel.getThunderLevel(1.0F), llovizna, niebla, tinte[0], tinte[1], tinte[2], tinte[3],
                horaCielo(nivel.getTimeOfDay(1.0F)), horaFija(), pesoHora(), oscuroHora, roto ? " (ROTO)" : "");
    }
}
