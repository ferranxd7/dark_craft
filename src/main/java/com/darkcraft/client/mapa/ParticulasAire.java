package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Aire;
import com.darkcraft.mapa.Terreno;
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
        e.registerSpriteSet(Aire.tipo("anillo"), s -> (t, l, x, y, z, dx, dy, dz) -> new Anillo(l, x, y, z, dx, s));
        e.registerSpriteSet(Aire.tipo("niebla_baja"), s -> (t, l, x, y, z, dx, dy, dz) -> new NieblaBaja(l, x, y, z, dx, dz, s));
        e.registerSpriteSet(Aire.tipo("rompiente"), s -> (t, l, x, y, z, dx, dy, dz) -> new Rompiente(l, x, y, z, dx, dy, dz, s));
        e.registerSpriteSet(Aire.tipo("arena"), s -> (t, l, x, y, z, dx, dy, dz) -> new Arena(l, x, y, z, s));
        e.registerSpriteSet(Aire.tipo("bruma_alta"), s -> (t, l, x, y, z, dx, dy, dz) -> new BrumaAlta(l, x, y, z, dx, dz, s));
        e.registerSpriteSet(Aire.tipo("gaviota"), s -> (t, l, x, y, z, dx, dy, dz) -> new Gaviota(l, x, y, z, s));
    }

    /**
     * Las gaviotas de la Ciudad Portuaria (parte 10o, respuesta 44): vuelan en circulos amplios sobre el puerto, el mar y los
     * acantilados (el centro se va despacio con el viento), suben y bajan un poco, baten las alas a ratos y planean (la "M");
     * aparecen y se van poco a poco. Las pone {@link AireRegiones} (de dia).
     */
    public static final class Gaviota extends TextureSheetParticle {
        static final java.util.List<Gaviota> VIVAS = new java.util.ArrayList<>();
        private final SpriteSet dibujos;
        private final double radio, vel, fase, y0;
        private double cx, cz, ang;
        private int planea, aleteo;
        private final long nace;

        static int vivas(long ahora) {
            VIVAS.removeIf(g -> !g.isAlive() || ahora - g.nace > g.lifetime + 40);
            return VIVAS.size();
        }

        Gaviota(ClientLevel l, double x, double y, double z, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = false;
            gravity = 0;
            friction = 1;
            lifetime = 900 + random.nextInt(1100);
            quadSize = 0.36F + random.nextFloat() * 0.16F;
            radio = 8 + random.nextDouble() * 26;
            // (unos 10 a 16 bloques por segundo; hacia un lado o hacia el otro)
            vel = (0.5 + random.nextDouble() * 0.3) / radio * (random.nextBoolean() ? 1 : -1);
            ang = random.nextDouble() * Math.PI * 2;
            cx = x - Math.cos(ang) * radio;
            cz = z - Math.sin(ang) * radio;
            fase = random.nextDouble() * 100;
            y0 = y;
            dibujos = s;
            setSprite(s.get(1, 3));
            alpha = 0;
            nace = l.getGameTime();
            VIVAS.add(this);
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
            // (parte 12g: de noche se van —en tres segundos se apagan—; las puestas de dia seguian volando de noche y con Luz
            // Áurea se veian como siluetas negras contra el cielo: build 136)
            if (lifetime - age > 60 && level.getStarBrightness(1.0F) > 0.12F) lifetime = age + 60;
            ang += vel;
            cx += AireRegiones.vientoX() * 0.006;
            cz += AireRegiones.vientoZ() * 0.006;
            double nx = cx + Math.cos(ang) * radio, nz = cz + Math.sin(ang) * radio;
            double ny = y0 + 3.5 * Math.sin(age * 0.011 + fase) + 1.2 * Math.sin(age * 0.047 + fase * 2);
            setPos(nx, ny, nz);
            // las alas: tandas de aleteo (cuatro dibujos, uno cada dos ticks) y ratos planeando con la "M"
            if (planea > 0) {
                planea--;
                setSprite(dibujos.get(1, 3));
            } else {
                aleteo++;
                int k = (aleteo / 2) & 3;
                setSprite(dibujos.get(k, 3));
                if (k == 1 && random.nextFloat() < 0.04F) planea = 30 + random.nextInt(110);
            }
            alpha = Math.min(1, age / 60.0F) * Math.min(1, (lifetime - age) / 60.0F);
        }

        @Override
        public boolean shouldCull() {
            return false;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    /**
     * La bruma en lo alto de los muros y de los pilares de la Cienaga de Morvos sin shaders (parte 10n, respuesta 11: "niebla
     * en lo alto"; 17: "niebla suave"): jirones enormes (de 25 a 60 bloques de ancho), muy transparentes, que se tienden sobre
     * las cimas y se van con el viento; como la niebla baja, una banda que solo gira de lado hacia la camara. La pone
     * {@link BrumaMorvos}.
     */
    public static final class BrumaAlta extends TextureSheetParticle {
        static final java.util.List<BrumaAlta> VIVAS = new java.util.ArrayList<>();
        private final float maxAlfa;
        private final long nace;
        private float alfa;

        static int vivas(long ahora) {
            VIVAS.removeIf(n -> !n.isAlive() || ahora - n.nace > n.lifetime + 40);
            return VIVAS.size();
        }

        BrumaAlta(ClientLevel l, double x, double y, double z, double dx, double dz, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = false;
            gravity = 0;
            friction = 1;
            lifetime = 900 + random.nextInt(700);
            quadSize = 5F + random.nextFloat() * 7F;
            maxAlfa = 0.07F + random.nextFloat() * 0.07F;
            alpha = 0;
            xd = dx;
            yd = 0;
            zd = dz;
            rCol = 0.86F;
            gCol = 0.90F;
            bCol = 0.86F;
            pickSprite(s);
            nace = l.getGameTime();
            VIVAS.add(this);
        }

        @Override
        public void tick() {
            super.tick();
            xd = xd * 0.99 + AireRegiones.vientoX() * 0.0012;
            zd = zd * 0.99 + AireRegiones.vientoZ() * 0.0012;
            alfa = maxAlfa * Math.min(1, age / 160.0F) * Math.min(1, (lifetime - age) / 200.0F);
        }

        @Override
        public void render(com.mojang.blaze3d.vertex.VertexConsumer vc, net.minecraft.client.Camera camara, float parcial) {
            net.minecraft.world.phys.Vec3 c = camara.getPosition();
            float fx = (float) (Mth.lerp(parcial, xo, x) - c.x), fy = (float) (Mth.lerp(parcial, yo, y) - c.y),
                    fz = (float) (Mth.lerp(parcial, zo, z) - c.z);
            float d = Mth.sqrt(fx * fx + fy * fy + fz * fz);
            // se apaga al acercarse (dentro de ella no se ve nada)
            float cerca = Mth.clamp((d - 6F) / 30F, 0, 1);
            alpha = alfa * cerca * cerca * (3 - 2 * cerca);
            if (alpha <= 0.003F) return;
            float h = Mth.sqrt(fx * fx + fz * fz);
            if (h < 0.01F) return;
            float ex = fz / h, ez = -fx / h;
            float an = quadSize * 2.6F, al = quadSize * 0.55F;
            float u0 = getU0(), u1 = getU1(), v0 = getV0(), v1 = getV1();
            int luz = getLightColor(parcial);
            float ax = fx - ex * an, az = fz - ez * an, bx = fx + ex * an, bz = fz + ez * an;
            vc.vertex(ax, fy - al, az).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(ax, fy + al, az).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy + al, bz).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy - al, bz).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy - al, bz).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy + al, bz).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(ax, fy + al, az).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(ax, fy - al, az).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
        }

        @Override
        protected int getLightColor(float parcial) {
            // la luz del cielo entera (en lo alto no hay nada que la tape; y asi tambien sobre los chunks que no estan cargados)
            return 0xF00000;
        }

        @Override
        public boolean shouldCull() {
            return false;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    /**
     * La espuma de una ola que rompe contra la costa (fase 3, {@link Olas}): un borbollon de espuma que salta hacia arriba y
     * hacia el mar, crece, cae y se deshace; mas grande cuanto mas fuerte rompe (la fuerza va en lo que sube, {@code dy}).
     */
    /**
     * La tormenta de arena del Yermo de Arena (30-11-2026, la pone {@link TormentaArena}): granos que vuelan deprisa con el
     * viento a ras de suelo (rayitas) y, una de cada cinco, una racha de polvo grande y muy transparente que pasa mas despacio.
     * Del color de la arena dorada (parte 10h; antes, el de la ceniza parda del Yermo de Ceniza).
     */
    static final class Arena extends TextureSheetParticle {
        private final boolean racha;
        private final float maxAlfa;
        private final double rapidez;

        Arena(ClientLevel l, double x, double y, double z, SpriteSet s) {
            super(l, x, y, z);
            racha = random.nextFloat() < 0.2F;
            hasPhysics = false;
            gravity = 0;
            friction = 1;
            if (racha) {
                lifetime = 70 + random.nextInt(70);
                quadSize = 1.4F + random.nextFloat() * 1.8F;
                maxAlfa = 0.05F + random.nextFloat() * 0.06F;
                rapidez = 0.16 + random.nextDouble() * 0.08;
                setSprite(s.get(3, 3));
            } else {
                lifetime = 24 + random.nextInt(30);
                quadSize = 0.07F + random.nextFloat() * 0.09F;
                maxAlfa = 0.35F + random.nextFloat() * 0.35F;
                rapidez = 0.38 + random.nextDouble() * 0.22;
                setSprite(s.get(random.nextInt(3), 3));
            }
            float g = 0.88F + random.nextFloat() * 0.12F;
            rCol = 0.86F * g;
            gCol = 0.72F * g;
            bCol = 0.50F * g;
            xd = AireRegiones.vientoX() * rapidez;
            zd = AireRegiones.vientoZ() * rapidez;
            yd = (random.nextDouble() - 0.35) * 0.02;
            alpha = 0;
        }

        @Override
        public void tick() {
            super.tick();
            // con el viento (las rachas suben y bajan un poco)
            xd = xd * 0.9 + AireRegiones.vientoX() * rapidez * 0.1;
            zd = zd * 0.9 + AireRegiones.vientoZ() * rapidez * 0.1;
            yd = yd * 0.9 + (random.nextDouble() - 0.5) * (racha ? 0.004 : 0.01);
            alpha = maxAlfa * Math.min(1, age / 6.0F) * Math.min(1, (lifetime - age) / 12.0F);
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    static final class Rompiente extends TextureSheetParticle {
        private final float tam0, tam1, maxAlfa;

        Rompiente(ClientLevel l, double x, double y, double z, double dx, double dy, double dz, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = false;
            gravity = 0.32F;
            friction = 0.93F;
            lifetime = 16 + random.nextInt(14);
            float f = (float) Mth.clamp(dy / 0.3, 0.3, 1.6);
            tam0 = (0.30F + random.nextFloat() * 0.25F) * (0.7F + 0.5F * f);
            tam1 = tam0 * (1.5F + random.nextFloat() * 0.5F);
            quadSize = tam0;
            maxAlfa = 0.75F + random.nextFloat() * 0.2F;
            alpha = maxAlfa;
            xd = dx + (random.nextDouble() - 0.5) * 0.05;
            yd = dy;
            zd = dz + (random.nextDouble() - 0.5) * 0.05;
            roll = random.nextFloat() * Mth.TWO_PI;
            oRoll = roll;
            pickSprite(s);
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) age / lifetime;
            quadSize = Mth.lerp((float) Math.sqrt(t), tam0, tam1);
            alpha = maxAlfa * (1 - t * t);
            if (y < Terreno.MAR + 0.6 && yd < 0) {
                // al caer al mar se queda flotando y se deshace
                yd = 0;
                y = Terreno.MAR + 0.6;
                xd *= 0.5;
                zd *= 0.5;
            }
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }

        @Override
        protected int getLightColor(float parcial) {
            int l = super.getLightColor(parcial);
            int cielo = Math.min(240, ((l >> 16) & 0xFF) + 24), bloque = Math.min(240, (l & 0xFF) + 8);
            return cielo << 16 | bloque;
        }
    }

    /**
     * Una onda en el agua o en el suelo encharcado (parte 9k): un aro tumbado (no mira a la camara) que se abre y se apaga;
     * {@code tam}: lo que se abre (0 = el de una gota de lluvia; los pasos, mas).
     */
    static final class Anillo extends TextureSheetParticle {
        private final float tam0, tam1;

        Anillo(ClientLevel l, double x, double y, double z, double tam, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = false;
            gravity = 0;
            lifetime = 12 + random.nextInt(8);
            tam1 = tam > 0 ? (float) tam : 0.16F + random.nextFloat() * 0.14F;
            tam0 = tam1 * 0.12F;
            quadSize = tam0;
            alpha = 0.6F;
            rCol = 0.86F;
            gCol = 0.9F;
            bCol = 0.92F;
            xd = yd = zd = 0;
            pickSprite(s);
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
            float t = (float) age / lifetime;
            quadSize = Mth.lerp((float) Math.sqrt(t), tam0, tam1);
            alpha = 0.6F * (1 - t) * (1 - t);
        }

        @Override
        public void render(com.mojang.blaze3d.vertex.VertexConsumer vc, net.minecraft.client.Camera camara, float parcial) {
            net.minecraft.world.phys.Vec3 c = camara.getPosition();
            float px = (float) (Mth.lerp(parcial, xo, x) - c.x()), py = (float) (Mth.lerp(parcial, yo, y) - c.y()),
                    pz = (float) (Mth.lerp(parcial, zo, z) - c.z());
            float r = getQuadSize(parcial);
            float u0 = getU0(), u1 = getU1(), v0 = getV0(), v1 = getV1();
            int luz = getLightColor(parcial);
            // tumbado y por las dos caras (se ve desde arriba y desde abajo del agua)
            vc.vertex(px - r, py, pz - r).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px - r, py, pz + r).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px + r, py, pz + r).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px + r, py, pz - r).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px + r, py, pz - r).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px + r, py, pz + r).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px - r, py, pz + r).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(px - r, py, pz - r).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
    }

    /**
     * La niebla a ras de suelo de la cienaga sin shaders (parte 9k): jirones grandes y blandos que van con el viento, muy
     * transparentes (muchos juntos hacen la niebla). Se apagan al acercarse a la camara (si no, desde dentro de uno se veia
     * una mancha que lo tapaba todo, como dentro de las nubes) y de lejos los deja la niebla del juego.
     */
    public static final class NieblaBaja extends TextureSheetParticle {
        /** Las que hay ahora (las pone {@link Charcos} hasta un maximo; las que el juego quita sin avisar —al cambiar de
         *  mundo, si hay demasiadas— se olvidan cuando ya tendrian que haberse ido). */
        static final java.util.List<NieblaBaja> VIVAS = new java.util.ArrayList<>();
        private final float maxAlfa;
        private final long nace;
        private float alfa;

        static int vivas(long ahora) {
            VIVAS.removeIf(n -> !n.isAlive() || ahora - n.nace > n.lifetime + 40);
            return VIVAS.size();
        }

        NieblaBaja(ClientLevel l, double x, double y, double z, double dx, double dz, SpriteSet s) {
            super(l, x, y, z);
            hasPhysics = false;
            gravity = 0;
            friction = 1;
            lifetime = 320 + random.nextInt(300);
            quadSize = 2.6F + random.nextFloat() * 2.4F;
            maxAlfa = 0.05F + random.nextFloat() * 0.05F;
            alpha = 0;
            xd = dx;
            yd = 0;
            zd = dz;
            rCol = 0.74F;
            gCol = 0.80F;
            bCol = 0.70F;
            pickSprite(s);
            nace = l.getGameTime();
            VIVAS.add(this);
        }

        @Override
        public void tick() {
            super.tick();
            xd = xd * 0.98 + AireRegiones.vientoX() * 0.0005;
            zd = zd * 0.98 + AireRegiones.vientoZ() * 0.0005;
            alfa = maxAlfa * Math.min(1, age / 70.0F) * Math.min(1, (lifetime - age) / 90.0F);
        }

        /**
         * Una banda ancha y baja (2,4 veces mas ancha que el lado de la particula y 0,7 de alto) que solo gira de lado hacia la
         * camara: asi es un jiron tendido sobre el suelo y no una bola gris (con la cara de siempre a la camara se veian
         * borrones redondos). Se apaga al acercarse.
         */
        @Override
        public void render(com.mojang.blaze3d.vertex.VertexConsumer vc, net.minecraft.client.Camera camara, float parcial) {
            net.minecraft.world.phys.Vec3 c = camara.getPosition();
            float fx = (float) (Mth.lerp(parcial, xo, x) - c.x), fy = (float) (Mth.lerp(parcial, yo, y) - c.y),
                    fz = (float) (Mth.lerp(parcial, zo, z) - c.z);
            float d = Mth.sqrt(fx * fx + fy * fy + fz * fz);
            float cerca = Mth.clamp((d - 2.5F) / 10F, 0, 1);
            alpha = alfa * cerca * cerca * (3 - 2 * cerca);
            if (alpha <= 0.003F) return;
            float h = Mth.sqrt(fx * fx + fz * fz);
            if (h < 0.01F) return;
            float ex = fz / h, ez = -fx / h;          // de lado, en horizontal
            float an = quadSize * 2.4F, al = quadSize * 0.7F;
            float u0 = getU0(), u1 = getU1(), v0 = getV0(), v1 = getV1();
            int luz = getLightColor(parcial);
            float ax = fx - ex * an, az = fz - ez * an, bx = fx + ex * an, bz = fz + ez * an;
            vc.vertex(ax, fy - al, az).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(ax, fy + al, az).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy + al, bz).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy - al, bz).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            // y por detras (por si el juego quita las caras de atras)
            vc.vertex(bx, fy - al, bz).uv(u0, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(bx, fy + al, bz).uv(u0, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(ax, fy + al, az).uv(u1, v0).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
            vc.vertex(ax, fy - al, az).uv(u1, v1).color(rCol, gCol, bCol, alpha).uv2(luz).endVertex();
        }

        @Override
        public boolean shouldCull() {
            // es grande: que no la quite el juego cuando su centro se sale de la pantalla
            return false;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
        }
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
