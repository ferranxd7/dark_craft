package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Las armas de Dark Craft (parte 13a3) y sus sonidos (de {@code tools/combate/sonidos.py}), con su pestana del creativo
 * ("Dark Craft · Armas"). La primera: la espada larga.
 */
public final class Armas {
    private Armas() {}

    public static final DeferredRegister<Item> OBJETOS = DeferredRegister.create(ForgeRegistries.ITEMS, DarkCraftMod.MODID);
    public static final DeferredRegister<SoundEvent> SONIDOS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, DarkCraftMod.MODID);
    public static final DeferredRegister<CreativeModeTab> PESTANAS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, DarkCraftMod.MODID);

    /** La espada larga: la hoja de 16,4 pixeles (corta de 1,9 a 18,4 desde el agarre); en guardia para el 60 % del dano. */
    public static final RegistryObject<Arma> ESPADA_LARGA = OBJETOS.register("espada_larga",
            () -> new Arma("espada", 7.0F, 1.9F, 18.4F, 0.6F, 0.35F, new Item.Properties().stacksTo(1)));

    public static final DeferredRegister<net.minecraft.world.entity.EntityType<?>> SERES = DeferredRegister.create(
            ForgeRegistries.ENTITY_TYPES, DarkCraftMod.MODID);
    public static final RegistryObject<net.minecraft.world.entity.EntityType<Maniqui>> MANIQUI = SERES.register("maniqui",
            () -> net.minecraft.world.entity.EntityType.Builder.<Maniqui>of(Maniqui::new, net.minecraft.world.entity.MobCategory.MISC)
                    .sized(0.7F, 1.9F).clientTrackingRange(10).build(DarkCraftMod.MODID + ":maniqui"));
    public static final RegistryObject<Item> OBJETO_MANIQUI = OBJETOS.register("maniqui",
            () -> new ObjetoManiqui(new Item.Properties().stacksTo(16)));

    public static final RegistryObject<SoundEvent> TAJO = sonido("combate.tajo"), TAJO_FUERTE = sonido("combate.tajo_fuerte"),
            GOLPE_CARNE = sonido("combate.golpe_carne"), GOLPE_MADERA = sonido("combate.golpe_madera"),
            BLOQUEAR = sonido("combate.bloquear"), DESVIO = sonido("combate.desvio"), GUARDIA_ROTA = sonido("combate.guardia_rota"),
            RODAR = sonido("combate.rodar"), PASO_ATRAS = sonido("combate.paso_atras");

    public static final RegistryObject<CreativeModeTab> PESTANA = PESTANAS.register("armas", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.darkcraft.armas")).icon(() -> new ItemStack(ESPADA_LARGA.get()))
            .withTabsBefore(new ResourceLocation(DarkCraftMod.MODID, "bloques"))
            .displayItems((p, out) -> OBJETOS.getEntries().forEach(o -> out.accept(o.get()))).build());

    private static RegistryObject<SoundEvent> sonido(String n) {
        return SONIDOS.register(n, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(DarkCraftMod.MODID, n)));
    }

    public static void registrar(IEventBus modBus) {
        OBJETOS.register(modBus);
        SONIDOS.register(modBus);
        PESTANAS.register(modBus);
        SERES.register(modBus);
        Particulas.registrar(modBus);
        modBus.addListener((net.minecraftforge.event.entity.EntityAttributeCreationEvent e) -> e.put(MANIQUI.get(), Maniqui.atributos().build()));
        RedCombate.registrar();
    }
}
