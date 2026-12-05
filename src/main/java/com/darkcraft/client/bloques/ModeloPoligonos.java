package com.darkcraft.client.bloques;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.GsonHelper;
import net.minecraftforge.client.RenderTypeGroup;
import net.minecraftforge.client.model.IModelBuilder;
import net.minecraftforge.client.model.geometry.IGeometryBakingContext;
import net.minecraftforge.client.model.geometry.IGeometryLoader;
import net.minecraftforge.client.model.geometry.IUnbakedGeometry;
import net.minecraftforge.client.model.pipeline.QuadBakingVertexConsumer;
import org.joml.Matrix4f;
import org.joml.Vector4f;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * Un modelo de caras sueltas (parte 11b: los tejados lisos y los chapiteles, {@code tools/bloques/tejados.py}): el cargador
 * {@code darkcraft:poligonos} (lo registra {@link ClienteBloques}). En el JSON, {@code "caras"}: cada una con {@code "t"} (la
 * textura, sin #), {@code "p"} (3 o 4 puntos en 1/16, ya en su orden hacia fuera), {@code "uv"} (los suyos, en 0..16),
 * {@code "n"} (la normal), si esta en una cara del bloque, {@code "c"} (la cara: el juego la quita cuando el vecino la
 * tapa), si va sin sombra (las llamas, como las de los modelos de caja con {@code "shade": false}), {@code "s": 0} y, si va a
 * plena luz (la llama de la antorcha de los aldeanos, parte 13d1: reluce tambien a oscuras), {@code "l": 1}. Todo lo
 * calcula {@code tejados.py} o lo hecho en Blender ({@code tools/blender}, parte 12g: las vallas y los objetos); el giro del
 * estado se aplica aqui.
 */
public final class ModeloPoligonos implements IUnbakedGeometry<ModeloPoligonos> {
    public static final IGeometryLoader<ModeloPoligonos> CARGADOR =
            (json, ctx) -> new ModeloPoligonos(GsonHelper.getAsJsonArray(json, "caras"));

    private record Cara(String textura, float[][] puntos, float[][] uv, float[] normal, Direction corte, boolean sombra,
                        boolean luz) {}

    private final List<Cara> caras = new ArrayList<>();

    ModeloPoligonos(JsonArray lista) {
        for (JsonElement e : lista) {
            JsonObject o = e.getAsJsonObject();
            JsonArray p = o.getAsJsonArray("p"), uv = o.getAsJsonArray("uv"), n = o.getAsJsonArray("n");
            float[][] pts = new float[p.size()][3];
            float[][] uvs = new float[uv.size()][2];
            for (int i = 0; i < p.size(); i++) {
                JsonArray q = p.get(i).getAsJsonArray();
                for (int k = 0; k < 3; k++) pts[i][k] = q.get(k).getAsFloat() / 16F;
                JsonArray w = uv.get(i).getAsJsonArray();
                uvs[i][0] = w.get(0).getAsFloat();
                uvs[i][1] = w.get(1).getAsFloat();
            }
            float[] nn = {n.get(0).getAsFloat(), n.get(1).getAsFloat(), n.get(2).getAsFloat()};
            Direction corte = o.has("c") ? Direction.byName(o.get("c").getAsString()) : null;
            boolean sombra = !o.has("s") || o.get("s").getAsInt() != 0;
            boolean luz = o.has("l") && o.get("l").getAsInt() != 0;
            caras.add(new Cara(GsonHelper.getAsString(o, "t"), pts, uvs, nn, corte, sombra, luz));
        }
    }

    @Override
    public BakedModel bake(IGeometryBakingContext ctx, ModelBaker baker, Function<Material, TextureAtlasSprite> texturas,
                           ModelState estado, ItemOverrides overrides, ResourceLocation donde) {
        TextureAtlasSprite particula = texturas.apply(ctx.getMaterial("particle"));
        RenderTypeGroup tipos = ctx.getRenderTypeHint() != null ? ctx.getRenderType(ctx.getRenderTypeHint()) : RenderTypeGroup.EMPTY;
        IModelBuilder<?> b = IModelBuilder.of(ctx.useAmbientOcclusion(), ctx.useBlockLight(), ctx.isGui3d(), ctx.getTransforms(),
                overrides, particula, tipos);
        Matrix4f giro = estado.getRotation().getMatrix();
        boolean gira = !estado.getRotation().isIdentity();
        java.util.Map<String, TextureAtlasSprite> sprites = new java.util.HashMap<>();
        for (Cara c : caras) {
            TextureAtlasSprite tex = sprites.computeIfAbsent(c.textura(), k -> texturas.apply(ctx.getMaterial(k)));
            float[] n = c.normal();
            float[][] p = c.puntos();
            Direction corte = c.corte();
            if (gira) {
                p = new float[c.puntos().length][];
                for (int i = 0; i < p.length; i++) p[i] = girar(giro, c.puntos()[i], true);
                n = girar(giro, n, false);
                if (corte != null) corte = Direction.rotate(giro, corte);
            }
            QuadBakingVertexConsumer.Buffered q = new QuadBakingVertexConsumer.Buffered();
            q.setSprite(tex);
            q.setDirection(direccion(n));
            q.setTintIndex(-1);
            q.setShade(c.sombra());
            q.setHasAmbientOcclusion(!c.luz());
            for (int k = 0; k < 4; k++) {
                int i = Math.min(k, p.length - 1);   // (el triangulo, con el ultimo punto repetido)
                q.vertex(p[i][0], p[i][1], p[i][2]);
                q.color(255, 255, 255, 255);
                q.uv(tex.getU(c.uv()[i][0]), tex.getV(c.uv()[i][1]));
                // (a plena luz: el juego coge lo mas alto entre esto y la luz del sitio —Forge, applyBakedLighting—)
                if (c.luz()) q.uv2(240, 240);
                else q.uv2(0, 0);
                q.normal(n[0], n[1], n[2]);
                q.endVertex();
            }
            BakedQuad quad = q.getQuad();
            if (corte != null) b.addCulledFace(corte, quad);
            else b.addUnculledFace(quad);
        }
        return b.build();
    }

    private static float[] girar(Matrix4f giro, float[] v, boolean punto) {
        Vector4f w = punto ? new Vector4f(v[0] - 0.5F, v[1] - 0.5F, v[2] - 0.5F, 1) : new Vector4f(v[0], v[1], v[2], 0);
        giro.transform(w);
        return punto ? new float[]{w.x() + 0.5F, w.y() + 0.5F, w.z() + 0.5F} : new float[]{w.x(), w.y(), w.z()};
    }

    /** La direccion de la cara para la luz del juego: arriba o abajo si se inclina hacia alli; si no, la mas cercana. */
    private static Direction direccion(float[] n) {
        if (n[1] > 0.3F) return Direction.UP;
        if (n[1] < -0.3F) return Direction.DOWN;
        return Direction.getNearest(n[0], n[1], n[2]);
    }
}
