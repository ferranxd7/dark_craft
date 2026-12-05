package com.darkcraft.client.combate;

import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Proyectil;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/**
 * Dibuja lo que tiran los tiradores (parte 13e2): el dibujo de su objeto (la flecha o el virote, de {@code tools/combate/armas3d.py},
 * con la punta hacia su +z) girado hacia donde va, como las flechas del juego; al clavarse tiembla un poco y se mete solo la punta
 * (el juego deja la mitad dentro).
 */
public class DibujoProyectil extends EntityRenderer<Proyectil> {
    private ItemStack flecha, virote;

    public DibujoProyectil(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public void render(Proyectil e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int luz) {
        if (flecha == null) {
            flecha = new ItemStack(Armas.FLECHA.get());
            virote = new ItemStack(Armas.VIROTE.get());
        }
        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(Mth.lerp(pt, e.yRotO, e.getYRot()) - 90F));
        ps.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(pt, e.xRotO, e.getXRot())));
        float tiembla = e.shakeTime - pt;
        if (tiembla > 0F) ps.mulPose(Axis.ZP.rotationDegrees(-Mth.sin(tiembla * 3F) * tiembla));
        ps.mulPose(Axis.YP.rotationDegrees(90F));
        // (clavada: hacia atras, que solo se meta la punta: unos 2 pixeles)
        if (e.clavado()) ps.translate(0F, 0F, -(e.tipo() == Proyectil.VIROTE ? 1.2F : 4.2F) / 16F);
        Minecraft.getInstance().getItemRenderer().renderStatic(e.tipo() == Proyectil.VIROTE ? virote : flecha, ItemDisplayContext.NONE,
                luz, OverlayTexture.NO_OVERLAY, ps, buf, e.level(), e.getId());
        ps.popPose();
        super.render(e, yaw, pt, ps, buf, luz);
    }

    @Override
    public ResourceLocation getTextureLocation(Proyectil e) {
        return InventoryMenu.BLOCK_ATLAS;
    }
}
