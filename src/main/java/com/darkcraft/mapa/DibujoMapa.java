package com.darkcraft.mapa;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.InputStream;

/**
 * El terreno dibujado desde arriba (para revisar sin abrir el juego: la prueba del servidor y {@code tools/mapa/java}): cada
 * columna con el color medio de la textura de lo que tiene encima, la luz del noroeste y el agua del color de su bioma.
 * Solo Java.
 */
public final class DibujoMapa {
    private final Terreno T;
    private final int[] color = new int[Terreno.MATERIALES.length];
    private int colorCopa = 0xe0b030, colorCorteza = 0xd0c090;

    /** {@code texturas}: la carpeta de las texturas de los bloques, o null para leerlas del jar. */
    public DibujoMapa(Terreno t, String texturas) {
        T = t;
        for (int i = 0; i < color.length; i++) {
            String id = Terreno.MATERIALES[i];
            int c = 0x808080;
            if (id.equals("minecraft:water")) c = 0x2f5070;
            else if (id.equals("minecraft:lava")) c = 0xff6a10;
            else if (id.equals("minecraft:air")) c = 0;
            else {
                String n = id.substring(id.indexOf(':') + 1);
                if (n.equals("nieve_capa")) n = "nieve";
                if (n.equals("ceniza_capa")) n = "ceniza";
                // el suelo encharcado (parte 9k): el de debajo visto a traves de la lamina de agua
                boolean agua = n.endsWith("_encharcado") || n.endsWith("_encharcada");
                if (agua) n = n.substring(0, n.lastIndexOf('_'));
                for (String f : new String[]{n + "_arriba.png", n + ".png", n + "_lado.png"}) {
                    BufferedImage im = leer(texturas, f);
                    if (im != null) {
                        c = media(im);
                        break;
                    }
                }
                if (agua) c = mezcla(c, 0x3a4a2a, 0.55);
            }
            color[i] = c;
        }
        BufferedImage im = leer(texturas, "hojas_aureo_copa.png");
        if (im != null) colorCopa = media(im);
        im = leer(texturas, "corteza_aureo.png");
        if (im != null) colorCorteza = media(im);
    }

    private static BufferedImage leer(String carpeta, String f) {
        try {
            if (carpeta != null) {
                File fi = new File(carpeta, f);
                return fi.exists() ? ImageIO.read(fi) : null;
            }
            try (InputStream in = DibujoMapa.class.getResourceAsStream("/assets/darkcraft/textures/block/" + f)) {
                return in == null ? null : ImageIO.read(in);
            }
        } catch (Exception e) {
            return null;
        }
    }

    private static int media(BufferedImage im) {
        long r = 0, g = 0, b = 0, n = 0;
        int lado = Math.min(im.getHeight(), im.getWidth());
        for (int y = 0; y < lado; y++)
            for (int x = 0; x < im.getWidth(); x++) {
                int p = im.getRGB(x, y);
                if ((p >>> 24) < 128) continue;
                r += (p >> 16) & 255;
                g += (p >> 8) & 255;
                b += p & 255;
                n++;
            }
        return n == 0 ? 0x808080 : (int) (r / n) << 16 | (int) (g / n) << 8 | (int) (b / n);
    }

    /** El color medio de la textura de un bloque cualquiera por su id (la de arriba, la entera o la del lado). */
    public static int colorDe(String id, String texturas) {
        if (id.equals("minecraft:water")) return 0x2f5070;
        if (id.equals("minecraft:lava")) return 0xff6a10;
        String n = id.substring(id.indexOf(':') + 1);
        for (String f : new String[]{n + "_arriba.png", n + ".png", n + "_lado.png", n + "_tapa.png"}) {
            BufferedImage im = leer(texturas, f);
            if (im != null) return media(im);
        }
        return 0x808080;
    }

    public int color(int material) {
        return color[material];
    }

    static int luz(int c, double f) {
        int r = (int) Math.max(0, Math.min(255, ((c >> 16) & 255) * f));
        int g = (int) Math.max(0, Math.min(255, ((c >> 8) & 255) * f));
        int b = (int) Math.max(0, Math.min(255, (c & 255) * f));
        return r << 16 | g << 8 | b;
    }

    static int mezcla(int c, int d, double t) {
        int r = (int) (((c >> 16) & 255) * (1 - t) + ((d >> 16) & 255) * t);
        int g = (int) (((c >> 8) & 255) * (1 - t) + ((d >> 8) & 255) * t);
        int b = (int) ((c & 255) * (1 - t) + (d & 255) * t);
        return r << 16 | g << 8 | b;
    }

    /** El color de una columna vista desde arriba (con su luz). */
    public int pixel(Terreno.Columna c, double luz) {
        if (c.lava > c.yTop + 1) return color[Terreno.LAVA];
        int top = c.encima != Terreno.AIRE ? c.encima : c.arriba;
        int col = luz(color[top], luz);
        if (c.agua > c.yTop + 1) {
            int prof = c.agua - c.yTop - 1;
            int agua = c.helada ? color[Terreno.HIELO] : aguaDe(c.bioma);
            col = mezcla(col, agua, c.helada ? 0.9 : Math.min(0.92, 0.45 + prof * 0.04));
        }
        return col;
    }

    public static int aguaDe(int bioma) {
        if (bioma < DatosContinente.REGIONES.length) return DatosContinente.REGIONES[bioma].agua();
        // (parte 10o: la bahia turquesa y el mar azul de delante de la Ciudad Portuaria)
        if (bioma == Terreno.BIOMA_BAHIA) return 0x2fc4c8;
        if (bioma == Terreno.BIOMA_ALTAMAR) return 0x1f6fd0;
        if (bioma == Terreno.BIOMA_CASCADA_PUERTO) return 0xe4f2f4;
        return bioma == Terreno.BIOMA_MAR ? 0x2f4a5e : 0x506a80;
    }

    /** El continente entero desde arriba, {@code ppb} pixeles por bloque (0,05 = 1.200 x 1.200). */
    public BufferedImage general(double ppb) {
        int w = (int) Math.round(DatosContinente.LADO * ppb);
        double paso = 1 / ppb;
        BufferedImage im = new BufferedImage(w, w, BufferedImage.TYPE_INT_RGB);
        double[] fila = new double[w], ant = new double[w];
        for (int i = 0; i < w; i++) {
            double z = -Mapa.MITAD + (i + 0.5) * paso;
            for (int j = 0; j < w; j++) {
                double x = -Mapa.MITAD + (j + 0.5) * paso;
                Terreno.Columna c = T.columna((int) Math.floor(x), (int) Math.floor(z));
                double alto = c.alto;
                int[] arbol = Math.abs(x - ArbolAureo.CX) < 1300 && Math.abs(z - ArbolAureo.CZ) < 1300
                        ? ArbolAureo.get().cimaEn(x, z) : null;
                if (arbol != null && arbol[0] > alto) alto = arbol[0];
                fila[j] = alto;
                double hO = j > 0 ? fila[j - 1] : alto, hN = i > 0 ? ant[j] : alto;
                double g = ((alto - hO) + (alto - hN)) / paso;
                double luz = Math.max(0.35, Math.min(1.35, 1 + g * 0.9));
                if (arbol != null && arbol[0] > c.alto)
                    im.setRGB(j, i, luz(arbol[1] == ArbolAureo.CORTEZA ? colorCorteza : colorCopa, Math.max(0.6, Math.min(1.25, luz))));
                else im.setRGB(j, i, pixel(c, luz));
            }
            double[] t = ant;
            ant = fila;
            fila = t;
        }
        return im;
    }

    /** Un trozo bloque a bloque (por chunks, como el juego), de {@code lado} x {@code lado} desde (x0, z0). */
    public BufferedImage trozo(int x0, int z0, int lado) {
        Terreno.Columna[] todo = new Terreno.Columna[lado * lado];
        for (int cz = Math.floorDiv(z0, 16); cz <= Math.floorDiv(z0 + lado - 1, 16); cz++)
            for (int cx = Math.floorDiv(x0, 16); cx <= Math.floorDiv(x0 + lado - 1, 16); cx++) {
                Terreno.Columna[] buf = new Terreno.Columna[256];
                T.chunk(cx, cz, buf);
                for (int k = 0; k < 256; k++) {
                    int x = cx * 16 + (k & 15) - x0, z = cz * 16 + (k >> 4) - z0;
                    if (x >= 0 && z >= 0 && x < lado && z < lado) todo[z * lado + x] = buf[k];
                }
            }
        BufferedImage im = new BufferedImage(lado, lado, BufferedImage.TYPE_INT_RGB);
        for (int z = 0; z < lado; z++)
            for (int x = 0; x < lado; x++) {
                Terreno.Columna c = todo[z * lado + x];
                int hc = Terreno.cima(c);
                int hO = x > 0 ? Terreno.cima(todo[z * lado + x - 1]) : hc, hN = z > 0 ? Terreno.cima(todo[(z - 1) * lado + x]) : hc;
                double g = (hc - hO) + (hc - hN);
                im.setRGB(x, z, pixel(c, Math.max(0.45, Math.min(1.3, 1 + g * 0.12))));
            }
        return im;
    }
}
