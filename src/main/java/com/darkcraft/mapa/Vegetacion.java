package com.darkcraft.mapa;

import com.darkcraft.bloques.Bloques;
import com.darkcraft.bloques.Colgante;
import com.darkcraft.bloques.Rama;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.VineBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.ChunkAccess;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.SplittableRandom;

/**
 * La vegetacion de las Tierras Veladas (fase 2, parte 9b): los arboles de cada region hechos con las piezas de la fase 1
 * (troncos, cortezas, ramas de tres gruesos, hojas y racimos, lo que cuelga, la hojarasca), de tres tamanos (normales de
 * 8-15, grandes de 20-40 y gigantes de 60-100 en Hondaraiz), y las plantas, las flores y lo que flota en el agua. Lo llama el
 * generador en la fase de las decoraciones ({@code applyBiomeDecoration}); todo sale de la posicion del chunk (el mismo en
 * todos los mundos). Cada arbol lo pone el chunk de su tronco y solo escribe en los 3 x 3 chunks de alrededor.
 */
public final class Vegetacion {
    private Vegetacion() {}

    private static final Map<String, BlockState> CACHE = new java.util.concurrent.ConcurrentHashMap<>();

    static BlockState b(String id) {
        return CACHE.computeIfAbsent(id, k -> {
            Block bl = Bloques.de(k);
            if (bl == null) throw new IllegalStateException("falta el bloque " + k);
            BlockState s = bl.defaultBlockState();
            if (s.hasProperty(LeavesBlock.PERSISTENT)) s = s.setValue(LeavesBlock.PERSISTENT, true);
            return s;
        });
    }

    // ------------------------------------------------------------------ donde se puede escribir

    /** Lo que se pone de un arbol: solo en los 3 x 3 chunks de alrededor y sin pisar el terreno. */
    static final class Lienzo {
        final WorldGenLevel n;
        final int minX, maxX, minZ, maxZ;
        final List<BlockPos> ramas = new ArrayList<>();
        final BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();

        Lienzo(WorldGenLevel n, int cx, int cz) {
            this.n = n;
            minX = cx * 16 - 16;
            maxX = cx * 16 + 31;
            minZ = cz * 16 - 16;
            maxZ = cz * 16 + 31;
        }

        boolean dentro(int x, int y, int z) {
            return x >= minX && x <= maxX && z >= minZ && z <= maxZ && y > n.getMinBuildHeight() && y < n.getMaxBuildHeight();
        }

        /** modo 0: solo en el aire (o plantas); 1: tambien sobre hojas; 2: sobre cualquier cosa que no sea el suelo. */
        boolean pon(int x, int y, int z, BlockState s, int modo) {
            if (!dentro(x, y, z)) return false;
            p.set(x, y, z);
            BlockState a = n.getBlockState(p);
            boolean libre = a.isAir() || a.getBlock() instanceof com.darkcraft.bloques.Planta || a.canBeReplaced();
            if (!libre) {
                if (modo == 0) return false;
                boolean hojas = a.getBlock() instanceof LeavesBlock || a.getBlock() instanceof com.darkcraft.bloques.Racimo;
                if (modo == 1 && !hojas) return false;
                if (modo == 2 && !hojas && !(a.getBlock() instanceof Rama) && !a.is(net.minecraft.tags.BlockTags.LOGS)) return false;
            }
            // en el agua (los cipreses de la cienaga), lo que puede estar anegado, anegado (si no, quedaba un hueco seco)
            if (s.hasProperty(BlockStateProperties.WATERLOGGED) && a.getFluidState().isSource()
                    && a.getFluidState().is(net.minecraft.tags.FluidTags.WATER))
                s = s.setValue(BlockStateProperties.WATERLOGGED, true);
            n.setBlock(p, s, 2);
            if (s.getBlock() instanceof Rama) ramas.add(p.immutable());
            return true;
        }

        boolean aire(int x, int y, int z) {
            if (!dentro(x, y, z)) return false;
            return n.getBlockState(p.set(x, y, z)).isAir();
        }

        /** Las ramas, unidas entre si (y a troncos y hojas). */
        void unir() {
            for (BlockPos q : ramas) {
                BlockState s = n.getBlockState(q);
                if (s.getBlock() instanceof Rama r) n.setBlock(q, r.unida(n, q), 2);
            }
        }
    }

    // ------------------------------------------------------------------ las especies

    /** Una especie: sus piezas (sufijo de los ids) y como es su copa. */
    record Especie(String sp, String hojas, String racimo, String hojarasca, String colgante, boolean sinHojas) {}

    static final Especie ROBLE = new Especie("roble", "hojas_roble", "racimo_roble", "hojarasca_roble", null, false);
    static final Especie OTONO = new Especie("roble", "hojas_otono", "racimo_otono", "hojarasca_roble", null, false);
    static final Especie FRESNO = new Especie("ceniza", "hojas_ceniza", "racimo_ceniza", "hojarasca_ceniza", null, false);
    static final Especie MUERTO = new Especie("muerto", null, null, null, null, true);
    static final Especie CIPRES = new Especie("pantano", "hojas_pantano", "racimo_pantano", null, "musgo_colgante", false);
    static final Especie SANGUINO = new Especie("sangre", "hojas_sangre", "racimo_sangre", "hojarasca_sangre", null, false);
    static final Especie PINO = new Especie("pino", "hojas_pino", "racimo_pino", "pinocha", null, false);
    static final Especie PINO_NEVADO = new Especie("pino", "hojas_pino_nevado", "racimo_pino_nevado", "pinocha", null, false);
    static final Especie SAUCE = new Especie("sauce", "hojas_sauce", "racimo_sauce", "hojarasca_sauce", "lloros_sauce", false);
    static final Especie ALAMO = new Especie("alamo", "hojas_alamo", "racimo_alamo", "hojarasca_alamo", null, false);
    static final Especie PENUMBRA = new Especie("penumbra", "hojas_penumbra", "racimo_penumbra", "hojarasca_penumbra", null, false);
    static final Especie PETRIFICADO = new Especie("petrificado", null, null, null, null, true);
    static final Especie ANCIANO = new Especie("anciano", "hojas_anciano", "racimo_anciano", "hojarasca_roble", "musgo_colgante", false);

    // ------------------------------------------------------------------ las piezas de un arbol

    static BlockState tronco(Especie e, Direction.Axis eje) {
        return b("tronco_" + e.sp()).setValue(RotatedPillarBlock.AXIS, eje);
    }

    /** Una linea de rama (de p0 a p1) de un grueso: 0 ramita, 1 rama, 2 rama gruesa, 3 tronco, 4 corteza de 3 x 3. */
    static void rama(Lienzo L, Especie e, double x0, double y0, double z0, double x1, double y1, double z1, int grueso) {
        double dx = x1 - x0, dy = y1 - y0, dz = z1 - z0;
        int pasos = (int) Math.ceil(Math.max(Math.abs(dx), Math.max(Math.abs(dy), Math.abs(dz)))) + 1;
        Direction.Axis eje = Math.abs(dy) >= Math.max(Math.abs(dx), Math.abs(dz)) ? Direction.Axis.Y
                : (Math.abs(dx) > Math.abs(dz) ? Direction.Axis.X : Direction.Axis.Z);
        int ux = Integer.MIN_VALUE, uy = 0, uz = 0;
        for (int i = 0; i <= pasos; i++) {
            double t = (double) i / pasos;
            int x = (int) Math.floor(x0 + dx * t + 0.5), y = (int) Math.floor(y0 + dy * t + 0.5), z = (int) Math.floor(z0 + dz * t + 0.5);
            if (x == ux && y == uy && z == uz) continue;
            // sin saltos en diagonal: las piezas se tocan por una cara
            if (ux != Integer.MIN_VALUE) {
                if (x != ux && (y != uy || z != uz)) pieza(L, e, x, uy, uz, grueso, eje);
                if (z != uz && y != uy) pieza(L, e, x, uy, z, grueso, eje);
            }
            pieza(L, e, x, y, z, grueso, eje);
            ux = x;
            uy = y;
            uz = z;
        }
    }

    private static void pieza(Lienzo L, Especie e, int x, int y, int z, int grueso, Direction.Axis eje) {
        switch (grueso) {
            case 0 -> L.pon(x, y, z, b("ramita_" + e.sp()), 1);
            case 1 -> L.pon(x, y, z, b("rama_" + e.sp()), 1);
            case 2 -> L.pon(x, y, z, b("rama_gruesa_" + e.sp()), 1);
            case 3 -> L.pon(x, y, z, tronco(e, eje), 2);
            default -> {
                BlockState c = b("corteza_" + e.sp());
                for (int a = -1; a <= 1; a++)
                    for (int bb = -1; bb <= 1; bb++) {
                        if (eje == Direction.Axis.Y) L.pon(x + a, y, z + bb, c, 2);
                        else if (eje == Direction.Axis.X) L.pon(x, y + a, z + bb, c, 2);
                        else L.pon(x + a, y + bb, z, c, 2);
                    }
            }
        }
    }

    /** Una masa de hojas (un elipsoide con huecos y racimos en el borde). */
    static void copa(Lienzo L, Especie e, SplittableRandom r, double cx, double cy, double cz, double rx, double ry, double rz) {
        if (e.sinHojas()) return;
        BlockState h = b(e.hojas()), k = b(e.racimo());
        int ix = (int) Math.ceil(rx + 1), iy = (int) Math.ceil(ry + 1), iz = (int) Math.ceil(rz + 1);
        long sal = r.nextLong();
        for (int dx = -ix; dx <= ix; dx++)
            for (int dy = -iy; dy <= iy; dy++)
                for (int dz = -iz; dz <= iz; dz++) {
                    int x = (int) Math.floor(cx) + dx, y = (int) Math.floor(cy) + dy, z = (int) Math.floor(cz) + dz;
                    double ex = (x + 0.5 - cx) / rx, ey = (y + 0.5 - cy) / ry, ez = (z + 0.5 - cz) / rz;
                    double d = ex * ex + ey * ey + ez * ez;
                    double az = Terreno.azar(x, y, z, (int) sal);
                    if (d <= 0.72 || d <= 1.0 && az > 0.18) L.pon(x, y, z, h, 0);
                    else if (d <= 1.4 && ey > -0.6 && az > 0.62) L.pon(x, y, z, k, 0);
                }
    }

    /** Lo que cuelga bajo la copa (musgo, ramas de sauce...). */
    static void colgantes(Lienzo L, Especie e, SplittableRandom r, int cx, int cy, int cz, int radio, int cuantos, int largoMax) {
        if (e.colgante() == null) return;
        BlockState c = b(e.colgante());
        for (int i = 0; i < cuantos; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = radio * (0.45 + 0.55 * Math.sqrt(r.nextDouble()));
            int x = cx + (int) Math.round(Math.cos(a) * d), z = cz + (int) Math.round(Math.sin(a) * d);
            int y = cy + 2;
            while (y > cy - radio - 4 && L.aire(x, y, z)) y--;
            if (L.aire(x, y, z) || !L.aire(x, y - 1, z)) continue;
            int largo = 2 + r.nextInt(Math.max(1, largoMax - 1));
            for (int k = 1; k <= largo; k++) {
                if (!L.aire(x, y - k, z) || !L.aire(x, y - k - 1, z) && k < largo) {
                    L.pon(x, y - k, z, c.setValue(Colgante.PUNTA, true), 0);
                    break;
                }
                L.pon(x, y - k, z, c.setValue(Colgante.PUNTA, k == largo), 0);
            }
        }
    }

    /** Hojarasca alrededor (sobre la hierba). */
    static void hojarasca(Lienzo L, Especie e, SplittableRandom r, int x0, int y0, int z0, int radio, Terreno.Columna[] cols, int cx, int cz) {
        if (e.hojarasca() == null) return;
        BlockState h = b(e.hojarasca());
        for (int dx = -radio; dx <= radio; dx++)
            for (int dz = -radio; dz <= radio; dz++) {
                if (dx * dx + dz * dz > radio * radio || r.nextDouble() < 0.45) continue;
                int x = x0 + dx, z = z0 + dz;
                for (int dy = 3; dy >= -4; dy--) {
                    int y = y0 + dy;
                    if (!L.dentro(x, y, z)) break;
                    BlockState s = L.n.getBlockState(L.p.set(x, y - 1, z));
                    if (s.is(net.minecraft.tags.BlockTags.DIRT) && L.aire(x, y, z)) {
                        L.pon(x, y, z, h, 0);
                        break;
                    }
                }
            }
    }

    // ------------------------------------------------------------------ los arboles

    /** Un arbol de copa redonda (roble, fresno, sanguino, penumbra, alamo): tronco, ramas y masas de hojas en sus puntas. */
    static void redondo(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto, double ancho, double estrecho) {
        int fuste = (int) Math.round(alto * (0.45 + 0.15 * r.nextDouble()));
        boolean doble = alto >= 18;
        for (int dy = 0; dy < fuste + 2; dy++) {
            L.pon(x, y + dy, z, tronco(e, Direction.Axis.Y), 2);
            if (doble) {
                L.pon(x + 1, y + dy, z, tronco(e, Direction.Axis.Y), 2);
                L.pon(x, y + dy, z + 1, tronco(e, Direction.Axis.Y), 2);
                L.pon(x + 1, y + dy, z + 1, tronco(e, Direction.Axis.Y), 2);
            }
        }
        if (doble) raices(L, e, x, y, z, 2, 2 + alto / 12);
        double cx = x + (doble ? 1 : 0.5), cz = z + (doble ? 1 : 0.5);
        int nRamas = 3 + r.nextInt(3) + alto / 10;
        double radio = Math.max(2.5, alto * 0.22 * ancho);
        double copaAlto = Math.max(2.2, alto * 0.17 * (estrecho > 0 ? estrecho : 1));
        for (int i = 0; i < nRamas; i++) {
            double a = (i + r.nextDouble() * 0.7) / nRamas * Math.PI * 2;
            double sale = fuste * (0.75 + 0.25 * r.nextDouble());
            double largo = radio * (0.55 + 0.45 * r.nextDouble());
            double sube = alto * (0.15 + 0.25 * r.nextDouble());
            double ex = cx + Math.cos(a) * largo, ez = cz + Math.sin(a) * largo, ey = y + sale + sube;
            int g = doble ? 3 : 2;
            double mx = cx + Math.cos(a) * largo * 0.5, mz = cz + Math.sin(a) * largo * 0.5, my = y + sale + sube * 0.55;
            rama(L, e, cx, y + sale, cz, mx, my, mz, g);
            rama(L, e, mx, my, mz, ex, ey, ez, Math.max(1, g - 1));
            rama(L, e, ex, ey, ez, ex + Math.cos(a + 0.6) * 1.5, ey + 1, ez + Math.sin(a + 0.6) * 1.5, 0);
            copa(L, e, r, ex, ey + 0.5, ez, radio * (0.45 + 0.2 * r.nextDouble()), copaAlto, radio * (0.45 + 0.2 * r.nextDouble()));
        }
        // la copa de arriba
        rama(L, e, cx, y + fuste, cz, cx, y + alto - copaAlto * 0.6, cz, doble ? 3 : 2);
        copa(L, e, r, cx, y + alto - copaAlto * 0.8, cz, radio * 0.75, copaAlto * 1.1, radio * 0.75);
        colgantes(L, e, r, (int) cx, (int) (y + alto - copaAlto), (int) cz, (int) radio, 6 + alto / 3, 4 + alto / 6);
    }

    /** Raices: escaleras y losas de corteza que bajan alrededor de la base. */
    static void raices(Lienzo L, Especie e, int x, int y, int z, int lado, int largo) {
        BlockState esc = b("corteza_" + e.sp() + "_escalera"), losa = b("corteza_" + e.sp() + "_losa"), c = b("corteza_" + e.sp());
        Direction[] dirs = {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST};
        for (Direction d : dirs)
            for (int k = 0; k < lado; k++) {
                // de cada lado, raices en la mitad de las columnas
                if ((k + d.ordinal()) % 2 == 1 && lado > 2) continue;
                int bx = x + (d == Direction.EAST ? lado : d == Direction.WEST ? -1 : k);
                int bz = z + (d == Direction.SOUTH ? lado : d == Direction.NORTH ? -1 : k);
                for (int i = 0; i < largo; i++) {
                    int px = bx + d.getStepX() * i, pz = bz + d.getStepZ() * i;
                    int alto = Math.max(0, largo - 2 - i);
                    for (int dy = 0; dy < alto; dy++) L.pon(px, y + dy, pz, c, 0);
                    if (i < largo - 1) L.pon(px, y + alto, pz, esc.setValue(StairBlock.FACING, d.getOpposite()), 0);
                    else L.pon(px, y + alto, pz, losa, 0);
                    // y hacia abajo, hasta el suelo
                    for (int dy = -1; dy >= -4 && L.aire(px, y + dy, pz); dy--) L.pon(px, y + dy, pz, c, 0);
                }
            }
    }

    /** Un pino: tronco alto y pisos de agujas cada vez mas pequenos, con racimos en las puntas. */
    static void pino(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto) {
        for (int dy = 0; dy < alto - 1; dy++) L.pon(x, y + dy, z, tronco(e, Direction.Axis.Y), 2);
        int base = Math.max(2, alto / 4);
        double r0 = Math.max(2, alto * 0.24);
        BlockState h = b(e.hojas()), k = b(e.racimo());
        for (int dy = base; dy <= alto; dy++) {
            double t = (double) (dy - base) / (alto - base);
            double rr = r0 * (1 - t) * (0.75 + 0.25 * (((dy - base) % 3 == 0) ? 1 : 0.55)) + 0.6;
            int ir = (int) Math.ceil(rr);
            for (int dx = -ir; dx <= ir; dx++)
                for (int dz = -ir; dz <= ir; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d <= rr - 0.4 && Terreno.azar(x + dx, y + dy, z + dz, 77) > 0.1) L.pon(x + dx, y + dy, z + dz, h, 0);
                    else if (d <= rr + 0.6 && Terreno.azar(x + dx, y + dy, z + dz, 78) > 0.55) L.pon(x + dx, y + dy, z + dz, k, 0);
                }
            if ((dy - base) % 3 == 0 && rr > 2) {
                // las ramas de este piso
                for (int i = 0; i < 4; i++) {
                    double a = i * Math.PI / 2 + r.nextDouble() * 0.5;
                    rama(L, e, x + 0.5, y + dy, z + 0.5, x + 0.5 + Math.cos(a) * rr * 0.8, y + dy, z + 0.5 + Math.sin(a) * rr * 0.8, 1);
                }
            }
        }
        L.pon(x, y + alto, z, h, 0);
        L.pon(x, y + alto + 1, z, k, 0);
    }

    /** Un sauce: tronco corto, copa ancha y baja y las ramas que lloran hasta casi el suelo. */
    static void sauce(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto) {
        redondo(L, e, r, x, y, z, alto, 1.35, 0.8);
        BlockState c = b("lloros_sauce");
        double radio = Math.max(2.5, alto * 0.22 * 1.35);
        for (int i = 0; i < 28; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = radio * (0.6 + 0.6 * r.nextDouble());
            int px = x + (int) Math.round(Math.cos(a) * d), pz = z + (int) Math.round(Math.sin(a) * d);
            int py = y + alto + 3;
            while (py > y && L.aire(px, py, pz)) py--;
            if (py <= y + 1) continue;
            int largo = Math.min(py - y - 1, 3 + r.nextInt(Math.max(1, alto / 2)));
            for (int k = 1; k <= largo; k++) {
                if (!L.aire(px, py - k, pz)) break;
                L.pon(px, py - k, pz, c.setValue(Colgante.PUNTA, k == largo || !L.aire(px, py - k - 1, pz)), 0);
            }
        }
    }

    /**
     * Muerto o petrificado: un tronco algo torcido y unas pocas ramas que suben empinadas (asi cada tramo es casi recto hacia
     * arriba y no hace escalones: con las ramas casi de lado salia un laberinto de tubos), cada una con una horquilla de dos
     * ramas mas finas y sus ramitas; sin hojas.
     */
    static void seco(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto) {
        int fuste = (int) (alto * 0.62);
        int lx = r.nextInt(3) - 1, lz = r.nextInt(3) - 1, codo = fuste / 2 + r.nextInt(Math.max(1, fuste / 3));
        for (int dy = 0; dy < fuste; dy++) {
            int ox = dy >= codo ? lx : 0, oz = dy >= codo ? lz : 0;
            L.pon(x + ox, y + dy, z + oz, tronco(e, Direction.Axis.Y), 2);
            if (dy == codo && (lx != 0 || lz != 0)) L.pon(x + lx, y + dy - 1, z + lz, tronco(e, Direction.Axis.Y), 2);
        }
        double cx = x + lx + 0.5, cz = z + lz + 0.5;
        // la punta del tronco sigue hacia arriba, ya como rama
        rama(L, e, cx, y + fuste, cz, cx + (r.nextDouble() - 0.5) * 2, y + alto, cz + (r.nextDouble() - 0.5) * 2, 2);
        int n = 2 + r.nextInt(3);
        for (int i = 0; i < n; i++) {
            double a = (i + r.nextDouble() * 0.6) / n * Math.PI * 2;
            double py = y + fuste * (0.5 + 0.45 * (i + 1) / n);
            double l1 = 1.5 + r.nextDouble() * 1.8, s1 = 2.2 + r.nextDouble() * 2.6;
            double ax = cx + Math.cos(a) * l1, az = cz + Math.sin(a) * l1, ay = py + s1;
            rama(L, e, cx, py, cz, ax, ay, az, 2);
            for (int k = -1; k <= 1; k += 2) {
                double b = a + k * (0.45 + r.nextDouble() * 0.35);
                double l2 = 1.2 + r.nextDouble() * 1.4, s2 = 1.8 + r.nextDouble() * 2.2;
                double bx = ax + Math.cos(b) * l2, bz = az + Math.sin(b) * l2, by = ay + s2;
                rama(L, e, ax, ay, az, bx, by, bz, 1);
                rama(L, e, bx, by, bz, bx + Math.cos(b) * 1.2, by + 1.3, bz + Math.sin(b) * 1.2, 0);
            }
        }
    }

    /**
     * Lo del bosque petrificado de Lithar (como los de verdad: troncos rotos, tocones y troncos caidos de piedra, sin
     * copas): tocones de 2 a 5 (alguno de 2 x 2), troncos caidos de 5 a 12 con su tocon, y troncos altos rotos con un par de
     * munones; en las roturas, a veces, cristales.
     */
    static void petrificado(Lienzo L, SplittableRandom r, int x, int y, int z, int alto) {
        Especie e = PETRIFICADO;
        double u = r.nextDouble();
        String[] cr = {"cristal_blanco", "cristal_violeta", "cristal_ambar"};
        if (u < 0.5) {
            // un tocon
            int h = 2 + r.nextInt(4), lado = alto > 12 ? 2 : 1;
            for (int a = 0; a < lado; a++)
                for (int b2 = 0; b2 < lado; b2++) {
                    int hh = h - r.nextInt(2);
                    for (int dy = 0; dy < hh; dy++) L.pon(x + a, y + dy, z + b2, tronco(e, Direction.Axis.Y), 2);
                    if (r.nextDouble() < 0.3) cristal(L, cr[r.nextInt(cr.length)], x + a, y + hh, z + b2, Direction.UP);
                }
        } else if (u < 0.85) {
            // un tronco caido con su tocon
            boolean enX = r.nextBoolean();
            int largo = 5 + r.nextInt(8), dir = r.nextBoolean() ? 1 : -1;
            for (int dy = 0; dy < 2; dy++) L.pon(x, y + dy, z, tronco(e, Direction.Axis.Y), 2);
            int sx = enX ? dir : 0, sz = enX ? 0 : dir;
            for (int k = 2; k < 2 + largo; k++) {
                int px = x + sx * k, pz = z + sz * k;
                int py = y;
                // que repose en el suelo: baja si hay aire debajo, sube si hay algo
                while (py > y - 3 && L.aire(px, py - 1, pz)) py--;
                while (py < y + 3 && !L.aire(px, py, pz)) py++;
                L.pon(px, py, pz, tronco(e, enX ? Direction.Axis.X : Direction.Axis.Z), 2);
                if (k == 1 + largo && r.nextDouble() < 0.35)
                    cristal(L, cr[r.nextInt(cr.length)], px + sx, py, pz + sz, enX ? (dir > 0 ? Direction.EAST : Direction.WEST)
                            : (dir > 0 ? Direction.SOUTH : Direction.NORTH));
            }
        } else {
            // un tronco alto roto, sin ramas (con munones parecian cactus), a veces con un trozo partido al pie
            int h = 5 + r.nextInt(Math.max(1, alto - 5));
            for (int dy = 0; dy < h; dy++) L.pon(x, y + dy, z, tronco(e, Direction.Axis.Y), 2);
            if (r.nextDouble() < 0.5) {
                boolean enX = r.nextBoolean();
                int d = r.nextBoolean() ? 2 : -2;
                L.pon(x + (enX ? d : 0), y, z + (enX ? 0 : d), tronco(e, enX ? Direction.Axis.X : Direction.Axis.Z), 2);
            }
            if (r.nextDouble() < 0.3) cristal(L, cr[r.nextInt(cr.length)], x, y + h, z, Direction.UP);
        }
    }

    /** Un racimo de cristal que crece hacia {@code hacia} (sobre lo que tiene detras). */
    private static void cristal(Lienzo L, String id, int x, int y, int z, Direction hacia) {
        BlockState c = b(id);
        if (c.hasProperty(BlockStateProperties.FACING)) c = c.setValue(BlockStateProperties.FACING, hacia);
        L.pon(x, y, z, c, 0);
    }

    /** Un ciprés de la cienaga: tronco de 2 x 2 con raices, ramas y copa ancha y plana con musgo que cuelga. */
    static void cipres(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto) {
        BlockState c = b("corteza_" + e.sp());
        for (int dy = 0; dy < alto - 2; dy++)
            for (int a = 0; a < 2; a++)
                for (int bb = 0; bb < 2; bb++) L.pon(x + a, y + dy, z + bb, c, 2);
        raices(L, e, x, y, z, 2, 3 + alto / 8);
        double cx = x + 1, cz = z + 1;
        double radio = Math.max(4, alto * 0.38);
        for (int i = 0; i < 5; i++) {
            double a = (i + r.nextDouble() * 0.6) / 5 * Math.PI * 2;
            double sale = alto * (0.55 + 0.3 * r.nextDouble());
            double ex = cx + Math.cos(a) * radio * 0.75, ez = cz + Math.sin(a) * radio * 0.75, ey = y + sale + 2;
            rama(L, e, cx, y + sale, cz, ex, ey, ez, 2);
            copa(L, e, r, ex, ey + 1, ez, radio * 0.5, 2.2, radio * 0.5);
        }
        copa(L, e, r, cx, y + alto - 1, cz, radio * 0.8, 2.6, radio * 0.8);
        colgantes(L, e, r, (int) cx, y + alto, (int) cz, (int) radio, 14, 6);
        Especie barba = new Especie(e.sp(), null, null, null, "barba_gris", true);
        colgantes(L, barba, r, (int) cx, y + alto, (int) cz, (int) radio, 6, 5);
    }

    /** Un roble anciano gigante de Hondaraiz (60-100): tronco redondo y grueso, raices enormes, ramas de tronco y una copa
     *  de muchas masas de hojas. Solo cerca del centro de su chunk (la copa cabe en los 3 x 3 de alrededor). */
    static void gigante(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto) {
        BlockState c = b("corteza_" + e.sp());
        int r0 = 3 + alto / 40;           // el radio del tronco abajo
        int fuste = (int) (alto * 0.55);
        for (int dy = -3; dy < fuste; dy++) {
            double rr = r0 * (1 - 0.35 * Math.max(0, dy) / fuste) + (dy < 4 ? (4 - Math.max(0, dy)) * 0.5 : 0);
            int ir = (int) Math.ceil(rr);
            for (int dx = -ir; dx <= ir; dx++)
                for (int dz = -ir; dz <= ir; dz++)
                    if (dx * dx + dz * dz <= rr * rr + 0.5) L.pon(x + dx, y + dy, z + dz, c, 2);
        }
        // las raices: corteza que baja en rampa hacia fuera
        int nr = 6 + r.nextInt(3);
        for (int i = 0; i < nr; i++) {
            double a = (i + r.nextDouble() * 0.5) / nr * Math.PI * 2;
            double largo = r0 * 2.2 + r.nextDouble() * 4;
            for (double d = r0 - 0.5; d < largo; d += 0.7) {
                int px = x + (int) Math.round(Math.cos(a) * d), pz = z + (int) Math.round(Math.sin(a) * d);
                int top = (int) Math.round((largo - d) * 0.8);
                for (int dy = -3; dy <= top; dy++) L.pon(px, y + dy, pz, c, 0);
            }
        }
        // las ramas grandes y su copa, de masas redondas (antes eran tortas planas). Todo a menos de 22 bloques del tronco:
        // esta cerca del centro de su chunk y el Lienzo solo llega a los 3 x 3 de alrededor (lo de fuera salia cortado)
        double radio = Math.min(14, alto * 0.18);
        int nRamas = 6 + r.nextInt(3);
        for (int i = 0; i < nRamas; i++) {
            double a = (i + r.nextDouble() * 0.6) / nRamas * Math.PI * 2;
            double sale = fuste * (0.65 + 0.3 * r.nextDouble());
            double largo = radio * (0.65 + 0.3 * r.nextDouble());
            double sube = alto * (0.14 + 0.18 * r.nextDouble());
            double ex = x + 0.5 + Math.cos(a) * largo, ez = z + 0.5 + Math.sin(a) * largo, ey = y + sale + sube;
            double mx = x + 0.5 + Math.cos(a) * largo * 0.45, mz = z + 0.5 + Math.sin(a) * largo * 0.45, my = y + sale + sube * 0.5;
            rama(L, e, x + 0.5, y + sale, z + 0.5, mx, my, mz, 4);
            rama(L, e, mx, my, mz, ex, ey, ez, 3);
            for (int k = 0; k < 3; k++) {
                double b2 = a + (k - 1) * 0.8;
                double fx = ex + Math.cos(b2) * 3, fz = ez + Math.sin(b2) * 3, fy = ey + 1.5 + r.nextDouble() * 2.5;
                rama(L, e, ex, ey, ez, fx, fy, fz, 2);
                copa(L, e, r, fx, fy + 1.5, fz, 4.5 + r.nextDouble() * 1.5, 4 + r.nextDouble(), 4.5 + r.nextDouble() * 1.5);
            }
            copa(L, e, r, ex, ey + 2.5, ez, 6 + r.nextDouble() * 1.5, 5 + r.nextDouble(), 6 + r.nextDouble() * 1.5);
            // una masa a medio camino, que rellena la copa por dentro
            copa(L, e, r, (mx + ex) / 2, (my + ey) / 2 + 3, (mz + ez) / 2, 5, 4, 5);
        }
        rama(L, e, x + 0.5, y + fuste, z + 0.5, x + 0.5, y + alto - 9, z + 0.5, 4);
        double arriba = Math.min(11, radio * 0.75);
        copa(L, e, r, x + 0.5, y + alto - 6, z + 0.5, arriba, 7, arriba);
        colgantes(L, e, r, x, y + alto - 6, z, (int) radio + 4, 40, 10);
    }

    /** Una seta gigante: pie y sombrero en cupula con las laminas debajo. */
    static void seta(Lienzo L, SplittableRandom r, int x, int y, int z, int alto) {
        BlockState pie = b("pie_seta"), som = b("sombrero_seta"), lam = b("laminas_seta");
        for (int dy = 0; dy < alto; dy++) L.pon(x, y + dy, z, pie, 2);
        int rr = 3 + alto / 4;
        for (int dx = -rr; dx <= rr; dx++)
            for (int dz = -rr; dz <= rr; dz++) {
                double d = Math.sqrt(dx * dx + dz * dz) / rr;
                if (d > 1.05) continue;
                int sube = (int) Math.round((1 - d * d) * rr * 0.55);
                for (int k = 0; k <= sube; k++) L.pon(x + dx, y + alto + k, z + dz, som, 2);
                if (d > 0.25) L.pon(x + dx, y + alto - 1, z + dz, d > 0.92 ? som : lam, 0);
            }
    }

    // ------------------------------------------------------------------ lo de cada region

    /** Lo que crece en cada region: arboles (y su tamano), plantas y cuantos. */
    private static String[] plantas(int region) {
        switch (DatosContinente.REGIONES[region].id()) {
            case "prados": return new String[]{"hierba_alta_verde", "hierba_alta_verde", "hierba_alta_verde", "flores_prado", "trebol", "espigas", "hierba_alta_palida"};
            case "hondaraiz": return new String[]{"helecho", "helecho", "hierba_alta_verde", "hongos_rojos", "hongos_palidos", "helecho"};
            case "ecos": return new String[]{"hierba_alta_palida", "hierba_alta_palida", "hierba_alta_marchita", "flores_ceniza"};
            case "aurelia": return new String[]{"hierba_alta_verde", "hierba_alta_verde", "flores_azules", "trebol"};
            case "sauceluto": return new String[]{"hierba_alta_verde", "hierba_alta_verde", "helecho", "flores_azules"};
            case "cefiro": return new String[]{"hierba_costa", "hierba_costa", "hierba_alta_palida"};
            case "altiplano": return new String[]{"hierba_alta_dorada", "hierba_alta_dorada", "hierba_alta_dorada", "flores_oro", "espigas"};
            case "corazon": return new String[]{"hierba_alta_dorada", "flores_oro", "flores_oro"};
            case "lithar": return new String[]{"hierba_alta_palida", "matorral_seco"};
            case "fragua": return new String[]{"flores_ceniza"};
            // (parte 10i: en el Yermo de Arena solo hay hierba en el oasis: lo de un oasis)
            case "yermo": return new String[]{"hierba_alta_verde", "hierba_alta_verde", "helecho", "flores_prado", "juncos",
                    "hierba_alta_palida"};
            case "ferrogris": return new String[]{"hierba_alta_marchita", "arbusto_tundra", "matorral_seco"};
            case "cumbres": return new String[]{"arbusto_tundra", "hierba_alta_marchita"};
            case "escarcha": return new String[]{"arbusto_tundra", "flores_azules"};
            case "paramo": return new String[]{"hierba_alta_roja", "hierba_alta_roja", "flores_sangre", "hongos_carmesi"};
            // (parte 10o) la Ciudad Portuaria: los campos y los prados de detras
            case "puerto": return new String[]{"hierba_alta_verde", "hierba_alta_verde", "flores_prado", "trebol", "espigas",
                    "flores_azules"};
            case "vael": return new String[]{"hierba_alta_penumbra", "helecho_penumbra", "hongos_luz", "flores_luna"};
            case "cienaga": return new String[]{"juncos", "hongos_cienaga", "hierba_alta_verde"};
            case "brezales": return new String[]{"brezo", "brezo", "aulaga", "espino", "hierba_alta_marchita"};
            default: return new String[]{"hierba_alta_verde"};
        }
    }

    /** Lo que crece en lo alto del muro y de los pilares de la Cienaga de Morvos (parte 10n): helechos, hierba y alguna flor que reluce. */
    private static final String[] EN_LO_ALTO = {"helecho", "hierba_alta_verde", "helecho", "hierba_alta_verde", "helecho",
            "hierba_alta_verde", "flores_luna"};

    /** Lo que crece en el suelo encharcado de la cienaga (parte 9k): juncos y eneas, con los pies en la lamina de agua. */
    private static final String[] EN_EL_AGUA = {"juncos", "juncos", "eneas", "eneas", "juncos", "hierba_alta_verde"};

    /** Lo que crece en los claros de Hondaraiz y Vael (parte 9k): hierba y flores. */
    private static String[] claro(int region) {
        if (DatosContinente.REGIONES[region].id().equals("vael"))
            return new String[]{"flores_luna", "flores_luna", "hierba_alta_penumbra", "hierba_alta_penumbra", "hongos_luz"};
        return new String[]{"flores_prado", "flores_prado", "trebol", "hierba_alta_verde", "hierba_alta_verde", "espigas", "helecho"};
    }

    private static double plantasDensidad(int region) {
        switch (DatosContinente.REGIONES[region].id()) {
            case "prados", "altiplano", "paramo", "brezales", "corazon": return 0.30;
            case "hondaraiz", "vael", "sauceluto", "aurelia": return 0.22;
            case "ecos", "cefiro", "cienaga", "puerto", "ferrogris": return 0.12;
            case "lithar", "escarcha", "cumbres": return 0.06;
            case "yermo": return 0.34;
            default: return 0.02;
        }
    }

    /** El chunk (cx, cz): sus arboles y sus plantas. */
    public static void decorar(WorldGenLevel nivel, ChunkAccess chunk) {
        int cx = chunk.getPos().x, cz = chunk.getPos().z;
        // las obras hechas a mano (fase 3) ponen su propia vegetacion: en ellas y alrededor (las copas), nada
        if (Estructuras.ocupa(cx * 16 + 8, cz * 16 + 8, 24)) return;
        Terreno T = Terreno.get();
        Terreno.Columna[] cols = new Terreno.Columna[256];
        T.chunk(cx, cz, cols);
        SplittableRandom r = new SplittableRandom(cx * 341873128712L + cz * 132897987541L + 0x5EEDL);
        Lienzo L = new Lienzo(nivel, cx, cz);
        Ruido claros = CLAROS;
        // 1) los arboles: unas cuantas tiradas por chunk segun cuanto bosque haya (con claros)
        Terreno.Columna centro = cols[8 + 16 * 8];
        int regionC = centro.region;
        String idC = DatosContinente.REGIONES[regionC].id();
        // el gigante de Hondaraiz: uno cada 3 x 3 chunks, en el centro del de en medio
        if (idC.equals("hondaraiz") && Math.floorMod(cx, 3) == 1 && Math.floorMod(cz, 3) == 1 && r.nextDouble() < Lejanos.GIGANTES) {
            int lx = 6 + r.nextInt(4), lz = 6 + r.nextInt(4);
            Terreno.Columna c = cols[lx + 16 * lz];
            if (sirve(c, 0.5) && !ArbolesAureos.get().cerca(cx * 16 + lx, cz * 16 + lz, 30))
                gigante(L, ANCIANO, r, cx * 16 + lx, c.yTop + 1, cz * 16 + lz, 60 + r.nextInt(36) + Lejanos.MAS_ALTO);
        }
        double bosque = centro.bosque * (0.35 + 0.65 * Terreno.suave(-0.35, 0.25, claros.fbm(cx * 16, cz * 16, 260, 2)));
        // (parte 10c: hacia abajo con una tirada de 0 a 1, asi salen de media bosque * 7, como en la lejania: con pocos
        // arboles, el redondeo de antes ponia casi uno en cada chunk)
        int tiradas = (int) Math.floor(bosque * 7 + r.nextDouble());
        for (int i = 0; i < tiradas; i++) {
            int lx = 1 + r.nextInt(14), lz = 1 + r.nextInt(14);
            Terreno.Columna c = cols[lx + 16 * lz];
            // (parte 10n) en el muro y en los pilares de la Cienaga de Morvos, los suyos (abajo)
            if (c.morvos != 0) continue;
            // (parte 10o) en la Ciudad Portuaria, solo en lo alto (la tira, las gradas y los fondos son para las calles y las
            // casas; en las repisas de los acantilados, los suyos: abajo)
            if (c.puerto != Puerto.NADA && c.puerto != Puerto.P_ALTO) continue;
            // (parte 10z) en los campos, solo en los prados (los olivos, los frutales y los robles de los linderos, abajo)
            if (c.campo != Campos.NADA && c.campo != Campos.PRADO) continue;
            boolean charca = charca(c);
            if (!sirve(c, 0.7) && !charca) continue;
            int x = cx * 16 + lx, z = cz * 16 + lz, y = c.yTop + 1;
            // los claros pequenos de Hondaraiz y Vael (parte 9k): sin arboles
            if (Terreno.claro(x, z, c.region)) continue;
            if (!charca && (!L.aire(x, y, z) || !L.aire(x, y + 1, z))) continue;
            // (parte 10l) ni dentro ni junto a los arboles aureos pequenos
            if (ArbolesAureos.get().cerca(x, z, 6)) continue;
            // (parte 11f) ni junto a la muralla de la Ciudad Portuaria (ni a sus torres)
            if (MuroRegion.get().cerca(x, z, 22)) continue;
            arbol(L, r, c, x, y, z);
        }
        // las setas gigantes de la cienaga (y alguna en Vael; en la cienaga, de 0,12 a 0,02 en la parte 10c: muy pocos arboles)
        if ((idC.equals("cienaga") || idC.equals("vael")) && r.nextDouble() < (idC.equals("cienaga") ? 0.02 : 0.05)) {
            int lx = 3 + r.nextInt(10), lz = 3 + r.nextInt(10);
            Terreno.Columna c = cols[lx + 16 * lz];
            if (sirve(c, 0.5) && !ArbolesAureos.get().cerca(cx * 16 + lx, cz * 16 + lz, 10))
                seta(L, r, cx * 16 + lx, c.yTop + 1, cz * 16 + lz, 6 + r.nextInt(9));
        }
        // 1b) los campos de la Ciudad Portuaria (parte 10z): las cercas, lo que crece, los olivos y frutales y los almiares
        campos(L, r, cols, cx, cz);
        // 2) las plantas y lo que flota en el agua
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4);
            if (c.agua > c.yTop + 1) {
                int prof = c.agua - c.yTop - 1;
                if (c.helada || c.bioma == Terreno.BIOMA_MAR || c.cauce && !DatosContinente.REGIONES[c.region].id().equals("cienaga")
                        || prof > 4) continue;
                String id = DatosContinente.REGIONES[c.region].id();
                double p = id.equals("sauceluto") || id.equals("aurelia") || id.equals("hondaraiz") ? 0.05 : 0.0;
                // (el oasis del Yermo de Arena, parte 10i: "estilo pantano", con nenufares y lenteja de agua)
                if (c.oasis == 2) p = prof <= 2 ? 0.14 : 0.06;
                // la cienaga (parte 9k): en los lagos y en el rio, cerca de la orilla (no en el mar de la marisma); en los charcos
                // (parte 10c), solo alguna lenteja de agua: el agua limpia refleja el cielo
                if (id.equals("cienaga"))
                    p = c.charco ? 0.03 : c.cauce ? (prof <= 2 ? 0.12 : 0) : (c.nivelAgua0 > Terreno.MAR ? 0.16 : 0);
                if (p > 0 && r.nextDouble() < p && L.aire(x, c.agua, z)) {
                    double u = r.nextDouble();
                    String f = id.equals("cienaga") && (u < 0.55 || c.charco) ? "lenteja_agua" : (u < 0.85 ? "nenufares" : "nenufares_flor");
                    L.pon(x, c.agua, z, b(f), 0);
                }
                continue;
            }
            if (c.encima != Terreno.AIRE || c.grietaBaja) continue;
            // el pantano de sangre (parte 10j): juncos y eneas en la orilla y en los islotes de barro y lodo, y algun hongo carmesi
            if (c.sangreQ < 1.15 && c.orilla && (c.arriba == Terreno.BARRO || c.arriba == Terreno.LODO)) {
                if (r.nextDouble() < 0.22 && L.aire(x, c.yTop + 1, z))
                    L.pon(x, c.yTop + 1, z, b(r.nextDouble() < 0.15 ? "hongos_carmesi" : (r.nextDouble() < 0.5 ? "juncos" : "eneas")), 0);
                continue;
            }
            boolean agua = Terreno.encharcado(c.arriba);
            if (!agua && !hierba(c.arriba)) continue;
            // los claros con flores son los de Hondaraiz y Vael (las lagunas de la cienaga llevan lo de siempre)
            boolean claro = !agua && Terreno.claro(x, z, c.region) && !DatosContinente.REGIONES[c.region].id().equals("cienaga");
            double p = agua ? 0.07 : claro ? 0.42 : plantasDensidad(c.region) * (0.6 + 0.8 * Terreno.suave(-0.5, 0.5, PARCHES.fbm(x, z, 40, 2)));
            // la orilla mojada de los charcos de la cienaga (parte 10c): juncos y eneas
            if (c.orilla && DatosContinente.REGIONES[c.region].id().equals("cienaga")) p = 0.28;
            // (parte 10n) en lo alto del muro y de los pilares, mas
            if (c.morvos != 0) p = c.repisa ? 0.3 : 0.22;
            if (r.nextDouble() >= p) continue;
            int y = c.yTop + 1;
            if (!L.aire(x, y, z)) continue;
            // (parte 11f) nada en el aire (donde una obra ha quitado el suelo: las rampas de las puertas de la muralla)
            if (L.aire(x, y - 1, z)) continue;
            String[] ps = agua ? EN_EL_AGUA : claro ? claro(c.region) : c.morvos != 0 ? EN_LO_ALTO : plantas(c.region);
            // las orillas: juncos y eneas
            String id = c.orilla && r.nextDouble() < 0.6 ? (r.nextDouble() < 0.5 ? "juncos" : "eneas") : ps[r.nextInt(ps.length)];
            // (parte 10n, respuesta 18: "un poco") en el suelo de la cienaga, algun hongo que reluce de noche
            if (c.morvos == 0 && !c.orilla && !agua && DatosContinente.REGIONES[c.region].id().equals("cienaga") && r.nextDouble() < 0.05)
                id = "hongos_luz";
            L.pon(x, y, z, b(id), 0);
        }
        // 3) las cuevas de las Simas (parte 9f)
        simas(L, r, cols, cx, cz);
        // 3b) la Cienaga de Morvos amurallada (parte 10n): pinos arriba, lianas en las paredes y lo de los tuneles
        morvos(L, r, cols, cx, cz);
        // 3c) la Ciudad Portuaria (parte 10o): hiedra y lianas por los acantilados y arbustos en sus repisas
        puerto(L, r, cols, cx, cz);
        // 4) las palmeras del oasis del Yermo de Arena (parte 10i): las del pie en este chunk
        if (Math.abs(cx * 16 + 8 - Terreno.OASIS_X) < 120 && Math.abs(cz * 16 + 8 - Terreno.OASIS_Z) < 120)
            for (double[] pa : T.palmeras()) {
                int x = (int) pa[0], z = (int) pa[1];
                if (Math.floorDiv(x, 16) != cx || Math.floorDiv(z, 16) != cz) continue;
                Terreno.Columna c = cols[(x & 15) + 16 * (z & 15)];
                if (c.agua > c.yTop + 1) continue;
                palmera(L, new SplittableRandom((long) pa[5]), x, c.yTop + 1, z, (int) pa[2], pa[3], pa[4]);
            }
        // 5) la muralla de la Ciudad Portuaria (parte 11f): sus escaleras y sus barrotes, unidos con lo de al lado
        muro(L, cols, cx, cz);
        L.unir();
    }

    /**
     * La muralla de la Ciudad Portuaria (parte 11f; la pone el generador del terreno, {@link MuroRegion}): sus escaleras (el
     * adarve, el talud, los tejados conicos, las rampas de las puertas) y sus barrotes (saeteras, rastrillos, la reja del rio),
     * unidos con lo de al lado como los deja el juego al ponerlos (el generador los pone tal cual: rectos y sueltos).
     */
    private static void muro(Lienzo L, Terreno.Columna[] cols, int cx, int cz) {
        MuroRegion M = MuroRegion.get();
        if (!M.toca(cx, cz)) return;
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4);
            if (!M.cerca(x + 0.5, z + 0.5, MuroRegion.R + 2)) continue;
            int y0 = Math.max(L.n.getMinBuildHeight() + 1, c.yTop - 4), y1 = Math.min(L.n.getMaxBuildHeight() - 2, c.yTop + 115);
            for (int y = y0; y <= y1; y++) {
                q.set(x, y, z);
                BlockState s = L.n.getBlockState(q);
                if (s.getBlock() instanceof net.minecraft.world.level.block.StairBlock
                        || s.getBlock() instanceof net.minecraft.world.level.block.IronBarsBlock) {
                    BlockState u = Block.updateFromNeighbourShapes(s, L.n, q);
                    if (u != s) L.n.setBlock(q, u, 2);
                }
            }
        }
    }

    /**
     * Los campos de la Ciudad Portuaria (parte 10z; {@link Campos}, que el terreno ya ha mirado en cada columna): en los linderos
     * la cerca de la parcela (un muro de piedra seca, un seto de una o dos de alto o una valla; la cancela donde toca y, en
     * algunas esquinas, un roble en lugar de la cerca) y dentro lo de cada cultivo: trigo con amapolas, cebada, lino en flor,
     * flores doradas, las hileras de la huerta, las vinas en espaldera (postes cada 5, el alambre de cuerda y las cepas), las
     * malas hierbas del barbecho, los olivos y los frutales en marco real y un almiar en medio de los prados. Al final, los muros,
     * las vallas y las cancelas se unen con lo de al lado (tambien con lo de los chunks de al lado: se vuelven a mirar).
     */
    private static void campos(Lienzo L, SplittableRandom r, Terreno.Columna[] cols, int cx, int cz) {
        List<BlockPos> cercas = null;
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            if (c.campo == Campos.NADA || c.agua > c.yTop + 1 || c.encima != Terreno.AIRE) continue;
            int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4), y = c.yTop + 1;
            if (!L.aire(x, y, z)) continue;
            if (c.lindero != Campos.DENTRO) {
                // un roble en algunas esquinas, en la linea de la cerca
                if (c.lindero == Campos.LINDERO && c.campoEsquina < 2.2 && Terreno.azar(x, 40, z, 13) < 0.3
                        && !ArbolesAureos.get().cerca(x, z, 8)) {
                    redondo(L, ROBLE, r, x, y, z, 9 + r.nextInt(6) + Lejanos.MAS_ALTO, 1.0, 1.0);
                    continue;
                }
                BlockState s;
                if (c.lindero == Campos.CANCELA)
                    s = b("madera_roble_cancela").setValue(FenceGateBlock.FACING, c.muroEnZ ? Direction.EAST : Direction.NORTH);
                else if (c.cerca == Campos.MURO) s = b("piedra_rio_muro");
                else if (c.cerca == Campos.VALLA) s = b("madera_roble_valla");
                else s = b("hojas_roble");
                if (L.pon(x, y, z, s, 0)) {
                    if (c.cerca == Campos.SETO && c.lindero == Campos.LINDERO) {
                        if (Terreno.azar(x, 41, z, 13) < 0.55) L.pon(x, y + 1, z, b("hojas_roble"), 0);
                    } else {
                        if (cercas == null) cercas = new ArrayList<>();
                        cercas.add(new BlockPos(x, y, z));
                    }
                }
                continue;
            }
            int fila = c.filasX ? Math.floorMod(z, 60) : Math.floorMod(x, 60);
            int largo = c.filasX ? x : z;
            double u = r.nextDouble();
            String id = null;
            switch (c.campo) {
                case Campos.TRIGO -> id = u < 0.93 ? "espigas" : (u < 0.965 ? "flores_sangre" : "flores_prado");
                case Campos.CEBADA -> id = u < 0.92 ? "hierba_alta_dorada" : null;
                case Campos.LINO -> id = u < 0.84 ? "flores_azules" : (u < 0.9 ? "hierba_alta_verde" : null);
                case Campos.FLORES -> id = u < 0.8 ? "flores_oro" : (u < 0.9 ? "hierba_alta_verde" : null);
                case Campos.HUERTA -> {
                    if (fila % 4 != 3 && u < 0.88) id = new String[]{"trebol", "helecho", "espigas", "trebol"}[(fila / 4) % 4];
                }
                case Campos.BARBECHO -> {
                    if (u < 0.12) id = u < 0.05 ? "hierba_alta_marchita" : (u < 0.09 ? "cardo" : "flores_prado");
                }
                case Campos.VINA -> {
                    if (fila % 3 == 1) {
                        if (Math.floorMod(largo, 5) == 0) {
                            if (L.pon(x, y, z, b("madera_roble_valla"), 0)) {
                                L.pon(x, y + 1, z, b("madera_roble_valla"), 0);
                                if (cercas == null) cercas = new ArrayList<>();
                                cercas.add(new BlockPos(x, y, z));
                                cercas.add(new BlockPos(x, y + 1, z));
                            }
                        } else {
                            L.pon(x, y, z, b(u < 0.75 ? "racimo_roble" : "hojas_roble"), 0);
                            L.pon(x, y + 1, z, b("cuerda_tendida").setValue(RotatedPillarBlock.AXIS,
                                    c.filasX ? Direction.Axis.X : Direction.Axis.Z), 0);
                        }
                    }
                }
                case Campos.OLIVAR, Campos.FRUTALES -> {
                    int paso = c.campo == Campos.OLIVAR ? 7 : 6;
                    if (Math.floorMod(x, paso) == 3 && Math.floorMod(z, paso) == 3 && c.campoBorde > 4.5) {
                        if (c.campo == Campos.OLIVAR) olivo(L, r, x, y, z);
                        else frutal(L, r, x, y, z);
                    }
                }
                case Campos.BOSQUE -> {
                    // los bosquetes: robles y algun fresno bastante juntos (no junto a la cerca)
                    if (Terreno.azar(x, 43, z, 13) < 0.024 && c.campoBorde > 3.5 && !ArbolesAureos.get().cerca(x, z, 8))
                        redondo(L, Terreno.azar(x, 44, z, 13) < 0.75 ? ROBLE : FRESNO, r, x, y, z, 9 + r.nextInt(7) + Lejanos.MAS_ALTO,
                                1.0, 1.0);
                    else if (u < 0.05) id = u < 0.025 ? "helecho" : "flores_prado";
                }
                case Campos.PRADO -> {
                    // un almiar en medio de cada prado (en su semilla) y, a veces, otro
                    if ((int) Math.floor(c.campoSx) == x && (int) Math.floor(c.campoSz) == z && Terreno.azar(x, 42, z, 13) < 0.7)
                        almiar(L, x, y, z);
                }
                default -> { }
            }
            if (id != null) L.pon(x, y, z, b(id), 0);
        }
        // los muros, las vallas y las cancelas, unidos con lo de al lado (y lo de al lado con ellos)
        if (cercas != null) {
            BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
            for (BlockPos p : cercas)
                for (int d = -1; d < 4; d++) {
                    if (d < 0) q.set(p);
                    else q.set(p.getX() + (d == 0 ? 1 : d == 1 ? -1 : 0), p.getY(), p.getZ() + (d == 2 ? 1 : d == 3 ? -1 : 0));
                    if (!L.dentro(q.getX(), q.getY(), q.getZ())) continue;
                    BlockState s = L.n.getBlockState(q);
                    if (s.getBlock() instanceof WallBlock || s.getBlock() instanceof FenceBlock || s.getBlock() instanceof FenceGateBlock) {
                        BlockState u = Block.updateFromNeighbourShapes(s, L.n, q);
                        if (u != s) L.n.setBlock(q, u, 2);
                    }
                }
        }
    }

    /** Un olivo: el tronco corto y torcido de fresno y la copa ancha y gris verdosa de hojas de sauce. */
    private static void olivo(Lienzo L, SplittableRandom r, int x, int y, int z) {
        L.pon(x, y, z, tronco(FRESNO, Direction.Axis.Y), 2);
        int dx = r.nextInt(3) - 1, dz = r.nextInt(3) - 1;
        L.pon(x + dx, y + 1, z + dz, tronco(FRESNO, Direction.Axis.Y), 2);
        L.pon(x, y + 1, z, tronco(FRESNO, Direction.Axis.Y), 2);
        double cxx = x + dx * 0.5, czz = z + dz * 0.5;
        for (int ax = -3; ax <= 3; ax++)
            for (int ay = 0; ay <= 2; ay++)
                for (int az = -3; az <= 3; az++) {
                    double d = Math.sqrt(Math.pow(x + ax - cxx, 2) + Math.pow((ay - 0.6) * 1.7, 2) + Math.pow(z + az - czz, 2))
                            + 0.6 * (Terreno.azar(x + ax, y + ay, z + az, 14) - 0.5);
                    if (d <= 2.5) L.pon(x + ax, y + 2 + ay, z + az, b("hojas_sauce"), 0);
                    else if (d <= 3.1 && r.nextDouble() < 0.35) L.pon(x + ax, y + 2 + ay, z + az, b("racimo_sauce"), 0);
                }
    }

    /** Un manzano: el tronco corto, la copa redonda de hojas de roble y racimos alrededor. */
    private static void frutal(Lienzo L, SplittableRandom r, int x, int y, int z) {
        int alto = 2 + r.nextInt(2);
        for (int dy = 0; dy < alto; dy++) L.pon(x, y + dy, z, tronco(ROBLE, Direction.Axis.Y), 2);
        int yc = y + alto;
        for (int dx = -3; dx <= 3; dx++)
            for (int dy = -1; dy <= 2; dy++)
                for (int dz = -3; dz <= 3; dz++) {
                    double d = Math.sqrt(dx * dx + Math.pow(dy * 1.35, 2) + dz * dz) + 0.5 * (Terreno.azar(x + dx, yc + dy, z + dz, 15) - 0.5);
                    if (d <= 2.3) L.pon(x + dx, yc + dy, z + dz, b("hojas_roble"), 0);
                    else if (d <= 3.0 && dy >= 0 && r.nextDouble() < 0.4) L.pon(x + dx, yc + dy, z + dz, b("racimo_roble"), 0);
                }
    }

    /** Un almiar: fardos de paja en cono, con el palo en medio. */
    private static void almiar(Lienzo L, int x, int y, int z) {
        BlockState f = b("fardo_paja").setValue(RotatedPillarBlock.AXIS, Direction.Axis.Y);
        double[] rad = {1.6, 1.2, 0.6};
        for (int dy = 0; dy < 3; dy++)
            for (int dx = -2; dx <= 2; dx++)
                for (int dz = -2; dz <= 2; dz++)
                    if (Math.hypot(dx, dz) <= rad[dy]) L.pon(x + dx, y + dy, z + dz, f, 0);
        L.pon(x, y + 3, z, b("madera_roble_valla"), 0);
    }

    /**
     * Lo de las cuevas de las Simas (parte 9f): en el techo, el cielo falso (raices que relucen, estalactitas y racimos de
     * cristal que cuelgan; las vetas de cristal ya son del terreno) y en el suelo hongos que relucen, cristales, helechos y,
     * de vez en cuando, una seta gigante en las salas altas.
     */
    private static void simas(Lienzo L, SplittableRandom r, Terreno.Columna[] cols, int cx, int cz) {
        String[] cristales = {"cristal_azul", "cristal_violeta", "cristal_azul", "cristal_blanco"};
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            if (c.cuevaSuelo == Simas.SIN) continue;
            int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4);
            // el techo
            int yt = c.cuevaTecho - 1;
            double u = r.nextDouble();
            if (yt > c.cuevaSuelo + 3 && L.aire(x, yt, z)) {
                if (u < 0.035) colgar(L, x, yt, z, b("raices_luz"), 1 + r.nextInt(4));
                else if (u < 0.07) colgar(L, x, yt, z, b("estalactitas"), 1 + r.nextInt(3));
                else if (u < 0.088) {
                    BlockState cr = b(cristales[r.nextInt(cristales.length)]);
                    if (cr.hasProperty(BlockStateProperties.FACING)) cr = cr.setValue(BlockStateProperties.FACING, Direction.DOWN);
                    L.pon(x, yt, z, cr, 0);
                } else if (u < 0.1) colgar(L, x, yt, z, b("raices_colgantes"), 2 + r.nextInt(5));
            }
            // el suelo (si no hay agua encima)
            int ys = c.cuevaSuelo + 1;
            if (c.cuevaAgua > ys || !L.aire(x, ys, z)) continue;
            double v = r.nextDouble();
            if (v < 0.0006 && c.cuevaTecho - c.cuevaSuelo > 24) seta(L, r, x, ys, z, 8 + r.nextInt(10));
            else if (v < 0.055) L.pon(x, ys, z, b("hongos_luz"), 0);
            else if (v < 0.07) L.pon(x, ys, z, b("helecho_penumbra"), 0);
            else if (v < 0.082) {
                BlockState cr = b(cristales[r.nextInt(cristales.length)]);
                if (cr.hasProperty(BlockStateProperties.FACING)) cr = cr.setValue(BlockStateProperties.FACING, Direction.UP);
                L.pon(x, ys, z, cr, 0);
            }
        }
    }

    private static final int[][] LADOS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /**
     * La Cienaga de Morvos amurallada (parte 10n; respuestas 11 y 16: "cascadas, vegetacion y lianas" en el muro y "arboles
     * arriba, lianas que cuelgan" en los pilares): pinos en lo alto del muro y de los pilares (un bosque, como en las agujas de
     * Zhangjiajie) y alguno pequeno en las repisas; lianas que cuelgan de lo alto de las paredes y de las repisas; y en los
     * tuneles, raices que relucen colgando del techo y hongos que relucen en el suelo.
     */
    private static void morvos(Lienzo L, SplittableRandom r, Terreno.Columna[] cols, int cx, int cz) {
        int altos = 0, repisas = 0;
        boolean algo = false;
        for (Terreno.Columna c : cols) {
            if (c.morvos != 0 || c.tunelSuelo != Simas.SIN) algo = true;
            if (c.morvos != 1 && c.morvos != 2) continue;
            if (c.repisa) repisas++;
            else if (alto(c)) altos++;
        }
        if (!algo) return;
        // los pinos
        int tiradas = (int) Math.floor(altos / 256.0 * 0.45 * 7 + r.nextDouble()) + (int) Math.floor(repisas / 256.0 * 2.2 + r.nextDouble());
        for (int i = 0; i < tiradas; i++) {
            for (int intento = 0; intento < 10; intento++) {
                int lx = 1 + r.nextInt(14), lz = 1 + r.nextInt(14);
                Terreno.Columna c = cols[lx + 16 * lz];
                if (c.morvos != 1 && c.morvos != 2 || !c.repisa && !alto(c)) continue;
                if (c.agua > c.yTop + 1 || c.cae != Simas.SIN) continue;
                int x = cx * 16 + lx, z = cz * 16 + lz, y = c.yTop + 1;
                if (!L.aire(x, y, z) || !L.aire(x, y + 1, z)) continue;
                pino(L, PINO, r, x, y, z, c.repisa ? 4 + r.nextInt(4) : 7 + r.nextInt(9) + Lejanos.MAS_ALTO);
                break;
            }
        }
        // las lianas: de lo alto de cada pared hacia abajo, pegadas a ella
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            int lx = k & 15, lz = k >> 4;
            for (int[] d : LADOS) {
                int nx = lx + d[0], nz = lz + d[1];
                if (nx < 0 || nx > 15 || nz < 0 || nz > 15) continue;
                Terreno.Columna n = cols[nx + 16 * nz];
                if (n.morvos != 1 && n.morvos != 2 || n.yTop - c.yTop < 10 || r.nextDouble() >= 0.045) continue;
                BlockState liana = b(r.nextDouble() < 0.85 ? "liana" : "liana_seca")
                        .setValue(VineBlock.getPropertyForFace(Direction.fromDelta(d[0], 0, d[1])), true);
                int x = cx * 16 + lx, z = cz * 16 + lz;
                int y0 = n.yTop - r.nextInt(3), largo = 6 + r.nextInt(r.nextDouble() < 0.3 ? 40 : 18);
                for (int y = y0; y > Math.max(c.yTop, y0 - largo); y--) {
                    if (!L.aire(x, y, z)) break;
                    L.pon(x, y, z, liana, 0);
                }
                break;
            }
        }
        // los tuneles
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            if (c.tunelSuelo == Simas.SIN) continue;
            int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4);
            double u = r.nextDouble();
            if (u < 0.05) colgar(L, x, c.tunelTecho - 1, z, b("raices_luz"), 1 + r.nextInt(3));
            else if (u < 0.08 && L.aire(x, c.tunelSuelo + 1, z)) L.pon(x, c.tunelSuelo + 1, z, b("hongos_luz"), 0);
        }
    }

    /**
     * Los acantilados de la Ciudad Portuaria (parte 10o; como el de la imagen: "verde"): hiedra y lianas que cuelgan de lo alto
     * de cada pared y de sus repisas (mas en las del puerto) y, en las repisas, matas, helechos y algun arbolito.
     */
    private static void puerto(Lienzo L, SplittableRandom r, Terreno.Columna[] cols, int cx, int cz) {
        boolean algo = false;
        for (Terreno.Columna c : cols) if (c.puerto == Puerto.P_PARED || c.puerto == Puerto.P_ALTO || c.puerto == Puerto.P_GRADA) {
            algo = true;
            break;
        }
        if (!algo) return;
        for (int k = 0; k < 256; k++) {
            Terreno.Columna c = cols[k];
            int lx = k & 15, lz = k >> 4;
            int x = cx * 16 + lx, z = cz * 16 + lz;
            // en las repisas: matas, helechos y algun arbolito
            if (c.puerto == Puerto.P_PARED && c.repisa && c.agua <= c.yTop + 1 && c.cae == Simas.SIN) {
                double u = r.nextDouble();
                int y = c.yTop + 1;
                if (L.aire(x, y, z)) {
                    if (u < 0.012 && L.aire(x, y + 1, z)) redondo(L, ROBLE, r, x, y, z, 4 + r.nextInt(3), 0.8, 0.9);
                    else if (u < 0.3) L.pon(x, y, z, b(u < 0.1 ? "helecho" : u < 0.2 ? "hierba_alta_verde" : "matorral_seco"), 0);
                }
            }
            // la hiedra y las lianas: de lo alto de la pared de al lado hacia abajo, pegadas a ella
            for (int[] d : LADOS) {
                int nx = lx + d[0], nz = lz + d[1];
                if (nx < 0 || nx > 15 || nz < 0 || nz > 15) continue;
                Terreno.Columna n = cols[nx + 16 * nz];
                if (n.puerto != Puerto.P_PARED && n.puerto != Puerto.P_ALTO && n.puerto != Puerto.P_GRADA) continue;
                int alto = n.yTop - c.yTop;
                if (alto < 8 || n.cae != Simas.SIN || n.fuente != Simas.SIN || c.cae != Simas.SIN) continue;
                // (en las paredes del puerto y del astillero, mas: el acantilado verde de la imagen)
                double p = c.puerto == Puerto.P_TIRA || c.puerto == Puerto.P_GRADA ? 0.09 : 0.05;
                if (r.nextDouble() >= p) continue;
                boolean hiedra = r.nextDouble() < 0.6;
                BlockState planta = b(hiedra ? "hiedra" : (r.nextDouble() < 0.9 ? "liana" : "liana_seca"))
                        .setValue(VineBlock.getPropertyForFace(Direction.fromDelta(d[0], 0, d[1])), true);
                int y0 = n.yTop - r.nextInt(3), largo = 5 + r.nextInt(r.nextDouble() < 0.3 ? 45 : 16);
                for (int y = y0; y > Math.max(c.yTop, y0 - largo); y--) {
                    if (!L.aire(x, y, z)) break;
                    L.pon(x, y, z, planta, 0);
                }
                break;
            }
        }
    }

    /** Si la columna es de lo alto del muro o de un pilar (ahi crece un bosque de pinos). */
    private static boolean alto(Terreno.Columna c) {
        return c.yTop > Terreno.MAR + 24 && c.pendiente < 0.8 && (hierba(c.arriba) || c.arriba == Terreno.TIERRA)
                && c.agua <= c.yTop + 1;
    }

    /** Algo que cuelga del techo (raices, estalactitas): hacia abajo mientras haya aire, la punta en el ultimo. */
    private static void colgar(Lienzo L, int x, int y, int z, BlockState s, int largo) {
        for (int k = 0; k < largo; k++) {
            boolean ultimo = k == largo - 1 || !L.aire(x, y - k - 1, z);
            if (!L.aire(x, y - k, z)) break;
            L.pon(x, y - k, z, s.hasProperty(Colgante.PUNTA) ? s.setValue(Colgante.PUNTA, ultimo) : s, 0);
            if (ultimo) break;
        }
    }

    private static final Ruido CLAROS = new Ruido(9201), PARCHES = new Ruido(9202);

    /**
     * Una palmera datilera (parte 10i, el oasis del Yermo de Arena: "altas e inclinadas"): el tronco que se curva hacia un lado
     * (cada vez mas arriba: lo que se inclina, en lo alto, y hacia donde), la copa de frondas largas que salen hacia arriba y
     * caen en arco, y debajo de la copa unos racimos de datiles.
     */
    static void palmera(Lienzo L, SplittableRandom r, int x, int y, int z, int alto, double inclina, double hacia) {
        BlockState tronco = b("tronco_palmera"), hojas = b("hojas_palmera"), datiles = b("datiles");
        double ox = Math.cos(hacia), oz = Math.sin(hacia);
        int px = x, pz = z;
        for (int i = 0; i < alto; i++) {
            double t = (double) i / alto, d = inclina * Math.pow(t, 1.7);
            int nx = x + (int) Math.round(ox * d), nz = z + (int) Math.round(oz * d);
            // donde el tronco se mueve de lado, un bloque mas debajo (que no quede suelto en diagonal)
            if (i > 0 && (nx != px || nz != pz)) L.pon(nx, y + i - 1, nz, tronco, 2);
            L.pon(nx, y + i, nz, tronco, 2);
            px = nx;
            pz = nz;
        }
        int cy = y + alto;
        L.pon(px, cy, pz, hojas, 1);
        int frondas = 10 + r.nextInt(4);
        for (int k = 0; k < frondas; k++) {
            double a = 2 * Math.PI * (k + 0.35 * r.nextDouble()) / frondas;
            double vy = 0.55 + 0.6 * r.nextDouble();
            double largo = 5.5 + r.nextDouble() * 3.0;
            double fx = px + 0.5, fy = cy + 0.5, fz = pz + 0.5;
            int lx = Integer.MIN_VALUE, ly = 0, lz = 0;
            for (double j = 0; j < largo; j += 0.5) {
                fx += Math.cos(a) * 0.5;
                fz += Math.sin(a) * 0.5;
                fy += vy * 0.5;
                vy -= 0.13;
                int bx = (int) Math.floor(fx), by = (int) Math.floor(fy), bz = (int) Math.floor(fz);
                if (bx == lx && by == ly && bz == lz) continue;
                L.pon(bx, by, bz, hojas, 1);
                lx = bx;
                ly = by;
                lz = bz;
            }
        }
        // los racimos de datiles, colgando debajo de la copa
        int racimos = 2 + r.nextInt(3);
        for (int k = 0; k < racimos; k++) {
            double a = r.nextDouble() * Math.PI * 2;
            L.pon(px + (int) Math.round(Math.cos(a)), cy - 1, pz + (int) Math.round(Math.sin(a)), datiles, 0);
        }
    }

    /** Si en la columna puede crecer algo: suelo de tierra o hierba, sin agua, sin nieve encima y no muy empinado. */
    private static boolean sirve(Terreno.Columna c, double pendiente) {
        // (la Grieta de Nevermar, parte 10g: nada dentro ni en el borde)
        return !c.grietaBaja && c.grieta == null && c.agua <= c.yTop + 1 && c.lava <= c.yTop + 1 && c.encima == Terreno.AIRE && c.pendiente < pendiente
                && (hierba(c.arriba) || c.arriba == Terreno.TIERRA || c.arriba == Terreno.PEDREGAL || c.arriba == Terreno.CENIZA
                || c.arriba == Terreno.CENIZA_VOLCANICA || c.arriba == Terreno.NIEVE || c.arriba == Terreno.NEVIZA
                || c.arriba == Terreno.BARRO || c.arriba == Terreno.LODO || c.arriba == Terreno.TURBA || c.arriba == Terreno.GRAVA
                || c.arriba == Terreno.ARCILLA_OCRE || c.arriba == Terreno.TIERRA_ROJA || Terreno.encharcado(c.arriba));
    }

    /** El agua poco honda de la cienaga (de 1 a 3): ahi crecen los cipreses con los pies en el agua, como en los pantanos de verdad. */
    private static boolean charca(Terreno.Columna c) {
        int hondo = c.agua - c.yTop - 1;
        return hondo >= 1 && hondo <= 3 && c.pendiente < 0.6 && c.lava <= c.yTop + 1 && !c.cauce
                && DatosContinente.REGIONES[c.region].id().equals("cienaga");
    }

    private static boolean hierba(int m) {
        return m >= Terreno.HIERBA_PALIDA && m <= Terreno.HIERBA_SALINA || m == Terreno.MUSGO || m == Terreno.TIERRA_UMBRIA;
    }

    /**
     * El arbol que toca en esa columna (por su region) y de que tamano. Todos llevan {@link Lejanos#MAS_ALTO} bloques mas
     * (parte 10e: "los arboles de todo el mapa, unos 3 bloques mas"); las tiradas son las mismas, asi que salen en el mismo
     * sitio que antes, solo mas altos.
     */
    private static void arbol(Lienzo L, SplittableRandom r, Terreno.Columna c, int x, int y, int z) {
        String id = DatosContinente.REGIONES[c.region].id();
        double u = r.nextDouble();
        boolean grande = u < 0.12;
        int normal = 8 + r.nextInt(8), alto = grande ? 20 + r.nextInt(16) : normal;
        final int M = Lejanos.MAS_ALTO;
        switch (id) {
            case "prados" -> redondo(L, u < 0.7 ? ROBLE : FRESNO, r, x, y, z, alto + M, 1.0, 1.0);
            case "hondaraiz" -> redondo(L, u < 0.25 ? ANCIANO : ROBLE, r, x, y, z, (grande ? alto + 6 : alto + 2) + M, 1.0, 1.1);
            case "ecos", "brezales" -> {
                if (u < 0.5) seco(L, MUERTO, r, x, y, z, normal + M);
                else redondo(L, ROBLE, r, x, y, z, normal + M, 0.9, 1.0);
            }
            // (parte 10o) la Ciudad Portuaria: robles y fresnos sueltos por los campos
            case "puerto" -> redondo(L, u < 0.7 ? ROBLE : FRESNO, r, x, y, z, normal + (u < 0.7 ? 2 : 0) + M, u < 0.7 ? 1.05 : 1.0, 1.0);
            case "aurelia" -> {
                if (c.orilla || u < 0.25) sauce(L, SAUCE, r, x, y, z, 7 + r.nextInt(5) + M);
                else redondo(L, FRESNO, r, x, y, z, alto + M, 1.0, 1.0);
            }
            case "sauceluto" -> {
                if (u < 0.65) sauce(L, SAUCE, r, x, y, z, 7 + r.nextInt(6) + M);
                else redondo(L, ROBLE, r, x, y, z, normal + M, 1.0, 1.0);
            }
            case "cefiro", "ferrogris" -> pino(L, c.yTop > 950 ? PINO_NEVADO : PINO, r, x, y, z, 10 + r.nextInt(12) + M);
            case "cumbres", "escarcha", "dientes" -> pino(L, PINO_NEVADO, r, x, y, z, 9 + r.nextInt(10) + M);
            case "altiplano" -> {
                // (30-11-2026: los mismos arboles, "un poquito mas altos": los alamos de 14 a 22 y los de otono 2 mas)
                if (u < 0.55) redondo(L, ALAMO, r, x, y, z, 14 + r.nextInt(9) + M, 0.55, 1.6);
                else redondo(L, OTONO, r, x, y, z, alto + 2 + M, 1.0, 1.0);
            }
            case "lithar" -> petrificado(L, r, x, y, z, 6 + r.nextInt(10) + M);
            // (el Yermo de Arena, parte 10h: un desierto de verdad, sin arboles)
            case "fragua" -> seco(L, MUERTO, r, x, y, z, 6 + r.nextInt(6) + M);
            // (parte 10k: "los verdaderos arboles de las Tierras Intermedias, estilo Caelid"; "mezcla", "pocos")
            case "paramo" -> caelid(L, r, x, y, z, u, normal, alto);
            case "vael" -> redondo(L, PENUMBRA, r, x, y, z, (grande ? alto : normal + 2) + M, 1.0, 1.1);
            case "cienaga" -> cipres(L, CIPRES, r, x, y, z, (grande ? 22 + r.nextInt(14) : 10 + r.nextInt(6)) + M);
            default -> {
            }
        }
        // la hojarasca alrededor
        Especie e = switch (id) {
            case "prados", "hondaraiz", "ecos", "brezales", "puerto" -> ROBLE;
            case "aurelia" -> FRESNO;
            case "sauceluto" -> SAUCE;
            case "altiplano" -> ALAMO;
            case "paramo" -> SANGUINO;
            case "vael" -> PENUMBRA;
            case "cefiro", "ferrogris", "cumbres", "escarcha" -> PINO;
            default -> null;
        };
        if (e != null && !(id.equals("paramo") && u >= CAELID_VIVO)) hojarasca(L, e, r, x, y, z, 3 + alto / 6, null, 0, 0);
    }

    // ------------------------------------------------------------------ los arboles del Paramo Carmesi (parte 10k)

    /** De los arboles del Paramo: hasta aqui, los de paraguas; hasta CAELID_VIVO, los retorcidos con hojas; luego, los muertos. */
    static final double CAELID_PARAGUAS = Lejanos.CAELID_PARAGUAS, CAELID_VIVO = Lejanos.CAELID_VIVO;

    /**
     * Los arboles del Paramo Carmesi, como los de Caelid en Elden Ring (respuesta 28 del formulario de 40 preguntas: "mezcla";
     * 29: "pocos"): retorcidos e inclinados, el tronco que se tuerce en espiral, ramas nudosas que se abren y pocas hojas, rojas
     * y a manchas (sanguino); muertos y podridos (madera muerta gris, la punta rota, hongos carmesi al pie y, alguno, carne
     * viva pegada al tronco, la podredumbre escarlata); y alguno grande de paraguas: dos o tres brazos enormes casi tumbados
     * con la copa plana y rala encima. La tirada u (la misma que en {@link Lejanos#arbol}): u < 0,13 paraguas, < 0,58
     * retorcido, si no, muerto.
     */
    static void caelid(Lienzo L, SplittableRandom r, int x, int y, int z, double u, int normal, int alto) {
        final int M = Lejanos.MAS_ALTO;
        if (u < CAELID_PARAGUAS) paraguas(L, r, x, y, z, Math.min(alto, 24) + M);
        else if (u < CAELID_VIVO) retorcido(L, SANGUINO, r, x, y, z, normal + M, true);
        else {
            retorcido(L, MUERTO, r, x, y, z, normal + 2 + M, false);
            // al pie, hongos carmesi
            int n = 2 + r.nextInt(5);
            for (int i = 0; i < n; i++) {
                int hx = x + r.nextInt(7) - 3, hz = z + r.nextInt(7) - 3;
                for (int dy = 2; dy >= -2; dy--)
                    if (L.aire(hx, y + dy, hz) && !L.aire(hx, y + dy - 1, hz)) {
                        BlockState debajo = L.n.getBlockState(L.p.set(hx, y + dy - 1, hz));
                        if (debajo.is(net.minecraft.tags.BlockTags.DIRT)) L.pon(hx, y + dy, hz, b("hongos_carmesi"), 0);
                        break;
                    }
            }
        }
    }

    /**
     * El tronco de un arbol retorcido: de (x, y, z) hacia arriba, inclinado hacia un lado y torciendose en espiral (cada dos o
     * tres bloques cambia de direccion); devuelve la punta (x, y, z) y deja en dir[0] hacia donde se inclina.
     */
    private static double[] troncoRetorcido(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int fuste, double[] dir,
                                            int grueso) {
        double ax = x + 0.5, ay = y, az = z + 0.5;
        double inclina = 0.25 + 0.4 * r.nextDouble(), hacia = r.nextDouble() * Math.PI * 2, fase = r.nextDouble() * 6.3;
        double vuelta = 0.35 + 0.35 * r.nextDouble();
        int h = 0;
        while (h < fuste) {
            int paso = Math.min(fuste - h, 2 + r.nextInt(2));
            double a = hacia + 1.3 * Math.sin(h * vuelta + fase);
            double k = inclina * (0.6 + 0.8 * h / (double) fuste);
            double nx = ax + Math.cos(a) * k * paso, nz = az + Math.sin(a) * k * paso, ny = ay + paso;
            rama(L, e, ax, ay, az, nx, ny, nz, grueso);
            ax = nx;
            ay = ny;
            az = nz;
            h += paso;
        }
        dir[0] = hacia;
        return new double[]{ax, ay, az};
    }

    /** Un arbol retorcido (con hojas: sanguino; sin hojas: muerto, con la punta rota y algo de podredumbre). */
    static void retorcido(Lienzo L, Especie e, SplittableRandom r, int x, int y, int z, int alto, boolean hojas) {
        int fuste = (int) Math.round(alto * (0.55 + 0.12 * r.nextDouble()));
        double[] dir = new double[1];
        double[] p = troncoRetorcido(L, e, r, x, y, z, fuste, dir, 3);
        // las ramas: de tres a cinco brazos nudosos que salen de lo alto y se abren, cada uno en dos o tres tramos
        int nr = 3 + r.nextInt(3);
        double a0 = dir[0] + r.nextDouble();
        for (int i = 0; i < nr; i++) {
            double a = a0 + i * (Math.PI * 2 / nr) + (r.nextDouble() - 0.5) * 0.7;
            double bx = p[0], by = p[1] - r.nextInt(3), bz = p[2];
            int tramos = 2 + r.nextInt(2);
            for (int k = 0; k < tramos; k++) {
                double l = 2.0 + 2.4 * r.nextDouble();
                a += (r.nextDouble() - 0.5) * 1.1;
                double sube = hojas ? 0.6 + 1.6 * r.nextDouble() : 0.9 + 1.8 * r.nextDouble();
                if (!hojas && k == tramos - 1 && r.nextDouble() < 0.4) sube = -0.6;   // las muertas, alguna caida
                double nx = bx + Math.cos(a) * l, nz = bz + Math.sin(a) * l, ny = by + sube;
                rama(L, e, bx, by, bz, nx, ny, nz, k == 0 ? 2 : (k == 1 ? 1 : 0));
                if (r.nextDouble() < 0.6) {
                    double b2 = a + (r.nextBoolean() ? 1 : -1) * (0.8 + 0.6 * r.nextDouble());
                    rama(L, e, nx, ny, nz, nx + Math.cos(b2) * 1.6, ny + 0.8 + r.nextDouble(), nz + Math.sin(b2) * 1.6, 0);
                }
                bx = nx;
                by = ny;
                bz = nz;
            }
            if (hojas) copaRala(L, e, r, bx, by + 0.6, bz, 1.7 + 1.3 * r.nextDouble(), 1.1 + 0.7 * r.nextDouble());
        }
        // la punta: los vivos, una ramita mas; los muertos, rota (un poco de tronco que sigue torcido)
        if (hojas) copaRala(L, e, r, p[0], p[1] + 1.2, p[2], 2.0 + r.nextDouble(), 1.3 + 0.5 * r.nextDouble());
        else {
            rama(L, e, p[0], p[1], p[2], p[0] + Math.cos(dir[0]) * 1.2, p[1] + 2 + r.nextInt(3), p[2] + Math.sin(dir[0]) * 1.2, 2);
            // la podredumbre escarlata: alguna vez, carne viva pegada al tronco
            if (r.nextDouble() < 0.18) {
                int n = 1 + r.nextInt(2);
                for (int i = 0; i < n; i++) {
                    int hy = y + 2 + r.nextInt(Math.max(1, fuste - 3));
                    double t = (hy - y) / (double) fuste;
                    int cx0 = (int) Math.floor(x + 0.5 + (p[0] - x - 0.5) * t), cz0 = (int) Math.floor(z + 0.5 + (p[2] - z - 0.5) * t);
                    Direction d = Direction.Plane.HORIZONTAL.getRandomDirection(net.minecraft.util.RandomSource.create(r.nextLong()));
                    L.pon(cx0 + d.getStepX(), hy, cz0 + d.getStepZ(), b("carne"), 0);
                }
            }
        }
    }

    /**
     * Un arbol grande de paraguas: un tronco grueso y retorcido que a media altura se abre en dos o tres brazos enormes, casi
     * tumbados, con la copa plana, ancha y rala encima (rojo sangre).
     */
    static void paraguas(Lienzo L, SplittableRandom r, int x, int y, int z, int alto) {
        Especie e = SANGUINO;
        int fuste = (int) Math.round(alto * (0.45 + 0.1 * r.nextDouble()));
        double[] dir = new double[1];
        // la base, mas gruesa (corteza de 3 x 3) los primeros bloques
        int base = Math.max(2, fuste / 3);
        for (int dy = 0; dy < base; dy++) rama(L, e, x + 0.5, y + dy, z + 0.5, x + 0.5, y + dy + 1, z + 0.5, 4);
        double[] p = troncoRetorcido(L, e, r, x, y + base, z, fuste - base, dir, 3);
        int nb = 2 + r.nextInt(2);
        double a0 = dir[0] + r.nextDouble();
        double techo = p[1] + alto * 0.3;
        for (int i = 0; i < nb; i++) {
            double a = a0 + i * (Math.PI * 2 / nb) + (r.nextDouble() - 0.5) * 0.5;
            double l = 6 + 5 * r.nextDouble();
            double bx = p[0] + Math.cos(a) * l, bz = p[2] + Math.sin(a) * l, by = p[1] + 2.5 + 3 * r.nextDouble();
            // el brazo: un codo a medio camino
            double mx = p[0] + Math.cos(a + 0.25) * l * 0.5, mz = p[2] + Math.sin(a + 0.25) * l * 0.5, my = p[1] + 1.5;
            rama(L, e, p[0], p[1], p[2], mx, my, mz, 3);
            rama(L, e, mx, my, mz, bx, by, bz, 2);
            // ramas de encima que suben a la copa
            for (int k = 0; k < 3; k++) {
                double b2 = a + (k - 1) * 0.7 + (r.nextDouble() - 0.5) * 0.4, l2 = 2 + 2.5 * r.nextDouble();
                double cx = bx + Math.cos(b2) * l2, cz = bz + Math.sin(b2) * l2, cy = Math.min(techo, by + 1.5 + 2 * r.nextDouble());
                rama(L, e, bx, by, bz, cx, cy, cz, 1);
                copaRala(L, e, r, cx, cy + 0.8, cz, 2.6 + 1.6 * r.nextDouble(), 1.0 + 0.4 * r.nextDouble());
            }
        }
        copaRala(L, e, r, p[0], p[1] + 3.5, p[2], 3.2 + r.nextDouble(), 1.3);
    }

    /** Una copa rala: un elipsoide de hojas con muchos huecos y racimos sueltos en el borde (las hojas de Caelid, a manchas). */
    static void copaRala(Lienzo L, Especie e, SplittableRandom r, double cx, double cy, double cz, double rh, double rv) {
        if (e.sinHojas()) return;
        BlockState h = b(e.hojas()), k = b(e.racimo());
        int ix = (int) Math.ceil(rh + 1), iy = (int) Math.ceil(rv + 1);
        long sal = r.nextLong();
        for (int dx = -ix; dx <= ix; dx++)
            for (int dy = -iy; dy <= iy; dy++)
                for (int dz = -ix; dz <= ix; dz++) {
                    int x = (int) Math.floor(cx) + dx, y = (int) Math.floor(cy) + dy, z = (int) Math.floor(cz) + dz;
                    double ex = (x + 0.5 - cx) / rh, ey = (y + 0.5 - cy) / rv, ez = (z + 0.5 - cz) / rh;
                    double d = ex * ex + ey * ey + ez * ez;
                    double az = Terreno.azar(x, y, z, (int) sal);
                    if (d <= 1.0 && az > 0.5) L.pon(x, y, z, h, 0);
                    else if (d <= 1.5 && ey > -0.4 && az > 0.72) L.pon(x, y, z, k, 0);
                }
    }
}
