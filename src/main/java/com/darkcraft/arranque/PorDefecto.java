package com.darkcraft.arranque;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Properties;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Lo que Dark Craft deja puesto la PRIMERA vez que arranca en un cliente (parte 6): la lejania de Distant Horizons a
 * 192 chunks (256 hasta la parte 8a) (sin su actualizador automatico: DH va dentro del jar) y los shaders encendidos con
 * Luz Áurea, el shader de Dark Craft (parte 9l: va dentro del jar y se copia a {@code shaderpacks/} en cada arranque si
 * falta o ha cambiado; antes, Complementary Unbound, que baja el instalador).
 *
 * <p>Se hace una sola vez por instalacion (lo apunta en {@code config/darkcraft-arranque.properties}): si luego el
 * jugador cambia la lejania o los shaders, se respeta. Ademas, los ajustes segun el ordenador ({@link Ajustes}: una vez, o
 * si cambia el ordenador) y el tope de la lejania (512 chunks, en cada arranque). Lo llama {@link Arranque} antes de que arranque el juego (Oculus
 * lee su configuracion al crear las opciones, antes de construir los mods). Solo Java: aqui todavia no se puede tocar
 * ninguna clase de Minecraft.</p>
 */
public final class PorDefecto {
    private PorDefecto() {}

    /** La lejania de Distant Horizons por defecto (respuesta 82 del plan; 88 del plan nuevo: "menos de 256"). */
    public static final int LEJANIA = 192;
    public static final String MARCA = "darkcraft-arranque.properties";
    /** El shader de Dark Craft (parte 9l): va dentro del jar y se copia a {@code shaderpacks/} con este nombre. */
    public static final String LUZ_AUREA = "Luz Áurea.zip";
    static final String LUZ_AUREA_JAR = "/darkcraft/shaderpacks/luz_aurea.zip";
    /** Version de los shaders por defecto (si sube, se ponen una vez mas): 1 = Complementary (parte 6); 2 = Luz Áurea (9l). */
    static final int SHADERS_VERSION = 2;
    static final String DH = "DistantHorizons.toml";
    static final String OCULUS = "oculus.properties";

    /**
     * Version de lo que se pone por defecto en DH (si sube, se vuelve a poner una vez): 1 = la lejania, sin actualizador
     * (DH va dentro del jar: no se puede actualizar solo) y con los bloques sin choque en la lejania ({@code blocksToIgnore}
     * NONE); 2 = ademas, la lejania se genera solo con chunks de verdad ({@code generatorPlan} CHUNKS_ONLY: la "superficie
     * aproximada" de DH sale del ruido de los generadores de Minecraft, y un generador propio no lo tiene); 3 = la lejania a
     * 192 (el usuario la queria por debajo de 256).
     */
    static final int DH_VERSION = 3;

    /** Lo minimo para DH: el resto lo rellena el al arrancar (y respeta estos valores). */
    static final String DH_MINIMO = String.join("\n",
            "# Dark Craft: la lejania de Distant Horizons empieza en " + LEJANIA + " chunks (se puede cambiar en Opciones > Lejania).",
            "[client]",
            "\t[client.advanced]",
            "\t\t[client.advanced.graphics]",
            "\t\t\t[client.advanced.graphics.quality]",
            "\t\t\t\tlodChunkRenderDistanceRadius = " + LEJANIA,
            "\t\t\t[client.advanced.graphics.culling]",
            "\t\t\t\tblocksToIgnore = \"NONE\"",
            "\t\t[client.advanced.autoUpdater]",
            "\t\t\tenableAutoUpdater = false",
            "[common]",
            "\t[common.worldGenerator]",
            "\t\tgeneratorPlan = \"CHUNKS_ONLY\"",
            "");

    /** En un servidor dedicado: sin actualizador y la lejania solo con chunks de verdad (la manda el servidor). */
    static final String DH_SERVIDOR = String.join("\n",
            "# Dark Craft: Distant Horizons va dentro del jar de Dark Craft (no se actualiza solo).",
            "[client]",
            "\t[client.advanced]",
            "\t\t[client.advanced.autoUpdater]",
            "\t\t\tenableAutoUpdater = false",
            "[common]",
            "\t[common.worldGenerator]",
            "\t\tgeneratorPlan = \"CHUNKS_ONLY\"",
            "");
    /** Version de lo del servidor dedicado (1 = sin actualizador; 2 = y solo chunks de verdad). */
    static final int SERVIDOR_VERSION = 2;

    private static final Pattern RADIO = Pattern.compile("(?m)^(\\s*lodChunkRenderDistanceRadius\\s*=\\s*)(\\d+)");
    private static final Pattern ACTUALIZADOR = Pattern.compile("(?m)^(\\s*enableAutoUpdater\\s*=\\s*)true\\b");
    private static final Pattern IGNORAR = Pattern.compile("(?m)^(\\s*blocksToIgnore\\s*=\\s*)\"[A-Z_]+\"");
    private static final Pattern PLAN = Pattern.compile("(?m)^(\\s*generatorPlan\\s*=\\s*)\"[A-Z_]+\"");

    /** Aplica lo que falte; devuelve lo que ha hecho (para el registro). Nunca lanza. */
    public static List<String> aplicar(Path juego) {
        List<String> hecho = new ArrayList<>();
        try {
            Path config = juego.resolve("config");
            Files.createDirectories(config);
            Path fm = config.resolve(MARCA);
            Properties marca = new Properties();
            if (Files.exists(fm)) try (InputStream in = Files.newInputStream(fm)) {
                marca.load(in);
            }
            boolean cambia = false;
            // Luz Aurea: cada arranque, la del jar (cada version del mod trae la suya)
            try {
                String r = copiarLuzAurea(juego.resolve("shaderpacks"));
                if (r != null) hecho.add("Luz Áurea: " + r);
            } catch (Throwable t) {
                hecho.add("Luz Áurea: no se ha podido copiar: " + t);
            }
            if (version(marca.getProperty("lejania")) < DH_VERSION) {
                String r = lejania(config);
                hecho.add(r);
                if (r.startsWith("lejania:")) {
                    marca.setProperty("lejania", String.valueOf(DH_VERSION));
                    cambia = true;
                }
            }
            if (version(marca.getProperty("shaders")) < SHADERS_VERSION) {
                try {
                    String r = shaders(juego, config);
                    hecho.add(r);
                    if (r.startsWith("shaders:")) {
                        marca.setProperty("shaders", String.valueOf(SHADERS_VERSION));
                        cambia = true;
                    }
                } catch (Throwable t) {
                    hecho.add("shaders: fallo: " + t);
                }
            }
            // los ajustes segun el ordenador (una vez, o si cambia) y el tope de la lejania (siempre)
            if (Ajustes.aplicar(juego, marca, hecho)) cambia = true;
            if (cambia) try (OutputStream out = Files.newOutputStream(fm)) {
                marca.store(out, "Dark Craft: lo que ya se ha puesto por defecto una vez (borra una linea para repetirlo)");
            }
        } catch (Throwable t) {
            hecho.add("fallo: " + t);
        }
        return hecho;
    }

    static int version(String v) {
        try {
            return v == null ? 0 : Integer.parseInt(v.trim());
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    /** "lejania: ..." si queda puesta; otra cosa si no se ha podido (se reintenta en el siguiente arranque). */
    static String lejania(Path config) throws IOException {
        Path f = config.resolve(DH);
        if (!Files.exists(f)) {
            Files.writeString(f, DH_MINIMO, StandardCharsets.UTF_8);
            return "lejania: " + DH + " creado con " + LEJANIA + " chunks, sin actualizador";
        }
        String s = Files.readString(f, StandardCharsets.UTF_8);
        Matcher m = RADIO.matcher(s);
        if (!m.find()) return "lejania pendiente: " + DH + " no tiene lodChunkRenderDistanceRadius";
        String antes = m.group(2);
        String t = RADIO.matcher(s).replaceFirst("$1" + LEJANIA);
        t = ACTUALIZADOR.matcher(t).replaceAll("$1false");
        t = IGNORAR.matcher(t).replaceAll("$1\"NONE\"");
        t = PLAN.matcher(t).replaceAll("$1\"CHUNKS_ONLY\"");
        if (!t.equals(s)) Files.writeString(f, t, StandardCharsets.UTF_8);
        return "lejania: " + antes + " -> " + LEJANIA + " chunks en el " + DH + " que habia (sin actualizador, solo chunks)";
    }

    /** En un servidor dedicado (una vez): DH sin actualizador (va dentro del jar). */
    public static List<String> servidor(Path juego) {
        List<String> hecho = new ArrayList<>();
        try {
            Path config = juego.resolve("config");
            Files.createDirectories(config);
            Path fm = config.resolve(MARCA);
            Properties marca = new Properties();
            if (Files.exists(fm)) try (InputStream in = Files.newInputStream(fm)) {
                marca.load(in);
            }
            if (version(marca.getProperty("servidor")) >= SERVIDOR_VERSION) return hecho;
            Path f = config.resolve(DH);
            if (!Files.exists(f)) {
                Files.writeString(f, DH_SERVIDOR, StandardCharsets.UTF_8);
                hecho.add("servidor: " + DH + " creado sin actualizador y solo con chunks");
            } else {
                String s = Files.readString(f, StandardCharsets.UTF_8);
                String t = ACTUALIZADOR.matcher(s).replaceAll("$1false");
                t = PLAN.matcher(t).replaceAll("$1\"CHUNKS_ONLY\"");
                if (!t.equals(s)) Files.writeString(f, t, StandardCharsets.UTF_8);
                hecho.add("servidor: " + DH + " sin actualizador y solo con chunks");
            }
            marca.setProperty("servidor", String.valueOf(SERVIDOR_VERSION));
            try (OutputStream out = Files.newOutputStream(fm)) {
                marca.store(out, "Dark Craft: lo que ya se ha puesto por defecto una vez (borra una linea para repetirlo)");
            }
        } catch (Throwable t) {
            hecho.add("fallo: " + t);
        }
        return hecho;
    }

    /**
     * Copia Luz Áurea (dentro del jar) a {@code shaderpacks/} si falta o es distinta: "copiado", "igual" o null si el jar no
     * la lleva. Se escribe aparte y se cambia de nombre al final (un zip a medias no lo lee nadie).
     */
    static String copiarLuzAurea(Path dir) throws IOException {
        byte[] datos;
        try (InputStream in = PorDefecto.class.getResourceAsStream(LUZ_AUREA_JAR)) {
            if (in == null) return null;
            datos = in.readAllBytes();
        }
        Files.createDirectories(dir);
        Path f = dir.resolve(LUZ_AUREA);
        if (Files.exists(f) && Files.size(f) == datos.length && java.util.Arrays.equals(Files.readAllBytes(f), datos)) return "igual";
        Path tmp = dir.resolve("luz_aurea.zip.tmp");
        Files.write(tmp, datos);
        Files.move(tmp, f, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        return "copiado a shaderpacks/ (" + datos.length / 1024 + " KiB)";
    }

    /** "shaders: ..." si quedan puestos (Luz Áurea; si no esta, Complementary); si no hay ninguno, se reintenta despues. */
    static String shaders(Path juego, Path config) throws IOException {
        Path dir = juego.resolve("shaderpacks");
        String pack = Files.exists(dir.resolve(LUZ_AUREA)) ? LUZ_AUREA : buscarPack(dir);
        if (pack == null) return "shaders pendientes: no hay Luz Áurea ni Complementary en shaderpacks/";
        Path f = config.resolve(OCULUS);
        Properties p = new Properties();
        if (Files.exists(f)) try (InputStream in = Files.newInputStream(f)) {
            p.load(in);
        }
        String antes = p.getProperty("shaderPack", "") + (("false".equals(p.getProperty("enableShaders"))) ? " (apagados)" : "");
        p.setProperty("shaderPack", pack);
        p.setProperty("enableShaders", "true");
        p.setProperty("disableUpdateMessage", "true");
        try (OutputStream out = Files.newOutputStream(f)) {
            p.store(out, "This file stores configuration options for Iris, such as the currently active shaderpack");
        }
        return "shaders: " + pack + " encendido (antes: " + (antes.isEmpty() ? "ninguno" : antes) + ")";
    }

    /** El zip de Complementary Unbound (o, si no, cualquier Complementary) de la carpeta de shaders. */
    static String buscarPack(Path dir) throws IOException {
        if (!Files.isDirectory(dir)) return null;
        String unbound = null, otro = null;
        try (DirectoryStream<Path> ds = Files.newDirectoryStream(dir)) {
            for (Path p : ds) {
                String n = p.getFileName().toString();
                String l = n.toLowerCase(Locale.ROOT);
                if (!l.startsWith("complementary") || !(l.endsWith(".zip") || Files.isDirectory(p))) continue;
                if (l.contains("unbound")) {
                    if (unbound == null || n.compareTo(unbound) > 0) unbound = n;
                } else if (otro == null || n.compareTo(otro) > 0) otro = n;
            }
        }
        return unbound != null ? unbound : otro;
    }
}
