package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.client.renderer.texture.MipmapGenerator;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/**
 * Una textura de los barcos (parte 11a) suelta, fuera del atlas: asi se repite (las caras de los barcos van de varios bloques
 * de largo y la textura se repite cada bloque, con las uv del mundo) y tiene sus mipmaps (de lejos no hace aguas). Es la de un
 * bloque ({@code darkcraft:block/...}) o una propia de los barcos ({@code darkcraft:barco/...}); de las animadas, el primer
 * fotograma. Tambien las de los enemigos ({@code darkcraft:entity/...}), que pueden ser mas anchas que altas (el caballero
 * acorazado, 1024 x 512).
 */
public final class TexturaBarco extends AbstractTexture {
    private static final Map<String, ResourceLocation> HECHAS = new HashMap<>();

    /** La textura (registrada la primera vez) de {@code nombre} ("darkcraft:block/madera_negra"). */
    public static ResourceLocation de(String nombre) {
        ResourceLocation r = HECHAS.get(nombre);
        if (r == null) {
            ResourceLocation n = new ResourceLocation(nombre);
            ResourceLocation png = new ResourceLocation(n.getNamespace(), "textures/" + n.getPath() + ".png");
            r = new ResourceLocation(DarkCraftMod.MODID, "barco_textura/" + n.getNamespace() + "/" + n.getPath());
            Minecraft.getInstance().getTextureManager().register(r, new TexturaBarco(png));
            HECHAS.put(nombre, r);
        }
        return r;
    }

    /** Tras recargar los recursos, se vuelven a registrar. */
    public static void olvidar() {
        HECHAS.clear();
    }

    private final ResourceLocation png;
    private boolean conMipmaps;

    private TexturaBarco(ResourceLocation png) {
        this.png = png;
    }

    @Override
    public void load(ResourceManager rm) throws IOException {
        NativeImage base;
        try (InputStream in = rm.open(png)) {
            base = NativeImage.read(NativeImage.Format.RGBA, in);
        } catch (IOException e) {
            throw e;
        } catch (Exception e) {
            throw new IOException("no se puede leer " + png, e);
        }
        try {
            int w = base.getWidth(), h = base.getHeight();
            // (las animadas, una tira de fotogramas cuadrados de arriba abajo: el primero)
            if (h > w) {
                NativeImage f = new NativeImage(NativeImage.Format.RGBA, w, w, false);
                for (int y = 0; y < w; y++)
                    for (int x = 0; x < w; x++) f.setPixelRGBA(x, y, base.getPixelRGBA(x, y));
                base.close();
                base = f;
                h = w;
            }
            final int alto = h;
            int niveles = Math.max(0, Integer.numberOfTrailingZeros(Math.min(w, h)) - 3);
            NativeImage[] mips = MipmapGenerator.generateMipLevels(new NativeImage[]{base}, niveles);
            if (RenderSystem.isOnRenderThreadOrInit()) subir(mips, niveles, w, alto);
            else RenderSystem.recordRenderCall(() -> subir(mips, niveles, w, alto));
        } catch (Exception e) {
            base.close();
            throw new IOException("no se puede preparar " + png, e);
        }
    }

    private void subir(NativeImage[] mips, int niveles, int w, int h) {
        conMipmaps = niveles > 0;
        TextureUtil.prepareImage(getId(), niveles, w, h);
        for (int i = 0; i <= niveles; i++)
            mips[i].upload(i, 0, 0, 0, 0, mips[i].getWidth(), mips[i].getHeight(), false, false, niveles > 0, true);
    }

    /** Siempre con mipmaps (los tipos de dibujo de las entidades piden la textura sin ellos). */
    @Override
    public void setFilter(boolean blur, boolean mipmap) {
        super.setFilter(false, conMipmaps);
    }
}
