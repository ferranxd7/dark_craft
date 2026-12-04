package com.darkcraft.cuerpo;

import org.joml.Matrix4f;
import org.joml.Quaternionf;

/**
 * Los huesos de un cuerpo en una pose (parte 13a2; comun al cliente, que lo dibuja, y al servidor, que mira a quien da la hoja):
 * para cada hueso, la matriz que lleva un punto de la malla en reposo a donde queda,
 * {@code W_padre . T(pivote + desplazamiento) . R(giro) . T(-pivote)} (en pixeles del modelo).
 */
public final class Huesos {
    private Huesos() {}

    public static Matrix4f[] calcular(DatosCuerpo.Variante var, Pose pose, Matrix4f[] out) {
        int n = var.huesos().length;
        if (out == null || out.length < n) {
            out = new Matrix4f[n];
            for (int i = 0; i < n; i++) out[i] = new Matrix4f();
        }
        Quaternionf q = new Quaternionf();
        for (int i = 0; i < n; i++) {
            int padre = var.padres()[i];
            float x = var.pivotes()[i * 3], y = var.pivotes()[i * 3 + 1], z = var.pivotes()[i * 3 + 2];
            Matrix4f m = out[i];
            if (padre < 0) m.identity();
            else m.set(out[padre]);
            q.set(pose.q[i * 4 + 1], pose.q[i * 4 + 2], pose.q[i * 4 + 3], pose.q[i * 4]);
            m.translate(x + pose.p[i * 3], y + pose.p[i * 3 + 1], z + pose.p[i * 3 + 2]).rotate(q).translate(-x, -y, -z);
        }
        return out;
    }
}
