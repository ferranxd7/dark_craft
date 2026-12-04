package com.darkcraft.cuerpo;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Un cuerpo tal como sale de {@code tools/combate/cuerpo.py} (parte 13a2; {@code assets/darkcraft/cuerpos/<nombre>.json}): por
 * variante (el jugador: "ancho" y "fino", los brazos de Steve y de Alex) los huesos (su padre y su pivote, en pixeles del modelo:
 * x a la izquierda del personaje, y arriba desde los pies, z hacia delante), las partes de la malla (cada punto con su sitio en
 * reposo, su uv en pixeles de la textura, sus dos huesos y el peso del primero; las caras de cuatro puntos) y donde estan las
 * manos (para lo que se lleva en ellas). Se lee del jar una vez.
 *
 * <p>El formato 2 (los enemigos, parte 13b: {@code tools/enemigos/malla3d.py}) lleva ademas la normal de cada punto (la luz
 * suave), triangulos ademas de caras de cuatro, el grupo de cada parte (lo que se lleva o no: el capacete, el yelmo de nasal) y
 * su modo ("solido", "brilla": los ojos, a plena luz; "suma": su halo), y la escala del cuerpo (pixeles del modelo por bloque).
 */
public final class DatosCuerpo {
    /** Una parte de la malla (la cabeza, el sombrero, el cuerpo, la chaqueta...: la capa 1 es la de fuera de la piel). */
    public record Parte(String nombre, int capa, float[] pos, float[] uv, int[] a, int[] b, float[] wa, int[] caras,
                        float[] normales, int[] tris, String grupo, String modo) {
        public int puntos() {
            return wa.length;
        }
    }

    /**
     * Los huesos, las partes de la malla, donde estan las manos (la punta del brazo: ahi pone el juego lo que se lleva) y los
     * agarres (el centro del puno, 1,5 por debajo de la muneca: ahi se cogen las armas de Dark Craft), en reposo.
     */
    public record Variante(String[] huesos, int[] padres, float[] pivotes, List<Parte> partes, Map<String, float[]> manos,
                           Map<String, float[]> agarres) {
        public int indice(String hueso) {
            for (int i = 0; i < huesos.length; i++) if (huesos[i].equals(hueso)) return i;
            return -1;
        }
    }

    public final int texAncho, texAlto;
    /** Lo que mide un pixel del modelo en bloques (el jugador, 0,9375 / 16; los enemigos, 1 / 16). */
    public final float escala;
    public final Map<String, Variante> variantes = new HashMap<>();

    private static final Map<String, DatosCuerpo> LEIDOS = new HashMap<>();

    public static synchronized DatosCuerpo de(String nombre) {
        return LEIDOS.computeIfAbsent(nombre, DatosCuerpo::leer);
    }

    private static DatosCuerpo leer(String nombre) {
        String ruta = "/assets/darkcraft/cuerpos/" + nombre + ".json";
        try (InputStream in = DatosCuerpo.class.getResourceAsStream(ruta)) {
            if (in == null) throw new IllegalStateException("no esta " + ruta);
            return new DatosCuerpo(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("no se ha podido leer " + ruta, e);
        }
    }

    private static int[] enteros(JsonObject p, String clave) {
        if (!p.has(clave)) return new int[0];
        JsonArray qs = p.getAsJsonArray(clave);
        int[] out = new int[qs.size()];
        for (int i = 0; i < out.length; i++) out[i] = qs.get(i).getAsInt();
        return out;
    }

    private static Map<String, float[]> puntos(JsonObject v, String clave) {
        Map<String, float[]> out = new HashMap<>();
        if (!v.has(clave)) return out;
        for (Map.Entry<String, JsonElement> m : v.getAsJsonObject(clave).entrySet()) {
            JsonArray p = m.getValue().getAsJsonArray();
            out.put(m.getKey(), new float[]{p.get(0).getAsFloat(), p.get(1).getAsFloat(), p.get(2).getAsFloat()});
        }
        return out;
    }

    private DatosCuerpo(JsonObject o) {
        JsonArray tex = o.getAsJsonArray("textura");
        texAncho = tex.get(0).getAsInt();
        texAlto = tex.get(1).getAsInt();
        escala = o.has("escala") ? o.get("escala").getAsFloat() : 0.9375F / 16F;
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("variantes").entrySet()) {
            JsonObject v = e.getValue().getAsJsonObject();
            JsonArray hs = v.getAsJsonArray("huesos");
            String[] nombres = new String[hs.size()];
            int[] padres = new int[hs.size()];
            float[] piv = new float[hs.size() * 3];
            for (int i = 0; i < hs.size(); i++) {
                JsonObject h = hs.get(i).getAsJsonObject();
                nombres[i] = h.get("n").getAsString();
                padres[i] = h.get("padre").getAsInt();
                JsonArray p = h.getAsJsonArray("pivote");
                for (int k = 0; k < 3; k++) piv[i * 3 + k] = p.get(k).getAsFloat();
            }
            List<Parte> partes = new ArrayList<>();
            for (JsonElement pe : v.getAsJsonArray("partes")) {
                JsonObject p = pe.getAsJsonObject();
                JsonArray vs = p.getAsJsonArray("v");
                int n = vs.size() / 8;
                float[] pos = new float[n * 3], uv = new float[n * 2], wa = new float[n];
                int[] a = new int[n], b = new int[n];
                for (int i = 0; i < n; i++) {
                    int k = i * 8;
                    pos[i * 3] = vs.get(k).getAsFloat();
                    pos[i * 3 + 1] = vs.get(k + 1).getAsFloat();
                    pos[i * 3 + 2] = vs.get(k + 2).getAsFloat();
                    uv[i * 2] = vs.get(k + 3).getAsFloat();
                    uv[i * 2 + 1] = vs.get(k + 4).getAsFloat();
                    a[i] = vs.get(k + 5).getAsInt();
                    b[i] = vs.get(k + 6).getAsInt();
                    wa[i] = vs.get(k + 7).getAsFloat();
                }
                int[] caras = enteros(p, "q");
                int[] tris = enteros(p, "t");
                float[] nor = null;
                if (p.has("n")) {
                    JsonArray ns = p.getAsJsonArray("n");
                    nor = new float[ns.size()];
                    for (int i = 0; i < nor.length; i++) nor[i] = ns.get(i).getAsFloat();
                }
                partes.add(new Parte(p.get("nombre").getAsString(), p.get("capa").getAsInt(), pos, uv, a, b, wa, caras, nor, tris,
                        p.has("grupo") ? p.get("grupo").getAsString() : null, p.has("modo") ? p.get("modo").getAsString() : "solido"));
            }
            variantes.put(e.getKey(), new Variante(nombres, padres, piv, partes, puntos(v, "manos"), puntos(v, "agarres")));
        }
    }
}
