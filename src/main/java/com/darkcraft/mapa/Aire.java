package com.darkcraft.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Lo que va por el aire de cada region (fase 2, parte 9e, la primera capa de los cielos: se ve con cualquier shader, porque
 * las particulas llegan a todos): hojas de oro que caen del arbol, hojas de otono, ceniza y brasas del volcan, esporas rojas
 * del paramo, luciernagas (violetas en Vael), fuegos fatuos de la cienaga, polvo de diamante de los campos de escarcha y
 * copos de nieve de las cumbres; desde la parte 9h, la bruma y la espuma de las cascadas; y desde la 9k, las ondas que hacen la
 * lluvia y los pasos en el agua y en el suelo encharcado y la niebla a ras de suelo de la cienaga; desde la fase 3, la espuma de las olas que rompen en la costa; y desde la parte 10n, la bruma en lo alto de los muros y de los pilares de la Cienaga de Morvos. Nunca las particulas de Minecraft. Los dibujos salen de {@code tools/mapa/aire.py}; en el
 * cliente las mueve {@code client/mapa/ParticulasAire} y las pone alrededor del jugador {@code client/mapa/AireRegiones}.
 */
public final class Aire {
    private Aire() {}

    public static final String[] NOMBRES = {"hoja_aurea", "hoja_otono", "ceniza", "brasa", "espora", "luciernaga",
            "luciernaga_violeta", "fatuo", "polvo_diamante", "copo", "bruma", "espuma", "anillo", "niebla_baja", "rompiente",
            "arena", "bruma_alta", "gaviota"};

    private static final DeferredRegister<ParticleType<?>> PARTICULAS =
            DeferredRegister.create(ForgeRegistries.PARTICLE_TYPES, DarkCraftMod.MODID);
    public static final Map<String, RegistryObject<SimpleParticleType>> TIPOS = new LinkedHashMap<>();

    static {
        for (String n : NOMBRES) TIPOS.put(n, PARTICULAS.register(n, () -> new SimpleParticleType(false)));
    }

    public static void registrar(IEventBus bus) {
        PARTICULAS.register(bus);
    }

    public static SimpleParticleType tipo(String nombre) {
        return TIPOS.get(nombre).get();
    }
}
