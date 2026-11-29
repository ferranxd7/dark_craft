package com.darkcraft.client.bloques;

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

import java.util.function.Function;

/**
 * El modelo de las rampas (parte 10a, {@code bloques/Rampa}): el cargador {@code darkcraft:rampa} (lo registra
 * {@link ClienteBloques}) y su geometria. Las caras se hacen con sus esquinas de verdad (una cuna, con triangulos en los
 * lados), no con cajas: arriba la cara inclinada (o dos triangulos en las esquinas de dentro y de fuera), debajo la base y en
 * cada lado lo que haga falta (un cuadrado, un triangulo o nada).
 *
 * <p>En el JSON: {@code "forma"} ({@code recta}, {@code interior} o {@code exterior}, sin girar como la escalera del juego
 * mirando al este) y las texturas {@code arriba} (la cara inclinada y lo de arriba), {@code lado} (los lados enteros),
 * {@code diagonal} (los lados en triangulo, con el fleco de la hierba siguiendo la cuesta; dibujada con lo alto a la
 * izquierda: si en una cara lo alto queda a la derecha, se da la vuelta), {@code abajo} y {@code particle}. El giro del
 * estado (x e y, como el de la escalera) se aplica aqui, y las uv salen despues, de donde queda cada punto (como con
 * {@code uvlock}): asi las rampas de al lado y el suelo casan.
 */
public final class ModeloRampa implements IUnbakedGeometry<ModeloRampa> {
    public static final IGeometryLoader<ModeloRampa> CARGADOR =
            (json, ctx) -> new ModeloRampa(GsonHelper.getAsString(json, "forma", "recta"));

    private final int modelo;   // 0 recta, 1 interior, 2 exterior

    ModeloRampa(String forma) {
        modelo = switch (forma) {
            case "interior" -> 1;
            case "exterior" -> 2;
            default -> 0;
        };
    }

    /** La altura de una esquina (0 o 1) del modelo sin girar: recta, x; interior, max(x, z); exterior, min(x, z). */
    private float h(int x, int z) {
        return switch (modelo) {
            case 0 -> x;
            case 1 -> Math.max(x, z);
            default -> Math.min(x, z);
        };
    }

    @Override
    public BakedModel bake(IGeometryBakingContext ctx, ModelBaker baker, Function<Material, TextureAtlasSprite> texturas,
                           ModelState estado, ItemOverrides overrides, ResourceLocation donde) {
        TextureAtlasSprite arriba = texturas.apply(ctx.getMaterial("arriba"));
        TextureAtlasSprite lado = texturas.apply(ctx.getMaterial("lado"));
        TextureAtlasSprite diagonal = ctx.hasMaterial("diagonal") ? texturas.apply(ctx.getMaterial("diagonal")) : lado;
        TextureAtlasSprite abajo = texturas.apply(ctx.getMaterial("abajo"));
        TextureAtlasSprite particula = ctx.hasMaterial("particle") ? texturas.apply(ctx.getMaterial("particle")) : lado;
        RenderTypeGroup tipos = ctx.getRenderTypeHint() != null ? ctx.getRenderType(ctx.getRenderTypeHint()) : RenderTypeGroup.EMPTY;
        IModelBuilder<?> b = IModelBuilder.of(ctx.useAmbientOcclusion(), ctx.useBlockLight(), ctx.isGui3d(), ctx.getTransforms(),
                overrides, particula, tipos);
        Matrix4f giro = estado.getRotation().getMatrix();
        Caras c = new Caras(b, giro, arriba, lado, diagonal, abajo);

        float h00 = h(0, 0), h10 = h(1, 0), h11 = h(1, 1), h01 = h(0, 1);
        // arriba: dos triangulos partidos por la diagonal (0,0)-(1,1); si estan en el mismo plano (la recta), un cuadrado
        if (modelo == 0) {
            c.cara(new float[][]{{0, h00, 0}, {0, h01, 1}, {1, h11, 1}, {1, h10, 0}}, 0, 1, 0);
        } else {
            c.cara(new float[][]{{0, h00, 0}, {1, h11, 1}, {1, h10, 0}}, 0, 1, 0);
            c.cara(new float[][]{{0, h00, 0}, {0, h01, 1}, {1, h11, 1}}, 0, 1, 0);
        }
        // abajo
        c.cara(new float[][]{{0, 0, 0}, {1, 0, 0}, {1, 0, 1}, {0, 0, 1}}, 0, -1, 0);
        // los cuatro lados (con lo que tenga cada uno: cuadrado, triangulo o nada)
        c.lado(new float[]{0, 0, 0}, new float[]{1, 0, 0}, h00, h10, 0, 0, -1);   // norte (z = 0)
        c.lado(new float[]{1, 0, 0}, new float[]{1, 0, 1}, h10, h11, 1, 0, 0);    // este (x = 1)
        c.lado(new float[]{1, 0, 1}, new float[]{0, 0, 1}, h11, h01, 0, 0, 1);    // sur (z = 1)
        c.lado(new float[]{0, 0, 1}, new float[]{0, 0, 0}, h01, h00, -1, 0, 0);   // oeste (x = 0)
        return b.build();
    }

    /** Lo que hace las caras: gira los puntos, elige la textura y las uv y las anade (con su cara de corte, si la tiene). */
    private static final class Caras {
        private final IModelBuilder<?> b;
        private final Matrix4f giro;
        private final TextureAtlasSprite arriba, lado, diagonal, abajo;

        Caras(IModelBuilder<?> b, Matrix4f giro, TextureAtlasSprite arriba, TextureAtlasSprite lado, TextureAtlasSprite diagonal,
              TextureAtlasSprite abajo) {
            this.b = b;
            this.giro = giro;
            this.arriba = arriba;
            this.lado = lado;
            this.diagonal = diagonal;
            this.abajo = abajo;
        }

        /** Un lado: de a a b por abajo, con las alturas de sus dos esquinas de arriba (0 o 1); n, hacia fuera. */
        void lado(float[] a, float[] bb, float ha, float hb, float nx, float ny, float nz) {
            if (ha <= 0 && hb <= 0) return;
            if (ha > 0 && hb > 0) {
                cara(new float[][]{a, bb, {bb[0], hb, bb[2]}, {a[0], ha, a[2]}}, nx, ny, nz);
            } else if (ha > 0) {
                cara(new float[][]{a, bb, {a[0], ha, a[2]}}, nx, ny, nz);
            } else {
                cara(new float[][]{a, bb, {bb[0], hb, bb[2]}}, nx, ny, nz);
            }
        }

        /** Una cara (3 o 4 puntos del modelo sin girar, de 0 a 1) que mira hacia (nx, ny, nz) sin girar. */
        void cara(float[][] puntos, float nx, float ny, float nz) {
            int n = puntos.length;
            float[][] p = new float[n][];
            for (int i = 0; i < n; i++) p[i] = girar(puntos[i][0], puntos[i][1], puntos[i][2]);
            // la normal de verdad (de la cara inclinada tambien), girada, y el orden de los puntos hacia fuera
            float[] nn = normal(p);
            float[] fuera = girarDir(nx, ny, nz);
            if (nn[0] * fuera[0] + nn[1] * fuera[1] + nn[2] * fuera[2] < 0) {
                for (int i = 0; i < n / 2; i++) {
                    float[] t = p[i];
                    p[i] = p[n - 1 - i];
                    p[n - 1 - i] = t;
                }
                nn = normal(p);
            }
            Direction dir = direccion(nn);
            // la textura y las uv (de donde queda cada punto, como con uvlock)
            TextureAtlasSprite tex;
            float[][] uv = new float[n][2];
            boolean vertical = Math.abs(nn[1]) < 0.3F;
            if (!vertical) {
                tex = nn[1] > 0 ? arriba : abajo;
                for (int i = 0; i < n; i++) {
                    uv[i][0] = p[i][0] * 16;
                    uv[i][1] = (nn[1] > 0 ? p[i][2] : 1 - p[i][2]) * 16;
                }
            } else {
                boolean enX = Math.abs(nn[0]) > Math.abs(nn[2]);
                for (int i = 0; i < n; i++) {
                    float u = enX ? (nn[0] > 0 ? 1 - p[i][2] : p[i][2]) : (nn[2] > 0 ? p[i][0] : 1 - p[i][0]);
                    uv[i][0] = u * 16;
                    uv[i][1] = (1 - p[i][1]) * 16;
                }
                tex = lado;
                if (n == 3) {
                    // un triangulo: si lo de arriba es una punta (la cuesta), la textura en diagonal, con lo alto a la izquierda
                    int alto = 0, cuantosArriba = 0;
                    for (int i = 0; i < n; i++) {
                        if (p[i][1] > p[alto][1]) alto = i;
                        if (p[i][1] > 0.999F) cuantosArriba++;
                    }
                    if (cuantosArriba == 1) {
                        tex = diagonal;
                        if (uv[alto][0] > 8) for (int i = 0; i < n; i++) uv[i][0] = 16 - uv[i][0];
                    }
                }
            }
            QuadBakingVertexConsumer.Buffered q = new QuadBakingVertexConsumer.Buffered();
            q.setSprite(tex);
            q.setDirection(dir);
            q.setTintIndex(-1);
            q.setShade(true);
            q.setHasAmbientOcclusion(true);
            for (int k = 0; k < 4; k++) {
                int i = Math.min(k, n - 1);   // el triangulo, con el ultimo punto repetido
                q.vertex(p[i][0], p[i][1], p[i][2]);
                q.color(255, 255, 255, 255);
                q.uv(tex.getU(uv[i][0]), tex.getV(uv[i][1]));
                q.uv2(0, 0);
                q.normal(nn[0], nn[1], nn[2]);
                q.endVertex();
            }
            BakedQuad quad = q.getQuad();
            Direction corte = enElBorde(p, nn);
            if (corte != null) b.addCulledFace(corte, quad);
            else b.addUnculledFace(quad);
        }

        private float[] girar(float x, float y, float z) {
            Vector4f v = new Vector4f(x - 0.5F, y - 0.5F, z - 0.5F, 1);
            giro.transform(v);
            return new float[]{limpio(v.x() + 0.5F), limpio(v.y() + 0.5F), limpio(v.z() + 0.5F)};
        }

        private float[] girarDir(float x, float y, float z) {
            Vector4f v = new Vector4f(x, y, z, 0);
            giro.transform(v);
            return new float[]{v.x(), v.y(), v.z()};
        }

        /** Quita el polvo de los giros (0,99999 → 1). */
        private static float limpio(float f) {
            float r = Math.round(f * 16) / 16F;
            return Math.abs(r - f) < 1e-4F ? r : f;
        }

        private static float[] normal(float[][] p) {
            float[] a = p[0], b = p[1], c = p[2];
            float ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
            float vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
            float x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
            float l = (float) Math.sqrt(x * x + y * y + z * z);
            return l < 1e-6F ? new float[]{0, 1, 0} : new float[]{x / l, y / l, z / l};
        }

        /** La direccion de la cara para la luz del juego: arriba o abajo si se inclina hacia alli; si no, la mas cercana. */
        private static Direction direccion(float[] n) {
            if (n[1] > 0.3F) return Direction.UP;
            if (n[1] < -0.3F) return Direction.DOWN;
            return Direction.getNearest(n[0], n[1], n[2]);
        }

        /** Si la cara esta en una cara del bloque (y mira hacia fuera recta), se corta cuando el vecino la tapa. */
        private static Direction enElBorde(float[][] p, float[] n) {
            Direction d = Direction.getNearest(n[0], n[1], n[2]);
            if (Math.abs(n[0] * d.getStepX() + n[1] * d.getStepY() + n[2] * d.getStepZ()) < 0.999F) return null;
            float plano = switch (d) {
                case DOWN, NORTH, WEST -> 0;
                default -> 1;
            };
            int eje = d.getAxis().ordinal();   // X 0, Y 1, Z 2
            for (float[] q : p) if (Math.abs(q[eje] - plano) > 1e-4F) return null;
            return d;
        }
    }
}
