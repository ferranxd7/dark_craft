package com.darkcraft.enemigos;

import com.darkcraft.combate.Arma;
import com.darkcraft.combate.Armas;
import com.darkcraft.combate.Combate;
import com.darkcraft.combate.Efectos;
import com.darkcraft.combate.Particulas;
import com.darkcraft.combate.Postura;
import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.runas.Runas;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

/**
 * El soldado hueco (partes 13b1 y 13b2; el formulario de los enemigos de la Ciudad Portuaria: "soldados huecos del castillo",
 * hechos en Blender con proporciones de verdad, ojos que brillan, capas y ropa que se mueven y que al morir "caen y se deshacen
 * en ceniza"; "mucho" de listos: "rodean, esquivan, bloquean, se cubren y cambian de ataque"; "que avisen a los de cerca"; los de
 * escudo bloquean y se les rompe la guardia; el tambaleo, de los dos lados): un soldado del castillo que se ha quedado hueco y
 * sigue de guardia. Su cuerpo, su armadura y sus animaciones salen de {@code tools/enemigos/hueco.py}, {@code hueco_mov.py} y
 * {@code hueco_pelea.py}; lo dibuja {@code client/enemigos/DibujoHueco}.
 *
 * <p>Lleva una de cuatro cosas ({@link #variante}): la espada larga y el escudo con el capacete, la lanza y el escudo con el
 * yelmo de nasal, el hacha (sin escudo) con el capacete o la maza y el escudo con el yelmo de nasal. Hace la ronda despacio
 * alrededor de donde aparecio; al ver a alguien da un respingo ("alerta"), avisa a los de cerca y va a por el ({@link Pelear}):
 * corre si esta lejos, se acerca en guardia, le rodea (a veces cubierto con el escudo) y le ataca cuando le tiene a tiro (el tajo
 * y el reves, la estocada, el golpe de escudo; se ven venir), se cubre con el escudo o se aparta cuando le atacan. Lo que hace de
 * una vez (los golpes y lo que le pasa) es una {@link #accion} que va al cliente (la animacion) y, en el servidor, le mueve
 * (`avance`) y barre lo que toca su arma (`corta`: {@link HojaHueco}). Cubierto con el escudo para lo de delante a costa de su
 * aguante; sin aguante, la guardia se rompe (abierto: el critico de la parte 13b3). Un golpe le tambalea, salvo en lo fuerte de
 * su ataque (su postura). Si le desvian el golpe, se queda abierto. Al morir cae de rodillas, se derrumba de cara al suelo y se
 * deshace en ceniza.
 */
public class SoldadoHueco extends Monster implements com.darkcraft.combate.Criticable {
    public static final int ESPADA = 0, LANZA = 1, HACHA = 2, MAZA = 3;
    public static final int CALMA = 0, ALERTA = 1;
    /** Lo que dura caer (la animacion "muerte") y lo que tarda en deshacerse en ceniza (ticks). */
    public static final int CAE = 34, CENIZA = 42, MUERTE = CAE + CENIZA;
    /** Lo que se multiplica la velocidad: la ronda (~0,85 bloques por segundo), en guardia (~1,1) y corriendo (~4,2). */
    public static final double ANDAR = 0.56, GUARDIA = 0.65, CORRER = 1.25;
    /** Lo que ve (para ponerse alerta), lo que avisa a los de cerca y lo lejos que se le escapa. */
    public static final double VE = 14.0, AVISA = 16.0, ESCAPA = 28.0;
    /** El dano de cada golpe (con la espada; con lo demas, por {@link #fuerza}). */
    public static final float TAJO = 5F, REVES = 4.5F, ESTOCADA = 6F, ESCUDO = 2F;
    /** El aguante del escudo y su postura (lo que aguanta de golpes mientras ataca sin tambalearse). */
    public static final float AGUANTE_ESCUDO = 70F, POSTURA = 14F;
    /** Las runas que da al morir (de mas a mas y el de la lanza o el hacha algo mas) y lo que suelta (su arma, su escudo). */
    public static final int RUNAS = 36, RUNAS_MAS = 16;
    public static final float SUELTA_ARMA = 0.08F, SUELTA_ESCUDO = 0.06F;
    /** El dano de los golpes de los enemigos (su mensaje de muerte: "cayo ante..."). */
    public static final ResourceKey<DamageType> GOLPE = ResourceKey.create(Registries.DAMAGE_TYPE,
            new ResourceLocation("darkcraft", "golpe_enemigo"));
    /** Para la prueba: que suelte siempre su arma y su escudo. */
    public static boolean sueltaSiempre;

    private static final EntityDataAccessor<Byte> VARIANTE = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> ESTADO = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<String> ACCION = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> ACCION_T = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> ACCION_YAW = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> CUBIERTO = SynchedEntityData.defineId(SoldadoHueco.class, EntityDataSerializers.BOOLEAN);

    /** Donde aparecio (la ronda va por alli). */
    private BlockPos hogar;
    /** Para las animaciones (en el cliente): un desfase propio, asi no respiran todos a la vez. */
    public final float desfase;

    // (en el servidor) lo de la pelea
    private final Set<Integer> golpeados = new HashSet<>();
    private float barridoHasta;
    /** El tramo de `corta` que se esta barriendo (los golpes de varios: el frenesi de los aldeanos, parte 13d2). */
    private int ventana = -1;
    private String siguiente;
    private float aguanteEscudo = AGUANTE_ESCUDO, postura;
    private long aguanteDesde, posturaDesde;
    private boolean aturdidoAntes;
    /** De que murio (lo que suelta, al deshacerse en ceniza). */
    private DamageSource muerte;
    /** Avisado por otro: a por quien y desde cuando (ticks). */
    private LivingEntity avisadoPor;
    private long avisoEn;

    /** Para la prueba: golpes dados (y a quien), parados con el escudo, guardias rotas, desviados, tambaleos y avisos. */
    public static int golpesDados, parados, rotas, desviados, tambaleos, avisos, ataques;
    /** (para la prueba) los ticks en que algun arma ha ido arrastrando por el suelo con sus chispas (parte 13f2a). */
    public static int arrastres;
    public static String ultimoGolpe = "-";

    public SoldadoHueco(EntityType<? extends SoldadoHueco> t, Level l) {
        super(t, l);
        desfase = random.nextFloat() * 60F;
        setMaxUpStep(1.0F);
        xpReward = 0;
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 26.0).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 6.0).add(Attributes.FOLLOW_RANGE, 32.0).add(Attributes.ARMOR, 2.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.25);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(VARIANTE, (byte) ESPADA);
        entityData.define(ESTADO, (byte) CALMA);
        entityData.define(ACCION, "");
        entityData.define(ACCION_T, 0);
        entityData.define(ACCION_YAW, 0F);
        entityData.define(CUBIERTO, false);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new Pelear());
        goalSelector.addGoal(5, new Ronda());
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8F));
        goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    // ------------------------------------------------------------------ lo que cambia en los que salen de el (el caballero
    // acorazado, parte 13c1: otro cuerpo con sus animaciones, otra textura, otras armas, mas lento...)

    /** El nombre de su cuerpo y de sus animaciones ({@code assets/darkcraft/cuerpos} y {@code animaciones}). */
    public String cuerpo() {
        return "soldado_hueco";
    }

    /** Su textura (suelta, con sus mipmaps). */
    public String textura() {
        return "darkcraft:entity/soldado_hueco";
    }

    /** Si lleva las partes de ese grupo de su malla (el soldado: su casco). */
    public boolean lleva(String grupo) {
        return grupo.equals(casco());
    }

    /**
     * El prefijo de sus animaciones de llevar el arma (quieto, andar, correr, la alerta, la guardia y andar en guardia; si las
     * tiene: si no, las de siempre): "" con una mano (y el escudo); el caballero con el mandoble, "dos_".
     */
    public String estilo() {
        return "";
    }

    /**
     * Lo que aguanta de golpes seguidos sin tambalearse (su postura; se olvida a los 3 s sin golpes): el soldado, nada (salvo en
     * lo fuerte de su ataque); el caballero acorazado, con sus placas, unos cuantos.
     */
    protected float posturaFirme() {
        return 0F;
    }

    /** El nombre del clip de una animacion con su estilo (si lo tiene: "dos_alerta"; si no, la de siempre). */
    public String clipDe(String nombre) {
        String e = estilo();
        if (e.isEmpty()) return nombre;
        return Animaciones.de(cuerpo()).tiene(e + nombre) ? e + nombre : nombre;
    }

    /** Lo que se multiplica su velocidad en la ronda, en guardia y corriendo. */
    protected double velAndar() {
        return ANDAR;
    }

    protected double velGuardia() {
        return GUARDIA;
    }

    protected double velCorrer() {
        return CORRER;
    }

    /** Si ataca (un gancho: el caballero acorazado no atacaba hasta la parte 13c2). */
    protected boolean ataca() {
        return true;
    }

    /** La variante al aparecer en el mundo (al azar). */
    protected int elegirVariante() {
        float r = random.nextFloat();
        return r < 0.45F ? ESPADA : r < 0.7F ? LANZA : r < 0.85F ? HACHA : MAZA;
    }

    /** Lo que lleva en las manos con esa variante. */
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(switch (v) {
            case LANZA -> Armas.LANZA.get();
            case HACHA -> Armas.HACHA.get();
            case MAZA -> Armas.MAZA.get();
            default -> Armas.ESPADA_LARGA.get();
        }));
        setItemSlot(EquipmentSlot.OFFHAND, v == HACHA ? ItemStack.EMPTY : new ItemStack(Armas.ESCUDO.get()));
    }

    /** Las runas que da al morir. */
    protected int runas() {
        return RUNAS + random.nextInt(RUNAS_MAS + 1) + (variante() == LANZA ? 4 : variante() == HACHA ? 8 : 0);
    }

    // ------------------------------------------------------------------ lo que lleva

    public int variante() {
        return entityData.get(VARIANTE);
    }

    /** El casco que lleva ("capacete" o "nasal": el grupo de las partes de su malla). */
    public String casco() {
        int v = variante();
        return v == LANZA || v == MAZA ? "nasal" : "capacete";
    }

    /** Si lleva escudo en la otra mano (la antorcha de los aldeanos, parte 13d1, no es un escudo). */
    public boolean tieneEscudo() {
        return getOffhandItem().getItem() instanceof com.darkcraft.combate.Escudo;
    }

    public void ponerVariante(int v) {
        entityData.set(VARIANTE, (byte) v);
        armar(v);
        // (lo que suelta, con las runas: parte 13b2b)
        setDropChance(EquipmentSlot.MAINHAND, 0F);
        setDropChance(EquipmentSlot.OFFHAND, 0F);
    }

    /** El dano de un golpe (antes de la dificultad): el del golpe por lo que pega de mas o de menos lo que lleva. */
    protected float danoDe(String a) {
        float f = switch (variante()) {
            case LANZA -> 1.08F;
            case HACHA -> 1.15F;
            case MAZA -> 1.1F;
            default -> 1F;
        };
        return f * switch (a) {
            case "reves" -> REVES;
            case "estocada" -> ESTOCADA;
            case "escudo" -> ESCUDO;
            default -> TAJO;
        };
    }

    /** Lo que empuja un golpe (si no se para; parado, algo mas de la mitad): el de escudo, bastante; los demas, nada. */
    protected double empujon(String a) {
        return "escudo".equals(a) ? 0.9 : 0.0;
    }

    /** El sonido de un golpe al empezar a cortar: el silbido (el de escudo, el de arriba abajo y el salto: el fuerte). */
    protected SoundEvent sonidoDe(String a) {
        return "escudo".equals(a) || "golpe".equals(a) || "salto".equals(a) ? Armas.TAJO_FUERTE.get() : Armas.TAJO.get();
    }

    /**
     * Lo que golpea en el golpe a, a los t segundos de su clip: {base, punta} (el arma; en el golpe de escudo, el escudo), o null.
     * (Los aldeanos, parte 13d2: el antorchazo, con la antorcha de la otra mano.)
     */
    protected Vec3[] golpea(String a, Animaciones.Clip c, float t) {
        if ("escudo".equals(a)) return HojaHueco.escudo(this, c, t, accionYaw());
        return getMainHandItem().getItem() instanceof Arma arma ? HojaHueco.hoja(this, c, t, accionYaw(), arma) : null;
    }

    /** Lo que se ensancha la caja de quien lo recibe para ver si le toca (la hoja; el escudo, algo mas). */
    protected double grosor(String a) {
        return "escudo".equals(a) ? 0.3 : Combate.HOJA;
    }

    /**
     * La caja de quien puede recibir el golpe a (la suya, ensanchada para ver si le toca; parte 13h2: la onda del pisoton del
     * gigante, mucho de lado y poco de alto: saltando se esquiva).
     */
    protected AABB cajaGolpe(LivingEntity s, String a) {
        return s.getBoundingBox().inflate(grosor(a));
    }

    /** Hasta donde mira si hay alguien a quien darle con lo que barre su arma (bloques alrededor de su caja). */
    protected double lejosBarrido() {
        return 4.5;
    }

    /** A que distancia de su enemigo deja de echarse adelante con un golpe (de centro a centro: topa con el). */
    protected double topa() {
        return 1.15;
    }

    /** Lo que se vuelve hacia su enemigo mientras prepara el primer golpe (grados por tick). */
    protected float giroPreparando() {
        return 9F;
    }

    /** Lo que se vuelve hacia su enemigo cuando no esta haciendo nada (grados por tick). */
    protected float giroPelea() {
        return 15F;
    }

    /** Si el golpe hace sangrar (las gotas que saltan; el antorchazo de los aldeanos, no). */
    protected boolean sangra(String a) {
        return true;
    }

    /**
     * Despues de dar un golpe (a quien, cual, su dano, si le hizo algo y si lo paro): lo de mas (los aldeanos, parte 13d2: la
     * antorcha que quema y lo de sus armas: la sangre, aturdir).
     */
    protected void alDar(ServerLevel sl, LivingEntity s, String a, float dano, boolean dio, boolean parado) {
    }

    /** Lo que espera despues de atacar antes del siguiente ataque (ticks). */
    protected int esperaTras() {
        return 24 + random.nextInt(36);
    }

    /** Lo que se vuelve hacia el enemigo entre un golpe y otro de los que dan varios (grados por tick). */
    protected float giroEntreGolpes() {
        return 6F;
    }

    /** El tono del silbido de sus golpes (lo que lleva: la lanza, mas agudo; el hacha y la maza, mas grave). */
    protected float tonoGolpe() {
        return switch (variante()) {
            case LANZA -> 1.15F;
            case HACHA -> 0.88F;
            case MAZA -> 0.8F;
            default -> 0.96F;
        };
    }

    /** El aguante de su escudo (lo que para antes de que se le rompa la guardia; se recupera). */
    protected float aguanteEscudoMax() {
        return AGUANTE_ESCUDO;
    }

    /**
     * La postura en lo fuerte de su ataque (su `hiper`, o desde poco antes de cortar hasta que acaba): lo que aguanta de golpes
     * seguidos sin tambalearse mientras ataca.
     */
    protected float posturaHiper() {
        return POSTURA;
    }

    /** Lo que se aparta (un paso atras) cuando le atacan de cerca y no tiene escudo (de 0 a 1). */
    protected float apartarse() {
        return 0.45F;
    }

    /**
     * Elige el golpe (segun lo que lleva y lo cerca que esta, a tiro) y, a veces, el segundo de la tanda: {@link #golpear}.
     */
    protected void atacar(LivingEntity obj, double d) {
        float r = random.nextFloat(), s = random.nextFloat();
        String g = switch (variante()) {
            case LANZA -> d < 1.8 && r < 0.3F ? "escudo" : "estocada";
            case HACHA -> "tajo";
            case MAZA -> d < 1.8 && r < 0.25F ? "escudo" : "tajo";
            default -> d < 1.8 && r < 0.2F ? "escudo" : d > 2.2 || r < 0.35F ? "estocada" : "tajo";
        };
        String luego = switch (g) {
            case "tajo" -> s < (variante() == HACHA ? 0.6F : variante() == MAZA ? 0.4F : 0.55F) ? "reves" : null;
            case "estocada" -> variante() == LANZA && s < 0.35F ? "estocada" : null;
            default -> null;
        };
        golpear(g, luego, obj);
    }

    /**
     * Un golpe que empieza desde mas lejos de lo que alcanza (el caballero: el salto, o la estocada con el mandoble, que se echa
     * adelante), o null: se acerca. Se mira cada tick mientras esta listo para atacar y no esta a tiro.
     */
    protected String deLejos(double d) {
        return null;
    }

    /** Empieza el golpe g hacia obj y deja apuntado el siguiente de la tanda (o null). */
    protected final void golpear(String g, String luego, LivingEntity obj) {
        hacer(g, yawHacia(obj));
        siguiente = luego;
    }

    /** Para la prueba: el golpe g hacia obj y el siguiente de la tanda (como {@link #golpear}). */
    public void golpePrueba(String g, String luego, LivingEntity obj) {
        golpear(g, luego, obj);
    }

    /** Desde donde va corriendo hacia su enemigo (bloques; mas cerca, se acerca en guardia). */
    protected double distanciaCorrer() {
        return 8.0;
    }

    /** Hasta donde ataca (bloques, del centro al del otro). */
    protected double alcance() {
        return variante() == LANZA ? 3.5 : 2.5;
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, MobSpawnType tipo, SpawnGroupData datos,
                                        CompoundTag tag) {
        SpawnGroupData out = super.finalizeSpawn(l, d, tipo, datos, tag);
        ponerVariante(elegirVariante());
        hogar = blockPosition();
        return out;
    }

    @Override
    protected void populateDefaultEquipmentSlots(net.minecraft.util.RandomSource r, DifficultyInstance d) {
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Variante", (byte) variante());
        if (hogar != null) tag.putLong("Hogar", hogar.asLong());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(VARIANTE, tag.getByte("Variante"));
        if (tag.contains("Hogar")) hogar = BlockPos.of(tag.getLong("Hogar"));
    }

    // ------------------------------------------------------------------ lo que hace

    public int estado() {
        return entityData.get(ESTADO);
    }

    /** Lo ultimo que ha hecho de una vez (una animacion: "alerta", "tajo", "bloqueo"...), cuando empezo (la hora del mundo) y
     * hacia donde (yaw). */
    public String accion() {
        return entityData.get(ACCION);
    }

    public int accionDesde() {
        return entityData.get(ACCION_T);
    }

    public float accionYaw() {
        return entityData.get(ACCION_YAW);
    }

    /** Si esta cubierto con el escudo. */
    public boolean cubierto() {
        return entityData.get(CUBIERTO);
    }

    /** Los segundos desde que empezo lo que hace ({@code pt}: la fraccion del tick, en el cliente). */
    public float tAccion(float pt) {
        return (level().getGameTime() - accionDesde() + pt) / 20F;
    }

    /** El clip de lo que hace ahora (null: nada, o ya acabo). */
    public Animaciones.Clip clipAccion() {
        String a = accion();
        if (a.isEmpty()) return null;
        Animaciones an = Animaciones.de(cuerpo());
        a = clipDe(a);
        if (!an.tiene(a)) return null;
        Animaciones.Clip c = an.clip(a);
        float t = tAccion(0F);
        return t >= 0F && t <= c.largo ? c : null;
    }

    /** Si esta haciendo algo de una vez (no puede hacer otra cosa). */
    public boolean ocupado() {
        return clipAccion() != null;
    }

    public static boolean esGolpe(String a) {
        return switch (a) {
            // (los de los aldeanos, parte 13d2: el frenesi, el antorchazo, se abalanza; con la horca, la clava, el barrido y la
            // embestida)
            case "tajo", "reves", "estocada", "escudo", "golpe", "salto", "frenesi", "antorcha", "abalanza", "clavar", "barrido",
                    "embestida",
                    // (los del verdugo, parte 13f2a: el golpe del verdugo y el arrastre; los del carcelero, parte 13f2b: el farolazo
                    // y el barrigazo)
                    "ejecucion", "arrastre", "farolazo", "barrigazo",
                    // (los del perro de guerra, parte 13g2: el mordisco, la dentellada y la sacudida; y su salto)
                    "mordisco", "dentellada", "sacudida",
                    // (los del caballero gigante, parte 13h2: el pisoton; el barrido, el reves, el golpe de arriba abajo y la
                    // estocada ya estaban)
                    "pisoton" -> true;
            default -> false;
        };
    }

    /** Si se le puede dar el golpe critico de frente ahora (con la guardia rota o desviado, en su `abierto`; parte 13b3). */
    @Override
    public boolean abierto() {
        Animaciones.Clip c = clipAccion();
        if (c == null || c.abierto == null) return false;
        float t = tAccion(0F);
        return t >= c.abierto[0] && t <= c.abierto[1];
    }

    // ------------------------------------------------------------------ los golpes criticos (parte 13b3)

    /** Si es una animacion de recibir un critico. */
    public static boolean esCritico(String a) {
        return a.startsWith("critico_") && a.endsWith("_recibe");
    }

    @Override
    public boolean criticable() {
        return isAlive() && !enCritico();
    }

    @Override
    public boolean enCritico() {
        return esCritico(accion()) && clipAccion() != null;
    }

    /**
     * Recibe un critico (en el servidor): deja lo que hacia, se pone en su sitio mirando hacia alli (de espaldas o de cara al
     * caballero: su animacion casa con la de el) y hace su animacion; y va a por el (avisa a los de cerca).
     */
    @Override
    public void recibirCritico(String clip, float yaw, Vec3 donde, Player quien) {
        siguiente = null;
        postura = 0F;
        cubrir(false);
        getNavigation().stop();
        setDeltaMovement(Vec3.ZERO);
        moveTo(donde.x, donde.y, donde.z, Mth.wrapDegrees(yaw), 0F);
        setYBodyRot(getYRot());
        setYHeadRot(getYRot());
        hacer(clip, yaw);
        if (quien != null && valido(quien)) {
            setTarget(quien);
            alertar(quien);
        }
    }

    /** El momento de su critico en que murio (segundos), o -1 si no murio recibiendo uno. */
    public float tCriticoAlMorir() {
        if (deathTime <= 0) return -1F;
        String a = accion();
        if (!esCritico(a)) return -1F;
        Animaciones an = Animaciones.de(cuerpo());
        if (!an.tiene(a)) return -1F;
        float tm = (level().getGameTime() - deathTime - accionDesde()) / 20F;
        return tm >= -0.1F && tm <= an.clip(a).largo ? Math.max(0F, tm) : -1F;
    }

    /**
     * Lo que tarda en estar tendido al morir (ticks; despues se deshace en ceniza): la animacion de caer ({@link #CAE}) o, si murio
     * recibiendo un critico, lo que le falta de la suya hasta quedar tendido (sigue con ella: no se levanta).
     */
    public int caeTicks() {
        float tm = tCriticoAlMorir();
        if (tm < 0F) return CAE;
        Animaciones.Clip c = Animaciones.de(cuerpo()).clip(accion());
        float tendido = c.tendido != null ? c.tendido[0] : c.largo;
        return Mth.clamp(Math.round((tendido + 0.45F - tm) * 20F), 10, 60);
    }

    /** Empieza a hacer algo (en el servidor): lo que va al cliente y se para. */
    public void hacer(String accion, float yaw) {
        entityData.set(ACCION, accion);
        entityData.set(ACCION_T, (int) level().getGameTime());
        entityData.set(ACCION_YAW, Mth.wrapDegrees(yaw));
        golpeados.clear();
        barridoHasta = 0F;
        ventana = -1;
        if (!level().isClientSide) {
            getNavigation().stop();
            // (lo de andar de lado se queda puesto: el juego solo lo quita al volver a pedirlo, y con lo que hace de una vez
            // seguia resbalando de lado: el ballestero armando la ballesta, en la build 201)
            setXxa(0F);
            setZza(0F);
            setYRot(Mth.wrapDegrees(yaw));
            yBodyRot = getYRot();
            if (esGolpe(accion)) ataques++;
        }
    }

    public void cubrir(boolean si) {
        if (cubierto() != si) entityData.set(CUBIERTO, si);
    }

    /** Ve a alguien: el respingo, en guardia, y avisa a los de cerca. */
    public void alertar(LivingEntity quien) {
        if (estado() == ALERTA) return;
        entityData.set(ESTADO, (byte) ALERTA);
        // (el respingo, si no esta haciendo otra cosa: si le han dado por la espalda, ya se esta tambaleando)
        if (!ocupado()) hacer("alerta", quien != null ? yawHacia(quien) : getYRot());
        if (quien == null || level().isClientSide) return;
        long ahora = level().getGameTime();
        for (SoldadoHueco o : level().getEntitiesOfClass(SoldadoHueco.class, getBoundingBox().inflate(AVISA),
                x -> x != this && x.isAlive() && x.estado() == CALMA && x.avisadoPor == null)) {
            o.avisadoPor = quien;
            o.avisoEn = ahora + 6 + random.nextInt(14);
            avisos++;
        }
    }

    /** Sin el argumento: se pone alerta sin nadie (para la prueba). */
    public void alertar() {
        alertar(null);
    }

    public void calmar() {
        entityData.set(ESTADO, (byte) CALMA);
        cubrir(false);
    }

    /** Avisado por otro (para la prueba: a quien). */
    public LivingEntity avisado() {
        return avisadoPor;
    }

    /**
     * Si le han avisado y ya toca, a por quien (y lo olvida): para los objetivos de pelea de los que salen de el con otra (los
     * tiradores, parte 13e1).
     */
    protected LivingEntity tomarAviso() {
        if (avisadoPor == null || level().getGameTime() < avisoEn) return null;
        LivingEntity a = avisadoPor;
        avisadoPor = null;
        return a;
    }

    /** Hacia donde mira lo que hace (lo pone la pelea mientras se vuelve hacia el enemigo). */
    protected void yawAccion(float yaw) {
        entityData.set(ACCION_YAW, Mth.wrapDegrees(yaw));
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return false;
    }

    public float yawHacia(Entity e) {
        return (float) (Mth.atan2(e.getZ() - getZ(), e.getX() - getX()) * Mth.RAD_TO_DEG) - 90F;
    }

    protected double distanciaA(Entity e) {
        double dx = e.getX() - getX(), dz = e.getZ() - getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** Si vale como enemigo (vivo, no espectador ni en creativo). */
    protected static boolean valido(LivingEntity e) {
        return e != null && e.isAlive() && !e.isSpectator() && !(e instanceof Player p && p.isCreative());
    }

    /** Si ve a ese jugador (para ponerse alerta): vivo, no espectador ni en creativo, a la vista. */
    protected boolean loVe(Player p, double lejos) {
        return valido(p) && distanceToSqr(p) < lejos * lejos && hasLineOfSight(p);
    }

    // ------------------------------------------------------------------ la pelea (en el servidor)

    @Override
    public void aiStep() {
        super.aiStep();
        if (!level().isClientSide && isAlive()) tickPelea();
    }

    private void tickPelea() {
        long ahora = level().getGameTime();
        float maxEscudo = aguanteEscudoMax();
        if (ahora >= aguanteDesde && aguanteEscudo < maxEscudo) aguanteEscudo = Math.min(maxEscudo, aguanteEscudo + 0.9F);
        if (ahora - posturaDesde > 60) postura = 0F;
        // aturdido (le han desviado el golpe; o una maza): abierto
        boolean aturdido = Postura.aturdido(this);
        // (recibiendo un critico, nada: sigue con su animacion)
        if (aturdido && !aturdidoAntes && !enCritico()) {
            Animaciones.Clip c = clipAccion();
            boolean atacaba = c != null && esGolpe(accion());
            hacer(atacaba ? "desviado" : "tambaleo_fuerte", getYRot());
            cubrir(false);
            siguiente = null;
            if (atacaba) desviados++;
        }
        aturdidoAntes = aturdido;
        Animaciones.Clip c = clipAccion();
        if (c == null) {
            siguiente = null;
            return;
        }
        String a = accion();
        float t = tAccion(0F);
        LivingEntity obj = getTarget();
        // mientras se prepara, sigue al enemigo con el golpe (y entre un tramo y otro de los golpes de varios: el frenesi)
        if (esGolpe(a) && obj != null && c.corta != null) {
            int k = proximoCorte(c, t);
            if (k >= 0 && t < c.corta[k] - 0.08F && (k == 0 || t > c.corta[k - 1]))
                entityData.set(ACCION_YAW, Mth.approachDegrees(accionYaw(), yawHacia(obj),
                        k == 0 ? giroPreparando() : giroEntreGolpes()));
        }
        float yaw = accionYaw();
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
        // se echa adelante (o atras) lo del golpe (recibiendo un critico, lo que le empujan: sin mirar si topa)
        double porTick = c.avanceAhora(t, 0.025F);
        if (porTick != 0) {
            boolean topa = porTick > 0 && obj != null && distanciaA(obj) < topa() && !enCritico();
            if (!topa) {
                double r = Math.toRadians(yaw);
                move(MoverType.SELF, new Vec3(-Math.sin(r) * porTick, 0, Math.cos(r) * porTick));
            }
        }
        // el sonido del tajo al empezar a cortar (cada tramo)
        if (c.corta != null)
            for (int k = 0; k + 1 < c.corta.length; k += 2)
                if (t >= c.corta[k] && t - 0.05F < c.corta[k]) sonidoGolpe(a);
        barrer(c, t);
        // el arma contra el suelo (el golpe de arriba abajo y el salto del caballero): el golpe y el polvo; y al sacarla, su sonido
        if (c.suelo != null)
            for (int k = 0; k < c.suelo.length; k++)
                if (t >= c.suelo[k] && t - 0.05F < c.suelo[k]) contraElSuelo(c, c.suelo[k], k == 0);
        // el arma arrastrando por el suelo (el arrastre del verdugo): las chispas, el polvo y el ruido del hierro en la piedra
        if (c.arrastra != null && t >= c.arrastra[0] && t <= c.arrastra[1]) arrastrar(c, t);
        // el siguiente golpe de la tanda
        if (siguiente != null && t >= encadena(a, c)) {
            String s = siguiente;
            siguiente = null;
            hacer(s, obj != null ? yawHacia(obj) : yaw);
        }
    }

    /** El primer tramo de `corta` que no ha empezado a los t segundos (su indice: 0, 2, 4...), o -1. */
    private static int proximoCorte(Animaciones.Clip c, float t) {
        for (int k = 0; k + 1 < c.corta.length; k += 2)
            if (t < c.corta[k]) return k;
        return -1;
    }

    /** Desde cuando sigue el siguiente golpe de la tanda (segundos). */
    private static float encadena(String a, Animaciones.Clip c) {
        if (c.combo != null) return c.combo[1];
        return "estocada".equals(a) ? 1.0F : c.largo;
    }

    private void sonidoGolpe(String a) {
        SoundEvent s = sonidoDe(a);
        // (sin sonido: lo pone el cliente con su animacion, como el pisoton del gigante)
        if (s == null) return;
        float tono = tonoGolpe();
        level().playSound(null, getX(), getY() + 1.2, getZ(), s, SoundSource.HOSTILE, 0.85F, tono * (0.92F + random.nextFloat() * 0.12F));
    }

    /** Su arma da contra el suelo ({@code golpe}: el golpe, con su polvo) o la saca de el. */
    private void contraElSuelo(Animaciones.Clip c, float t, boolean golpe) {
        if (!(level() instanceof ServerLevel sl) || !(getMainHandItem().getItem() instanceof Arma arma)) return;
        Vec3 punta = HojaHueco.hoja(this, c, t, accionYaw(), arma)[1];
        BlockPos b = BlockPos.containing(punta.x, punta.y - 0.2, punta.z);
        BlockState st = sl.getBlockState(b);
        if (st.isAir()) {
            b = b.below();
            st = sl.getBlockState(b);
        }
        if (st.isAir()) return;
        double y = b.getY() + 1.02;
        var particula = new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK, st);
        if (golpe) {
            var son = st.getSoundType(sl, b, this);
            sl.playSound(null, punta.x, y, punta.z, son.getBreakSound(), SoundSource.HOSTILE, 1.0F, 0.55F);
            sl.playSound(null, punta.x, y, punta.z, Armas.GUARDIA_ROTA.get(), SoundSource.HOSTILE, 0.4F, 0.62F);
            sl.sendParticles(particula, punta.x, y, punta.z, 26, 0.35, 0.05, 0.35, 0.12);
        } else {
            sl.playSound(null, punta.x, y, punta.z, Armas.DESCLAVAR.get(), SoundSource.HOSTILE, 0.6F, 0.8F);
            sl.sendParticles(particula, punta.x, y, punta.z, 8, 0.15, 0.04, 0.15, 0.06);
        }
    }

    /** Su arma va arrastrando por el suelo (cada tick): chispas donde la punta toca el suelo, algo de polvo y el ruido. */
    private void arrastrar(Animaciones.Clip c, float t) {
        if (!(level() instanceof ServerLevel sl) || !(getMainHandItem().getItem() instanceof Arma arma)) return;
        Vec3 punta = HojaHueco.hoja(this, c, t, accionYaw(), arma)[1];
        BlockPos b = BlockPos.containing(punta.x, punta.y - 0.25, punta.z);
        BlockState st = sl.getBlockState(b);
        if (st.isAir()) {
            b = b.below();
            st = sl.getBlockState(b);
        }
        if (st.isAir()) return;
        double y = b.getY() + 1.03;
        arrastres++;
        sl.sendParticles(Particulas.CHISPA.get(), punta.x, y, punta.z, 2 + random.nextInt(3), 0.08, 0.02, 0.08, 0.14);
        if (tickCount % 3 == 0)
            sl.sendParticles(new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK, st),
                    punta.x, y, punta.z, 2, 0.12, 0.02, 0.12, 0.05);
        if (tickCount % 5 == 0)
            sl.playSound(null, punta.x, y, punta.z, Armas.ARRASTRE.get(), SoundSource.HOSTILE, 0.6F, 0.85F + random.nextFloat() * 0.2F);
    }

    /**
     * Lo que barre el arma (o el escudo, o la antorcha) en este tick: a quien toca le da (una vez por golpe; en los golpes de
     * varios tramos, una vez por tramo: el frenesi).
     */
    private void barrer(Animaciones.Clip c, float t) {
        if (c.corta == null || !(level() instanceof ServerLevel)) return;
        float antes = barridoHasta;
        if (t > barridoHasta) barridoHasta = t;
        String a = accion();
        for (int k = 0; k + 1 < c.corta.length; k += 2) {
            float desde = Math.max(antes, c.corta[k]), hasta = Math.min(t, c.corta[k + 1]);
            if (hasta <= desde - 1e-4F) continue;
            if (k != ventana) {
                ventana = k;
                golpeados.clear();
            }
            barrerTramo(c, a, desde, hasta);
        }
    }

    private void barrerTramo(Animaciones.Clip c, String a, float desde, float hasta) {
        var seres = level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(lejosBarrido()),
                s -> s != this && s instanceof Player && valido(s));
        if (seres.isEmpty()) return;
        int pasos = 4;
        Vec3[] antes = null;
        for (int k = 0; k <= pasos; k++) {
            float tk = desde + (hasta - desde) * k / pasos;
            Vec3[] h = golpea(a, c, tk);
            if (h == null) return;
            for (LivingEntity s : seres) {
                if (golpeados.contains(s.getId())) continue;
                AABB caja = cajaGolpe(s, a);
                boolean toca = caja.contains(h[1]) || caja.clip(h[0], h[1]).isPresent();
                if (!toca && antes != null) {
                    Vec3 m0 = antes[0].add(antes[1]).scale(0.5), m1 = h[0].add(h[1]).scale(0.5);
                    toca = caja.clip(antes[1], h[1]).isPresent() || caja.clip(m0, m1).isPresent();
                }
                if (toca) {
                    golpeados.add(s.getId());
                    dar(s, a, h);
                }
            }
            antes = h;
        }
    }

    /** El golpe a s: el dano (con lo del jugador: rodar, parar y desviar, en {@code Defensa}), la sangre y el empujon. */
    private void dar(LivingEntity s, String a, Vec3[] h) {
        float dano = danoDe(a);
        s.invulnerableTime = 0;
        // (con el empujon del juego flojo: el que se quiere, despues, con `empujon`)
        boolean dio = Efectos.herir(s, new DamageSource(level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE)
                .getHolderOrThrow(GOLPE), this), dano);
        boolean parado = s instanceof Player p && Combate.de(p).bloqueadoEn == level().getGameTime();
        golpesDados++;
        ultimoGolpe = a + (dio ? parado ? " (parado)" : " (" + dano + ")" : " (no le hizo nada)");
        if (!(level() instanceof ServerLevel sl)) return;
        if (dio && !parado && sangra(a)) {
            Vec3 donde = s.getBoundingBox().clip(h[0], h[1]).orElse(s.getBoundingBox().getCenter());
            Efectos.golpe(sl, s, donde, h[1].subtract(h[0]).normalize(), dano);
        }
        double empuja = empujon(a);
        if (dio && empuja > 0) s.knockback(parado ? empuja * 0.55 : empuja, getX() - s.getX(), getZ() - s.getZ());
        alDar(sl, s, a, dano, dio, parado);
    }

    // ------------------------------------------------------------------ lo que le pasa

    /** Si lo que le da viene de delante (a menos de 80 grados de hacia donde mira). */
    private boolean deDelante(DamageSource s) {
        Vec3 desde = s.getSourcePosition();
        if (desde == null) return false;
        double dx = desde.x - getX(), dz = desde.z - getZ();
        if (dx * dx + dz * dz < 1e-6) return true;
        float hacia = (float) Math.toDegrees(Math.atan2(-dx, dz));
        return Math.abs(Mth.wrapDegrees(hacia - getYRot())) <= 80F;
    }

    @Override
    public boolean hurt(DamageSource s, float dano) {
        if (level().isClientSide || isDeadOrDying() || isInvulnerableTo(s)) return super.hurt(s, dano);
        // recibiendo un critico: lo que le den le hace dano, pero ni para ni se tambalea (sigue con su animacion)
        if (enCritico()) return super.hurt(s, dano);
        Entity quien = s.getEntity() != null ? s.getEntity() : s.getDirectEntity();
        // (lo que hacen los efectos de las armas —la hemorragia, el veneno, la quemadura: no_impact— no es un golpe: no lo para el
        // escudo ni le tambalea)
        boolean golpe = quien != null && !s.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && !s.is(DamageTypeTags.NO_IMPACT);
        // cubierto con el escudo, lo de delante: lo para (a costa de su aguante; sin aguante, la guardia se rompe)
        if (golpe && cubierto() && tieneEscudo() && deDelante(s) && !"guardia_rota".equals(accion())) {
            parar(dano);
            return false;
        }
        boolean dio = super.hurt(s, dano);
        if (dio && golpe && isAlive()) {
            if (quien instanceof LivingEntity le && valido(le) && getTarget() == null) {
                setTarget(le);
                avisadoPor = le;
                avisoEn = level().getGameTime();
            }
            tambalear(dano);
        }
        return dio;
    }

    private void parar(float dano) {
        long ahora = level().getGameTime();
        float coste = 12F + dano * 1.4F;
        aguanteDesde = ahora + 30;
        if (aguanteEscudo < coste) {
            aguanteEscudo = 0F;
            rotas++;
            siguiente = null;
            cubrir(false);
            hacer("guardia_rota", getYRot());
            efectos(Armas.GUARDIA_ROTA.get(), 16);
            return;
        }
        aguanteEscudo -= coste;
        parados++;
        hacer("bloqueo", getYRot());
        efectos(Armas.BLOQUEAR.get(), 10);
    }

    /** Un golpe que le llega: se tambalea (corta lo que hacia), salvo en lo fuerte de su ataque si aguanta su postura. */
    private void tambalear(float dano) {
        long ahora = level().getGameTime();
        postura += dano;
        posturaDesde = ahora;
        Animaciones.Clip c = clipAccion();
        String a = accion();
        float t = tAccion(0F);
        boolean firme = c != null && esGolpe(a) && (c.hiper != null ? t >= c.hiper[0] && t <= c.hiper[1]
                : c.corta != null && t >= c.corta[0] - 0.25F && t <= c.corta[c.corta.length - 1]);
        if (firme && postura < posturaHiper()) return;
        // (con su armadura aguanta unos cuantos golpes seguidos)
        if (postura < posturaFirme()) return;
        // abierto (la guardia rota, desviado): sigue abierto (el critico)
        if (c != null && c.abierto != null) return;
        postura = 0F;
        siguiente = null;
        cubrir(false);
        tambaleos++;
        hacer(dano >= 9F ? "tambaleo_fuerte" : "tambaleo", getYRot());
    }

    /** El sonido y las chispas delante del escudo. */
    private void efectos(SoundEvent sonido, int chispas) {
        if (!(level() instanceof ServerLevel sl)) return;
        double r = Math.toRadians(getYRot());
        Vec3 donde = position().add(-Math.sin(r) * 0.6 + Math.cos(r) * 0.1, 1.35, Math.cos(r) * 0.6 + Math.sin(r) * 0.1);
        sl.playSound(null, donde.x, donde.y, donde.z, sonido, SoundSource.HOSTILE, 1.0F, 0.9F + random.nextFloat() * 0.12F);
        for (int i = 0; i < chispas; i++) {
            double vx = -Math.sin(r) * 0.12 + (random.nextDouble() - 0.5) * 0.34;
            double vy = 0.06 + random.nextDouble() * 0.2;
            double vz = Math.cos(r) * 0.12 + (random.nextDouble() - 0.5) * 0.34;
            sl.sendParticles(Particulas.CHISPA.get(), donde.x, donde.y, donde.z, 0, vx, vy, vz, 1.0);
        }
    }

    // ------------------------------------------------------------------ la IA

    /**
     * La pelea: al ver a alguien (o avisado por otro), alerta y a por el. Lejos, corre; cerca, se acerca en guardia; a tiro y sin
     * esperar, ataca (lo que elige segun lo que lleva y lo cerca que esta, y a veces un segundo golpe); si no, le rodea (de lado,
     * a veces cubierto con el escudo; demasiado cerca, se aparta). Cuando le atacan, se cubre con el escudo o, sin el, se
     * aparta de un salto atras.
     */
    final class Pelear extends Goal {
        private LivingEntity obj;
        private int sinVerle, rodeo, espera, recalcular;
        private float lado = 1F;
        private boolean cubreRodeando;
        private long cubrirHasta;
        private double reaccionado = -1;
        private double velocidad;

        Pelear() {
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            if (avisadoPor != null && level().getGameTime() >= avisoEn) {
                LivingEntity a = avisadoPor;
                avisadoPor = null;
                if (valido(a) && distanceToSqr(a) < ESCAPA * ESCAPA) {
                    obj = a;
                    return true;
                }
            }
            Player p = level().getNearestPlayer(SoldadoHueco.this, VE);
            if (p == null || !loVe(p, VE)) return false;
            obj = p;
            return true;
        }

        @Override
        public boolean canContinueToUse() {
            return obj != null && valido(obj) && distanceToSqr(obj) < ESCAPA * ESCAPA && sinVerle < 120;
        }

        @Override
        public void start() {
            sinVerle = 0;
            espera = 14 + random.nextInt(18);
            rodeo = 0;
            velocidad = 0;
            setTarget(obj);
            alertar(obj);
        }

        @Override
        public void stop() {
            obj = null;
            setTarget(null);
            calmar();
            getNavigation().stop();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        private void ir(double v) {
            if (velocidad != v || recalcular-- <= 0 || getNavigation().isDone()) {
                getNavigation().moveTo(obj, v);
                velocidad = v;
                recalcular = 10;
            }
        }

        @Override
        public void tick() {
            if (obj == null) return;
            sinVerle = hasLineOfSight(obj) ? 0 : sinVerle + 1;
            getLookControl().setLookAt(obj, 30F, 30F);
            if (ocupado() || Postura.aturdido(SoldadoHueco.this)) {
                velocidad = 0;
                return;
            }
            long ahora = level().getGameTime();
            setYRot(Mth.approachDegrees(getYRot(), yawHacia(obj), giroPelea()));
            yBodyRot = getYRot();
            entityData.set(ACCION_YAW, Mth.wrapDegrees(getYRot()));
            double d = distanciaA(obj);
            double alc = alcance();
            // le atacan: se cubre con el escudo o, sin el, se aparta
            if (obj instanceof Player p && d < 5.0) {
                Combate.Estado e = Combate.de(p);
                Animaciones.Clip pc = Combate.clipActual(p, e);
                if (pc != null && pc.corta != null && e.inicio != reaccionado) {
                    reaccionado = e.inicio;
                    float r = random.nextFloat();
                    if (tieneEscudo() && r < 0.6F) cubrirHasta = ahora + (long) (pc.largo * 20F) + 6;
                    else if (!tieneEscudo() && ataca() && r < apartarse() && d < 3.2) {
                        cubrir(false);
                        hacer("paso_atras", getYRot());
                        return;
                    }
                }
            }
            // lejos: corre
            if (d > distanciaCorrer()) {
                cubrir(false);
                ir(velCorrer());
                return;
            }
            if (espera > 0) espera--;
            // (listo para atacar: ya no espera ni se esta cubriendo de un golpe)
            boolean listo = espera <= 0 && ahora >= cubrirHasta;
            // a tiro: ataca
            if (listo && d <= alc && ataca()) {
                cubrir(false);
                atacar(obj, d);
                espera = esperaTras();
                rodeo = 0;
                velocidad = 0;
                return;
            }
            // listo y algo lejos: un golpe que empieza desde mas lejos (el salto del caballero, la estocada con el mandoble)
            if (listo && ataca() && d > alc) {
                String g = deLejos(d);
                if (g != null) {
                    cubrir(false);
                    golpear(g, null, obj);
                    espera = esperaTras() + 6;
                    rodeo = 0;
                    velocidad = 0;
                    return;
                }
            }
            boolean cubre = tieneEscudo() && (ahora < cubrirHasta || (!listo && cubreRodeando && rodeo > 0 && d <= alc + 2.0));
            cubrir(cubre);
            // cerca: se acerca en guardia
            if (d > alc + 0.9) {
                ir(velGuardia());
                return;
            }
            if (velocidad != 0) {
                getNavigation().stop();
                velocidad = 0;
            }
            // listo y casi a tiro: va derecho a por el hasta tenerle a tiro (rodeando a la distancia justa no llegaba nunca: en la
            // build 172 estuvo 14 s a 2,5-2,6 sin atacar)
            if (listo && ataca()) {
                getMoveControl().strafe(0.4F, 0F);
                return;
            }
            // a tiro, esperando: le rodea (y se aparta si esta demasiado cerca)
            if (rodeo <= 0) {
                rodeo = 24 + random.nextInt(40);
                lado = random.nextBoolean() ? 1F : -1F;
                cubreRodeando = tieneEscudo() && random.nextFloat() < 0.5F;
            }
            rodeo--;
            float adelante = d < alc - 1.0 ? -1F : d > alc + 0.3 ? 0.5F : 0F;
            getMoveControl().strafe(adelante * 0.3F, lado * 0.3F);
        }

    }

    /** La ronda: de vez en cuando, despacio, a un sitio de alrededor de donde aparecio; se para y mira. */
    final class Ronda extends Goal {
        private double x, y, z;

        Ronda() {
            setFlags(EnumSet.of(Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            if (estado() != CALMA || random.nextInt(140) != 0) return false;
            BlockPos h = hogar != null ? hogar : blockPosition();
            for (int k = 0; k < 10; k++) {
                BlockPos p = h.offset(random.nextInt(17) - 8, random.nextInt(5) - 2, random.nextInt(17) - 8);
                if (getNavigation().createPath(p, 0) != null) {
                    x = p.getX() + 0.5;
                    y = p.getY();
                    z = p.getZ() + 0.5;
                    return true;
                }
            }
            return false;
        }

        @Override
        public boolean canContinueToUse() {
            return estado() == CALMA && !getNavigation().isDone();
        }

        @Override
        public void start() {
            getNavigation().moveTo(x, y, z, velAndar());
        }
    }

    // ------------------------------------------------------------------ morir: cae y se deshace en ceniza

    @Override
    public boolean isPushable() {
        // (recibiendo un critico, ni le empujan ni empuja: su sitio lo pone su animacion)
        return super.isPushable() && !enCritico();
    }

    @Override
    protected void tickDeath() {
        ++deathTime;
        int cae = caeTicks();
        if (level().isClientSide) {
            cenizas(cae);
        } else {
            // (si murio recibiendo un critico, sigue lo que le empujan: cae donde tiene que caer)
            if (tCriticoAlMorir() >= 0F) {
                Animaciones.Clip c = clipAccion();
                double porTick = c == null ? 0 : c.avanceAhora(tAccion(0F), 0.025F);
                if (porTick != 0) {
                    double r = Math.toRadians(accionYaw());
                    move(MoverType.SELF, new Vec3(-Math.sin(r) * porTick, 0, Math.cos(r) * porTick));
                }
            }
            if (deathTime == cae - 4)
                level().playSound(null, getX(), getY() + 0.5, getZ(), Enemigos.CENIZA.get(), SoundSource.HOSTILE, 0.9F,
                        0.9F + random.nextFloat() * 0.2F);
            // lo que suelta, al deshacerse
            if (deathTime == cae && muerte != null) {
                DamageSource m = muerte;
                muerte = null;
                super.dropAllDeathLoot(m);
            }
            if (deathTime >= cae + CENIZA && !isRemoved()) remove(RemovalReason.KILLED);
        }
    }

    /**
     * La ceniza que suelta mientras se deshace (y alguna brasa): por donde esta tendido (hacia delante de donde cayo; de espaldas
     * tras el critico de frente, hacia atras).
     */
    private void cenizas(int cae) {
        if (deathTime < cae - 6) return;
        float f = (deathTime - (cae - 6)) / (float) (CENIZA + 6);
        if (f > 1F) return;
        boolean critico = tCriticoAlMorir() >= 0F;
        double yaw = Math.toRadians(critico ? accionYaw() : yBodyRot);
        double fx = -Math.sin(yaw), fz = Math.cos(yaw);
        if (critico && "critico_frente_recibe".equals(accion())) {
            fx = -fx;
            fz = -fz;
        }
        int n = (int) (7 * (1F - Math.abs(f - 0.45F)));
        for (int k = 0; k < n; k++) {
            // a lo largo del cuerpo tendido: de los pies (algo detras) a la cabeza (unos 1,3 por delante)
            double u = -0.5 + random.nextDouble() * 1.9 - f * 0.6;
            double lado = (random.nextDouble() - 0.5) * 0.55;
            double x = getX() + fx * u - fz * lado, z = getZ() + fz * u + fx * lado, y = getY() + 0.05 + random.nextDouble() * 0.3;
            level().addParticle(Particulas.CENIZA_HUECO.get(), x, y, z, (random.nextDouble() - 0.5) * 0.02, 0.02 + random.nextDouble()
                    * 0.04, (random.nextDouble() - 0.5) * 0.02);
            if (random.nextInt(5) == 0)
                level().addParticle(Particulas.BRASA_HUECO.get(), x, y, z, (random.nextDouble() - 0.5) * 0.03, 0.04 + random.nextDouble()
                        * 0.05, (random.nextDouble() - 0.5) * 0.03);
        }
    }

    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() {
        // (tendido en el suelo, el cuerpo va mas alla de su caja; con un golpe, el arma)
        return getBoundingBox().inflate(deathTime > 0 ? 1.7 : 1.4, 0.2, deathTime > 0 ? 1.7 : 1.4);
    }

    @Override
    public void die(DamageSource fuente) {
        super.die(fuente);
        calmar();
        // las runas, para quien le mato (salen del cuerpo hacia el)
        if (!level().isClientSide && fuente.getEntity() instanceof ServerPlayer p) {
            Runas.dar(p, runas(), position().add(0, 0.9, 0));
        }
    }

    /** Lo que suelta (su arma, a veces; su escudo, a veces), cuando se deshace en ceniza: aqui solo se apunta de que murio. */
    @Override
    protected void dropAllDeathLoot(DamageSource fuente) {
        muerte = fuente;
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource fuente, int saqueo, boolean jugador) {
        if (!jugador && !sueltaSiempre) return;
        if (sueltaSiempre || random.nextFloat() < SUELTA_ARMA + saqueo * 0.02F) spawnAtLocation(getMainHandItem().copy());
        if (tieneEscudo() && (sueltaSiempre || random.nextFloat() < SUELTA_ESCUDO + saqueo * 0.02F))
            spawnAtLocation(getOffhandItem().copy());
    }

    @Override
    public boolean shouldDropExperience() {
        return false;
    }

    // ------------------------------------------------------------------ los sonidos (los suyos y las voces: parte 13b2b)

    @Override
    protected SoundEvent getAmbientSound() {
        return null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource d) {
        return null;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return null;
    }

    /** Los pasos: el del suelo, flojo, y la cota de malla que tintinea. */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.12F, s.getPitch());
        playSound(Enemigos.PASOS_MALLA.get(), 0.32F, 0.9F + random.nextFloat() * 0.2F);
    }

    /** Lo de delante del cuerpo (para la prueba). */
    public Vec3 delante() {
        double yaw = Math.toRadians(yBodyRot);
        return new Vec3(-Math.sin(yaw), 0, Math.cos(yaw));
    }

    /** El aguante de su escudo (para la prueba). */
    public float aguanteEscudo() {
        return aguanteEscudo;
    }

    @Override
    public boolean checkSpawnRules(net.minecraft.world.level.LevelAccessor l, MobSpawnType t) {
        return true;
    }

    /** Para ponerlo a mano (la prueba y el objeto de invocar): la variante y su sitio de ronda. */
    public void preparar(int v) {
        ponerVariante(v);
        hogar = blockPosition();
    }

    @Override
    public boolean isPersistenceRequired() {
        return true;
    }
}
