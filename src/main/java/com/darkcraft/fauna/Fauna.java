package com.darkcraft.fauna;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.Set;

/**
 * Los animales de la Ciudad Portuaria (parte 11h; el formulario de 40 del 2-12-2026: "gaviotas, jabalies y aguilas", "de verdad
 * y que se puedan cazar", "solo en esa region"; hechos en Blender al estilo de Minecraft: {@code tools/blender/animales3d.py}).
 * Las gaviotas ({@link Gaviota}) vuelan en circulos sobre el mar y el puerto, se posan en los tejados, los muelles y el agua y
 * graznan; las aguilas ({@link Aguila}) dan vueltas muy alto, cazan gaviotas en picado y se defienden; los jabalies
 * ({@link Jabali}) van en grupos por los campos y los bosques, hozan, huyen de la gente y embisten si se les ataca (los machos
 * viejos, siempre). Solo salen en los biomas de la region ({@link Poblador}); sus sonidos son los de
 * {@code tools/fauna/sonidos.py} y lo que sueltan, el botin de {@code data/darkcraft/loot_tables/entities}.
 */
public final class Fauna {
    private Fauna() {}

    public static final DeferredRegister<EntityType<?>> SERES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, DarkCraftMod.MODID);
    public static final DeferredRegister<SoundEvent> SONIDOS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, DarkCraftMod.MODID);

    public static final RegistryObject<EntityType<Gaviota>> GAVIOTA = SERES.register("gaviota",
            () -> EntityType.Builder.<Gaviota>of(Gaviota::new, MobCategory.AMBIENT).sized(0.55F, 0.55F).clientTrackingRange(8)
                    .updateInterval(2).build(DarkCraftMod.MODID + ":gaviota"));
    public static final RegistryObject<EntityType<Aguila>> AGUILA = SERES.register("aguila",
            () -> EntityType.Builder.<Aguila>of(Aguila::new, MobCategory.AMBIENT).sized(0.9F, 0.8F).clientTrackingRange(12)
                    .updateInterval(2).build(DarkCraftMod.MODID + ":aguila"));
    public static final RegistryObject<EntityType<Jabali>> JABALI = SERES.register("jabali",
            () -> EntityType.Builder.<Jabali>of(Jabali::new, MobCategory.CREATURE).sized(1.0F, 1.05F).clientTrackingRange(10)
                    .build(DarkCraftMod.MODID + ":jabali"));

    public static final RegistryObject<SoundEvent> GAVIOTA_GRITO = sonido("gaviota.grito"), GAVIOTA_DANO = sonido("gaviota.dano"),
            GAVIOTA_MUERTE = sonido("gaviota.muerte"), ALETEO = sonido("ave.aleteo"), AGUILA_GRITO = sonido("aguila.grito"),
            AGUILA_DANO = sonido("aguila.dano"), AGUILA_MUERTE = sonido("aguila.muerte"), JABALI_GRUNIDO = sonido("jabali.grunido"),
            JABALI_DANO = sonido("jabali.dano"), JABALI_MUERTE = sonido("jabali.muerte"), JABALI_CARGA = sonido("jabali.carga"),
            JABALI_CRIA = sonido("jabali.cria");

    private static RegistryObject<SoundEvent> sonido(String n) {
        return SONIDOS.register(n, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(DarkCraftMod.MODID, n)));
    }

    public static void registrar(IEventBus modBus) {
        SERES.register(modBus);
        SONIDOS.register(modBus);
        modBus.addListener(Fauna::alCrearAtributos);
        MinecraftForge.EVENT_BUS.addListener(Poblador::alTick);
    }

    private static void alCrearAtributos(EntityAttributeCreationEvent e) {
        e.put(GAVIOTA.get(), Gaviota.atributos().build());
        e.put(AGUILA.get(), Aguila.atributos().build());
        e.put(JABALI.get(), Jabali.atributos().build());
    }

    /** Los biomas de la Ciudad Portuaria: la region, el mar de delante y el aire de sus cascadas. */
    public static final Set<String> BIOMAS = Set.of("darkcraft:puerto", "darkcraft:bahia", "darkcraft:altamar",
            "darkcraft:cascada_puerto");

    /** Si el sitio es de la Ciudad Portuaria (los animales solo viven alli: "solo en esa region"). */
    public static boolean enLaRegion(Level l, BlockPos p) {
        return l.getBiome(p).unwrapKey().map(k -> BIOMAS.contains(k.location().toString())).orElse(false);
    }
}
