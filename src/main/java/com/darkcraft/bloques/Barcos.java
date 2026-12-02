package com.darkcraft.bloques;

import com.darkcraft.DarkCraftMod;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Los barcos que se mecen amarrados (parte 10w; respuestas 33 a 36 del formulario de 50: "unos 10 barcos, galeones y
 * barcas", "que se mecen amarrados", "que se pueda subir"). Un barco son dos cosas:
 * <ul>
 * <li>lo que se ve: el ancla del barco ({@link Barco}, un bloque invisible con su entidad, {@link BarcoEntidad}) en su cubierta,
 * y en el cliente {@code RenderBarco} dibuja el barco entero (su diseno, {@code darkcraft/barcos/<nombre>.bin} y {@code .txt}:
 * los bloques, los palos, las cuerdas y las velas) meciendose despacio alrededor de la linea del agua;</li>
 * <li>lo que se pisa: el casco invisible ({@link Casco}: entero, losa, escalera; y la luz de sus faroles), quieto, en el sitio
 * de cada bloque del diseno que tiene choque. El vaiven es pequeno (de 1 a 3 grados): los pies casi no se separan de la
 * cubierta que se ve.</li>
 * </ul>
 * Los pone la obra {@code puerto_barcos} ({@code tools/estructuras/barcos.py}). Sin objeto ni pestana: solo los ponen las obras.
 */
public final class Barcos {
    private Barcos() {}

    /** Los disenos (el numero de cada uno es la propiedad {@code diseno} del ancla). */
    public static final String[] DISENOS = {"galeon", "carabela", "barca", "bote", "galeon_armando"};

    public static final DeferredRegister<Block> BLOQUES = DeferredRegister.create(ForgeRegistries.BLOCKS, DarkCraftMod.MODID);
    public static final DeferredRegister<BlockEntityType<?>> ENTIDADES = DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES, DarkCraftMod.MODID);

    private static BlockBehaviour.Properties props() {
        // como el fondo del mundo: no se rompe, no suelta nada, no lo empuja nada
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).sound(SoundType.WOOD).strength(-1.0F, 3600000.0F)
                .noLootTable().isValidSpawn((st, l, p, t) -> false).pushReaction(PushReaction.BLOCK);
    }

    public static final RegistryObject<Block> BARCO = BLOQUES.register("barco",
            () -> new Barco(props().noCollission().noOcclusion()));
    public static final RegistryObject<Block> CASCO = BLOQUES.register("casco", () -> new Casco(props()));
    public static final RegistryObject<Block> CASCO_LOSA = BLOQUES.register("casco_losa", () -> new Casco.Losa(props()));
    public static final RegistryObject<Block> CASCO_ESCALERA = BLOQUES.register("casco_escalera",
            () -> new Casco.Escalera(props().noOcclusion()));
    public static final RegistryObject<Block> CASCO_LUZ = BLOQUES.register("casco_luz",
            () -> new Casco.Luz(props().noCollission().noOcclusion().lightLevel(st -> 13)));

    @SuppressWarnings("DataFlowIssue")
    public static final RegistryObject<BlockEntityType<BarcoEntidad>> ENTIDAD = ENTIDADES.register("barco",
            () -> BlockEntityType.Builder.of(BarcoEntidad::new, BARCO.get()).build(null));

    public static void registrar(IEventBus bus) {
        BLOQUES.register(bus);
        ENTIDADES.register(bus);
    }
}
