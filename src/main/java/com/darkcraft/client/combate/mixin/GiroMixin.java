package com.darkcraft.client.combate.mixin;

import com.darkcraft.client.combate.Camara;
import com.darkcraft.client.combate.Fijar;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * El raton (parte 13a): lo que el juego le daria al jugador ({@code Entity.turn}, desde {@code MouseHandler.turnPlayer}). Fijado a
 * un enemigo, un golpe de raton a un lado pasa al siguiente ({@link Fijar#empujon}); en tercera persona gira la camara alrededor
 * del jugador ({@link Camara#girar}); si no, lo de siempre.
 */
@Mixin(Entity.class)
public abstract class GiroMixin {
    @Inject(method = "turn", at = @At("HEAD"), cancellable = true)
    private void darkcraft$giro(double dx, double dy, CallbackInfo ci) {
        if (!((Object) this instanceof LocalPlayer p) || p.isPassenger()) return;
        if (Fijar.objetivo() != null) {
            Fijar.empujon(dx);
            ci.cancel();
        } else if (Camara.activa()) {
            Camara.girar(dx, dy);
            ci.cancel();
        }
    }
}
