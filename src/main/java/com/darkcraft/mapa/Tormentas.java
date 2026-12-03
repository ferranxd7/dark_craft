package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.storage.ServerLevelData;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;

import java.util.Set;

/**
 * Las tormentas secas (parte 9g): en las Gargantas de Hiel y el Yermo de Arena (antes, de Ceniza) no llueve nunca, pero cuando hay tormenta
 * caen rayos (el juego solo los echa donde llueve) y se levanta el polvo (eso lo pinta el cliente: {@code Tiempo}). Rayos
 * "de vista": se ven y se oyen, pero no queman ni hacen dano (una tormenta no puede quemar nada ni matar a nadie de un golpe
 * que no se ve venir). Uno cada cuatro segundos, mas o menos, cerca de cada jugador que este en esas regiones. Y en todo el
 * mapa, mas lluvia ({@link #masLluvia}).
 */
public final class Tormentas {
    private Tormentas() {}

    private static final Set<String> SECAS = Set.of("yermo");

    static void alTick(TickEvent.LevelTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.level instanceof ServerLevel nivel)) return;
        if (!(nivel.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
        masLluvia(nivel);
        if (!nivel.isThundering()) return;
        for (ServerPlayer p : nivel.players()) {
            if (nivel.random.nextInt(80) != 0) continue;
            rayo(nivel, p.getBlockX() + nivel.random.nextInt(193) - 96, p.getBlockZ() + nivel.random.nextInt(193) - 96);
        }
    }

    /**
     * Mas lluvia (29-11-2026 por la noche, el formulario del cielo, respuesta 8: "mas lluvia, que va con lo nublado"; antes,
     * por la tarde, se habia pedido menos): el ciclo del tiempo del juego va igual, pero los ratos despejados duran la mitad
     * (la cuenta del juego, que corre un tick por tick, va a dos si esta despejado) y los de lluvia la mitad mas (a dos
     * tercios de tick). Las tormentas, como en el juego. Solo si el tiempo va solo: con {@code /weather clear} el juego
     * cuenta aparte y con la regla {@code doWeatherCycle} apagada no cuenta.
     */
    static void masLluvia(ServerLevel nivel) {
        if (!(nivel.getLevelData() instanceof ServerLevelData d) || d.getClearWeatherTime() > 0
                || !nivel.getGameRules().getBoolean(GameRules.RULE_WEATHER_CYCLE)) return;
        if (!d.isRaining()) {
            if (d.getRainTime() > 1) d.setRainTime(d.getRainTime() - 1);
        } else if (nivel.getGameTime() % 3 == 0) d.setRainTime(d.getRainTime() + 1);
    }

    // ------------------------------------------------------------------ la llovizna de la Ciudad Portuaria (parte 12e)

    /** Lo largo de cada rato de la llovizna de la Ciudad Portuaria (ticks: 8 minutos) y lo que tarda en entrar o irse (1). */
    public static final int RATO = 9600, ENTRA = 1200;
    /** Para las pruebas: la llovizna fija (de 0 a 1; negativo: la de la hora). */
    public static float pruebaLlovizna = -1;

    /**
     * (parte 12e, 3-12-2026, el formulario de 60: "llueve el 50 % del rato", "llovizna fina") La llovizna de la Ciudad Portuaria,
     * de 0 a 1, a la hora {@code t} del mundo (ticks; sale de la hora, asi es la misma en el servidor y en todos los clientes y no
     * depende del tiempo del juego, que es de todo el mapa): ratos de 8 minutos; en la mitad, al azar, llovizna, cada rato con su
     * fuerza (de 0,65 a 1); entra y se va en un minuto (si el rato de al lado tambien llovizna, sigue sin parar).
     */
    public static float llovizna(double t) {
        if (pruebaLlovizna >= 0) return Math.min(1F, pruebaLlovizna);
        long k = (long) Math.floor(t / RATO);
        if (!llueve(k)) return 0F;
        double dentro = t - (double) k * RATO;
        double f = 1;
        if (!llueve(k - 1)) f = Math.min(f, suave(dentro / ENTRA));
        if (!llueve(k + 1)) f = Math.min(f, suave((RATO - dentro) / ENTRA));
        return (float) (f * (0.65 + 0.35 * azar(k, 2)));
    }

    /** Si en el rato k llovizna (la mitad, al azar). */
    public static boolean llueve(long k) {
        return azar(k, 1) < 0.5;
    }

    private static double suave(double x) {
        x = Math.max(0, Math.min(1, x));
        return x * x * (3 - 2 * x);
    }

    private static double azar(long k, int sal) {
        long h = k * 0x9E3779B97F4A7C15L + sal * 0xC2B2AE3D27D4EB4FL + 0x165667B19E3779F9L;
        h ^= h >>> 33;
        h *= 0xFF51AFD7ED558CCDL;
        h ^= h >>> 33;
        h *= 0xC4CEB9FE1A85EC53L;
        h ^= h >>> 33;
        return (h >>> 11) * 0x1.0p-53;
    }

    /** Un rayo seco en (x, z), si alli hay tormentas secas y el chunk esta cargado; true si cae. */
    public static boolean rayo(ServerLevel nivel, int x, int z) {
        if (!nivel.hasChunk(x >> 4, z >> 4)) return false;
        BlockPos pos = new BlockPos(x, nivel.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z), z);
        if (!seca(nivel, pos)) return false;
        LightningBolt r = EntityType.LIGHTNING_BOLT.create(nivel);
        if (r == null) return false;
        r.moveTo(Vec3.atBottomCenterOf(pos));
        r.setVisualOnly(true);
        return nivel.addFreshEntity(r);
    }

    /** Si en ese sitio hay tormentas secas (su bioma es el de las Gargantas o el del Yermo). */
    public static boolean seca(ServerLevel nivel, BlockPos pos) {
        return nivel.getBiome(pos).unwrapKey().map(k -> k.location().getNamespace().equals(DarkCraftMod.MODID)
                && SECAS.contains(k.location().getPath())).orElse(false);
    }
}
