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

    private static final Set<String> SECAS = Set.of("gargantas", "yermo");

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
