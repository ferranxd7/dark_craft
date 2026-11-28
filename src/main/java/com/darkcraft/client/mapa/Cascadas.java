package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * La bruma y la espuma de las cascadas (parte 9h): en cada tick unas cuantas columnas al azar de alrededor; donde el agua de
 * arriba queda dos o mas bloques por encima del agua de al lado (un salto del rio: asi bajan las cascadas por la pared, y
 * tambien el agua que cae), al pie del salto sale bruma (mas cuanto mas alto) y salpica espuma hacia fuera. Con lo que el
 * jugador tenga puesto en "Particulas". Se ve con cualquier shader (son particulas).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class Cascadas {
    private Cascadas() {}

    private static final int TIRADAS = 48, RADIO = 40;
    private static final int[][] LADOS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    private static int saltos;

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
        RandomSource r = nivel.random;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int i = 0; i < TIRADAS; i++) {
            int x = (int) Math.floor(cam.x) + r.nextInt(2 * RADIO + 1) - RADIO;
            int z = (int) Math.floor(cam.z) + r.nextInt(2 * RADIO + 1) - RADIO;
            if (!nivel.hasChunk(x >> 4, z >> 4)) continue;
            int y = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
            if (Math.abs(y - cam.y) > 64) continue;
            if (!nivel.getFluidState(p.set(x, y - 1, z)).is(FluidTags.WATER)) continue;
            for (int[] d : LADOS) {
                int nx = x + d[0], nz = z + d[1];
                int ny = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, nx, nz);
                int salto = y - ny;
                if (salto < 2 || !nivel.getFluidState(p.set(nx, ny - 1, nz)).is(FluidTags.WATER)) continue;
                saltos++;
                // al pie del salto: bruma (mas cuanto mas alto cae) y espuma que salpica hacia fuera
                double px = nx + 0.5, py = ny + 0.1, pz = nz + 0.5;
                float fuerza = Math.min(1, salto / 6.0F);
                if (r.nextFloat() < (0.35F + 0.65F * fuerza) * cuantas)
                    nivel.addParticle(Aire.tipo("bruma"), px + (r.nextDouble() - 0.5), py + r.nextDouble() * 0.6,
                            pz + (r.nextDouble() - 0.5), d[0] * 0.02, 0, d[1] * 0.02);
                int gotas = (int) ((1 + 3 * fuerza) * cuantas + r.nextFloat());
                for (int k = 0; k < gotas; k++)
                    nivel.addParticle(Aire.tipo("espuma"), px + (r.nextDouble() - 0.5) * 0.8, py + 0.1,
                            pz + (r.nextDouble() - 0.5) * 0.8, d[0] * (0.06 + 0.08 * fuerza), 0.05 * fuerza, d[1] * (0.06 + 0.08 * fuerza));
                break;
            }
        }
    }

    /** Para la prueba: cuantos saltos de agua ha encontrado desde el principio. */
    public static int saltos() {
        return saltos;
    }
}
