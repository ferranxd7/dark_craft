package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Encharcado;
import com.darkcraft.client.Lejania;
import com.darkcraft.mapa.Aire;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * El agua de la cienaga y la lluvia en el agua (parte 9k), en el cliente: las ondas que hace la lluvia al caer en el agua (en
 * los charcos de agua de verdad de la parte 10c) y en el suelo encharcado (ya no lo pone el terreno, pero el bloque sigue);
 * las gotas y las ondas de lo que anda por el suelo encharcado (el chapoteo lo pone su sonido de pasos);
 * y, sin shaders, la niebla a ras de suelo de la cienaga (con shaders la pinta el shader). Segun lo que el jugador tenga
 * puesto en "Particulas".
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class Charcos {
    private Charcos() {}

    /** Las nieblas que puede haber a la vez con todas las particulas (con menos, menos; de 150 a 90 el 30-11-2026: "menos
     *  espesa"). */
    private static final int NIEBLAS = 90;
    private static int anillos, salpicaduras;

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || mc.isPaused() || !(nivel.effects() instanceof EfectosTierras)) return;
        ParticleStatus ps = mc.options.particles().get();
        float cuantas = ps == ParticleStatus.ALL ? 1.0F : ps == ParticleStatus.DECREASED ? 0.45F : 0.12F;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        RandomSource r = nivel.random;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        lluvia(nivel, cam, r, p, cuantas);
        pasos(nivel, cam, r, cuantas);
        if (!Lejania.shadersEnUso()) niebla(nivel, cam, r, p, cuantas);
    }

    /** La lluvia en el agua y en el suelo encharcado: ondas (y, desde la parte 12e, la llovizna de la Ciudad Portuaria). */
    private static void lluvia(ClientLevel nivel, Vec3 cam, RandomSource r, BlockPos.MutableBlockPos p, float cuantas) {
        float lluvia = nivel.getRainLevel(1.0F);
        // (la llovizna del puerto, con su hora propia: las ondas, menos que con la lluvia)
        float llovizna = com.darkcraft.mapa.Tormentas.llovizna(nivel.getGameTime()) * 0.6F;
        if (lluvia < 0.05F && llovizna < 0.05F) return;
        // la mitad desde la parte 10e: la lluvia lleva la mitad de gotas
        int n = Math.round(20 * Math.max(lluvia, llovizna) * cuantas);
        for (int i = 0; i < n; i++) {
            double x = cam.x + (r.nextDouble() - 0.5) * 32, z = cam.z + (r.nextDouble() - 0.5) * 32;
            int ix = (int) Math.floor(x), iz = (int) Math.floor(z);
            int arriba = nivel.getHeight(Heightmap.Types.MOTION_BLOCKING, ix, iz);
            if (Math.abs(arriba - cam.y) > 28) continue;
            p.set(ix, arriba - 1, iz);
            BlockState st = nivel.getBlockState(p);
            double y;
            if (st.getBlock() instanceof Encharcado) y = arriba + 1.0 / 16 + 0.004;
            else {
                FluidState f = st.getFluidState();
                if (!f.is(FluidTags.WATER) || !f.isSource()) continue;
                y = arriba - 1 + f.getHeight(nivel, p) + 0.006;
            }
            p.set(ix, arriba, iz);
            if (!nivel.isRainingAt(p)) {
                // (la llovizna de la Ciudad Portuaria: alli el juego no llueve nunca; con su fuerza)
                if (llovizna < 0.05F || r.nextFloat() > llovizna / Math.max(lluvia, llovizna)
                        || !"puerto".equals(AireRegiones.regionEn(nivel, p))) continue;
            } else if (r.nextFloat() > lluvia / Math.max(lluvia, llovizna)) continue;
            nivel.addParticle(Aire.tipo("anillo"), x, y, z, 0, 0, 0);
            anillos++;
        }
    }

    /** Lo que anda por el suelo encharcado salpica: gotas que saltan y una onda a sus pies (mas cuanto mas deprisa va). */
    private static void pasos(ClientLevel nivel, Vec3 cam, RandomSource r, float cuantas) {
        for (Entity en : nivel.entitiesForRendering()) {
            if (!en.onGround() || en.isSpectator() || en.distanceToSqr(cam) > 32 * 32) continue;
            double dx = en.getX() - en.xo, dz = en.getZ() - en.zo;
            double v = Math.sqrt(dx * dx + dz * dz);
            if (v < 0.02) continue;
            BlockPos pie = BlockPos.containing(en.getX(), en.getY() - 0.2, en.getZ());
            if (!(nivel.getBlockState(pie).getBlock() instanceof Encharcado)) continue;
            if (r.nextFloat() >= Math.min(1.0, v * 2.2) * cuantas) continue;
            double y = pie.getY() + 1 + 1.0 / 16 + 0.004;
            int gotas = 2 + r.nextInt(3);
            for (int k = 0; k < gotas; k++) {
                double a = r.nextDouble() * Math.PI * 2;
                double ox = Math.cos(a) * en.getBbWidth() * 0.4, oz = Math.sin(a) * en.getBbWidth() * 0.4;
                nivel.addParticle(Aire.tipo("espuma"), en.getX() + ox, y + 0.05, en.getZ() + oz,
                        ox * 0.12 + dx * 0.4, -0.04, oz * 0.12 + dz * 0.4);
            }
            nivel.addParticle(Aire.tipo("anillo"), en.getX(), y, en.getZ(), 0.45 + r.nextDouble() * 0.3, 0, 0);
            salpicaduras++;
        }
    }

    /** La niebla a ras de suelo de la cienaga (sin shaders): jirones alrededor, a menos de 2 bloques del suelo. */
    private static void niebla(ClientLevel nivel, Vec3 cam, RandomSource r, BlockPos.MutableBlockPos p, float cuantas) {
        if (cuantas < 0.2F) return;
        // mas de noche y al amanecer que a mediodia
        float dia = 1 - nivel.getStarBrightness(1.0F) * 2;
        int max = Math.round(NIEBLAS * cuantas * (dia > 0.5F ? 0.7F : 1.0F));
        int vivas = ParticulasAire.NieblaBaja.vivas(nivel.getGameTime());
        for (int i = 0; i < 6 && vivas < max; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 6 + r.nextDouble() * 34;
            double x = cam.x + Math.cos(a) * d, z = cam.z + Math.sin(a) * d;
            int ix = (int) Math.floor(x), iz = (int) Math.floor(z);
            int arriba = nivel.getHeight(Heightmap.Types.MOTION_BLOCKING, ix, iz);
            if (arriba > 74 || Math.abs(arriba - cam.y) > 30) continue;
            p.set(ix, arriba, iz);
            if (!nivel.isLoaded(p) || !"cienaga".equals(AireRegiones.regionEn(nivel, p))) continue;
            double y = arriba + 0.5 + r.nextDouble() * 1.2;
            nivel.addParticle(Aire.tipo("niebla_baja"), x, y, z, (r.nextDouble() - 0.5) * 0.01, 0, (r.nextDouble() - 0.5) * 0.01);
            vivas++;
        }
    }

    /** Para la prueba: las ondas y las salpicaduras puestas hasta ahora y las nieblas que hay. */
    public static String estado() {
        return "anillos " + anillos + ", salpicaduras " + salpicaduras + ", nieblas " + ParticulasAire.NieblaBaja.VIVAS.size();
    }
}
