package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * El casco invisible de los barcos (parte 10w): lo que se pisa y no se ve (lo que se ve lo dibuja {@code RenderBarco},
 * meciendose). La losa y la escalera son las del juego, invisibles; la luz es la de los faroles del barco, sin choque.
 *
 * <p>(Parte 12a, 3-12-2026: "el agua alrededor del barco se ve como si fueran bloques invisibles".) Lo que queda bajo el agua va
 * **anegado** ({@code waterlogged}: el agua sigue por dentro del casco y su superficie no tiene el hueco del casco) y ninguno
 * tapa (sin {@code noOcclusion} el agua de debajo no pintaba su cara de arriba y lo de al lado no pintaba sus caras contra el
 * casco: por esos huecos se veia lo de detras).</p>
 */
public class Casco extends Block implements SimpleWaterloggedBlock {
    public static final BooleanProperty WATERLOGGED = BlockStateProperties.WATERLOGGED;

    public Casco(Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(WATERLOGGED, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(WATERLOGGED);
    }

    @Override
    @SuppressWarnings("deprecation")
    public FluidState getFluidState(BlockState st) {
        return st.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(st);
    }

    @Override
    public RenderShape getRenderShape(BlockState st) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState st, BlockGetter nivel, BlockPos pos) {
        return !st.getValue(WATERLOGGED);
    }

    /** La losa (arriba o abajo). */
    public static class Losa extends SlabBlock {
        public Losa(Properties p) {
            super(p);
        }

        @Override
        public RenderShape getRenderShape(BlockState st) {
            return RenderShape.INVISIBLE;
        }
    }

    /** La escalera (como la del juego: se juntan igual). */
    public static class Escalera extends StairBlock {
        public Escalera(Properties p) {
            super(() -> Barcos.CASCO.get().defaultBlockState(), p);
        }

        @Override
        public RenderShape getRenderShape(BlockState st) {
            return RenderShape.INVISIBLE;
        }
    }

    /** La luz de un farol del barco: sin choque ni forma. */
    public static class Luz extends Block {
        public Luz(Properties p) {
            super(p);
        }

        @Override
        public RenderShape getRenderShape(BlockState st) {
            return RenderShape.INVISIBLE;
        }

        @Override
        public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext ctx) {
            return Shapes.empty();
        }

        @Override
        public boolean propagatesSkylightDown(BlockState st, BlockGetter nivel, BlockPos pos) {
            return true;
        }
    }
}
