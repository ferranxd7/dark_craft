package com.darkcraft.client.runas;

import com.darkcraft.DarkCraftMod;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.GameType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Las runas que lleva el jugador, abajo a la derecha (parte 13b2; como en Elden Ring): el dibujo de la runa en su marco oscuro y
 * la cuenta; al ganar, encima, "+N" en dorado y, al momento, la cuenta sube hasta lo nuevo. Lo que lleva llega del servidor
 * ({@link com.darkcraft.runas.Runas.Cuenta}). No se ve en creativo ni de espectador, ni sin la interfaz (F1).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class HudRunas {
    private HudRunas() {}

    static final ResourceLocation RUNA = new ResourceLocation(DarkCraftMod.MODID, "textures/gui/runa.png");

    /** Las que lleva, las que se ven (suben hasta las que lleva), las ganadas que aun se ven arriba y cuando se ganaron (ms). */
    private static int total, desde, ganadas;
    private static long ganadasEn, subeEn;

    /** Lo que llega del servidor: las que lleva y las que acaba de ganar. */
    public static void cuenta(int t, int g) {
        long ahora = Util.getMillis();
        if (g > 0) {
            // (si aun se ven las de antes, se suman)
            if (ahora - ganadasEn > 2600) {
                ganadas = 0;
                desde = mostradas();
            }
            ganadas += g;
            ganadasEn = ahora;
            subeEn = ahora + 700;
        } else {
            desde = t;
            ganadas = 0;
        }
        total = t;
    }

    /** Las que se ven ahora (la cuenta sube en un segundo, despues de ver lo ganado). */
    public static int mostradas() {
        long ahora = Util.getMillis();
        if (ahora <= subeEn) return desde;
        float s = Mth.clamp((ahora - subeEn) / 900F, 0F, 1F);
        s = s * s * (3 - 2 * s);
        return Math.round(desde + (total - desde) * s);
    }

    /** Para la prueba: las que lleva (lo que llego del servidor). */
    public static int total() {
        return total;
    }

    @SubscribeEvent
    public static void alRegistrarCapas(RegisterGuiOverlaysEvent e) {
        e.registerAbove(VanillaGuiOverlay.HOTBAR.id(), "runas", HudRunas::dibujar);
    }

    static void dibujar(ForgeGui gui, GuiGraphics g, float pt, int w, int h) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || mc.gameMode == null) return;
        GameType modo = mc.gameMode.getPlayerMode();
        if (modo == GameType.CREATIVE || modo == GameType.SPECTATOR) return;
        Font f = mc.font;
        String n = String.format(java.util.Locale.ROOT, "%,d", mostradas()).replace(',', '.');
        int icono = 12, margen = 6;
        int ancho = icono + 6 + f.width(n) + 8, alto = 18;
        int x1 = w - margen, x0 = x1 - ancho, y1 = h - margen, y0 = y1 - alto;
        RenderSystem.enableBlend();
        // el marco: oscuro, con su filo dorado arriba y abajo
        g.fill(x0, y0, x1, y1, 0x9A0E0C0A);
        g.fill(x0 + 1, y0, x1 - 1, y0 + 1, 0x80B8964A);
        g.fill(x0 + 1, y1 - 1, x1 - 1, y1, 0x50B8964A);
        // la runa (un dibujo de 64 x 64 suavizado; la mezcla otra vez: lo de rellenar el marco la quita al acabar, y sin ella el
        // dibujo salia como un cuadrado dorado, build 172)
        g.pose().pushPose();
        g.pose().translate(x0 + 4, y0 + (alto - icono) / 2F, 0);
        g.pose().scale(icono / 64F, icono / 64F, 1F);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(RUNA, 0, 0, 0, 0, 64, 64, 64, 64);
        g.pose().popPose();
        g.drawString(f, n, x0 + icono + 9, y0 + 5, 0xFFF2EBDA, true);
        // lo ganado, encima, en dorado (se va)
        long dt = Util.getMillis() - ganadasEn;
        if (ganadas > 0 && dt < 2600) {
            float a = dt < 2000 ? 1F : 1F - (dt - 2000) / 600F;
            int alfa = Mth.clamp((int) (a * 255), 4, 255);
            String mas = "+" + String.format(java.util.Locale.ROOT, "%,d", ganadas).replace(',', '.');
            int sube = (int) Math.min(4, dt / 120);
            g.drawString(f, mas, x1 - 6 - f.width(mas), y0 - 11 - sube, (alfa << 24) | 0xE8C46A, true);
        }
        RenderSystem.disableBlend();
    }
}
