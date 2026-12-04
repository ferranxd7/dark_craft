package com.darkcraft.combate;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;

/** El objeto que pone un maniqui de practicas donde se usa (mirando a quien lo pone). */
public class ObjetoManiqui extends Item {
    public ObjetoManiqui(Properties p) {
        super(p);
    }

    @Override
    public InteractionResult useOn(UseOnContext ctx) {
        if (!(ctx.getLevel() instanceof ServerLevel sl)) return InteractionResult.SUCCESS;
        BlockPos sitio = ctx.getClickedPos().relative(ctx.getClickedFace());
        Maniqui m = Armas.MANIQUI.get().create(sl);
        if (m == null) return InteractionResult.FAIL;
        float yaw = ctx.getPlayer() != null ? ctx.getPlayer().getYRot() + 180F : 0F;
        m.moveTo(sitio.getX() + 0.5, sitio.getY(), sitio.getZ() + 0.5, yaw, 0F);
        m.setYHeadRot(yaw);
        m.setYBodyRot(yaw);
        if (!sl.noCollision(m)) return InteractionResult.FAIL;
        sl.addFreshEntity(m);
        if (ctx.getPlayer() == null || !ctx.getPlayer().getAbilities().instabuild) ctx.getItemInHand().shrink(1);
        return InteractionResult.CONSUME;
    }
}
