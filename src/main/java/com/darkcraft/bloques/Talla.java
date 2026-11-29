package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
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
            f = i < v.length ? Voxeles.forma(v[i]) : Shapes.block();
            if (f.isEmpty()) f = Shapes.box(0.375, 0.375, 0.375, 0.625, 0.625, 0.625);
            formas[i] = f;
        }
        return f;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState st, BlockGetter nivel, BlockPos pos) {
        return false;
    }
}
