package com.darkcraft.client.combate;

import com.darkcraft.DarkCraftMod;
import com.mojang.blaze3d.platform.Window;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import org.joml.Matrix4f;
import org.joml.Vector4f;

/**
 * Lo que se dibuja encima del juego (parte 13a): el punto de mira de Dark Craft (en lugar del del juego, en las dos vistas; en
 * tercera persona segun los ajustes) y la marca del enemigo fijado (un punto blanco con su brillo, como en Elden Ring). Los dos
 * a un tamano fijo de la pantalla (no de la escala de la interfaz), con sus dibujos suavizados ({@code .png.mcmeta}: blur).
 */
public final class Hud {
    private Hud() {}

    static final ResourceLocation MIRA = new ResourceLocation(DarkCraftMod.MODID, "textures/gui/mira.png");
    static final ResourceLocation FIJAR = new ResourceLocation(DarkCraftMod.MODID, "textures/gui/fijar.png");
    /** El campo de vision del ultimo fotograma (de {@code ViewportEvent.ComputeFov}), para poner la marca donde va. */
    static double fov = 70;

    /** Si se dibuja el punto de mira ahora. */
    static boolean verMira(Minecraft mc) {
        if (mc.player == null || mc.options.hideGui || mc.gameMode == null) return false;
        if (mc.gameMode.getPlayerMode() == GameType.SPECTATOR && mc.crosshairPickEntity == null) return false;
        boolean tercera = Camara.activa();
        if (tercera && Fijar.objetivo() != null) return false;
        return switch (Ajustes.mira) {
            case NUNCA -> false;
            case SIEMPRE -> true;
            // en primera persona, siempre; en tercera, al apuntar o al mirar a alguien que esta al alcance
            case AL_MIRAR -> !tercera || Camara.apuntando(mc.player) || mc.crosshairPickEntity != null
                    || mc.hitResult != null && mc.hitResult.getType() == HitResult.Type.ENTITY;
        };
    }

    /** El punto de mira (va en el sitio del del juego: {@code VanillaGuiOverlay.CROSSHAIR}, que se quita). */
    static void mira(ForgeGui gui, GuiGraphics g, float pt, int w, int h) {
        Minecraft mc = Minecraft.getInstance();
        if (!verMira(mc)) return;
        Window win = mc.getWindow();
        int tam = Math.max(12, Math.round(win.getHeight() * 0.03F)) & ~1;
        dibujar(g, MIRA, win.getWidth() / 2F, win.getHeight() / 2F, tam, 0.9F);
    }

    /** La marca del enemigo fijado, en su pecho. */
    static void marca(ForgeGui gui, GuiGraphics g, float pt, int w, int h) {
        Minecraft mc = Minecraft.getInstance();
        LivingEntity e = Fijar.objetivo();
        if (e == null || mc.options.hideGui) return;
        float[] s = aPantalla(Fijar.punto(e, pt));
        if (s == null) return;
        Window win = mc.getWindow();
        int tam = Math.max(12, Math.round(win.getHeight() * 0.03F)) & ~1;
        dibujar(g, FIJAR, s[0], s[1], tam, 1F);
    }

    /** Donde va la marca del fijado en la pantalla (pixeles; null: nadie fijado o fuera de la pantalla). Para la prueba. */
    public static float[] marcaEnPantalla() {
        LivingEntity e = Fijar.objetivo();
        return e == null ? null : aPantalla(Fijar.punto(e, 1F));
    }

    /** Un dibujo de 64 x 64 de {@code tam} pixeles de la pantalla, centrado en (cx, cy) (pixeles de la pantalla). */
    private static void dibujar(GuiGraphics g, ResourceLocation tex, float cx, float cy, int tam, float alfa) {
        Minecraft mc = Minecraft.getInstance();
        float esc = (float) mc.getWindow().getGuiScale();
        g.pose().pushPose();
        g.pose().scale(1F / esc, 1F / esc, 1F);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.setColor(1F, 1F, 1F, alfa);
        g.blit(tex, Math.round(cx - tam / 2F), Math.round(cy - tam / 2F), tam, tam, 0, 0, 64, 64, 64, 64);
        g.setColor(1F, 1F, 1F, 1F);
        RenderSystem.disableBlend();
        g.pose().popPose();
    }

    /** Donde cae en la pantalla (pixeles) un punto del mundo, con la camara de este fotograma (null: detras o fuera). */
    static float[] aPantalla(Vec3 p) {
        Minecraft mc = Minecraft.getInstance();
        Camera cam = mc.gameRenderer.getMainCamera();
        if (!cam.isInitialized()) return null;
        Vec3 c = cam.getPosition();
        Matrix4f vista = new Matrix4f().rotationX((float) Math.toRadians(cam.getXRot()))
                .rotateY((float) Math.toRadians(cam.getYRot() + 180F));
        Matrix4f proy = mc.gameRenderer.getProjectionMatrix(fov);
        Vector4f v = new Vector4f((float) (p.x - c.x), (float) (p.y - c.y), (float) (p.z - c.z), 1F);
        vista.transform(v);
        proy.transform(v);
        if (v.w < 0.05F) return null;
        float nx = v.x / v.w, ny = v.y / v.w;
        if (Math.abs(nx) > 1.1F || Math.abs(ny) > 1.1F) return null;
        Window win = mc.getWindow();
        return new float[]{(nx + 1F) * 0.5F * win.getWidth(), (1F - ny) * 0.5F * win.getHeight()};
    }
}
