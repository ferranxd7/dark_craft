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
 * Las tormentas secas (parte 9g): en las Gargantas de Hiel y el Yermo de Ceniza no llueve nunca, pero cuando hay tormenta
 * caen rayos (el juego solo los echa donde llueve) y se levanta el polvo (eso lo pinta el cliente: {@code Tiempo}). Rayos
 * "de vista": se ven y se oyen, pero no queman ni hacen dano (una tormenta no puede quemar nada ni matar a nadie de un golpe
 * que no se ve venir). Uno cada cuatro segundos, mas o menos, cerca de cada jugador que este en esas regiones. Y en todo el
 * mapa, menos lluvia y menos tormentas ({@link #menosLluvia}).
 */
public final class Tormentas {
    private Tormentas() {}

    private static final Set<String> SECAS = Set.of("gargantas", "yermo");

    static void alTick(TickEvent.LevelTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.level instanceof ServerLevel nivel)) return;
        if (!(nivel.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
        menosLluvia(nivel);
        if (!nivel.isThundering()) return;
        for (ServerPlayer p : nivel.players()) {
            if (nivel.random.nextInt(80) != 0) continue;
            rayo(nivel, p.getBlockX() + nivel.random.nextInt(193) - 96, p.getBlockZ() + nivel.random.nextInt(193) - 96);
        }
    }

    /**
     * Menos lluvia y menos tormentas (29-11-2026, el dia sin noche, respuesta 10: "menos"): el ciclo del tiempo del juego va
     * igual, pero los ratos despejados duran el doble y los de lluvia y tormenta la mitad (la cuenta del juego, que corre un
     * tick por tick, va a medio tick si esta despejado y a dos si llueve). Solo si el tiempo va solo: con {@code /weather clear}
     * el juego cuenta aparte y con la regla {@code doWeatherCycle} apagada no cuenta.
     */
    static void menosLluvia(ServerLevel nivel) {
        if (!(nivel.getLevelData() instanceof ServerLevelData d) || d.getClearWeatherTime() > 0
                || !nivel.getGameRules().getBoolean(GameRules.RULE_WEATHER_CYCLE)) return;
        boolean par = (nivel.getGameTime() & 1) == 0;
        if (!d.isRaining()) {
            if (par) d.setRainTime(d.getRainTime() + 1);
        } else if (d.getRainTime() > 1) d.setRainTime(d.getRainTime() - 1);
        if (!d.isThundering()) {
            if (par) d.setThunderTime(d.getThunderTime() + 1);
        } else if (d.getThunderTime() > 1) d.setThunderTime(d.getThunderTime() - 1);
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
