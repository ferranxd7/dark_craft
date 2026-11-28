package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.util.Mth;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterParticleProvidersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Las particulas del aire de cada region (parte 9e) en el cliente: las hojas caen meciendose y girando y se quedan un rato en
 * el suelo; la ceniza igual, mas despacio; las brasas suben y parpadean; las esporas flotan; las luciernagas vagan y laten;
 * los fuegos fatuos se mecen despacio; el polvo de diamante titila; los copos caen con el viento. Las que relucen, a plena
 * luz. El viento es el de {@link AireRegiones#vientoX()}.
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ParticulasAire {
    private ParticulasAire() {}

    private static final int PLENA_LUZ = 0xF000F0;

    @SubscribeEvent
    public static void alRegistrar(RegisterParticleProvidersEvent e) {
        e.registerSpriteSet(Aire.tipo("hoja_aurea"), s -> (t, l, x, y, z, dx, dy, dz) -> new Cae(l, x, y, z, s, Cae.HOJA, true));
        e.registerSpriteSet(Aire.tipo("hoja_otono"), s -> (t, l, x, y, z, dx, dy, dz) -> new Cae(l, x, y, z, s, Cae.HOJA, false));
        e.registerSpriteSet(Aire.tipo("ceniza"), s -> (t, l, x, y, z, dx, dy, dz) -> new Cae(l, x, y, z, s, Cae.CENIZA, false));
        e.registerSpriteSet(Aire.tipo("copo"), s -> (t, l, x, y, z, dx, dy, dz) -> new Cae(l, x, y, z, s, Cae.COPO, false));
        e.registerSpriteSet(Aire.tipo("brasa"), s -> (t, l, x, y, z, dx, dy, dz) -> new Flota(l, x, y, z, s, Flota.BRASA));
        e.registerSpriteSet(Aire.tipo("espora"), s -> (t, l, x, y, z, dx, dy, dz) -> new Flota(l, x, y, z, s, Flota.ESPORA));
        e.registerSpriteSet(Aire.tipo("luciernaga"), s -> (t, l, x, y, z, dx, dy, dz) -> new Flota(l, x, y, z, s, Flota.LUCIERNAGA));
        e.registerSpriteSet(Aire.tipo("luciernaga_violeta"),
                s -> (t, l, x, y, z, dx, dy, dz) -> new Flota(l, x, y, z, s, Flota.LUCIERNAGA));
        e.registerSpriteSet(Aire.tipo("fatuo"), s -> (t, l, x, y, z, dx, dy, dz) -> new Flota(l, x, y, z, s, Flota.FATUO));
        e.registerSpriteSet(Aire.tipo("polvo_diamante"), s -> (t, l, x, y, z, dx, dy, dz) -> new Flota(l, x, y, z, s, Flota.POLVO));
        e.registerSpriteSet(Aire.tipo("bruma"), s -> (t, l, x, y, z, dx, dy, dz) -> new Bruma(l, x, y, z, dx, dy, dz, s));
        e.registerSpriteSet(Aire.tipo("espuma"), s -> (t, l, x, y, z, dx, dy, dz) -> new Espuma(l, x, y, z, dx, dy, dz, s));
    }

    /** La bruma de las cascadas (parte 9h): sube despacio, crece, se la lleva el viento y se deshace. */
    static final class Bruma extends TextureSheetParticle {
        private final float tam0, tam1, maxAlfa;

        Bruma(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = false;
            gravity = 0;
            friction = 0.96F;
            lifetime = 60 + random.nextInt(50);
            tam0 = 0.5F + random.nextFloat() * 0.4F;
            tam1 = tam0 * (2.6F + random.nextFloat());
            quadSize = tam0;
            maxAlfa = 0.22F + random.nextFloat() * 0.16F;
            alpha = 0;
            xd = dx + (random.nextDouble() - 0.5) * 0.02;
            yd = 0.012 + random.nextDouble() * 0.02 + dy;
            zd = dz + (random.nextDouble() - 0.5) * 0.02;
            roll = random.nextFloat() * Mth.TWO_PI;
            oRoll = roll;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            xd += AireRegiones.vientoX() * 0.0012;
            zd += AireRegiones.vientoZ() * 0.0012;
            float t = (float) age / lifetime;
            quadSize = Mth.lerp(t, tam0, tam1);
            alpha = maxAlfa * Math.min(1, age / 12.0F) * (1 - t) * (1 - t);
            oRoll = roll;
            roll += 0.004F;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }

        @Override
        protected int getLightColor(float parcial) {
            // la bruma deja pasar la luz: algo mas clara que lo de alrededor
            int l = super.getLightColor(parcial);
            int cielo = Math.min(240, ((l >> 16) & 0xFF) + 32), bloque = Math.min(240, (l & 0xFF) + 16);
            return cielo << 16 | bloque;
        }
    }

    /** La espuma que salpica al pie de las cascadas (parte 9h): sale hacia fuera y hacia arriba y cae. */
    static final class Espuma extends TextureSheetParticle {
        Espuma(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = true;
            gravity = 0.55F;
            friction = 0.97F;
            lifetime = 14 + random.nextInt(16);
            quadSize = 0.05F + random.nextFloat() * 0.06F;
            xd = dx + (random.nextDouble() - 0.5) * 0.12;
            yd = dy + 0.08 + random.nextDouble() * 0.14;
            zd = dz + (random.nextDouble() - 0.5) * 0.12;
            alpha = 0.85F;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            if (onGround) remove();
            if (age > lifetime - 6) alpha = (lifetime - age) / 6.0F * 0.85F;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    /** Lo que cae: hojas (se mecen y giran), ceniza (despacio) y copos (deprisa, con el viento). */
    static final class Cae extends TextureSheetParticle {
        static final int HOJA = 0, CENIZA = 1, COPO = 2;
        private final int clase;
        private final boolean brilla;
        private final float giro, fase, mecer;
        private int enSuelo;

        Cae(ClientLevel l, double x, double y, double z, SpriteSet s, int clase, boolean brilla) {
            super(l, x, y, z);
            this.clase = clase;
            this.brilla = brilla;
            this.hasPhysics = true;
            this.gravity = 0;
            this.friction = 1;
            this.fase = random.nextFloat() * Mth.TWO_PI;
            switch (clase) {
                case HOJA -> {
                    lifetime = 320 + random.nextInt(220);
                    quadSize = 0.10F + random.nextFloat() * 0.06F;
                    yd = -0.025 - random.nextDouble() * 0.015;
                    giro = (random.nextFloat() - 0.5F) * 0.16F;
                    mecer = 0.035F;
                }
                case CENIZA -> {
                    lifetime = 260 + random.nextInt(200);
                    quadSize = 0.045F + random.nextFloat() * 0.04F;
                    yd = -0.012 - random.nextDouble() * 0.012;
                    giro = (random.nextFloat() - 0.5F) * 0.08F;
                    mecer = 0.012F;
                }
                default -> {
                    lifetime = 160 + random.nextInt(120);
                    quadSize = 0.04F + random.nextFloat() * 0.035F;
                    yd = -0.06 - random.nextDouble() * 0.04;
                    giro = 0;
                    mecer = 0.01F;
                }
            }
            this.roll = random.nextFloat() * Mth.TWO_PI;
            this.oRoll = roll;
            pickSprite(s);
        }

        @Override
        public void tick() {
            xo = x;
            yo = y;
            zo = z;
            oRoll = roll;
            if (age++ >= lifetime) {
                remove();
                return;
            }
            if (enSuelo > 0) {
                // en el suelo: quieto y se va apagando
                if (++enSuelo > 60) remove();
                alpha = 1 - enSuelo / 60.0F;
                return;
            }
            float t = age * 0.07F + fase;
            double viento = clase == COPO ? 0.07 : clase == HOJA ? 0.025 : 0.018;
            xd = AireRegiones.vientoX() * viento + Mth.sin(t) * mecer;
            zd = AireRegiones.vientoZ() * viento + Mth.cos(t * 0.73F) * mecer;
            move(xd, yd, zd);
            roll += giro * (1 + 0.5F * Mth.sin(t * 1.3F));
            if (onGround || (xd != 0 && x == xo && z == zo && y == yo)) enSuelo = 1;
            if (age > lifetime - 30) alpha = (lifetime - age) / 30.0F;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }

        @Override
        protected int getLightColor(float parcial) {
            return brilla ? Math.max(super.getLightColor(parcial), 0xA000A0) : super.getLightColor(parcial);
        }
    }

    /** Lo que flota: brasas (suben), esporas, luciernagas (vagan y laten), fuegos fatuos y polvo de diamante (titila). */
    static final class Flota extends TextureSheetParticle {
        static final int BRASA = 0, ESPORA = 1, LUCIERNAGA = 2, FATUO = 3, POLVO = 4;
        private final int clase;
        private final SpriteSet dibujos;
        private final float fase, latido;
        private double vx, vy, vz;

        Flota(ClientLevel l, double x, double y, double z, SpriteSet s, int clase) {
            super(l, x, y, z);
            this.clase = clase;
            this.dibujos = s;
            this.hasPhysics = clase != BRASA;
            this.gravity = 0;
            this.friction = 1;
            this.fase = random.nextFloat() * Mth.TWO_PI;
            switch (clase) {
                case BRASA -> {
                    lifetime = 50 + random.nextInt(60);
                    quadSize = 0.035F + random.nextFloat() * 0.03F;
                    vy = 0.03 + random.nextDouble() * 0.04;
                    latido = 0.6F;
                }
                case ESPORA -> {
                    lifetime = 180 + random.nextInt(160);
                    quadSize = 0.04F + random.nextFloat() * 0.03F;
                    vy = 0.004;
                    latido = 0.12F;
                }
                case LUCIERNAGA -> {
                    lifetime = 220 + random.nextInt(220);
                    quadSize = 0.06F + random.nextFloat() * 0.04F;
                    latido = 0.09F + random.nextFloat() * 0.05F;
                }
                case FATUO -> {
                    lifetime = 260 + random.nextInt(220);
                    quadSize = 0.13F + random.nextFloat() * 0.08F;
                    latido = 0.05F;
                }
                default -> {
                    lifetime = 70 + random.nextInt(90);
                    quadSize = 0.035F + random.nextFloat() * 0.035F;
                    vy = -0.006;
                    latido = 0.35F + random.nextFloat() * 0.3F;
                }
            }
            pickSprite(s);
            alpha = 0;
        }

        @Override
        public void tick() {
            xo = x;
            yo = y;
            zo = z;
            if (age++ >= lifetime) {
                remove();
                return;
            }
            float t = age * latido + fase;
            switch (clase) {
                case BRASA -> {
                    vx = vx * 0.9 + (random.nextDouble() - 0.5) * 0.012 + AireRegiones.vientoX() * 0.004;
                    vz = vz * 0.9 + (random.nextDouble() - 0.5) * 0.012 + AireRegiones.vientoZ() * 0.004;
                    vy *= 0.985;
                }
                case ESPORA -> {
                    vx = vx * 0.95 + (random.nextDouble() - 0.5) * 0.004 + AireRegiones.vientoX() * 0.0015;
                    vz = vz * 0.95 + (random.nextDouble() - 0.5) * 0.004 + AireRegiones.vientoZ() * 0.0015;
                    vy = 0.004 * Mth.sin(t * 0.5F);
                }
                case LUCIERNAGA -> {
                    // vagan: un rumbo que gira poco a poco
                    vx = vx * 0.92 + (random.nextDouble() - 0.5) * 0.012;
                    vz = vz * 0.92 + (random.nextDouble() - 0.5) * 0.012;
                    vy = vy * 0.9 + (random.nextDouble() - 0.5) * 0.008;
                }
                case FATUO -> {
                    vx = vx * 0.96 + (random.nextDouble() - 0.5) * 0.004;
                    vz = vz * 0.96 + (random.nextDouble() - 0.5) * 0.004;
                    vy = 0.01 * Mth.sin(t);
                }
                default -> {
                    vx = vx * 0.95 + AireRegiones.vientoX() * 0.002;
                    vz = vz * 0.95 + AireRegiones.vientoZ() * 0.002;
                    vy = -0.006;
                    if (random.nextInt(8) == 0) pickSprite(dibujos);
                }
            }
            move(vx, vy, vz);
            float entra = Math.min(1, age / 20.0F), sale = Math.min(1, (lifetime - age) / 30.0F);
            float luz = switch (clase) {
                case BRASA -> (age / 2) % 3 == 0 ? 0.55F : 1.0F;
                case LUCIERNAGA -> 0.25F + 0.75F * Math.max(0, Mth.sin(t));
                case FATUO -> 0.45F + 0.25F * Mth.sin(t);
                case POLVO -> 0.2F + 0.8F * Math.max(0, Mth.sin(t));
                default -> 0.85F;
            };
            alpha = entra * sale * luz;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }

        @Override
        protected int getLightColor(float parcial) {
            return PLENA_LUZ;
        }
    }
}
