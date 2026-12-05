package com.darkcraft.cuerpo;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * Las animaciones de un cuerpo tal como salen de {@code tools/combate/movimientos.py} (parte 13a2;
 * {@code assets/darkcraft/animaciones/<nombre>.json}): cada una, muestreada a {@link #fps} fotogramas por segundo, con el giro
 * (cuaternion w, x, y, z) y el desplazamiento (pixeles) de cada hueso en los ejes de su padre; entre dos fotogramas, la mezcla
 * (el giro por el camino corto). Las de andar van con lo andado ({@code fase} "distancia": una vuelta cada {@code zancada}
 * bloques).
 */
public final class Animaciones {
    public final int fps;
    public final String[] huesos;
    public final Map<String, Clip> clips = new HashMap<>();

    public final class Clip {
        public final String nombre;
        public final float largo;
        public final boolean bucle, porDistancia;
        /** Bloques por vuelta (las de andar). */
        public final float zancada;
        /** Los huesos que mueve (los demas, quietos: para mezclar solo lo suyo). */
        public final boolean[] usa;
        /**
         * Lo del combate (los golpes; si no, null): cuando corta la hoja (desde, hasta), de cuando a cuando se echa hacia delante
         * y cuantos bloques (desde, hasta, bloques; puede haber varios tramos seguidos: {@link #avanceAhora}), y desde cuando se
         * puede pedir el siguiente y desde cuando empieza (segundos).
         */
        public final float[] corta, avance, combo;
        /**
         * Desde cuando se puede rodar (cortando lo que queda; null: hasta que acaba), cuando no le hace nada un golpe (rodando:
         * desde, hasta) y cuando un golpe recibido no le tambalea (el fuerte: desde, hasta). Segundos; null, nunca.
         */
        public final float[] rodar, inmune, hiper;
        /** Cuando se le puede dar el golpe critico (los enemigos: con la guardia rota y desviado; parte 13b2). */
        public final float[] abierto;
        /**
         * Cuando su arma da contra el suelo y, si se queda clavada, cuando la saca (los enemigos: el golpe de arriba abajo y el
         * salto del caballero acorazado; parte 13c2). Null, nunca.
         */
        public final float[] suelo;
        /** De cuando a cuando el arma va arrastrando por el suelo (el arrastre del verdugo, parte 13f2a: las chispas). Null, nunca. */
        public final float[] arrastra;
        /**
         * Los golpes criticos (parte 13b3): cuando da cada uno de sus dos golpes y que parte del dano (t1, parte1, t2, parte2), a
         * cuanto se pone el enemigo (bloques, de centro a centro) y, los de quien lo recibe, desde cuando esta tendido en el suelo
         * (si muere ahi, se queda tendido y se deshace en ceniza). Null, nada.
         */
        public final float[] critico, distancia, tendido;
        /**
         * Lo del arco (parte 13e2, el arquero): de cuando a cuando la mano derecha tiene la cuerda (tramos: desde, hasta...), cuando
         * coge la flecha y cuando la encoca, y cuando sale (al soltar) o desde cuando puede soltar (tensando). Null, nada.
         */
        public final float[] cuerda, flecha, suelta;
        /** Lo de la ballesta (parte 13e2b, el ballestero): cuando la cuerda queda en la nuez al armarla. Null, nada. */
        public final float[] cebada;
        /**
         * Lo de los grandes (parte 13h1, el caballero gigante): cuando pisa cada pie en las de andar (fracciones de la vuelta: el
         * suelo tiembla, sale el polvo y suena el paso) y, en las de una vez, cuando da contra el suelo con todo el cuerpo
         * (segundos: al caer de rodillas, al derrumbarse, un pisoton). Null, nada.
         */
        public final float[] pisadas, impactos;
        /**
         * Los pisotones (parte 13h2, el caballero gigante): cuando pisa con todo su peso, con que pie (0 el derecho, 1 el izquierdo) y
         * lo fuerte (de 0 a 1), de tres en tres: la onda, el polvo alrededor del pie y el temblor. Null, nada.
         */
        public final float[] pisotones;
        private final float[][] q, p;
        /**
         * El arma suelta de las manos (parte 13e2b: la ballesta al armarla, apoyada en el suelo): por fotograma, su agarre (x, y, z,
         * pixeles) y su giro (w, x, y, z) en los ejes del cuerpo. Null: va en la mano.
         */
        private final float[][] arma;

        Clip(String nombre, JsonObject c) {
            this.nombre = nombre;
            largo = c.get("largo").getAsFloat();
            bucle = c.get("bucle").getAsBoolean();
            porDistancia = "distancia".equals(c.get("fase").getAsString());
            zancada = c.has("zancada") ? c.get("zancada").getAsFloat() : 1F;
            usa = new boolean[huesos.length];
            for (JsonElement h : c.getAsJsonArray("huesos")) {
                for (int i = 0; i < huesos.length; i++) if (huesos[i].equals(h.getAsString())) usa[i] = true;
            }
            JsonObject cb = c.has("combate") ? c.getAsJsonObject("combate") : null;
            corta = cb != null && cb.has("corta") ? floats(cb.getAsJsonArray("corta")) : null;
            avance = cb != null && cb.has("avance") ? floats(cb.getAsJsonArray("avance")) : null;
            combo = cb != null && cb.has("combo") ? floats(cb.getAsJsonArray("combo")) : null;
            rodar = cb != null && cb.has("rodar") ? floats(cb.getAsJsonArray("rodar")) : null;
            inmune = cb != null && cb.has("inmune") ? floats(cb.getAsJsonArray("inmune")) : null;
            hiper = cb != null && cb.has("hiper") ? floats(cb.getAsJsonArray("hiper")) : null;
            abierto = cb != null && cb.has("abierto") ? floats(cb.getAsJsonArray("abierto")) : null;
            suelo = cb != null && cb.has("suelo") ? floats(cb.getAsJsonArray("suelo")) : null;
            arrastra = cb != null && cb.has("arrastra") ? floats(cb.getAsJsonArray("arrastra")) : null;
            critico = cb != null && cb.has("critico") ? floats(cb.getAsJsonArray("critico")) : null;
            distancia = cb != null && cb.has("distancia") ? floats(cb.getAsJsonArray("distancia")) : null;
            tendido = cb != null && cb.has("tendido") ? floats(cb.getAsJsonArray("tendido")) : null;
            cuerda = cb != null && cb.has("cuerda") ? floats(cb.getAsJsonArray("cuerda")) : null;
            flecha = cb != null && cb.has("flecha") ? floats(cb.getAsJsonArray("flecha")) : null;
            suelta = cb != null && cb.has("suelta") ? floats(cb.getAsJsonArray("suelta")) : null;
            cebada = cb != null && cb.has("cebada") ? floats(cb.getAsJsonArray("cebada")) : null;
            pisadas = cb != null && cb.has("pisadas") ? floats(cb.getAsJsonArray("pisadas")) : null;
            impactos = cb != null && cb.has("impactos") ? floats(cb.getAsJsonArray("impactos")) : null;
            pisotones = cb != null && cb.has("pisotones") ? floats(cb.getAsJsonArray("pisotones")) : null;
            if (c.has("arma")) {
                JsonArray as = c.getAsJsonArray("arma");
                arma = new float[as.size()][];
                for (int f = 0; f < arma.length; f++) arma[f] = floats(as.get(f).getAsJsonArray());
            } else {
                arma = null;
            }
            JsonArray qs = c.getAsJsonArray("q"), ps = c.getAsJsonArray("p");
            q = new float[qs.size()][];
            p = new float[ps.size()][];
            for (int f = 0; f < q.length; f++) {
                JsonArray a = qs.get(f).getAsJsonArray(), b = ps.get(f).getAsJsonArray();
                q[f] = new float[a.size()];
                p[f] = new float[b.size()];
                for (int k = 0; k < q[f].length; k++) q[f][k] = a.get(k).getAsFloat();
                for (int k = 0; k < p[f].length; k++) p[f][k] = b.get(k).getAsFloat();
            }
        }

        /** Si a los t segundos la mano derecha tiene la cuerda del arco (en un tramo de {@link #cuerda}). */
        public boolean enCuerda(float t) {
            if (cuerda == null) return false;
            for (int k = 0; k + 1 < cuerda.length; k += 2)
                if (t >= cuerda[k] && t <= cuerda[k + 1]) return true;
            return false;
        }

        public int fotogramas() {
            return q.length;
        }

        /** Si el arma va suelta de las manos en este clip ({@link #armaEn}). */
        public boolean armaSuelta() {
            return arma != null;
        }

        /**
         * Donde va el arma suelta a los t segundos: {@code out} = agarre x, y, z (pixeles, ejes del cuerpo) y el giro w, x, y, z.
         * False si en este clip va en la mano.
         */
        public boolean armaEn(float t, float[] out) {
            if (arma == null) return false;
            int n = arma.length;
            float f = bucle ? (t / largo - (float) Math.floor(t / largo)) * n : Math.max(0F, Math.min(t * fps, n - 1));
            int a = Math.min(n - 1, (int) f);
            int b = bucle ? (a + 1) % n : Math.min(n - 1, a + 1);
            float s = f - a;
            float[] fa = arma[a], fb = arma[b];
            for (int k = 0; k < 3; k++) out[k] = fa[k] + (fb[k] - fa[k]) * s;
            float w2 = fb[3], x2 = fb[4], y2 = fb[5], z2 = fb[6];
            if (fa[3] * w2 + fa[4] * x2 + fa[5] * y2 + fa[6] * z2 < 0) {
                w2 = -w2;
                x2 = -x2;
                y2 = -y2;
                z2 = -z2;
            }
            float w = fa[3] + (w2 - fa[3]) * s, x = fa[4] + (x2 - fa[4]) * s, y = fa[5] + (y2 - fa[5]) * s, z = fa[6] + (z2 - fa[6]) * s;
            float l = (float) Math.sqrt(w * w + x * x + y * y + z * z);
            out[3] = w / l;
            out[4] = x / l;
            out[5] = y / l;
            out[6] = z / l;
            return true;
        }

        /**
         * Lo que se echa adelante por tick a los {@code t} segundos (bloques; negativo, atras; 0: nada): el tramo del
         * {@link #avance} en el que cae t (con un poco de margen al final, {@code margen} segundos).
         */
        public double avanceAhora(float t, float margen) {
            if (avance == null) return 0;
            for (int k = 0; k + 2 < avance.length; k += 3)
                if (t >= avance[k] && t < avance[k + 1] + margen) return avance[k + 2] / ((avance[k + 1] - avance[k]) * 20.0);
            return 0;
        }

        /** La pose en el segundo t (en bucle da la vuelta; si no, se queda en el ultimo fotograma). */
        public void muestra(float t, Pose out) {
            int n = q.length;
            float f;
            int a, b;
            if (bucle) {
                float vueltas = t / largo;
                f = (vueltas - (float) Math.floor(vueltas)) * n;
                a = Math.min(n - 1, (int) f);
                b = (a + 1) % n;
            } else {
                f = Math.max(0F, Math.min(t * fps, n - 1));
                a = Math.min(n - 1, (int) f);
                b = Math.min(n - 1, a + 1);
            }
            float s = f - a;
            float[] qa = q[a], qb = q[b], pa = p[a], pb = p[b];
            for (int i = 0; i < huesos.length; i++) {
                int k = i * 4;
                float w1 = qa[k], x1 = qa[k + 1], y1 = qa[k + 2], z1 = qa[k + 3];
                float w2 = qb[k], x2 = qb[k + 1], y2 = qb[k + 2], z2 = qb[k + 3];
                if (w1 * w2 + x1 * x2 + y1 * y2 + z1 * z2 < 0) {
                    w2 = -w2;
                    x2 = -x2;
                    y2 = -y2;
                    z2 = -z2;
                }
                out.q[k] = w1 + (w2 - w1) * s;
                out.q[k + 1] = x1 + (x2 - x1) * s;
                out.q[k + 2] = y1 + (y2 - y1) * s;
                out.q[k + 3] = z1 + (z2 - z1) * s;
                Pose.normalizar(out.q, k);
                int j = i * 3;
                out.p[j] = pa[j] + (pb[j] - pa[j]) * s;
                out.p[j + 1] = pa[j + 1] + (pb[j + 1] - pa[j + 1]) * s;
                out.p[j + 2] = pa[j + 2] + (pb[j + 2] - pa[j + 2]) * s;
            }
        }
    }

    private static float[] floats(JsonArray a) {
        float[] f = new float[a.size()];
        for (int i = 0; i < f.length; i++) f[i] = a.get(i).getAsFloat();
        return f;
    }

    public boolean tiene(String nombre) {
        return clips.containsKey(nombre);
    }

    private static final Map<String, Animaciones> LEIDAS = new HashMap<>();

    public static synchronized Animaciones de(String nombre) {
        return LEIDAS.computeIfAbsent(nombre, Animaciones::leer);
    }

    private static Animaciones leer(String nombre) {
        String ruta = "/assets/darkcraft/animaciones/" + nombre + ".json";
        try (InputStream in = Animaciones.class.getResourceAsStream(ruta)) {
            if (in == null) throw new IllegalStateException("no esta " + ruta);
            return new Animaciones(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("no se ha podido leer " + ruta, e);
        }
    }

    private Animaciones(JsonObject o) {
        fps = o.get("fps").getAsInt();
        JsonArray hs = o.getAsJsonArray("huesos");
        huesos = new String[hs.size()];
        for (int i = 0; i < huesos.length; i++) huesos[i] = hs.get(i).getAsString();
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("clips").entrySet())
            clips.put(e.getKey(), new Clip(e.getKey(), e.getValue().getAsJsonObject()));
    }

    public Clip clip(String nombre) {
        Clip c = clips.get(nombre);
        if (c == null) throw new IllegalArgumentException("no hay la animacion " + nombre);
        return c;
    }
}
