package com.darkcraft.client.fauna;

import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

import java.util.HashMap;
import java.util.Map;

/**
 * El modelo de un animal hecho en Blender (parte 11h): las piezas de {@link DatosAnimal} y sus animaciones, que se suman a la
 * pose de reposo con un peso (asi se mezclan: de volar a planear, de andar a correr...). Cada tick de la animacion es un valor;
 * entre uno y otro, la recta. Las que se repiten dan la vuelta; las sueltas se quedan en el ultimo.
 */
public abstract class ModeloAnimal<T extends Entity> extends HierarchicalModel<T> {
    private final ModelPart raiz;
    protected final DatosAnimal datos;
    private final Map<String, ModelPart> partes = new HashMap<>();
    private final Map<String, Pista[]> pistas = new HashMap<>();

    /** Una animacion ya unida a sus piezas: para cada pieza, sus giros, posiciones y escalas. */
    private record Pista(ModelPart parte, float[] giros, float[] posiciones, float[] escalas) {}

    protected ModeloAnimal(ModelPart raiz, DatosAnimal datos) {
        this.raiz = raiz;
        this.datos = datos;
        // las piezas por su nombre (bajando por los padres desde la raiz)
        Map<String, ModelPart> porNombre = new HashMap<>();
        for (DatosAnimal.Hueso h : datos.huesos) {
            ModelPart padre = h.padre() == null ? raiz : porNombre.get(h.padre());
            porNombre.put(h.nombre(), padre.getChild(h.nombre()));
        }
        partes.putAll(porNombre);
        for (Map.Entry<String, DatosAnimal.Anim> e : datos.anims.entrySet()) {
            DatosAnimal.Anim a = e.getValue();
            java.util.Set<String> nombres = new java.util.HashSet<>(a.giros().keySet());
            nombres.addAll(a.posiciones().keySet());
            nombres.addAll(a.escalas().keySet());
            Pista[] ps = nombres.stream().filter(partes::containsKey)
                    .map(n -> new Pista(partes.get(n), a.giros().get(n), a.posiciones().get(n), a.escalas().get(n)))
                    .toArray(Pista[]::new);
            pistas.put(e.getKey(), ps);
        }
    }

    @Override
    public ModelPart root() {
        return raiz;
    }

    public ModelPart parte(String n) {
        return partes.get(n);
    }

    public float largo(String anim) {
        DatosAnimal.Anim a = datos.anims.get(anim);
        return a == null ? 0 : a.largo();
    }

    /** Vuelve a la pose de reposo (antes de sumar las animaciones). */
    protected void reposo() {
        root().getAllParts().forEach(ModelPart::resetPose);
    }

    /** Suma la animacion en el segundo t con el peso dado. */
    protected void aplicar(String anim, float t, float peso) {
        if (peso < 0.002F) return;
        DatosAnimal.Anim a = datos.anims.get(anim);
        Pista[] ps = pistas.get(anim);
        if (a == null || ps == null) return;
        int n = a.fotogramas();
        float f = t * 20F;
        if (a.bucle()) {
            f %= n;
            if (f < 0) f += n;
        } else f = Mth.clamp(f, 0, n);
        int i0 = Math.min((int) f, n), i1 = Math.min(i0 + 1, n);
        float u = f - i0;
        for (Pista p : ps) {
            if (p.giros() != null) {
                float[] g = p.giros();
                int k0 = Math.min(i0, g.length / 3 - 1) * 3, k1 = Math.min(i1, g.length / 3 - 1) * 3;
                p.parte().xRot += Mth.lerp(u, g[k0], g[k1]) * Mth.DEG_TO_RAD * peso;
                p.parte().yRot += Mth.lerp(u, g[k0 + 1], g[k1 + 1]) * Mth.DEG_TO_RAD * peso;
                p.parte().zRot += Mth.lerp(u, g[k0 + 2], g[k1 + 2]) * Mth.DEG_TO_RAD * peso;
            }
            if (p.posiciones() != null) {
                float[] q = p.posiciones();
                int k0 = Math.min(i0, q.length / 3 - 1) * 3, k1 = Math.min(i1, q.length / 3 - 1) * 3;
                p.parte().x += Mth.lerp(u, q[k0], q[k1]) * peso;
                p.parte().y += Mth.lerp(u, q[k0 + 1], q[k1 + 1]) * peso;
                p.parte().z += Mth.lerp(u, q[k0 + 2], q[k1 + 2]) * peso;
            }
            if (p.escalas() != null) {
                // la escala se suma como lo que se aparta de 1 (asi se mezcla con las demas)
                float[] q = p.escalas();
                int k0 = Math.min(i0, q.length / 3 - 1) * 3, k1 = Math.min(i1, q.length / 3 - 1) * 3;
                p.parte().xScale += (Mth.lerp(u, q[k0], q[k1]) - 1) * peso;
                p.parte().yScale += (Mth.lerp(u, q[k0 + 1], q[k1 + 1]) - 1) * peso;
                p.parte().zScale += (Mth.lerp(u, q[k0 + 2], q[k1 + 2]) - 1) * peso;
            }
        }
    }

    /** Una animacion suelta que empezo en el tick {@code inicio}: se suma mientras dura. */
    protected void unaVez(String anim, float edad, int inicio) {
        float t = (edad - inicio) / 20F;
        if (t >= 0 && t <= largo(anim)) aplicar(anim, t, 1F);
    }

    /** La cabeza que mira (a quien tenga delante), con un peso. */
    protected void mirar(String cabeza, float giroCabeza, float inclinacion, float peso) {
        ModelPart c = partes.get(cabeza);
        if (c == null || peso < 0.01F) return;
        c.yRot += Mth.clamp(giroCabeza, -70F, 70F) * Mth.DEG_TO_RAD * peso;
        c.xRot += Mth.clamp(inclinacion, -40F, 40F) * Mth.DEG_TO_RAD * peso;
    }
}
