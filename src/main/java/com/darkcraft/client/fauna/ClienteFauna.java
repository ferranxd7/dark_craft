package com.darkcraft.client.fauna;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.fauna.Aguila;
import com.darkcraft.fauna.Ave;
import com.darkcraft.fauna.Fauna;
import com.darkcraft.fauna.Gaviota;
import com.darkcraft.fauna.Jabali;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Los animales en el cliente (parte 11h): las capas de sus modelos (de {@link DatosAnimal}) y como se dibujan: las aves se
 * ladean en los giros y suben o bajan el pico con lo que suben o bajan (alrededor del medio del cuerpo); los jabalies, con la
 * textura de su tipo (los rayones, el viejo) y su tamano.
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClienteFauna {
    private ClienteFauna() {}

    public static final ModelLayerLocation GAVIOTA = capa("gaviota"), AGUILA = capa("aguila"), JABALI = capa("jabali");

    private static ModelLayerLocation capa(String n) {
        return new ModelLayerLocation(new ResourceLocation(DarkCraftMod.MODID, n), "main");
    }

    private static ResourceLocation textura(String n) {
        return new ResourceLocation(DarkCraftMod.MODID, "textures/entity/" + n + ".png");
    }

    @SubscribeEvent
    public static void alRegistrarCapas(EntityRenderersEvent.RegisterLayerDefinitions e) {
        e.registerLayerDefinition(GAVIOTA, () -> DatosAnimal.de("gaviota").capa());
        e.registerLayerDefinition(AGUILA, () -> DatosAnimal.de("aguila").capa());
        e.registerLayerDefinition(JABALI, () -> DatosAnimal.de("jabali").capa());
    }

    @SubscribeEvent
    public static void alRegistrarDibujos(EntityRenderersEvent.RegisterRenderers e) {
        e.registerEntityRenderer(Fauna.GAVIOTA.get(), c -> new DibujoAve<>(c, new ModelosFauna.ModeloGaviota(c.bakeLayer(GAVIOTA)),
                0.25F, textura("gaviota"), 5F / 16F));
        e.registerEntityRenderer(Fauna.AGUILA.get(), c -> new DibujoAve<>(c, new ModelosFauna.ModeloAguila(c.bakeLayer(AGUILA)),
                0.4F, textura("aguila"), 8F / 16F));
        e.registerEntityRenderer(Fauna.JABALI.get(), DibujoJabali::new);
    }

    /** Un ave: ladeada en los giros y con el pico arriba o abajo segun lo que sube o baja. */
    public static class DibujoAve<T extends Ave> extends MobRenderer<T, ModeloAnimal<T>> {
        private final ResourceLocation tex;
        private final float medio;

        public DibujoAve(EntityRendererProvider.Context c, ModeloAnimal<T> m, float sombra, ResourceLocation tex, float medio) {
            super(c, m, sombra);
            this.tex = tex;
            this.medio = medio;
        }

        @Override
        public ResourceLocation getTextureLocation(T e) {
            return tex;
        }

        @Override
        protected void setupRotations(T e, PoseStack ps, float balanceo, float giro, float pt) {
            super.setupRotations(e, ps, balanceo, giro, pt);
            float cab = Mth.lerp(pt, e.cabeceoO, e.cabeceo), ala = Mth.lerp(pt, e.alabeoO, e.alabeo);
            if (Math.abs(cab) < 0.01F && Math.abs(ala) < 0.01F) return;
            ps.translate(0, medio, 0);
            ps.mulPose(Axis.XP.rotationDegrees(cab));
            ps.mulPose(Axis.ZP.rotationDegrees(ala));
            ps.translate(0, -medio, 0);
        }
    }

    /** El jabali: la textura de su tipo y su tamano (los rayones a la mitad; el viejo, algo mas grande). */
    public static class DibujoJabali extends MobRenderer<Jabali, ModeloAnimal<Jabali>> {
        private static final ResourceLocation ADULTO = textura("jabali"), VIEJO = textura("jabali_viejo"), RAYON = textura("jabali_rayon");

        public DibujoJabali(EntityRendererProvider.Context c) {
            super(c, new ModelosFauna.ModeloJabali(c.bakeLayer(JABALI)), 0.55F);
        }

        @Override
        public ResourceLocation getTextureLocation(Jabali j) {
            return j.isBaby() ? RAYON : j.esViejo() ? VIEJO : ADULTO;
        }

        @Override
        protected void scale(Jabali j, PoseStack ps, float pt) {
            float s = j.isBaby() ? 0.55F : j.esViejo() ? 1.12F : j.tipo() == Jabali.MACHO ? 1.0F : 0.93F;
            ps.scale(s, s, s);
            shadowRadius = 0.55F * s;
        }
    }

    /** Para la prueba: los animales que hay en el mundo del cliente. */
    public static String contar(net.minecraft.client.multiplayer.ClientLevel nivel) {
        int g = 0, a = 0, j = 0;
        for (net.minecraft.world.entity.Entity e : nivel.entitiesForRendering()) {
            if (e instanceof Gaviota) g++;
            else if (e instanceof Aguila) a++;
            else if (e instanceof Jabali) j++;
        }
        return "gaviotas " + g + ", aguilas " + a + ", jabalies " + j;
    }
}
