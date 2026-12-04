package com.darkcraft.client.combate;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSliderButton;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.controls.KeyBindsScreen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;

import java.util.Locale;

/**
 * El apartado de Dark Craft en los ajustes del juego (parte 13a; respuesta 1 del formulario de los enemigos: "que eso de tercera o
 * primera persona se pueda cambiar en ajustes del juego en un nuevo apartado"): la vista (tercera o primera persona), detras de
 * que hombro va la camara, lo lejos que va y cuando se ve el punto de mira; y un boton a los controles (la tecla de fijar al
 * enemigo esta en su apartado, "Dark Craft"). Se llega desde Opciones (el boton "Dark Craft..." de arriba a la izquierda) y desde
 * la lista de mods (Configurar). Lo cambiado se guarda al momento ({@link Ajustes#guardar}).
 */
public class PantallaDarkCraft extends Screen {
    private final Screen antes;

    public PantallaDarkCraft(Screen antes) {
        super(Component.translatable("darkcraft.ajustes.titulo"));
        this.antes = antes;
    }

    @Override
    protected void init() {
        int x0 = width / 2 - 155, x1 = width / 2 + 5, y = height / 6 + 12;
        addRenderableWidget(CycleButton.<Boolean>builder(v -> Component.translatable(v ? "darkcraft.ajustes.vista.tercera"
                        : "darkcraft.ajustes.vista.primera"))
                .withValues(true, false).withInitialValue(Ajustes.tercera)
                .withTooltip(v -> Tooltip.create(Component.translatable("darkcraft.ajustes.vista.ayuda")))
                .create(x0, y, 150, 20, Component.translatable("darkcraft.ajustes.vista"), (b, v) -> {
                    Ajustes.tercera = v;
                    Ajustes.guardar();
                    if (minecraft != null && minecraft.level != null) Ajustes.aplicarVista();
                }));
        addRenderableWidget(CycleButton.<Integer>builder(v -> Component.translatable(v > 0 ? "darkcraft.ajustes.hombro.derecho"
                        : v < 0 ? "darkcraft.ajustes.hombro.izquierdo" : "darkcraft.ajustes.hombro.centro"))
                .withValues(1, -1, 0).withInitialValue(Ajustes.hombro)
                .withTooltip(v -> Tooltip.create(Component.translatable("darkcraft.ajustes.hombro.ayuda")))
                .create(x1, y, 150, 20, Component.translatable("darkcraft.ajustes.hombro"), (b, v) -> {
                    Ajustes.hombro = v;
                    Ajustes.guardar();
                }));
        y += 24;
        Distancia d = new Distancia(x0, y);
        d.setTooltip(Tooltip.create(Component.translatable("darkcraft.ajustes.distancia.ayuda")));
        addRenderableWidget(d);
        addRenderableWidget(CycleButton.<Ajustes.Mira>builder(v -> Component.translatable("darkcraft.ajustes.mira."
                        + v.name().toLowerCase(Locale.ROOT)))
                .withValues(Ajustes.Mira.values()).withInitialValue(Ajustes.mira)
                .withTooltip(v -> Tooltip.create(Component.translatable("darkcraft.ajustes.mira.ayuda")))
                .create(x1, y, 150, 20, Component.translatable("darkcraft.ajustes.mira"), (b, v) -> {
                    Ajustes.mira = v;
                    Ajustes.guardar();
                }));
        y += 24;
        addRenderableWidget(Button.builder(Component.translatable("darkcraft.ajustes.controles"), b -> {
            if (minecraft != null) minecraft.setScreen(new KeyBindsScreen(this, minecraft.options));
        }).bounds(x0, y, 150, 20).tooltip(Tooltip.create(Component.translatable("darkcraft.ajustes.controles.ayuda"))).build());
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, b -> onClose()).bounds(width / 2 - 100, height / 6 + 168, 200, 20)
                .build());
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        renderBackground(g);
        g.drawCenteredString(font, title, width / 2, 15, 0xE8D9B0);
        super.render(g, mx, my, pt);
    }

    @Override
    public void onClose() {
        Ajustes.guardar();
        if (minecraft != null) minecraft.setScreen(antes);
    }

    /** La distancia de la camara (de 2,5 a 7 bloques, de medio en medio). */
    private static final class Distancia extends AbstractSliderButton {
        Distancia(int x, int y) {
            super(x, y, 150, 20, Component.empty(), (Ajustes.distancia - Ajustes.DIST_MIN) / (Ajustes.DIST_MAX - Ajustes.DIST_MIN));
            updateMessage();
        }

        private double valor() {
            double v = Ajustes.DIST_MIN + value * (Ajustes.DIST_MAX - Ajustes.DIST_MIN);
            return Mth.clamp(Math.round(v * 2) / 2.0, Ajustes.DIST_MIN, Ajustes.DIST_MAX);
        }

        @Override
        protected void updateMessage() {
            // (la coma de los decimales en espanol y el punto en ingles)
            String n = String.format(Locale.ROOT, "%.1f", valor());
            if (!Minecraft.getInstance().getLanguageManager().getSelected().startsWith("en")) n = n.replace('.', ',');
            setMessage(Component.translatable("darkcraft.ajustes.distancia", Component.translatable("darkcraft.ajustes.distancia.valor", n)));
        }

        @Override
        protected void applyValue() {
            Ajustes.distancia = valor();
        }
    }
}
