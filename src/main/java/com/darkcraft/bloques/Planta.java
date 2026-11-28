package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Las plantas de los bloques nuevos (parte 8d): hierba alta, helechos, matorrales, flores, hongos y juncos. Una cruz con
 * transparencia, sin choque, que se mueve un poco de sitio en cada bloque (como la hierba del juego) y que se pone sobre
 * cualquier cara de arriba firme, tierra o arena (las del mod llevan las etiquetas {@code minecraft:dirt} y {@code sand}).
 *
 * <p>Desde la parte 9j (respuesta 25: "la hierba se dobla y se aplasta al pasar, y suena"): cuando alguien pasa por ella se
 * tumba ({@link #PISADA}, el modelo {@code <id>_pisada} girado al azar) y suena; al rato, si ya no hay nadie encima, se
 * levanta. Con el viento se mece (sus texturas animadas, parte 9i).</p>
 */
public class Planta extends BushBlock {
    public static final BooleanProperty PISADA = BooleanProperty.create("pisada");
    private static final VoxelShape FORMA = Block.box(2.0, 0.0, 2.0, 14.0, 13.0, 14.0);

    public Planta(Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(PISADA, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(PISADA);
    }

    @Override
    public VoxelShape getShape(BlockState st, BlockGetter nivel, BlockPos pos, CollisionContext c) {
        Vec3 o = st.getOffset(nivel, pos);
        return FORMA.move(o.x, o.y, o.z);
    }

    @Override
    protected boolean mayPlaceOn(BlockState st, BlockGetter nivel, BlockPos pos) {
        return st.is(BlockTags.DIRT) || st.is(BlockTags.SAND) || st.isFaceSturdy(nivel, pos, Direction.UP);
    }

    /** Alguien pasa por ella: se tumba y suena (una vez; luego se queda tumbada mientras haya alguien). */
    @Override
    @SuppressWarnings("deprecation")
    public void entityInside(BlockState st, Level nivel, BlockPos pos, Entity e) {
        if (nivel.isClientSide || st.getValue(PISADA) || !(e instanceof LivingEntity) || e.isSpectator()) return;
        nivel.setBlock(pos, st.setValue(PISADA, true), Block.UPDATE_CLIENTS);
        SoundType s = st.getSoundType();
        nivel.playSound(null, pos, s.getStepSound(), SoundSource.BLOCKS, s.getVolume() * 0.3F,
                s.getPitch() * (0.85F + nivel.random.nextFloat() * 0.3F));
        nivel.scheduleTick(pos, this, 50 + nivel.random.nextInt(40));
    }

    /** Al rato se levanta (si aun hay alguien encima, espera). */
    @Override
    @SuppressWarnings("deprecation")
    public void tick(BlockState st, ServerLevel nivel, BlockPos pos, RandomSource r) {
        if (!st.getValue(PISADA)) return;
        if (!nivel.getEntitiesOfClass(LivingEntity.class, new AABB(pos), en -> !en.isSpectator()).isEmpty()) {
            nivel.scheduleTick(pos, this, 30);
            return;
        }
        nivel.setBlock(pos, st.setValue(PISADA, false), Block.UPDATE_CLIENTS);
    }
}
