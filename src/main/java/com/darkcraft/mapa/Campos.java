package com.darkcraft.mapa;

/**
 * Los campos de la Ciudad Portuaria (parte 10z; respuesta 23 del formulario de 50: "el resto de la region: campos y aldeas"):
 * en toda la region tierra adentro (lo que no es la ciudad, los acantilados, los caminos, los rios, lo empinado ni las obras),
 * un mosaico de parcelas: las celdas de Voronoi de unas semillas sobre una rejilla de {@link #PASO} bloques (cada una movida al
 * azar), cada parcela con su cultivo y cada lindero con su cerca (un muro de piedra seca, un seto o una valla: la misma a los
 * dos lados, la sale del par de parcelas) y una cancela en medio. Solo Java y sin nada del juego: lo usan el terreno (la tierra
 * de lo cultivado: asi el mosaico se ve tambien de lejos) y la vegetacion (lo que crece, las cercas, los olivos y frutales,
 * los almiares y los robles de las esquinas).
 */
public final class Campos {
    private Campos() {}

    /** La rejilla de las semillas (cada parcela, de unos PASO de ancho). */
    public static final int PASO = 60;
    /** Los cultivos (y el bosquete: una parcela de robles y fresnos). */
    public static final int NADA = 0, TRIGO = 1, CEBADA = 2, BARBECHO = 3, ARADO = 4, PRADO = 5, OLIVAR = 6, VINA = 7, LINO = 8,
            FLORES = 9, HUERTA = 10, FRUTALES = 11, BOSQUE = 12;
    /** Las cercas. */
    public static final int MURO = 0, SETO = 1, VALLA = 2;
    /** Lo que es la columna en su parcela. */
    public static final int DENTRO = 0, LINDERO = 1, CANCELA = 2;
    /** Cuantas parcelas de cada cultivo (de cada 28). */
    private static final int[] REPARTO = {TRIGO, TRIGO, TRIGO, TRIGO, TRIGO, CEBADA, CEBADA, BARBECHO, BARBECHO, ARADO, ARADO,
            PRADO, PRADO, PRADO, PRADO, PRADO, PRADO, OLIVAR, OLIVAR, VINA, VINA, LINO, FLORES, HUERTA, FRUTALES, BOSQUE, BOSQUE,
            BOSQUE};
    public static final String[] NOMBRES = {"nada", "trigo", "cebada", "barbecho", "arado", "prado", "olivar", "vina", "lino",
            "flores", "huerta", "frutales", "bosque"};
    /** Los dos ruidos de las sendas: cada senda es una de sus lineas del cero (que serpentean y se cruzan). */
    private static final Ruido SENDA_A = new Ruido(5161), SENDA_B = new Ruido(5162);

    /** Lo de una columna. */
    public static final class Parcela {
        /** El cultivo y la cerca del lindero mas cercano. */
        public int tipo, cerca;
        /** {@link #DENTRO}, {@link #LINDERO} o {@link #CANCELA}. */
        public int lugar;
        /** Lo lejos del lindero mas cercano (en bloques). */
        public double borde;
        /** Si las hileras van de oeste a este (si no, de norte a sur). */
        public boolean filasX;
        /** La parcela (su clave) y su semilla. */
        public long clave;
        public double sx, sz;
        /** Lo lejos de la tercera semilla menos lo de la primera, en bloques (pequeno: cerca de una esquina). */
        public double esquina;
        /** Si el lindero mas cercano va de norte a sur (las dos semillas, una al este de la otra). */
        public boolean muroEnZ;
    }

    private static double h(long i, long j, int sal) {
        return Terreno.azar((int) i, sal, (int) j, 5150);
    }

    private static long clave(long i, long j) {
        return (i << 32) ^ (j & 0xFFFFFFFFL);
    }

    /** La semilla de la celda (i, j) de la rejilla: x y z. */
    private static double semX(long i, long j) {
        return i * PASO + PASO * (0.1 + 0.8 * h(i, j, 1));
    }

    private static double semZ(long i, long j) {
        return j * PASO + PASO * (0.1 + 0.8 * h(i, j, 2));
    }

    /** La parcela (la clave de su celda) de la que es el punto (x, z): la semilla mas cercana. */
    public static long duena(double x, double z) {
        int gi = (int) Math.floor(x / PASO), gj = (int) Math.floor(z / PASO);
        double mejor = Double.MAX_VALUE;
        long k = 0;
        for (int di = -2; di <= 2; di++)
            for (int dj = -2; dj <= 2; dj++) {
                long i = gi + di, j = gj + dj;
                double dx = x - semX(i, j), dz = z - semZ(i, j), d = dx * dx + dz * dz;
                if (d < mejor) {
                    mejor = d;
                    k = clave(i, j);
                }
            }
        return k;
    }

    /** El cultivo de la parcela de clave k. */
    public static int tipo(long k) {
        long i = k >> 32, j = (int) k;
        return REPARTO[(int) (h(i, j, 3) * REPARTO.length)];
    }

    /** Lo de la columna (x, z) (el centro del bloque). */
    public static void en(int x, int z, Parcela p) {
        double px = x + 0.5, pz = z + 0.5;
        int gi = (int) Math.floor(px / PASO), gj = (int) Math.floor(pz / PASO);
        double d1 = Double.MAX_VALUE, d2 = Double.MAX_VALUE, d3 = Double.MAX_VALUE;
        long i1 = 0, j1 = 0, i2 = 0, j2 = 0, i3 = 0, j3 = 0;
        for (int di = -2; di <= 2; di++)
            for (int dj = -2; dj <= 2; dj++) {
                long i = gi + di, j = gj + dj;
                double dx = px - semX(i, j), dz = pz - semZ(i, j), d = dx * dx + dz * dz;
                if (d < d1) {
                    d3 = d2; i3 = i2; j3 = j2;
                    d2 = d1; i2 = i1; j2 = j1;
                    d1 = d; i1 = i; j1 = j;
                } else if (d < d2) {
                    d3 = d2; i3 = i2; j3 = j2;
                    d2 = d; i2 = i; j2 = j;
                } else if (d < d3) {
                    d3 = d; i3 = i; j3 = j;
                }
            }
        double s1x = semX(i1, j1), s1z = semZ(i1, j1), s2x = semX(i2, j2), s2z = semZ(i2, j2);
        double s3x = semX(i3, j3), s3z = semZ(i3, j3);
        p.clave = clave(i1, j1);
        p.sx = s1x;
        p.sz = s1z;
        p.borde = (d2 - d1) / (2 * Math.hypot(s2x - s1x, s2z - s1z));
        p.esquina = (d3 - d1) / (2 * Math.hypot(s3x - s1x, s3z - s1z));
        p.tipo = tipo(p.clave);
        p.filasX = h(i1, j1, 5) < 0.5;
        p.muroEnZ = Math.abs(s2x - s1x) >= Math.abs(s2z - s1z);
        // el lindero: las columnas de la parcela de clave mas baja que tocan (tambien en diagonal) otra parcela; asi la cerca
        // es una linea de un bloque que siempre se toca por los lados (en las diagonales, una escalera)
        long k2 = clave(i2, j2);
        p.lugar = DENTRO;
        p.cerca = cerca(p.clave, k2);
        if (p.borde < 1.5 && p.clave < k2) {
            boolean toca = false;
            for (int dx = -1; dx <= 1 && !toca; dx++)
                for (int dz = -1; dz <= 1 && !toca; dz++)
                    if ((dx != 0 || dz != 0) && duena(px + dx, pz + dz) != p.clave) toca = true;
            if (toca) {
                p.lugar = LINDERO;
                // la cancela: donde el lindero pasa por el punto medio de las dos semillas
                double mx = (s1x + s2x) / 2, mz = (s1z + s2z) / 2;
                if (Math.abs(px - mx) < 1.0 && Math.abs(pz - mz) < 1.0) p.lugar = CANCELA;
            }
        }
    }

    /** La cerca del lindero entre las parcelas a y b (la misma vista de los dos lados). */
    public static int cerca(long a, long b) {
        long lo = Math.min(a, b), hi = Math.max(a, b);
        double u = Terreno.azar((int) (lo >> 32) * 31 + (int) (hi >> 32), (int) lo, (int) hi, 5151);
        return u < 0.55 ? MURO : (u < 0.88 ? SETO : VALLA);
    }

    /** Si el cultivo lleva la tierra a la vista (no los prados, los olivares, los frutales ni los bosquetes: hierba). */
    public static boolean labrado(int tipo) {
        return tipo != NADA && tipo != PRADO && tipo != OLIVAR && tipo != FRUTALES && tipo != BOSQUE;
    }

    /**
     * Lo lejos (en bloques) de la senda mas cercana: las sendas que unen los campos son las lineas del cero de dos ruidos de
     * unos 700 bloques (lo lejos de la linea sale de dividir el ruido por su gradiente, como los canones del Paramo).
     */
    public static double senda(double x, double z) {
        return Math.min(linea(SENDA_A, x, z), linea(SENDA_B, x + 3100, z - 1700));
    }

    private static double linea(Ruido n, double x, double z) {
        double f = n.fbm(x, z, 720, 2);
        if (Math.abs(f) > 0.08) return 99;
        double gx = (n.fbm(x + 2, z, 720, 2) - n.fbm(x - 2, z, 720, 2)) / 4, gz = (n.fbm(x, z + 2, 720, 2) - n.fbm(x, z - 2, 720, 2)) / 4;
        double g = Math.hypot(gx, gz);
        return g < 1e-9 ? 99 : Math.abs(f) / g;
    }
}
