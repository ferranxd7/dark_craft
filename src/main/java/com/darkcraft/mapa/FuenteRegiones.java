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
 * cualquier shader). Sale de {@link Terreno#bioma}: el mismo borde que la hierba de cada region. Desde la parte 9f, dentro
 * de las cuevas de las Simas, el suyo ({@code darkcraft:simas}: en 3D, solo en la cueva); desde la 10j, el pantano de sangre
 * del Paramo ({@code darkcraft:pantano_sangre}: el agua roja).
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
        if (i == Terreno.BIOMA_SIMAS) return "simas";
        if (i == Terreno.BIOMA_SANGRE) return "pantano_sangre";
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

    /**
     * Lo ultimo que se ha preguntado en cada hilo (cada chunk pide las mismas 16 columnas para cada seccion): la clave y lo
     * de la columna (el bioma de arriba y, si hay cueva de las Simas, de donde a donde: el bioma de dentro es el suyo).
     */
    private static final ThreadLocal<long[]> CACHE = ThreadLocal.withInitial(() -> {
        long[] c = new long[512];
        Arrays.fill(c, Long.MIN_VALUE);
        return c;
    });
    private static final ThreadLocal<Simas.Hueco> HUECO = ThreadLocal.withInitial(Simas.Hueco::new);

    @Override
    public Holder<Biome> getNoiseBiome(int qx, int qy, int qz, Climate.Sampler sampler) {
        long clave = ((long) qx << 32) ^ (qz & 0xFFFFFFFFL);
        long[] c = CACHE.get();
        int i = (int) ((qx * 31 + qz) & 255) * 2;
        long v;
        if (c[i] == clave) v = c[i + 1];
        else {
            int x = qx * 4 + 2, z = qz * 4 + 2;
            int b = Terreno.get().bioma(x, z);
            long suelo = 0xFFFF, techo = 0;
            Simas S = Simas.get();
            if (S.cerca(x, z)) {
                Simas.Hueco h = HUECO.get();
                S.huecoSinSuperficie(x, z, h);
                if (h.hay() && !h.pozo) {
                    suelo = h.suelo + 1000;
                    techo = Math.min(h.techo, 40) + 1000;
                }
            }
            v = b | suelo << 16 | techo << 32;
            c[i] = clave;
            c[i + 1] = v;
        }
        int y = qy * 4 + 2 + 1000;
        long suelo = (v >>> 16) & 0xFFFF, techo = (v >>> 32) & 0xFFFF;
        if (y > suelo && y < techo) return biomas[Terreno.BIOMA_SIMAS];
        return biomas[(int) (v & 0xFFFF)];
    }
}
