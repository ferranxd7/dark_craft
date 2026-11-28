package com.darkcraft.bloques;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Las formas de lo de la parte 8l que se escribe mirando al norte (las gira {@link Mueble}): el arco apuntado, la cornisa y
 * las estatuas; y como suenan y se abren las puertas especiales de hierro (a mano, no con redstone como la del juego).
 * El arco y la cornisa salen de las mismas cuentas que sus modelos ({@code altura_arco} y {@code fondo_cornisa} de
 * {@code tools/bloques/bloques.py}).
 */
public final class Obras {
    private Obras() {}

    /** Las puertas de hierro del mod: se abren con la mano y suenan a hierro. */
    public static final BlockSetType HIERRO_A_MANO = BlockSetType.register(new BlockSetType("darkcraft_hierro", true, SoundType.METAL,
            SoundEvents.IRON_DOOR_CLOSE, SoundEvents.IRON_DOOR_OPEN, SoundEvents.IRON_TRAPDOOR_CLOSE, SoundEvents.IRON_TRAPDOOR_OPEN,
            SoundEvents.METAL_PRESSURE_PLATE_CLICK_OFF, SoundEvents.METAL_PRESSURE_PLATE_CLICK_ON, SoundEvents.STONE_BUTTON_CLICK_OFF,
            SoundEvents.STONE_BUTTON_CLICK_ON));

    /** Donde empieza la piedra en la columna i de un arco (dos arcos de radio 12 que se cortan a 11,3; a medio pixel). */
    static double alturaArco(int i) {
        double x = i + 0.5, c = x <= 8 ? 12 : 4;
        return Math.round(Math.sqrt(Math.max(0, 144 - (x - c) * (x - c))) * 2) / 2.0;
    }

    /** Lo que sobresale de la pared el escalon k (0..6) de una cornisa: de 4 a 16 en curva de S. */
    static double fondoCornisa(int k) {
        double t = k / 6.0;
        return Math.round((4 + 12 * t * t * (3 - 2 * t)) * 2) / 2.0;
    }

    public static VoxelShape arco() {
        VoxelShape s = Block.box(0, 12, 0, 16, 16, 16);
        for (int i = 0; i < 16; i++) {
            double h = alturaArco(i);
            if (h < 12) s = Shapes.or(s, Block.box(i, h, 0, i + 1, 12, 16));
        }
        return s.optimize();
    }

    public static VoxelShape cornisa() {
        VoxelShape s = Block.box(0, 14, 0, 16, 16, 16);
        for (int k = 0; k < 7; k++) s = Shapes.or(s, Block.box(0, 2 * k, 16 - fondoCornisa(k), 16, 2 * k + 2, 16));
        return s.optimize();
    }

    public static VoxelShape estatua() {
        return Shapes.or(Block.box(2, 0, 2, 14, 3.5, 14), Block.box(4, 3.5, 4.5, 12, 16, 11.5));
    }
}
