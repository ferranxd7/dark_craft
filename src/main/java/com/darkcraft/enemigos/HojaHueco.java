package com.darkcraft.enemigos;

import com.darkcraft.combate.Arma;
import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Huesos;
import com.darkcraft.cuerpo.Pose;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Vector4f;

/**
 * Donde esta lo que golpea del soldado hueco (y de los que salen de el: el caballero acorazado; parte 13b2; como {@code Combate.hoja} con el caballero): la hoja de su arma (de
 * sus animaciones: el agarre de la mano derecha y la hoja a lo largo de su +z, del {@link Arma#hojaDesde} al
 * {@link Arma#hojaHasta}) y, en el golpe de escudo, el escudo (de lo de abajo a lo de arriba, en el agarre de la izquierda), en el
 * mundo, a los t segundos del clip: el cuerpo en su sitio, mirando hacia el yaw del golpe, a su escala. Sin nada del cliente: lo
 * mira el servidor.
 */
public final class HojaHueco {
    private HojaHueco() {}

    private static Matrix4f[] mats;
    private static Pose pose;

    /** {base, punta} de la hoja. */
    public static synchronized Vec3[] hoja(SoldadoHueco s, Animaciones.Clip c, float t, float yaw, Arma a) {
        return segmento(s, c, t, yaw, "mano_d", "d", 0F, 0F, 1F, a.hojaDesde, a.hojaHasta);
    }

    /** {base, punta} de lo que lleva en la otra mano (la antorcha de los aldeanos, parte 13d2: del agarre izquierdo). */
    public static synchronized Vec3[] otra(SoldadoHueco s, Animaciones.Clip c, float t, float yaw, Arma a) {
        return segmento(s, c, t, yaw, "mano_i", "i", 0F, 0F, 1F, a.hojaDesde, a.hojaHasta);
    }

    /** {abajo, arriba} del escudo (de 7 por debajo del agarre a 7 por encima, a lo largo de lo de arriba del escudo). */
    public static synchronized Vec3[] escudo(SoldadoHueco s, Animaciones.Clip c, float t, float yaw) {
        return segmento(s, c, t, yaw, "mano_i", "i", 0F, 0F, 1F, -7F, 7F);
    }

    /**
     * {arriba, abajo} de lo que cuelga de la mano izquierda (el farol del carcelero, parte 13f2b): de 2 a 9 pixeles por debajo del
     * puno, a plomo (como lo cuelga el cliente, sin lo que se mece).
     */
    public static synchronized Vec3[] colgado(SoldadoHueco s, Animaciones.Clip c, float t, float yaw) {
        Vec3 g = segmento(s, c, t, yaw, "mano_i", "i", 0F, 0F, 1F, 0F, 0F)[0];
        float esc = DatosCuerpo.de(s.cuerpo()).escala;
        return new Vec3[]{g.add(0, -2F * esc, 0), g.add(0, -9F * esc, 0)};
    }

    /** {derecha, izquierda} de la tripa (el barrigazo del carcelero, parte 13f2b): de lado a lado por delante de la cintura. */
    public static synchronized Vec3[] tripa(SoldadoHueco s, Animaciones.Clip c, float t, float yaw) {
        return puntos(s, c, t, yaw, "cintura", new float[]{-4F, 16.4F, 5.4F}, new float[]{4F, 16.4F, 5.4F});
    }

    /**
     * {mejilla, punta del morro} de la boca del perro de guerra (sus mordiscos, parte 13g2): entre las dos quijadas, siguiendo a la
     * cabeza (como `perro_pelea.BOCA`).
     */
    public static synchronized Vec3[] boca(SoldadoHueco s, Animaciones.Clip c, float t, float yaw) {
        return puntos(s, c, t, yaw, "cabeza", new float[]{0F, 16.3F, 12.6F}, new float[]{0F, 16.1F, 17.2F});
    }

    /**
     * {talon, punta} de la planta de un pie ({@code lado}: "d" o "i"), siguiendo al pie (el pisoton del caballero gigante, parte
     * 13h2: la onda sale de ahi).
     */
    public static synchronized Vec3[] pie(SoldadoHueco s, Animaciones.Clip c, float t, float yaw, String lado) {
        float x = "d".equals(lado) ? -1.8F : 1.8F;
        return puntos(s, c, t, yaw, "pie_" + lado, new float[]{x, 0.3F, -1.2F}, new float[]{x, 0.3F, 3.0F});
    }

    /** Dos puntos del cuerpo (pixeles, en los ejes del cuerpo en reposo) que siguen al hueso, en el mundo. */
    private static Vec3[] puntos(SoldadoHueco s, Animaciones.Clip c, float t, float yaw, String hueso, float[] a, float[] b) {
        DatosCuerpo datos = DatosCuerpo.de(s.cuerpo());
        DatosCuerpo.Variante var = datos.variantes.get("base");
        Animaciones an = Animaciones.de(s.cuerpo());
        if (pose == null || pose.q.length != an.huesos.length * 4) pose = new Pose(an.huesos.length);
        c.muestra(t, pose);
        mats = Huesos.calcular(var, pose, mats);
        Matrix4f m = mats[var.indice(hueso)];
        float esc = datos.escala;
        double sy = Math.sin(Math.toRadians(-yaw)), cy = Math.cos(Math.toRadians(-yaw));
        Vec3[] out = new Vec3[2];
        for (int k = 0; k < 2; k++) {
            float[] q = k == 0 ? a : b;
            Vector4f v = m.transform(new Vector4f(q[0], q[1], q[2], 1F));
            double x = v.x * esc, y = v.y * esc, z = v.z * esc;
            out[k] = new Vec3(s.getX() + x * cy + z * sy, s.getY() + y, s.getZ() - x * sy + z * cy);
        }
        return out;
    }

    private static Vec3[] segmento(SoldadoHueco s, Animaciones.Clip c, float t, float yaw, String hueso, String lado, float ex,
                                   float ey, float ez, float desde, float hasta) {
        DatosCuerpo datos = DatosCuerpo.de(s.cuerpo());
        DatosCuerpo.Variante var = datos.variantes.get("base");
        Animaciones an = Animaciones.de(s.cuerpo());
        if (pose == null || pose.q.length != an.huesos.length * 4) pose = new Pose(an.huesos.length);
        c.muestra(t, pose);
        mats = Huesos.calcular(var, pose, mats);
        Matrix4f m = mats[var.indice(hueso)];
        float[] g = var.agarres().get(lado);
        Vector4f agarre = m.transform(new Vector4f(g[0], g[1], g[2], 1F));
        Vector4f eje = m.transform(new Vector4f(ex, ey, ez, 0F));
        float esc = datos.escala;
        double sy = Math.sin(Math.toRadians(-yaw)), cy = Math.cos(Math.toRadians(-yaw));
        Vec3[] out = new Vec3[2];
        for (int k = 0; k < 2; k++) {
            float d = k == 0 ? desde : hasta;
            double x = (agarre.x + eje.x * d) * esc, y = (agarre.y + eje.y * d) * esc, z = (agarre.z + eje.z * d) * esc;
            // el giro del cuerpo (como Axis.YP.rotationDegrees(-yaw))
            out[k] = new Vec3(s.getX() + x * cy + z * sy, s.getY() + y, s.getZ() - x * sy + z * cy);
        }
        return out;
    }
}
