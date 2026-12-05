package com.darkcraft.client.enemigos;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.combate.Armas;
import com.darkcraft.enemigos.SoldadoHueco;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector4f;

/**
 * El farol del carcelero (parte 13f1): no va rigido en la mano, cuelga del puno (el aro) a plomo y se mece como un pendulo con lo
 * que se mueve la mano (las animaciones, andar, correr, girarse: su aceleracion en el mundo); y su resplandor, un brillo calido que
 * se suma alrededor (de noche se ve de lejos; parpadea como la vela de dentro). Lo llama {@link DibujoHueco} al dibujar lo que lleva
 * en la mano: {@link #colgar} cambia el giro del farol (el de la mano) por el de colgado y {@link #resplandor} dibuja el brillo.
 *
 * <p>El farol (de {@code tools/combate/armas3d.py}): el agarre en el aro y el farol hacia su -z; su +x es lo que atraviesa el aro
 * (el puno).
 */
public final class FarolCarcelero {
    private FarolCarcelero() {}

    /** Del agarre al centro del farol, a lo largo de su -z (pixeles), y el largo del pendulo (bloques). */
    public static final float CENTRO = 5.3F, LARGO = 0.3F;
    /** La gravedad (bloques por segundo al cuadrado: la de verdad) y lo que se amortigua. */
    private static final float G = 9.8F, AMORTIGUA = 1.7F;
    /** El brillo: lo que mide (pixeles, de lado a lado) y su textura. */
    private static final float BRILLO = 20F;
    private static final ResourceLocation RESPLANDOR = new ResourceLocation(DarkCraftMod.MODID, "textures/entity/resplandor_farol.png");

    /** Lo de cada farol: el pendulo (lo que se ha ido el centro del farol en horizontal, en el mundo, y su velocidad) y la mano. */
    private static final class Estado {
        double t = Double.NaN, px, py, pz, vx, vz;
        float ux, uz, wx, wz;
    }

    private static final java.util.Map<Integer, Estado> ESTADOS = new java.util.HashMap<>();

    /** (para la prueba) lo que se ha ido el farol del de ese numero (bloques; 0 si no se ha dibujado). */
    public static float vaiven(int id) {
        Estado st = ESTADOS.get(id);
        return st == null ? 0F : Mth.sqrt(st.ux * st.ux + st.uz * st.uz);
    }

    public static boolean es(ItemStack s) {
        return s.is(Armas.FAROL_CARCELERO.get());
    }

    /**
     * El giro del farol colgado (en los ejes del cuerpo del que lo lleva, como el de la mano): su +z hacia arriba, inclinado lo que
     * se mece, y su +x hacia donde apunta el puno (en el plano de abajo); `ag`, el agarre en esos ejes (pixeles), `yaw`, el del cuerpo
     * y `escala`, la del cuerpo (1/16).
     */
    public static Quaternionf colgar(SoldadoHueco e, Vector4f ag, Quaternionf giro, float pt, float yaw, float escala) {
        Estado st = ESTADOS.computeIfAbsent(e.getId(), k -> new Estado());
        if (ESTADOS.size() > 64) ESTADOS.keySet().removeIf(id -> e.level().getEntity(id) == null);
        // el agarre en el mundo (bloques)
        float a = (float) Math.toRadians(-yaw);
        float cs = Mth.cos(a), sn = Mth.sin(a);
        double lx = ag.x * escala, ly = ag.y * escala, lz = ag.z * escala;
        double px = Mth.lerp(pt, e.xo, e.getX()) + lx * cs + lz * sn;
        double py = Mth.lerp(pt, e.yo, e.getY()) + ly;
        double pz = Mth.lerp(pt, e.zo, e.getZ()) - lx * sn + lz * cs;
        double t = (e.tickCount + pt) / 20.0;
        double dt = t - st.t;
        if (Double.isNaN(st.t) || dt > 0.5 || dt < -0.05) {
            st.ux = st.uz = st.wx = st.wz = 0F;
            st.vx = st.vz = 0;
        } else if (dt > 1e-4) {
            // la aceleracion de la mano (en horizontal) y el pendulo, a pasitos
            double vx = (px - st.px) / dt, vz = (pz - st.pz) / dt;
            double ax = Mth.clamp((vx - st.vx) / dt, -40.0, 40.0), az = Mth.clamp((vz - st.vz) / dt, -40.0, 40.0);
            st.vx = vx;
            st.vz = vz;
            int n = Math.max(1, (int) Math.ceil(dt / (1.0 / 120.0)));
            float h = (float) (dt / n);
            for (int k = 0; k < n; k++) {
                st.wx += (float) ((-G / LARGO) * st.ux - ax - AMORTIGUA * st.wx) * h;
                st.wz += (float) ((-G / LARGO) * st.uz - az - AMORTIGUA * st.wz) * h;
                st.ux += st.wx * h;
                st.uz += st.wz * h;
            }
            float u = Mth.sqrt(st.ux * st.ux + st.uz * st.uz), max = LARGO * 0.75F;
            if (u > max) {
                st.ux *= max / u;
                st.uz *= max / u;
                st.wx *= 0.5F;
                st.wz *= 0.5F;
            }
        }
        st.t = t;
        st.px = px;
        st.py = py;
        st.pz = pz;
        // arriba (del centro del farol al agarre), en el mundo y en los ejes del cuerpo
        float u2 = st.ux * st.ux + st.uz * st.uz;
        float baja = Mth.sqrt(Math.max(0.01F, LARGO * LARGO - u2));
        Vector3f arriba = new Vector3f(-st.ux, baja, -st.uz).normalize();
        // (del mundo a los ejes del cuerpo: el giro contrario)
        float bx = arriba.x * cs - arriba.z * sn, bz = arriba.x * sn + arriba.z * cs;
        arriba.set(bx, arriba.y, bz);
        Vector3f x = new Vector3f(0F, 0F, 1F).rotate(giro);
        x.sub(new Vector3f(arriba).mul(x.dot(arriba)));
        if (x.lengthSquared() < 1e-6F) x.set(0F, 0F, 1F).sub(new Vector3f(arriba).mul(arriba.z));
        x.normalize();
        Vector3f y = new Vector3f(arriba).cross(x).normalize();
        return new Matrix3f(x, y, arriba).getNormalizedRotation(new Quaternionf());
    }

    /**
     * El resplandor del farol: un brillo calido de cara a la camara en el centro del farol, que se suma (como el halo de los ojos) y
     * parpadea como una vela. En los ejes del cuerpo (la PoseStack del cuerpo, girada con su yaw y a su escala).
     */
    public static void resplandor(SoldadoHueco e, PoseStack ps, MultiBufferSource buf, Vector4f ag, Quaternionf giroColgado, float yaw,
                                  float pt, float apaga) {
        if (apaga <= 0.01F) return;
        Vector3f arriba = new Vector3f(0F, 0F, 1F).rotate(giroColgado);
        float tt = (e.tickCount + pt) / 20F + e.getId() * 0.37F;
        float parpadea = 0.86F + 0.08F * Mth.sin(tt * 7.3F) + 0.05F * Mth.sin(tt * 17.1F + 1.3F) + 0.03F * Mth.sin(tt * 31.7F);
        float f = parpadea * apaga;
        ps.pushPose();
        ps.translate(ag.x - arriba.x * CENTRO, ag.y - arriba.y * CENTRO, ag.z - arriba.z * CENTRO);
        ps.mulPose(Axis.YP.rotationDegrees(yaw));
        ps.mulPose(Minecraft.getInstance().getEntityRenderDispatcher().cameraOrientation());
        float r = BRILLO / 2F * (0.95F + 0.08F * parpadea);
        Matrix4f m = ps.last().pose();
        Matrix3f n = ps.last().normal();
        VertexConsumer vc = buf.getBuffer(RenderType.eyes(RESPLANDOR));
        int cr = (int) (255 * f), cg = (int) (230 * f), cb = (int) (190 * f);
        float[][] q = {{-r, -r, 0F, 1F}, {r, -r, 1F, 1F}, {r, r, 1F, 0F}, {-r, r, 0F, 0F}};
        for (int lado = 0; lado < 2; lado++) {
            for (int k = 0; k < 4; k++) {
                float[] v = q[lado == 0 ? k : 3 - k];
                vc.vertex(m, v[0], v[1], 0F).color(cr, cg, cb, 255).uv(v[2], v[3]).overlayCoords(OverlayTexture.NO_OVERLAY)
                        .uv2(0xF000F0).normal(n, 0F, 0F, lado == 0 ? 1F : -1F).endVertex();
            }
        }
        ps.popPose();
    }
}
