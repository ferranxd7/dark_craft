package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * La tormenta de arena del Yermo de Ceniza (30-11-2026: "como una tormenta de arena pero que no sea muy densa, en la region
 * del desierto, y que cambie con 200 bloques como las demas regiones"). Lo fuerte que es alrededor de la camara: lo del
 * Yermo entre el sitio de la camara (cuenta doble) y ocho sitios a 100 bloques, asi entra poco a poco en unos 200 bloques;
 * cambia despacio y con rachas. Con eso: los granos y las rachas de polvo que vuelan con el viento a ras de suelo (solo
 * donde el sitio es del Yermo: el borde tambien se nota en las particulas), la tormenta en Luz Áurea (por Velo,
 * {@code velo_datos_c.y}: {@link CieloVelo}) y, sin shaders, la niebla del juego mas espesa ({@link Tiempo}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class TormentaArena {
    private TormentaArena() {}

    private static float fuerza, objetivo;
    private static long ultimaMuestra = Long.MIN_VALUE;
    private static int granos;

    /** Lo fuerte que es la tormenta donde esta la camara (0 fuera del Yermo; dentro, de 0,6 a 1 con las rachas). */
    public static float fuerza() {
        return fuerza;
    }

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || !(nivel.effects() instanceof EfectosTierras)) {
            fuerza = objetivo = 0;
            ultimaMuestra = Long.MIN_VALUE;
            return;
        }
        if (mc.isPaused()) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        long t = nivel.getGameTime();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        if (ultimaMuestra == Long.MIN_VALUE || t - ultimaMuestra >= 10 || t < ultimaMuestra) {
            boolean primera = ultimaMuestra == Long.MIN_VALUE;
            ultimaMuestra = t;
            float suma = 0;
            for (int i = -1; i < 8; i++) {
                double x = cam.x, z = cam.z;
                if (i >= 0) {
                    x += Math.cos(i * Math.PI / 4) * 100;
                    z += Math.sin(i * Math.PI / 4) * 100;
                }
                p.set(x, Math.min(cam.y, 300), z);
                if ("yermo".equals(AireRegiones.regionEn(nivel, p))) suma += i < 0 ? 2 : 1;
            }
            objetivo = suma / 10F;
            if (primera) fuerza = objetivo;
        }
        // despacio (unos 4 segundos) y con rachas
        float racha = (float) (0.8 + 0.2 * Math.sin(t / 140.0) * Math.sin(t / 53.0 + 1.1));
        fuerza += (objetivo * racha - fuerza) * 0.025F;
        if (fuerza < 0.01F) return;
        // los granos y las rachas de polvo, a ras de suelo, donde el sitio es del Yermo
        ParticleStatus ps = mc.options.particles().get();
        float cuantas = ps == ParticleStatus.ALL ? 1.0F : ps == ParticleStatus.DECREASED ? 0.45F : 0.12F;
        RandomSource r = nivel.random;
        int n = Math.round(16 * fuerza * cuantas);
        for (int i = 0; i < n; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 2 + r.nextDouble() * 34;
            // algo hacia barlovento: lo que viene hacia la camara
            double x = cam.x + Math.cos(a) * d - AireRegiones.vientoX() * 8, z = cam.z + Math.sin(a) * d - AireRegiones.vientoZ() * 8;
            int ix = Mth.floor(x), iz = Mth.floor(z);
            p.set(ix, Mth.floor(cam.y), iz);
            if (!nivel.isLoaded(p)) continue;
            int suelo = nivel.getHeight(Heightmap.Types.MOTION_BLOCKING, ix, iz);
            if (Math.abs(suelo - cam.y) > 24) continue;
            p.setY(suelo);
            if (!"yermo".equals(AireRegiones.regionEn(nivel, p))) continue;
            double y = suelo + 0.15 + Math.pow(r.nextDouble(), 2) * 5.5;
            nivel.addParticle(Aire.tipo("arena"), x, y, z, 0, 0, 0);
            granos++;
        }
    }

    /** Para la prueba: lo fuerte que es y los granos puestos hasta ahora. */
    public static String estado() {
        return String.format(java.util.Locale.ROOT, "arena %.2f, granos %d", fuerza, granos);
    }
}
