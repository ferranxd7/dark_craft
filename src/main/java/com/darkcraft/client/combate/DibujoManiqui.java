package com.darkcraft.client.combate;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Maniqui;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * El maniqui de practicas en el cliente (parte 13a3): su modelo ({@code models/entity/maniqui.json}: el poste con los pies en
 * cruz, el cuerpo de paja atado con cuerdas, el travesano de los brazos y la cabeza de saco) girado hacia donde mira, que se
 * sacude al recibir un golpe (se inclina hacia atras y vuelve, como un tentetieso) y se pone rojo un momento.
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class DibujoManiqui extends EntityRenderer<Maniqui> {
    static final ResourceLocation MODELO = new ResourceLocation(DarkCraftMod.MODID, "entity/maniqui");

    DibujoManiqui(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.shadowRadius = 0.35F;
    }

    @SubscribeEvent
    public static void alRegistrarModelos(ModelEvent.RegisterAdditional e) {
        e.register(MODELO);
    }

    @SubscribeEvent
    public static void alRegistrarDibujos(EntityRenderersEvent.RegisterRenderers e) {
        e.registerEntityRenderer(Armas.MANIQUI.get(), DibujoManiqui::new);
    }

    @Override
    public void render(Maniqui m, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int luz) {
        BakedModel modelo = Minecraft.getInstance().getModelManager().getModel(MODELO);
        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(180F - Mth.rotLerp(pt, m.yBodyRotO, m.yBodyRot)));
        // la sacudida: hacia atras al recibir el golpe y vuelve meciendose
        float h = m.hurtTime - pt;
        if (h > 0) {
            float t = (10F - h) / 10F;
            float ang = (float) (Math.sin(t * Math.PI * 2.5) * Math.exp(-t * 2.2) * 16F);
            ps.mulPose(Axis.XP.rotationDegrees(-ang));
        }
        ps.translate(-0.5F, 0F, -0.5F);
        int overlay = LivingEntityRenderer.getOverlayCoords(m, 0F);
        Minecraft.getInstance().getBlockRenderer().getModelRenderer().renderModel(ps.last(),
                buf.getBuffer(RenderType.entityCutout(TextureAtlas.LOCATION_BLOCKS)), null, modelo, 1F, 1F, 1F, luz, overlay);
        ps.popPose();
        super.render(m, yaw, pt, ps, buf, luz);
    }

    @Override
    public ResourceLocation getTextureLocation(Maniqui m) {
        return TextureAtlas.LOCATION_BLOCKS;
    }
}
