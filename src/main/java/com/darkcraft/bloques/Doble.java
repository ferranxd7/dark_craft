package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.EnumMap;
import java.util.Map;

/**
 * Lo que ocupa dos bloques tumbado (parte 8o, forma {@code $}: las camas y el sarcofago), como la cama del juego pero sin
 * dormir: los pies donde se pone y la cabecera en el bloque de delante (hacia donde mira quien lo pone, {@code facing});
 * si falta una mitad, la otra se va. Solo suelta algo la mitad de los pies (su botin); en creativo, romper una quita la otra
 * sin soltar nada.
 */
public class Doble extends HorizontalDirectionalBlock {
    public static final EnumProperty<BedPart> PARTE = BlockStateProperties.BED_PART;
    private final Map<Direction, VoxelShape> formas = new EnumMap<>(Direction.class);

    public Doble(Properties p, VoxelShape norte) {
        super(p);
        for (Direction d : Direction.Plane.HORIZONTAL) formas.put(d, Mueble.girar(norte, d));
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(PARTE, BedPart.FOOT));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, PARTE);
    }

    /** Hacia donde esta la otra mitad. */
    private static Direction haciaLaOtra(BlockState st) {
        return st.getValue(PARTE) == BedPart.FOOT ? st.getValue(FACING) : st.getValue(FACING).getOpposite();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        Direction d = c.getHorizontalDirection();
        BlockPos otra = c.getClickedPos().relative(d);
        Level nivel = c.getLevel();
        return nivel.getBlockState(otra).canBeReplaced(c) && nivel.getWorldBorder().isWithinBounds(otra)
                ? defaultBlockState().setValue(FACING, d) : null;
    }

    @Override
    public void setPlacedBy(Level nivel, BlockPos pos, BlockState st, LivingEntity quien, ItemStack objeto) {
        super.setPlacedBy(nivel, pos, st, quien, objeto);
        if (!nivel.isClientSide) {
            BlockPos otra = pos.relative(st.getValue(FACING));
            nivel.setBlock(otra, st.setValue(PARTE, BedPart.HEAD), 3);
            nivel.blockUpdated(pos, Blocks.AIR);
            st.updateNeighbourShapes(nivel, pos, 3);
        }
    }

    @Override
    public BlockState updateShape(BlockState st, Direction d, BlockState vecino, LevelAccessor nivel, BlockPos pos, BlockPos vecinoPos) {
        if (d == haciaLaOtra(st))
            return vecino.is(this) && vecino.getValue(PARTE) != st.getValue(PARTE) ? st : Blocks.AIR.defaultBlockState();
        return super.updateShape(st, d, vecino, nivel, pos, vecinoPos);
    }

    @Override
    public void playerWillDestroy(Level nivel, BlockPos pos, BlockState st, Player quien) {
        if (!nivel.isClientSide && quien.isCreative()) {
            BlockPos otra = pos.relative(haciaLaOtra(st));
            BlockState o = nivel.getBlockState(otra);
            if (o.is(this) && o.getValue(PARTE) != st.getValue(PARTE)) {
                nivel.setBlock(otra, Blocks.AIR.defaultBlockState(), 35);
                nivel.levelEvent(quien, 2001, otra, Block.getId(o));
            }
        }
        super.playerWillDestroy(nivel, pos, st, quien);
    }

    @Override
    public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext c) {
        return formas.get(st.getValue(FACING));
    }
}
