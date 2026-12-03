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
    public static final String[] DISENOS = {"galeon", "carabela", "barca", "bote", "galeon_armando", "galeon_obra"};

    /**
     * Las rutas de los barcos que navegan (parte 11a: "alguno navegando"): elipses en el mar de delante del puerto, en
     * coordenadas del mundo. {@code cx, cz}: el centro; {@code a, b}: los radios (de este a oeste y de norte a sur, antes de
     * girar); {@code giro}: lo que se gira la elipse (radianes); {@code vel}: bloques por segundo; {@code sentido}: 1 o -1;
     * {@code fase}: donde empieza; {@code escora}: lo que se tumba de lado con el viento (grados).
     */
    public record Ruta(double cx, double cz, double a, double b, double giro, double vel, int sentido, double fase,
                       float escora) {
        /** La vuelta entera (Ramanujan) en segundos. */
        public double periodo() {
            double p = Math.PI * (3 * (a + b) - Math.sqrt((3 * a + b) * (a + 3 * b)));
            return p / vel;
        }

        /** El segundo en que el barco pasa por el angulo {@code th} de la elipse (para las pruebas). */
        public double segundoEn(double th) {
            double v = (th - fase) / (2 * Math.PI * sentido);
            return (v - Math.floor(v)) * periodo();
        }

        /** Donde esta el barco en el segundo {@code t}: {x, z, hacia donde va x, hacia donde va z (unitario)}. */
        public double[] en(double t) {
            double th = sentido * 2 * Math.PI * t / periodo() + fase;
            double ex = a * Math.cos(th), ez = b * Math.sin(th);
            double tx = -a * Math.sin(th) * sentido, tz = b * Math.cos(th) * sentido;
            double c = Math.cos(giro), s = Math.sin(giro);
            double x = cx + ex * c - ez * s, z = cz + ex * s + ez * c;
            double hx = tx * c - tz * s, hz = tx * s + tz * c;
            double n = Math.sqrt(hx * hx + hz * hz);
            return new double[]{x, z, hx / n, hz / n};
        }
    }

    /** Las rutas (la 0, ninguna): la carabela que entra y sale de la bocana, el galeon de fuera y la barca que pesca cerca de
     * la costa del sur. En el mar hondo (16 o mas) de delante del puerto, lejos del rompeolas, de los pantalanes y unas de
     * otras. */
    public static final Ruta[] RUTAS = {
            null,
            new Ruta(11540, -3900, 80, 260, 0.0, 2.6, 1, 0.0, 3.5F),
            new Ruta(11820, -3800, 150, 420, 0.0, 2.3, -1, 1.7, 2.5F),
            new Ruta(11520, -3450, 50, 120, 0.0, 1.5, 1, 4.1, 4.0F),
    };

    /**
     * Las anclas de los barcos que navegan (las pone {@code tools/estructuras/barcos.py}, {@code NAVEGAN}): el cliente mira
     * cada segundo si estan cargadas y pone por cada una un {@link BarcoNavegante} (build 114: dibujados por el ancla, no se
     * veian cuando el trozo del ancla, enterrada, no estaba a la vista).
     */
    public static final net.minecraft.core.BlockPos[] ANCLAS_NAVEGAN = {
            new net.minecraft.core.BlockPos(11400, 49, -3900), new net.minecraft.core.BlockPos(11400, 49, -3800),
            new net.minecraft.core.BlockPos(11400, 29, -3450)};

    /**
     * La altura del agua del mar (lo de arriba del agua: el agua llega hasta el bloque 63 y su cara de arriba queda a 63,89):
     * el pivote (la linea de flotacion) de los barcos que navegan va ahi. (Hasta la parte 12a era 62,9: los barcos iban un
     * bloque mas hundidos de lo que tocaba.)
     */
    public static final double AGUA = 63.9;

    /** (las pruebas) si no es negativo, el reloj de los barcos que navegan se queda en este segundo. */
    public static volatile double pruebaSegundos = -1;

    public static final DeferredRegister<Block> BLOQUES = DeferredRegister.create(ForgeRegistries.BLOCKS, DarkCraftMod.MODID);
    public static final DeferredRegister<BlockEntityType<?>> ENTIDADES = DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES, DarkCraftMod.MODID);
    public static final DeferredRegister<net.minecraft.world.entity.EntityType<?>> SERES =
            DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, DarkCraftMod.MODID);
    /** El barco que navega (parte 11a): solo del cliente, lo que dibuja el barco por su ruta. */
    public static final RegistryObject<net.minecraft.world.entity.EntityType<BarcoNavegante>> NAVEGANTE = SERES.register(
            "barco_navegante", () -> net.minecraft.world.entity.EntityType.Builder.<BarcoNavegante>of(BarcoNavegante::new,
                    net.minecraft.world.entity.MobCategory.MISC).sized(1F, 1F).noSave().noSummon().clientTrackingRange(16)
                    .build("barco_navegante"));

    private static BlockBehaviour.Properties props() {
        // como el fondo del mundo: no se rompe, no suelta nada, no lo empuja nada
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).sound(SoundType.WOOD).strength(-1.0F, 3600000.0F)
                .noLootTable().isValidSpawn((st, l, p, t) -> false).pushReaction(PushReaction.BLOCK);
    }

    public static final RegistryObject<Block> BARCO = BLOQUES.register("barco",
            () -> new Barco(props().noCollission().noOcclusion()));
    /** (Parte 12a) Sin tapar nada: el agua de debajo pinta su superficie y lo de al lado sus caras. */
    public static final RegistryObject<Block> CASCO = BLOQUES.register("casco", () -> new Casco(props().noOcclusion()));
    /** El casco de los barcos en tierra (parte 11a): no tapa las caras de lo de al lado ni la luz. */
    public static final RegistryObject<Block> CASCO_SECO = BLOQUES.register("casco_seco", () -> new Casco(props().noOcclusion()));
    public static final RegistryObject<Block> CASCO_LOSA = BLOQUES.register("casco_losa",
            () -> new Casco.Losa(props().noOcclusion()));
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
        SERES.register(bus);
    }
}
