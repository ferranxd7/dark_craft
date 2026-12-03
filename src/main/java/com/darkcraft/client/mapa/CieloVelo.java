package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.Terreno;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.HashMap;
import java.util.Map;

/**
 * Lo que Dark Craft le cuenta a Velo (el motor de shaders del mod, parte 9l) para Luz Áurea, el shader del mod: los pesos de
 * los estilos de cielo alrededor de la camara (cada region el suyo, como en Elden Ring; se mezclan a unos 200 bloques y
 * cambian despacio) y unos datos del sitio (la altura del fondo del valle y la del suelo, para la niebla de los valles; si se
 * esta en las Simas; lo oscuro del cielo de la isla de Carcava, en {@code velo_datos_c.x}; la tormenta de
 * arena del Yermo, en {@code velo_datos_c.y}). Los escribe en {@code net.irisshaders.iris.velo.Velo} por reflexion: sin Velo (con otro Oculus o sin
 * shaders) no hace nada.
 *
 * <p>Los estilos (los mismos numeros en Luz Áurea, {@code include/velo/cielos.glsl}): 0 tormenta violeta con luz dorada
 * (la primera imagen del usuario: Prados, Hondaraiz, Aurelia, los Ecos y el resto), 1 aureo (la segunda: el Corazon Aureo),
 * 2 carmesi (la tercera, el remolino rojo: el Paramo), 3 noche azul siempre (la cuarta: las Cumbres, la Escarcha y los
 * Dientes), 4 anochecer violeta eterno (Vael), 5 humo rojo y negro (Fragua y el Yermo), 6 verde turbio (la Cienaga) y 7 el
 * mar. La noche azul y el anochecer llevan ademas su hora del cielo ({@link #HORAS}). Luz Áurea tiene dos mas que salen del
 * humo: el 8, el desierto (lo del Yermo de Arena, {@code velo_datos_e.x}) y el 9, el del puerto (lo de la Ciudad Portuaria,
 * {@code velo_datos_e.z}; desde la parte 12e, cubierto de nubes gris oscuro de tormenta).</p>
 *
 * <p><b>Desde la parte 12f</b> (Velo 3): cada region su cielo ({@link CielosRegion}: hasta entonces once regiones tenian la
 * tormenta violeta). Se mezclan aqui, con los mismos pesos de alrededor (la region de cada sitio, no su estilo), y Velo se los
 * pasa a Luz Áurea ya mezclados ({@code velo_estilo_0} a {@code _11}), con la hora del cielo ya mezclada (la de cada region,
 * por el camino corto) y lo cubierto que esta. Los pesos de los ocho estilos siguen yendo (para un Luz Áurea de antes).</p>
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class CieloVelo {
    private CieloVelo() {}

    public static final int TORMENTA = 0, AUREO = 1, CARMESI = 2, NOCHE_AZUL = 3, ANOCHECER = 4, HUMO = 5, TURBIO = 6, MAR = 7;
    private static final Map<String, Integer> ESTILO = new HashMap<>();

    static {
        for (String r : new String[]{"prados", "hondaraiz", "aurelia", "ecos", "altiplano", "lithar", "sauceluto",
                "cefiro", "ferrogris", "brezales", "simas"})
            ESTILO.put(r, TORMENTA);
        ESTILO.put("corazon", AUREO);
        ESTILO.put("paramo", CARMESI);
        for (String r : new String[]{"cumbres", "escarcha", "dientes"}) ESTILO.put(r, NOCHE_AZUL);
        ESTILO.put("vael", ANOCHECER);
        ESTILO.put("fragua", HUMO);
        ESTILO.put("yermo", HUMO);
        // (parte 10o) la Ciudad Portuaria: en los ocho, el humo (con la hora del reloj: "con su dia y su noche"); lo que es de
        // ella lo pasa aparte (velo_datos_e.z) y Luz Áurea lo lleva a su estilo, el 9 (desde la parte 12e, cubierto y gris)
        ESTILO.put("puerto", HUMO);
        ESTILO.put("cienaga", TURBIO);
        ESTILO.put("mar", MAR);
    }

    /** El estilo de cielo de una region (por su id; las que no son de las Tierras Veladas, la tormenta violeta). */
    public static int estilo(String region) {
        return region == null ? TORMENTA : ESTILO.getOrDefault(region, TORMENTA);
    }

    /**
     * La hora del cielo de cada estilo en Velo (como {@code getTimeOfDay}: 0 mediodia, 0,25 la puesta, 0,5 medianoche, 0,75
     * la salida; NaN, la del reloj): la tormenta violeta (y el mar, que es "el resto") **siempre por la manana** con el sol
     * quieto, bajo y dorado al este (0,805: unos 16 grados por encima del horizonte con la inclinacion de Luz Áurea; el usuario
     * no quiere noche ahi: "quiero el morado pero de dia"), la noche azul con la luna alta (0,40: el sol 36 grados por debajo
     * del horizonte y la luna a 54 por encima) y el anochecer violeta de Vael con el sol recien puesto (0,254: 1,5 grados por
     * debajo). Velo mueve el sol, la luna y las sombras hacia esa hora con el peso de cada estilo; el reloj del mundo no cambia.
     * El carmesi del Paramo, **siempre a mediodia** (0; parte 10m, 1-12-2026: "que no se haga de noche porque si no no se ve
     * nada"; sin shaders tambien: {@link Cielo} y {@link Tiempo}).
     */
    static final float[] HORAS = {0.805F, Float.NaN, 0F, 0.40F, 0.254F, Float.NaN, Float.NaN, 0.805F};

    private static float[] cielo, datos;
    /** (Velo 3, parte 12f) El estilo de cielo ya mezclado (48 numeros) y la hora ya mezclada; null con un Velo de antes. */
    private static float[] estilo;
    private static java.lang.reflect.Field horaFija, pesoHora;
    private static java.lang.reflect.Field activo;
    /** (parte 12f) Lo de cada region alrededor (cuenta doble el sitio de la camara), a lo que va y lo de ahora. */
    private static final Map<String, Float> regObjetivo = new HashMap<>(), regAhora = new HashMap<>();
    private static final float[] mezcla = new float[48], horaMezcla = new float[2];
    private static boolean buscado, empezado;
    private static final float[] objetivo = new float[8], ahora = new float[8];
    /**
     * Lo oscuro del cielo de la isla de Carcava (30-11-2026: "bastante mas oscuro, solo ahi"; hasta la parte 12f, tambien los
     * Prados), de 0 a 1.
     */
    private static float oscuro, oscuroObjetivo;
    private static float valle, suelo, valleObjetivo, sueloObjetivo;
    /** (parte 10o) Lo de la Ciudad Portuaria alrededor (como los pesos: cuenta doble el sitio de la camara). */
    private static float puerto, puertoObjetivo;
    private static long ultimaMuestra = Long.MIN_VALUE;

    /** Busca Velo (una vez): sin el, nada. */
    private static boolean velo() {
        if (!buscado) {
            buscado = true;
            try {
                Class<?> v = Class.forName("net.irisshaders.iris.velo.Velo");
                cielo = (float[]) v.getField("CIELO").get(null);
                datos = (float[]) v.getField("DATOS").get(null);
                activo = v.getField("activo");
                try {
                    float[] hora = (float[]) v.getField("HORA").get(null);
                    System.arraycopy(HORAS, 0, hora, 0, Math.min(hora.length, HORAS.length));
                    try {
                        // (Velo 3, parte 12f) el estilo y la hora ya mezclados: la hora de cada estilo ya no se usa
                        estilo = (float[]) v.getField("ESTILO").get(null);
                        horaFija = v.getField("HORA_FIJA");
                        pesoHora = v.getField("PESO_HORA");
                        java.util.Arrays.fill(hora, Float.NaN);
                    } catch (NoSuchFieldException v2) {
                        estilo = null;
                        DarkCraftMod.LOGGER.info("[cielos] Velo sin el estilo ya mezclado (version 2): los cielos de antes");
                    }
                } catch (NoSuchFieldException viejo) {
                    DarkCraftMod.LOGGER.info("[cielos] Velo sin la hora del cielo (version vieja)");
                }
                DarkCraftMod.LOGGER.info("[cielos] Velo encontrado (version {}): Luz Áurea sabra la region", v.getField("VERSION").get(null));
            } catch (Throwable t) {
                cielo = datos = null;
                DarkCraftMod.LOGGER.info("[cielos] sin Velo (otro motor de shaders o ninguno): los shaders no sabran la region");
            }
        }
        return cielo != null;
    }

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel nivel = mc.level;
        if (nivel == null || !velo()) return;
        try {
            if (!(nivel.effects() instanceof EfectosTierras)) {
                activo.setBoolean(null, false);
                return;
            }
            Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
            muestrear(nivel, cam);
            // despacio hacia lo de alrededor (unos 3 segundos)
            float k = empezado ? 0.035F : 1;
            empezado = true;
            float suma = 0;
            for (int i = 0; i < 8; i++) {
                ahora[i] += (objetivo[i] - ahora[i]) * k;
                suma += ahora[i];
            }
            for (int i = 0; i < 8; i++) cielo[i] = suma > 0 ? ahora[i] / suma : (i == 0 ? 1 : 0);
            puerto += (puertoObjetivo - puerto) * k;
            // (parte 12f) lo de cada region, despacio, y su estilo y su hora ya mezclados (Velo 3)
            float sumaReg = 0;
            for (String r : regObjetivo.keySet()) regAhora.putIfAbsent(r, 0F);
            for (Map.Entry<String, Float> en : regAhora.entrySet()) {
                float v = en.getValue() + (regObjetivo.getOrDefault(en.getKey(), 0F) - en.getValue()) * k;
                en.setValue(v);
                sumaReg += v;
            }
            regAhora.values().removeIf(v -> v < 1e-4F);
            Map<String, Float> pesos = new HashMap<>();
            for (Map.Entry<String, Float> en : regAhora.entrySet())
                pesos.put(en.getKey(), sumaReg > 0 ? en.getValue() / sumaReg : 0F);
            CielosRegion.mezclar(pesos, mezcla);
            CielosRegion.hora(pesos, horaMezcla);
            if (estilo != null) {
                System.arraycopy(mezcla, 0, estilo, 0, Math.min(estilo.length, mezcla.length));
                horaFija.setFloat(null, horaMezcla[0]);
                pesoHora.setFloat(null, horaMezcla[1]);
            }
            valle += (valleObjetivo - valle) * Math.max(k, 0.02F);
            suelo += (sueloObjetivo - suelo) * Math.max(k, 0.1F);
            datos[0] = valle;
            datos[1] = suelo;
            datos[2] = "simas".equals(AireRegiones.regionEn(nivel, BlockPos.containing(cam))) ? 1 : 0;
            // lo cubierto que esta el cielo: se lo pasa ya hecho a Luz Aurea (velo_datos_b.w) para que el shader no tenga que
            // mezclar los estilos en cada pixel de la niebla y de las nubes (desde la parte 12f, el de cada region: CielosRegion;
            // con un Velo de antes, la tormenta violeta, el mar y la Ciudad Portuaria)
            float delPuerto = suma > 0 ? Math.min(cielo[HUMO], puerto / suma) : 0;
            datos[7] = estilo != null ? Math.min(1F, mezcla[38]) : Math.min(1F, cielo[TORMENTA] + cielo[MAR] + delPuerto);
            // el cielo mas oscuro de la isla de Carcava (velo_datos_c.x)
            oscuro += (oscuroObjetivo - oscuro) * k;
            datos[8] = oscuro;
            // la tormenta de arena del Yermo (velo_datos_c.y)
            datos[9] = TormentaArena.fuerza();
            // (parte 10h, con Velo 2: 24 datos) lo del Yermo de Arena alrededor, para su cielo con mucha luz y su calima
            // (velo_datos_e.x), y lo de dia que es alli (velo_datos_e.y: la calima solo de dia)
            if (datos.length >= 24) {
                datos[16] = TormentaArena.region();
                datos[17] = Math.max(0F, Math.min(1F, (float) Math.cos(nivel.getTimeOfDay(1F) * Math.PI * 2) * 2.2F + 0.4F));
                // (parte 10o) lo de la Ciudad Portuaria (velo_datos_e.z): su cielo (desde la parte 12e, cubierto de nubes gris
                // oscuro de tormenta), sin niebla
                datos[18] = delPuerto;
            }
            // (los relampagos de la tormenta: desde la parte 12f, lo de cada region —el mar, y algo en Sauceluto y Ferrogris—)
            Relampagos.tick(mc, nivel, cam, estilo != null ? CielosRegion.rayos(pesos) : cielo[TORMENTA] + cielo[MAR], datos);
            activo.setBoolean(null, true);
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.warn("[cielos] no se puede pasar la region a Velo", t);
            cielo = null;
        }
    }

    /**
     * Lo de alrededor (cada 10 ticks): el estilo de la region del sitio de la camara (cuenta doble) y de ocho sitios a 100
     * bloques; la altura del fondo del valle (lo mas bajo de 17 sitios hasta 300 bloques) y la del suelo bajo la camara.
     */
    private static void muestrear(ClientLevel nivel, Vec3 cam) {
        long t = nivel.getGameTime();
        if (t - ultimaMuestra < 10 && ultimaMuestra != Long.MIN_VALUE) return;
        ultimaMuestra = t;
        java.util.Arrays.fill(objetivo, 0);
        puertoObjetivo = 0;
        Map<String, Float> regiones = new HashMap<>();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        float osc = 0;
        for (int i = -1; i < 8; i++) {
            double x = cam.x, z = cam.z;
            if (i >= 0) {
                x += Math.cos(i * Math.PI / 4) * 100;
                z += Math.sin(i * Math.PI / 4) * 100;
            }
            p.set(x, Math.min(cam.y, 300), z);
            String region = AireRegiones.regionEn(nivel, p);
            int peso = i < 0 ? 2 : 1;
            objetivo[estilo(region)] += peso;
            if ("puerto".equals(region)) puertoObjetivo += peso;
            // (parte 12f) lo de cada region (lo de un chunk que el cliente no tiene, nada: el juego le da otro bioma)
            if (region != null) regiones.merge(region, (float) peso, Float::sum);
            // lo oscuro de la isla de Carcava y su puente (el cielo del mar, la tormenta: su bioma es el mar); desde la parte 12f
            // los Prados ya no (su tarde dorada) ni la tierra de junto al puente
            if ("mar".equals(region)) osc += peso * isla(x, z);
        }
        oscuroObjetivo = osc / 10F;
        if (!regiones.isEmpty()) {
            regObjetivo.clear();
            regObjetivo.putAll(regiones);
        }
        Terreno T = Terreno.get();
        double bajo = T.altura(cam.x, cam.z);
        sueloObjetivo = (float) bajo;
        for (int anillo = 1; anillo <= 2; anillo++)
            for (int i = 0; i < 8; i++) {
                double a = (i + 0.5 * anillo) * Math.PI / 4, d = 150 * anillo;
                bajo = Math.min(bajo, T.altura(cam.x + Math.cos(a) * d, cam.z + Math.sin(a) * d));
            }
        valleObjetivo = (float) Math.max(Terreno.MAR, bajo);
        if (ultimaMuestra == t && !empezado) {
            valle = valleObjetivo;
            suelo = sueloObjetivo;
        }
    }

    /**
     * Si (x, z) es de la isla de Carcava o de su puente (1 a menos de 450 bloques de la linea de la isla a la puerta de los
     * Prados; a 650, nada): ahi el cielo del mar (la tormenta), mas oscuro (desde la parte 12f, solo en el mar).
     */
    public static float isla(double x, double z) {
        double dz = Math.max(7650, Math.min(8320, z)) - z, dx = x - (-8250);
        double d = Math.sqrt(dx * dx + dz * dz);
        return d <= 450 ? 1F : d >= 650 ? 0F : (float) ((650 - d) / 200);
    }

    /**
     * Las estrellas fugaces ({@link EstrellasFugaces}, en cada fotograma, para que se muevan suaves): el brillo en
     * {@code velo_datos_c.z} (0: ninguna), el color en {@code velo_datos_c.w} (0 dorada, 1 azul, 2 violeta) y la cabeza y la
     * cola en {@code velo_datos_d} (acimut y altura de cada una, en radianes; x al este, z al sur).
     */
    static void fugaz(float brillo, int color, org.joml.Vector3f cabeza, org.joml.Vector3f cola) {
        if (datos == null || !velo()) return;
        datos[10] = brillo;
        datos[11] = Math.max(0, color);
        datos[12] = (float) Math.atan2(cabeza.z, cabeza.x);
        datos[13] = (float) Math.asin(Math.max(-1F, Math.min(1F, cabeza.y)));
        datos[14] = (float) Math.atan2(cola.z, cola.x);
        datos[15] = (float) Math.asin(Math.max(-1F, Math.min(1F, cola.y)));
    }

    /** Para la prueba: los pesos de ahora y los datos (desde la parte 12f, las regiones de alrededor, la hora y lo cubierto). */
    public static String estado() {
        if (!velo()) return "sin Velo";
        StringBuilder sb = new StringBuilder();
        if (estilo != null) {
            sb.append("regiones");
            regAhora.entrySet().stream().sorted((x, y) -> Float.compare(y.getValue(), x.getValue())).limit(4).forEach(en -> sb.append(
                    String.format(java.util.Locale.ROOT, " %s %.2f", en.getKey(), en.getValue() / Math.max(1e-4F, (float) regAhora.values()
                            .stream().mapToDouble(Float::doubleValue).sum()))));
            sb.append(Float.isNaN(horaMezcla[0]) ? "; hora del reloj" : String.format(java.util.Locale.ROOT, "; hora %.3f (peso %.2f)",
                    horaMezcla[0], horaMezcla[1]));
            sb.append(String.format(java.util.Locale.ROOT, ", cubierto %.2f, sol %.2f; ", mezcla[38], mezcla[3]));
        } else sb.append("(Velo sin el estilo ya mezclado) ");
        sb.append("estilos");
        for (int i = 0; i < 8; i++) sb.append(String.format(java.util.Locale.ROOT, " %.2f", cielo[i]));
        return sb.append(String.format(java.util.Locale.ROOT, "; valle %.0f, suelo %.0f, simas %.0f, oscuro %.2f; ", datos[0], datos[1],
                        datos[2], datos[8]))
                .append(String.format(java.util.Locale.ROOT, "arena %.2f; ", datos[9]))
                .append(datos.length >= 24 ? String.format(java.util.Locale.ROOT, "puerto %.2f; ", datos[18]) : "")
                .append(Relampagos.estado()).append("; ").append(EstrellasFugaces.estado()).toString();
    }
}
