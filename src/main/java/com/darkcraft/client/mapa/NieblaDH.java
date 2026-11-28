package com.darkcraft.client.mapa;

import com.darkcraft.DarkCraftMod;
import com.seibel.distanthorizons.api.DhApi;
import com.seibel.distanthorizons.api.methods.events.abstractEvents.DhApiBeforeFogRenderEvent;
import com.seibel.distanthorizons.api.methods.events.sharedParameterObjects.DhApiCancelableEventParam;
import com.seibel.distanthorizons.api.methods.events.sharedParameterObjects.DhApiMutableFogRenderParam;

/**
 * La niebla de cada region en la lejania de Distant Horizons (parte 9g; solo se carga si esta DH): DH quita la niebla del
 * juego y pinta la suya en lo de lejos, asi que la niebla espesa de la Cienaga, los Brezales, Hondaraiz... (la de
 * {@link Tiempo}) se le pasa a DH antes de cada fotograma: la niebla de lejos empieza y acaba antes y tapa del todo.
 */
public final class NieblaDH {
    private NieblaDH() {}

    public static void registrar() {
        DhApi.events.bind(DhApiBeforeFogRenderEvent.class, new AntesDeLaNiebla());
        DarkCraftMod.LOGGER.info("[tiempo] la niebla de cada region tambien en la lejania de Distant Horizons");
    }

    private static final class AntesDeLaNiebla extends DhApiBeforeFogRenderEvent {
        @Override
        public void beforeRender(DhApiCancelableEventParam<EventParam> e) {
            float k = Tiempo.nieblaAhora();
            if (k > 0.995F) return;
            DhApiMutableFogRenderParam f = e.value.getFogRenderParam();
            // la lejania es muy larga (miles de bloques): lo que en el juego es la mitad, aqui es una decima parte
            float fin = Math.max(0.02F, f.getFarFogEndPercent() * k * k * k);
            f.setFarFogEndPercent(fin);
            f.setFarFogStartPercent(Math.min(f.getFarFogStartPercent(), fin * 0.1F));
            f.setFarFogMaxThickness(1.0F);
            f.setFarFogDensity(f.getFarFogDensity() / Math.max(0.3F, k));
        }
    }
}
