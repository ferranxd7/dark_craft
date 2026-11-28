package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import net.minecraft.client.renderer.DimensionSpecialEffects;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterDimensionSpecialEffectsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Como se ve el cielo de las Tierras Veladas sin shaders ({@code "effects": "darkcraft:tierras_veladas"} en su tipo de
 * dimension; parte 9a): las nubes a 600 (por encima de la meseta, que llega a 480; las cumbres quedan por encima de las
 * nubes), desde la parte 9e, el cielo pintado de cada region ({@link Cielo}; ver PLAN.md, "Los cielos de cada region") y,
 * desde la 9g, lo que cae y la luz de cada region ({@link Tiempo}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class EfectosTierras extends DimensionSpecialEffects {
    public static final float NUBES = 600.0F;

    public EfectosTierras() {
        super(NUBES, true, SkyType.NORMAL, false, false);
    }

    @Override
    public Vec3 getBrightnessDependentFogColor(Vec3 color, float brillo) {
        return color.multiply(brillo * 0.94F + 0.06F, brillo * 0.94F + 0.06F, brillo * 0.91F + 0.09F);
    }

    @Override
    public boolean isFoggyAt(int x, int z) {
        return false;
    }

    /** El cielo pintado de cada region (parte 9e, {@link Cielo}); con shaders, el del juego (el shader pinta el suyo). */
    @Override
    public boolean renderSky(net.minecraft.client.multiplayer.ClientLevel nivel, int ticks, float parcial,
                             com.mojang.blaze3d.vertex.PoseStack pose, net.minecraft.client.Camera camara,
                             org.joml.Matrix4f proyeccion, boolean niebla, Runnable ponerNiebla) {
        return Cielo.pintar(nivel, parcial, pose, camara, proyeccion, niebla, ponerNiebla);
    }

    /** Lo que cae en cada region (parte 9g, {@link Tiempo}): lluvia, llovizna, lluvia roja, nieve, ventisca, polvo, ceniza. */
    @Override
    public boolean renderSnowAndRain(net.minecraft.client.multiplayer.ClientLevel nivel, int ticks, float parcial,
                                     net.minecraft.client.renderer.LightTexture luz, double x, double y, double z) {
        return Tiempo.pintar(nivel, ticks, parcial, luz, x, y, z);
    }

    /** La luz de cada region (parte 9g, {@link Tiempo#luz}): el tinte de la luz del cielo y la luz de noche del arbol. */
    @Override
    public void adjustLightmapColors(net.minecraft.client.multiplayer.ClientLevel nivel, float parcial, float oscuro,
                                     float parpadeo, float cielo, int pixelX, int pixelY, org.joml.Vector3f colores) {
        Tiempo.luz(oscuro, cielo, pixelY, colores);
    }

    /** La niebla de cada region tambien en la lejania de Distant Horizons (si esta: {@link NieblaDH}). */
    @SubscribeEvent
    public static void alPrepararCliente(net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent e) {
        if (!com.darkcraft.client.Lejania.hayDH()) return;
        try {
            NieblaDH.registrar();
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.error("[tiempo] no se ha podido poner la niebla de cada region en Distant Horizons", t);
        }
    }

    @SubscribeEvent
    public static void registrar(RegisterDimensionSpecialEffectsEvent e) {
        e.register(new ResourceLocation(DarkCraftMod.MODID, "tierras_veladas"), new EfectosTierras());
    }
}
