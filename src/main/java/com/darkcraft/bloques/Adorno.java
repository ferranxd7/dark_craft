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
 * una cadena) y se cae si se lo quitan, {@code f} da fuego (llamas, chispas y humo, como el brasero) y {@code n} no choca.
 */
public class Adorno extends Mueble {
    private final boolean cuelga;
    private final boolean fuego;
    private final boolean sinChoque;

    public Adorno(Properties p, VoxelShape norte, String opciones) {
        super(p, norte, opciones.indexOf('g') >= 0, opciones.indexOf('p') >= 0);
        this.cuelga = opciones.indexOf('c') >= 0;
        this.fuego = opciones.indexOf('f') >= 0;
        this.sinChoque = opciones.indexOf('n') >= 0;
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
    }
}
