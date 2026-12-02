package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.HashMap;
import java.util.Map;

/**
 * Un tejado liso (parte 11b; 2-12-2026, respuesta 17: "los tejados, lisos, sin escalones"): una placa de pizarra a 2 por 1,
 * de medio bloque de grueso en vertical, con su envigado debajo; o, con {@code relleno}, la placa sobre el muro (el hastial
 * y el alero: el muro llega justo a la placa). Cada columna de la placa ocupa tres celdas ({@code nivel} 0, 1 y 2: k = -1, 0
 * y 1 desde el pie de la columna). El chapitel ({@link Chapitel}) es la aguja de las torrecillas: macizo, a 4 por 1.
 *
 * <p>Sin girar (mirando al este) la placa sube hacia el este; en las esquinas, hacia el este y hacia el sur. La altura de la
 * placa en (x, z) es T = s * w - k, con w = x (recta), max(x, z) (interior) o min(x, z) (exterior); su envigado, T - t. Los
 * modelos los escribe {@code tools/bloques/tejados.py} (ya girados; cargador {@code darkcraft:poligonos}); aqui, la forma
 * para chocar (ocho por ocho por ocho, con las mismas cuentas).
 */
public class Tejado extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final EnumProperty<Forma> FORMA = EnumProperty.create("forma", Forma.class);
    public static final IntegerProperty NIVEL = IntegerProperty.create("nivel", 0, 2);
    public static final EnumProperty<Relleno> RELLENO = EnumProperty.create("relleno", Relleno.class);
    static final int S = 2;
    static final double T = 0.5;

    public enum Forma implements StringRepresentable {
        RECTA("recta"), INTERIOR("interior"), EXTERIOR("exterior");
        private final String n;

        Forma(String n) {
            this.n = n;
        }

        @Override
        public String getSerializedName() {
            return n;
        }
    }

    public enum Relleno implements StringRepresentable {
        NO("no"), MACIZO("macizo"), CARCAVA("carcava"), SILLAR("sillar"), CAL("cal"), MADERA("madera");
        private final String n;

        Relleno(String n) {
            this.n = n;
        }

        @Override
        public String getSerializedName() {
            return n;
        }
    }

    private final Map<BlockState, VoxelShape> formas = new HashMap<>();

    public Tejado(Properties p) {
        super(p);
        registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH).setValue(FORMA, Forma.RECTA)
                .setValue(NIVEL, 1).setValue(RELLENO, Relleno.NO));
        for (BlockState st : getStateDefinition().getPossibleStates())
            formas.put(st, calcular(S, T, st.getValue(FORMA), st.getValue(NIVEL) - 1, st.getValue(RELLENO) != Relleno.NO,
                    st.getValue(FACING)));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, FORMA, NIVEL, RELLENO);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection());
    }

    @Override
    public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext ctx) {
        VoxelShape v = formas.get(st);
        return v != null ? v : Shapes.block();
    }

    @Override
    public boolean useShapeForLightOcclusion(BlockState st) {
        return true;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState st, BlockGetter nivel, BlockPos pos) {
        return false;
    }

    @Override
    public BlockState rotate(BlockState st, Rotation r) {
        return st.setValue(FACING, r.rotate(st.getValue(FACING)));
    }

    /** La forma de una pieza: ocho capas de ocho por ocho, cada celda llena si su centro esta dentro (las filas, de una vez). */
    static VoxelShape calcular(int s, double t, Forma forma, int k, boolean lleno, Direction facing) {
        final int n = 8;
        Direction cw = facing.getClockWise();
        VoxelShape v = Shapes.empty();
        for (int yy = 0; yy < n; yy++) {
            double y0 = yy / (double) n, y1 = (yy + 1) / (double) n, yc = (yy + 0.5) / n;
            for (int a = 0; a < n; a++) {
                int b = 0;
                while (b < n) {
                    while (b < n && !llena(s, t, forma, k, lleno, facing, cw, (a + 0.5) / n, yc, (b + 0.5) / n)) b++;
                    if (b >= n) break;
                    int b0 = b;
                    while (b < n && llena(s, t, forma, k, lleno, facing, cw, (a + 0.5) / n, yc, (b + 0.5) / n)) b++;
                    v = Shapes.or(v, Shapes.box(a / (double) n, y0, b0 / (double) n, (a + 1) / (double) n, y1, b / (double) n));
                }
            }
        }
        return v.optimize();
    }

    /** Si el punto (x, y, z) de la celda (en el mundo) esta dentro: lo lleva al modelo sin girar y mira la placa. */
    static boolean llena(int s, double t, Forma forma, int k, boolean lleno, Direction facing, Direction cw, double x, double y,
                         double z) {
        double lx = 0.5 + (x - 0.5) * facing.getStepX() + (z - 0.5) * facing.getStepZ();
        double lz = 0.5 + (x - 0.5) * cw.getStepX() + (z - 0.5) * cw.getStepZ();
        double w = switch (forma) {
            case RECTA -> lx;
            case INTERIOR -> Math.max(lx, lz);
            default -> Math.min(lx, lz);
        };
        double alto = s * w - k;
        return y < alto && (lleno || y > alto - t);
    }

    /**
     * El chapitel (parte 11b): la aguja de pizarra de las torrecillas, macizo y a 4 por 1; cada columna, cuatro celdas
     * ({@code nivel} 0 a 3).
     */
    public static class Chapitel extends Block {
        public static final IntegerProperty NIVEL4 = IntegerProperty.create("nivel", 0, 3);
        private final Map<BlockState, VoxelShape> formas = new HashMap<>();

        public Chapitel(Properties p) {
            super(p);
            registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH).setValue(FORMA, Forma.RECTA)
                    .setValue(NIVEL4, 1));
            for (BlockState st : getStateDefinition().getPossibleStates())
                formas.put(st, calcular(4, 0, st.getValue(FORMA), st.getValue(NIVEL4), true, st.getValue(FACING)));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, FORMA, NIVEL4);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection());
        }

        @Override
        public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext ctx) {
            VoxelShape v = formas.get(st);
            return v != null ? v : Shapes.block();
        }

        @Override
        public boolean useShapeForLightOcclusion(BlockState st) {
            return true;
        }

        @Override
        public boolean propagatesSkylightDown(BlockState st, BlockGetter nivel, BlockPos pos) {
            return false;
        }

        @Override
        public BlockState rotate(BlockState st, Rotation r) {
            return st.setValue(FACING, r.rotate(st.getValue(FACING)));
        }
    }
}
