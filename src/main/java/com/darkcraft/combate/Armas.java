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
    /** La katana (parte 13a5): la hoja curva de 12,7 (corta de 1,7 a 14,4); mas deprisa y con sangrado (3 golpes, 34 cada uno). */
    public static final RegistryObject<Arma> KATANA = OBJETOS.register("katana",
            () -> new Arma("katana", 6.5F, 1.7F, 14.4F, 0.55F, 0.3F, new Item.Properties().stacksTo(1)).con(Estados.Efecto.SANGRE, 34F));
    /** La daga: la hoja de 5,2 (corta de 1,5 a 6,7); muy deprisa y con veneno (38 cada golpe). */
    public static final RegistryObject<Arma> DAGA = OBJETOS.register("daga",
            () -> new Arma("daga", 4.0F, 1.5F, 6.7F, 0.4F, 0.2F, new Item.Properties().stacksTo(1)).con(Estados.Efecto.VENENO, 38F)
                    .critico(5F));
    /**
     * El mandoble (parte 13a5b): a dos manos; la hoja de 15 con el ricasso (corta de 3,4 a 22,4); lento y pesado (los golpes, de
     * 11 y cuestan 1,6 veces el aguante; mientras golpea no le tambalean); en guardia para el 70 %.
     */
    public static final RegistryObject<Arma> MANDOBLE = OBJETOS.register("mandoble",
            () -> new Arma("mandoble", 11.0F, 3.4F, 22.4F, 0.7F, 0.55F, new Item.Properties().stacksTo(1)).aDosManos(1.6F)
                    .critico(3.5F));
    /** La lanza: a dos manos, la de atras en el agarre; la hoja de 7 en la punta (de 13 a 25,6: el asta de delante tambien da). */
    public static final RegistryObject<Arma> LANZA = OBJETOS.register("lanza",
            () -> new Arma("lanza", 6.5F, 13.0F, 25.6F, 0.45F, 0.3F, new Item.Properties().stacksTo(1)).aDosManos(1.1F));
    /** El hacha de guerra (parte 13a5c): de una mano, la hoja barbuda (corta de 8 a 15,8); pesada (1,25 de aguante). */
    public static final RegistryObject<Arma> HACHA = OBJETOS.register("hacha",
            () -> new Arma("hacha", 8.5F, 8.0F, 15.8F, 0.5F, 0.3F, new Item.Properties().stacksTo(1)).pesa(1.25F).critico(3.5F));
    /** La maza de pestanas: de una mano, la cabeza de 8,6 a 15,6; aturde (34 cada golpe: al tercero). */
    public static final RegistryObject<Arma> MAZA = OBJETOS.register("maza",
            () -> new Arma("maza", 8.0F, 8.6F, 15.6F, 0.5F, 0.35F, new Item.Properties().stacksTo(1)).pesa(1.3F)
                    .con(Estados.Efecto.ATURDIR, 34F).critico(3.5F));
    /** El escudo de caballero: en la mano izquierda; para todo lo de delante, con poco aguante. */
    public static final RegistryObject<Escudo> ESCUDO = OBJETOS.register("escudo",
            () -> new Escudo(1.0F, 0.72F, new Item.Properties().stacksTo(1)));

    // las armas del pueblo (parte 13d1: las de los aldeanos enloquecidos; las puede coger el jugador, con los golpes del hacha, la
    // maza y la lanza)
    /** La cuchilla de carnicero: la hoja ancha (corta de 2,9 a 11,8); sangra (30 cada golpe). */
    public static final RegistryObject<Arma> CUCHILLA = OBJETOS.register("cuchilla",
            () -> new Arma("hacha", 6.0F, 2.9F, 11.8F, 0.35F, 0.15F, new Item.Properties().stacksTo(1)).con(Estados.Efecto.SANGRE, 30F));
    /** La hoz: la media luna corta (de 2,6 a 8,2), deprisa; sangra mucho (40 cada golpe). */
    public static final RegistryObject<Arma> HOZ = OBJETOS.register("hoz",
            () -> new Arma("hacha", 5.5F, 2.6F, 8.2F, 0.3F, 0.15F, new Item.Properties().stacksTo(1)).con(Estados.Efecto.SANGRE, 40F));
    /** El garrote claveteado: lo gordo de 5 a 14,7; pesado y aturde (26 cada golpe). */
    public static final RegistryObject<Arma> GARROTE = OBJETOS.register("garrote",
            () -> new Arma("maza", 7.0F, 5.0F, 14.7F, 0.4F, 0.25F, new Item.Properties().stacksTo(1)).pesa(1.2F)
                    .con(Estados.Efecto.ATURDIR, 26F));
    /** La antorcha de brea: la cabeza y la llama (de 6,6 a 13); poco golpe, pero quema (un 60 % de dano de fuego). */
    public static final RegistryObject<Arma> ANTORCHA = OBJETOS.register("antorcha_brea",
            () -> new Arma("maza", 4.0F, 6.6F, 13.0F, 0.25F, 0.1F, new Item.Properties().stacksTo(1)).con(Estados.Efecto.FUEGO, 0.6F));
    /** La horca: a dos manos, como la lanza; los dientes de 17 a 25,7. */
    public static final RegistryObject<Arma> HORCA = OBJETOS.register("horca",
            () -> new Arma("lanza", 6.0F, 17.0F, 25.7F, 0.35F, 0.2F, new Item.Properties().stacksTo(1)).aDosManos(1.0F));

    // las del verdugo y el carcelero (parte 13f1; las puede coger el jugador: las dos del verdugo con los golpes del mandoble, la
    // porra con los de la maza y el bracamarte con los de la espada)
    /** El hacha de verdugo: a dos manos, la hoja grande en media luna (corta de 7,4 a 16); muy pesada y sangra (40 cada golpe). */
    public static final RegistryObject<Arma> HACHA_VERDUGO = OBJETOS.register("hacha_verdugo",
            () -> new Arma("mandoble", 12.5F, 7.4F, 16.0F, 0.6F, 0.5F, new Item.Properties().stacksTo(1)).aDosManos(1.75F)
                    .con(Estados.Efecto.SANGRE, 40F).critico(4F));
    /** La espada de verdugo: a dos manos, la hoja ancha de punta roma (corta de 2,2 a 16); sangra (36 cada golpe). */
    public static final RegistryObject<Arma> ESPADA_VERDUGO = OBJETOS.register("espada_verdugo",
            () -> new Arma("mandoble", 11.5F, 2.2F, 16.0F, 0.65F, 0.5F, new Item.Properties().stacksTo(1)).aDosManos(1.6F)
                    .con(Estados.Efecto.SANGRE, 36F).critico(4F));
    /** La porra herrada: de una mano, lo gordo con los zunchos de 4 a 15; aturde (30 cada golpe). */
    public static final RegistryObject<Arma> PORRA = OBJETOS.register("porra",
            () -> new Arma("maza", 7.5F, 4.0F, 15.0F, 0.45F, 0.3F, new Item.Properties().stacksTo(1)).pesa(1.2F)
                    .con(Estados.Efecto.ATURDIR, 30F));
    /** El bracamarte: de una mano, la hoja de un filo que se ensancha (corta de 1,8 a 13,8); sangra (28 cada golpe). */
    public static final RegistryObject<Arma> BRACAMARTE = OBJETOS.register("bracamarte",
            () -> new Arma("espada", 7.0F, 1.8F, 13.8F, 0.5F, 0.3F, new Item.Properties().stacksTo(1)).con(Estados.Efecto.SANGRE, 28F));
    /**
     * La alabarda (parte 13h1: la del caballero gigante; la puede coger el jugador, con los golpes de la lanza): a dos manos, la
     * derecha en el agarre; la hoja de hacha, el pico y la punta de arriba (cortan de 10 a 22,2); pesada.
     */
    public static final RegistryObject<Arma> ALABARDA = OBJETOS.register("alabarda",
            () -> new Arma("lanza", 9.5F, 10.0F, 22.2F, 0.5F, 0.4F, new Item.Properties().stacksTo(1)).aDosManos(1.4F)
                    .critico(3.5F));
    /**
     * La guadana (parte 13i1: la del Segador; la puede coger el jugador, con los golpes del mandoble): a dos manos, la derecha en el
     * agarre y la izquierda 7 mas abajo; la hoja, larga y curva, perpendicular al astil en lo alto (lo que corta, de momento, lo de
     * arriba del astil: de 14 a 24,5; la hoja de lado, con su pelea, parte 13i2). Sangra (34 cada golpe).
     */
    public static final RegistryObject<Arma> GUADANA = OBJETOS.register("guadana",
            () -> new Arma("mandoble", 10.5F, 14.0F, 24.5F, 0.45F, 0.35F, new Item.Properties().stacksTo(1)).aDosManos(1.45F)
                    .con(Estados.Efecto.SANGRE, 34F).critico(3.5F));
    /** El farol del carcelero (en su otra mano; lo cuelga el cliente: {@code client/enemigos/FarolCarcelero}): no sale en la pestana. */
    public static final RegistryObject<Item> FAROL_CARCELERO = OBJETOS.register("farol_carcelero",
            () -> new Item(new Item.Properties().stacksTo(1)));

    // las de tirar (parte 13e1: las de los tiradores huecos; el jugador, mas adelante: no salen en la pestana)
    /** La ballesta de acero: el virote, de 9 (antes de la dificultad). */
    public static final RegistryObject<ArmaDistancia> BALLESTA = OBJETOS.register("ballesta",
            () -> new ArmaDistancia("ballesta", 9.0F, new Item.Properties().stacksTo(1)));
    /** El arco largo de tejo: la flecha, de 6,5. */
    public static final RegistryObject<ArmaDistancia> ARCO_LARGO = OBJETOS.register("arco_largo",
            () -> new ArmaDistancia("arco", 6.5F, new Item.Properties().stacksTo(1)));

    /** La flecha del arco largo y el virote de la ballesta (parte 13e2): el dibujo de lo que vuela y de la flecha encocada. */
    public static final RegistryObject<Municion> FLECHA = OBJETOS.register("flecha", () -> new Municion(new Item.Properties()));
    public static final RegistryObject<Municion> VIROTE = OBJETOS.register("virote", () -> new Municion(new Item.Properties()));

    public static final DeferredRegister<net.minecraft.world.entity.EntityType<?>> SERES = DeferredRegister.create(
            ForgeRegistries.ENTITY_TYPES, DarkCraftMod.MODID);
    /** Lo que tiran los tiradores (parte 13e2): como las flechas del juego, que el cliente mueve por su cuenta. */
    public static final RegistryObject<net.minecraft.world.entity.EntityType<Proyectil>> PROYECTIL = SERES.register("proyectil",
            () -> net.minecraft.world.entity.EntityType.Builder.<Proyectil>of(Proyectil::new, net.minecraft.world.entity.MobCategory.MISC)
                    .sized(0.25F, 0.25F).clientTrackingRange(6).updateInterval(20).build(DarkCraftMod.MODID + ":proyectil"));
    public static final RegistryObject<net.minecraft.world.entity.EntityType<Maniqui>> MANIQUI = SERES.register("maniqui",
            () -> net.minecraft.world.entity.EntityType.Builder.<Maniqui>of(Maniqui::new, net.minecraft.world.entity.MobCategory.MISC)
                    .sized(0.7F, 1.9F).clientTrackingRange(10).build(DarkCraftMod.MODID + ":maniqui"));
    public static final RegistryObject<Item> OBJETO_MANIQUI = OBJETOS.register("maniqui",
            () -> new ObjetoManiqui(new Item.Properties().stacksTo(16)));

    public static final RegistryObject<SoundEvent> TAJO = sonido("combate.tajo"), TAJO_FUERTE = sonido("combate.tajo_fuerte"),
            GOLPE_CARNE = sonido("combate.golpe_carne"), GOLPE_MADERA = sonido("combate.golpe_madera"),
            BLOQUEAR = sonido("combate.bloquear"), DESVIO = sonido("combate.desvio"), GUARDIA_ROTA = sonido("combate.guardia_rota"),
            RODAR = sonido("combate.rodar"), PASO_ATRAS = sonido("combate.paso_atras"),
            SANGRADO = sonido("combate.sangrado"), VENENO = sonido("combate.veneno"),
            CRITICO = sonido("combate.critico"), DESCLAVAR = sonido("combate.desclavar"),
            // (parte 13d2) el antorchazo (la llama que corta el aire) y prenderse fuego
            LLAMARADA = sonido("combate.llamarada"), QUEMADURA = sonido("combate.quemadura"),
            // (parte 13e2) el arco y las flechas: coger una flecha de la aljaba, tensar, soltar, el silbido al pasar y clavarse en
            // carne, en madera o en piedra (y rebotar en un escudo)
            ENCOCAR = sonido("combate.encocar"), ARCO_TENSAR = sonido("combate.arco_tensar"), ARCO_SOLTAR = sonido("combate.arco_soltar"),
            FLECHA_VUELO = sonido("combate.flecha_vuelo"), FLECHA_CARNE = sonido("combate.flecha_carne"),
            FLECHA_MADERA = sonido("combate.flecha_madera"), FLECHA_PIEDRA = sonido("combate.flecha_piedra"),
            FLECHA_ESCUDO = sonido("combate.flecha_escudo"),
            // (parte 13e2b) la ballesta: el disparo, tirar de la cuerda al armarla y la cuerda que queda en la nuez
            BALLESTA_DISPARO = sonido("combate.ballesta_disparo"), BALLESTA_TENSAR = sonido("combate.ballesta_tensar"),
            BALLESTA_NUEZ = sonido("combate.ballesta_nuez"),
            // (parte 13f2a) el arma que arrastra el verdugo por el suelo
            ARRASTRE = sonido("combate.arrastre");

    public static final RegistryObject<CreativeModeTab> PESTANA = PESTANAS.register("armas", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.darkcraft.armas")).icon(() -> new ItemStack(ESPADA_LARGA.get()))
            .withTabsBefore(new ResourceLocation(DarkCraftMod.MODID, "bloques"))
            .displayItems((p, out) -> OBJETOS.getEntries().forEach(o -> {
                if (!(o.get() instanceof ArmaDistancia) && !(o.get() instanceof Municion) && o != FAROL_CARCELERO) out.accept(o.get());
            })).build());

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
