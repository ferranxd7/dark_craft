package com.darkcraft.client.enemigos;

import com.darkcraft.client.bloques.TexturaBarco;
import com.darkcraft.client.cuerpo.DibujoMalla;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Huesos;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.SoldadoHueco;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector4f;

/**
 * Dibuja al soldado hueco (parte 13b1): su malla ({@link DatosCuerpo} "soldado_hueco": el cuerpo con su armadura, de
 * {@code tools/enemigos/hueco.py}) con la pose de su {@link AnimadorHueco} y su textura (suelta, con sus mipmaps:
 * {@link TexturaBarco}), el casco que lleva, los ojos que brillan (a plena luz y con su halo, que se suma: de noche se ven de
 * lejos), lo que lleva en las manos (las armas y el escudo de Dark Craft, en el puno) y, al morir, la ceniza (cara a cara:
 * {@link DibujoMalla}); sin el rojo del juego al recibir un golpe (parte 13b2).
 */
public class DibujoHueco extends EntityRenderer<SoldadoHueco> {
    private static Matrix4f[] mats;

    public DibujoHueco(EntityRendererProvider.Context c) {
        super(c);
        shadowRadius = 0.42F;
    }

    static ResourceLocation textura() {
        return TexturaBarco.de("darkcraft:entity/soldado_hueco");
    }

    @Override
    public ResourceLocation getTextureLocation(SoldadoHueco e) {
        return textura();
    }

    /** Lo que va de la ceniza al morir (0 a 1): cuando ya esta tendido (al recibir un critico, cuando acaba de caer). */
    public static float ceniza(SoldadoHueco e, float pt) {
        float desde = e.caeTicks() - 6;
        if (e.deathTime <= 0 || e.deathTime + pt < desde) return 0F;
        return Mth.clamp((e.deathTime + pt - desde) / (SoldadoHueco.CENIZA + 2F), 0F, 1F);
    }

    @Override
    public void render(SoldadoHueco e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int luz) {
        DatosCuerpo datos = DatosCuerpo.de("soldado_hueco");
        DatosCuerpo.Variante var = datos.variantes.get("base");
        AnimadorHueco anim = AnimadorHueco.de(e);
        Pose pose = anim.actualizar(e, pt);
        mats = Huesos.calcular(var, pose, mats);
        float ceniza = ceniza(e, pt);

        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(-anim.yaw));
        ps.scale(datos.escala, datos.escala, datos.escala);
        ResourceLocation tex = textura();
        // (sin el rojo del juego al recibir un golpe: se ve en la sangre y en el tambaleo)
        int overlay = OverlayTexture.NO_OVERLAY;
        DibujoMalla.Como como = new DibujoMalla.Como();
        como.ceniza = ceniza;
        como.alto = 32F;
        VertexConsumer vc = buf.getBuffer(ceniza > 0F ? RenderType.entityTranslucentCull(tex) : RenderType.entityCutout(tex));
        String casco = e.casco();
        for (DatosCuerpo.Parte p : var.partes()) {
            if (p.grupo() != null && !p.grupo().equals(casco)) continue;
            if ("solido".equals(p.modo())) DibujoMalla.parte(p, mats, ps.last(), vc, luz, overlay, datos.texAncho, datos.texAlto, como);
        }
        // los ojos y su halo: a plena luz, se suman (se apagan con la ceniza)
        float ojos = 1F - Mth.clamp(ceniza * 1.7F, 0F, 1F);
        if (ojos > 0.01F) {
            DibujoMalla.Como co = new DibujoMalla.Como();
            co.r = co.g = co.b = ojos;
            VertexConsumer vo = buf.getBuffer(RenderType.eyes(tex));
            for (DatosCuerpo.Parte p : var.partes())
                if (!"solido".equals(p.modo())) DibujoMalla.parte(p, mats, ps.last(), vo, 0xF000F0, OverlayTexture.NO_OVERLAY,
                        datos.texAncho, datos.texAlto, co);
        }
        // lo que lleva en las manos (se va con la ceniza)
        if (ceniza < 0.3F) {
            mano(e, e.getMainHandItem(), false, var, ps, buf, luz);
            mano(e, e.getOffhandItem(), true, var, ps, buf, luz);
        }
        ps.popPose();
        super.render(e, yaw, pt, ps, buf, luz);
    }

    /** Un arma o el escudo en el agarre de la mano (como el caballero: el centro del puno, la hoja hacia el +z de la mano). */
    private static void mano(SoldadoHueco e, ItemStack cosa, boolean izquierda, DatosCuerpo.Variante var, PoseStack ps,
                             MultiBufferSource buf, int luz) {
        if (cosa.isEmpty()) return;
        int hueso = var.indice(izquierda ? "mano_i" : "mano_d");
        float[] g = var.agarres().get(izquierda ? "i" : "d");
        if (hueso < 0 || g == null) return;
        ps.pushPose();
        Vector4f ag = mats[hueso].transform(new Vector4f(g[0], g[1], g[2], 1F));
        ps.translate(ag.x, ag.y, ag.z);
        ps.mulPose(mats[hueso].getNormalizedRotation(new Quaternionf()));
        ps.scale(16F, 16F, 16F);
        Minecraft.getInstance().getEntityRenderDispatcher().getItemInHandRenderer().renderItem(e, cosa, ItemDisplayContext.NONE,
                izquierda, ps, buf, luz);
        ps.popPose();
    }
}
