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
        // (parte 10o) las gaviotas de la Ciudad Portuaria (de dia): sobre el mar de delante, el puerto y lo alto de los acantilados
        gaviotas(nivel, cam, r, noche, cuantas);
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

    private static final double[] FRENTE = new double[6];
    private static int gaviotasPuestas;

    /**
     * Las gaviotas (parte 10o, respuesta 44): hasta 14 alrededor de la camara (menos con menos particulas), de dia, lejos de ella
     * (de 75 a 155: las de cerca son las de verdad, las de la parte 11h, {@code fauna/Gaviota}; estas llenan el cielo de lejos)
     * y sobre el mar de delante de la costa (hasta 260 del frente; desde la parte 12d, nunca sobre la ciudad ni lo alto de los
     * acantilados), de 10 a 70 por encima del agua.
     */
    private static void gaviotas(ClientLevel nivel, Vec3 cam, RandomSource r, boolean noche, float cuantas) {
        if (noche || cam.x < 9200 || cam.z < -7000 || cam.z > -1900) return;
        int max = Math.round(14 * cuantas);
        if (ParticulasAire.Gaviota.vivas(nivel.getGameTime()) >= max || r.nextFloat() > 0.25F) return;
        double a = r.nextDouble() * Math.PI * 2, d = 75 + r.nextDouble() * 80;
        double x = cam.x + Math.cos(a) * d, z = cam.z + Math.sin(a) * d;
        // (parte 12d: las gaviotas, solo sobre el mar de delante de la costa, nunca sobre la ciudad: a 80 o mas del frente, asi su
        // circulo —hasta 68 de ancho, y el viento lo mueve un poco— no llega a tierra)
        if (!com.darkcraft.mapa.Puerto.frente(x, z, 300, FRENTE) || FRENTE[0] > -80) return;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        p.set(x, cam.y, z);
        if (!nivel.isLoaded(p) || !"puerto".equals(region(nivel.getBiome(p)))) return;
        int suelo = nivel.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, (int) Math.floor(x), (int) Math.floor(z));
        double y = Math.max(suelo, com.darkcraft.mapa.Terreno.MAR) + 10 + r.nextDouble() * 60;
        p.set(x, y, z);
        if (!nivel.getBlockState(p).isAir()) return;
        nivel.addAlwaysVisibleParticle(Aire.tipo("gaviota"), true, x, y, z, 0, 0, 0);
        gaviotasPuestas++;
    }

    /** Para la prueba: las gaviotas puestas y las que vuelan ahora. */
    public static String gaviotas() {
        return "gaviotas puestas " + gaviotasPuestas + ", volando " + ParticulasAire.Gaviota.VIVAS.size();
    }

    /** El id de la region del bioma (los de las Tierras Veladas son {@code darkcraft:<region>}). */
    private static String region(Holder<Biome> b) {
        return b.unwrapKey().map(k -> k.location().getNamespace().equals(DarkCraftMod.MODID) ? deRegion(k.location().getPath())
                : null).orElse(null);
    }

    /**
     * La region de un bioma de las Tierras Veladas que no es una region (para el cielo, el aire y el tiempo): el pantano de
     * sangre es del Paramo Carmesi (parte 10j), el aire de las cascadas de Morvos de la cienaga (parte 10n) y el mar de delante
     * de la Ciudad Portuaria, la bahia y su mar, de la ciudad (parte 10o).
     */
    public static String deRegion(String bioma) {
        return switch (bioma) {
            case "pantano_sangre" -> "paramo";
            case "cascada" -> "cienaga";
            case "bahia", "altamar", "cascada_puerto" -> "puerto";
            default -> bioma;
        };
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
