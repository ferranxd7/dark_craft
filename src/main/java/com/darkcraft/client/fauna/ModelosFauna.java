package com.darkcraft.client.fauna;

import com.darkcraft.fauna.Aguila;
import com.darkcraft.fauna.Ave;
import com.darkcraft.fauna.Gaviota;
import com.darkcraft.fauna.Jabali;
import net.minecraft.client.model.geom.ModelPart;

/**
 * Los modelos de los animales de la parte 11h con lo que anima cada uno (las animaciones de Blender, mezcladas segun lo que hace
 * el animal: {@link Ave#pesos} y {@link Jabali#pesos}, que pone el propio animal cada tick en el cliente).
 */
public final class ModelosFauna {
    private ModelosFauna() {}

    /** La gaviota: vuelo, planeo, posada o flotando, andando; el graznido y el picoteo, sueltos. */
    public static final class ModeloGaviota extends ModeloAnimal<Gaviota> {
        public ModeloGaviota(ModelPart raiz) {
            super(raiz, DatosAnimal.de("gaviota"));
        }

        @Override
        public void setupAnim(Gaviota g, float paso, float cuantoPaso, float edad, float giroCabeza, float inclinacion) {
            reposo();
            float t = (edad + g.fase) / 20F;
            float[] p = g.pesos;
            aplicar("vuelo", t, p[0]);
            aplicar("planeo", t, p[1]);
            aplicar("posado", t, p[2]);
            aplicar("andar", paso * 0.28F, p[3]);
            mirar("cabeza", giroCabeza, inclinacion, (p[2] + p[3]) * 0.8F);
            unaVez("graznido", edad, g.inicioGrito);
            unaVez("picoteo", edad, g.inicioOtro);
        }
    }

    /** El aguila: vuelo, planeo, picado, posada; el grito y las garras, sueltos. */
    public static final class ModeloAguila extends ModeloAnimal<Aguila> {
        public ModeloAguila(ModelPart raiz) {
            super(raiz, DatosAnimal.de("aguila"));
        }

        @Override
        public void setupAnim(Aguila a, float paso, float cuantoPaso, float edad, float giroCabeza, float inclinacion) {
            reposo();
            float t = (edad + a.fase) / 20F;
            float[] p = a.pesos;
            aplicar("vuelo", t, p[0]);
            aplicar("planeo", t, p[1]);
            aplicar("posado", t, p[2] + p[3]);
            aplicar("picado", t, p[4]);
            mirar("cabeza", giroCabeza, inclinacion, (p[2] + p[3]) * 0.8F);
            unaVez("grito", edad, a.inicioGrito);
            unaVez("garras", edad, a.inicioOtro);
        }
    }

    /** El jabali: quieto olfateando, al paso, a la carrera, hozando; la embestida, suelta. Los colmillos, segun el tipo. */
    public static final class ModeloJabali extends ModeloAnimal<Jabali> {
        private final ModelPart colmilloIzq, colmilloDer;

        public ModeloJabali(ModelPart raiz) {
            super(raiz, DatosAnimal.de("jabali"));
            colmilloIzq = parte("colmillo_izq");
            colmilloDer = parte("colmillo_der");
        }

        @Override
        public void setupAnim(Jabali j, float paso, float cuantoPaso, float edad, float giroCabeza, float inclinacion) {
            reposo();
            float t = (edad + j.fase) / 20F;
            float[] p = j.pesos;
            aplicar("olfatear", t, p[0]);
            // al paso, una vuelta cada 8 de lo andado (unos 2 bloques); a la carrera, cada 10,7 (unos 3 bloques al galope)
            aplicar("andar", paso / 8F * largo("andar"), p[1]);
            aplicar("correr", paso / 10.7F * largo("correr"), p[2]);
            aplicar("hozar", t, p[3]);
            mirar("cabeza", giroCabeza, inclinacion, (p[0] + p[1]) * 0.6F);
            unaVez("embestida", edad, j.inicioEmbestida);
            boolean c = j.colmillos();
            float s = j.esViejo() ? 1.45F : 1F;
            for (ModelPart m : new ModelPart[]{colmilloIzq, colmilloDer}) {
                if (m == null) continue;
                m.visible = c;
                m.xScale = m.yScale = m.zScale = s;
            }
        }
    }
}
