package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/**
 * La entidad del ancla de un barco (parte 10w): no guarda nada; esta para que el cliente dibuje el barco
 * ({@code RenderBarco}). Lo que el cliente se apunta para dibujarlo (la luz de cada cara, cada poco) va aqui tambien.
 */
public class BarcoEntidad extends BlockEntity {
    /** (cliente) la luz de cada cara del barco, la ultima vez que se miro, y cuando. */
    public int[] luces;
    public long lucesTick = Long.MIN_VALUE;

    public BarcoEntidad(BlockPos pos, BlockState st) {
        super(Barcos.ENTIDAD.get(), pos, st);
    }

    /** Todo el barco (de punta a punta, con los palos y las velas): asi no se deja de dibujar al girar la vista. */
    @Override
    public AABB getRenderBoundingBox() {
        return new AABB(getBlockPos()).inflate(30, 40, 30);
    }
}
