package com.darkcraft.bloques;

import com.darkcraft.DarkCraftMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Lo que guardan cosas (parte 8l): el tipo de entidad de los arcones ({@link ArconEntidad}) y su menu (el de los arcones del
 * juego, de tres filas, pero con un tipo propio: asi el cliente le pone la pantalla del mod, {@code PantallaArcon}).
 */
public final class Contenedores {
    private Contenedores() {}

    /** Los arcones (sus ids): de roble, de hierro y el del tesoro. */
    public static final String[] ARCONES = {"arcon_roble", "arcon_hierro", "arcon_oro"};

    public static final DeferredRegister<BlockEntityType<?>> ENTIDADES = DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES, DarkCraftMod.MODID);
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, DarkCraftMod.MODID);

    @SuppressWarnings("DataFlowIssue")
    public static final RegistryObject<BlockEntityType<ArconEntidad>> ARCON = ENTIDADES.register("arcon",
            () -> BlockEntityType.Builder.of(ArconEntidad::new, Bloques.de(ARCONES[0]), Bloques.de(ARCONES[1]), Bloques.de(ARCONES[2])).build(null));

    public static final RegistryObject<MenuType<ChestMenu>> MENU_ARCON = MENUS.register("arcon",
            () -> new MenuType<>((id, inv) -> new ChestMenu(Contenedores.MENU_ARCON.get(), id, inv, new SimpleContainer(27), 3), FeatureFlags.DEFAULT_FLAGS));

    public static void registrar(IEventBus bus) {
        ENTIDADES.register(bus);
        MENUS.register(bus);
    }
}
