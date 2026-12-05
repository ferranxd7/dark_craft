package com.darkcraft.combate;

import net.minecraft.world.item.Item;

/**
 * Las armas de tirar de Dark Craft (parte 13e1; el formulario de los enemigos: "arcos y ballestas"): el arco largo y la ballesta,
 * hechos como las demas en {@code tools/combate/armas3d.py} (la ballesta con dos dibujos: en reposo y armada, con el virote; la
 * propiedad {@code darkcraft:armada} del objeto, que pone el cliente, dice cual). De momento solo las llevan los tiradores huecos
 * (los disparos, en la parte 13e2); el jugador las podra usar mas adelante: hasta entonces no salen en la pestana del creativo ni
 * las sueltan.
 */
public class ArmaDistancia extends Item {
    /** "arco" o "ballesta". */
    public final String tipo;
    /** El dano de lo que tira (la flecha o el virote), antes de la dificultad. */
    public final float dano;

    public ArmaDistancia(String tipo, float dano, Properties p) {
        super(p);
        this.tipo = tipo;
        this.dano = dano;
    }

    public boolean esBallesta() {
        return "ballesta".equals(tipo);
    }
}
