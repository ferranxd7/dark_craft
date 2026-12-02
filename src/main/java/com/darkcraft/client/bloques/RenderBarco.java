package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Barco;
import com.darkcraft.bloques.BarcoEntidad;
import com.darkcraft.bloques.Barcos;
import com.darkcraft.mapa.ObrasDatos;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.model.data.ModelData;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Dibuja los barcos (parte 10w): cada ancla ({@link BarcoEntidad}) dibuja su barco entero, el de su diseno
 * ({@code darkcraft/barcos/<nombre>.bin}: los bloques, como una obra; y {@code .txt}: el pivote, como se mece, los palos, las
 * cuerdas y las velas), girado hacia donde mira la proa y meciendose despacio (balanceo de lado, cabeceo y un poco de
 * vaiven arriba y abajo, cada barco con su fase). Los bloques se pasan a caras una vez (las de sus modelos, sin las que tapa
 * otro bloque del barco) y la luz de cada cara se mira cada segundo en el mundo (la de la celda de delante de la cara: el
 * casco invisible del barco esta quieto donde estan los bloques). Los palos son cajas largas con su textura, las cuerdas
 * dos planos finos cruzados y las velas una rejilla de bloque en bloque que se hincha (y respira un poco con el viento).
 */
public class RenderBarco implements BlockEntityRenderer<BarcoEntidad> {
    public RenderBarco(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public boolean shouldRenderOffScreen(BarcoEntidad be) {
        return true;
    }

    @Override
    public int getViewDistance() {
        return 256;
    }

    private static final Malla[] MALLAS = new Malla[Barcos.DISENOS.length];
    private static final boolean[] ROTAS = new boolean[Barcos.DISENOS.length];

    /** Tras recargar los modelos (o las texturas), las mallas se vuelven a hacer. */
    public static synchronized void olvidar() {
        java.util.Arrays.fill(MALLAS, null);
        java.util.Arrays.fill(ROTAS, false);
    }

    private static synchronized Malla malla(int d) {
        if (d < 0 || d >= MALLAS.length || ROTAS[d]) return null;
        if (MALLAS[d] == null) {
            try {
                MALLAS[d] = new Malla(Barcos.DISENOS[d]);
                DarkCraftMod.LOGGER.info("[barcos] {}: {} caras, {} palos, {} cuerdas, {} velas", Barcos.DISENOS[d],
                        MALLAS[d].caras, MALLAS[d].palos.size(), MALLAS[d].cuerdas.size(), MALLAS[d].velas.size());
            } catch (Exception e) {
                ROTAS[d] = true;
                DarkCraftMod.LOGGER.error("[barcos] no se puede hacer el barco {}", Barcos.DISENOS[d], e);
                return null;
            }
        }
        return MALLAS[d];
    }

    /** El giro de la proa (los disenos miran al norte): este -90, sur 180, oeste 90 (como en {@code barcos.py}). */
    private static float giro(Direction f) {
        return switch (f) {
            case EAST -> -90F;
            case SOUTH -> 180F;
            case WEST -> 90F;
            default -> 0F;
        };
    }

    /** Una celda del diseno (dx, dz) en el mundo, con la proa hacia f. */
    private static int rotX(Direction f, int dx, int dz) {
        return switch (f) {
            case EAST -> -dz;
            case SOUTH -> -dx;
            case WEST -> dz;
            default -> dx;
        };
    }

    private static int rotZ(Direction f, int dx, int dz) {
        return switch (f) {
            case EAST -> dx;
            case SOUTH -> -dz;
            case WEST -> -dx;
            default -> dz;
        };
    }

    @Override
    public void render(BarcoEntidad be, float parcial, PoseStack ps, MultiBufferSource buf, int luz, int overlay) {
        BlockState st = be.getBlockState();
        if (!(st.getBlock() instanceof Barco)) return;
        Malla m = malla(st.getValue(Barco.DISENO));
        Level nivel = be.getLevel();
        if (m == null || nivel == null) return;
        Direction proa = st.getValue(Barco.FACING);
        BlockPos o = be.getBlockPos();
        // la luz de cada cara (cada segundo)
        long ahora = nivel.getGameTime();
        if (be.luces == null || be.luces.length != m.caras || ahora - be.lucesTick >= 20 || ahora < be.lucesTick) {
            if (be.luces == null || be.luces.length != m.caras) be.luces = new int[m.caras];
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            int i = 0;
            for (int capa = 0; capa < 3; capa++) {
                int[] c = m.luzEn[capa];
                for (int q = 0; q < c.length / 3; q++) {
                    int dx = c[3 * q], dy = c[3 * q + 1], dz = c[3 * q + 2];
                    p.set(o.getX() + rotX(proa, dx, dz), o.getY() + dy, o.getZ() + rotZ(proa, dx, dz));
                    int a = LevelRenderer.getLightColor(nivel, p);
                    p.move(0, 1, 0);
                    int b = LevelRenderer.getLightColor(nivel, p);
                    be.luces[i++] = Math.max(a & 0xFFFF, b & 0xFFFF) | Math.max(a >>> 16, b >>> 16) << 16;
                }
            }
            be.lucesTick = ahora;
        }
        // como se mece: cada barco con su fase (de su sitio)
        double t = (ahora + parcial) / 20.0;
        long h = o.asLong() * 0x9E3779B97F4A7C15L;
        float fase = (float) ((h >>> 40) & 1023) / 1024F * Mth.TWO_PI;
        double w = Mth.TWO_PI / m.periodo;
        float balanceo = m.balanceo * (float) Math.sin(t * w + fase);
        float cabeceo = m.cabeceo * (float) Math.sin(t * w * 0.73 + fase * 1.7);
        float vaiven = m.vaiven * (float) Math.sin(t * w * 1.21 + fase * 0.6);
        ps.pushPose();
        ps.translate(0.5, 0, 0.5);
        ps.mulPose(Axis.YP.rotationDegrees(giro(proa)));
        ps.translate(-0.5, 0, -0.5);
        ps.translate(m.px, m.py + vaiven, m.pz);
        ps.mulPose(Axis.ZP.rotationDegrees(balanceo));
        ps.mulPose(Axis.XP.rotationDegrees(cabeceo));
        ps.translate(-m.px, -m.py, -m.pz);
        Matrix4f mat = ps.last().pose();
        Matrix3f nor = ps.last().normal();
        m.dibujarBloques(mat, nor, buf, be.luces, overlay);
        m.dibujarAparejo(mat, nor, buf, luz, overlay, (float) t + fase);
        ps.popPose();
    }

    // ------------------------------------------------------------------------------------------------------------ la malla

    private static final RenderType[] HOJAS = new RenderType[3];

    private static RenderType hoja(int capa) {
        if (HOJAS[0] == null) {
            HOJAS[0] = Sheets.solidBlockSheet();
            HOJAS[1] = Sheets.cutoutBlockSheet();
            HOJAS[2] = Sheets.translucentCullBlockSheet();
        }
        return HOJAS[capa];
    }

    /** Un palo (caja larga) o una cuerda (dos planos cruzados): de a a b, su medio grosor y su dibujo. */
    record Palo(Vector3f a, Vector3f b, float r, float u0, float v0, float u1, float v1, boolean cuerda) {}

    /** Una vela: sus cuatro esquinas (arriba izquierda, arriba derecha, abajo izquierda, abajo derecha), lo que se hincha y
     * hacia donde, y su dibujo. */
    record Vela(Vector3f c00, Vector3f c10, Vector3f c01, Vector3f c11, float comba, Vector3f n, int ni, int nj,
                float u0, float v0, float u1, float v1) {}

    static final class Malla {
        final float[][] pos = new float[3][];
        final float[][] uv = new float[3][];
        final float[][] nor = new float[3][];
        final int[][] tinte = new int[3][];
        final int[][] luzEn = new int[3][];
        int caras;
        final List<Palo> palos = new ArrayList<>();
        final List<Palo> cuerdas = new ArrayList<>();
        final List<Vela> velas = new ArrayList<>();
        float px = 0.5F, py = 0F, pz = 0.5F, balanceo = 1.5F, cabeceo = 0.5F, vaiven = 0.06F, periodo = 7F;

        Malla(String nombre) throws Exception {
            ObrasDatos.Obra o = ObrasDatos.leerRuta("/darkcraft/barcos/" + nombre + ".bin");
            if (o == null) throw new IllegalStateException("no esta el diseno " + nombre);
            // los estados de la paleta
            BlockState[] est = new BlockState[o.paleta.length];
            boolean[] tapa = new boolean[o.paleta.length];
            for (int i = 2; i < o.paleta.length; i++) {
                est[i] = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), o.paleta[i], false).blockState();
                tapa[i] = est[i].canOcclude()
                        && Block.isShapeFullBlock(est[i].getOcclusionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO));
            }
            // las celdas
            int sx = o.sx, sy = o.sy, sz = o.sz;
            short[] celda = new short[sx * sy * sz];
            int[] tr = new int[2 * 4096];
            for (int i = 0; i < sx; i++)
                for (int k = 0; k < sz; k++) {
                    int n = o.tramos(o.x0 + i, o.z0 + k, tr);
                    int y = 0;
                    for (int q = 0; q < n; q++) {
                        int largo = tr[2 * q], idx = tr[2 * q + 1];
                        for (int yy = y; yy < y + largo && yy < sy; yy++) celda[(i * sy + yy) * sz + k] = (short) idx;
                        y += largo;
                    }
                }
            // las caras de cada bloque
            List<float[]>[] lp = listas(), lu = listas(), ln = listas();
            List<int[]>[] lt = listas(), ll = listas();
            Minecraft mc = Minecraft.getInstance();
            RandomSource azar = RandomSource.create();
            for (int i = 0; i < sx; i++)
                for (int j = 0; j < sy; j++)
                    for (int k = 0; k < sz; k++) {
                        int idx = celda[(i * sy + j) * sz + k];
                        if (idx < 2) continue;
                        BlockState s = est[idx];
                        BakedModel modelo = mc.getBlockRenderer().getBlockModel(s);
                        int dx = o.x0 + i, dy = o.y0 + j, dz = o.z0 + k;
                        long semilla = Mth.getSeed(dx, dy, dz);
                        azar.setSeed(semilla);
                        for (RenderType rt : modelo.getRenderTypes(s, azar, ModelData.EMPTY)) {
                            int capa = rt == RenderType.solid() ? 0 : rt == RenderType.translucent() ? 2 : 1;
                            for (int lado = -1; lado < 6; lado++) {
                                Direction d = lado < 0 ? null : Direction.from3DDataValue(lado);
                                if (d != null) {
                                    int ni = i + d.getStepX(), nj = j + d.getStepY(), nk = k + d.getStepZ();
                                    if (ni >= 0 && nj >= 0 && nk >= 0 && ni < sx && nj < sy && nk < sz
                                            && tapa[celda[(ni * sy + nj) * sz + nk]]) continue;
                                }
                                azar.setSeed(semilla);
                                for (BakedQuad q : modelo.getQuads(s, d, azar, ModelData.EMPTY, rt)) {
                                    int[] v = q.getVertices();
                                    int paso = v.length / 4;
                                    float[] p = new float[12], u = new float[8];
                                    for (int a = 0; a < 4; a++) {
                                        p[3 * a] = Float.intBitsToFloat(v[a * paso]) + dx;
                                        p[3 * a + 1] = Float.intBitsToFloat(v[a * paso + 1]) + dy;
                                        p[3 * a + 2] = Float.intBitsToFloat(v[a * paso + 2]) + dz;
                                        u[2 * a] = Float.intBitsToFloat(v[a * paso + 4]);
                                        u[2 * a + 1] = Float.intBitsToFloat(v[a * paso + 5]);
                                    }
                                    Direction cara = q.getDirection();
                                    int color = 0xFFFFFF;
                                    if (q.isTinted()) color = mc.getBlockColors().getColor(s, null, null, q.getTintIndex()) & 0xFFFFFF;
                                    lp[capa].add(p);
                                    lu[capa].add(u);
                                    ln[capa].add(new float[]{cara.getStepX(), cara.getStepY(), cara.getStepZ()});
                                    lt[capa].add(new int[]{color});
                                    ll[capa].add(new int[]{dx + cara.getStepX(), dy + cara.getStepY(), dz + cara.getStepZ()});
                                }
                            }
                        }
                    }
            for (int c = 0; c < 3; c++) {
                pos[c] = juntar(lp[c], 12);
                uv[c] = juntar(lu[c], 8);
                nor[c] = juntar(ln[c], 3);
                tinte[c] = juntarI(lt[c], 1);
                luzEn[c] = juntarI(ll[c], 3);
                caras += lp[c].size();
            }
            leerAparejo(nombre);
        }

        @SuppressWarnings("unchecked")
        private static <T> List<T>[] listas() {
            return new List[]{new ArrayList<T>(), new ArrayList<T>(), new ArrayList<T>()};
        }

        private static float[] juntar(List<float[]> l, int n) {
            float[] r = new float[l.size() * n];
            for (int i = 0; i < l.size(); i++) System.arraycopy(l.get(i), 0, r, i * n, n);
            return r;
        }

        private static int[] juntarI(List<int[]> l, int n) {
            int[] r = new int[l.size() * n];
            for (int i = 0; i < l.size(); i++) System.arraycopy(l.get(i), 0, r, i * n, n);
            return r;
        }

        private static TextureAtlasSprite dibujo(String nombre) {
            return Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS).apply(new ResourceLocation(nombre));
        }

        /** Lo del {@code .txt}: el pivote, como se mece, los palos, las cuerdas y las velas. */
        private void leerAparejo(String nombre) throws Exception {
            String ruta = "/darkcraft/barcos/" + nombre + ".txt";
            try (InputStream in = RenderBarco.class.getResourceAsStream(ruta)) {
                if (in == null) return;
                BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
                String linea;
                while ((linea = r.readLine()) != null) {
                    linea = linea.trim();
                    if (linea.isEmpty() || linea.startsWith("#")) continue;
                    String[] t = linea.split("\\s+");
                    switch (t[0]) {
                        case "pivote" -> {
                            px = f(t[1]);
                            py = f(t[2]);
                            pz = f(t[3]);
                        }
                        case "mece" -> {
                            balanceo = f(t[1]);
                            cabeceo = f(t[2]);
                            vaiven = f(t[3]);
                            periodo = f(t[4]);
                        }
                        case "palo", "cuerda" -> {
                            boolean cuerda = t[0].equals("cuerda");
                            TextureAtlasSprite s = dibujo(t[8]);
                            float u0 = s.getU0(), v0 = s.getV0(), u1 = s.getU1(), v1 = s.getV1();
                            if (cuerda) {
                                // (de la cuerda, una franja estrecha: se estira a lo largo)
                                u1 = u0 + (u1 - u0) * 0.25F;
                            }
                            Palo p = new Palo(v(t, 1), v(t, 4), f(t[7]), u0, v0, u1, v1, cuerda);
                            (cuerda ? cuerdas : palos).add(p);
                        }
                        case "vela" -> {
                            TextureAtlasSprite s = dibujo(t[17]);
                            Vector3f c00 = v(t, 1), c10 = v(t, 4), c01 = v(t, 7), c11 = v(t, 10);
                            int ni = Math.max(1, Math.round(c00.distance(c10)));
                            int nj = Math.max(1, Math.round(c00.distance(c01)));
                            velas.add(new Vela(c00, c10, c01, c11, f(t[13]), v(t, 14).normalize(), ni, nj,
                                    s.getU0(), s.getV0(), s.getU1(), s.getV1()));
                        }
                        default -> {}
                    }
                }
            }
        }

        private static float f(String s) {
            return Float.parseFloat(s);
        }

        private static Vector3f v(String[] t, int i) {
            return new Vector3f(f(t[i]), f(t[i + 1]), f(t[i + 2]));
        }

        // ---------------------------------------------------------------------------------------------------- dibujar

        void dibujarBloques(Matrix4f mat, Matrix3f nm, MultiBufferSource buf, int[] luces, int overlay) {
            int base = 0;
            for (int c = 0; c < 3; c++) {
                float[] p = pos[c], u = uv[c], n = nor[c];
                int[] ti = tinte[c];
                int nq = p.length / 12;
                if (nq == 0) continue;
                VertexConsumer vc = buf.getBuffer(hoja(c));
                for (int q = 0; q < nq; q++) {
                    int col = ti[q];
                    float r = ((col >> 16) & 255) / 255F, g = ((col >> 8) & 255) / 255F, b = (col & 255) / 255F;
                    int l = luces[base + q];
                    float nx = n[3 * q], ny = n[3 * q + 1], nz = n[3 * q + 2];
                    for (int a = 0; a < 4; a++) {
                        int pi = q * 12 + a * 3, ui = q * 8 + a * 2;
                        vc.vertex(mat, p[pi], p[pi + 1], p[pi + 2]).color(r, g, b, 1F).uv(u[ui], u[ui + 1])
                                .overlayCoords(overlay).uv2(l).normal(nm, nx, ny, nz).endVertex();
                    }
                }
                base += nq;
            }
        }

        void dibujarAparejo(Matrix4f mat, Matrix3f nm, MultiBufferSource buf, int luz, int overlay, float t) {
            VertexConsumer solido = buf.getBuffer(hoja(0));
            for (Palo p : palos) caja(solido, mat, nm, p, luz, overlay);
            VertexConsumer recorte = buf.getBuffer(hoja(1));
            for (Palo p : cuerdas) cuerda(recorte, mat, nm, p, luz, overlay);
            for (Vela v : velas) vela(recorte, mat, nm, v, luz, overlay, t);
        }

        private static final Vector3f ARRIBA = new Vector3f(0, 1, 0), LADO = new Vector3f(1, 0, 0);

        /** Dos vectores de lado a lado de la direccion d (unitarios). */
        private static Vector3f[] base(Vector3f d) {
            Vector3f ref = Math.abs(d.y) < 0.9F ? ARRIBA : LADO;
            Vector3f e1 = new Vector3f(d).cross(ref).normalize();
            Vector3f e2 = new Vector3f(d).cross(e1).normalize();
            return new Vector3f[]{e1, e2};
        }

        private static void quad(VertexConsumer vc, Matrix4f mat, Matrix3f nm, Vector3f a, Vector3f b, Vector3f c, Vector3f d,
                                 Vector3f n, float u0, float v0, float u1, float v1, int luz, int overlay) {
            vc.vertex(mat, a.x, a.y, a.z).color(1F, 1F, 1F, 1F).uv(u0, v0).overlayCoords(overlay).uv2(luz).normal(nm, n.x, n.y, n.z).endVertex();
            vc.vertex(mat, b.x, b.y, b.z).color(1F, 1F, 1F, 1F).uv(u0, v1).overlayCoords(overlay).uv2(luz).normal(nm, n.x, n.y, n.z).endVertex();
            vc.vertex(mat, c.x, c.y, c.z).color(1F, 1F, 1F, 1F).uv(u1, v1).overlayCoords(overlay).uv2(luz).normal(nm, n.x, n.y, n.z).endVertex();
            vc.vertex(mat, d.x, d.y, d.z).color(1F, 1F, 1F, 1F).uv(u1, v0).overlayCoords(overlay).uv2(luz).normal(nm, n.x, n.y, n.z).endVertex();
        }

        /** Un palo: una caja de cuatro caras a lo largo, el dibujo repetido de bloque en bloque. */
        private static void caja(VertexConsumer vc, Matrix4f mat, Matrix3f nm, Palo p, int luz, int overlay) {
            Vector3f d = new Vector3f(p.b()).sub(p.a());
            float largo = d.length();
            d.normalize();
            Vector3f[] e = base(d);
            int trozos = Math.max(1, Math.round(largo));
            for (int s = 0; s < 4; s++) {
                // las cuatro caras: hacia e1, e2, -e1, -e2
                Vector3f n = new Vector3f(e[s % 2]).mul(s < 2 ? 1 : -1);
                // (lado = n x d: asi las cuatro esquinas van al reves de las agujas del reloj vistas desde fuera)
                Vector3f lado = new Vector3f(n).cross(d);
                for (int k = 0; k < trozos; k++) {
                    float t0 = largo * k / trozos, t1 = largo * (k + 1) / trozos;
                    Vector3f c0 = new Vector3f(p.a()).fma(t0, d).fma(p.r(), n);
                    Vector3f c1 = new Vector3f(p.a()).fma(t1, d).fma(p.r(), n);
                    Vector3f a = new Vector3f(c0).fma(-p.r(), lado), b = new Vector3f(c1).fma(-p.r(), lado);
                    Vector3f c = new Vector3f(c1).fma(p.r(), lado), dd = new Vector3f(c0).fma(p.r(), lado);
                    quad(vc, mat, nm, a, b, c, dd, n, p.u0(), p.v0(), p.u1(), p.v1(), luz, overlay);
                }
            }
        }

        /** Una cuerda: dos planos finos cruzados, por las dos caras. */
        private static void cuerda(VertexConsumer vc, Matrix4f mat, Matrix3f nm, Palo p, int luz, int overlay) {
            Vector3f d = new Vector3f(p.b()).sub(p.a()).normalize();
            Vector3f[] e = base(d);
            for (int s = 0; s < 2; s++) {
                Vector3f lado = e[s], n = e[1 - s];
                Vector3f a = new Vector3f(p.a()).fma(-p.r(), lado), b = new Vector3f(p.b()).fma(-p.r(), lado);
                Vector3f c = new Vector3f(p.b()).fma(p.r(), lado), dd = new Vector3f(p.a()).fma(p.r(), lado);
                quad(vc, mat, nm, a, b, c, dd, n, p.u0(), p.v0(), p.u1(), p.v1(), luz, overlay);
                quad(vc, mat, nm, dd, c, b, a, new Vector3f(n).negate(), p.u1(), p.v0(), p.u0(), p.v1(), luz, overlay);
            }
        }

        /** Una vela: la rejilla (un bloque cada celda, con todo el dibujo) que se hincha por el medio y abajo, y respira un
         * poco; por las dos caras. */
        private static void vela(VertexConsumer vc, Matrix4f mat, Matrix3f nm, Vela v, int luz, int overlay, float t) {
            int ni = v.ni(), nj = v.nj();
            float comba = v.comba() * (1F + 0.07F * Mth.sin(t * 0.9F) + 0.03F * Mth.sin(t * 2.3F));
            Vector3f[] g = new Vector3f[(ni + 1) * (nj + 1)];
            for (int j = 0; j <= nj; j++)
                for (int i = 0; i <= ni; i++) {
                    float s = (float) i / ni, r = (float) j / nj;
                    Vector3f arriba = new Vector3f(v.c00()).lerp(v.c10(), s), abajo = new Vector3f(v.c01()).lerp(v.c11(), s);
                    Vector3f q = arriba.lerp(abajo, r);
                    float hincha = comba * Mth.sin(Mth.PI * s) * (1F - (1F - r) * (1F - r)) ;
                    g[j * (ni + 1) + i] = q.fma(hincha, v.n());
                }
            for (int j = 0; j < nj; j++)
                for (int i = 0; i < ni; i++) {
                    Vector3f a = g[j * (ni + 1) + i], b = g[(j + 1) * (ni + 1) + i];
                    Vector3f c = g[(j + 1) * (ni + 1) + i + 1], d = g[j * (ni + 1) + i + 1];
                    Vector3f n = new Vector3f(b).sub(a).cross(new Vector3f(d).sub(a)).normalize();
                    quad(vc, mat, nm, a, b, c, d, n, v.u0(), v.v0(), v.u1(), v.v1(), luz, overlay);
                    quad(vc, mat, nm, d, c, b, a, new Vector3f(n).negate(), v.u1(), v.v0(), v.u0(), v.v1(), luz, overlay);
                }
        }
    }
}
