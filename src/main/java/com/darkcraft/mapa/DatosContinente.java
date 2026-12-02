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
        new Region("prados", "Prados de Velmora", "Velmora Meadows", new int[][]{{-4200, 5000, 1300}, {-6800, 6400, 800}, {-2200, 6800, 500}}, "colinas", 72, 150, 0.14F, "acantilado", 0x3a5a6e),
        new Region("hondaraiz", "Bosque de Hondaraíz", "Hondaraiz Forest", new int[][]{{100, 9900, 900}, {-1100, 8700, 300}, {1300, 8900, 400}}, "colinas", 70, 190, 0.3F, "acantilado", 0x2f4f45),
        new Region("ecos", "Valle de los Ecos", "Vale of Echoes", new int[][]{{-4700, 2500, 450}}, "valle", 80, 300, 0.08F, "acantilado", 0x3d4f5c),
        new Region("aurelia", "Lago de Aurelia", "Aurelia Lake", new int[][]{{-7600, -400, 1500}, {-8800, 2000, 500}, {-5600, 1300, 400}}, "lago", 74, 130, 0.11F, "playa", 0x2f5f7e),
        new Region("sauceluto", "Riberas de Sauceluto", "Willowlute Banks", new int[][]{{-8900, -4600, 600}, {-7100, -5300, 300}}, "valle", 70, 320, 0.32F, "playa", 0x34525a),
        new Region("cefiro", "Agujas de Céfiro", "Zephyr Spires", new int[][]{{-10200, 3500, 450}}, "agujas", 70, 700, 0.11F, "acantilado", 0x4a7080),
        new Region("altiplano", "Altiplano de Orvanne", "Orvanne Plateau", new int[][]{{-1400, -2600, 1100}, {1600, -3800, 600}, {-3400, -800, 600}, {1200, 400, 500}}, "meseta", 350, 480, 0.32F, "acantilado", 0x3f5a66),
        new Region("corazon", "Corazón Áureo", "Golden Heart", new int[][]{{600, -1800, 650}}, "otero", 440, 560, 0.0F, "acantilado", 0x5a6a5a),
        new Region("lithar", "Bosque Petrificado de Lithar", "Lithar Petrified Wood", new int[][]{{-3900, -4400, 420}}, "meseta_alta", 410, 500, 0.48F, "acantilado", 0x4a5560),
        new Region("fragua", "Monte Fragua", "Mount Forge", new int[][]{{-6000, -7600, 900}}, "volcan", 200, 1400, 0.0F, "acantilado", 0x3a3030),
        new Region("yermo", "Yermo de Arena", "Sand Waste", new int[][]{{-9400, -7800, 600}, {-8600, -10000, 400}}, "dunas", 80, 200, 0.0F, "playa", 0x3a5a5c),
        new Region("ferrogris", "Montes de Ferrogrís", "Irongrey Mountains", new int[][]{{-1000, -6000, 700}, {-2400, -8000, 500}}, "montanas", 420, 1100, 0.12F, "acantilado", 0x3a4450),
        new Region("cumbres", "Cumbres de Nevermar", "Nevermar Peaks", new int[][]{{2600, -7400, 1400}, {5000, -6000, 700}, {400, -9600, 700}}, "montanas", 700, 2000, 0.05F, "acantilado", 0x506a80),
        new Region("escarcha", "Campos de Escarcha", "Rimefields", new int[][]{{7800, -8800, 900}, {5400, -10000, 400}, {9800, -7200, 300}}, "tundra", 220, 330, 0.1F, "acantilado", 0x4a6a80),
        new Region("paramo", "Páramo Carmesí", "Crimson Moor", new int[][]{{6600, 1800, 1300}, {9000, -400, 600}, {4400, 3200, 400}}, "colinas", 90, 230, 0.045F, "acantilado", 0x5a2a28),
        new Region("puerto", "Ciudad Portuaria", "Port City", new int[][]{{7600, -3600, 1000}, {9800, -5000, 400}}, "puerto", 150, 250, 0.06F, "acantilado", 0x2fc4c8),
        new Region("vael", "Penumbra de Vael", "Vael Twilight", new int[][]{{3800, -1400, 700}, {4200, -4200, 400}}, "colinas", 150, 330, 0.28F, "acantilado", 0x2a2a4a),
        new Region("cienaga", "Ciénaga de Morvos", "Morvos Mire", new int[][]{{7400, 6800, 1100}, {9200, 4600, 400}, {5600, 8600, 400}}, "cienaga", 56, 70, 0.025F, "marisma", 0x3a4a2a),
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
        {-4700, 4300, -2600, 4100, -200, 3700, 2000, 4300, 4200, 3500, 6300, 2400, 8400, 1600, 8430, 900, 8510, 0, 8560, -800, 8540, -1300, 8498, -1546, 8480, -1582, 8452, -1635, 8424, -1688, 8406, -1724, 8330, -1800, 8240, -1870, 8205, -1905, 8200, -1932},
        {300, -1500, -1200, -2400, -1300, -3600, -700, -4750, -600, -5700, 200, -6800, 1800, -7600, 2350, -7950, 2700, -8350, 2880, -8800, 3000, -9120, 3070, -9345},
        {-4500, 2700, -6200, 2900, -8000, 2300, -9200, 1000},
        {10950, -3364, 10940, -3300, 10800, -3150, 10350, -2880, 9750, -2620, 9150, -2420, 8700, -2200, 8460, -2110, 8368, -2100},
        {9750, -2620, 9350, -2900, 8800, -3150, 8200, -3330, 7600, -3420, 7300, -3405, 7168, -3400},
        {7000, -3232, 6985, -3170, 6700, -3120, 6250, -3095, 5900, -3090, 5792, -3105, 5754, -3118, 5697, -3137, 5640, -3156, 5602, -3169, 5520, -3200},
        {8800, -3150, 8700, -3500, 8500, -3900, 8330, -4150, 8300, -4232},
        {8300, -4568, 8320, -4650, 8600, -4950, 9100, -5250, 9500, -5420, 9600, -5481},
        {9600, -5819, 9590, -5900, 9300, -6100, 8900, -6250, 8681, -6313, 8683, -6353, 8686, -6413, 8689, -6473, 8691, -6513, 8700, -6600}
    };

    /** Las Simas de Umbria (la region de abajo): el contorno (x, z, x, z...), los pozos (x, z, radio) y el rio de abajo. */
    public static final String SIMAS_NOMBRE = "Simas de Umbría", SIMAS_EN = "Umbria Chasms";
    public static final int[] SIMAS_CONTORNO = {-9000, -1200, -8883, -1433, -8733, -1634, -8556, -1806, -8356, -1949, -8136, -2066, -7901, -2159, -7656, -2231, -7405, -2283, -7151, -2318, -6899, -2337, -6654, -2343, -6420, -2337, -6200, -2322, -6000, -2300, -5810, -2265, -5620, -2210, -5430, -2137, -5242, -2047, -5057, -1941, -4876, -1821, -4700, -1688, -4530, -1543, -4367, -1387, -4213, -1223, -4068, -1050, -3933, -872, -3810, -688, -3700, -500, -3601, -302, -3510, -88, -3428, 139, -3355, 379, -3291, 629, -3235, 886, -3188, 1150, -3149, 1418, -3119, 1688, -3098, 1958, -3085, 2226, -3082, 2490, -3086, 2749, -3100, 3000, -3123, 3253, -3157, 3515, -3200, 3786, -3252, 4060, -3314, 4336, -3384, 4611, -3462, 4881, -3548, 5144, -3642, 5396, -3741, 5636, -3848, 5858, -3960, 6062, -4077, 6244, -4200, 6400, -4332, 6536, -4476, 6658, -4632, 6766, -4797, 6860, -4969, 6940, -5148, 7005, -5331, 7056, -5517, 7093, -5704, 7115, -5891, 7122, -6075, 7114, -6256, 7091, -6432, 7053, -6600, 7000, -6768, 6934, -6942, 6855, -7121, 6764, -7301, 6659, -7482, 6540, -7662, 6406, -7838, 6256, -8008, 6090, -8170, 5906, -8323, 5704, -8464, 5483, -8592, 5243, -8705, 4982, -8800, 4700, -8883, 4378, -8962, 4004, -9033, 3587, -9096, 3137, -9150, 2662, -9194, 2171, -9225, 1675, -9243, 1182, -9247, 701, -9234, 241, -9205, -188, -9157, -578, -9089, -918};
    public static final int[][] SIMAS_POZOS = {{-4300, 3600, 34}, {-6400, 4300, 26}, {-7600, 3200, 30}, {-5600, 5800, 40}, {-4600, 300, 24}, {-6500, 2500, 22}};
    public static final int[] SIMAS_RIO = {-8700, 300, -8635, 372, -8550, 466, -8451, 578, -8339, 703, -8219, 838, -8093, 977, -7965, 1117, -7838, 1254, -7715, 1383, -7600, 1500, -7490, 1609, -7382, 1718, -7273, 1824, -7165, 1929, -7056, 2031, -6947, 2131, -6837, 2228, -6726, 2322, -6614, 2413, -6500, 2500, -6382, 2579, -6260, 2650, -6135, 2713, -6008, 2773, -5881, 2831, -5756, 2891, -5634, 2955, -5516, 3026, -5404, 3107, -5300, 3200, -5197, 3306, -5090, 3422, -4983, 3546, -4879, 3677, -4781, 3812, -4693, 3951, -4617, 4091, -4558, 4230, -4517, 4367, -4500, 4500, -4507, 4632, -4538, 4768, -4587, 4906, -4653, 5044, -4731, 5181, -4819, 5316, -4913, 5447, -5010, 5572, -5107, 5690, -5200, 5800, -5299, 5904, -5412, 6005, -5535, 6102, -5664, 6194, -5794, 6281, -5920, 6362, -6038, 6435, -6144, 6499, -6233, 6555, -6300, 6600};
    public static final int SIMAS_RIO_ARRIBA = -38, SIMAS_RIO_ABAJO = -50;

    /** La Grieta de Nevermar (parte 10g): el eje (x, z, x, z...; lo suaviza y lo talla {@code Grieta}) y el sitio del puente. */
    public static final String GRIETA_NOMBRE = "Grieta de Nevermar", GRIETA_EN = "Nevermar Rift";
    public static final int[] GRIETA = {1000, -9300, 1450, -9385, 1950, -9440, 2500, -9462, 3050, -9425, 3450, -9370, 3700, -9330};
    public static final int GRIETA_PUENTE_X = 3075, GRIETA_PUENTE_Z = -9405;

    /** La Herida del Paramo Carmesi (parte 10j): otra grieta, de decoracion (el eje, como el de la Grieta de Nevermar). */
    public static final String GRIETA_PARAMO_NOMBRE = "La Herida", GRIETA_PARAMO_EN = "The Wound";
    public static final int[] GRIETA_PARAMO = {4300, 1900, 4750, 1520, 5200, 1210, 5650, 860, 6100, 450};

    /** El pantano de sangre del Paramo Carmesi (parte 10j): el centro (x, z), los radios (a lo largo y de lado) y el giro en grados. */
    public static final String SANGRE_NOMBRE = "Pantano de Sangre", SANGRE_EN = "Blood Mire";
    public static final int[] SANGRE = {9350, 850, 340, 220, 25};

    /** Donde el agua de un rio baja de golpe (la caida en bloques). */
    public record Cascada(String rio, int x, int z, int caida) {}

    public static final Cascada[] CASCADAS = {
        new Cascada("Río Áureo", -511, -8396, 501),
        new Cascada("Río Áureo", -1114, -7170, 297),
        new Cascada("Río Áureo", -1618, -4970, 177),
        new Cascada("Río Áureo", -5095, -2048, 327),
        new Cascada("Río Sauceluto", -8904, -6068, 48),
        new Cascada("Río de Morvos", 7121, -1029, 39),
        new Cascada("Río de Morvos", 7151, 3938, 69),
        new Cascada("Río Lamento", 1895, 2237, 256),
        new Cascada("Río Lamento", 3731, 8707, 64),
        new Cascada("Río Helado", 5591, -7273, 1174),
        new Cascada("Río de Hiel", 11133, -3883, 114)
    };
}
