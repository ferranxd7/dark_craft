package com.darkcraft.client.combate;

import com.darkcraft.bloques.Fuegos;
import com.darkcraft.combate.Armas;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector4f;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * El fuego de la antorcha de brea en la mano (parte 13d1: la de los aldeanos enloquecidos, y la del jugador si la coge): la llama
 * del modelo se mueve sola (su textura animada, a plena luz) y de la punta de la llama salen chispas que suben, algo de humo y, de
 * vez en cuando, el chisporroteo (las llamas de las particulas de los fuegos, no: son grandes para una antorcha y en la build 187
 * parecian bolas de fuego delante de la cara). Lo llaman los que dibujan los cuerpos con lo que llevan en la
 * mano ({@code DibujoHueco}, {@code DibujoCuerpo}) con el agarre y el giro de la mano: el sitio en el mundo sale de las cuentas (no
 * de la matriz con la que se dibuja: la de la sombra de los shaders es otra), una vez por tick aunque se dibuje dos veces.
 */
public final class FuegoAntorcha {
    private FuegoAntorcha() {}

    /** Donde va la punta de la llama: pixeles desde el agarre a lo largo de la antorcha (el modelo: la cabeza de 14,6 a 19,1 desde el
     * puno en 8 y la llama hasta 25,9). */
    public static final float LLAMA = 14.5F;
    private static final Map<Entity, Integer> ULTIMO = new WeakHashMap<>();
    /** Para la prueba: las veces que ha salido fuego. */
    public static int veces;

    public static boolean es(ItemStack s) {
        return !s.isEmpty() && s.is(Armas.ANTORCHA.get());
    }

    /**
     * El fuego de una antorcha en la mano de {@code e}: el agarre {@code ag} y el giro de la mano {@code giro} en los ejes de su
     * cuerpo (pixeles), con el cuerpo girado {@code yaw} y a la escala {@code escala}.
     */
    public static void avivar(Entity e, float pt, float yaw, float escala, Vector4f ag, Quaternionf giro) {
        Minecraft mc = Minecraft.getInstance();
        if (e.level() == null || mc.isPaused()) return;
        Integer u = ULTIMO.get(e);
        if (u != null && u == e.tickCount) return;
        ULTIMO.put(e, e.tickCount);
        Vector3f p = giro.transform(new Vector3f(0F, 0F, LLAMA)).add(ag.x, ag.y, ag.z).mul(escala);
        new Quaternionf().rotationY((float) Math.toRadians(-yaw)).transform(p);
        double x = Mth.lerp(pt, e.xo, e.getX()) + p.x, y = Mth.lerp(pt, e.yo, e.getY()) + p.y, z = Mth.lerp(pt, e.zo, e.getZ()) + p.z;
        var nivel = e.level();
        var r = nivel.getRandom();
        if (r.nextInt(3) == 0)
            nivel.addParticle(Fuegos.chispa("natural"), x + (r.nextDouble() - 0.5) * 0.12, y + r.nextDouble() * 0.1,
                    z + (r.nextDouble() - 0.5) * 0.12, (r.nextDouble() - 0.5) * 0.03, 0.05 + r.nextDouble() * 0.06,
                    (r.nextDouble() - 0.5) * 0.03);
        if (r.nextInt(6) == 0)
            nivel.addParticle(Fuegos.HUMO.get(), x + (r.nextDouble() - 0.5) * 0.08, y + 0.15 + r.nextDouble() * 0.1,
                    z + (r.nextDouble() - 0.5) * 0.08, 0.0, 0.025 + r.nextDouble() * 0.015, 0.0);
        if (r.nextInt(90) == 0)
            nivel.playLocalSound(x, y, z, net.minecraft.sounds.SoundEvents.FIRE_AMBIENT, net.minecraft.sounds.SoundSource.HOSTILE,
                    0.3F + r.nextFloat() * 0.15F, 0.9F + r.nextFloat() * 0.25F, false);
        veces++;
    }
}
