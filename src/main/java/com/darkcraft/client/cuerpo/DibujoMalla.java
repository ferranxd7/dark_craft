package com.darkcraft.client.cuerpo;

import com.darkcraft.cuerpo.DatosCuerpo;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Dibuja una parte de la malla de un cuerpo con sus huesos (parte 13b; la de los enemigos, de {@code tools/enemigos/malla3d.py}):
 * cada punto, la mezcla de lo que le hacen sus dos huesos (se calcula una vez por punto) y su normal girada igual (la luz suave);
 * las caras de cuatro y los triangulos (como caras de cuatro con el ultimo punto repetido).
 *
 * <p>Y la ceniza (al morir los enemigos, "caen y se deshacen en ceniza"): con {@link Como#ceniza} de 0 a 1 cada cara, a su tiempo
 * (de arriba abajo del cuerpo y un poco al azar), se pone al rojo por el borde, se vuelve gris, se encoge, sube y se la lleva el
 * aire, y se va.
 */
public final class DibujoMalla {
    private DibujoMalla() {}

    /** Como se dibuja: el color (y el alfa), la luz y lo que va de la ceniza (0, nada; 1, ya no queda nada). */
    public static final class Como {
        public float r = 1F, g = 1F, b = 1F, a = 1F;
        public float ceniza;
        /** Hacia donde se lleva el aire la ceniza (en los ejes del cuerpo, pixeles). */
        public float vientoX = 3F, vientoZ = -2F;
        /** La altura del cuerpo en reposo (para el orden de la ceniza: de la cabeza a los pies). */
        public float alto = 32F;
    }

    private static float[] px = new float[0], nx = new float[0];
    private static final float[] cx = new float[4], cy = new float[4], cz = new float[4], cnx = new float[4], cny = new float[4],
            cnz = new float[4], cu = new float[4], cv = new float[4];

    public static void parte(DatosCuerpo.Parte parte, Matrix4f[] mats, PoseStack.Pose pp, VertexConsumer vc, int luz, int overlay,
                             int tw, int th, Como como) {
        int n = parte.puntos();
        if (px.length < n * 3) {
            px = new float[n * 3];
            nx = new float[n * 3];
        }
        float[] pos = parte.pos(), wa = parte.wa(), nor = parte.normales();
        int[] ia = parte.a(), ib = parte.b();
        for (int i = 0; i < n; i++) {
            float x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2];
            Matrix4f ma = mats[ia[i]];
            float w = wa[i];
            float ox = ma.m00() * x + ma.m10() * y + ma.m20() * z + ma.m30();
            float oy = ma.m01() * x + ma.m11() * y + ma.m21() * z + ma.m31();
            float oz = ma.m02() * x + ma.m12() * y + ma.m22() * z + ma.m32();
            float qx = 0, qy = 0, qz = 0;
            if (nor != null) {
                float a = nor[i * 3], b = nor[i * 3 + 1], c = nor[i * 3 + 2];
                qx = ma.m00() * a + ma.m10() * b + ma.m20() * c;
                qy = ma.m01() * a + ma.m11() * b + ma.m21() * c;
                qz = ma.m02() * a + ma.m12() * b + ma.m22() * c;
            }
            if (w < 0.999F) {
                Matrix4f mb = mats[ib[i]];
                float w2 = 1F - w;
                ox = ox * w + (mb.m00() * x + mb.m10() * y + mb.m20() * z + mb.m30()) * w2;
                oy = oy * w + (mb.m01() * x + mb.m11() * y + mb.m21() * z + mb.m31()) * w2;
                oz = oz * w + (mb.m02() * x + mb.m12() * y + mb.m22() * z + mb.m32()) * w2;
                if (nor != null) {
                    float a = nor[i * 3], b = nor[i * 3 + 1], c = nor[i * 3 + 2];
                    qx = qx * w + (mb.m00() * a + mb.m10() * b + mb.m20() * c) * w2;
                    qy = qy * w + (mb.m01() * a + mb.m11() * b + mb.m21() * c) * w2;
                    qz = qz * w + (mb.m02() * a + mb.m12() * b + mb.m22() * c) * w2;
                }
            }
            px[i * 3] = ox;
            px[i * 3 + 1] = oy;
            px[i * 3 + 2] = oz;
            if (nor != null) {
                float l = (float) Math.sqrt(qx * qx + qy * qy + qz * qz);
                if (l > 1e-6F) {
                    qx /= l;
                    qy /= l;
                    qz /= l;
                }
                nx[i * 3] = qx;
                nx[i * 3 + 1] = qy;
                nx[i * 3 + 2] = qz;
            }
        }
        Matrix4f m4 = pp.pose();
        Matrix3f m3 = pp.normal();
        int[] caras = parte.caras();
        for (int c = 0; c + 3 < caras.length; c += 4)
            cara(parte, m4, m3, vc, luz, overlay, tw, th, como, c, caras[c], caras[c + 1], caras[c + 2], caras[c + 3], nor != null);
        int[] tris = parte.tris();
        for (int c = 0; c + 2 < tris.length; c += 3)
            cara(parte, m4, m3, vc, luz, overlay, tw, th, como, 100000 + c, tris[c], tris[c + 1], tris[c + 2], tris[c + 2], nor != null);
    }

    private static float suave(float a, float b, float x) {
        float s = Math.max(0F, Math.min(1F, (x - a) / (b - a)));
        return s * s * (3 - 2 * s);
    }

    private static float azar(int k) {
        int h = k * 0x9E3779B1;
        h ^= h >>> 15;
        h *= 0x85EBCA77;
        h ^= h >>> 13;
        return (h & 0xFFFFFF) / (float) 0xFFFFFF;
    }

    private static void cara(DatosCuerpo.Parte parte, Matrix4f m4, Matrix3f m3, VertexConsumer vc, int luz, int overlay, int tw,
                             int th, Como como, int id, int i0, int i1, int i2, int i3, boolean conNormales) {
        int[] ids = {i0, i1, i2, i3};
        float[] uv = parte.uv();
        for (int k = 0; k < 4; k++) {
            int i = ids[k];
            cx[k] = px[i * 3];
            cy[k] = px[i * 3 + 1];
            cz[k] = px[i * 3 + 2];
            cu[k] = uv[i * 2] / tw;
            cv[k] = uv[i * 2 + 1] / th;
        }
        // la normal de la cara (de las diagonales), si la parte no las trae
        float fnx = 0, fny = 0, fnz = 0;
        if (!conNormales) {
            float ax = cx[2] - cx[0], ay = cy[2] - cy[0], az = cz[2] - cz[0];
            float bx = cx[3] - cx[1], by = cy[3] - cy[1], bz = cz[3] - cz[1];
            fnx = ay * bz - az * by;
            fny = az * bx - ax * bz;
            fnz = ax * by - ay * bx;
            float l = (float) Math.sqrt(fnx * fnx + fny * fny + fnz * fnz);
            if (l < 1e-7F) return;
            fnx /= l;
            fny /= l;
            fnz /= l;
        }
        for (int k = 0; k < 4; k++) {
            int i = ids[k];
            cnx[k] = conNormales ? nx[i * 3] : fnx;
            cny[k] = conNormales ? nx[i * 3 + 1] : fny;
            cnz[k] = conNormales ? nx[i * 3 + 2] : fnz;
        }
        float r = como.r, g = como.g, b = como.b, a = como.a;
        int l = luz;
        if (como.ceniza > 0F) {
            // la ceniza: cuando le toca a esta cara (de la cabeza a los pies, segun donde esta en reposo, y algo al azar)
            float[] pos = parte.pos();
            float alto = (pos[i0 * 3 + 1] + pos[i2 * 3 + 1]) * 0.5F;
            float rnd = azar(id * 31 + parte.nombre().hashCode());
            float turno = 0.62F * (1F - Math.max(0F, Math.min(1F, alto / como.alto))) + 0.3F * rnd;
            float s = (como.ceniza * 1.12F - turno * 0.7F) / 0.42F;
            if (s >= 1F) return;
            if (s > 0F) {
                float gris = Math.min(1F, s * 2.4F);
                float brasa = suave(0.05F, 0.25F, s) * (1F - suave(0.3F, 0.55F, s));
                float ce = 0.22F + 0.06F * rnd;
                r = r + (ce - r) * gris;
                g = g + (ce * 0.95F - g) * gris;
                b = b + (ce * 0.9F - b) * gris;
                if (brasa > 0.05F) {
                    r = r + (1.0F - r) * brasa * 0.85F;
                    g = g + (0.42F - g) * brasa * 0.85F;
                    b = b + (0.1F - b) * brasa * 0.85F;
                    l = 0xF000F0;
                }
                a *= 1F - suave(0.55F, 1F, s);
                float enc = 1F - suave(0.3F, 1F, s);
                float sube = s * s * 7F;
                float mx = (cx[0] + cx[1] + cx[2] + cx[3]) * 0.25F, my = (cy[0] + cy[1] + cy[2] + cy[3]) * 0.25F,
                        mz = (cz[0] + cz[1] + cz[2] + cz[3]) * 0.25F;
                float dx = como.vientoX * s * s * (0.6F + rnd), dz = como.vientoZ * s * s * (0.6F + azar(id * 7 + 3));
                for (int k = 0; k < 4; k++) {
                    cx[k] = mx + (cx[k] - mx) * enc + dx;
                    cy[k] = my + (cy[k] - my) * enc + sube;
                    cz[k] = mz + (cz[k] - mz) * enc + dz;
                }
            }
        }
        for (int k = 0; k < 4; k++)
            vc.vertex(m4, cx[k], cy[k], cz[k]).color(r, g, b, a).uv(cu[k], cv[k]).overlayCoords(overlay).uv2(l)
                    .normal(m3, cnx[k], cny[k], cnz[k]).endVertex();
    }
}
