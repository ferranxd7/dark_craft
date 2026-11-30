package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * La piedra tallada pixel a pixel (fase 3, forma {@code *} del catalogo): una familia de piezas ({@code talla_carcava}...)
 * con la propiedad {@code pieza} (de 0 a las que haya). Cada pieza son 16 x 16 x 16 voxeles ({@link Voxeles}), ya girada
 * (cada giro que se usa es otra pieza): su modelo lo hace el cliente ({@code client/bloques/ModeloTalla}) y su forma sale de
 * los mismos voxeles. Las pone el generador con las obras (la Prision de Carcava...); suelta la pieza 0.
 */
public class Talla extends Block {
    private static int siguientes;

    private final String familia;
    private final IntegerProperty pieza;
    private final VoxelShape[] formas;

    /** Una talla de `piezas` piezas (el numero hace falta antes de crear el bloque: va en sus estados). */
    public static Talla crear(Properties p, String familia, int piezas) {
        siguientes = Math.max(1, piezas);
        return new Talla(p, familia);
    }

    private Talla(Properties p, String familia) {
        super(p);
        this.familia = familia;
        this.pieza = (IntegerProperty) getStateDefinition().getProperty("pieza");
        this.formas = new VoxelShape[pieza.getPossibleValues().size()];
        registerDefaultState(defaultBlockState().setValue(pieza, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(IntegerProperty.create("pieza", 0, siguientes - 1));
    }

    public IntegerProperty pieza() {
        return pieza;
    }

    @Override
    public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext ctx) {
        int i = st.getValue(pieza);
        VoxelShape f = formas[i];
        if (f == null) {
            byte[][] v = Voxeles.de(familia);
            f = i < v.length ? forma(v[i]) : Shapes.block();
            if (f.isEmpty()) f = Shapes.box(0.375, 0.375, 0.375, 0.625, 0.625, 0.625);
            formas[i] = f;
        }
        return f;
    }

    /**
     * La forma de una pieza: los voxeles llenos juntados en cajas (a lo largo de z, luego de x y luego de y), a la mitad de
     * resolucion (cajas de 2 voxeles: basta para chocar y apuntar, y son muchas menos).
     */
    public static VoxelShape forma(byte[] v) {
        final int n = 8;
        boolean[] lleno = new boolean[n * n * n];
        for (int x = 0; x < n; x++)
            for (int y = 0; y < n; y++)
                for (int z = 0; z < n; z++) {
                    int c = 0;
                    for (int dx = 0; dx < 2; dx++)
                        for (int dy = 0; dy < 2; dy++)
                            for (int dz = 0; dz < 2; dz++) if (Voxeles.en(v, 2 * x + dx, 2 * y + dy, 2 * z + dz) != 0) c++;
                    lleno[(x * n + y) * n + z] = c >= 4;
                }
        boolean[] usado = new boolean[n * n * n];
        VoxelShape forma = Shapes.empty();
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
                for (int z = 0; z < n; z++) {
                    int i = (x * n + y) * n + z;
                    if (!lleno[i] || usado[i]) continue;
                    int z1 = z;
                    while (z1 + 1 < n && lleno[(x * n + y) * n + z1 + 1] && !usado[(x * n + y) * n + z1 + 1]) z1++;
                    int x1 = x;
                    seguir:
                    while (x1 + 1 < n) {
                        for (int zz = z; zz <= z1; zz++) {
                            int j = ((x1 + 1) * n + y) * n + zz;
                            if (!lleno[j] || usado[j]) break seguir;
                        }
                        x1++;
                    }
                    int y1 = y;
                    subir:
                    while (y1 + 1 < n) {
                        for (int xx = x; xx <= x1; xx++)
                            for (int zz = z; zz <= z1; zz++) {
                                int j = (xx * n + y1 + 1) * n + zz;
                                if (!lleno[j] || usado[j]) break subir;
                            }
                        y1++;
                    }
                    for (int xx = x; xx <= x1; xx++)
                        for (int yy = y; yy <= y1; yy++)
                            for (int zz = z; zz <= z1; zz++) usado[(xx * n + yy) * n + zz] = true;
                    forma = Shapes.joinUnoptimized(forma, Shapes.box(x / 8.0, y / 8.0, z / 8.0, (x1 + 1) / 8.0, (y1 + 1) / 8.0,
                            (z1 + 1) / 8.0), BooleanOp.OR);
                }
        return forma.optimize();
    }

    @Override
    public boolean propagatesSkylightDown(BlockState st, BlockGetter nivel, BlockPos pos) {
        return false;
    }
}
