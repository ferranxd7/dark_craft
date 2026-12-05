package com.darkcraft.client.enemigos;

import com.darkcraft.client.bloques.TexturaBarco;
import com.darkcraft.client.cuerpo.DibujoMalla;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Huesos;
import com.darkcraft.cuerpo.Pose;
import com.darkcraft.enemigos.ArqueroHueco;
import com.darkcraft.enemigos.BallesteroHueco;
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
 * Dibuja al soldado hueco (parte 13b1) y a los que salen de el (el caballero acorazado, parte 13c1): su malla ({@link DatosCuerpo}
 * de {@link SoldadoHueco#cuerpo}: el cuerpo con su armadura, de {@code tools/enemigos/hueco.py} y {@code caballero.py}) con la
 * pose de su {@link AnimadorHueco} y su textura ({@link SoldadoHueco#textura}: suelta, con sus mipmaps, {@link TexturaBarco}), lo
 * que lleva de su malla (el casco, la capa, el penacho: {@link SoldadoHueco#lleva}), los ojos que brillan (a plena luz y con su
 * halo, que se suma: de noche se ven de lejos), lo que lleva en las manos (las armas y el escudo de Dark Craft, en el puno) y, al
 * morir, la ceniza (cara a cara: {@link DibujoMalla}); sin el rojo del juego al recibir un golpe (parte 13b2). Al morir, lo que
 * lleva en las manos se le cae al suelo (parte 13c1: con el mandoble, en la mano se metia en el suelo y se quedaba de pie): cae de
 * la mano y se queda tendido a sus lados (el arma de plano, con la punta en el suelo; el escudo boca arriba).
 */
public class DibujoHueco extends EntityRenderer<SoldadoHueco> {
    private static Matrix4f[] mats;

    public DibujoHueco(EntityRendererProvider.Context c) {
        this(c, 0.42F);
    }

    /** Con su sombra (el caballero gigante, parte 13h1: mas grande). */
    public DibujoHueco(EntityRendererProvider.Context c, float sombra) {
        super(c);
        shadowRadius = sombra;
    }

    static ResourceLocation textura(SoldadoHueco e) {
        return TexturaBarco.de(e.textura());
    }

    @Override
    public ResourceLocation getTextureLocation(SoldadoHueco e) {
        return textura(e);
    }

    /** Lo que va de la ceniza al morir (0 a 1): cuando ya esta tendido (al recibir un critico, cuando acaba de caer). */
    public static float ceniza(SoldadoHueco e, float pt) {
        float desde = e.caeTicks() - 6;
        if (e.deathTime <= 0 || e.deathTime + pt < desde) return 0F;
        return Mth.clamp((e.deathTime + pt - desde) / (SoldadoHueco.CENIZA + 2F), 0F, 1F);
    }

    @Override
    public void render(SoldadoHueco e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int luz) {
        DatosCuerpo datos = DatosCuerpo.de(e.cuerpo());
        DatosCuerpo.Variante var = datos.variantes.get("base");
        AnimadorHueco anim = AnimadorHueco.de(e);
        Pose pose = anim.actualizar(e, pt);
        mats = Huesos.calcular(var, pose, mats);
        float ceniza = ceniza(e, pt);

        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(-anim.yaw));
        ps.scale(datos.escala, datos.escala, datos.escala);
        ResourceLocation tex = textura(e);
        // (sin el rojo del juego al recibir un golpe: se ve en la sangre y en el tambaleo)
        int overlay = OverlayTexture.NO_OVERLAY;
        DibujoMalla.Como como = new DibujoMalla.Como();
        como.ceniza = ceniza;
        como.alto = 32F;
        VertexConsumer vc = buf.getBuffer(ceniza > 0F ? RenderType.entityTranslucentCull(tex) : RenderType.entityCutout(tex));
        for (DatosCuerpo.Parte p : var.partes()) {
            if (p.grupo() != null && !e.lleva(p.grupo())) continue;
            if ("solido".equals(p.modo())) DibujoMalla.parte(p, mats, ps.last(), vc, luz, overlay, datos.texAncho, datos.texAlto, como);
        }
        // los ojos y su halo: a plena luz, se suman (se apagan con la ceniza)
        float ojos = 1F - Mth.clamp(ceniza * 1.7F, 0F, 1F);
        if (ojos > 0.01F) {
            DibujoMalla.Como co = new DibujoMalla.Como();
            co.r = co.g = co.b = ojos;
            VertexConsumer vo = buf.getBuffer(RenderType.eyes(tex));
            for (DatosCuerpo.Parte p : var.partes())
                if (!"solido".equals(p.modo()) && (p.grupo() == null || e.lleva(p.grupo())))
                    DibujoMalla.parte(p, mats, ps.last(), vo, 0xF000F0, OverlayTexture.NO_OVERLAY, datos.texAncho, datos.texAlto, co);
        }
        // lo que lleva en las manos (al morir se le cae; se va con la ceniza)
        if (ceniza < 0.3F) {
            float suelta = suelta(e, pt);
            // (el arquero, parte 13e2: la cuerda del arco hasta la mano, lo tensado y la flecha)
            ArcoArquero.Estado arco = e instanceof ArqueroHueco aq && e.deathTime <= 0 ? ArcoArquero.preparar(aq, anim, mats, var) : null;
            if (arco == null) anim.tension = 0F;
            // (el ballestero, parte 13e2b: la ballesta suelta al armarla, la cuerda en las manos y el virote en la mano)
            BallestaBallestero.Estado ballesta = e instanceof BallesteroHueco bh && e.deathTime <= 0
                    ? BallestaBallestero.preparar(bh, anim, mats, var) : null;
            if (ballesta == null) anim.armada = -1F;
            mano(e, e.getMainHandItem(), false, var, ps, buf, luz, suelta, anim, datos.escala, pt);
            mano(e, e.getOffhandItem(), true, var, ps, buf, luz, suelta, anim, datos.escala, pt);
            if (arco != null) ArcoArquero.dibujar((ArqueroHueco) e, arco, ps, buf, luz);
            if (ballesta != null) BallestaBallestero.dibujar((BallesteroHueco) e, ballesta, ps, buf, luz);
        }
        ps.popPose();
        super.render(e, yaw, pt, ps, buf, luz);
    }

    /**
     * Lo que ha soltado lo que lleva al morir (0: en la mano; 1: en el suelo): al caer de rodillas (si murio recibiendo un
     * critico, al quedar tendido).
     */
    public static float suelta(SoldadoHueco e, float pt) {
        if (e.deathTime <= 0) return 0F;
        float tm = (e.deathTime - 1 + pt) / 20F;
        float desde = 0.42F;
        float tc = e.tCriticoAlMorir();
        if (tc >= 0F) {
            com.darkcraft.cuerpo.Animaciones an = com.darkcraft.cuerpo.Animaciones.de(e.cuerpo());
            if (an.tiene(e.accion())) {
                com.darkcraft.cuerpo.Animaciones.Clip c = an.clip(e.accion());
                float tendido = c.tendido != null ? c.tendido[0] : c.largo;
                desde = Math.max(0F, tendido - 0.35F - tc);
            }
        }
        return Mth.clamp((tm - desde) / 0.3F, 0F, 1F);
    }

    /** Lo que mide cada objeto de lo que se lleva (en pixeles desde su agarre: lo mas bajo de su x y lo mas lejos de su z). */
    private static final java.util.Map<net.minecraft.world.item.Item, float[]> MEDIDAS = new java.util.HashMap<>();

    private static float[] medidas(SoldadoHueco e, ItemStack cosa) {
        return MEDIDAS.computeIfAbsent(cosa.getItem(), it -> {
            float minX = 0.5F, maxZ = 0.5F;
            try {
                var m = Minecraft.getInstance().getItemRenderer().getModel(cosa, e.level(), e, 0);
                var r = net.minecraft.util.RandomSource.create(42L);
                java.util.List<net.minecraft.client.renderer.block.model.BakedQuad> qs = new java.util.ArrayList<>(m.getQuads(null, null, r));
                for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) qs.addAll(m.getQuads(null, d, r));
                for (var q : qs) {
                    int[] v = q.getVertices();
                    int paso = v.length / 4;
                    for (int k = 0; k < 4; k++) {
                        minX = Math.min(minX, Float.intBitsToFloat(v[k * paso]));
                        maxZ = Math.max(maxZ, Float.intBitsToFloat(v[k * paso + 2]));
                    }
                }
            } catch (RuntimeException ex) {
                return new float[]{-0.8F, 16F};
            }
            return new float[]{(minX - 0.5F) * 16F, (maxZ - 0.5F) * 16F};
        });
    }

    /**
     * Un arma o el escudo en el agarre de la mano (como el caballero: el centro del puno, la hoja hacia el +z de la mano); al morir
     * ({@code suelta}), cae al suelo y se queda tendido a su lado (el arma a la derecha, de plano y con la punta en el suelo; el
     * escudo a la izquierda, boca arriba).
     */
    private static void mano(SoldadoHueco e, ItemStack cosa, boolean izquierda, DatosCuerpo.Variante var, PoseStack ps,
                             MultiBufferSource buf, int luz, float suelta, AnimadorHueco anim, float escala, float pt) {
        if (cosa.isEmpty()) return;
        int hueso = var.indice(izquierda ? "mano_i" : "mano_d");
        float[] g = var.agarres().get(izquierda ? "i" : "d");
        if (hueso < 0 || g == null) return;
        float yaw = anim.yaw;
        ps.pushPose();
        Vector4f ag = mats[hueso].transform(new Vector4f(g[0], g[1], g[2], 1F));
        Quaternionf giro = mats[hueso].getNormalizedRotation(new Quaternionf());
        // (suelta de las manos, si la animacion lo dice: la ballesta al armarla)
        if (!izquierda) anim.armaSuelta(ag, giro);
        if (suelta > 0F) {
            // donde se queda en el suelo (en los ejes del cuerpo: el que muere cae hacia delante)
            float[] med = medidas(e, cosa);
            org.joml.Vector3f x, y, z;
            float px, py, pz;
            boolean escudo = cosa.getItem() instanceof com.darkcraft.combate.Escudo;
            if (escudo) {
                // boca arriba (su cara, su +x, hacia arriba), apoyado en el borde; lo ancho hacia fuera
                x = new org.joml.Vector3f(0F, 1F, 0F);
                y = new org.joml.Vector3f(izquierda ? 0.94F : -0.94F, 0F, 0.34F);
                z = new org.joml.Vector3f(x).cross(y).normalize();
                px = izquierda ? 6.8F : -6.8F;
                py = -med[0] + 0.03F;
                pz = 1.5F;
            } else {
                // de plano (su x hacia arriba), hacia delante y hacia fuera, con la punta en el suelo
                py = -med[0] + 0.03F;
                float baja = (float) Math.atan2(Math.max(0F, py - 0.35F), Math.max(4F, med[1]));
                z = new org.joml.Vector3f(izquierda ? 0.42F : -0.42F, 0F, 0.9F).normalize();
                z.mul((float) Math.cos(baja)).add(0F, (float) -Math.sin(baja), 0F).normalize();
                x = new org.joml.Vector3f(0F, 1F, 0F);
                x.sub(new org.joml.Vector3f(z).mul(x.dot(z))).normalize();
                y = new org.joml.Vector3f(z).cross(x).normalize();
                px = izquierda ? 6.5F : -6.5F;
                pz = 3.5F;
            }
            Quaternionf suelo = new org.joml.Matrix3f(x, y, z).getNormalizedRotation(new Quaternionf());
            // (cae: deprisa al final)
            float f = suelta * suelta;
            ag.set(Mth.lerp(f, ag.x, px), Mth.lerp(f, ag.y, py), Mth.lerp(f, ag.z, pz), 1F);
            giro.slerp(suelo, f);
        }
        // (la antorcha de los aldeanos: su fuego, parte 13d1)
        if (com.darkcraft.client.combate.FuegoAntorcha.es(cosa))
            com.darkcraft.client.combate.FuegoAntorcha.avivar(e, pt, yaw, escala, ag, giro);
        // (el farol del carcelero, parte 13f1: cuelga del puno y se mece)
        boolean farol = FarolCarcelero.es(cosa) && suelta <= 0F;
        if (farol) giro = FarolCarcelero.colgar(e, ag, giro, pt, yaw, escala);
        ps.translate(ag.x, ag.y, ag.z);
        ps.mulPose(giro);
        ps.scale(16F, 16F, 16F);
        Minecraft.getInstance().getEntityRenderDispatcher().getItemInHandRenderer().renderItem(e, cosa, ItemDisplayContext.NONE,
                izquierda, ps, buf, luz);
        ps.popPose();
        if (farol) FarolCarcelero.resplandor(e, ps, buf, ag, giro, yaw, pt, 1F);
    }
}
