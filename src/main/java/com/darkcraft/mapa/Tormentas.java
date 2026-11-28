package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;

import java.util.Set;

/**
 * Las tormentas secas (parte 9g): en las Gargantas de Hiel y el Yermo de Ceniza no llueve nunca, pero cuando hay tormenta
 * caen rayos (el juego solo los echa donde llueve) y se levanta el polvo (eso lo pinta el cliente: {@code Tiempo}). Rayos
 * "de vista": se ven y se oyen, pero no queman ni hacen dano (una tormenta no puede quemar nada ni matar a nadie de un golpe
 * que no se ve venir). Uno cada cuatro segundos, mas o menos, cerca de cada jugador que este en esas regiones.
 */
public final class Tormentas {
    private Tormentas() {}

    private static final Set<String> SECAS = Set.of("gargantas", "yermo");

    static void alTick(TickEvent.LevelTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.level instanceof ServerLevel nivel) || !nivel.isThundering()) return;
        if (!(nivel.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
        for (ServerPlayer p : nivel.players()) {
            if (nivel.random.nextInt(80) != 0) continue;
            rayo(nivel, p.getBlockX() + nivel.random.nextInt(193) - 96, p.getBlockZ() + nivel.random.nextInt(193) - 96);
        }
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
