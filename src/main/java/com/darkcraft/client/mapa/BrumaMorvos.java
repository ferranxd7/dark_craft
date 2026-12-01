package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import com.darkcraft.mapa.DatosContinente;
import com.darkcraft.mapa.Morvos;
import com.darkcraft.mapa.Puerto;
import com.darkcraft.mapa.Terreno;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * La Cienaga de Morvos amurallada en el cliente (parte 10n):
 * <ul>
 * <li>la bruma en lo alto de los muros y de los pilares (respuesta 11: "niebla en lo alto"; 17: "niebla suave"), sin shaders
 * (con Luz Aurea la pone el shader): jirones enormes tendidos sobre las cimas de mas de 180 de alto, a menos de 320 bloques;</li>
 * <li>las cascadas que caen de las paredes ({@link Morvos#CASCADAS}): al pie, bruma que sube y espuma que salpica; por la
 * caida, algun jiron de rocio; y el ruido del agua, mas grave cuanto mas alta es (con cualquier shader).</li>
 * </ul>
 * Desde la parte 10o, tambien las cascadas de la Ciudad Portuaria ({@link Puerto#CASCADAS}: respuesta 38, "agua que cae
 * animada y sonido de agua") y la del Rio de Hiel (ancha: la bruma y la espuma por todo su ancho y el ruido mas fuerte).
 * Con lo que el jugador tenga puesto en "Particulas".
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class BrumaMorvos {
    private BrumaMorvos() {}

    private static final int MAX_BRUMAS = 46;
    private static final double LEJOS = 320;
    private static int cascadasVistas, sonidos;
    private static long ultimoSonido;

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || mc.isPaused() || !(nivel.effects() instanceof EfectosTierras)) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        // lejos de la cienaga (su caja: de 3.500 a 11.500 y de 2.000 a 10.500) y de la Ciudad Portuaria, nada
        boolean cienaga = !(cam.x < 3000 || cam.x > 12000 || cam.z < 1500 || cam.z > 11000);
        boolean puerto = cam.x > 9200 && cam.x < 12400 && cam.z > -7000 && cam.z < -1900;
        if (!cienaga && !puerto) return;
        int[][] tabla = cienaga ? Morvos.CASCADAS : cascadasPuerto();
        ParticleStatus ps = mc.options.particles().get();
        RandomSource r = nivel.random;
        if (ps != ParticleStatus.MINIMAL) {
            float cuantas = ps == ParticleStatus.ALL ? 1.0F : 0.5F;
            if (cienaga && !com.darkcraft.client.Lejania.shadersEnUso()) bruma(nivel, cam, r, cuantas);
            cascadas(nivel, cam, r, cuantas, tabla);
        }
        sonido(mc, nivel, cam, r, tabla);
    }

    private static int[][] puertoYRio;

    /**
     * Las cascadas de la Ciudad Portuaria y, al final, la del Rio de Hiel (como las otras: la primera columna del agua, hacia
     * la pared, la y de arriba, la de la poza, el lado y el ancho; la busca una vez en el terreno: las columnas que caen).
     */
    static int[][] cascadasPuerto() {
        if (puertoYRio == null) {
            int[][] t = java.util.Arrays.copyOf(Puerto.CASCADAS, Puerto.CASCADAS.length + 1);
            int[] rio = Puerto.cascadaRio(Terreno.get());
            t[t.length - 1] = rio != null ? rio : Puerto.CASCADAS[0];
            puertoYRio = t;
        }
        return puertoYRio;
    }

    /** Los jirones de bruma en lo alto (unos cuantos por tick, hasta el maximo). */
    private static void bruma(ClientLevel nivel, Vec3 cam, RandomSource r, float cuantas) {
        int max = Math.round(MAX_BRUMAS * cuantas);
        int vivas = ParticulasAire.BrumaAlta.vivas(nivel.getGameTime());
        Terreno T = Terreno.get();
        for (int i = 0; i < 3 && vivas < max; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 20 + r.nextDouble() * LEJOS;
            double x = cam.x + Math.cos(a) * d, z = cam.z + Math.sin(a) * d;
            int reg = T.region(x, z, null, false);
            if (!"cienaga".equals(DatosContinente.REGIONES[reg].id())) continue;
            double alto = T.altura(x, z);
            if (alto < Terreno.MAR + 120) continue;
            double y = alto + 3 + r.nextDouble() * 26;
            nivel.addAlwaysVisibleParticle(Aire.tipo("bruma_alta"), true, x, y, z, (r.nextDouble() - 0.5) * 0.02, 0,
                    (r.nextDouble() - 0.5) * 0.02);
            vivas++;
        }
    }

    /** Las cascadas de cerca: bruma y espuma al pie y algo de rocio por la caida (por todo su ancho). */
    private static void cascadas(ClientLevel nivel, Vec3 cam, RandomSource r, float cuantas, int[][] tabla) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int[] c : tabla) {
            double dx = c[0] + 0.5 - cam.x, dz = c[1] + 0.5 - cam.z;
            double d = Math.sqrt(dx * dx + dz * dz);
            if (d > 160 + c[7]) continue;
            // las anchas (la del rio), mas: una tirada por cada cuatro columnas
            int veces = Math.max(1, c[7] / 4);
            for (int v = 0; v < veces; v++) cascada(nivel, r, cuantas, c, d, p);
        }
    }

    private static void cascada(ClientLevel nivel, RandomSource r, float cuantas, int[] c, double d, BlockPos.MutableBlockPos p) {
        // (en un mundo de antes de la parte 10n no esta: que haya agua a media caida)
        int pie = c[5] == Morvos.SIN_POZA ? Terreno.MAR : c[5] + 1;
        p.set(c[0], (pie + c[4]) / 2, c[1]);
        if (!nivel.isLoaded(p) || !nivel.getFluidState(p).is(FluidTags.WATER)) return;
        cascadasVistas++;
        // hacia fuera de la pared; un sitio al azar de lo ancho del agua
        double fx = -c[2], fz = -c[3];
        int k0 = r.nextInt(Math.max(1, c[7]));
        double px = c[0] + 0.5 - c[3] * c[6] * k0, pz = c[1] + 0.5 + c[2] * c[6] * k0, py = pie;
        boolean lejos = d > 30;
        // al pie: bruma que sube (mas cuanto mas cerca) y espuma que salpica hacia fuera
        int brumas = (int) ((d < 60 ? 3 : 1) * cuantas + r.nextFloat());
        for (int k = 0; k < brumas; k++)
            nivel.addAlwaysVisibleParticle(Aire.tipo("bruma"), lejos, px + fx * 1.2 + (r.nextDouble() - 0.5) * 3, py + r.nextDouble() * 2,
                    pz + fz * 1.2 + (r.nextDouble() - 0.5) * 3, fx * 0.04 + (r.nextDouble() - 0.5) * 0.03, 0.03 + r.nextDouble() * 0.03,
                    fz * 0.04 + (r.nextDouble() - 0.5) * 0.03);
        if (d < 50) {
            int gotas = (int) (4 * cuantas + r.nextFloat());
            for (int k = 0; k < gotas; k++)
                nivel.addParticle(Aire.tipo("espuma"), px + (r.nextDouble() - 0.5) * 1.2, py + 0.2, pz + (r.nextDouble() - 0.5) * 1.2,
                        fx * 0.08 + (r.nextDouble() - 0.5) * 0.12, 0.12 + r.nextDouble() * 0.12, fz * 0.08 + (r.nextDouble() - 0.5) * 0.12);
        }
        // por la caida: algun jiron de rocio pegado al agua
        if (r.nextFloat() < 0.5F * cuantas) {
            double y = pie + r.nextDouble() * (c[4] - pie);
            nivel.addAlwaysVisibleParticle(Aire.tipo("bruma"), true, px + fx * 0.9, y, pz + fz * 0.9, fx * 0.02, -0.02, fz * 0.02);
        }
    }

    /** El ruido de la cascada mas cercana (cada 1 a 2 segundos, a menos de 140 bloques del pie; las anchas, de mas lejos). */
    private static void sonido(Minecraft mc, ClientLevel nivel, Vec3 cam, RandomSource r, int[][] tabla) {
        long t = nivel.getGameTime();
        if (t - ultimoSonido < 22 + r.nextInt(18)) return;
        int[] mejor = null;
        double md = 140;
        for (int[] c : tabla) {
            int pie = c[5] == Morvos.SIN_POZA ? Terreno.MAR : c[5] + 1;
            double d = Math.sqrt(Math.pow(c[0] + 0.5 - cam.x, 2) + Math.pow(pie - cam.y, 2) * 0.25 + Math.pow(c[1] + 0.5 - cam.z, 2));
            if (d < md) {
                md = d;
                mejor = c;
            }
        }
        if (mejor == null) return;
        int pie = mejor[5] == Morvos.SIN_POZA ? Terreno.MAR : mejor[5] + 1;
        BlockPos p = new BlockPos(mejor[0], (pie + mejor[4]) / 2, mejor[1]);
        if (!nivel.isLoaded(p) || !nivel.getFluidState(p).is(FluidTags.WATER)) return;
        ultimoSonido = t;
        sonidos++;
        float alto = Math.min(1, (mejor[4] - pie) / 200F);
        float vol = (float) (1.8 * (1 - md / 140.0)) + 0.25F;
        // (la del rio, de 21 de ancho: mas fuerte)
        if (mejor[7] > 8) vol *= 1.8F;
        nivel.playLocalSound(mejor[0] + 0.5, pie + 1, mejor[1] + 0.5, SoundEvents.WATER_AMBIENT, SoundSource.AMBIENT, vol,
                0.55F + 0.25F * (1 - alto) + r.nextFloat() * 0.1F, false);
    }

    /** Para la prueba: las brumas que hay, las cascadas vistas y los sonidos puestos. */
    public static String estado() {
        return "brumas " + ParticulasAire.BrumaAlta.VIVAS.size() + ", cascadas vistas " + cascadasVistas + ", sonidos " + sonidos;
    }
}
