package com.darkcraft.mapa;

/**
 * El diseno del continente (las Tierras Veladas) que no va en los mapas: lo escribe {@code tools/mapa/exportar.py} desde
 * {@code tools/mapa/continente.py}. NO TOCAR A MANO: se cambia el diseno y se vuelve a pasar.
 */
public final class DatosContinente {
    private DatosContinente() {}

    /** Bloques de lado (de -LADO/2 a LADO/2), el mar (el agua llega hasta y = MAR - 1) y el mundo (de MIN_Y a MIN_Y + ALTO - 1). */
    public static final int LADO = 24000, MAR = 64, MIN_Y = -64, ALTO = 2096;
    /** Al norte de esto, los Dientes del Mundo. */
    public static final int DIENTES_Z = -10500;
    public static final int ARBOL_X = 600, ARBOL_Z = -1800;
    public static final int PRISION_X = -8250, PRISION_Z = 8250;

    /** semillas: x, z y radio extra (cada sitio es de la semilla mas cercana, restando su radio). */
    public record Region(String id, String nombre, String en, int[][] semillas, String relieve, int base, int cima,
                         float bosque, String costa, int agua) {}

    public static final Region[] REGIONES = {
        new Region("prados", "Prados de Velmora", "Velmora Meadows", new int[][]{{-4200, 5000, 1300}, {-6800, 6400, 800}, {-2200, 6800, 500}}, "colinas", 72, 150, 0.22F, "acantilado", 0x3a5a6e),
        new Region("hondaraiz", "Bosque de Hondaraíz", "Hondaraiz Forest", new int[][]{{100, 9900, 900}, {-1100, 8700, 300}, {1300, 8900, 400}}, "colinas", 70, 190, 0.92F, "acantilado", 0x2f4f45),
        new Region("ecos", "Valle de los Ecos", "Vale of Echoes", new int[][]{{-4700, 2500, 450}}, "valle", 80, 300, 0.08F, "acantilado", 0x3d4f5c),
        new Region("aurelia", "Lago de Aurelia", "Aurelia Lake", new int[][]{{-7600, -400, 1500}, {-8800, 2000, 500}, {-5600, 1300, 400}}, "lago", 74, 130, 0.15F, "playa", 0x2f5f7e),
        new Region("sauceluto", "Riberas de Sauceluto", "Willowlute Banks", new int[][]{{-8900, -4600, 600}, {-7100, -5300, 300}}, "valle", 70, 320, 0.5F, "playa", 0x34525a),
        new Region("cefiro", "Agujas de Céfiro", "Zephyr Spires", new int[][]{{-10200, 3500, 450}}, "agujas", 70, 700, 0.15F, "acantilado", 0x4a7080),
        new Region("altiplano", "Altiplano de Orvanne", "Orvanne Plateau", new int[][]{{-1400, -2600, 1100}, {1600, -3800, 600}, {-3400, -800, 600}, {1200, 400, 500}}, "meseta", 350, 480, 0.32F, "acantilado", 0x3f5a66),
        new Region("corazon", "Corazón Áureo", "Golden Heart", new int[][]{{600, -1800, 650}}, "otero", 440, 560, 0.0F, "acantilado", 0x5a6a5a),
        new Region("lithar", "Bosque Petrificado de Lithar", "Lithar Petrified Wood", new int[][]{{-3900, -4400, 420}}, "meseta_alta", 410, 500, 0.75F, "acantilado", 0x4a5560),
        new Region("fragua", "Monte Fragua", "Mount Forge", new int[][]{{-6000, -7600, 900}}, "volcan", 200, 1400, 0.0F, "acantilado", 0x3a3030),
        new Region("yermo", "Yermo de Ceniza", "Ashen Waste", new int[][]{{-9400, -7800, 600}, {-8600, -10000, 400}}, "dunas", 80, 200, 0.0F, "playa", 0x3a3e40),
        new Region("ferrogris", "Montes de Ferrogrís", "Irongrey Mountains", new int[][]{{-1000, -6000, 700}, {-2400, -8000, 500}}, "montanas", 420, 1100, 0.12F, "acantilado", 0x3a4450),
        new Region("cumbres", "Cumbres de Nevermar", "Nevermar Peaks", new int[][]{{2600, -7400, 1400}, {5000, -6000, 700}, {400, -9600, 700}}, "montanas", 700, 2000, 0.05F, "acantilado", 0x506a80),
        new Region("escarcha", "Campos de Escarcha", "Rimefields", new int[][]{{7800, -8800, 900}, {5400, -10000, 400}, {9800, -7200, 300}}, "tundra", 220, 330, 0.1F, "acantilado", 0x4a6a80),
        new Region("paramo", "Páramo Carmesí", "Crimson Moor", new int[][]{{6600, 1800, 1300}, {9000, -400, 600}, {4400, 3200, 400}}, "colinas", 90, 230, 0.14F, "acantilado", 0x5a2a28),
        new Region("gargantas", "Gargantas de Hiel", "Gall Gorges", new int[][]{{7600, -3600, 1000}, {9800, -5000, 400}}, "gargantas", 90, 300, 0.04F, "acantilado", 0x4a5a3a),
        new Region("vael", "Penumbra de Vael", "Vael Twilight", new int[][]{{3800, -1400, 700}, {4200, -4200, 400}}, "colinas", 150, 330, 0.85F, "acantilado", 0x2a2a4a),
        new Region("cienaga", "Ciénaga de Morvos", "Morvos Mire", new int[][]{{7400, 6800, 1100}, {9200, 4600, 400}, {5600, 8600, 400}}, "cienaga", 56, 70, 0.5F, "marisma", 0x3a4a2a),
        new Region("brezales", "Brezales de los Túmulos", "Barrow Heaths", new int[][]{{1800, 5400, 900}, {3400, 7600, 400}}, "brezal", 90, 230, 0.08F, "acantilado", 0x3a3a4a)
    };

    /** El nivel del agua de cada lago (el agua llega hasta nivel - 1) y si es de hielo. */
    public record Lago(String nombre, int nivel, boolean helado) {}

    public static final Lago[] LAGOS = {
        new Lago("Lago de Aurelia", 72, false),
        new Lago("Lago Helado", 287, true),
        new Lago("Ojo de Hondaraíz", 117, false),
        new Lago("Lago Velado", 100, false)
    };

    /** Las subidas a la meseta: de (x0, z0) a (x1, z1). */
    public record Subida(String nombre, int x0, int z0, int x1, int z1, int ancho) {}

    public static final Subida[] SUBIDAS = {
        new Subida("Subida de los Ecos", -4300, 1700, -3300, 500, 160),
        new Subida("Escalera de Vael", 3100, 300, 2100, -500, 140),
        new Subida("Paso de Ferrogrís", -700, -4750, -600, -5700, 140)
    };

    /** Los pocos caminos: x, z, x, z... */
    public static final int[][] CAMINOS = {
        {-8000, 8050, -7000, 7300, -5600, 6000, -4700, 4300, -4500, 2700, -4300, 1700, -3300, 500, -2100, -500, -600, -1200, 300, -1500},
        {-4700, 4300, -2600, 4100, -200, 3700, 2000, 4300, 4200, 3500, 6300, 2400, 8400, 1600},
        {300, -1500, -1200, -2400, -1300, -3600, -700, -4750, -600, -5700, 200, -6800, 1800, -7600},
        {-4500, 2700, -6200, 2900, -8000, 2300, -9200, 1000}
    };

    /** Donde el agua de un rio baja de golpe (la caida en bloques). */
    public record Cascada(String rio, int x, int z, int caida) {}

    public static final Cascada[] CASCADAS = {
        new Cascada("Río Áureo", -511, -8396, 501),
        new Cascada("Río Áureo", -1114, -7170, 297),
        new Cascada("Río Áureo", -1618, -4970, 177),
        new Cascada("Río Áureo", -5095, -2048, 327),
        new Cascada("Río Sauceluto", -8904, -6068, 48),
        new Cascada("Río de Hiel", 9073, -5209, 18),
        new Cascada("Río Lamento", 1895, 2237, 256),
        new Cascada("Río Lamento", 3731, 8707, 64),
        new Cascada("Río Helado", 5591, -7273, 1174)
    };
}
