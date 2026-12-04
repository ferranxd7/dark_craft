package com.darkcraft.combate;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.core.BlockPos;

/**
 * Un arma de Dark Craft (parte 13a3; el formulario de los enemigos: "un gran inventario de armas", "muy muy realistas", hechas en
 * Blender: {@code tools/combate/armas3d.py}). No hace lo del juego (ni pica bloques): los golpes los lleva el combate de Dark
 * Craft ({@link Combate}): su tipo dice sus animaciones (las de {@code tools/combate/espada.py} para la espada) y sus numeros, el
 * dano y la hoja (de donde a donde corta, en pixeles desde el agarre a lo largo de la hoja). Usarla (el boton derecho, dejandolo
 * pulsado) es ponerse en guardia (parte 13a4, {@link Defensa}): para lo que le llega de delante ({@link #guardia}: lo que quita
 * del dano) a costa de aguante ({@link #estabilidad}: cuanto menos, mas cuesta) y, al principio, lo desvia.
 */
public class Arma extends Item {
    /** El tipo: el prefijo de sus animaciones ("espada": espada_ligero_1...). */
    public final String tipo;
    /** El dano de un golpe ligero (el fuerte, por {@link Combate#FUERTE}; cargado, por {@link Combate#CARGADO}). */
    public final float dano;
    /** La hoja: desde donde corta y hasta donde (pixeles del modelo desde el agarre, a lo largo de la hoja). */
    public final float hojaDesde, hojaHasta;
    /** En guardia: lo que para del dano (0 a 1) y la estabilidad (0 a 1: lo que ahorra de aguante al parar un golpe). */
    public final float guardia, estabilidad;
    /**
     * Su efecto (parte 13a5: {@link Estados}; null, ninguno) y cuanto: lo que acumula en cada golpe (los que se acumulan) o la
     * fraccion del dano que da de mas (los que no).
     */
    public Estados.Efecto efecto;
    public float acumula;
    /**
     * A dos manos (parte 13a5b: el mandoble y la lanza; sus animaciones llevan las dos manos en el arma y lo de la otra mano no se
     * ve) y lo que pesa: lo que cuestan de aguante sus golpes, por {@link Combate#coste(net.minecraft.world.entity.player.Player,
     * String)}.
     */
    public boolean dosManos;
    public float peso = 1F;
    /** Lo que multiplica su dano un golpe critico (parte 13b3; {@link Critico}: los dos golpes juntos). */
    public float critico = 4F;

    public Arma(String tipo, float dano, float hojaDesde, float hojaHasta, float guardia, float estabilidad, Properties p) {
        super(p);
        this.tipo = tipo;
        this.dano = dano;
        this.hojaDesde = hojaDesde;
        this.hojaHasta = hojaHasta;
        this.guardia = guardia;
        this.estabilidad = estabilidad;
    }

    /** A dos manos, con lo que pesa (al registrarla). */
    public Arma aDosManos(float peso) {
        this.dosManos = true;
        this.peso = peso;
        return this;
    }

    /** Lo que pesa (lo que cuestan de aguante sus golpes; al registrarla). */
    public Arma pesa(float peso) {
        this.peso = peso;
        return this;
    }

    /** Lo que multiplica su dano un critico (al registrarla). */
    public Arma critico(float veces) {
        this.critico = veces;
        return this;
    }

    /** Con un efecto (al registrarla). */
    public Arma con(Estados.Efecto efecto, float acumula) {
        this.efecto = efecto;
        this.acumula = acumula;
        return this;
    }

    @Override
    public boolean canAttackBlock(BlockState estado, Level nivel, BlockPos sitio, Player jugador) {
        return false;
    }

    @Override
    public UseAnim getUseAnimation(ItemStack cosa) {
        return UseAnim.NONE;
    }

    @Override
    public int getUseDuration(ItemStack cosa) {
        return 72000;
    }

    /** En guardia (si no esta golpeando, rodando o tambaleandose). */
    @Override
    public InteractionResultHolder<ItemStack> use(Level nivel, Player jugador, InteractionHand mano) {
        ItemStack cosa = jugador.getItemInHand(mano);
        // (con un escudo en la otra mano, la guardia es la del escudo: el juego prueba despues con la otra mano)
        if (mano == InteractionHand.MAIN_HAND && Escudo.de(jugador) != null) return InteractionResultHolder.pass(cosa);
        if (mano != InteractionHand.MAIN_HAND || Combate.quieto(jugador)) return InteractionResultHolder.fail(cosa);
        Combate.Estado e = Combate.de(jugador);
        double ahora = nivel.getGameTime();
        e.puedeParar = ahora - e.ultimaGuardia >= Defensa.ENTRE_GUARDIAS;
        e.guardiaDesde = ahora;
        e.ultimaGuardia = ahora;
        jugador.startUsingItem(mano);
        return InteractionResultHolder.consume(cosa);
    }

    /** Si el jugador esta en guardia con un arma o un escudo de Dark Craft. */
    public static boolean enGuardia(Player p) {
        return p.isUsingItem() && (p.getUseItem().getItem() instanceof Arma || p.getUseItem().getItem() instanceof Escudo);
    }

    /** El arma en la mano principal (null: ninguna). */
    public static Arma de(Player p) {
        return p.getMainHandItem().getItem() instanceof Arma a ? a : null;
    }
}
