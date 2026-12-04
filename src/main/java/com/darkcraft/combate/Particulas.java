package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Las particulas del combate (parte 13a3): la sangre que salta al dar un golpe ({@code sangre}: una gota que vuela, cae y, al
 * tocar el suelo, deja una mancha) y la mancha ({@code mancha_sangre}: plana en el suelo, se va secando y desaparece). Sus dibujos
 * los pinta {@code tools/combate/combate.py}; lo que hacen, {@code client/combate/ParticulasCombate}.
 */
public final class Particulas {
    private Particulas() {}

    public static final DeferredRegister<ParticleType<?>> TIPOS = DeferredRegister.create(ForgeRegistries.PARTICLE_TYPES, DarkCraftMod.MODID);
    public static final RegistryObject<SimpleParticleType> SANGRE = TIPOS.register("sangre", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> MANCHA = TIPOS.register("mancha_sangre", () -> new SimpleParticleType(false));
    /** Las chispas del metal (parte 13a4): al parar un golpe con la guardia o desviarlo. */
    public static final RegistryObject<SimpleParticleType> CHISPA = TIPOS.register("chispa_metal", () -> new SimpleParticleType(false));
    /** La ceniza de los enemigos que se deshacen al morir (parte 13b1): sube, la lleva el aire y se va; y alguna brasa. */
    public static final RegistryObject<SimpleParticleType> CENIZA_HUECO = TIPOS.register("ceniza_hueco", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> BRASA_HUECO = TIPOS.register("brasa_hueco", () -> new SimpleParticleType(false));

    public static void registrar(IEventBus modBus) {
        TIPOS.register(modBus);
    }
}
