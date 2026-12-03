package com.darkcraft.client.mapa;

import java.util.HashMap;
import java.util.Map;

/**
 * El cielo de cada region con Luz Áurea (parte 12f, 3-12-2026; el formulario de 60: "los shaders del cielo son distintos, no
 * estan bien puestos por las zonas", "mal en todas", "los Prados, tarde dorada", el resto "miralo tu"). Hasta la 12f los
 * estilos estaban en el shader (`include/velo/cielos.glsl`) y once regiones compartian la tormenta violeta; ahora cada
 * region tiene el suyo aqui, {@link CieloVelo} los mezcla con los pesos de alrededor y Velo 3 se los pasa ya mezclados
 * ({@code velo_estilo_0} a {@code velo_estilo_11}). Lo de cada region sale de lo que se hablo de sus cielos (PLAN.md, "Los
 * cielos de cada region"): los colores, la luz, las nubes y el tiempo de las nubes, y la hora del cielo (las de la tormenta
 * de antes, sin noche —29-11-2026: "nunca habra noche ahi"—, cada una a la suya; NaN: la del reloj).
 *
 * <p>Los colores, en sRGB de 0 a 1, como en el shader; la luz del sol y de la luna multiplican la de Photon.</p>
 */
public final class CielosRegion {
    private CielosRegion() {}

    /** Lo de cada region (lo mismo que el {@code Estilo} del shader, con la hora del cielo y los relampagos). */
    public static final class Estilo {
        float[] cenit, horizonte, halo, cenitNoche, horizonteNoche, sol, luna, nubesColor, tiempo;
        float brilloSol = 1, brilloLuna = 1, noche, ocaso, estrellas, fuerza = 1, brilloNoche = 1, brilloDia = 1, haloFuerza = 0.35F;
        float nubes, nubesOscuro = 1, cubierto, estrellasDia, lunaDia, tinteSuelo, nieblaManana, remolino, mar, cienaga;
        /** La hora del cielo (como getTimeOfDay: 0 mediodia, 0,25 la puesta, 0,5 medianoche, 0,75 la salida; NaN: el reloj). */
        float hora = Float.NaN;
        /** Cuanto hay de los relampagos de la tormenta cuando llueve (0 nada). */
        float rayos;
        /**
         * Sin shaders, lo minimo de la luz del cielo a su hora (como {@code getSkyDarken}: 0,2 de noche, 1 de dia): las de
         * siempre de noche o al anochecer, con la luz de una noche de luna clara (sin shaders la noche del juego no deja ver).
         */
        float luzMinima;
    }

    private static float[] c(double r, double g, double b) {
        return new float[]{(float) r, (float) g, (float) b};
    }

    private static final Map<String, Estilo> REGIONES = new HashMap<>();

    /** El de la tormenta violeta de antes (el mar, la isla de Carcava y las Simas, que no ven el cielo). */
    private static Estilo tormenta() {
        Estilo e = new Estilo();
        e.cenit = c(0.30, 0.27, 0.44);
        e.horizonte = c(0.40, 0.37, 0.49);
        e.halo = c(0.92, 0.88, 0.84);
        e.cenitNoche = c(0.10, 0.08, 0.20);
        e.horizonteNoche = c(0.22, 0.16, 0.30);
        e.sol = c(0.80, 0.84, 1.00);
        e.luna = c(0.78, 0.70, 1.12);
        e.brilloSol = 0.85F;
        e.brilloLuna = 0.8F;
        e.estrellas = 0.4F;
        e.fuerza = 1.0F;
        e.brilloDia = 0.85F;
        e.brilloNoche = 0.9F;
        e.haloFuerza = 0.12F;
        e.nubes = 1.0F;
        e.nubesColor = c(0.42, 0.38, 0.52);
        e.nubesOscuro = 1.0F;
        e.cubierto = 1.0F;
        e.estrellasDia = 0.45F;
        e.lunaDia = 1.0F;
        e.tiempo = c(0.45, 0.80, 0.45);
        e.tinteSuelo = 0.7F;
        e.nieblaManana = 0.6F;
        e.hora = 0.805F;
        e.rayos = 1;
        return e;
    }

    static {
        // ---- las de la tormenta de antes, cada una a lo suyo (sin noche: cada una a su hora)

        // los Prados de Velmora: la tarde dorada con el arbol brillando en el horizonte (respuesta 3): el sol bajo al oeste
        // (0,20: unos 15 grados), el cielo azul calido arriba y dorado abajo, algunas nubes doradas sueltas, la luz calida del
        // atardecer y el aire seco y limpio (la respuesta 1: "un cielo verde con niebla"; sin la niebla de la manana: es por
        // la tarde)
        Estilo e = new Estilo();
        e.cenit = c(0.33, 0.46, 0.70);
        e.horizonte = c(1.00, 0.79, 0.50);
        e.halo = c(1.00, 0.76, 0.40);
        e.cenitNoche = c(0.05, 0.06, 0.12);
        e.horizonteNoche = c(0.14, 0.11, 0.10);
        e.sol = c(1.16, 0.95, 0.66);
        e.luna = c(0.92, 0.90, 1.00);
        e.brilloSol = 1.12F;
        e.brilloLuna = 1.2F;
        e.fuerza = 0.9F;
        e.brilloDia = 1.05F;
        e.brilloNoche = 1.0F;
        e.haloFuerza = 0.6F;
        e.nubes = 0.35F;
        e.nubesColor = c(1.00, 0.85, 0.64);
        e.nubesOscuro = 1.15F;
        e.tiempo = c(0.70, 0.30, 0.30);
        e.hora = 0.20F;
        REGIONES.put("prados", e);

        // Hondaraiz: verde tamizado y niebla entre los troncos; por la manana (el sol a unos 26 grados)
        e = new Estilo();
        e.cenit = c(0.40, 0.55, 0.52);
        e.horizonte = c(0.72, 0.80, 0.62);
        e.halo = c(0.95, 0.95, 0.74);
        e.cenitNoche = c(0.05, 0.08, 0.07);
        e.horizonteNoche = c(0.12, 0.16, 0.12);
        e.sol = c(0.96, 1.05, 0.84);
        e.luna = c(0.86, 0.98, 0.90);
        e.brilloSol = 0.95F;
        e.brilloLuna = 1.2F;
        e.fuerza = 0.85F;
        e.brilloDia = 0.95F;
        e.haloFuerza = 0.35F;
        e.nubes = 0.3F;
        e.nubesColor = c(0.80, 0.88, 0.76);
        e.nubesOscuro = 1.0F;
        e.cubierto = 0.25F;
        e.tiempo = c(0.60, 0.82, 0.15);
        e.hora = 0.84F;
        REGIONES.put("hondaraiz", e);

        // el Valle de los Ecos: palido y sin sombras (cubierto de nubes claras, a mediodia)
        e = new Estilo();
        e.cenit = c(0.72, 0.74, 0.77);
        e.horizonte = c(0.86, 0.86, 0.84);
        e.halo = c(0.95, 0.95, 0.92);
        e.cenitNoche = c(0.08, 0.08, 0.09);
        e.horizonteNoche = c(0.14, 0.14, 0.14);
        e.sol = c(0.98, 0.98, 0.96);
        e.luna = c(0.92, 0.92, 0.95);
        e.brilloSol = 0.85F;
        e.brilloLuna = 1.0F;
        e.fuerza = 0.9F;
        e.brilloDia = 1.05F;
        e.haloFuerza = 0.1F;
        e.nubes = 1.0F;
        e.nubesColor = c(0.86, 0.86, 0.85);
        e.nubesOscuro = 1.25F;
        e.cubierto = 1.0F;
        e.tinteSuelo = 0.3F;
        e.tiempo = c(0.55, 0.60, 0.20);
        e.hora = 0.0F;
        REGIONES.put("ecos", e);

        // el Lago de Aurelia: bruma azul y una luna grande y fria en el cielo de la manana
        e = new Estilo();
        e.cenit = c(0.30, 0.46, 0.78);
        e.horizonte = c(0.66, 0.78, 0.92);
        e.halo = c(0.85, 0.92, 1.00);
        e.cenitNoche = c(0.04, 0.07, 0.16);
        e.horizonteNoche = c(0.10, 0.16, 0.28);
        e.sol = c(0.90, 0.96, 1.08);
        e.luna = c(0.80, 0.90, 1.15);
        e.brilloSol = 0.95F;
        e.brilloLuna = 1.4F;
        e.fuerza = 0.9F;
        e.brilloDia = 0.95F;
        e.haloFuerza = 0.3F;
        e.nubes = 0.2F;
        e.nubesColor = c(0.80, 0.86, 0.96);
        e.nubesOscuro = 1.1F;
        e.estrellasDia = 0.2F;
        e.lunaDia = 1.0F;
        e.tiempo = c(0.45, 0.75, 0.15);
        e.nieblaManana = 0.4F;
        e.hora = 0.82F;
        REGIONES.put("aurelia", e);

        // las Riberas de Sauceluto: gris con llovizna (cubierto de nubes grises; la llovizna, con la lluvia)
        e = new Estilo();
        e.cenit = c(0.46, 0.49, 0.52);
        e.horizonte = c(0.62, 0.64, 0.66);
        e.halo = c(0.85, 0.86, 0.86);
        e.cenitNoche = c(0.06, 0.06, 0.07);
        e.horizonteNoche = c(0.12, 0.12, 0.13);
        e.sol = c(0.88, 0.92, 0.98);
        e.luna = c(0.86, 0.88, 0.95);
        e.brilloSol = 0.85F;
        e.brilloLuna = 1.0F;
        e.fuerza = 0.95F;
        e.brilloDia = 0.9F;
        e.haloFuerza = 0.1F;
        e.nubes = 1.0F;
        e.nubesColor = c(0.56, 0.58, 0.60);
        e.nubesOscuro = 0.95F;
        e.cubierto = 1.0F;
        e.tinteSuelo = 0.5F;
        e.tiempo = c(0.50, 0.85, 0.30);
        e.hora = 0.9F;
        e.rayos = 0.3F;
        REGIONES.put("sauceluto", e);

        // las Agujas de Cefiro: blanco de espuma y nubes rapidas (mucho viento), a media manana
        e = new Estilo();
        e.cenit = c(0.36, 0.58, 0.92);
        e.horizonte = c(0.86, 0.92, 0.98);
        e.halo = c(1.00, 1.00, 1.00);
        e.cenitNoche = c(0.04, 0.06, 0.14);
        e.horizonteNoche = c(0.10, 0.14, 0.24);
        e.sol = c(1.04, 1.04, 1.02);
        e.luna = c(0.94, 0.96, 1.04);
        e.brilloSol = 1.1F;
        e.brilloLuna = 1.2F;
        e.fuerza = 0.8F;
        e.brilloDia = 1.15F;
        e.haloFuerza = 0.4F;
        e.nubes = 0.5F;
        e.nubesColor = c(0.96, 0.97, 1.00);
        e.nubesOscuro = 1.3F;
        e.tiempo = c(0.45, 0.55, 1.00);
        e.hora = 0.95F;
        REGIONES.put("cefiro", e);

        // el Altiplano de Orvanne: otono de oro, alto y claro (a primera hora de la tarde, el sol alto), pocas nubes
        e = new Estilo();
        e.cenit = c(0.26, 0.48, 0.86);
        e.horizonte = c(0.92, 0.82, 0.56);
        e.halo = c(1.00, 0.86, 0.56);
        e.cenitNoche = c(0.04, 0.06, 0.14);
        e.horizonteNoche = c(0.14, 0.12, 0.10);
        e.sol = c(1.10, 0.98, 0.78);
        e.luna = c(1.00, 0.96, 0.88);
        e.brilloSol = 1.15F;
        e.brilloLuna = 1.2F;
        e.fuerza = 0.8F;
        e.brilloDia = 1.1F;
        e.haloFuerza = 0.45F;
        e.nubes = 0.15F;
        e.nubesColor = c(1.00, 0.94, 0.80);
        e.nubesOscuro = 1.2F;
        e.tiempo = c(0.60, 0.25, 0.55);
        e.hora = 0.10F;
        REGIONES.put("altiplano", e);

        // Lithar: frio y blanco con viento (un velo de nubes blancas altas), por la manana
        e = new Estilo();
        e.cenit = c(0.62, 0.70, 0.80);
        e.horizonte = c(0.88, 0.91, 0.95);
        e.halo = c(0.95, 0.97, 1.00);
        e.cenitNoche = c(0.06, 0.08, 0.12);
        e.horizonteNoche = c(0.14, 0.16, 0.20);
        e.sol = c(0.94, 0.98, 1.06);
        e.luna = c(0.90, 0.94, 1.05);
        e.brilloSol = 1.0F;
        e.brilloLuna = 1.2F;
        e.fuerza = 0.85F;
        e.brilloDia = 1.1F;
        e.haloFuerza = 0.3F;
        e.nubes = 0.7F;
        e.nubesColor = c(0.90, 0.92, 0.95);
        e.nubesOscuro = 1.2F;
        e.cubierto = 0.5F;
        e.tinteSuelo = 0.2F;
        e.tiempo = c(0.20, 0.45, 0.90);
        e.hora = 0.86F;
        REGIONES.put("lithar", e);

        // Ferrogris: gris de hierro y nubes en los picos (casi cubierto), a mediodia
        e = new Estilo();
        e.cenit = c(0.36, 0.38, 0.42);
        e.horizonte = c(0.52, 0.54, 0.57);
        e.halo = c(0.80, 0.80, 0.82);
        e.cenitNoche = c(0.05, 0.05, 0.06);
        e.horizonteNoche = c(0.10, 0.10, 0.11);
        e.sol = c(0.90, 0.92, 0.96);
        e.luna = c(0.88, 0.90, 0.94);
        e.brilloSol = 0.85F;
        e.brilloLuna = 1.0F;
        e.fuerza = 0.95F;
        e.brilloDia = 0.85F;
        e.haloFuerza = 0.1F;
        e.nubes = 1.0F;
        e.nubesColor = c(0.46, 0.48, 0.52);
        e.nubesOscuro = 0.85F;
        e.cubierto = 0.85F;
        e.tinteSuelo = 0.5F;
        e.tiempo = c(0.35, 0.70, 0.55);
        e.hora = 0.0F;
        e.rayos = 0.5F;
        REGIONES.put("ferrogris", e);

        // los Brezales de los Tumulos: niebla malva y viento frio, el sol bajo de la manana
        e = new Estilo();
        e.cenit = c(0.48, 0.42, 0.58);
        e.horizonte = c(0.78, 0.66, 0.76);
        e.halo = c(0.96, 0.80, 0.86);
        e.cenitNoche = c(0.07, 0.05, 0.10);
        e.horizonteNoche = c(0.16, 0.11, 0.17);
        e.sol = c(1.00, 0.90, 0.98);
        e.luna = c(0.92, 0.86, 1.02);
        e.brilloSol = 0.9F;
        e.brilloLuna = 1.2F;
        e.fuerza = 0.95F;
        e.brilloDia = 0.95F;
        e.haloFuerza = 0.3F;
        e.nubes = 0.6F;
        e.nubesColor = c(0.72, 0.64, 0.76);
        e.nubesOscuro = 1.0F;
        e.cubierto = 0.4F;
        e.tinteSuelo = 0.2F;
        e.tiempo = c(0.30, 0.85, 0.70);
        e.nieblaManana = 0.35F;
        e.hora = 0.80F;
        REGIONES.put("brezales", e);

        // ---- las de siempre (los valores del shader hasta la parte 12f)

        // el aureo: dorado y verde, el arbol lo ilumina todo (el Corazon Aureo; con el reloj)
        e = new Estilo();
        e.cenit = c(0.40, 0.58, 0.34);
        e.horizonte = c(1.00, 0.79, 0.34);
        e.halo = c(1.00, 0.74, 0.28);
        e.cenitNoche = c(0.10, 0.10, 0.05);
        e.horizonteNoche = c(0.30, 0.22, 0.08);
        e.sol = c(1.12, 0.96, 0.62);
        e.luna = c(1.05, 0.92, 0.62);
        e.brilloSol = 1.08F;
        e.brilloLuna = 1.6F;
        e.fuerza = 0.9F;
        e.brilloDia = 0.92F;
        e.brilloNoche = 2.4F;
        e.haloFuerza = 0.35F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(1.00, 0.02, 0.45);
        REGIONES.put("corazon", e);

        // el carmesi: el cielo de herida, siempre a mediodia (el Paramo Carmesi y su pantano)
        e = new Estilo();
        e.cenit = c(0.50, 0.20, 0.18);
        e.horizonte = c(0.84, 0.44, 0.32);
        e.halo = c(1.00, 0.62, 0.42);
        e.cenitNoche = c(0.16, 0.05, 0.05);
        e.horizonteNoche = c(0.34, 0.12, 0.09);
        e.sol = c(1.12, 0.84, 0.72);
        e.luna = c(1.20, 0.70, 0.62);
        e.brilloSol = 1.0F;
        e.brilloLuna = 1.8F;
        e.fuerza = 0.9F;
        e.brilloDia = 0.80F;
        e.brilloNoche = 3.0F;
        e.haloFuerza = 0.35F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(0.80, 0.55, 0.80);
        e.remolino = 1.0F;
        e.hora = 0.0F;
        REGIONES.put("paramo", e);

        // la noche azul con estrellas, siempre (las Cumbres de Nevermar, los Campos de Escarcha y los Dientes del Mundo)
        e = new Estilo();
        e.cenit = c(0.04, 0.07, 0.18);
        e.horizonte = c(0.12, 0.20, 0.38);
        e.halo = c(0.30, 0.42, 0.70);
        e.cenitNoche = c(0.02, 0.05, 0.15);
        e.horizonteNoche = c(0.08, 0.15, 0.32);
        e.sol = c(0.45, 0.58, 1.00);
        e.luna = c(0.72, 0.86, 1.15);
        e.brilloSol = 1.0F;
        e.brilloLuna = 1.7F;
        e.estrellas = 1.0F;
        e.fuerza = 1.0F;
        e.brilloDia = 1.0F;
        e.brilloNoche = 2.2F;
        e.haloFuerza = 0.35F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(0.15, 0.35, 0.40);
        e.hora = 0.40F;
        e.luzMinima = 0.6F;
        REGIONES.put("cumbres", e);
        REGIONES.put("escarcha", e);
        REGIONES.put("dientes", e);

        // el anochecer violeta eterno (la Penumbra de Vael)
        e = new Estilo();
        e.cenit = c(0.18, 0.11, 0.42);
        e.horizonte = c(0.92, 0.46, 0.52);
        e.halo = c(1.00, 0.55, 0.42);
        e.cenitNoche = c(0.16, 0.09, 0.46);
        e.horizonteNoche = c(0.60, 0.30, 0.64);
        e.sol = c(0.90, 0.56, 1.00);
        e.luna = c(0.86, 0.66, 1.10);
        e.brilloSol = 1.0F;
        e.brilloLuna = 2.6F;
        e.estrellas = 0.65F;
        e.fuerza = 1.0F;
        e.brilloDia = 1.0F;
        e.brilloNoche = 4.2F;
        e.haloFuerza = 0.35F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(0.50, 0.45, 0.30);
        e.hora = 0.254F;
        e.luzMinima = 0.6F;
        REGIONES.put("vael", e);

        // el humo rojo y negro: el volcan tapa el cielo y lo enciende desde abajo (Monte Fragua; con el reloj)
        e = new Estilo();
        e.cenit = c(0.08, 0.05, 0.05);
        e.horizonte = c(0.70, 0.17, 0.06);
        e.halo = c(1.00, 0.42, 0.16);
        e.cenitNoche = c(0.07, 0.03, 0.03);
        e.horizonteNoche = c(0.38, 0.09, 0.03);
        e.sol = c(1.18, 0.46, 0.25);
        e.luna = c(1.20, 0.50, 0.30);
        e.brilloSol = 0.55F;
        e.brilloLuna = 2.0F;
        e.fuerza = 1.0F;
        e.brilloDia = 0.5F;
        e.brilloNoche = 2.6F;
        e.haloFuerza = 0.35F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(0.95, 1.00, 0.55);
        REGIONES.put("fragua", e);

        // el verde turbio de la Cienaga de Morvos (con el reloj)
        e = new Estilo();
        e.cenit = c(0.46, 0.53, 0.42);
        e.horizonte = c(0.72, 0.77, 0.62);
        e.halo = c(0.94, 0.94, 0.72);
        e.cenitNoche = c(0.07, 0.10, 0.08);
        e.horizonteNoche = c(0.15, 0.20, 0.14);
        e.sol = c(0.95, 1.00, 0.86);
        e.luna = c(0.86, 1.00, 0.88);
        e.brilloSol = 1.0F;
        e.brilloLuna = 1.6F;
        e.fuerza = 0.85F;
        e.brilloDia = 1.0F;
        e.brilloNoche = 1.6F;
        e.haloFuerza = 0.35F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(0.70, 0.72, 0.20);
        e.cienaga = 1.0F;
        REGIONES.put("cienaga", e);

        // el Yermo de Arena: el desierto con mucha luz, su dia y su noche y la calima (la calima va aparte: velo_datos_e)
        e = new Estilo();
        e.cenit = c(0.42, 0.52, 0.68);
        e.horizonte = c(0.98, 0.80, 0.52);
        e.halo = c(1.00, 0.88, 0.62);
        e.cenitNoche = c(0.05, 0.06, 0.13);
        e.horizonteNoche = c(0.17, 0.13, 0.11);
        e.sol = c(1.16, 1.04, 0.86);
        e.luna = c(1.02, 0.97, 0.90);
        e.brilloSol = 1.3F;
        e.brilloLuna = 1.25F;
        e.fuerza = 0.85F;
        e.brilloDia = 1.25F;
        e.brilloNoche = 1.25F;
        e.haloFuerza = 0.55F;
        e.nubesColor = c(0.5, 0.5, 0.5);
        e.tiempo = c(1.00, 0.02, 0.45);
        REGIONES.put("yermo", e);

        // la Ciudad Portuaria y su mar (parte 12e): cubierto de nubes gris oscuro de tormenta, con su dia y su noche
        e = new Estilo();
        e.cenit = c(0.29, 0.31, 0.35);
        e.horizonte = c(0.41, 0.43, 0.46);
        e.halo = c(0.84, 0.85, 0.86);
        e.cenitNoche = c(0.045, 0.05, 0.065);
        e.horizonteNoche = c(0.09, 0.10, 0.12);
        e.sol = c(0.84, 0.88, 0.97);
        e.luna = c(0.78, 0.82, 0.94);
        e.brilloSol = 0.78F;
        e.brilloLuna = 0.55F;
        e.fuerza = 1.0F;
        e.brilloDia = 0.78F;
        e.brilloNoche = 0.75F;
        e.haloFuerza = 0.08F;
        e.nubes = 1.0F;
        e.nubesColor = c(0.40, 0.42, 0.45);
        e.nubesOscuro = 0.78F;
        e.cubierto = 1.0F;
        e.tiempo = c(0.45, 0.82, 0.60);
        REGIONES.put("puerto", e);

        // el mar: la tormenta, cubierta y oscura, siempre por la manana
        e = tormenta();
        e.cenit = c(0.30, 0.28, 0.44);
        e.horizonte = c(0.40, 0.38, 0.49);
        e.cenitNoche = c(0.07, 0.08, 0.18);
        e.horizonteNoche = c(0.16, 0.17, 0.28);
        e.sol = c(0.80, 0.85, 1.00);
        e.luna = c(0.86, 0.90, 1.05);
        e.brilloLuna = 1.1F;
        e.fuerza = 0.9F;
        e.nubesColor = c(0.42, 0.39, 0.52);
        e.tiempo = c(0.45, 0.80, 0.50);
        e.tinteSuelo = 0.42F;
        e.mar = 1.0F;
        REGIONES.put("mar", e);

        // las Simas de Umbria (bajo tierra: no se ve el cielo) y lo que no es de las Tierras Veladas: la tormenta de antes
        REGIONES.put("simas", tormenta());
    }

    private static final Estilo TORMENTA = tormenta();

    /** El estilo de una region (por su id; las que no son de las Tierras Veladas, la tormenta). */
    public static Estilo de(String region) {
        Estilo e = region == null ? null : REGIONES.get(region);
        return e != null ? e : TORMENTA;
    }

    /** Si es una region de las Tierras Veladas (con su cielo). */
    public static boolean conocida(String region) {
        return region != null && REGIONES.containsKey(region);
    }

    /** La hora del cielo de una region (NaN: la del reloj, o si no es de las Tierras Veladas). */
    public static float horaDe(String region) {
        Estilo e = region == null ? null : REGIONES.get(region);
        return e == null ? Float.NaN : e.hora;
    }

    /** Sin shaders, lo minimo de la luz del cielo de una region a su hora (0 nada; ver {@link Estilo#luzMinima}). */
    public static float luzMinimaDe(String region) {
        Estilo e = region == null ? null : REGIONES.get(region);
        return e == null ? 0 : e.luzMinima;
    }

    /**
     * Mezcla los estilos con sus pesos (que suman 1) en los 48 numeros de Velo 3 (ver {@code velo_estilo_actual} en
     * {@code include/velo/cielos.glsl}): el color y lo oscuro de las nubes, con el peso de lo que tine cada uno (asi el shader,
     * partiendo por lo que tinen, saca la media de los que las tinen). La isla de Carcava: el cielo mas oscuro va aparte
     * ({@code velo_datos_c.x}).
     */
    public static void mezclar(Map<String, Float> pesos, float[] o) {
        java.util.Arrays.fill(o, 0);
        float total = 0;
        for (float w : pesos.values()) if (w > 1e-4F) total += w;
        // (lo que falte hasta 1 —sin nada alrededor, todo: al empezar, sin los chunks—, de la tormenta: nunca un cielo a 0)
        Map<String, Float> todo = pesos;
        if (total < 0.999F) {
            todo = new HashMap<>(pesos);
            todo.merge("", 1 - total, Float::sum);
        }
        for (Map.Entry<String, Float> en : todo.entrySet()) {
            float w = en.getValue();
            if (!(w > 1e-4F)) continue;
            Estilo e = de(en.getKey());
            suma3(o, 0, e.cenit, w);
            o[3] += e.brilloSol * w;
            suma3(o, 4, e.horizonte, w);
            o[7] += e.brilloLuna * w;
            suma3(o, 8, e.halo, w);
            o[11] += e.noche * w;
            suma3(o, 12, e.cenitNoche, w);
            o[15] += e.ocaso * w;
            suma3(o, 16, e.horizonteNoche, w);
            o[19] += e.estrellas * w;
            suma3(o, 20, e.sol, w);
            o[23] += e.fuerza * w;
            suma3(o, 24, e.luna, w);
            o[27] += e.brilloNoche * w;
            suma3(o, 28, e.nubesColor, e.nubes * w);
            o[31] += e.brilloDia * w;
            suma3(o, 32, e.tiempo, w);
            o[35] += e.haloFuerza * w;
            o[36] += e.nubes * w;
            o[37] += e.nubesOscuro * e.nubes * w;
            o[38] += e.cubierto * w;
            o[39] += e.estrellasDia * w;
            o[40] += e.lunaDia * w;
            o[41] += e.tinteSuelo * w;
            o[42] += e.nieblaManana * w;
            o[43] += e.remolino * w;
            o[44] += e.mar * w;
            o[45] += e.cienaga * w;
        }
        o[47] = 1;
    }

    private static void suma3(float[] o, int i, float[] v, float w) {
        o[i] += v[0] * w;
        o[i + 1] += v[1] * w;
        o[i + 2] += v[2] * w;
    }

    /**
     * La hora del cielo de alrededor: la media (en el circulo, por el camino corto) de las horas fijas de las regiones con su
     * peso, y lo que pesan juntas; {@code o} = {hora (NaN si ninguna), peso}.
     */
    public static void hora(Map<String, Float> pesos, float[] o) {
        double cx = 0, cz = 0, w = 0;
        for (Map.Entry<String, Float> en : pesos.entrySet()) {
            float p = en.getValue();
            float h = de(en.getKey()).hora;
            if (!(p > 1e-4F) || Float.isNaN(h)) continue;
            cx += Math.cos(h * Math.PI * 2) * p;
            cz += Math.sin(h * Math.PI * 2) * p;
            w += p;
        }
        if (w < 1e-4 || cx * cx + cz * cz < 1e-10) {
            o[0] = Float.NaN;
            o[1] = 0;
            return;
        }
        double a = Math.atan2(cz, cx) / (Math.PI * 2);
        o[0] = (float) (a - Math.floor(a));
        o[1] = (float) Math.min(1, w);
    }

    /** Cuanto hay de los relampagos de la tormenta alrededor (con los pesos). */
    public static float rayos(Map<String, Float> pesos) {
        float r = 0;
        for (Map.Entry<String, Float> en : pesos.entrySet()) r += de(en.getKey()).rayos * en.getValue();
        return Math.min(1, r);
    }
}
