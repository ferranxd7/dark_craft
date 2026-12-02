package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/**
 * La entidad del ancla de un barco (parte 10w): no guarda nada; esta para que el cliente dibuje el barco
 * ({@code RenderBarco}). Lo que el cliente se apunta para dibujarlo (la luz de cada trozo, cada poco) va aqui tambien.
 */
public class BarcoEntidad extends BlockEntity {
    /** (cliente) la luz de cada celda del barco en cada detalle (parte 11a), la ultima vez que se miro, y cuando. */
    public final int[][] luces = new int[3][];
    public final long[] lucesTick = {Long.MIN_VALUE, Long.MIN_VALUE, Long.MIN_VALUE};
    /** (cliente) la luz de un barco que navega (una para todo el barco) y cuando se miro. */
    public int luzRuta = 0xF000F0;
    public long luzRutaTick = Long.MIN_VALUE;

    public BarcoEntidad(BlockPos pos, BlockState st) {
        super(Barcos.ENTIDAD.get(), pos, st);
    }

    /** Todo el barco (de punta a punta, con los palos y las velas): asi no se deja de dibujar al girar la vista. Si navega,
     * toda su ruta. */
    @Override
    public AABB getRenderBoundingBox() {
        BlockState st = getBlockState();
        int r = st.hasProperty(Barco.RUTA) ? st.getValue(Barco.RUTA) : 0;
        if (r > 0 && r < Barcos.RUTAS.length && Barcos.RUTAS[r] != null) {
            Barcos.Ruta ru = Barcos.RUTAS[r];
            double m = Math.max(ru.a(), ru.b()) + 32;
            return new AABB(ru.cx() - m, Math.min(getBlockPos().getY(), 50), ru.cz() - m, ru.cx() + m, 100, ru.cz() + m);
        }
        return new AABB(getBlockPos()).inflate(30, 40, 30);
    }
}
