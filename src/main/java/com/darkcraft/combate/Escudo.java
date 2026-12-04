package com.darkcraft.combate;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;

/**
 * Un escudo de Dark Craft (parte 13a5c; el formulario de los enemigos: "escudos", "bloquear y parar"): en la mano izquierda, con
 * un arma de una mano en la derecha. El boton derecho es la guardia con el escudo ({@link Arma#use} lo deja pasar a la otra mano):
 * para lo que le llega de delante ({@link #guardia}: todo con el escudo de caballero) a costa de aguante ({@link #estabilidad}) y,
 * al principio, lo desvia ({@link Defensa}). Se dibuja en el antebrazo ({@code client/cuerpo/DibujoCuerpo}) y lo lleva con las
 * animaciones {@code escudo_*} ({@code tools/combate/escudo.py}).
 */
public class Escudo extends Item {
    /** Lo que para del dano (0 a 1) y la estabilidad (0 a 1: lo que ahorra de aguante al parar un golpe). */
    public final float guardia, estabilidad;

    public Escudo(float guardia, float estabilidad, Properties p) {
        super(p);
        this.guardia = guardia;
        this.estabilidad = estabilidad;
    }

    @Override
    public UseAnim getUseAnimation(ItemStack cosa) {
        return UseAnim.NONE;
    }

    @Override
    public int getUseDuration(ItemStack cosa) {
        return 72000;
    }

    /** En guardia con el escudo (en la mano izquierda; si no esta golpeando, rodando o tambaleandose). */
    @Override
    public InteractionResultHolder<ItemStack> use(Level nivel, Player jugador, InteractionHand mano) {
        ItemStack cosa = jugador.getItemInHand(mano);
        if (mano != InteractionHand.OFF_HAND || Combate.quieto(jugador)) return InteractionResultHolder.fail(cosa);
        Combate.Estado e = Combate.de(jugador);
        double ahora = nivel.getGameTime();
        e.puedeParar = ahora - e.ultimaGuardia >= Defensa.ENTRE_GUARDIAS;
        e.guardiaDesde = ahora;
        e.ultimaGuardia = ahora;
        jugador.startUsingItem(mano);
        return InteractionResultHolder.consume(cosa);
    }

    /** El escudo de la mano izquierda (null: ninguno; tampoco con un arma a dos manos en la derecha). */
    public static Escudo de(Player p) {
        if (p.getMainHandItem().getItem() instanceof Arma a && a.dosManos) return null;
        return p.getOffhandItem().getItem() instanceof Escudo e ? e : null;
    }
}
