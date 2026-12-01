package com.darkcraft.client.bloques;

import com.darkcraft.bloques.Voxeles;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.BlockElementFace;
import net.minecraft.client.renderer.block.model.BlockFaceUV;
import net.minecraft.client.renderer.block.model.FaceBakery;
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
import org.joml.Vector3f;

import java.util.function.Function;

/**
 * El modelo de una talla (fase 3, {@code bloques/Talla}): el cargador {@code darkcraft:talla} (lo registra
 * {@link ClienteBloques}) hace las caras de una pieza de sus voxeles ({@link Voxeles}): en cada direccion y cada capa, las
 * caras libres de cada material juntadas en rectangulos (mallado voraz), con las uv de un bloque normal (las de cada punto,
 * como las caras sin uv del juego: asi una pieza casa con los bloques enteros de al lado) y la textura de su ranura
 * ({@code "1"}, {@code "2"}... en el JSON). Las caras del borde del bloque se quitan si el vecino lo tapa.
 *
 * <p>En el JSON: {@code "familia"}, {@code "pieza"} y, si las hay, {@code "translucidas"}: las ranuras de vidrio (parte 10t: las
 * vidrieras de las ventanas y del roseton de la catedral de la Ciudad Portuaria), que van en su propia capa translucida (la
 * piedra en la suya, solida): la cara de la piedra que da al vidrio se pinta (se ve a traves) y la del vidrio que da a otro
 * vidrio o a la piedra, no.
 */
public final class ModeloTalla implements IUnbakedGeometry<ModeloTalla> {
    public static final IGeometryLoader<ModeloTalla> CARGADOR = (json, ctx) -> {
        boolean[] vidrio = new boolean[256];
        if (json.has("translucidas"))
            for (com.google.gson.JsonElement e : GsonHelper.getAsJsonArray(json, "translucidas")) vidrio[e.getAsInt() & 0xFF] = true;
        return new ModeloTalla(GsonHelper.getAsString(json, "familia"), GsonHelper.getAsInt(json, "pieza"), vidrio);
    };

    private static final FaceBakery HORNO = new FaceBakery();

    private final String familia;
    private final int pieza;
    /** Las ranuras de vidrio (translucidas). */
    private final boolean[] vidrio;

    ModeloTalla(String familia, int pieza, boolean[] vidrio) {
        this.familia = familia;
        this.pieza = pieza;
        this.vidrio = vidrio;
    }

    @Override
    public BakedModel bake(IGeometryBakingContext ctx, ModelBaker baker, Function<Material, TextureAtlasSprite> texturas,
                           ModelState estado, ItemOverrides overrides, ResourceLocation donde) {
        TextureAtlasSprite[] tex = new TextureAtlasSprite[256];
        TextureAtlasSprite particula = ctx.hasMaterial("particle") ? texturas.apply(ctx.getMaterial("particle")) : null;
        for (int k = 1; k < 16; k++) {
            String n = Integer.toString(k);
            if (ctx.hasMaterial(n)) tex[k] = texturas.apply(ctx.getMaterial(n));
        }
        if (particula == null) particula = tex[1] != null ? tex[1] : texturas.apply(ctx.getMaterial("missingno"));
        RenderTypeGroup tipos = ctx.getRenderTypeHint() != null ? ctx.getRenderType(ctx.getRenderTypeHint()) : RenderTypeGroup.EMPTY;
        IModelBuilder<?> b = IModelBuilder.of(ctx.useAmbientOcclusion(), ctx.useBlockLight(), ctx.isGui3d(), ctx.getTransforms(),
                overrides, particula, tipos);
        byte[][] todas = Voxeles.de(familia);
        if (pieza < 0 || pieza >= todas.length) return b.build();
        byte[] v = todas[pieza];
        boolean hayVidrio = false;
        for (byte x : v) if (vidrio[x & 0xFF]) {
            hayVidrio = true;
            break;
        }
        if (!hayVidrio) {
            for (Direction d : Direction.values()) mallar(v, d, tex, particula, estado, donde, b, vidrio, false);
            return b.build();
        }
        // con vidrio: la piedra en su capa y el vidrio en la translucida
        IModelBuilder<?> bv = IModelBuilder.of(ctx.useAmbientOcclusion(), ctx.useBlockLight(), ctx.isGui3d(), ctx.getTransforms(),
                overrides, particula, ctx.getRenderType(new ResourceLocation("minecraft", "translucent")));
        for (Direction d : Direction.values()) {
            mallar(v, d, tex, particula, estado, donde, b, vidrio, false);
            mallar(v, d, tex, particula, estado, donde, bv, vidrio, true);
        }
        net.minecraftforge.client.model.CompositeModel.Baked.Builder c = net.minecraftforge.client.model.CompositeModel.Baked
                .builder(ctx, particula, overrides, ctx.getTransforms());
        c.addLayer(b.build());
        c.addLayer(bv.build());
        return c.build();
    }

    /**
     * Las caras que miran hacia d: capa a capa, los rectangulos de cada material con la cara libre. Si {@code deVidrio}, solo
     * las del vidrio (libre: con aire delante); si no, solo las de la piedra (libre: con aire o vidrio delante).
     */
    private static void mallar(byte[] v, Direction d, TextureAtlasSprite[] tex, TextureAtlasSprite porDefecto, ModelState estado,
                               ResourceLocation donde, IModelBuilder<?> b, boolean[] vidrio, boolean deVidrio) {
        int eje = d.getAxis().ordinal();          // 0 x, 1 y, 2 z
        int s = d.getAxisDirection().getStep();
        int ea = eje == 0 ? 1 : 0, eb = eje == 2 ? 1 : 2;   // los otros dos ejes, en orden
        int[] m = new int[256];
        boolean[] usado = new boolean[256];
        int[] p = new int[3];
        for (int capa = 0; capa < 16; capa++) {
            boolean alguno = false;
            for (int a = 0; a < 16; a++)
                for (int c = 0; c < 16; c++) {
                    p[eje] = capa;
                    p[ea] = a;
                    p[eb] = c;
                    int mat = Voxeles.en(v, p[0], p[1], p[2]);
                    int k = a * 16 + c;
                    m[k] = 0;
                    usado[k] = false;
                    if (mat == 0 || vidrio[mat] != deVidrio) continue;
                    int vecino = capa + s;
                    if (vecino >= 0 && vecino < 16) {
                        p[eje] = vecino;
                        int otro = Voxeles.en(v, p[0], p[1], p[2]);
                        if (otro != 0 && (deVidrio || !vidrio[otro])) continue;
                    }
                    m[k] = mat;
                    alguno = true;
                }
            if (!alguno) continue;
            float plano = s > 0 ? capa + 1 : capa;
            boolean borde = plano == 0 || plano == 16;
            for (int a = 0; a < 16; a++)
                for (int c = 0; c < 16; c++) {
                    int k = a * 16 + c;
                    int mat = m[k];
                    if (mat == 0 || usado[k]) continue;
                    int c1 = c;
                    while (c1 + 1 < 16 && m[a * 16 + c1 + 1] == mat && !usado[a * 16 + c1 + 1]) c1++;
                    int a1 = a;
                    crecer:
                    while (a1 + 1 < 16) {
                        for (int cc = c; cc <= c1; cc++) {
                            int j = (a1 + 1) * 16 + cc;
                            if (m[j] != mat || usado[j]) break crecer;
                        }
                        a1++;
                    }
                    for (int aa = a; aa <= a1; aa++)
                        for (int cc = c; cc <= c1; cc++) usado[aa * 16 + cc] = true;
                    float[] desde = new float[3], hasta = new float[3];
                    desde[eje] = hasta[eje] = plano;
                    desde[ea] = a;
                    hasta[ea] = a1 + 1;
                    desde[eb] = c;
                    hasta[eb] = c1 + 1;
                    TextureAtlasSprite t = mat < tex.length && tex[mat] != null ? tex[mat] : porDefecto;
                    BakedQuad q = cara(desde, hasta, d, t, estado, donde, borde);
                    if (borde) b.addCulledFace(d, q);
                    else b.addUnculledFace(q);
                }
        }
    }

    /** Una cara de una caja (de desde a hasta, en dieciseisavos) con las uv de siempre del juego para esa direccion. */
    private static BakedQuad cara(float[] desde, float[] hasta, Direction d, TextureAtlasSprite t, ModelState estado,
                                  ResourceLocation donde, boolean borde) {
        float[] uv = switch (d) {
            case DOWN -> new float[]{desde[0], 16 - hasta[2], hasta[0], 16 - desde[2]};
            case UP -> new float[]{desde[0], desde[2], hasta[0], hasta[2]};
            case NORTH -> new float[]{16 - hasta[0], 16 - hasta[1], 16 - desde[0], 16 - desde[1]};
            case SOUTH -> new float[]{desde[0], 16 - hasta[1], hasta[0], 16 - desde[1]};
            case WEST -> new float[]{desde[2], 16 - hasta[1], hasta[2], 16 - desde[1]};
            case EAST -> new float[]{16 - hasta[2], 16 - hasta[1], 16 - desde[2], 16 - desde[1]};
        };
        BlockElementFace f = new BlockElementFace(borde ? d : null, -1, "", new BlockFaceUV(uv, 0));
        return HORNO.bakeQuad(new Vector3f(desde[0], desde[1], desde[2]), new Vector3f(hasta[0], hasta[1], hasta[2]), f, t, d,
                estado, null, true, donde);
    }
}
