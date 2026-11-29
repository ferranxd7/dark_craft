package com.darkcraft.client.mapa;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/**
 * Los relampagos dentro de las nubes de la tormenta violeta (29-11-2026 por la noche, el formulario del cielo, respuesta 7:
 * "solo cuando llueve"): mientras llueve donde esta la camara y el cielo es el de la tormenta violeta o el del mar, cada 6
 * a 21 segundos un destello de uno a tres pulsos en algun sitio del cielo, y al rato un trueno lejano por ese lado. Lo pinta
 * Luz Áurea: aqui solo se decide cuando y donde y se le pasa por Velo ({@code velo_datos_a.w}, la fuerza;
 * {@code velo_datos_b.xyz}, hacia donde). Sin shaders no se ve (el trueno si se oye).
 */
public final class Relampagos {
    private Relampagos() {}

    /** Para la prueba: con 0 o mas, un destello quieto de esa fuerza hacia donde mira la camara (para la captura). */
    public static float prueba = -1;

    private static final RandomSource AZAR = RandomSource.create();
    private static int espera = 160;          // ticks hasta el siguiente
    private static int edad = -1;             // ticks desde que empezo el de ahora (-1: ninguno)
    private static int pulsos;
    private static final int[] inicio = new int[3];
    private static float fuerza, dx, dy = 1, dz;
    private static int trueno = -1;           // ticks hasta el trueno (-1: ninguno)
    private static float ultimo;

    /** Cada tick (desde {@link CieloVelo}): {@code tormenta}, el peso de la tormenta violeta y del mar alrededor. */
    static void tick(Minecraft mc, ClientLevel nivel, Vec3 cam, float tormenta, float[] datos) {
        float f = 0;
        if (prueba >= 0) {
            Vector3f mira = mc.gameRenderer.getMainCamera().getLookVector();
            Vec3 d = new Vec3(mira.x(), 0, mira.z());
            d = d.lengthSqr() < 1e-6 ? new Vec3(1, 0, 0) : d.normalize();
            dx = (float) d.x * 0.85F;
            dy = 0.53F;
            dz = (float) d.z * 0.85F;
            f = prueba;
        } else {
            boolean llueve = tormenta > 0.3F && nivel.getRainLevel(1F) > 0.25F && lluviaEn(nivel, cam);
            if (edad < 0 && llueve && --espera <= 0) empezar();
            if (edad >= 0) {
                for (int i = 0; i < pulsos; i++) {
                    int d = edad - inicio[i];
                    if (d >= 0) f = Math.max(f, (float) Math.exp(-d * 0.9) * (i == 0 ? 1F : 0.8F));
                }
                f *= fuerza * Math.min(1F, tormenta * 1.4F);
                if (++edad > inicio[pulsos - 1] + 8) edad = -1;
            }
            if (trueno >= 0 && --trueno < 0) {
                // por el lado del destello y cerca (con volumen de menos de 1, el juego no lo deja oir a mas de 16 bloques)
                nivel.playLocalSound(cam.x + dx * 8, cam.y + dy * 8, cam.z + dz * 8, SoundEvents.LIGHTNING_BOLT_THUNDER,
                        SoundSource.WEATHER, 0.45F + AZAR.nextFloat() * 0.35F, 0.55F + AZAR.nextFloat() * 0.3F, false);
            }
        }
        ultimo = f;
        datos[3] = f;
        datos[4] = dx;
        datos[5] = dy;
        datos[6] = dz;
    }

    private static void empezar() {
        edad = 0;
        pulsos = 1 + AZAR.nextInt(3);
        inicio[0] = 0;
        for (int i = 1; i < pulsos; i++) inicio[i] = inicio[i - 1] + 3 + AZAR.nextInt(5);
        double az = AZAR.nextDouble() * Math.PI * 2, el = Math.toRadians(12 + AZAR.nextDouble() * 48);
        dx = (float) (Math.cos(el) * Math.cos(az));
        dy = (float) Math.sin(el);
        dz = (float) (Math.cos(el) * Math.sin(az));
        fuerza = 0.55F + AZAR.nextFloat() * 0.6F;
        espera = 120 + AZAR.nextInt(300);
        trueno = 20 + AZAR.nextInt(60);
    }

    /** Si donde esta la camara llueve (no nieva ni es una region seca), aunque este bajo techo. */
    private static boolean lluviaEn(ClientLevel nivel, Vec3 cam) {
        BlockPos p = BlockPos.containing(cam);
        return nivel.getBiome(p).value().getPrecipitationAt(p) == Biome.Precipitation.RAIN;
    }

    /** Para la prueba. */
    static String estado() {
        return String.format(java.util.Locale.ROOT, "relampago %.2f", ultimo);
    }
}
