package com.darkcraft.client.combate.mixin;

import com.darkcraft.client.combate.Camara;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Lo que se mira (parte 13a): en tercera persona, lo del centro de la pantalla visto desde la camara de Dark Craft y al alcance
 * del jugador ({@link Camara#apuntar}), no lo de delante de los ojos del jugador (que puede mirar hacia otro lado).
 */
@Mixin(GameRenderer.class)
public abstract class ApuntarMixin {
    @Inject(method = "pick", at = @At("TAIL"))
    private void darkcraft$apuntar(float pt, CallbackInfo ci) {
        if (Camara.activa()) Camara.apuntar(pt);
    }
}
