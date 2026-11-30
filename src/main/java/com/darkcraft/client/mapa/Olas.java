package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import com.darkcraft.mapa.Terreno;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Las olas que rompen contra la costa (fase 3, respuesta 15 del formulario de la prision: "olas rompiendo con espuma", y en
 * toda la costa del mapa): en cada tick unas cuantas columnas al azar de alrededor; donde el mar (a su nivel) toca tierra que
 * sube por encima del agua, llega una ola cada pocos segundos (cada trozo de costa a su tiempo: la fase sale del sitio) y al
 * romper salpica espuma hacia arriba y hacia fuera (mas contra los farallones, con bruma) y deja anillos de espuma en el agua.
 * Con lo que el jugador tenga puesto en "Particulas"; se ve con cualquier shader (son particulas).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class Olas {
    private Olas() {}

    private static final int TIRADAS = 200, RADIO = 40;
    private static final int[][] LADOS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    private static int rotas;

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || mc.isPaused() || !(nivel.effects() instanceof EfectosTierras)) return;
        ParticleStatus ps = mc.options.particles().get();
        if (ps == ParticleStatus.MINIMAL) return;
        float cuantas = ps == ParticleStatus.ALL ? 1.0F : 0.45F;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        if (Math.abs(cam.y - Terreno.MAR) > 160) return;
        RandomSource r = nivel.random;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        long t = nivel.getGameTime();
        for (int i = 0; i < TIRADAS; i++) {
            int x = (int) Math.floor(cam.x) + r.nextInt(2 * RADIO + 1) - RADIO;
            int z = (int) Math.floor(cam.z) + r.nextInt(2 * RADIO + 1) - RADIO;
            if (!nivel.hasChunk(x >> 4, z >> 4)) continue;
            int y = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
            // el mar a su nivel (no los rios ni los lagos de arriba)
            if (y > Terreno.MAR + 1 || y < Terreno.MAR - 1) continue;
            if (!nivel.getFluidState(p.set(x, y - 1, z)).is(FluidTags.WATER)) continue;
            for (int[] d : LADOS) {
                int nx = x - d[0], nz = z - d[1];       // la tierra, del otro lado
                int ny = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, nx, nz);
                if (ny <= y || nivel.getFluidState(p.set(nx, ny - 1, nz)).is(FluidTags.WATER)) continue;
                // la ola: cada trozo de costa con su fase; rompe cuando la onda pasa por arriba
                double fase = t * 0.045 + Mth.sin(x * 0.11F) * 2.1 + Mth.cos(z * 0.13F) * 1.7 + (x + z) * 0.021;
                double ola = Math.sin(fase);
                if (ola < 0.72) break;
                rotas++;
                int alto = ny - y;
                float fuerza = (float) ((ola - 0.72) / 0.28) * Math.min(1F, 0.35F + alto / 10F);
                double px = x + 0.5 - d[0] * 0.45, py = y + 0.05, pz = z + 0.5 - d[1] * 0.45;
                // el borbollon de espuma (mas alto contra un farallon)
                int bor = (int) ((1 + 2 * fuerza) * cuantas + r.nextFloat());
                for (int k = 0; k < bor; k++)
                    nivel.addParticle(Aire.tipo("rompiente"), px + (r.nextDouble() - 0.5) * 1.2, py + 0.2 + r.nextDouble() * 0.3,
                            pz + (r.nextDouble() - 0.5) * 1.2, d[0] * (0.02 + 0.05 * r.nextFloat()),
                            0.10 + (0.10 + Math.min(0.25, alto * 0.02)) * fuerza * (0.5 + r.nextFloat()), d[1] * (0.02 + 0.05 * r.nextFloat()));
                // las gotas que salta contra la tierra (hacia arriba y hacia el mar)
                int gotas = (int) ((2 + 5 * fuerza) * cuantas + r.nextFloat());
                for (int k = 0; k < gotas; k++)
                    nivel.addParticle(Aire.tipo("espuma"), px + (r.nextDouble() - 0.5) * 0.9, py + r.nextDouble() * 0.3,
                            pz + (r.nextDouble() - 0.5) * 0.9, d[0] * (0.03 + 0.07 * r.nextFloat()), 0.10 + 0.22 * fuerza * r.nextFloat(),
                            d[1] * (0.03 + 0.07 * r.nextFloat()));
                // contra un farallon, bruma que sube
                if (alto >= 4 && r.nextFloat() < 0.5F * fuerza * cuantas)
                    nivel.addParticle(Aire.tipo("bruma"), px, py + 0.4 + r.nextDouble(), pz, d[0] * 0.02, 0.02, d[1] * 0.02);
                // y anillos de espuma en el agua, que se abren
                if (r.nextFloat() < 0.6F * cuantas)
                    nivel.addParticle(Aire.tipo("anillo"), px + d[0] * (0.5 + r.nextDouble()), y + 0.02,
                            pz + d[1] * (0.5 + r.nextDouble()), 0.5 + 0.7 * r.nextDouble() * (0.5 + fuerza), 0, 0);
                break;
            }
        }
    }

    /** Para la prueba: cuantas olas han roto desde el principio. */
    public static int rotas() {
        return rotas;
    }
}
