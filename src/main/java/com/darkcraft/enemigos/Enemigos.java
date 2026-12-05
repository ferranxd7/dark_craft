package com.darkcraft.enemigos;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Los enemigos de Dark Craft (parte 13b; el formulario de 60 de los enemigos de la Ciudad Portuaria, en {@code FORMULARIOS.md}):
 * sus tipos, sus sonidos y, para ponerlos a mano en el creativo, los objetos de invocarlos (pestana "Dark Craft · Enemigos").
 * El primero, el soldado hueco ({@link SoldadoHueco}); el segundo, el caballero acorazado ({@link CaballeroAcorazado}, parte 13c);
 * el tercero, el aldeano enloquecido ({@link AldeanoEnloquecido}, parte 13d); los tiradores, el ballestero y el arquero huecos
 * ({@link BallesteroHueco}, {@link ArqueroHueco}, parte 13e); el verdugo y el carcelero ({@link Verdugo}, {@link Carcelero}, parte 13f);
 * el perro de guerra ({@link PerroGuerra}, parte 13g); el caballero gigante ({@link CaballeroGigante}, parte 13h); y los minijefes:
 * el Segador ({@link Segador}, parte 13i).
 */
public final class Enemigos {
    private Enemigos() {}

    public static final DeferredRegister<EntityType<?>> SERES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, DarkCraftMod.MODID);
    public static final DeferredRegister<Item> OBJETOS = DeferredRegister.create(ForgeRegistries.ITEMS, DarkCraftMod.MODID);
    public static final DeferredRegister<SoundEvent> SONIDOS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, DarkCraftMod.MODID);
    public static final DeferredRegister<CreativeModeTab> PESTANAS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, DarkCraftMod.MODID);

    public static final RegistryObject<EntityType<SoldadoHueco>> SOLDADO_HUECO = SERES.register("soldado_hueco",
            () -> EntityType.Builder.<SoldadoHueco>of(SoldadoHueco::new, MobCategory.MONSTER).sized(0.62F, 1.95F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":soldado_hueco"));

    public static final RegistryObject<EntityType<CaballeroAcorazado>> CABALLERO_ACORAZADO = SERES.register("caballero_acorazado",
            () -> EntityType.Builder.<CaballeroAcorazado>of(CaballeroAcorazado::new, MobCategory.MONSTER).sized(0.68F, 2.0F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":caballero_acorazado"));

    public static final RegistryObject<EntityType<AldeanoEnloquecido>> ALDEANO_ENLOQUECIDO = SERES.register("aldeano_enloquecido",
            () -> EntityType.Builder.<AldeanoEnloquecido>of(AldeanoEnloquecido::new, MobCategory.MONSTER).sized(0.6F, 1.9F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":aldeano_enloquecido"));

    public static final RegistryObject<EntityType<BallesteroHueco>> BALLESTERO_HUECO = SERES.register("ballestero_hueco",
            () -> EntityType.Builder.<BallesteroHueco>of(BallesteroHueco::new, MobCategory.MONSTER).sized(0.62F, 1.95F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":ballestero_hueco"));

    public static final RegistryObject<EntityType<ArqueroHueco>> ARQUERO_HUECO = SERES.register("arquero_hueco",
            () -> EntityType.Builder.<ArqueroHueco>of(ArqueroHueco::new, MobCategory.MONSTER).sized(0.62F, 1.95F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":arquero_hueco"));

    public static final RegistryObject<EntityType<Verdugo>> VERDUGO = SERES.register("verdugo",
            () -> EntityType.Builder.<Verdugo>of(Verdugo::new, MobCategory.MONSTER).sized(0.72F, 1.98F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":verdugo"));

    public static final RegistryObject<EntityType<Carcelero>> CARCELERO = SERES.register("carcelero",
            () -> EntityType.Builder.<Carcelero>of(Carcelero::new, MobCategory.MONSTER).sized(0.72F, 1.95F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":carcelero"));

    public static final RegistryObject<EntityType<PerroGuerra>> PERRO_GUERRA = SERES.register("perro_guerra",
            () -> EntityType.Builder.<PerroGuerra>of(PerroGuerra::new, MobCategory.MONSTER).sized(0.85F, 0.95F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":perro_guerra"));

    /** El caballero gigante (parte 13h1): el doble de alto que un hombre. */
    public static final RegistryObject<EntityType<CaballeroGigante>> CABALLERO_GIGANTE = SERES.register("caballero_gigante",
            () -> EntityType.Builder.<CaballeroGigante>of(CaballeroGigante::new, MobCategory.MONSTER).sized(1.3F, 4.0F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":caballero_gigante"));

    /** El Segador (parte 13i1): el minijefe de los campos y las aldeas, con su guadana. */
    public static final RegistryObject<EntityType<Segador>> SEGADOR = SERES.register("segador",
            () -> EntityType.Builder.<Segador>of(Segador::new, MobCategory.MONSTER).sized(0.66F, 2.0F)
                    .clientTrackingRange(10).build(DarkCraftMod.MODID + ":segador"));

    public static final RegistryObject<Item> INVOCAR_SOLDADO_HUECO = OBJETOS.register("invocar_soldado_hueco",
            () -> new Invocar(SOLDADO_HUECO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_CABALLERO_ACORAZADO = OBJETOS.register("invocar_caballero_acorazado",
            () -> new Invocar(CABALLERO_ACORAZADO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_ALDEANO_ENLOQUECIDO = OBJETOS.register("invocar_aldeano_enloquecido",
            () -> new Invocar(ALDEANO_ENLOQUECIDO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_BALLESTERO_HUECO = OBJETOS.register("invocar_ballestero_hueco",
            () -> new Invocar(BALLESTERO_HUECO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_ARQUERO_HUECO = OBJETOS.register("invocar_arquero_hueco",
            () -> new Invocar(ARQUERO_HUECO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_VERDUGO = OBJETOS.register("invocar_verdugo",
            () -> new Invocar(VERDUGO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_CARCELERO = OBJETOS.register("invocar_carcelero",
            () -> new Invocar(CARCELERO::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_PERRO_GUERRA = OBJETOS.register("invocar_perro_guerra",
            () -> new Invocar(PERRO_GUERRA::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_CABALLERO_GIGANTE = OBJETOS.register("invocar_caballero_gigante",
            () -> new Invocar(CABALLERO_GIGANTE::get, new Item.Properties()));
    public static final RegistryObject<Item> INVOCAR_SEGADOR = OBJETOS.register("invocar_segador",
            () -> new Invocar(SEGADOR::get, new Item.Properties()));

    /**
     * Al deshacerse en ceniza, los pasos con la cota de malla y con las placas (de {@code tools/enemigos/enemigos.py}); los pasos
     * pesados del verdugo y las llaves del carcelero (parte 13f1).
     */
    public static final RegistryObject<SoundEvent> CENIZA = sonido("enemigos.ceniza"), PASOS_MALLA = sonido("enemigos.pasos_malla"),
            PASOS_PLACAS = sonido("enemigos.pasos_placas"), PASOS_PESADOS = sonido("enemigos.pasos_pesados"),
            LLAVES = sonido("enemigos.llaves");
    /** Los del perro de guerra (parte 13g1): el gruñido, el ladrido, el gañido al recibir un golpe, al morir y sus pasos. */
    public static final RegistryObject<SoundEvent> PERRO_GRUNIDO = sonido("enemigos.perro_grunido"),
            PERRO_LADRIDO = sonido("enemigos.perro_ladrido"), PERRO_GANIDO = sonido("enemigos.perro_ganido"),
            PERRO_MUERTE = sonido("enemigos.perro_muerte"), PERRO_PASOS = sonido("enemigos.perro_pasos"),
            // (parte 13g2: el chasquido de los dientes al morder y el rugido al saltar)
            PERRO_MORDISCO = sonido("enemigos.perro_mordisco"), PERRO_SALTO = sonido("enemigos.perro_salto");
    /**
     * Los del caballero gigante (parte 13h1): sus pasos (el golpe sordo en el suelo y las placas) y cuando da contra el suelo con
     * todo el cuerpo (al caer, el pisoton). Los pone el cliente cuando su animacion pisa ({@code client/enemigos/PasosGigante}).
     */
    public static final RegistryObject<SoundEvent> GIGANTE_PASO = sonido("enemigos.gigante_paso"),
            GIGANTE_CAIDA = sonido("enemigos.gigante_caida"),
            // (parte 13h2: el pisoton, con todo su peso)
            GIGANTE_PISOTON = sonido("enemigos.gigante_pisoton");
    /** Los pasos del Segador (parte 13i1): la coroza de paja que cruje. */
    public static final RegistryObject<SoundEvent> PAJA = sonido("enemigos.paja");

    public static final RegistryObject<CreativeModeTab> PESTANA = PESTANAS.register("enemigos", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.darkcraft.enemigos")).icon(() -> new ItemStack(INVOCAR_SOLDADO_HUECO.get()))
            .withTabsBefore(new ResourceLocation(DarkCraftMod.MODID, "armas"))
            .displayItems((p, out) -> OBJETOS.getEntries().forEach(o -> out.accept(o.get()))).build());

    private static RegistryObject<SoundEvent> sonido(String n) {
        return SONIDOS.register(n, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(DarkCraftMod.MODID, n)));
    }

    public static void registrar(IEventBus modBus) {
        SERES.register(modBus);
        OBJETOS.register(modBus);
        SONIDOS.register(modBus);
        PESTANAS.register(modBus);
        modBus.addListener((EntityAttributeCreationEvent e) -> {
            e.put(SOLDADO_HUECO.get(), SoldadoHueco.atributos().build());
            e.put(CABALLERO_ACORAZADO.get(), CaballeroAcorazado.atributos().build());
            e.put(ALDEANO_ENLOQUECIDO.get(), AldeanoEnloquecido.atributos().build());
            e.put(BALLESTERO_HUECO.get(), BallesteroHueco.atributos().build());
            e.put(ARQUERO_HUECO.get(), ArqueroHueco.atributos().build());
            e.put(VERDUGO.get(), Verdugo.atributos().build());
            e.put(CARCELERO.get(), Carcelero.atributos().build());
            e.put(PERRO_GUERRA.get(), PerroGuerra.atributos().build());
            e.put(CABALLERO_GIGANTE.get(), CaballeroGigante.atributos().build());
            e.put(SEGADOR.get(), Segador.atributos().build());
        });
    }

    /** El objeto de invocar a un enemigo: donde se pulsa aparece uno (como sale en el mundo: su arma y su armadura al azar). */
    public static final class Invocar extends Item {
        private final java.util.function.Supplier<EntityType<? extends net.minecraft.world.entity.Mob>> tipo;

        @SuppressWarnings("unchecked")
        public Invocar(java.util.function.Supplier<? extends EntityType<?>> tipo, Properties p) {
            super(p);
            this.tipo = () -> (EntityType<? extends net.minecraft.world.entity.Mob>) tipo.get();
        }

        @Override
        public InteractionResult useOn(UseOnContext c) {
            if (!(c.getLevel() instanceof ServerLevel sl)) return InteractionResult.SUCCESS;
            BlockPos p = c.getClickedPos();
            Direction d = c.getClickedFace();
            BlockPos donde = sl.getBlockState(p).getCollisionShape(sl, p).isEmpty() ? p : p.relative(d);
            var e = tipo.get().spawn(sl, c.getItemInHand(), c.getPlayer(), donde, MobSpawnType.SPAWN_EGG, true,
                    !p.equals(donde) && d == Direction.UP);
            if (e != null && c.getPlayer() != null) {
                e.setYRot(c.getPlayer().getYRot() + 180F);
                e.yBodyRot = e.yHeadRot = e.getYRot();
                if (!c.getPlayer().getAbilities().instabuild) c.getItemInHand().shrink(1);
            }
            return InteractionResult.CONSUME;
        }
    }
}
