package com.darkcraft.mapa;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderGetter;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.RegistryOps;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;

import java.util.Arrays;
import java.util.stream.Stream;

/**
 * Los biomas de las Tierras Veladas (parte 9a): uno por region ({@code darkcraft:<region>}), el mar ({@code darkcraft:mar})
 * y los Dientes ({@code darkcraft:dientes}); cada uno con el color de su cielo, de su niebla y de su agua (que llega a
 * cualquier shader). Sale de {@link Terreno#bioma}: el mismo borde que la hierba de cada region.
 */
public final class FuenteRegiones extends BiomeSource {
    public static final Codec<FuenteRegiones> CODEC = RecordCodecBuilder.create(i -> i.group(
            RegistryOps.retrieveGetter(Registries.BIOME)
    ).apply(i, i.stable(FuenteRegiones::new)));

    private final Holder<Biome>[] biomas;

    @SuppressWarnings("unchecked")
    public FuenteRegiones(HolderGetter<Biome> getter) {
        biomas = new Holder[Terreno.BIOMAS];
        for (int i = 0; i < Terreno.BIOMAS; i++) biomas[i] = getter.getOrThrow(clave(i));
    }

    public static String id(int i) {
        if (i == Terreno.BIOMA_MAR) return "mar";
        if (i == Terreno.BIOMA_DIENTES) return "dientes";
        return DatosContinente.REGIONES[i].id();
    }

    public static ResourceKey<Biome> clave(int i) {
        return ResourceKey.create(Registries.BIOME, new ResourceLocation("darkcraft", id(i)));
    }

    @Override
    protected Codec<? extends BiomeSource> codec() {
        return CODEC;
    }

    @Override
    protected Stream<Holder<Biome>> collectPossibleBiomes() {
        return Arrays.stream(biomas);
    }

    /** Lo ultimo que se ha preguntado en cada hilo (cada chunk pide las mismas 16 columnas para cada seccion). */
    private static final ThreadLocal<long[]> CACHE = ThreadLocal.withInitial(() -> {
        long[] c = new long[512];
        Arrays.fill(c, Long.MIN_VALUE);
        return c;
    });

    @Override
    public Holder<Biome> getNoiseBiome(int qx, int qy, int qz, Climate.Sampler sampler) {
        long clave = ((long) qx << 32) ^ (qz & 0xFFFFFFFFL);
        long[] c = CACHE.get();
        int i = (int) ((qx * 31 + qz) & 255) * 2;
        if (c[i] == clave) return biomas[(int) c[i + 1]];
        int b = Terreno.get().bioma(qx * 4 + 2, qz * 4 + 2);
        c[i] = clave;
        c[i + 1] = b;
        return biomas[b];
    }
}
