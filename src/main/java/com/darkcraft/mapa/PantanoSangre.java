package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraftforge.event.TickEvent;

/**
 * El pantano de sangre del Paramo Carmesi (parte 10j; respuesta 32 del formulario de 40 preguntas: "que haga dano, un poco"):
 * quien esta en su agua (el agua del bioma {@code darkcraft:pantano_sangre}, roja de sangre) pierde medio corazon cada segundo,
 * con el dano {@code darkcraft:sangre} (no lo para la armadura; "se ha ahogado en sangre"). Solo a los jugadores (en
 * creativo y en espectador, nada).
 */
public final class PantanoSangre {
    private PantanoSangre() {}

    public static final ResourceKey<DamageType> DANO = ResourceKey.create(Registries.DAMAGE_TYPE,
            new ResourceLocation(DarkCraftMod.MODID, "sangre"));
    /** Lo que quita cada segundo (medio corazon). */
    public static final float CUANTO = 1.0F;

    static void alTick(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayer p) || !(p.level() instanceof ServerLevel nivel))
            return;
        if (p.tickCount % 20 != 0 || p.isCreative() || p.isSpectator() || !p.isInWater()) return;
        if (!enSangre(nivel, p.blockPosition())) return;
        p.hurt(dano(nivel), CUANTO);
    }

    /** Si en ese sitio esta el bioma del pantano de sangre. */
    public static boolean enSangre(ServerLevel nivel, BlockPos pos) {
        return nivel.getBiome(pos).is(ResourceKey.create(Registries.BIOME, new ResourceLocation(DarkCraftMod.MODID, "pantano_sangre")));
    }

    public static DamageSource dano(ServerLevel nivel) {
        return new DamageSource(nivel.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DANO));
    }
}
