package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.phys.BlockHitResult;

/**
 * La puerta del atajo (parte 12h4): una puerta (la reja o la puerta herrada: sus modelos son los de la puerta de la que toma
 * el aspecto) que solo se abre desde un lado y que, abierta, ya no se cierra: los atajos de las obras, que se abren desde
 * dentro despues de haber dado la vuelta larga. El lado bueno es el de detras de su {@code facing} (donde estaba quien la puso;
 * en las obras, lo ya recorrido); desde el otro dice "No se abre desde este lado" y suena el cerrojo. La redstone no la mueve.
 * En creativo, como una puerta cualquiera.
 */
public class PuertaAtajo extends DoorBlock {
    public PuertaAtajo(Properties p, BlockSetType tipo) {
        super(p, tipo);
    }

    /** Si algo esta del lado bueno de la puerta: detras de su facing (la puerta del juego se pone en la cara de quien la pone). */
    public static boolean ladoBueno(BlockState st, BlockPos pos, Entity e) {
        Direction f = st.getValue(FACING);
        double dx = e.getX() - (pos.getX() + 0.5), dz = e.getZ() - (pos.getZ() + 0.5);
        return dx * f.getStepX() + dz * f.getStepZ() < 0;
    }

    @Override
    public InteractionResult use(BlockState st, Level l, BlockPos pos, Player p, InteractionHand mano, BlockHitResult hit) {
        if (p.isCreative()) return super.use(st, l, pos, p, mano, hit);
        if (st.getValue(OPEN)) return InteractionResult.sidedSuccess(l.isClientSide);   // abierta, se queda abierta
        if (!ladoBueno(st, pos, p)) {
            if (!l.isClientSide) {
                p.displayClientMessage(Component.translatable("block.darkcraft.atajo.cerrado"), true);
                l.playSound(null, pos, type().doorClose(), SoundSource.BLOCKS, 0.8F, 0.55F);
            }
            return InteractionResult.sidedSuccess(l.isClientSide);
        }
        return super.use(st, l, pos, p, mano, hit);
    }

    @Override
    public void neighborChanged(BlockState st, Level l, BlockPos pos, Block b, BlockPos desde, boolean mueve) {
        // sin redstone: ni la abre ni la cierra
    }
}
