package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import com.darkcraft.mapa.DatosContinente;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.HashMap;
import java.util.Map;

/**
 * Pone alrededor del jugador lo que va por el aire de la region en la que esta cada sitio (parte 9e; ver {@link Aire}): en
 * cada tick unas cuantas tiradas en sitios al azar de alrededor (lo que cae, por encima y solo donde se ve el cielo), segun
 * la region de ese sitio (su bioma), la hora (las luciernagas y los fatuos, de noche; en Vael siempre) y lo que el jugador
 * tenga puesto en "Particulas". Y el viento, que cambia despacio y empuja lo que cae.
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class AireRegiones {
    private AireRegiones() {}

    /** Lo que sale en una region: la particula, cuantas por tick (de media) y cuando (0 siempre, 1 de noche, 2 de dia). */
    private record Que(String particula, float porTick, int cuando, boolean cae) {}

    private static final Map<String, Que[]> REGIONES = new HashMap<>();

    static {
        Que luciernagas = new Que("luciernaga", 0.7F, 1, false);
        REGIONES.put("corazon", new Que[]{new Que("hoja_aurea", 4.0F, 0, true)});
        REGIONES.put("altiplano", new Que[]{new Que("hoja_otono", 1.4F, 0, true), new Que("hoja_aurea", 0.25F, 0, true)});
        REGIONES.put("fragua", new Que[]{new Que("ceniza", 3.0F, 0, true), new Que("brasa", 1.2F, 0, false)});
        // (parte 10h: el Yermo de Arena; sin ceniza: algun grano de arena que vuela, de dia)
        REGIONES.put("yermo", new Que[]{new Que("arena", 0.6F, 2, false)});
        REGIONES.put("paramo", new Que[]{new Que("espora", 2.4F, 0, false)});
        REGIONES.put("vael", new Que[]{new Que("luciernaga_violeta", 1.6F, 0, false)});
        REGIONES.put("cienaga", new Que[]{new Que("fatuo", 0.5F, 1, false), new Que("fatuo", 0.08F, 2, false),
                new Que("luciernaga", 0.9F, 1, false)});
        REGIONES.put("escarcha", new Que[]{new Que("polvo_diamante", 4.0F, 0, false)});
        REGIONES.put("cumbres", new Que[]{new Que("copo", 3.0F, 0, true)});
        REGIONES.put("dientes", new Que[]{new Que("copo", 5.0F, 0, true)});
        // las cuevas de las Simas: brillos de cristal y esporas violetas que relucen
        REGIONES.put("simas", new Que[]{new Que("polvo_diamante", 1.6F, 0, false), new Que("luciernaga_violeta", 0.9F, 0, false)});
        for (String r : new String[]{"prados", "aurelia", "sauceluto", "hondaraiz", "brezales", "ecos"})
            REGIONES.put(r, new Que[]{luciernagas});
    }

    private static double vientoX = 1, vientoZ = 0;

    /** El viento (de -1,5 a 1,5 por eje, mas o menos): lo que empuja a lo que cae. */
    public static double vientoX() {
        return vientoX;
    }

    public static double vientoZ() {
        return vientoZ;
    }

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || mc.isPaused() || !(nivel.effects() instanceof EfectosTierras)) return;
        long t = nivel.getGameTime();
        // el viento: un rumbo que da la vuelta despacio y una fuerza que sube y baja
        double rumbo = 0.8 + 1.7 * Math.sin(t / 5200.0) + 0.6 * Math.sin(t / 1300.0);
        double fuerza = 0.75 + 0.45 * Math.sin(t / 900.0 + 1.3);
        vientoX = Math.cos(rumbo) * fuerza;
        vientoZ = Math.sin(rumbo) * fuerza;
        ParticleStatus ps = mc.options.particles().get();
        float cuantas = ps == ParticleStatus.ALL ? 1.0F : ps == ParticleStatus.DECREASED ? 0.45F : 0.12F;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        RandomSource r = nivel.random;
        boolean noche = nivel.getStarBrightness(1.0F) > 0.12F;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        // unas cuantas tiradas: cada una, un sitio de alrededor y lo de su region
        for (int i = 0; i < 12; i++) {
            double x = cam.x + (r.nextDouble() - 0.5) * 56, z = cam.z + (r.nextDouble() - 0.5) * 56;
            double y = cam.y - 6 + r.nextDouble() * 22;
            p.set(x, y, z);
            if (!nivel.isLoaded(p)) continue;
            Que[] qs = REGIONES.get(region(nivel.getBiome(p)));
            if (qs == null) continue;
            for (Que q : qs) {
                if (q.cuando == 1 && !noche || q.cuando == 2 && noche) continue;
                // de media q.porTick por tick entre las 12 tiradas
                if (r.nextFloat() >= q.porTick * cuantas / 12.0F) continue;
                double py = q.cae ? cam.y + 6 + r.nextDouble() * 14 : y;
                p.set(x, py, z);
                if (!nivel.getBlockState(p).isAir()) continue;
                if (q.cae && !nivel.canSeeSky(p)) continue;
                if (!q.cae && q.particula.startsWith("luciernaga") && py > nivel.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, p.getX(), p.getZ()) + 6)
                    continue;
                nivel.addParticle(Aire.tipo(q.particula), x, py, z, 0, 0, 0);
            }
        }
        // (parte 10l) los arboles aureos pequenos sueltan hojas de oro bajo la copa ("hojas de oro que caen")
        for (double[] co : com.darkcraft.mapa.ArbolesAureos.get().copas()) {
            double dx = co[0] - cam.x, dz = co[2] - cam.z;
            if (dx * dx + dz * dz > 120 * 120 || r.nextFloat() >= 0.8F * cuantas) continue;
            double a = r.nextDouble() * Math.PI * 2, d = co[3] * Math.sqrt(r.nextDouble());
            double x = co[0] + Math.cos(a) * d, z = co[2] + Math.sin(a) * d, y = co[1] - 1 - r.nextDouble() * 5;
            p.set(x, y, z);
            if (!nivel.isLoaded(p) || !nivel.getBlockState(p).isAir()) continue;
            nivel.addParticle(Aire.tipo("hoja_aurea"), x, y, z, 0, 0, 0);
        }
    }

    /** El id de la region del bioma (los de las Tierras Veladas son {@code darkcraft:<region>}). */
    private static String region(Holder<Biome> b) {
        // (parte 10j) el pantano de sangre es del Paramo Carmesi
        return b.unwrapKey().map(k -> k.location().getNamespace().equals(DarkCraftMod.MODID)
                ? ("pantano_sangre".equals(k.location().getPath()) ? "paramo"
                : "cascada".equals(k.location().getPath()) ? "cienaga" : k.location().getPath()) : null).orElse(null);
    }

    /** El id de la region del sitio (su bioma), o null si no es de las Tierras Veladas. */
    public static String regionEn(ClientLevel nivel, BlockPos p) {
        return region(nivel.getBiome(p));
    }

    /** Para la prueba: cuantas regiones tienen algo en el aire. */
    public static int regionesConAire() {
        int n = 0;
        for (DatosContinente.Region r : DatosContinente.REGIONES) if (REGIONES.containsKey(r.id())) n++;
        return n;
    }
}
