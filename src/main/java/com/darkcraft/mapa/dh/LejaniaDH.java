package com.darkcraft.mapa.dh;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.mapa.GeneradorContinente;
import com.seibel.distanthorizons.api.DhApi;
import com.seibel.distanthorizons.api.enums.worldGeneration.EDhApiWorldGenerationStep;
import com.seibel.distanthorizons.api.interfaces.world.IDhApiLevelWrapper;
import com.seibel.distanthorizons.api.methods.events.abstractEvents.DhApiLevelLoadEvent;
import com.seibel.distanthorizons.api.methods.events.sharedParameterObjects.DhApiEventParam;
import com.seibel.distanthorizons.api.objects.DhApiResult;
import com.seibel.distanthorizons.api.objects.data.DhApiTerrainDataPoint;
import com.seibel.distanthorizons.api.objects.data.IDhApiFullDataSource;
import net.minecraft.server.level.ServerLevel;

import java.util.List;
import java.util.Locale;

/**
 * La lejania de Distant Horizons en las Tierras Veladas (fase 2, parte 9d): cuando DH carga un mundo del servidor hecho con
 * nuestro generador ({@link GeneradorContinente}), le pone {@link GeneradorLejano} para lo de lejos. Solo se toca si DH
 * esta cargado ({@code RegistroMapa}: si no, esta clase ni se carga).
 */
public final class LejaniaDH {
    private LejaniaDH() {}

    /** El ultimo mundo del servidor al que se le ha puesto el generador (para la prueba). */
    private static volatile IDhApiLevelWrapper ultimo;
    private static volatile String estado = "sin mundo todavia";

    public static void registrar() {
        DhApi.events.bind(DhApiLevelLoadEvent.class, new AlCargar());
        DarkCraftMod.LOGGER.info("[lejania] Distant Horizons {} (API {}.{}): la lejania de las Tierras Veladas sale de Dark Craft",
                DhApi.getModVersion(), DhApi.getApiMajorVersion(), DhApi.getApiMinorVersion());
    }

    private static final class AlCargar extends DhApiLevelLoadEvent {
        @Override
        public void onLevelLoad(DhApiEventParam<DhApiLevelLoadEvent.EventParam> e) {
            IDhApiLevelWrapper nivel = e.value.levelWrapper;
            try {
                if (!(nivel.getWrappedMcObject() instanceof ServerLevel sl)) return;
                if (!(sl.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
                DhApiResult<Void> r = DhApi.worldGenOverrides.registerWorldGeneratorOverride(nivel, new GeneradorLejano(nivel));
                estado = sl.dimension().location() + ": " + (r.success ? "con el generador de la lejania" : "no se ha podido (" + r.message + ")");
                if (r.success) ultimo = nivel;
                DarkCraftMod.LOGGER.info("[lejania] {}", estado);
            } catch (Throwable t) {
                estado = "fallo: " + t;
                DarkCraftMod.LOGGER.error("[lejania] no se ha podido poner el generador de la lejania", t);
            }
        }
    }

    public static String estado() {
        return estado + "; " + GeneradorLejano.resumen();
    }

    /**
     * La prueba del servidor: unas secciones de la lejania (en sitios y detalles distintos) sobre unos datos de mentira que
     * miran lo mismo que DH (sin huecos, de arriba abajo, el detalle 0...). Devuelve la linea del informe.
     */
    public static String probar(int[][] sitios) {
        IDhApiLevelWrapper nivel = ultimo;
        if (nivel == null) return "Lejania 9d: Distant Horizons no ha cargado el mundo (" + estado + ")";
        GeneradorLejano g = new GeneradorLejano(nivel);
        Prueba p = new Prueba();
        long t0 = System.nanoTime();
        int n = 0;
        for (int[] s : sitios) {
            int det = s[2], w = 64 << det;
            g.llenar(Math.floorDiv(s[0], w) * w, Math.floorDiv(s[1], w) * w, det, p);
            n++;
        }
        double ms = (System.nanoTime() - t0) / 1e6;
        return String.format(Locale.ROOT, "Lejania 9d: %s; %d secciones de prueba en %.0f ms (%.1f cada una), %d columnas, %.1f tramos "
                        + "por columna (max %d), lo mas alto %d, columnas mal %d%s", estado, n, ms, ms / n, p.columnas,
                p.puntos / (double) Math.max(1, p.columnas), p.max, p.cima, p.mal, p.error == null ? "" : " (" + p.error + ")");
    }

    /** Unos datos de DH de mentira: miran cada columna como DH (sin nulos, detalle 0, sin huecos ni solapes). */
    private static final class Prueba implements IDhApiFullDataSource {
        int columnas, puntos, max, mal, cima = Integer.MIN_VALUE;
        String error;

        @Override
        public int getWidthInDataColumns() {
            return 64;
        }

        @Override
        public List<DhApiTerrainDataPoint> setApiDataPointColumn(int x, int z, EDhApiWorldGenerationStep paso,
                                                                 List<DhApiTerrainDataPoint> l) {
            columnas++;
            puntos += l.size();
            max = Math.max(max, l.size());
            String e = null;
            if (x < 0 || z < 0 || x >= 64 || z >= 64) e = "fuera: " + x + "," + z;
            int abajo = Integer.MAX_VALUE;
            for (int i = 0; i < l.size() && e == null; i++) {
                DhApiTerrainDataPoint d = l.get(i);
                if (d == null) e = "un punto nulo";
                else if (d.detailLevel != 0) e = "detalle " + d.detailLevel;
                else if (d.bottomYBlockPos >= d.topYBlockPos) e = "al reves: " + d.bottomYBlockPos + ".." + d.topYBlockPos;
                else if (i > 0 && d.topYBlockPos != abajo) e = "hueco entre " + abajo + " y " + d.topYBlockPos;
                else if (d.blockStateWrapper == null || d.biomeWrapper == null) e = "sin bloque o sin bioma";
                else {
                    if (!d.blockStateWrapper.isAir()) cima = Math.max(cima, d.topYBlockPos - 1 + com.darkcraft.mapa.Terreno.MIN_Y);
                    abajo = d.bottomYBlockPos;
                }
            }
            if (e == null && abajo != 0) e = "no llega abajo (" + abajo + ")";
            if (e != null) {
                mal++;
                if (error == null) error = e;
            }
            return l;
        }

        @Override
        public List<DhApiTerrainDataPoint> getApiDataPointColumn(int x, int z) {
            return List.of();
        }
    }
}
