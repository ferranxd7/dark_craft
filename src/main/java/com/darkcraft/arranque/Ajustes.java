package com.darkcraft.arranque;

import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Los ajustes automaticos (30-11-2026: "que el mod detecte el pc y ponga los ajustes para que vaya bien"). Antes de que
 * arranque el juego mira la memoria que tiene el juego (la que se le da en TLauncher), la del ordenador y los procesadores,
 * y pone lo que mas pesa: la lejania de Distant Horizons, su calidad y sus hilos, y la distancia de vista y de simulacion
 * del juego. Se pone una vez por cada version de estos ajustes, o si cambia el ordenador; despues se respeta lo que cambie el
 * jugador. Lo que se mira en <b>cada</b> arranque es el tope de la lejania ({@link #TOPE_LEJANIA}: con 1024 chunks, casi todo
 * el mapa, el juego iba muy lento). Solo Java: aqui todavia no se puede tocar ninguna clase de Minecraft (la tarjeta grafica
 * no se puede mirar hasta que hay ventana).
 */
public final class Ajustes {
    private Ajustes() {}

    /** La lejania mas grande que se deja (respuesta 5 del 30-11-2026). */
    public static final int TOPE_LEJANIA = 512;
    /** Version de los ajustes automaticos (si sube, se vuelven a poner una vez). */
    static final int VERSION = 2;

    /** Lo que se pone en cada nivel de ordenador. */
    record Nivel(String nombre, int lejania, String calidad, int hilos, int vista, int simulacion) {}

    /** El nivel del ordenador: por la memoria del juego (GB) y los procesadores logicos. */
    static Nivel nivel(double gbJuego, int cpus) {
        // (la lejania con dos hilos como minimo, como la de Distant Horizons por defecto: con uno no da abasto con los chunks
        // que llegan al moverse deprisa y los va guardando hasta quedarse sin memoria —la prueba de la build 50—)
        if (gbJuego < 5.5 || cpus <= 4) return new Nivel("bajo", 128, "LOW", Math.max(2, cpus / 4), 8, 6);
        if (gbJuego < 7.5 || cpus <= 6) return new Nivel("medio", 256, "MEDIUM", Math.max(2, cpus / 3), 12, 8);
        if (gbJuego < 11.5 || cpus <= 10) return new Nivel("alto", 384, "MEDIUM", Math.max(3, Math.min(5, cpus / 2)), 14, 10);
        return new Nivel("muy alto", 512, "MEDIUM", Math.min(6, cpus / 2), 16, 10);
    }

    private static final Pattern RADIO = Pattern.compile("(?m)^(\\s*lodChunkRenderDistanceRadius\\s*=\\s*)(\\d+)");
    private static final Pattern HORIZONTAL = Pattern.compile("(?m)^(\\s*horizontalQuality\\s*=\\s*)\"[A-Z_]+\"");
    private static final Pattern VERTICAL = Pattern.compile("(?m)^(\\s*verticalQuality\\s*=\\s*)\"[A-Z_]+\"");
    private static final Pattern HILOS = Pattern.compile("(?m)^(\\s*numberOfThreads\\s*=\\s*)(\\d+)");

    /**
     * Pone el tope de la lejania (siempre) y, si toca, los ajustes del nivel del ordenador. {@code marca} son las propiedades
     * de {@code darkcraft-arranque.properties} (se apunta ahi lo que se ha puesto); devuelve si las ha cambiado.
     */
    static boolean aplicar(Path juego, Properties marca, List<String> hecho) {
        boolean cambia = false;
        try {
            Path config = juego.resolve("config");
            Runtime rt = Runtime.getRuntime();
            double gbJuego = rt.maxMemory() / (1024.0 * 1024 * 1024);
            int cpus = rt.availableProcessors();
            double gbPc = memoriaPc() / (1024.0 * 1024 * 1024);
            Nivel n = nivel(gbJuego, cpus);
            String firma = VERSION + "|" + Math.round(gbJuego) + "|" + Math.round(gbPc) + "|" + cpus;
            boolean toca = !firma.equals(marca.getProperty("ajustes"));
            Path dh = config.resolve(PorDefecto.DH);
            if (toca) {
                hecho.add(String.format("ajustes: ordenador %s (juego %.1f GB, ordenador %.0f GB, %d procesadores): lejania %d, "
                        + "calidad %s, %d hilos, vista %d, simulacion %d", n.nombre, gbJuego, gbPc, cpus, n.lejania, n.calidad,
                        n.hilos, n.vista, n.simulacion));
                distantHorizons(dh, n, hecho);
                opciones(juego.resolve("options.txt"), n, hecho);
                marca.setProperty("ajustes", firma);
                marca.setProperty("ajustes_nivel", n.nombre);
                cambia = true;
            }
            String t = tope(dh);
            if (t != null) hecho.add(t);
        } catch (Throwable t) {
            hecho.add("ajustes: fallo: " + t);
        }
        return cambia;
    }

    /** La memoria del ordenador (o 0 si no se sabe). */
    static long memoriaPc() {
        try {
            if (ManagementFactory.getOperatingSystemMXBean() instanceof com.sun.management.OperatingSystemMXBean os)
                return os.getTotalMemorySize();
        } catch (Throwable ignorado) {
            // (otra maquina virtual de Java)
        }
        return 0;
    }

    /** La lejania nunca por encima del tope (en cada arranque). */
    static String tope(Path dh) throws IOException {
        if (!Files.exists(dh)) return null;
        String s = Files.readString(dh, StandardCharsets.UTF_8);
        Matcher m = RADIO.matcher(s);
        if (!m.find()) return null;
        int r = Integer.parseInt(m.group(2));
        if (r <= TOPE_LEJANIA) return null;
        Files.writeString(dh, RADIO.matcher(s).replaceFirst("$1" + TOPE_LEJANIA), StandardCharsets.UTF_8);
        return "ajustes: la lejania de Distant Horizons estaba en " + r + " chunks: se deja en " + TOPE_LEJANIA + " (el tope)";
    }

    /** Distant Horizons: la lejania, la calidad y los hilos (si su configuracion aun no esta, se crea con lo minimo). */
    static void distantHorizons(Path dh, Nivel n, List<String> hecho) throws IOException {
        String s = Files.exists(dh) ? Files.readString(dh, StandardCharsets.UTF_8) : PorDefecto.DH_MINIMO;
        String t = poner(s, RADIO, "lodChunkRenderDistanceRadius = " + n.lejania, "[client.advanced.graphics.quality]");
        t = poner(t, HORIZONTAL, "horizontalQuality = \"" + n.calidad + "\"", "[client.advanced.graphics.quality]");
        t = poner(t, VERTICAL, "verticalQuality = \"" + n.calidad + "\"", "[client.advanced.graphics.quality]");
        t = poner(t, HILOS, "numberOfThreads = " + n.hilos, "[common.multiThreading]");
        if (!t.equals(s) || !Files.exists(dh)) {
            Files.writeString(dh, t, StandardCharsets.UTF_8);
            hecho.add("ajustes: " + PorDefecto.DH + " puesto");
        }
    }

    /** Cambia la clave (si esta) o la mete debajo de su seccion (que se crea si falta). */
    static String poner(String s, Pattern clave, String linea, String seccion) {
        Matcher m = clave.matcher(s);
        if (m.find()) {
            String valor = linea.substring(linea.indexOf('=') + 1).trim();
            return clave.matcher(s).replaceFirst(Matcher.quoteReplacement(m.group(1) + valor));
        }
        int i = s.indexOf(seccion);
        if (i < 0) return s + (s.endsWith("\n") ? "" : "\n") + seccion + "\n\t" + linea + "\n";
        int fin = s.indexOf('\n', i);
        if (fin < 0) return s + "\n\t" + linea + "\n";
        return s.substring(0, fin + 1) + "\t" + linea + "\n" + s.substring(fin + 1);
    }

    /** Las opciones del juego: la distancia de vista y la de simulacion. */
    static void opciones(Path f, Nivel n, List<String> hecho) throws IOException {
        List<String> lineas = Files.exists(f) ? new ArrayList<>(Files.readAllLines(f, StandardCharsets.UTF_8)) : new ArrayList<>();
        boolean vista = false, sim = false;
        for (int i = 0; i < lineas.size(); i++) {
            String l = lineas.get(i);
            if (l.startsWith("renderDistance:")) {
                lineas.set(i, "renderDistance:" + n.vista);
                vista = true;
            } else if (l.startsWith("simulationDistance:")) {
                lineas.set(i, "simulationDistance:" + n.simulacion);
                sim = true;
            }
        }
        if (!vista) lineas.add("renderDistance:" + n.vista);
        if (!sim) lineas.add("simulationDistance:" + n.simulacion);
        Files.write(f, lineas, StandardCharsets.UTF_8);
        hecho.add("ajustes: options.txt (vista " + n.vista + ", simulacion " + n.simulacion + ")");
    }
}
