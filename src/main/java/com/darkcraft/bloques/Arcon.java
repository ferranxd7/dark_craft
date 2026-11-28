package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Un arcon (parte 8l): de roble, de hierro o del tesoro. Mira a quien lo pone, se abre con el clic derecho (la pantalla del
 * mod) y, mientras alguien lo tiene abierto, la tapa esta levantada. Los que guardan un botin sin abrir aun
 * ({@link #BRILLA}, lo ponen las estructuras) sueltan chispas doradas de vez en cuando; al abrirlo deja de brillar. Al
 * romperlo suelta lo que lleva.
 */
public class Arcon extends BaseEntityBlock {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final BooleanProperty ABIERTO = BooleanProperty.create("abierto");
    public static final BooleanProperty BRILLA = BooleanProperty.create("brilla");
    private static final VoxelShape FORMA = Block.box(1, 0, 1, 15, 14, 15);

    public Arcon(Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(ABIERTO, false).setValue(BRILLA, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, ABIERTO, BRILLA);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite());
    }

    @Override
    public BlockState rotate(BlockState st, Rotation r) {
        return st.setValue(FACING, r.rotate(st.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState st, Mirror m) {
        return st.rotate(m.getRotation(st.getValue(FACING)));
    }

    @Override
    public VoxelShape getShape(BlockState st, BlockGetter l, BlockPos pos, CollisionContext c) {
        return FORMA;
    }

    @Override
    public RenderShape getRenderShape(BlockState st) {
        return RenderShape.MODEL;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState st) {
        return new ArconEntidad(pos, st);
    }

    @Override
    @SuppressWarnings("deprecation")
    public InteractionResult use(BlockState st, Level l, BlockPos pos, Player pl, InteractionHand mano, BlockHitResult hit) {
        if (l.isClientSide) return InteractionResult.SUCCESS;
        if (l.getBlockEntity(pos) instanceof ArconEntidad a) {
            if (st.getValue(BRILLA)) l.setBlock(pos, st.setValue(BRILLA, false), 3);
            pl.openMenu(a);
        }
        return InteractionResult.CONSUME;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void tick(BlockState st, ServerLevel l, BlockPos pos, RandomSource r) {
        if (l.getBlockEntity(pos) instanceof ArconEntidad a) a.recontar();
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onRemove(BlockState st, Level l, BlockPos pos, BlockState nuevo, boolean mueve) {
        if (!st.is(nuevo.getBlock())) {
            if (l.getBlockEntity(pos) instanceof ArconEntidad a) {
                Containers.dropContents(l, pos, a);
                l.updateNeighbourForOutputSignal(pos, this);
            }
            super.onRemove(st, l, pos, nuevo, mueve);
        }
    }

    @Override
    public void animateTick(BlockState st, Level l, BlockPos pos, RandomSource r) {
        if (!st.getValue(BRILLA) || r.nextInt(4) != 0) return;
        double x = pos.getX() + 0.15 + r.nextDouble() * 0.7, z = pos.getZ() + 0.15 + r.nextDouble() * 0.7;
        l.addParticle(Fuegos.chispa("sagrado"), x, pos.getY() + 0.9, z, 0.0, 0.015 + r.nextDouble() * 0.02, 0.0);
    }

    @Override
    @SuppressWarnings("deprecation")
    public boolean hasAnalogOutputSignal(BlockState st) {
        return true;
    }

    @Override
    @SuppressWarnings("deprecation")
    public int getAnalogOutputSignal(BlockState st, Level l, BlockPos pos) {
        return net.minecraft.world.inventory.AbstractContainerMenu.getRedstoneSignalFromBlockEntity(l.getBlockEntity(pos));
    }
}
