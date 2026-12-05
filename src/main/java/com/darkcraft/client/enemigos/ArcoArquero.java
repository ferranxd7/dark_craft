package com.darkcraft.client.enemigos;

import com.darkcraft.combate.Armas;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.enemigos.ArqueroHueco;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector4f;

/**
 * La cuerda del arco y la flecha del arquero hueco (parte 13e2; las mismas cuentas que {@code tools/enemigos/arquero_tiro.py}).
 * Si segun sus animaciones la mano derecha tiene la cuerda ({@link AnimadorHueco#cuerdaDatos}) y la mano esta donde podria
 * tenerla (detras del arco, en su plano), la cuerda va de culata a culata del arco pasando por donde la pellizca la mano, y el arco
 * se dibuja sin cuerda y doblado segun lo tensado (la propiedad {@code darkcraft:tension} del objeto: {@link AnimadorHueco#tension},
 * los dibujos {@code arco_largo_0..3}); si no, el arco con su cuerda. La flecha: encocada (de la cuerda a la repisa del arco) si
 * la tiene y la mano tiene la cuerda; si no, en la mano (la coge a 1,5 de la culata); al encocar, en la mano hasta que la encoca.
 */
final class ArcoArquero {
    private ArcoArquero() {}

    /** La cuerda en reposo (pixeles del agarre hacia el arquero), tensada del todo y la altura donde se encoca (ejes del arco). */
    static final float BRAZO = 2.45F, TENSA = 10.5F, ENCOCA_Z = 1.6F;
    /** La repisa de la flecha (ejes del arco, desde el agarre). */
    static final float RX = -0.45F, RY = -0.1F, RZ = 1.8F;
    /** La culata de la flecha, por detras del centro de su dibujo; y en la mano, donde la coge (desde la culata). */
    static final float CULATA = 6.15F, MANO = 1.5F;
    /** Desde que tension se usa cada dibujo del arco sin cuerda y su tension. */
    static final float[] NIVEL_DESDE = {0.05F, 0.25F, 0.5F, 0.8F}, NIVEL_T = {0F, 0.33F, 0.66F, 1F};

    /** Lo de un fotograma: si tiene la cuerda, donde la pellizca (ejes del arco), lo tensado y la flecha (0 nada, 1 mano, 2 encocada). */
    static final class Estado {
        boolean tiene;
        float tension, sy, sz;
        int flecha;
        Vector4f agI, agD;
        Quaternionf giroI, giroD;
    }

    private static ItemStack flecha;
    private static TextureAtlasSprite cuerda;

    /** Lo de este fotograma (y la tension para el dibujo del arco). */
    static Estado preparar(ArqueroHueco e, AnimadorHueco anim, Matrix4f[] mats, DatosCuerpo.Variante var) {
        Estado s = new Estado();
        int hi = var.indice("mano_i"), hd = var.indice("mano_d");
        float[] gi = var.agarres().get("i"), gd = var.agarres().get("d");
        if (hi < 0 || hd < 0 || gi == null || gd == null) return s;
        s.agI = mats[hi].transform(new Vector4f(gi[0], gi[1], gi[2], 1F));
        s.agD = mats[hd].transform(new Vector4f(gd[0], gd[1], gd[2], 1F));
        s.giroI = mats[hi].getNormalizedRotation(new Quaternionf());
        s.giroD = mats[hd].getNormalizedRotation(new Quaternionf());
        // donde pellizca la cuerda (un poco por delante del agarre de la mano), en los ejes del arco
        Vector3f d = new Vector3f(s.agD.x - s.agI.x, s.agD.y - s.agI.y, s.agD.z - s.agI.z);
        new Quaternionf(s.giroI).conjugate().transform(d);
        d.y += 0.35F;
        s.tiene = anim.cuerdaDatos && Math.abs(d.x) < 1.6F && d.y > -15F && d.y < -1F && d.z > -2.5F && d.z < 5F;
        if (s.tiene) {
            s.sy = d.y;
            s.sz = d.z;
            s.tension = Mth.clamp((-d.y - BRAZO) / (TENSA - BRAZO), 0F, 1F);
        }
        anim.tension = s.tiene ? Math.max(0.05F, s.tension) : 0F;
        // la flecha
        String c = anim.clipHaciendo;
        float t = anim.tHaciendo;
        var an = com.darkcraft.cuerpo.Animaciones.de(e.cuerpo());
        var clip = !c.isEmpty() && an.tiene(c) ? an.clip(c) : null;
        if (e.deathTime > 0) s.flecha = 0;
        else if (clip != null && clip.flecha != null && anim.pesoHaciendo >= 0.5F)
            s.flecha = t < clip.flecha[0] ? 0 : t < clip.flecha[1] ? 1 : s.tiene ? 2 : 1;
        else if (clip != null && c.endsWith("soltar") && anim.pesoHaciendo >= 0.5F) s.flecha = 0;
        else s.flecha = e.cargado() ? s.tiene ? 2 : 1 : 0;
        return s;
    }

    /** La tension del dibujo del arco que toca (el de esa propiedad). */
    static float tensionDibujo(float propiedad) {
        float t = 0F;
        for (int k = 0; k < NIVEL_DESDE.length; k++) if (propiedad >= NIVEL_DESDE[k]) t = NIVEL_T[k];
        return t;
    }

    /** Una culata del arco con su tension (arriba: s = 1; abajo: -1), en los ejes del arco desde el agarre. */
    static Vector3f culata(float tension, float s) {
        float[] y = new float[2], z = new float[2];
        float[] as = {0.9F, 1F};
        for (int k = 0; k < 2; k++) {
            float a = as[k];
            float dobla = 2.35F + 2.4F * tension;
            y[k] = 8F - dobla * (float) Math.pow(a, 1.85);
            z[k] = 8F + s * a * 14.2F * (1F - (0.035F + 0.07F * tension) * (float) Math.pow(a, 2.4));
        }
        Vector3f dir = new Vector3f(0F, y[1] - y[0], z[1] - z[0]).normalize();
        return new Vector3f(0F, y[1] - dir.y * 0.3F - 0.1F - 8F, z[1] - dir.z * 0.3F - 8F);
    }

    /** La cuerda (si la tiene la mano) y la flecha. `ps`, en los ejes del cuerpo (pixeles). */
    static void dibujar(ArqueroHueco e, Estado s, PoseStack ps, MultiBufferSource buf, int luz) {
        if (s.agI == null) return;
        if (s.tiene) {
            ps.pushPose();
            ps.translate(s.agI.x, s.agI.y, s.agI.z);
            ps.mulPose(s.giroI);
            float tn = tensionDibujo(Math.max(0.05F, s.tension));
            Vector3f a = culata(tn, 1F), b = culata(tn, -1F), p = new Vector3f(0F, s.sy, s.sz);
            VertexConsumer vc = cuerdas(buf);
            tubo(ps, vc, a, p, luz);
            tubo(ps, vc, p, b, luz);
            ps.popPose();
        }
        if (s.flecha == 0) return;
        if (flecha == null) flecha = new ItemStack(Armas.FLECHA.get());
        ps.pushPose();
        if (s.flecha == 2) {
            // encocada: de donde pellizca la cuerda hacia la repisa
            ps.translate(s.agI.x, s.agI.y, s.agI.z);
            ps.mulPose(s.giroI);
            Vector3f p = new Vector3f(0F, s.sy, s.sz);
            Vector3f z = new Vector3f(RX, RY, RZ).sub(p).normalize();
            Vector3f x = new Vector3f(1F, 0F, 0F).sub(new Vector3f(z).mul(z.x)).normalize();
            Vector3f y = new Vector3f(z).cross(x);
            ps.translate(p.x, p.y, p.z);
            ps.mulPose(new Matrix3f(x, y, z).getNormalizedRotation(new Quaternionf()));
            ps.translate(0F, 0F, CULATA);
        } else {
            // en la mano (a lo largo del +z de la mano, cogida cerca de la culata)
            ps.translate(s.agD.x, s.agD.y, s.agD.z);
            ps.mulPose(s.giroD);
            ps.translate(0F, 0F, CULATA - MANO);
        }
        ps.scale(16F, 16F, 16F);
        Minecraft.getInstance().getItemRenderer().renderStatic(flecha, ItemDisplayContext.NONE, luz, OverlayTexture.NO_OVERLAY, ps,
                buf, e.level(), e.getId());
        ps.popPose();
    }

    /** Lo que dibuja las cuerdas (la textura de la cuerda trenzada de los bloques). */
    static VertexConsumer cuerdas(MultiBufferSource buf) {
        if (cuerda == null) cuerda = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS)
                .apply(new ResourceLocation("darkcraft", "block/cuerda_trenzada"));
        return buf.getBuffer(RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS));
    }

    /** Un tubo fino de cuatro caras de a a b (la cuerda; antes, {@link #cuerdas}). */
    static void tubo(PoseStack ps, VertexConsumer vc, Vector3f a, Vector3f b, int luz) {
        float r = 0.085F;
        Vector3f d = new Vector3f(b).sub(a);
        float largo = d.length();
        if (largo < 1e-4F) return;
        d.div(largo);
        Vector3f e1 = new Vector3f(1F, 0F, 0F).sub(new Vector3f(d).mul(d.x));
        if (e1.lengthSquared() < 1e-6F) e1.set(0F, 0F, 1F);
        e1.normalize();
        Vector3f e2 = new Vector3f(d).cross(e1);
        Matrix4f m = ps.last().pose();
        Matrix3f n = ps.last().normal();
        float u0 = cuerda.getU(6), u1 = cuerda.getU(10), v0 = cuerda.getV(0), v1 = cuerda.getV(Math.min(16F, largo));
        for (int k = 0; k < 4; k++) {
            double a0 = Math.PI / 2 * k, a1 = Math.PI / 2 * (k + 1);
            Vector3f c0 = new Vector3f(e1).mul((float) Math.cos(a0)).add(new Vector3f(e2).mul((float) Math.sin(a0))).mul(r);
            Vector3f c1 = new Vector3f(e1).mul((float) Math.cos(a1)).add(new Vector3f(e2).mul((float) Math.sin(a1))).mul(r);
            Vector3f nn = new Vector3f(c0).add(c1).normalize();
            punto(vc, m, n, new Vector3f(a).add(c0), u0, v0, nn, luz);
            punto(vc, m, n, new Vector3f(a).add(c1), u1, v0, nn, luz);
            punto(vc, m, n, new Vector3f(b).add(c1), u1, v1, nn, luz);
            punto(vc, m, n, new Vector3f(b).add(c0), u0, v1, nn, luz);
        }
    }

    private static void punto(VertexConsumer vc, Matrix4f m, Matrix3f n, Vector3f p, float u, float v, Vector3f nn, int luz) {
        vc.vertex(m, p.x, p.y, p.z).color(255, 255, 255, 255).uv(u, v).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(luz)
                .normal(n, nn.x, nn.y, nn.z).endVertex();
    }
}
