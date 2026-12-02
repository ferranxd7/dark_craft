package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * El ancla de un barco (parte 10w): un bloque invisible, sin choque, en la cubierta del barco; su entidad ({@link BarcoEntidad})
 * hace que el cliente dibuje el barco entero ({@code RenderBarco}). {@code diseno}: cual de {@link Barcos#DISENOS};
 * {@code facing}: hacia donde mira la proa (los disenos se hacen con la proa al norte).
 */
public class Barco extends BaseEntityBlock {
    public static final IntegerProperty DISENO = IntegerProperty.create("diseno", 0, 15);
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;

    public Barco(Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(DISENO, 0).setValue(FACING, Direction.NORTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(DISENO, FACING);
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

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState st) {
        return new BarcoEntidad(pos, st);
    }
}
