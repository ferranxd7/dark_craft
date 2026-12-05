package com.darkcraft.client.cuerpo;

import com.darkcraft.client.combate.mixin.NombreEntidad;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Pose;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.PlayerModelPart;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.RenderNameTagEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.Event;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector4f;

/**
 * Dibuja a un jugador con el cuerpo de Dark Craft (parte 13a2) en lugar del modelo del juego: la pose de su {@link Animador}, los
 * huesos de {@link DatosCuerpo} ("ancho" o "fino" segun su piel), la malla con su piel (cada punto, la mezcla de lo que le hacen
 * sus dos huesos: el codo, la rodilla y la cintura se doblan sin agujeros), lo que lleva en las manos (como el juego lo pone en la
 * mano, pero en la mano de verdad, al final del antebrazo) y su nombre encima. Como el juego: la piel con su capa de fuera
 * (segun las opciones de la piel), rojo al recibir un golpe, medio transparente si es invisible pero se le ve, solo la cabeza si
 * es espectador, y al morir se cae de lado.
 */
public final class DibujoCuerpo {
    private DibujoCuerpo() {}

    private static final float ESCALA = 0.9375F / 16F;
    private static Matrix4f[] mats = new Matrix4f[0];
    private static final Vector4f va = new Vector4f(), vb = new Vector4f();
    private static final float[] px = new float[4], py = new float[4], pz = new float[4];

    public static void dibujar(AbstractClientPlayer p, float pt, PoseStack ps, MultiBufferSource buf, int luz, PlayerRenderer r) {
        Minecraft mc = Minecraft.getInstance();
        DatosCuerpo datos = DatosCuerpo.de("jugador");
        DatosCuerpo.Variante var = datos.variantes.get("slim".equals(p.getModelName()) ? "fino" : "ancho");
        Animador anim = Animador.de(p);
        Pose pose = anim.actualizar(p, pt);
        mats = com.darkcraft.cuerpo.Huesos.calcular(var, pose, mats);

        ps.pushPose();
        // (el juego baja al jugador agachado 1/8: el cuerpo ya se agacha solo)
        if (p.isCrouching()) ps.translate(0F, 0.125F, 0F);
        ps.mulPose(Axis.YP.rotationDegrees(-anim.yawCuerpo()));
        if (p.deathTime > 0) {
            float f = Mth.sqrt(Math.min(1F, (p.deathTime + pt - 1F) / 20F * 1.6F));
            ps.mulPose(Axis.ZP.rotationDegrees(-f * 90F));
        }
        ps.scale(ESCALA, ESCALA, ESCALA);

        boolean visible = !p.isInvisible();
        boolean medio = !visible && !p.isInvisibleTo(mc.player);
        boolean brilla = mc.shouldEntityAppearGlowing(p);
        RenderType tipo = visible ? RenderType.entityTranslucent(p.getSkinTextureLocation())
                : medio ? RenderType.itemEntityTranslucentCull(p.getSkinTextureLocation())
                : brilla ? RenderType.outline(p.getSkinTextureLocation()) : null;
        if (tipo != null) {
            VertexConsumer vc = buf.getBuffer(tipo);
            int overlay = LivingEntityRenderer.getOverlayCoords(p, 0F);
            float alfa = medio ? 0.15F : 1F;
            for (DatosCuerpo.Parte parte : var.partes()) {
                if (!seVe(p, parte.nombre())) continue;
                malla(parte, ps.last(), vc, luz, overlay, alfa, datos.texAncho, datos.texAlto);
            }
        }
        // lo que lleva en las manos
        if (!p.isSpectator()) {
            boolean derechaPrincipal = p.getMainArm() == HumanoidArm.RIGHT;
            // (con un arma a dos manos, la otra mano esta en el puno: lo de la otra mano no se ve)
            ItemStack otra = p.getMainHandItem().getItem() instanceof com.darkcraft.combate.Arma a && a.dosManos
                    ? ItemStack.EMPTY : p.getOffhandItem();
            mano(p, derechaPrincipal ? p.getMainHandItem() : otra, false, var, ps, buf, luz, anim.yawCuerpo(), pt);
            mano(p, derechaPrincipal ? otra : p.getMainHandItem(), true, var, ps, buf, luz, anim.yawCuerpo(), pt);
        }
        ps.popPose();
        nombre(p, pt, ps, buf, luz, r);
    }

    /** Si la parte de la malla se ve (la capa de fuera, segun las opciones de la piel; de espectador, solo la cabeza). */
    private static boolean seVe(AbstractClientPlayer p, String parte) {
        if (p.isSpectator()) return parte.equals("cabeza") || parte.equals("sombrero");
        return switch (parte) {
            case "sombrero" -> p.isModelPartShown(PlayerModelPart.HAT);
            case "chaqueta" -> p.isModelPartShown(PlayerModelPart.JACKET);
            case "manga_d" -> p.isModelPartShown(PlayerModelPart.RIGHT_SLEEVE);
            case "manga_i" -> p.isModelPartShown(PlayerModelPart.LEFT_SLEEVE);
            case "pantalon_d" -> p.isModelPartShown(PlayerModelPart.RIGHT_PANTS_LEG);
            case "pantalon_i" -> p.isModelPartShown(PlayerModelPart.LEFT_PANTS_LEG);
            default -> true;
        };
    }

    private static void malla(DatosCuerpo.Parte parte, PoseStack.Pose pp, VertexConsumer vc, int luz, int overlay, float alfa,
                              int tw, int th) {
        Matrix4f m4 = pp.pose();
        Matrix3f m3 = pp.normal();
        float[] pos = parte.pos(), uv = parte.uv(), wa = parte.wa();
        int[] ia = parte.a(), ib = parte.b(), caras = parte.caras();
        Vector3f nor = new Vector3f();
        for (int c = 0; c < caras.length; c += 4) {
            for (int k = 0; k < 4; k++) {
                int i = caras[c + k];
                float x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2];
                mats[ia[i]].transform(va.set(x, y, z, 1F));
                float w = wa[i];
                if (w < 0.999F) {
                    mats[ib[i]].transform(vb.set(x, y, z, 1F));
                    va.lerp(vb, 1F - w);
                }
                px[k] = va.x;
                py[k] = va.y;
                pz[k] = va.z;
            }
            // la normal, de las diagonales (vale para un cuadrilatero algo torcido)
            float ax = px[2] - px[0], ay = py[2] - py[0], az = pz[2] - pz[0];
            float bx = px[3] - px[1], by = py[3] - py[1], bz = pz[3] - pz[1];
            nor.set(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx);
            float l = nor.length();
            if (l < 1e-6F) continue;
            nor.div(l);
            for (int k = 0; k < 4; k++) {
                int i = caras[c + k];
                vc.vertex(m4, px[k], py[k], pz[k]).color(1F, 1F, 1F, alfa).uv(uv[i * 2] / tw, uv[i * 2 + 1] / th)
                        .overlayCoords(overlay).uv2(luz).normal(m3, nor.x, nor.y, nor.z).endVertex();
            }
        }
    }

    /**
     * Lo que lleva en una mano: en la punta del antebrazo, girado como el (y la muneca), con lo que hace el juego para ponerlo en la
     * mano (sus ejes, los del modelo del juego: y abajo y z atras; 2 pixeles por delante del brazo; y el giro de la capa de las
     * manos del juego).
     */
    private static void mano(AbstractClientPlayer p, ItemStack cosa, boolean izquierda, DatosCuerpo.Variante var, PoseStack ps,
                             MultiBufferSource buf, int luz, float yaw, float pt) {
        if (cosa.isEmpty()) return;
        int hueso = var.indice(izquierda ? "mano_i" : "mano_d");
        float[] h = var.manos().get(izquierda ? "i" : "d");
        if (hueso < 0 || h == null) return;
        // un arma o un escudo de Dark Craft: en el agarre (el centro del puno), con la hoja hacia el +z de la mano, sin lo del juego
        if (cosa.getItem() instanceof com.darkcraft.combate.Arma || cosa.getItem() instanceof com.darkcraft.combate.Escudo) {
            float[] g = var.agarres().get(izquierda ? "i" : "d");
            if (g == null) return;
            ps.pushPose();
            Vector4f ag = mats[hueso].transform(new Vector4f(g[0], g[1], g[2], 1F));
            Quaternionf giro = mats[hueso].getNormalizedRotation(new Quaternionf());
            // (la antorcha de brea: su fuego, parte 13d1)
            if (com.darkcraft.client.combate.FuegoAntorcha.es(cosa) && p.deathTime <= 0)
                com.darkcraft.client.combate.FuegoAntorcha.avivar(p, pt, yaw, ESCALA, ag, giro);
            ps.translate(ag.x, ag.y, ag.z);
            ps.mulPose(giro);
            ps.scale(16F, 16F, 16F);
            Minecraft.getInstance().getEntityRenderDispatcher().getItemInHandRenderer().renderItem(p, cosa, ItemDisplayContext.NONE,
                    izquierda, ps, buf, luz);
            ps.popPose();
            return;
        }
        ps.pushPose();
        // (con translate y mulPose: mulPoseMatrix no gira las normales y la luz de la cosa saldria mal)
        Vector4f punta = mats[hueso].transform(new Vector4f(h[0], h[1], h[2], 1F));
        ps.translate(punta.x, punta.y, punta.z);
        ps.mulPose(mats[hueso].getNormalizedRotation(new Quaternionf()));
        ps.translate(0F, 0F, 2F);
        ps.scale(16F, 16F, 16F);
        ps.mulPose(Axis.XP.rotationDegrees(180F));
        ps.mulPose(Axis.XP.rotationDegrees(-90F));
        ps.mulPose(Axis.YP.rotationDegrees(180F));
        Minecraft.getInstance().getEntityRenderDispatcher().getItemInHandRenderer().renderItem(p, cosa,
                izquierda ? ItemDisplayContext.THIRD_PERSON_LEFT_HAND : ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, izquierda, ps, buf, luz);
        ps.popPose();
    }

    /** El nombre encima (como {@code EntityRenderer.render}: con su evento de Forge). */
    @SuppressWarnings("unchecked")
    private static void nombre(AbstractClientPlayer p, float pt, PoseStack ps, MultiBufferSource buf, int luz, PlayerRenderer r) {
        RenderNameTagEvent ev = new RenderNameTagEvent(p, p.getDisplayName(), r, ps, buf, luz, pt);
        MinecraftForge.EVENT_BUS.post(ev);
        NombreEntidad nr = (NombreEntidad) r;
        if (ev.getResult() != Event.Result.DENY && (ev.getResult() == Event.Result.ALLOW || nr.darkcraft$mostrarNombre(p)))
            nr.darkcraft$nombre(p, ev.getContent(), ps, buf, luz);
    }

    /** Donde esta la punta de la mano derecha ahora (en los ejes del cuerpo, pixeles; para la prueba). */
    public static float[] manoDerecha() {
        DatosCuerpo.Variante var = DatosCuerpo.de("jugador").variantes.get("ancho");
        int hueso = var.indice("mano_d");
        if (mats.length <= hueso || hueso < 0) return null;
        float[] h = var.manos().get("d");
        Vector4f v = mats[hueso].transform(new Vector4f(h[0], h[1], h[2], 1F));
        return new float[]{v.x, v.y, v.z};
    }
}
