package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/**
 * El Segador (parte 13i1): el minijefe de los campos y las aldeas de la Ciudad Portuaria, el cabecilla de los aldeanos enloquecidos
 * (el formulario de los enemigos, respuesta 19: "los minijefes, hazlos tambien con Blender y animaciones perfectas"; cuales y donde,
 * en {@code PLAN.md}). Alto y flaco: un saco de arpillera por cabeza con los ojos que arden por los agujeros y la boca cosida, un
 * sombrero de paja de segador enorme, la coroza (la capa de paja: la mueve el juego con los huesos de la capa), el sayo oscuro, la
 * cuerda con la hoz metida y un munequito de paja que se mece, y la guadana ({@link Armas#GUADANA}). Su cuerpo sale de
 * {@code tools/enemigos/segador.py} (el esqueleto del caballero acorazado: el del soldado con la capa; valen sus reacciones, su
 * muerte en ceniza y los criticos que recibe), sus animaciones de {@code segador_mov.py} (de pie con la guadana derecha y la hoja
 * por encima de la cabeza; anda y corre con ella al hombro; al ver a alguien la levanta por encima de la cabeza y llama a los suyos;
 * la guardia, la guadana alzada delante con la hoja por encima del enemigo) y lo dibuja {@code client/enemigos/DibujoHueco}.
 *
 * <p>Mucha vida (un minijefe), algo de armadura, casi no se le empuja y aguanta algun golpe sin tambalearse; da muchas runas. Su
 * pelea, en la parte 13i2.
 */
public class Segador extends SoldadoHueco {
    /** Lo que se multiplica la velocidad: la ronda (~1,1 bloques por segundo), en guardia (~1,0) y corriendo (~4,6). */
    public static final double ANDAR_K = 0.63, GUARDIA_K = 0.6, CORRER_K = 1.29;
    public static final double VIDA = 150.0;
    public static final int RUNAS_K = 900, RUNAS_K_MAS = 200;
    /** Lo que aguanta de golpes seguidos sin tambalearse. */
    public static final float POSTURA_K = 16F;

    public Segador(EntityType<? extends Segador> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 9.0).add(Attributes.FOLLOW_RANGE, 40.0).add(Attributes.ARMOR, 3.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6);
    }

    @Override
    public String cuerpo() {
        return "segador";
    }

    @Override
    public String textura() {
        return "darkcraft:entity/segador";
    }

    /** No lleva nada aparte de su malla (el saco, el sombrero y la coroza son parte del cuerpo). */
    @Override
    public boolean lleva(String grupo) {
        return false;
    }

    @Override
    public String casco() {
        return "saco";
    }

    /** Sus animaciones son las suyas (con la guadana), sin prefijo. */
    @Override
    public String estilo() {
        return "";
    }

    @Override
    protected double velAndar() {
        return ANDAR_K;
    }

    @Override
    protected double velGuardia() {
        return GUARDIA_K;
    }

    @Override
    protected double velCorrer() {
        return CORRER_K;
    }

    @Override
    protected float posturaFirme() {
        return POSTURA_K;
    }

    @Override
    protected float apartarse() {
        return 0.2F;
    }

    /** Hasta donde ataca (la guadana es larga; sus golpes, en la parte 13i2). */
    @Override
    protected double alcance() {
        return 3.2;
    }

    /** De momento no ataca (su pelea, en la parte 13i2): se acerca y se pone en guardia. */
    @Override
    protected boolean ataca() {
        return false;
    }

    @Override
    protected int elegirVariante() {
        return 0;
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Armas.GUADANA.get()));
        setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
    }

    @Override
    protected int runas() {
        return RUNAS_K + random.nextInt(RUNAS_K_MAS + 1);
    }

    /** Los pasos: el del suelo, flojo, y la coroza de paja que cruje. */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.15F, s.getPitch());
        playSound(Enemigos.PAJA.get(), 0.4F, 0.9F + random.nextFloat() * 0.2F);
    }
}
