package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.function.Supplier;

/**
 * Una rampa (parte 10a; 29-11-2026 por la noche, respuestas 46-50): una cuna de 45 grados de hierba, tierra, arena, nieve o
 * roca. Es una escalera del juego (las mismas propiedades —{@code facing}, {@code half}, {@code shape}— y la misma manera de
 * juntarse con las de al lado, con sus esquinas de dentro y de fuera), pero inclinada: se sube andando sin saltar. El modelo
 * lo hace el cliente ({@code client/bloques/ModeloRampa}, con las tres formas de {@code bloques.py}: recta, interior y
 * exterior, giradas como las de la escalera); aqui, la forma para chocar y el contorno: ocho capas de 2 pixeles.
 *
 * <p>Sin girar (como la escalera del juego mirando al este), la altura en (x, z) es: recta, x; interior, max(x, z);
 * exterior, min(x, z). Los giros (x 0 o 180 y y en grados) son los de {@code estado_escalera} de {@code bloques.py}.
 */
public class Rampa extends StairBlock {
    private static final VoxelShape[] FORMAS = new VoxelShape[4 * 2 * 5];

    public Rampa(Supplier<BlockState> base, Properties p) {
        super(base, p);
    }

    @Override
    public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext ctx) {
        return forma(st.getValue(FACING), st.getValue(HALF), st.getValue(SHAPE));
    }

    public static VoxelShape forma(Direction facing, Half half, StairsShape shape) {
        int i = (facing.get2DDataValue() * 2 + half.ordinal()) * 5 + shape.ordinal();
        VoxelShape v = FORMAS[i];
        if (v == null) FORMAS[i] = v = calcular(facing, half, shape);
        return v;
    }

    /** El modelo (0 recta, 1 interior, 2 exterior), el giro en x (0 o 180) y el giro en y (grados), como en el estado. */
    public static int[] giro(Direction facing, Half half, StairsShape shape) {
        int y = switch (facing) {
            case EAST -> 0;
            case SOUTH -> 90;
            case WEST -> 180;
            default -> 270;
        };
        int modelo = shape == StairsShape.STRAIGHT ? 0
                : shape == StairsShape.INNER_LEFT || shape == StairsShape.INNER_RIGHT ? 1 : 2;
        boolean izquierda = shape == StairsShape.INNER_LEFT || shape == StairsShape.OUTER_LEFT;
        boolean derecha = shape == StairsShape.INNER_RIGHT || shape == StairsShape.OUTER_RIGHT;
        if (half == Half.BOTTOM && izquierda) y -= 90;
        if (half == Half.TOP && derecha) y += 90;
        return new int[]{modelo, half == Half.TOP ? 180 : 0, Math.floorMod(y, 360)};
    }

    /** La altura (0-1) del modelo sin girar en (x, z). */
    public static double altura(int modelo, double x, double z) {
        return switch (modelo) {
            case 0 -> x;
            case 1 -> Math.max(x, z);
            default -> Math.min(x, z);
        };
    }

    /** Lleva un punto del bloque (0-1) al modelo sin girar: deshace el giro en y y luego el de x. */
    static double[] alModelo(double x, double y, double z, int gx, int gy) {
        double mx, mz;
        switch (gy) {
            case 90 -> { mx = z; mz = 1 - x; }
            case 180 -> { mx = 1 - x; mz = 1 - z; }
            case 270 -> { mx = 1 - z; mz = x; }
            default -> { mx = x; mz = z; }
        }
        double my = y;
        if (gx == 180) {
            my = 1 - y;
            mz = 1 - mz;
        }
        return new double[]{mx, my, mz};
    }

    private static VoxelShape calcular(Direction facing, Half half, StairsShape shape) {
        int[] g = giro(facing, half, shape);
        final int n = 8;
        VoxelShape v = Shapes.empty();
        for (int k = 0; k < n; k++) {
            double y0 = k / (double) n, y1 = (k + 1) / (double) n, yc = (k + 0.5) / n;
            for (int a = 0; a < n; a++) {
                // en cada fila, el tramo seguido de celdas llenas, de una vez
                int b = 0;
                while (b < n) {
                    while (b < n && !llena(g, (a + 0.5) / n, yc, (b + 0.5) / n)) b++;
                    if (b >= n) break;
                    int b0 = b;
                    while (b < n && llena(g, (a + 0.5) / n, yc, (b + 0.5) / n)) b++;
                    v = Shapes.or(v, Shapes.box(a / (double) n, y0, b0 / (double) n, (a + 1) / (double) n, y1, b / (double) n));
                }
            }
        }
        return v.optimize();
    }

    private static boolean llena(int[] g, double x, double y, double z) {
        double[] m = alModelo(x, y, z, g[1], g[2]);
        return m[1] < altura(g[0], m[0], m[2]);
    }
}
