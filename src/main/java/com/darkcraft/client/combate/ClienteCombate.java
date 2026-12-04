package com.darkcraft.client.combate;

import com.darkcraft.DarkCraftMod;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.CameraType;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.OptionsScreen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.ConfigScreenHandler;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.MovementInputUpdateEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import org.lwjgl.glfw.GLFW;

/**
 * Lo del combate en el cliente (parte 13a): la tecla de fijar al enemigo (el boton central del raton, como en Elden Ring; se
 * cambia en Controles, apartado "Dark Craft"), los ajustes ({@link Ajustes}, {@link PantallaDarkCraft}), el punto de mira y la
 * marca del fijado ({@link Hud}), y lo que mueve la camara de tercera persona ({@link Camara}) y lo de fijar ({@link Fijar}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteCombate {
    private ClienteCombate() {}

    public static final String CATEGORIA = "key.categories.darkcraft";
    /** Fijar al enemigo (y soltarlo; sin nadie, la camara vuelve detras del jugador). */
    public static final KeyMapping FIJAR = new KeyMapping("key.darkcraft.fijar", KeyConflictContext.IN_GAME, InputConstants.Type.MOUSE,
            GLFW.GLFW_MOUSE_BUTTON_MIDDLE, CATEGORIA);
    /** Rodar hacia donde se pulsa para andar (sin nada, el paso atras): parte 13a4. */
    public static final KeyMapping RODAR = new KeyMapping("key.darkcraft.rodar", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_LEFT_ALT, CATEGORIA);

    @SubscribeEvent
    public static void alRegistrarTeclas(RegisterKeyMappingsEvent e) {
        e.register(FIJAR);
        e.register(RODAR);
    }

    @SubscribeEvent
    public static void alPreparar(FMLClientSetupEvent e) {
        Ajustes.cargar();
        // la pantalla de los ajustes tambien desde la lista de mods (Configurar)
        ModList.get().getModContainerById(DarkCraftMod.MODID).ifPresent(c -> c.registerExtensionPoint(
                ConfigScreenHandler.ConfigScreenFactory.class,
                () -> new ConfigScreenHandler.ConfigScreenFactory((mc, antes) -> new PantallaDarkCraft(antes))));
    }

    @SubscribeEvent
    public static void alRegistrarCapas(RegisterGuiOverlaysEvent e) {
        e.registerAbove(VanillaGuiOverlay.CROSSHAIR.id(), "mira", Hud::mira);
        e.registerAboveAll("fijar", Hud::marca);
    }

    /** Lo del juego (el bus de Forge). */
    @Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
    public static final class Juego {
        private Juego() {}

        private static CameraType ultimoTipo;

        @SubscribeEvent
        public static void alTick(TickEvent.ClientTickEvent e) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.player == null || mc.level == null) {
                Fijar.soltar();
                ultimoTipo = null;
                return;
            }
            if (e.phase == TickEvent.Phase.START) {
                Fijar.tick(mc.player);
                Camara.tick(mc.player);
                while (RODAR.consumeClick()) EntradaCombate.rodar();
                EntradaCombate.tick(mc.player);
            } else {
                vista(mc);
            }
        }

        /**
         * La tecla de cambiar la vista (F5): de tercera persona (la de Dark Craft) a primera y al reves; la de frente no esta. Lo
         * que se elige se guarda en los ajustes (es la misma "Vista" de la pantalla de Dark Craft).
         */
        private static void vista(Minecraft mc) {
            if (Camara.CI && !Camara.pruebaCI) {
                ultimoTipo = null;
                return;
            }
            CameraType t = mc.options.getCameraType();
            if (ultimoTipo != null && t != ultimoTipo) {
                if (t == CameraType.THIRD_PERSON_FRONT) {
                    mc.options.setCameraType(CameraType.FIRST_PERSON);
                    t = CameraType.FIRST_PERSON;
                }
                boolean tercera = t == CameraType.THIRD_PERSON_BACK;
                if (tercera != Ajustes.tercera) {
                    Ajustes.tercera = tercera;
                    Ajustes.guardar();
                }
                if (tercera) Camara.reiniciar();
            }
            ultimoTipo = t;
        }

        /** El boton del raton de fijar: fija o suelta (y el juego no lo ve: si no, con el central cogeria el bloque). */
        @SubscribeEvent
        public static void alPulsarRaton(InputEvent.MouseButton.Pre e) {
            Minecraft mc = Minecraft.getInstance();
            if (e.getAction() != GLFW.GLFW_PRESS || mc.screen != null || mc.player == null || mc.getOverlay() != null) return;
            if (FIJAR.isActiveAndMatches(InputConstants.Type.MOUSE.getOrCreate(e.getButton()))) {
                Fijar.pulsar();
                e.setCanceled(true);
            }
        }

        /** Si la tecla de fijar se pone en el teclado. */
        @SubscribeEvent
        public static void alPulsarTecla(InputEvent.Key e) {
            Minecraft mc = Minecraft.getInstance();
            if (e.getAction() != GLFW.GLFW_PRESS || mc.screen != null || mc.player == null) return;
            if (FIJAR.isActiveAndMatches(InputConstants.getKey(e.getKey(), e.getScanCode()))) Fijar.pulsar();
        }

        @SubscribeEvent
        public static void alMover(MovementInputUpdateEvent e) {
            Minecraft mc = Minecraft.getInstance();
            if (e.getEntity() != mc.player) return;
            if (EntradaCombate.parado(mc.player, e.getInput())) return;
            Camara.mover(mc.player, e.getInput());
            EntradaCombate.enGuardia(mc.player, e.getInput());
        }

        @SubscribeEvent
        public static void alGolpearOUsar(InputEvent.InteractionKeyMappingTriggered e) {
            // con un arma de Dark Craft, el boton de golpear es del combate (ni golpe ni picar del juego; en primera persona, el
            // brazo del juego se mueve al empezar el golpe: EntradaCombate.pedir)
            if (e.isAttack() && EntradaCombate.alPulsar()) {
                e.setCanceled(true);
                e.setSwingHand(false);
                return;
            }
            if (e.isAttack() || e.isUseItem()) Camara.alGolpearOUsar(e.isUseItem());
        }

        /** Fuera el punto de mira del juego: va el de Dark Craft (con F3, el del juego: los ejes). */
        @SubscribeEvent
        public static void alDibujarCapa(RenderGuiOverlayEvent.Pre e) {
            if (e.getOverlay() == VanillaGuiOverlay.CROSSHAIR.type() && !Minecraft.getInstance().options.renderDebug) e.setCanceled(true);
        }

        /** Con la camara pegada al jugador (contra una pared), el jugador no se dibuja: si no, se veria por dentro. */
        @SubscribeEvent(priority = EventPriority.HIGH)
        public static void alDibujarJugador(RenderPlayerEvent.Pre e) {
            Minecraft mc = Minecraft.getInstance();
            if (e.getEntity() == mc.player && Camara.activa() && Camara.muyCerca(mc.player, e.getPartialTick())) e.setCanceled(true);
        }

        @SubscribeEvent(priority = EventPriority.LOWEST)
        public static void alCampoDeVision(ViewportEvent.ComputeFov e) {
            if (e.usedConfiguredFov()) Hud.fov = e.getFOV();
        }

        /** El boton "Dark Craft..." en las opciones del juego (arriba a la izquierda). */
        @SubscribeEvent
        public static void alAbrirPantalla(ScreenEvent.Init.Post e) {
            if (!(e.getScreen() instanceof OptionsScreen o)) return;
            Minecraft mc = Minecraft.getInstance();
            e.addListener(Button.builder(Component.translatable("darkcraft.ajustes.boton"), b -> mc.setScreen(new PantallaDarkCraft(o)))
                    .bounds(5, 5, 110, 20).tooltip(Tooltip.create(Component.translatable("darkcraft.ajustes.boton.ayuda"))).build());
        }

        @SubscribeEvent
        public static void alEntrar(ClientPlayerNetworkEvent.LoggingIn e) {
            Fijar.soltar();
            if (!Camara.CI) Ajustes.aplicarVista();
        }

        @SubscribeEvent
        public static void alSalir(ClientPlayerNetworkEvent.LoggingOut e) {
            Fijar.soltar();
            Camara.reiniciar();
        }
    }
}
