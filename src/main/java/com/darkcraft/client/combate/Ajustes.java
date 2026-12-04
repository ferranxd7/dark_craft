package com.darkcraft.client.combate;

import com.darkcraft.DarkCraftMod;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.Reader;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;

/**
 * Los ajustes de Dark Craft del cliente (parte 13a; el formulario de los enemigos, respuesta 1: "en tercera persona, y que eso
 * de tercera o primera persona se pueda cambiar en ajustes del juego en un nuevo apartado"): la vista (tercera persona, la de
 * Dark Craft, o primera), el hombro de la camara, su distancia y el punto de mira. Se guardan en
 * {@code config/darkcraft-cliente.properties}; los cambia {@link PantallaDarkCraft} (el boton "Dark Craft..." de las opciones
 * del juego) y la tecla de cambiar la vista (F5).
 */
public final class Ajustes {
    private Ajustes() {}

    /** Cuando se ve el punto de mira en tercera persona. */
    public enum Mira { SIEMPRE, AL_MIRAR, NUNCA }

    /** La vista: tercera persona (la camara de Dark Craft) o primera. En la prueba de la CI, primera (salvo que la pida). */
    public static boolean tercera = !Boolean.getBoolean("darkcraft.ciClient");
    /** El hombro de la camara: 1 derecho, -1 izquierdo, 0 en medio. */
    public static int hombro = 1;
    /** Lo lejos de la camara (en bloques). */
    public static double distancia = 4.0;
    public static Mira mira = Mira.AL_MIRAR;

    public static final double DIST_MIN = 2.5, DIST_MAX = 7.0;

    private static Path ruta() {
        return FMLPaths.CONFIGDIR.get().resolve("darkcraft-cliente.properties");
    }

    public static void cargar() {
        Path p = ruta();
        if (!Files.exists(p)) return;
        Properties pr = new Properties();
        try (Reader r = Files.newBufferedReader(p, StandardCharsets.UTF_8)) {
            pr.load(r);
            if (!Boolean.getBoolean("darkcraft.ciClient"))
                tercera = !"primera".equals(pr.getProperty("vista", "tercera"));
            hombro = Integer.parseInt(pr.getProperty("hombro", "1"));
            hombro = hombro > 0 ? 1 : hombro < 0 ? -1 : 0;
            distancia = Math.max(DIST_MIN, Math.min(DIST_MAX, Double.parseDouble(pr.getProperty("distancia", "4.0"))));
            mira = Mira.valueOf(pr.getProperty("mira", "AL_MIRAR"));
        } catch (Exception ex) {
            DarkCraftMod.LOGGER.warn("[Dark Craft] no se pudieron leer los ajustes del cliente: {}", ex.toString());
        }
    }

    public static void guardar() {
        if (Boolean.getBoolean("darkcraft.ciClient")) return;
        Properties pr = new Properties();
        pr.setProperty("vista", tercera ? "tercera" : "primera");
        pr.setProperty("hombro", Integer.toString(hombro));
        pr.setProperty("distancia", Double.toString(distancia));
        pr.setProperty("mira", mira.name());
        try (Writer w = Files.newBufferedWriter(ruta(), StandardCharsets.UTF_8)) {
            pr.store(w, "Dark Craft: los ajustes del cliente (la vista y la camara)");
        } catch (Exception ex) {
            DarkCraftMod.LOGGER.warn("[Dark Craft] no se pudieron guardar los ajustes del cliente: {}", ex.toString());
        }
    }

    /** Pone la camara del juego como dicen los ajustes (tercera persona: la de detras, que mueve {@link Camara}). */
    public static void aplicarVista() {
        Minecraft mc = Minecraft.getInstance();
        CameraType quiero = tercera ? CameraType.THIRD_PERSON_BACK : CameraType.FIRST_PERSON;
        if (mc.options.getCameraType() != quiero) mc.options.setCameraType(quiero);
        Camara.reiniciar();
    }
}
