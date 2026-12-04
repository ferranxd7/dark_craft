package com.darkcraft.client.combate.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/**
 * El nombre encima de un ser (parte 13a2): el cuerpo de Dark Craft dibuja al jugador en lugar del juego y tiene que poner su
 * nombre como lo haria el ({@code EntityRenderer.shouldShowName} y {@code renderNameTag}, que son protegidos).
 */
@Mixin(EntityRenderer.class)
public interface NombreEntidad {
    @Invoker("shouldShowName")
    boolean darkcraft$mostrarNombre(Entity e);

    @Invoker("renderNameTag")
    void darkcraft$nombre(Entity e, Component nombre, PoseStack ps, MultiBufferSource buf, int luz);
}
