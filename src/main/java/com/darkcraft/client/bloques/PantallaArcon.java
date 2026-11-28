package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.ChestMenu;

/**
 * La pantalla de los arcones (parte 8l): la del mod (piedra oscura, marco de hierro con filo de oro, casillas hundidas;
 * {@code textures/gui/arcon.png}, de {@code tools/bloques/obras.py}) en vez de la del juego. Las casillas estan donde las
 * pone el {@link ChestMenu} de tres filas; el titulo va en color pergamino y el rotulo del inventario no se escribe (en su
 * sitio hay una cenefa).
 */
public class PantallaArcon extends AbstractContainerScreen<ChestMenu> {
    private static final ResourceLocation FONDO = new ResourceLocation(DarkCraftMod.MODID, "textures/gui/arcon.png");
    private static final int PERGAMINO = 0xD8C8A0;

    public PantallaArcon(ChestMenu menu, Inventory inv, Component titulo) {
        super(menu, inv, titulo);
        this.imageWidth = 176;
        this.imageHeight = 114 + menu.getRowCount() * 18;
        this.inventoryLabelY = this.imageHeight - 94;
    }

    @Override
    public void render(GuiGraphics g, int x, int y, float parcial) {
        renderBackground(g);
        super.render(g, x, y, parcial);
        renderTooltip(g, x, y);
    }

    @Override
    protected void renderBg(GuiGraphics g, float parcial, int x, int y) {
        g.blit(FONDO, leftPos, topPos, 0, 0, imageWidth, imageHeight);
    }

    @Override
    protected void renderLabels(GuiGraphics g, int x, int y) {
        g.drawString(font, title, titleLabelX, titleLabelY, PERGAMINO, false);
    }
}
