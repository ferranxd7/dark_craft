package com.darkcraft.bloques;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;

/**
 * El suelo encharcado de la cienaga (parte 9k): un bloque entero con una lamina de agua de un pixel encima (la pinta su
 * modelo: el bloque de debajo y un plano translucido con el color del agua del bioma). Parece agua y se anda como suelo: no
 * frena, no moja, no ahoga. Al andar suena a chapoteo (el nado del juego, flojo y algo mas agudo) y al caer encima,
 * salpica; las gotas y los anillos al andar y los de la lluvia los pone el cliente ({@code client/mapa/Charcos}).
 */
public class Encharcado extends Block {
    /** Romper y poner, como el barro; los pasos, chapoteo; la caida, salpicadura. */
    public static final SoundType SONIDO = new SoundType(1.0F, 1.2F, SoundEvents.MUD_BREAK, SoundEvents.GENERIC_SWIM,
            SoundEvents.MUD_PLACE, SoundEvents.MUD_HIT, SoundEvents.GENERIC_SPLASH);

    public Encharcado(Properties p) {
        super(p);
    }
}
