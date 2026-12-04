package com.darkcraft.client.combate;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.combate.Particulas;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterParticleProvidersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Las particulas del combate en el cliente (partes 13a3 y 13a4): la sangre (una gota que sale volando con la velocidad que se le
 * da, cae y, al tocar el suelo, deja una mancha una de cada tres veces), la mancha (plana en el suelo, girada al azar, se seca y
 * se va en unos 25 segundos) y las chispas del metal (salen deprisa, a plena luz, caen y se apagan enseguida).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ParticulasCombate {
    private ParticulasCombate() {}

    @SubscribeEvent
    public static void alRegistrar(RegisterParticleProvidersEvent e) {
        e.registerSpriteSet(Particulas.SANGRE.get(), s -> (t, l, x, y, z, dx, dy, dz) -> new Sangre(l, x, y, z, dx, dy, dz, s));
        e.registerSpriteSet(Particulas.MANCHA.get(), s -> (t, l, x, y, z, dx, dy, dz) -> new Mancha(l, x, y, z, s));
        e.registerSpriteSet(Particulas.CHISPA.get(), s -> (t, l, x, y, z, dx, dy, dz) -> new Chispa(l, x, y, z, dx, dy, dz, s));
        e.registerSpriteSet(Particulas.CENIZA_HUECO.get(), s -> (t, l, x, y, z, dx, dy, dz) -> new Ceniza(l, x, y, z, dx, dy, dz, s));
        e.registerSpriteSet(Particulas.BRASA_HUECO.get(), s -> (t, l, x, y, z, dx, dy, dz) -> new Brasa(l, x, y, z, dx, dy, dz, s));
    }

    /**
     * La ceniza de un enemigo que se deshace (parte 13b1): un copo gris que sube con el calor, se mece, la lleva el aire (hacia un
     * lado, siempre el mismo en cada copo) y, ya fria, cae despacio y se va.
     */
    static final class Ceniza extends TextureSheetParticle {
        private final float lado, vaiven;

        Ceniza(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            this.xd = dx;
            this.yd = dy;
            this.zd = dz;
            this.lifetime = 40 + random.nextInt(40);
            this.quadSize = 0.03F + random.nextFloat() * 0.05F;
            this.gravity = -0.012F;
            this.friction = 0.95F;
            this.hasPhysics = false;
            this.lado = random.nextFloat() * Mth.TWO_PI;
            this.vaiven = 0.5F + random.nextFloat();
            float g = 0.22F + random.nextFloat() * 0.2F;
            rCol = g;
            gCol = g * 0.97F;
            bCol = g * 0.93F;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            float f = age / (float) lifetime;
            // sube al principio y luego cae despacio; el aire la lleva y se mece
            gravity = f < 0.45F ? -0.012F : 0.004F;
            xd += Mth.cos(lado) * 0.0012F + Mth.sin(age * 0.3F * vaiven) * 0.0015F;
            zd += Mth.sin(lado) * 0.0012F + Mth.cos(age * 0.27F * vaiven) * 0.0015F;
            alpha = f < 0.1F ? f * 10F : 1F - Math.max(0F, (f - 0.6F) / 0.4F);
            oRoll = roll;
            roll += 0.05F * vaiven;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    /** Una brasa de los que se deshacen: sube deprisa, a plena luz, de amarillo a rojo, y se apaga. */
    static final class Brasa extends TextureSheetParticle {
        Brasa(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            this.xd = dx;
            this.yd = dy;
            this.zd = dz;
            this.lifetime = 14 + random.nextInt(16);
            this.quadSize = 0.012F + random.nextFloat() * 0.018F;
            this.gravity = -0.02F;
            this.friction = 0.94F;
            this.hasPhysics = false;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            float f = age / (float) lifetime;
            rCol = 1F;
            gCol = 0.75F - 0.5F * f;
            bCol = 0.3F - 0.28F * f;
            alpha = 1F - f * f;
        }

        @Override
        protected int getLightColor(float pt) {
            return 0xF000F0;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    static final class Chispa extends TextureSheetParticle {
        Chispa(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            this.xd = dx;
            this.yd = dy;
            this.zd = dz;
            this.lifetime = 5 + random.nextInt(9);
            this.quadSize = 0.022F + random.nextFloat() * 0.03F;
            this.gravity = 0.75F;
            this.friction = 0.92F;
            this.hasPhysics = true;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            float f = age / (float) lifetime;
            // de blanco amarillento a naranja, y se apaga
            gCol = 1F - 0.45F * f;
            bCol = 1F - 0.8F * f;
            alpha = 1F - f * f;
            quadSize *= 0.96F;
        }

        @Override
        protected int getLightColor(float pt) {
            return 0xF000F0;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    static final class Sangre extends TextureSheetParticle {
        Sangre(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            this.xd = dx;
            this.yd = dy;
            this.zd = dz;
            this.lifetime = 30 + random.nextInt(20);
            this.quadSize = 0.035F + random.nextFloat() * 0.04F;
            this.gravity = 0.9F;
            this.friction = 0.97F;
            this.hasPhysics = true;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            if (!removed && onGround) {
                if (random.nextInt(3) == 0) level.addParticle(Particulas.MANCHA.get(), x, y, z, 0, 0, 0);
                remove();
            }
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_OPAQUE;
        }
    }

    static final class Mancha extends TextureSheetParticle {
        private final float giro;

        Mancha(ClientLevel l, double x, double y, double z, SpriteSet s) {
            super(l, x, y, z);
            this.xd = this.yd = this.zd = 0;
            this.lifetime = 420 + random.nextInt(160);
            this.quadSize = 0.12F + random.nextFloat() * 0.16F;
            this.gravity = 0F;
            this.hasPhysics = false;
            this.giro = random.nextFloat() * Mth.TWO_PI;
            pickSprite(s);
        }

        @Override
        public void tick() {
            xo = x;
            yo = y;
            zo = z;
            if (age++ >= lifetime) remove();
            float f = age / (float) lifetime;
            alpha = f < 0.75F ? 1F : 1F - (f - 0.75F) / 0.25F;
            // se seca: mas oscura
            rCol = gCol = bCol = 1F - 0.35F * Math.min(1F, f * 2F);
        }

        @Override
        public void render(VertexConsumer vc, Camera cam, float pt) {
            Vec3 c = cam.getPosition();
            float x0 = (float) (Mth.lerp(pt, xo, x) - c.x), y0 = (float) (Mth.lerp(pt, yo, y) - c.y) + 0.015F,
                    z0 = (float) (Mth.lerp(pt, zo, z) - c.z);
            float ca = Mth.cos(giro) * quadSize, sa = Mth.sin(giro) * quadSize;
            float u0 = getU0(), u1 = getU1(), v0 = getV0(), v1 = getV1();
            int luz = getLightColor(pt);
            // (de arriba: en el sentido de las agujas del reloj visto desde abajo)
            vc.vertex(x0 - ca - sa, y0, z0 - sa + ca).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(x0 + ca - sa, y0, z0 + sa + ca).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(x0 + ca + sa, y0, z0 + sa - ca).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(x0 - ca + sa, y0, z0 - sa - ca).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }
}
