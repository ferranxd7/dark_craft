package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * El casco invisible de los barcos (parte 10w): lo que se pisa y no se ve (lo que se ve lo dibuja {@code RenderBarco},
 * meciendose). El entero tapa (asi el agua de alrededor no pinta sus caras contra el casco, que el barco dibujado cubre); la
 * losa y la escalera son las del juego, invisibles; la luz es la de los faroles del barco, sin choque.
 */
public class Casco extends Block {
    public Casco(Properties p) {
        super(p);
    }

    @Override
    public RenderShape getRenderShape(BlockState st) {
        return RenderShape.INVISIBLE;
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
