package com.darkcraft.client.fauna;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Un animal tal como sale de Blender (parte 11h: {@code tools/blender/animales3d.py}, {@code assets/darkcraft/animales/<animal>.json}):
 * los huesos (su pivote respecto al padre y sus cubos, con el sitio de su textura) y las animaciones (por hueso, el giro y la
 * posicion de cada tick, ya en los ejes del juego). Se lee del jar una vez.
 */
public final class DatosAnimal {
    public record Cubo(float x, float y, float z, float w, float h, float d, int u, int v) {}

    public record Hueso(String nombre, String padre, float px, float py, float pz, List<Cubo> cubos) {}

    /** Una animacion: su largo (s), si se repite y, por hueso, los giros (grados), posiciones y escalas de cada tick (o null). */
    public record Anim(float largo, boolean bucle, int fotogramas, Map<String, float[]> giros, Map<String, float[]> posiciones,
                       Map<String, float[]> escalas) {}

    public final int ancho, alto;
    public final List<Hueso> huesos = new ArrayList<>();
    public final Map<String, Anim> anims = new LinkedHashMap<>();

    private static final Map<String, DatosAnimal> LEIDOS = new HashMap<>();

    public static synchronized DatosAnimal de(String nombre) {
        return LEIDOS.computeIfAbsent(nombre, DatosAnimal::leer);
    }

    private static DatosAnimal leer(String nombre) {
        String ruta = "/assets/darkcraft/animales/" + nombre + ".json";
        try (InputStream in = DatosAnimal.class.getResourceAsStream(ruta)) {
            if (in == null) throw new IllegalStateException("no esta " + ruta);
            return new DatosAnimal(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("no se ha podido leer " + ruta, e);
        }
    }

    private DatosAnimal(JsonObject o) {
        JsonArray tex = o.getAsJsonArray("textura");
        ancho = tex.get(0).getAsInt();
        alto = tex.get(1).getAsInt();
        for (JsonElement e : o.getAsJsonArray("huesos")) {
            JsonObject h = e.getAsJsonObject();
            float[] p = floats(h.getAsJsonArray("pivote"));
            List<Cubo> cubos = new ArrayList<>();
            for (JsonElement ce : h.getAsJsonArray("cubos")) {
                JsonObject c = ce.getAsJsonObject();
                float[] or = floats(c.getAsJsonArray("origen")), t = floats(c.getAsJsonArray("tam"));
                JsonArray uv = c.getAsJsonArray("uv");
                cubos.add(new Cubo(or[0], or[1], or[2], t[0], t[1], t[2], uv.get(0).getAsInt(), uv.get(1).getAsInt()));
            }
            JsonElement padre = h.get("padre");
            huesos.add(new Hueso(h.get("nombre").getAsString(), padre == null || padre.isJsonNull() ? null : padre.getAsString(),
                    p[0], p[1], p[2], cubos));
        }
        JsonObject an = o.getAsJsonObject("anims");
        for (Map.Entry<String, JsonElement> e : an.entrySet()) {
            JsonObject a = e.getValue().getAsJsonObject();
            Map<String, float[]> giros = new HashMap<>(), pos = new HashMap<>(), esc = new HashMap<>();
            int n = 0;
            for (Map.Entry<String, JsonElement> ch : a.getAsJsonObject("canales").entrySet()) {
                JsonObject c = ch.getValue().getAsJsonObject();
                if (c.has("rot")) {
                    float[] v = filas(c.getAsJsonArray("rot"));
                    giros.put(ch.getKey(), v);
                    n = Math.max(n, v.length / 3);
                }
                if (c.has("pos")) {
                    float[] v = filas(c.getAsJsonArray("pos"));
                    pos.put(ch.getKey(), v);
                    n = Math.max(n, v.length / 3);
                }
                if (c.has("esc")) {
                    float[] v = filas(c.getAsJsonArray("esc"));
                    esc.put(ch.getKey(), v);
                    n = Math.max(n, v.length / 3);
                }
            }
            anims.put(e.getKey(), new Anim(a.get("largo").getAsFloat(), a.get("bucle").getAsBoolean(), Math.max(n - 1, 1), giros, pos,
                    esc));
        }
    }

    private static float[] floats(JsonArray a) {
        float[] r = new float[a.size()];
        for (int i = 0; i < r.length; i++) r[i] = a.get(i).getAsFloat();
        return r;
    }

    private static float[] filas(JsonArray a) {
        float[] r = new float[a.size() * 3];
        for (int i = 0; i < a.size(); i++) {
            JsonArray f = a.get(i).getAsJsonArray();
            for (int k = 0; k < 3; k++) r[i * 3 + k] = f.get(k).getAsFloat();
        }
        return r;
    }

    /** La capa del modelo: las piezas con sus cubos y pivotes, como las de los modelos del juego. */
    public LayerDefinition capa() {
        MeshDefinition malla = new MeshDefinition();
        PartDefinition raiz = malla.getRoot();
        Map<String, PartDefinition> defs = new HashMap<>();
        for (Hueso h : huesos) {
            PartDefinition padre = h.padre() == null ? raiz : defs.get(h.padre());
            CubeListBuilder cb = CubeListBuilder.create();
            for (Cubo c : h.cubos()) cb.texOffs(c.u(), c.v()).addBox(c.x(), c.y(), c.z(), c.w(), c.h(), c.d());
            defs.put(h.nombre(), padre.addOrReplaceChild(h.nombre(), cb, PartPose.offset(h.px(), h.py(), h.pz())));
        }
        return LayerDefinition.create(malla, ancho, alto);
    }
}
