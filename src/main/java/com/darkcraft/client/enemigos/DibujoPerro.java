package com.darkcraft.client.enemigos;

import com.darkcraft.client.bloques.TexturaBarco;
import com.darkcraft.client.cuerpo.DibujoMalla;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Huesos;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.PerroGuerra;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

/**
 * Dibuja al perro de guerra (parte 13g1): su malla ({@code tools/enemigos/perro.py}) con la pose de su {@link AnimadorPerro} y su
 * textura (la de su pelo: suelta, con sus mipmaps), lo que lleva de su malla (el jaco, la cadena), los ojos que brillan (a plena
 * luz y con su halo, que se suma: de noche se ven de lejos) y, al morir, la ceniza (como los demas enemigos: {@link DibujoMalla});
 * sin el rojo del juego al recibir un golpe.
 */
public class DibujoPerro extends EntityRenderer<PerroGuerra> {
    private static Matrix4f[] mats;

    public DibujoPerro(EntityRendererProvider.Context c) {
        super(c);
        shadowRadius = 0.5F;
    }

    @Override
    public ResourceLocation getTextureLocation(PerroGuerra e) {
        return TexturaBarco.de(e.textura());
    }

    @Override
    public void render(PerroGuerra e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int luz) {
        DatosCuerpo datos = DatosCuerpo.de(e.cuerpo());
        DatosCuerpo.Variante var = datos.variantes.get("base");
        AnimadorPerro anim = AnimadorPerro.de(e);
        Pose pose = anim.actualizar(e, pt);
        mats = Huesos.calcular(var, pose, mats);
        float ceniza = DibujoHueco.ceniza(e, pt);

        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(-anim.yaw));
        ps.scale(datos.escala, datos.escala, datos.escala);
        ResourceLocation tex = getTextureLocation(e);
        DibujoMalla.Como como = new DibujoMalla.Como();
        como.ceniza = ceniza;
        como.alto = 20F;
        VertexConsumer vc = buf.getBuffer(ceniza > 0F ? RenderType.entityTranslucentCull(tex) : RenderType.entityCutout(tex));
        for (DatosCuerpo.Parte p : var.partes()) {
            if (p.grupo() != null && !e.lleva(p.grupo())) continue;
            if ("solido".equals(p.modo()))
                DibujoMalla.parte(p, mats, ps.last(), vc, luz, OverlayTexture.NO_OVERLAY, datos.texAncho, datos.texAlto, como);
        }
        float ojos = 1F - Mth.clamp(ceniza * 1.7F, 0F, 1F);
        if (ojos > 0.01F) {
            DibujoMalla.Como co = new DibujoMalla.Como();
            co.r = co.g = co.b = ojos;
            VertexConsumer vo = buf.getBuffer(RenderType.eyes(tex));
            for (DatosCuerpo.Parte p : var.partes())
                if (!"solido".equals(p.modo()) && (p.grupo() == null || e.lleva(p.grupo())))
                    DibujoMalla.parte(p, mats, ps.last(), vo, 0xF000F0, OverlayTexture.NO_OVERLAY, datos.texAncho, datos.texAlto, co);
        }
        ps.popPose();
        super.render(e, yaw, pt, ps, buf, luz);
    }
}
