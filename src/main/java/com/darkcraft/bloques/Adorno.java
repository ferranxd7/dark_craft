package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChainBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Los adornos de la parte 8o (forma {@code %}): un {@link Mueble} con la forma que dice el catalogo (cajas de 0 a 16 mirando
 * al norte) y sus opciones: {@code g} mira a quien lo pone, {@code p} se cuelga de la pared, {@code c} cuelga del techo (o de
 * una cadena) y se cae si se lo quitan, {@code f} da fuego (llamas, chispas y humo, como el brasero), {@code n} no choca,
 * {@code h} echa humo de chimenea por lo alto de sus cajas altas (los cañones del remate de las chimeneas, parte 10q) y
 * {@code v} es una ventana que se enciende de noche ({@link Ventana}).
 */
public class Adorno extends Mueble {
    private final boolean cuelga;
    private final boolean fuego;
    private final boolean sinChoque;
    private final boolean humo;
    /** Las bocas por las que sale el humo (x, y, z de 0 a 1, mirando al norte): lo alto de las cajas que pasan de la mitad. */
    private final double[][] bocas;

    public Adorno(Properties p, VoxelShape norte, String opciones) {
        super(p, norte, opciones.indexOf('g') >= 0, opciones.indexOf('p') >= 0);
        this.cuelga = opciones.indexOf('c') >= 0;
        this.fuego = opciones.indexOf('f') >= 0;
        this.sinChoque = opciones.indexOf('n') >= 0;
        this.humo = opciones.indexOf('h') >= 0;
        java.util.List<double[]> b = new java.util.ArrayList<>();
        if (humo)
            for (net.minecraft.world.phys.AABB a : norte.toAabbs())
                if (a.maxY > 0.5) b.add(new double[]{(a.minX + a.maxX) / 2, a.maxY, (a.minZ + a.maxZ) / 2});
        this.bocas = b.toArray(new double[0][]);
    }

    /** La forma de un adorno a partir de las cajas del catalogo (seis numeros cada una, de 0 a 16). */
    public static VoxelShape forma(double[] c) {
        if (c == null || c.length < 6) return Shapes.block();
        VoxelShape out = Shapes.empty();
        for (int i = 0; i + 5 < c.length; i += 6)
            out = Shapes.or(out, Block.box(c[i], c[i + 1], c[i + 2], c[i + 3], Math.min(16, c[i + 4]), c[i + 5]));
        return out.optimize();
    }

    @Override
    public VoxelShape getCollisionShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext c) {
        return sinChoque ? Shapes.empty() : super.getCollisionShape(st, nivel, pos, c);
    }

    @Override
    public boolean canSurvive(BlockState st, LevelReader nivel, BlockPos pos) {
        if (cuelga) {
            BlockPos arriba = pos.above();
            BlockState a = nivel.getBlockState(arriba);
            return a.isFaceSturdy(nivel, arriba, Direction.DOWN) || a.getBlock() instanceof ChainBlock;
        }
        return super.canSurvive(st, nivel, pos);
    }

    @Override
    public BlockState updateShape(BlockState st, Direction d, BlockState vecino, LevelAccessor nivel, BlockPos pos, BlockPos vecinoPos) {
        if (cuelga && d == Direction.UP && !st.canSurvive(nivel, pos)) return Blocks.AIR.defaultBlockState();
        return super.updateShape(st, d, vecino, nivel, pos, vecinoPos);
    }

    @Override
    public void animateTick(BlockState st, Level nivel, BlockPos pos, RandomSource r) {
        if (fuego) Fuegos.avivar(nivel, pos.getX() + 0.5, pos.getY() + 0.35, pos.getZ() + 0.5, 0.55, "natural", r, 2, true, true);
        if (humo)
            for (double[] b : bocas)
                if (r.nextInt(3) == 0)
                    nivel.addParticle(Fuegos.HUMO_CHIMENEA.get(), pos.getX() + b[0] + (r.nextDouble() - 0.5) * 0.12, pos.getY() + b[1],
                            pos.getZ() + b[2] + (r.nextDouble() - 0.5) * 0.12, 0.0, 0.045 + r.nextDouble() * 0.025, 0.0);
    }
}
