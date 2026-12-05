package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/**
 * El caballero gigante (parte 13h1; el formulario de los enemigos de la Ciudad Portuaria: "enemigos grandes: un caballero
 * gigante"): uno de los centinelas del castillo, el doble de alto que un hombre (casi cuatro bloques), que se ha quedado hueco como
 * los demas y sigue de guardia con su alabarda. Su cuerpo es el del caballero acorazado al doble (el mismo esqueleto: valen sus
 * herramientas y lo que le pasa), con el hierro ennegrecido, el gran yelmo con su corona de puntas y la capa roja
 * ({@code tools/enemigos/gigante.py}); sus animaciones, de {@code gigante_mov.py} (de centinela con la alabarda de pie, la ronda a
 * pasos largos y lentos, correr con ella cruzada, la alerta con el pisoton y la guardia; las reacciones a dos manos del caballero
 * y su muerte, mas despacio). Lo dibuja {@code client/enemigos/DibujoHueco} como a los demas; sus pasos hacen temblar el suelo
 * (y la camara de quien esta cerca) y levantan polvo ({@code client/enemigos/PasosGigante}): los pone el cliente cuando su
 * animacion pisa, asi van con los pies.
 *
 * <p>Mucha vida y armadura, no se le empuja, aguanta muchos golpes seguidos sin tambalearse (su postura), no recibe golpes
 * criticos (es demasiado grande para los del caballero) y da muchas runas. De momento no ataca: se acerca en guardia (su pelea,
 * en la parte 13h2).
 */
public class CaballeroGigante extends SoldadoHueco {
    /**
     * Lo que se multiplica la velocidad: la ronda (~1,6 bloques por segundo), en guardia (~1,2) y corriendo (~4,6). (Los seres del
     * juego van a unos 44 v² bloques por segundo, con v la velocidad de su atributo por esto.)
     */
    public static final double ANDAR_K = 0.763, GUARDIA_K = 0.66, CORRER_K = 1.293;
    /** La vida y las runas. */
    public static final double VIDA = 220.0;
    public static final int RUNAS_K = 620, RUNAS_K_MAS = 160;
    /** Su postura: lo que aguanta de golpes seguidos sin tambalearse; en lo fuerte de sus golpes, tantas veces mas. */
    public static final float POSTURA_K = 34F, POSTURA_HIPER = 2.0F;
    /** Lo que tarda en caer (ticks; su animacion de muerte va mas despacio que la del soldado). */
    public static final int CAE_GIGANTE = 48;
    /** Lo alto de sus ojos (bloques; detras de la vista del yelmo). */
    public static final float OJOS = 3.6F;

    public CaballeroGigante(EntityType<? extends CaballeroGigante> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 14.0).add(Attributes.FOLLOW_RANGE, 40.0).add(Attributes.ARMOR, 14.0)
                .add(Attributes.ARMOR_TOUGHNESS, 6.0).add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    public String cuerpo() {
        return "caballero_gigante";
    }

    @Override
    public String textura() {
        return "darkcraft:entity/caballero_gigante";
    }

    /** Lo que lleva de su malla: el gran yelmo con la corona y la capa, siempre. */
    @Override
    public boolean lleva(String grupo) {
        return "yelmo_gigante".equals(grupo) || "capa".equals(grupo);
    }

    @Override
    public String casco() {
        return "yelmo_gigante";
    }

    @Override
    public String estilo() {
        return "dos_";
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
    protected float posturaHiper() {
        return POSTURA_K * POSTURA_HIPER;
    }

    /** De momento no ataca (parte 13h1: se acerca en guardia; su pelea, en la 13h2). */
    @Override
    protected boolean ataca() {
        return false;
    }

    /** Nunca se aparta. */
    @Override
    protected float apartarse() {
        return 0F;
    }

    /** Hasta donde llega con la alabarda en guardia (de centro a centro): se queda alli. */
    @Override
    protected double alcance() {
        return 3.6;
    }

    @Override
    protected double distanciaCorrer() {
        return 10.0;
    }

    /** Demasiado grande para los golpes criticos del caballero (sus animaciones van por parejas a la misma escala). */
    @Override
    public boolean criticable() {
        return false;
    }

    @Override
    protected int elegirVariante() {
        return 0;
    }

    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Armas.ALABARDA.get()));
        setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
    }

    @Override
    protected int runas() {
        return RUNAS_K + random.nextInt(RUNAS_K_MAS + 1);
    }

    @Override
    public int caeTicks() {
        return CAE_GIGANTE;
    }

    @Override
    protected float getStandingEyeHeight(Pose pose, EntityDimensions d) {
        return OJOS;
    }

    /** (la alabarda, de pie, sale por encima; tendido en el suelo, el cuerpo va mucho mas alla de su caja) */
    @Override
    public AABB getBoundingBoxForCulling() {
        return getBoundingBox().inflate(deathTime > 0 ? 4.4 : 2.6, deathTime > 0 ? 0.4 : 1.4, deathTime > 0 ? 4.4 : 2.6);
    }

    /** Los pasos los pone el cliente cuando pisa su animacion (con el temblor y el polvo: {@code client/enemigos/PasosGigante}). */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
    }
}
