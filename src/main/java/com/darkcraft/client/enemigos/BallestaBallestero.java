package com.darkcraft.client.enemigos;

import com.darkcraft.combate.Armas;
import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.enemigos.BallesteroHueco;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector4f;

/**
 * La ballesta del ballestero hueco al armarla y al disparar (parte 13e2b; las mismas cuentas que
 * {@code tools/enemigos/ballestero_tiro.py}). El dibujo de la ballesta (la propiedad {@code darkcraft:armada} del objeto,
 * {@link AnimadorHueco#armada}): recien disparada y al bajarla, en reposo (0); mientras las manos tiran de la cuerda, la verga a
 * medio doblar y sin cuerda (0,25: la cuerda la pone esto, de las puntas de la verga a las dos manos); con la cuerda en la nuez,
 * sin el virote (0,5); y armada, con el virote (1). El virote, en la mano derecha desde que lo coge de la aljaba hasta que lo pone
 * en el tablero. La ballesta va donde diga la animacion ({@link AnimadorHueco#armaSuelta}: de punta en el suelo al armarla).
 */
final class BallestaBallestero {
    private BallestaBallestero() {}

    /** Las puntas de la verga a medio doblar (ejes de la ballesta, desde el agarre). */
    static final float PUNTA_X = 6.03F, PUNTA_Y = 0.51F, PUNTA_Z = 4.98F;
    /** El virote en la mano: su centro, a lo largo del +z de la mano (lo coge a 1 de la culata; mide 5,4). */
    static final float VIROTE_MANO = 1.7F;

    /** Lo de un fotograma: si las manos tienen la cuerda, si lleva el virote en la mano y donde van las manos y la ballesta. */
    static final class Estado {
        boolean cuerda, virote;
        Vector4f agD, agI, agB;
        Quaternionf giroD, giroB;
    }

    private static ItemStack virote;

    static Estado preparar(BallesteroHueco e, AnimadorHueco anim, Matrix4f[] mats, DatosCuerpo.Variante var) {
        Estado s = new Estado();
        float armada = e.cargada() ? 1F : 0F;
        String c = anim.clipHaciendo;
        float t = anim.tHaciendo;
        Animaciones an = Animaciones.de(e.cuerpo());
        Animaciones.Clip clip = !c.isEmpty() && an.tiene(c) ? an.clip(c) : null;
        if (clip != null && anim.pesoHaciendo >= 0.5F) {
            if (clip.cebada != null) {
                float desde = clip.cuerda != null ? clip.cuerda[0] : 0F;
                armada = t < desde ? 0F : t < clip.cebada[0] ? 0.25F : clip.flecha != null && t < clip.flecha[1] ? 0.5F : 1F;
                s.cuerda = clip.enCuerda(t) && t < clip.cebada[0];
                s.virote = clip.flecha != null && t >= clip.flecha[0] && t < clip.flecha[1];
            } else if ("disparo".equals(c)) {
                armada = 0F;
            }
        }
        anim.armada = armada;
        int hi = var.indice("mano_i"), hd = var.indice("mano_d");
        float[] gi = var.agarres().get("i"), gd = var.agarres().get("d");
        if (hi < 0 || hd < 0 || gi == null || gd == null) {
            s.cuerda = s.virote = false;
            return s;
        }
        s.agI = mats[hi].transform(new Vector4f(gi[0], gi[1], gi[2], 1F));
        s.agD = mats[hd].transform(new Vector4f(gd[0], gd[1], gd[2], 1F));
        s.giroD = mats[hd].getNormalizedRotation(new Quaternionf());
        // (la ballesta: donde la dibuja DibujoHueco.mano)
        s.agB = new Vector4f(s.agD);
        s.giroB = new Quaternionf(s.giroD);
        anim.armaSuelta(s.agB, s.giroB);
        return s;
    }

    /** La cuerda en las manos y el virote en la mano. `ps`, en los ejes del cuerpo (pixeles). */
    static void dibujar(BallesteroHueco e, Estado s, PoseStack ps, MultiBufferSource buf, int luz) {
        if (s.agD == null) return;
        if (s.cuerda) {
            ps.pushPose();
            ps.translate(s.agB.x, s.agB.y, s.agB.z);
            ps.mulPose(s.giroB);
            Quaternionf inv = new Quaternionf(s.giroB).conjugate();
            Vector3f pd = inv.transform(new Vector3f(s.agD.x - s.agB.x, s.agD.y - s.agB.y, s.agD.z - s.agB.z));
            Vector3f pi = inv.transform(new Vector3f(s.agI.x - s.agB.x, s.agI.y - s.agB.y, s.agI.z - s.agB.z));
            Vector3f p1 = pd.x < pi.x ? pd : pi, p2 = pd.x < pi.x ? pi : pd;
            VertexConsumer vc = ArcoArquero.cuerdas(buf);
            ArcoArquero.tubo(ps, vc, new Vector3f(-PUNTA_X, PUNTA_Y, PUNTA_Z), p1, luz);
            ArcoArquero.tubo(ps, vc, p1, p2, luz);
            ArcoArquero.tubo(ps, vc, p2, new Vector3f(PUNTA_X, PUNTA_Y, PUNTA_Z), luz);
            ps.popPose();
        }
        if (s.virote) {
            if (virote == null) virote = new ItemStack(Armas.VIROTE.get());
            ps.pushPose();
            ps.translate(s.agD.x, s.agD.y, s.agD.z);
            ps.mulPose(s.giroD);
            ps.translate(0F, 0F, VIROTE_MANO);
            ps.scale(16F, 16F, 16F);
            Minecraft.getInstance().getItemRenderer().renderStatic(virote, ItemDisplayContext.NONE, luz, OverlayTexture.NO_OVERLAY, ps,
                    buf, e.level(), e.getId());
            ps.popPose();
        }
    }
}
