package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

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
 * criticos (es demasiado grande para los del caballero) y da muchas runas.
 *
 * <p>Su pelea (parte 13h2; las animaciones, de {@code tools/enemigos/gigante_pelea.py}), lentisima de preparar y con todo el peso
 * del cuerpo: el barrido de lado a lado a la altura del pecho (a veces seguido del reves), el golpe de arriba abajo que clava la
 * alabarda en el suelo (el hueco para castigarle), la estocada desde lejos con un paso larguisimo y, si se le mete debajo, el
 * pisoton (la onda alrededor del pie: se esquiva saltando o rodando). Se vuelve despacio (rodearle sirve) y espera entre un
 * ataque y otro.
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
    /** El dano de cada golpe (antes de la dificultad). */
    public static final float BARRIDO = 12F, REVES_G = 10F, GOLPE = 17F, ESTOCADA_G = 13F, PISOTON = 9F;
    /** Hasta donde ataca (de centro a centro: el barrido llega a 4,0 y el golpe de arriba abajo a 5,1; `gigante_pelea --alcance`). */
    public static final double ALCANCE = 3.8;
    /** Mas cerca, a veces el pisoton (bloques). */
    public static final double PISOTON_HASTA = 2.6;
    /** Desde lejos: el golpe de arriba abajo (de 3,8 a 4,6) y la estocada (de 4,2 a 6,2; llega a 6,6). */
    public static final double GOLPE_HASTA = 4.6, ESTOCADA_DESDE = 4.2, ESTOCADA_HASTA = 6.2;
    /** La onda del pisoton: lo que se ensancha la caja de quien lo recibe de lado (y lo poco de alto: saltando se esquiva). */
    public static final double ONDA = 2.3, ONDA_ALTO = 0.35;

    /** La tirada de los golpes desde lejos (una cada 1,5 s). */
    private long tiradaEn;
    private float tirada = 1F;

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

    /** Nunca se aparta. */
    @Override
    protected float apartarse() {
        return 0F;
    }

    /** Hasta donde ataca con la alabarda (de centro a centro). */
    @Override
    protected double alcance() {
        return ALCANCE;
    }

    /**
     * A tiro: muy cerca, a menudo el pisoton; si no, el barrido (a veces seguido del reves), el golpe de arriba abajo o, algo
     * lejos, la estocada.
     */
    @Override
    protected void atacar(LivingEntity obj, double d) {
        float r = random.nextFloat(), s = random.nextFloat();
        if (d < PISOTON_HASTA && r < 0.6F) {
            golpear("pisoton", null, obj);
            return;
        }
        if (r < 0.45F || d < PISOTON_HASTA) golpear("barrido", s < 0.5F ? "reves" : null, obj);
        else if (r < 0.8F || d <= 3.0) golpear("golpe", null, obj);
        else golpear("estocada", null, obj);
    }

    /** Desde algo lejos (una tirada cada 1,5 s): el golpe de arriba abajo o la estocada con el paso larguisimo. */
    @Override
    protected String deLejos(double d) {
        long ahora = level().getGameTime();
        if (ahora >= tiradaEn) {
            tiradaEn = ahora + 30;
            tirada = random.nextFloat();
        }
        if (d <= GOLPE_HASTA && tirada < 0.2F) return "golpe";
        return d >= ESTOCADA_DESDE && d <= ESTOCADA_HASTA && tirada < 0.35F ? "estocada" : null;
    }

    @Override
    protected float danoDe(String a) {
        return switch (a) {
            case "reves" -> REVES_G;
            case "golpe" -> GOLPE;
            case "estocada" -> ESTOCADA_G;
            case "pisoton" -> PISOTON;
            default -> BARRIDO;
        };
    }

    /** Todo lo suyo aparta: el barrido y la onda del pisoton, mucho. */
    @Override
    protected double empujon(String a) {
        return switch (a) {
            case "barrido" -> 1.0;
            case "reves" -> 0.8;
            case "golpe" -> 0.6;
            case "estocada" -> 0.5;
            case "pisoton" -> 1.2;
            default -> 0.0;
        };
    }

    /** Lo que golpea: la alabarda; en el pisoton, la planta del pie izquierdo (la onda sale de ahi). */
    @Override
    protected Vec3[] golpea(String a, Animaciones.Clip c, float t) {
        if ("pisoton".equals(a)) return HojaHueco.pie(this, c, t, accionYaw(), "i");
        return super.golpea(a, c, t);
    }

    /** La alabarda es grande (y la onda del pisoton, mas: ver {@link #cajaGolpe}). */
    @Override
    protected double grosor(String a) {
        return "pisoton".equals(a) ? ONDA : 0.3;
    }

    /** La onda del pisoton: mucho de lado y poco de alto (saltando se esquiva). */
    @Override
    protected AABB cajaGolpe(LivingEntity s, String a) {
        if ("pisoton".equals(a)) return s.getBoundingBox().inflate(ONDA, ONDA_ALTO, ONDA);
        return super.cajaGolpe(s, a);
    }

    /** El pisoton no hace sangrar (es la onda). */
    @Override
    protected boolean sangra(String a) {
        return !"pisoton".equals(a);
    }

    /** El silbido grave de la alabarda (el pisoton lo pone el cliente con su animacion: {@code PasosGigante}). */
    @Override
    protected SoundEvent sonidoDe(String a) {
        return "pisoton".equals(a) ? null : Armas.TAJO_FUERTE.get();
    }

    @Override
    protected float tonoGolpe() {
        return 0.7F;
    }

    /** Espera entre un ataque y otro (es lento: el hueco para atacarle). */
    @Override
    protected int esperaTras() {
        return 30 + random.nextInt(36);
    }

    /** Se vuelve despacio: rodearle sirve. */
    @Override
    protected float giroPelea() {
        return 6F;
    }

    @Override
    protected float giroPreparando() {
        return 4F;
    }

    @Override
    protected float giroEntreGolpes() {
        return 3F;
    }

    /** Su arma llega lejos (la estocada, a mas de 6): a quien mira para darle. */
    @Override
    protected double lejosBarrido() {
        return 7.0;
    }

    /** Es ancho: deja de echarse adelante antes de pisar a su enemigo. */
    @Override
    protected double topa() {
        return 1.8;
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
