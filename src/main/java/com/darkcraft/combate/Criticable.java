package com.darkcraft.combate;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/**
 * Un enemigo al que se le pueden dar golpes criticos (parte 13b3; {@link Critico}): por la espalda si no esta ya recibiendo uno, y
 * de frente cuando esta abierto (la guardia rota, desviado). Lo que recibe es una animacion suya a la vez que la del caballero
 * (`critico_*_recibe`).
 */
public interface Criticable {
    /** Si se le puede dar un critico ahora (vivo y sin estar recibiendo ya uno). */
    boolean criticable();

    /** Si esta abierto (la guardia rota, desviado): se le puede dar el critico de frente. */
    boolean abierto();

    /** Si esta recibiendo un critico ahora. */
    boolean enCritico();

    /**
     * Empieza a recibirlo (en el servidor): su animacion {@code clip}, mirando hacia {@code yaw}, en {@code donde} (lo pone ahi:
     * de espaldas o de cara al caballero, a la distancia de su animacion).
     */
    void recibirCritico(String clip, float yaw, Vec3 donde, Player quien);
}
