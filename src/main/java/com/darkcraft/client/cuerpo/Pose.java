package com.darkcraft.client.cuerpo;

/**
 * Una pose del cuerpo (parte 13a2): por hueso, su giro (cuaternion w, x, y, z) y su desplazamiento (pixeles), en los ejes de su
 * padre. Se mezclan unas con otras (los giros por el camino corto y normalizados: suficiente entre poses parecidas).
 */
public final class Pose {
    public final float[] q, p;

    public Pose(int huesos) {
        q = new float[huesos * 4];
        p = new float[huesos * 3];
        reposo();
    }

    public int huesos() {
        return q.length / 4;
    }

    public void reposo() {
        java.util.Arrays.fill(p, 0F);
        for (int i = 0; i < q.length; i += 4) {
            q[i] = 1F;
            q[i + 1] = q[i + 2] = q[i + 3] = 0F;
        }
    }

    public void copiar(Pose o) {
        System.arraycopy(o.q, 0, q, 0, q.length);
        System.arraycopy(o.p, 0, p, 0, p.length);
    }

    /** Hacia la otra pose con su peso (0: esta, 1: la otra), solo en los huesos de la mascara (null: todos). */
    public void mezclar(Pose o, float w, boolean[] mascara) {
        if (w <= 0F) return;
        if (w > 1F) w = 1F;
        int n = huesos();
        for (int i = 0; i < n; i++) {
            if (mascara != null && !mascara[i]) continue;
            mezclarHueso(i, o, w);
        }
    }

    public void mezclarHueso(int i, Pose o, float w) {
        int k = i * 4;
        float w2 = o.q[k], x2 = o.q[k + 1], y2 = o.q[k + 2], z2 = o.q[k + 3];
        if (q[k] * w2 + q[k + 1] * x2 + q[k + 2] * y2 + q[k + 3] * z2 < 0) {
            w2 = -w2;
            x2 = -x2;
            y2 = -y2;
            z2 = -z2;
        }
        q[k] += (w2 - q[k]) * w;
        q[k + 1] += (x2 - q[k + 1]) * w;
        q[k + 2] += (y2 - q[k + 2]) * w;
        q[k + 3] += (z2 - q[k + 3]) * w;
        normalizar(q, k);
        int j = i * 3;
        p[j] += (o.p[j] - p[j]) * w;
        p[j + 1] += (o.p[j + 1] - p[j + 1]) * w;
        p[j + 2] += (o.p[j + 2] - p[j + 2]) * w;
    }

    /** Gira el hueso i ademas por este cuaternion (antes que lo suyo, en los ejes del padre). */
    public void girarAntes(int i, float w, float x, float y, float z) {
        int k = i * 4;
        float aw = q[k], ax = q[k + 1], ay = q[k + 2], az = q[k + 3];
        q[k] = w * aw - x * ax - y * ay - z * az;
        q[k + 1] = w * ax + x * aw + y * az - z * ay;
        q[k + 2] = w * ay - x * az + y * aw + z * ax;
        q[k + 3] = w * az + x * ay - y * ax + z * aw;
        normalizar(q, k);
    }

    /** Gira el hueso i por un angulo (radianes) alrededor de un eje (de los del padre), antes que lo suyo. */
    public void girarEje(int i, float ex, float ey, float ez, float ang) {
        float s = (float) Math.sin(ang / 2), c = (float) Math.cos(ang / 2);
        girarAntes(i, c, ex * s, ey * s, ez * s);
    }

    static void normalizar(float[] q, int k) {
        float l = (float) Math.sqrt(q[k] * q[k] + q[k + 1] * q[k + 1] + q[k + 2] * q[k + 2] + q[k + 3] * q[k + 3]);
        if (l < 1e-6F) {
            q[k] = 1F;
            q[k + 1] = q[k + 2] = q[k + 3] = 0F;
            return;
        }
        q[k] /= l;
        q[k + 1] /= l;
        q[k + 2] /= l;
        q[k + 3] /= l;
    }
}
