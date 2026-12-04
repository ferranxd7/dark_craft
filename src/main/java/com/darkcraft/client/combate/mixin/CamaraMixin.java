package com.darkcraft.client.combate.mixin;

import com.darkcraft.client.combate.Camara;
import com.darkcraft.client.combate.Fijar;
import net.minecraft.client.Camera;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * La camara del juego en cada fotograma (parte 13a): en tercera persona, donde la pone {@link Camara} (detras del hombro, girada
 * con el raton, sin atravesar paredes); en primera, fijado a un enemigo, mirandolo ({@link Fijar#primeraPersona}).
 */
@Mixin(Camera.class)
public abstract class CamaraMixin {
    @Shadow
    protected abstract void setRotation(float yaw, float pitch);

    @Shadow
    protected abstract void setPosition(Vec3 pos);

    @Inject(method = "setup", at = @At("TAIL"))
    private void darkcraft$camara(BlockGetter level, Entity e, boolean detached, boolean mirror, float pt, CallbackInfo ci) {
        if (!detached) {
            float[] r = Fijar.primeraPersona(e, pt);
            if (r != null) setRotation(r[0], r[1]);
            return;
        }
        if (mirror || !Camara.activa()) return;
        Camara.Vista v = Camara.calcular(level, e, pt);
        setRotation(v.yaw(), v.pitch());
        setPosition(v.pos());
    }
}
