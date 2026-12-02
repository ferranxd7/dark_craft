package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Barco;
import com.darkcraft.bloques.BarcoEntidad;
import com.darkcraft.bloques.Barcos;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.BufferedInputStream;
import java.io.BufferedReader;
import java.io.DataInputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * Dibuja los barcos (partes 10w y 11a): cada ancla ({@link BarcoEntidad}) dibuja su barco entero, el de su diseno, hecho por
 * {@code tools/blender/barcos3d.py}: los voxeles de 1/8 de bloque ya pasados a caras ({@code darkcraft/barcos/<nombre>.barco},
 * en tres detalles: de cerca, a media distancia y de lejos) y lo de aparte ({@code .txt}: el pivote, como se mece, los palos
 * sueltos, las cuerdas y las velas). Cada material, su textura suelta que se repite ({@link TexturaBarco}): las caras van de
 * varios bloques de largo con las uv del mundo. El barco, girado hacia donde mira la proa y meciendose (balanceo de lado,
 * cabeceo y un poco de vaiven arriba y abajo, cada uno con su fase), quieto en tierra o navegando por su ruta
 * ({@link Barcos#RUTAS}, tumbado un poco con el viento). La luz de cada vertice sale de la celda de delante de su cara (y la
 * de detras de esa: dentro del casco invisible no hay luz), mirada cada segundo; la de los que navegan, una para todo.
 */
public class RenderBarco implements BlockEntityRenderer<BarcoEntidad> {
    public RenderBarco(BlockEntityRendererProvider.Context ctx) {}

    /** Hasta donde se dibuja el detalle de cerca y el de media distancia. */
    private static final double CERCA = 56, MEDIA = 140;

    @Override
    public boolean shouldRenderOffScreen(BarcoEntidad be) {
        return true;
    }

    @Override
    public int getViewDistance() {
        return 512;
    }

    @Override
    public boolean shouldRender(BarcoEntidad be, Vec3 cam) {
        double[] c = centro(be, 0F);
        double dx = c[0] - cam.x, dz = c[2] - cam.z;
        double max = ruta(be.getBlockState()) != null ? 480 : 300;
        return dx * dx + dz * dz < max * max;
    }

    private static final Malla[] MALLAS = new Malla[Barcos.DISENOS.length];
    private static final boolean[] ROTAS = new boolean[Barcos.DISENOS.length];

    /** Tras recargar los modelos (o las texturas), las mallas se vuelven a hacer. */
    public static synchronized void olvidar() {
        java.util.Arrays.fill(MALLAS, null);
        java.util.Arrays.fill(ROTAS, false);
        TexturaBarco.olvidar();
    }

    private static synchronized Malla malla(int d) {
        if (d < 0 || d >= MALLAS.length || ROTAS[d]) return null;
        if (MALLAS[d] == null) {
            try {
                MALLAS[d] = new Malla(Barcos.DISENOS[d]);
                DarkCraftMod.LOGGER.info("[barcos] {}: caras {} / {} / {}, {} palos, {} cuerdas, {} velas", Barcos.DISENOS[d],
                        MALLAS[d].det[0].caras, MALLAS[d].det[1].caras, MALLAS[d].det[2].caras, MALLAS[d].palos,
                        MALLAS[d].cuerdas, MALLAS[d].velas.size());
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

    private static Barcos.Ruta ruta(BlockState st) {
        if (!st.hasProperty(Barco.RUTA)) return null;
        int r = st.getValue(Barco.RUTA);
        return r > 0 && r < Barcos.RUTAS.length ? Barcos.RUTAS[r] : null;
    }

    /** Los segundos del reloj de los barcos (el del mundo: asi todos los ven en el mismo sitio). */
    private static double segundos(Level nivel, float parcial) {
        if (Barcos.pruebaSegundos >= 0) return Barcos.pruebaSegundos;
        return nivel == null ? 0 : (nivel.getGameTime() + parcial) / 20.0;
    }

    /** El centro del barco en el mundo (para la distancia). */
    private static double[] centro(BarcoEntidad be, float parcial) {
        BlockPos o = be.getBlockPos();
        Barcos.Ruta r = ruta(be.getBlockState());
        if (r != null) {
            double[] e = r.en(segundos(be.getLevel(), parcial));
            return new double[]{e[0], Barcos.AGUA, e[1]};
        }
        return new double[]{o.getX() + 0.5, o.getY(), o.getZ() + 0.5};
    }

    // ---------------------------------------------------------------------------------------------------- la sombra de Iris
    private static Object irisApi;
    private static Method irisSombra;
    private static boolean irisMirado;

    /** Si se esta dibujando la sombra de los shaders (entonces, un detalle menos). */
    private static boolean enSombra() {
        if (!irisMirado) {
            irisMirado = true;
            try {
                Class<?> c = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                irisApi = c.getMethod("getInstance").invoke(null);
                irisSombra = c.getMethod("isRenderingShadowPass");
            } catch (Throwable t) {
                irisSombra = null;
            }
        }
        if (irisSombra == null) return false;
        try {
            return (Boolean) irisSombra.invoke(irisApi);
        } catch (Throwable t) {
            return false;
        }
    }

    // -------------------------------------------------------------------------------------------------------------- dibujar
    /**
     * Un barco que navega (parte 11a): lo dibuja su {@link com.darkcraft.bloques.BarcoNavegante} (solo del cliente), que se
     * queda en el centro de su ruta; aqui, donde va el barco con el reloj del mundo, como se mece y se tumba, y su luz.
     */
    public static void dibujarNavegante(com.darkcraft.bloques.BarcoNavegante bn, float parcial, PoseStack ps,
                                        MultiBufferSource buf) {
        Malla m = malla(bn.diseno);
        Level nivel = bn.level();
        Barcos.Ruta ru = bn.ruta > 0 && bn.ruta < Barcos.RUTAS.length ? Barcos.RUTAS[bn.ruta] : null;
        if (m == null || nivel == null || ru == null) return;
        int overlay = net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY;
        long ahora = nivel.getGameTime();
        double t = segundos(nivel, parcial);
        long h = bn.ancla.asLong() * 0x9E3779B97F4A7C15L;
        float fase = (float) ((h >>> 40) & 1023) / 1024F * Mth.TWO_PI;
        double[] e = ru.en(t);
        Vec3 cam = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        double d2 = (e[0] - cam.x) * (e[0] - cam.x) + (Barcos.AGUA - cam.y) * (Barcos.AGUA - cam.y) + (e[1] - cam.z) * (e[1] - cam.z);
        if (d2 > 480 * 480) return;
        int lod = d2 < CERCA * CERCA ? 0 : (d2 < MEDIA * MEDIA ? 1 : 2);
        if (lod < 2 && enSombra()) lod++;
        Det det = m.det[lod];
        if (ahora - bn.luzTick >= 20 || ahora < bn.luzTick) {
            BlockPos p = BlockPos.containing(e[0], Barcos.AGUA + 3, e[1]);
            int a = LevelRenderer.getLightColor(nivel, p), b = LevelRenderer.getLightColor(nivel, p.above(3));
            bn.luz = Math.max(a & 0xFFFF, b & 0xFFFF) | Math.max(a >>> 16, b >>> 16) << 16;
            bn.luzTick = ahora;
        }
        int luzToda = bn.luz;
        double w = Mth.TWO_PI / m.periodo;
        float balanceo = m.balanceo * (float) Math.sin(t * w + fase);
        float cabeceo = m.cabeceo * (float) Math.sin(t * w * 0.73 + fase * 1.7);
        float vaiven = m.vaiven * (float) Math.sin(t * w * 1.21 + fase * 0.6);
        ps.pushPose();
        double ex = Mth.lerp(parcial, bn.xo, bn.getX()), ey = Mth.lerp(parcial, bn.yo, bn.getY()), ez = Mth.lerp(parcial, bn.zo, bn.getZ());
        ps.translate(e[0] - ex, Barcos.AGUA - ey + vaiven, e[1] - ez);
        ps.mulPose(Axis.YP.rotation((float) Math.atan2(-e[2], -e[3])));
        ps.mulPose(Axis.ZP.rotationDegrees(ru.escora() * ru.sentido() + balanceo));
        ps.mulPose(Axis.XP.rotationDegrees(cabeceo));
        ps.translate(-m.px, -m.py, -m.pz);
        Matrix4f mat = ps.last().pose();
        Matrix3f nor = ps.last().normal();
        m.dibujarVoxeles(det, mat, nor, buf, null, luzToda, overlay);
        m.dibujarTubos(m.tubosPalos, mat, nor, buf, luzToda, overlay);
        m.dibujarTubos(m.tubosCuerdas[0], mat, nor, buf, luzToda, overlay);
        if (lod <= 1) m.dibujarTubos(m.tubosCuerdas[1], mat, nor, buf, luzToda, overlay);
        if (lod == 0) m.dibujarTubos(m.tubosCuerdas[2], mat, nor, buf, luzToda, overlay);
        m.dibujarVelas(mat, nor, buf, luzToda, overlay, (float) t + fase, 1.25F, lod);
        ps.popPose();
    }

    @Override
    public void render(BarcoEntidad be, float parcial, PoseStack ps, MultiBufferSource buf, int luzAncla, int overlay) {
        BlockState st = be.getBlockState();
        if (!(st.getBlock() instanceof Barco)) return;
        // (los que navegan los dibuja su BarcoNavegante)
        if (ruta(st) != null) return;
        Malla m = malla(st.getValue(Barco.DISENO));
        Level nivel = be.getLevel();
        if (m == null || nivel == null) return;
        Direction proa = st.getValue(Barco.FACING);
        boolean quieto = st.getValue(Barco.QUIETO);
        Barcos.Ruta ru = ruta(st);
        BlockPos o = be.getBlockPos();
        long ahora = nivel.getGameTime();
        double t = segundos(nivel, parcial);
        long h = o.asLong() * 0x9E3779B97F4A7C15L;
        float fase = (float) ((h >>> 40) & 1023) / 1024F * Mth.TWO_PI;
        // el detalle: segun lo lejos que este (y uno menos en la sombra de los shaders)
        double[] c = centro(be, parcial);
        Vec3 cam = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        double d2 = (c[0] - cam.x) * (c[0] - cam.x) + (c[1] - cam.y) * (c[1] - cam.y) + (c[2] - cam.z) * (c[2] - cam.z);
        int lod = d2 < CERCA * CERCA ? 0 : (d2 < MEDIA * MEDIA ? 1 : 2);
        if (lod < 2 && enSombra()) lod++;
        Det det = m.det[lod];
        // la luz
        int[] luces = null;
        int luzToda;
        if (ru != null) {
            if (ahora - be.luzRutaTick >= 20 || ahora < be.luzRutaTick) {
                BlockPos p = BlockPos.containing(c[0], Barcos.AGUA + 3, c[2]);
                int a = LevelRenderer.getLightColor(nivel, p), b = LevelRenderer.getLightColor(nivel, p.above(3));
                be.luzRuta = Math.max(a & 0xFFFF, b & 0xFFFF) | Math.max(a >>> 16, b >>> 16) << 16;
                be.luzRutaTick = ahora;
            }
            luzToda = be.luzRuta;
        } else {
            int[] l = be.luces[lod];
            long cuando = be.lucesTick[lod];
            // cada segundo (cada barco en su tick, para no mirar todos a la vez)
            if (l == null || l.length != det.celdas.length / 3 || ahora - cuando >= 20 || ahora < cuando) {
                if (l == null || l.length != det.celdas.length / 3) l = new int[det.celdas.length / 3];
                BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
                int[] ce = det.celdas;
                for (int i = 0; i < l.length; i++) {
                    int dx = ce[3 * i], dy = ce[3 * i + 1], dz = ce[3 * i + 2];
                    p.set(o.getX() + rotX(proa, dx, dz), o.getY() + dy, o.getZ() + rotZ(proa, dx, dz));
                    l[i] = LevelRenderer.getLightColor(nivel, p);
                }
                be.luces[lod] = l;
                be.lucesTick[lod] = ahora - (h >>> 59 & 15);
            }
            luces = l;
            luzToda = luzAncla;
        }
        // como se mece (o como navega)
        double w = Mth.TWO_PI / m.periodo;
        float balanceo = quieto ? 0F : m.balanceo * (float) Math.sin(t * w + fase);
        float cabeceo = quieto ? 0F : m.cabeceo * (float) Math.sin(t * w * 0.73 + fase * 1.7);
        float vaiven = quieto ? 0F : m.vaiven * (float) Math.sin(t * w * 1.21 + fase * 0.6);
        ps.pushPose();
        if (ru != null) {
            double[] e = ru.en(t);
            ps.translate(e[0] - o.getX(), Barcos.AGUA - o.getY() + vaiven, e[1] - o.getZ());
            ps.mulPose(Axis.YP.rotation((float) Math.atan2(-e[2], -e[3])));
            ps.mulPose(Axis.ZP.rotationDegrees(ru.escora() * ru.sentido() + balanceo));
            ps.mulPose(Axis.XP.rotationDegrees(cabeceo));
            ps.translate(-m.px, -m.py, -m.pz);
        } else {
            ps.translate(0.5, 0, 0.5);
            ps.mulPose(Axis.YP.rotationDegrees(giro(proa)));
            ps.translate(-0.5, 0, -0.5);
            ps.translate(m.px, m.py + vaiven, m.pz);
            ps.mulPose(Axis.ZP.rotationDegrees(balanceo));
            ps.mulPose(Axis.XP.rotationDegrees(cabeceo));
            ps.translate(-m.px, -m.py, -m.pz);
        }
        Matrix4f mat = ps.last().pose();
        Matrix3f nor = ps.last().normal();
        m.dibujarVoxeles(det, mat, nor, buf, luces, luzToda, overlay);
        m.dibujarTubos(m.tubosPalos, mat, nor, buf, luzToda, overlay);
        m.dibujarTubos(m.tubosCuerdas[0], mat, nor, buf, luzToda, overlay);
        if (lod <= 1) m.dibujarTubos(m.tubosCuerdas[1], mat, nor, buf, luzToda, overlay);
        if (lod == 0) m.dibujarTubos(m.tubosCuerdas[2], mat, nor, buf, luzToda, overlay);
        m.dibujarVelas(mat, nor, buf, luzToda, overlay, (float) t + fase, ru != null ? 1.25F : 1F, lod);
        ps.popPose();
    }

    // ------------------------------------------------------------------------------------------------------------ la malla

    static final int[][] LADOS = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};
    static final int[][] EJES = {{2, 1}, {2, 1}, {2, 0}, {2, 0}, {0, 1}, {0, 1}};

    /** Un material del barco: su textura, la capa (0 solido, 1 recorte, 2 translucido), si reluce y la veta. */
    static final class Mat {
        final String nombre, tex;
        final int capa, veta, vt;
        final boolean luz;
        RenderType tipo;

        Mat(String nombre, String tex, int capa, boolean luz, int veta, int vt) {
            this.nombre = nombre;
            this.tex = tex;
            this.capa = capa;
            this.luz = luz;
            this.veta = veta;
            this.vt = vt;
        }

        RenderType tipo() {
            if (tipo == null) {
                ResourceLocation r = TexturaBarco.de(tex);
                tipo = switch (capa) {
                    case 0 -> RenderType.entitySolid(r);
                    case 1 -> RenderType.entityCutout(r);
                    default -> RenderType.entityTranslucentCull(r);
                };
            }
            return tipo;
        }
    }

    /** Un detalle: las caras de cada material (4 vertices: posicion, uv y la celda de su luz) y las celdas de la luz. */
    static final class Det {
        int res, caras;
        int[] mat;            // el material de cada grupo
        float[][] pos, uv;    // por grupo: 12 y 8 por cara
        byte[][] lado;        // por grupo: el lado de cada cara
        int[][] celda;        // por grupo: 4 por cara (la celda de la luz de cada vertice)
        int[] celdas;         // las celdas de la luz: x, y, z
    }

    /** Lo que se dibuja de un tubo (palos y cuerdas): vertices con su normal, por textura. */
    static final class Tubos {
        final List<RenderType> tipos = new ArrayList<>();
        final List<float[]> pos = new ArrayList<>(), uv = new ArrayList<>(), nor = new ArrayList<>();
        int caras;
    }

    /** Una vela (o bandera): las cuatro esquinas, lo que se hincha y hacia donde, la rejilla y como se pinta. */
    record Vela(Vector3f c00, Vector3f c10, Vector3f c01, Vector3f c11, float comba, Vector3f n, int ni, int nj,
                RenderType tipo, float u0, float v0, float u1, float v1, boolean repite, float ancho, float alto,
                float encima) {}

    static final class Malla {
        Mat[] mats;
        final Det[] det = new Det[3];
        int palos, cuerdas;
        final Tubos tubosPalos = new Tubos();
        final Tubos[] tubosCuerdas = {new Tubos(), new Tubos(), new Tubos()};
        final List<Vela> velas = new ArrayList<>();
        float px = 0.5F, py = 0F, pz = 0.5F, balanceo = 1.5F, cabeceo = 0.5F, vaiven = 0.06F, periodo = 7F;

        /** Las celdas del casco invisible que tapan la luz (del {@code .casco}): la luz de un vertice no se mira ahi. */
        private final java.util.Set<Long> tapadas = new java.util.HashSet<>();

        Malla(String nombre) throws Exception {
            leerCasco(nombre);
            leerVoxeles(nombre);
            leerAparejo(nombre);
        }

        private static long clave(int x, int y, int z) {
            return ((x + 1024L) << 40) | ((y + 1024L) << 20) | (z + 1024L);
        }

        private void leerCasco(String nombre) throws Exception {
            try (InputStream in = RenderBarco.class.getResourceAsStream("/darkcraft/barcos/" + nombre + ".casco")) {
                if (in == null) return;
                BufferedReader rd = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
                String linea;
                while ((linea = rd.readLine()) != null) {
                    if (linea.isEmpty() || linea.startsWith("#")) continue;
                    String[] t = linea.trim().split("\\s+");
                    if (t.length >= 4 && t[3].equals("casco"))
                        tapadas.add(clave(Integer.parseInt(t[0]), Integer.parseInt(t[1]), Integer.parseInt(t[2])));
                }
            }
        }

        /** Las celdas a probar para la luz de un vertice: la de delante de su cara y, si esa esta dentro del casco
         * invisible, las de alrededor (primero mas hacia delante y hacia arriba). */
        private static final int[][] PRUEBAS = {{0, 0, 0}, {1, 0, 0}, {2, 0, 0}, {0, 1, 0}, {1, 1, 0}, {3, 0, 0}, {0, 2, 0},
                {2, 1, 0}, {1, 2, 0}};

        private int[] celdaLuz(int lx, int ly, int lz, int lado) {
            int nx = LADOS[lado][0], ny = LADOS[lado][1], nz = LADOS[lado][2];
            for (int[] pr : PRUEBAS) {
                int x = lx + nx * pr[0], y = ly + ny * pr[0] + pr[1], z = lz + nz * pr[0];
                if (!tapadas.contains(clave(x, y, z))) return new int[]{x, y, z};
            }
            return new int[]{lx, ly + 1, lz};
        }

        private void leerVoxeles(String nombre) throws Exception {
            String ruta = "/darkcraft/barcos/" + nombre + ".barco";
            try (InputStream in0 = RenderBarco.class.getResourceAsStream(ruta)) {
                if (in0 == null) throw new IllegalStateException("no esta " + ruta);
                DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(in0), 1 << 16));
                byte[] magia = new byte[4];
                in.readFully(magia);
                if (!new String(magia, StandardCharsets.US_ASCII).equals("DCB2")) throw new IllegalStateException("no es DCB2");
                int bx0 = in.readInt(), bx1 = in.readInt(), by0 = in.readInt(), by1 = in.readInt(), bz0 = in.readInt(),
                        bz1 = in.readInt();
                int np = in.readUnsignedShort();
                mats = new Mat[np];
                for (int i = 0; i < np; i++) {
                    String n = in.readUTF(), tex = in.readUTF();
                    int capa = in.readUnsignedByte(), luz = in.readUnsignedByte(), veta = in.readUnsignedByte(),
                            vt = in.readUnsignedByte();
                    mats[i] = new Mat(n, tex, capa, luz != 0, veta, vt);
                }
                int nl = in.readUnsignedByte();
                for (int l = 0; l < nl && l < 3; l++) det[l] = leerDetalle(in, bx0, by0, bz0);
                for (int l = nl; l < 3; l++) det[l] = det[nl - 1];
            }
        }

        private Det leerDetalle(DataInputStream in, int bx0, int by0, int bz0) throws Exception {
            Det d = new Det();
            d.res = in.readInt();
            int nq = in.readInt();
            d.caras = nq;
            byte[] lado = new byte[nq], mat = new byte[nq];
            short[] qi = new short[nq], qj = new short[nq], qk = new short[nq];
            int[] du = new int[nq], dv = new int[nq];
            int[] cuenta = new int[mats.length];
            for (int q = 0; q < nq; q++) {
                lado[q] = in.readByte();
                mat[q] = in.readByte();
                qi[q] = in.readShort();
                qj[q] = in.readShort();
                qk[q] = in.readShort();
                du[q] = in.readUnsignedShort();
                dv[q] = in.readUnsignedShort();
                cuenta[mat[q] & 255]++;
            }
            int grupos = 0;
            int[] grupoDe = new int[mats.length];
            for (int i = 0; i < mats.length; i++) grupoDe[i] = cuenta[i] > 0 ? grupos++ : -1;
            d.mat = new int[grupos];
            d.pos = new float[grupos][];
            d.uv = new float[grupos][];
            d.lado = new byte[grupos][];
            d.celda = new int[grupos][];
            for (int i = 0; i < mats.length; i++)
                if (grupoDe[i] >= 0) {
                    int g = grupoDe[i];
                    d.mat[g] = i;
                    d.pos[g] = new float[cuenta[i] * 12];
                    d.uv[g] = new float[cuenta[i] * 8];
                    d.lado[g] = new byte[cuenta[i]];
                    d.celda[g] = new int[cuenta[i] * 4];
                }
            int[] lleno = new int[grupos];
            Map<Long, Integer> celdas = new HashMap<>();
            List<int[]> listaCeldas = new ArrayList<>();
            float r = d.res;
            float[] p = new float[3];
            float[][] esq = new float[4][3];
            for (int q = 0; q < nq; q++) {
                int mi = mat[q] & 255, g = grupoDe[mi], la = lado[q];
                Mat mt = mats[mi];
                int eje = la / 2, eu = EJES[la][0], ev = EJES[la][1];
                p[0] = qi[q];
                p[1] = qj[q];
                p[2] = qk[q];
                if (la % 2 == 0) p[eje] += 1;
                int[][] orden = GIRA[la] ? ORDEN_AL_REVES : ORDEN;
                float cx = 0, cy = 0, cz = 0;
                for (int a = 0; a < 4; a++) {
                    float[] e = esq[a];
                    e[0] = p[0];
                    e[1] = p[1];
                    e[2] = p[2];
                    e[eu] += orden[a][0] * du[q];
                    e[ev] += orden[a][1] * dv[q];
                    e[0] = bx0 + e[0] / r;
                    e[1] = by0 + e[1] / r;
                    e[2] = bz0 + e[2] / r;
                    cx += e[0] / 4;
                    cy += e[1] / 4;
                    cz += e[2] / 4;
                }
                int n = lleno[g]++;
                for (int a = 0; a < 4; a++) {
                    float[] e = esq[a];
                    d.pos[g][n * 12 + a * 3] = e[0];
                    d.pos[g][n * 12 + a * 3 + 1] = e[1];
                    d.pos[g][n * 12 + a * 3 + 2] = e[2];
                    float[] uv = uvDe(la, e[0], e[1], e[2], mt.veta, mt.vt);
                    d.uv[g][n * 8 + a * 2] = uv[0];
                    d.uv[g][n * 8 + a * 2 + 1] = uv[1];
                    // la celda de la luz: delante de la cara, un poco hacia el centro
                    int[] lc = celdaLuz(Mth.floor(e[0] + LADOS[la][0] * 0.03F + (cx - e[0]) * 0.02F),
                            Mth.floor(e[1] + LADOS[la][1] * 0.03F + (cy - e[1]) * 0.02F),
                            Mth.floor(e[2] + LADOS[la][2] * 0.03F + (cz - e[2]) * 0.02F), la);
                    long k = clave(lc[0], lc[1], lc[2]);
                    Integer idx = celdas.get(k);
                    if (idx == null) {
                        idx = listaCeldas.size();
                        celdas.put(k, idx);
                        listaCeldas.add(lc);
                    }
                    d.celda[g][n * 4 + a] = idx;
                }
                d.lado[g][n] = (byte) la;
            }
            d.celdas = new int[listaCeldas.size() * 3];
            for (int i = 0; i < listaCeldas.size(); i++) System.arraycopy(listaCeldas.get(i), 0, d.celdas, i * 3, 3);
            return d;
        }

        /** Lo del {@code .txt}: el pivote, como se mece, los palos, las cuerdas y las velas. */
        private void leerAparejo(String nombre) throws Exception {
            String ruta = "/darkcraft/barcos/" + nombre + ".txt";
            Map<String, Integer> tiposPalos = new HashMap<>();
            List<Map<String, Integer>> tiposCuerdas = List.of(new HashMap<>(), new HashMap<>(), new HashMap<>());
            try (InputStream in = RenderBarco.class.getResourceAsStream(ruta)) {
                if (in == null) return;
                BufferedReader rd = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
                String linea;
                while ((linea = rd.readLine()) != null) {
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
                        case "palo" -> {
                            tubo(tubosPalos, tiposPalos, v(t, 1), v(t, 4), f(t[7]), t[8], 8);
                            palos++;
                        }
                        case "cuerda" -> {
                            int det = t.length > 9 ? Math.min(2, Integer.parseInt(t[9])) : 0;
                            tubo(tubosCuerdas[det], tiposCuerdas.get(det), v(t, 1), v(t, 4), f(t[7]), t[8], 4);
                            cuerdas++;
                        }
                        case "vela" -> {
                            Vector3f c00 = v(t, 1), c10 = v(t, 4), c01 = v(t, 7), c11 = v(t, 10);
                            float comba = f(t[13]);
                            Vector3f n = v(t, 14).normalize();
                            String tex = t[17];
                            int modo = t.length > 18 ? Integer.parseInt(t[18]) : 0;
                            String emb = t.length > 19 && !t[19].equals("-") ? t[19] : null;
                            float ancho = c00.distance(c10), alto = c00.distance(c01);
                            int ni = comba > 0 ? Math.max(4, Math.round(ancho * 1.5F)) : 1;
                            int nj = comba > 0 ? Math.max(3, Math.round(alto)) : 1;
                            velas.add(vela(c00, c10, c01, c11, comba, n, ni, nj, tex, modo, ancho, alto, 0F));
                            if (emb != null) velas.add(vela(c00, c10, c01, c11, comba, n, ni, nj, emb, 1, ancho, alto, 0.03F));
                        }
                        default -> {}
                    }
                }
            }
        }

        private static Vela vela(Vector3f c00, Vector3f c10, Vector3f c01, Vector3f c11, float comba, Vector3f n, int ni,
                                 int nj, String tex, int modo, float ancho, float alto, float encima) {
            if (modo == 1 && tex.startsWith("darkcraft:block/")) {
                // las banderas: la textura animada del atlas de los bloques
                TextureAtlasSprite s = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS)
                        .apply(new ResourceLocation(tex));
                return new Vela(c00, c10, c01, c11, comba, n, ni, nj,
                        RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS), s.getU0(), s.getV0(), s.getU1(), s.getV1(),
                        false, ancho, alto, encima);
            }
            return new Vela(c00, c10, c01, c11, comba, n, ni, nj, RenderType.entityCutoutNoCull(TexturaBarco.de(tex)),
                    0F, 0F, 1F, 1F, modo == 0, ancho, alto, encima);
        }

        /** Un tubo de a a b (de `lados` caras, de radio r) en la lista de su textura: u alrededor, v a lo largo. */
        private static void tubo(Tubos ts, Map<String, Integer> tipos, Vector3f a, Vector3f b, float r, String tex, int lados) {
            Integer i = tipos.get(tex);
            if (i == null) {
                i = ts.tipos.size();
                tipos.put(tex, i);
                ts.tipos.add(RenderType.entitySolid(TexturaBarco.de(tex)));
                ts.pos.add(new float[0]);
                ts.uv.add(new float[0]);
                ts.nor.add(new float[0]);
            }
            Vector3f d = new Vector3f(b).sub(a);
            float largo = d.length();
            if (largo < 1e-4F) return;
            d.div(largo);
            Vector3f ref = Math.abs(d.y) < 0.9F ? new Vector3f(0, 1, 0) : new Vector3f(1, 0, 0);
            Vector3f e1 = new Vector3f(d).cross(ref).normalize();
            Vector3f e2 = new Vector3f(d).cross(e1).normalize();
            float vuelta = (float) (2 * Math.PI * r);
            float[] P = new float[lados * 12], U = new float[lados * 8], N = new float[lados * 12];
            for (int k = 0; k < lados; k++) {
                float a0 = (float) (2 * Math.PI * k / lados), a1 = (float) (2 * Math.PI * (k + 1) / lados);
                Vector3f n0 = new Vector3f(e1).mul(Mth.cos(a0)).fma(Mth.sin(a0), e2);
                Vector3f n1 = new Vector3f(e1).mul(Mth.cos(a1)).fma(Mth.sin(a1), e2);
                // el orden: al reves de las agujas del reloj vistas desde fuera
                Vector3f[] q = {new Vector3f(a).fma(r, n0), new Vector3f(a).fma(r, n1), new Vector3f(b).fma(r, n1),
                        new Vector3f(b).fma(r, n0)};
                Vector3f[] qn = {n0, n1, n1, n0};
                float[] qu = {vuelta * k / lados, vuelta * (k + 1) / lados, vuelta * (k + 1) / lados, vuelta * k / lados};
                float[] qv = {0, 0, -largo, -largo};
                // (comprobar el sentido: la normal de la cara tiene que mirar hacia fuera)
                Vector3f cara = new Vector3f(q[1]).sub(q[0]).cross(new Vector3f(q[3]).sub(q[0]));
                boolean alReves = cara.dot(new Vector3f(n0).add(n1)) < 0;
                for (int s = 0; s < 4; s++) {
                    int src = alReves ? new int[]{0, 3, 2, 1}[s] : s;
                    P[k * 12 + s * 3] = q[src].x;
                    P[k * 12 + s * 3 + 1] = q[src].y;
                    P[k * 12 + s * 3 + 2] = q[src].z;
                    N[k * 12 + s * 3] = qn[src].x;
                    N[k * 12 + s * 3 + 1] = qn[src].y;
                    N[k * 12 + s * 3 + 2] = qn[src].z;
                    U[k * 8 + s * 2] = qu[src];
                    U[k * 8 + s * 2 + 1] = qv[src];
                }
            }
            ts.pos.set(i, juntar(ts.pos.get(i), P));
            ts.uv.set(i, juntar(ts.uv.get(i), U));
            ts.nor.set(i, juntar(ts.nor.get(i), N));
            ts.caras += lados;
        }

        private static float[] juntar(float[] a, float[] b) {
            float[] r = new float[a.length + b.length];
            System.arraycopy(a, 0, r, 0, a.length);
            System.arraycopy(b, 0, r, a.length, b.length);
            return r;
        }

        private static float f(String s) {
            return Float.parseFloat(s);
        }

        private static Vector3f v(String[] t, int i) {
            return new Vector3f(f(t[i]), f(t[i + 1]), f(t[i + 2]));
        }

        // ---------------------------------------------------------------------------------------------------- dibujar

        void dibujarVoxeles(Det d, Matrix4f m, Matrix3f nm, MultiBufferSource buf, int[] luces, int luzToda, int overlay) {
            float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
            float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
            float[] nx = new float[6], ny = new float[6], nz = new float[6];
            Vector3f t = new Vector3f();
            for (int l = 0; l < 6; l++) {
                t.set(LADOS[l][0], LADOS[l][1], LADOS[l][2]).mul(nm).normalize();
                nx[l] = t.x;
                ny[l] = t.y;
                nz[l] = t.z;
            }
            for (int g = 0; g < d.mat.length; g++) {
                Mat mt = mats[d.mat[g]];
                VertexConsumer vc = buf.getBuffer(mt.tipo());
                float[] P = d.pos[g], U = d.uv[g];
                byte[] L = d.lado[g];
                int[] C = d.celda[g];
                boolean brilla = mt.luz;
                for (int q = 0; q < L.length; q++) {
                    int l = L[q];
                    float fx = nx[l], fy = ny[l], fz = nz[l];
                    for (int a = 0; a < 4; a++) {
                        int pi = q * 12 + a * 3, ui = q * 8 + a * 2;
                        float x = P[pi], y = P[pi + 1], z = P[pi + 2];
                        int luz = brilla ? LightTexture.FULL_BRIGHT : (luces != null ? luces[C[q * 4 + a]] : luzToda);
                        vc.vertex(m00 * x + m10 * y + m20 * z + m30, m01 * x + m11 * y + m21 * z + m31,
                                m02 * x + m12 * y + m22 * z + m32, 1F, 1F, 1F, 1F, U[ui], U[ui + 1], overlay, luz, fx, fy, fz);
                    }
                }
            }
        }

        void dibujarTubos(Tubos ts, Matrix4f m, Matrix3f nm, MultiBufferSource buf, int luz, int overlay) {
            if (ts.caras == 0) return;
            float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
            float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
            Vector3f t = new Vector3f();
            for (int i = 0; i < ts.tipos.size(); i++) {
                float[] P = ts.pos.get(i), U = ts.uv.get(i), N = ts.nor.get(i);
                if (P.length == 0) continue;
                VertexConsumer vc = buf.getBuffer(ts.tipos.get(i));
                for (int k = 0; k < P.length / 3; k++) {
                    float x = P[3 * k], y = P[3 * k + 1], z = P[3 * k + 2];
                    t.set(N[3 * k], N[3 * k + 1], N[3 * k + 2]).mul(nm);
                    vc.vertex(m00 * x + m10 * y + m20 * z + m30, m01 * x + m11 * y + m21 * z + m31,
                            m02 * x + m12 * y + m22 * z + m32, 1F, 1F, 1F, 1F, U[2 * k], U[2 * k + 1], overlay, luz, t.x, t.y, t.z);
                }
            }
        }

        /** Las velas: la rejilla que se hincha por el medio y abajo y respira un poco (mas si navega); por las dos caras. */
        void dibujarVelas(Matrix4f mat, Matrix3f nm, MultiBufferSource buf, int luz, int overlay, float t, float viento,
                          int lod) {
            for (Vela v : velas) {
                int ni = lod == 2 ? Math.max(1, v.ni() / 2) : v.ni(), nj = lod == 2 ? Math.max(1, v.nj() / 2) : v.nj();
                float comba = v.comba() * viento * (1F + 0.07F * Mth.sin(t * 0.9F) + 0.03F * Mth.sin(t * 2.3F));
                Vector3f[] g = new Vector3f[(ni + 1) * (nj + 1)];
                for (int j = 0; j <= nj; j++)
                    for (int i = 0; i <= ni; i++) {
                        float s = (float) i / ni, r = (float) j / nj;
                        Vector3f arriba = new Vector3f(v.c00()).lerp(v.c10(), s), abajo = new Vector3f(v.c01()).lerp(v.c11(), s);
                        Vector3f q = arriba.lerp(abajo, r);
                        float hincha = comba * Mth.sin(Mth.PI * s) * (1F - (1F - r) * (1F - r)) + v.encima();
                        g[j * (ni + 1) + i] = q.fma(hincha, v.n());
                    }
                VertexConsumer vc = buf.getBuffer(v.tipo());
                for (int j = 0; j < nj; j++)
                    for (int i = 0; i < ni; i++) {
                        Vector3f a = g[j * (ni + 1) + i], b = g[(j + 1) * (ni + 1) + i];
                        Vector3f c = g[(j + 1) * (ni + 1) + i + 1], d = g[j * (ni + 1) + i + 1];
                        Vector3f n = new Vector3f(b).sub(a).cross(new Vector3f(d).sub(a)).normalize().mul(nm);
                        float s0 = (float) i / ni, s1 = (float) (i + 1) / ni, r0 = (float) j / nj, r1 = (float) (j + 1) / nj;
                        float ua, ub, va, vb;
                        if (v.repite()) {
                            ua = s0 * v.ancho();
                            ub = s1 * v.ancho();
                            va = r0 * v.alto();
                            vb = r1 * v.alto();
                        } else {
                            ua = v.u0() + (v.u1() - v.u0()) * s0;
                            ub = v.u0() + (v.u1() - v.u0()) * s1;
                            va = v.v0() + (v.v1() - v.v0()) * r0;
                            vb = v.v0() + (v.v1() - v.v0()) * r1;
                        }
                        punto(vc, mat, a, ua, va, n, luz, overlay);
                        punto(vc, mat, b, ua, vb, n, luz, overlay);
                        punto(vc, mat, c, ub, vb, n, luz, overlay);
                        punto(vc, mat, d, ub, va, n, luz, overlay);
                    }
            }
        }

        private static void punto(VertexConsumer vc, Matrix4f m, Vector3f p, float u, float v, Vector3f n, int luz,
                                  int overlay) {
            float x = p.x, y = p.y, z = p.z;
            vc.vertex(m.m00() * x + m.m10() * y + m.m20() * z + m.m30(), m.m01() * x + m.m11() * y + m.m21() * z + m.m31(),
                    m.m02() * x + m.m12() * y + m.m22() * z + m.m32(), 1F, 1F, 1F, 1F, u, v, overlay, luz, n.x, n.y, n.z);
        }
    }

    /** El orden de las esquinas de una cara (u, v) y, para los lados en que u x v no mira hacia fuera, al reves. */
    private static final int[][] ORDEN = {{0, 0}, {1, 0}, {1, 1}, {0, 1}};
    private static final int[][] ORDEN_AL_REVES = {{0, 0}, {0, 1}, {1, 1}, {1, 0}};
    private static final boolean[] GIRA = new boolean[6];

    static {
        for (int l = 0; l < 6; l++) {
            int[] cu = new int[3], cv = new int[3];
            cu[EJES[l][0]] = 1;
            cv[EJES[l][1]] = 1;
            int[] c = {cu[1] * cv[2] - cu[2] * cv[1], cu[2] * cv[0] - cu[0] * cv[2], cu[0] * cv[1] - cu[1] * cv[0]};
            GIRA[l] = c[0] * LADOS[l][0] + c[1] * LADOS[l][1] + c[2] * LADOS[l][2] < 0;
        }
    }

    /** La uv de un punto (en bloques) de una cara: x -> (z, -y), y -> (z, x), z -> (x, -y); girada si la veta del material lo
     * pide (la misma cuenta que {@code barcos3d.uv_de}). veta: 0 ninguna, 1 x, 2 y, 3 z; vt: 0 la veta de la textura va a lo
     * ancho (u), 1 a lo alto (v). */
    static float[] uvDe(int lado, float x, float y, float z, int veta, int vt) {
        float u, v;
        int eu, ev;
        if (lado < 2) {
            u = z;
            v = -y;
            eu = 3;
            ev = 2;
        } else if (lado < 4) {
            u = z;
            v = x;
            eu = 3;
            ev = 1;
        } else {
            u = x;
            v = -y;
            eu = 1;
            ev = 2;
        }
        if (veta != 0 && ((veta == eu && vt == 1) || (veta == ev && vt == 0))) {
            float s = u;
            u = v;
            v = s;
        }
        return new float[]{u, v};
    }
}
