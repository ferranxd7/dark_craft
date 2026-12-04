package com.darkcraft.bloques;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * La pared ilusoria (parte 12h4; los pasadizos secretos de las obras, como en Elden Ring): se ve como su piedra (sus estados y
 * sus modelos son los de esa piedra: lo dice el catalogo) y es solida, pero de un golpe se desvanece con todas las que tiene
 * pegadas (hasta {@link #MAX}) y deja ver el paso. El golpe: el del combate ({@link Rompible#golpe}), un proyectil o, en
 * supervivencia, empezar a picarla. No suelta nada.
 */
public class ParedIlusoria extends Block {
    public static final int MAX = 64;

    public ParedIlusoria(Properties p) {
        super(p);
    }

    @Override
    public void attack(BlockState st, Level l, BlockPos pos, Player p) {
        if (l instanceof ServerLevel sl && !p.isCreative()) desvanecer(sl, pos);
    }

    @Override
    public void onProjectileHit(Level l, BlockState st, BlockHitResult hit, Projectile pr) {
        if (l instanceof ServerLevel sl) desvanecer(sl, hit.getBlockPos());
    }

    /** Quita la pared ilusoria de {@code inicio} y las pegadas a ella (por las caras); devuelve cuantas. */
    public static int desvanecer(ServerLevel l, BlockPos inicio) {
        if (!(l.getBlockState(inicio).getBlock() instanceof ParedIlusoria)) return 0;
        ArrayDeque<BlockPos> cola = new ArrayDeque<>();
        Set<BlockPos> vistas = new HashSet<>();
        List<BlockPos> todas = new ArrayList<>();
        cola.add(inicio);
        vistas.add(inicio);
        while (!cola.isEmpty() && todas.size() < MAX) {
            BlockPos q = cola.poll();
            if (!(l.getBlockState(q).getBlock() instanceof ParedIlusoria)) continue;
            todas.add(q);
            for (Direction d : Direction.values()) {
                BlockPos n = q.relative(d);
                if (vistas.add(n)) cola.add(n);
            }
        }
        for (BlockPos q : todas) {
            l.setBlock(q, Blocks.AIR.defaultBlockState(), 3);
            // se deshace en un polvo que reluce
            l.sendParticles(Fuegos.chispa("escarcha"), q.getX() + 0.5, q.getY() + 0.5, q.getZ() + 0.5, 5, 0.3, 0.35, 0.3, 0.01);
            l.sendParticles(Fuegos.HUMO.get(), q.getX() + 0.5, q.getY() + 0.5, q.getZ() + 0.5, 2, 0.3, 0.3, 0.3, 0.005);
        }
        l.playSound(null, inicio, SoundEvents.ILLUSIONER_MIRROR_MOVE, SoundSource.BLOCKS, 1.0F, 0.7F);
        return todas.size();
    }
}
